import json
import tempfile
import unittest
from pathlib import Path

from av2_protocol.journal import Journal, JournalError
from av2_protocol.protocol import Outcome, Protocol, ProtocolError, identity
from av2_protocol.simulation import FakeAdapter, FakeClock


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "checkpoint.json"
        self.clock = FakeClock()
        self.adapter = FakeAdapter()
        self.expected = identity("a" * 40, "b" * 40, {"tests/example.py": "c" * 64})
        self.settings = dict(run="demo-run", assignment="demo-task", phase="demo-phase",
                             message="demo-message", developer="demo-developer",
                             reviewer="demo-reviewer", expected=self.expected)

    def controller(self, journal, **overrides):
        return Protocol(journal, self.adapter, self.clock, **(self.settings | overrides))

    def evidence(self, protocol, **overrides):
        values = dict(exit_code=0, passed=3, total=3)
        return protocol.evidence("demo-message", self.expected, **(values | overrides))

    def reviewed(self, journal):
        protocol = self.controller(journal)
        self.assertEqual(protocol.dispatch(), "acknowledged")
        self.assertEqual(self.evidence(protocol), "evidence-ready")
        self.assertEqual(protocol.publish(self.expected), "evidence-ready")
        self.assertEqual(protocol.review("demo-message", "demo-reviewer", self.expected, accepted=True), "reviewed")
        return protocol

    def test_safe_integration_and_idempotent_repeats(self):
        with Journal(self.path) as journal:
            protocol = self.reviewed(journal)
            self.assertEqual(protocol.integrate(self.expected), "integrated")
            for _ in range(3):
                self.assertEqual(protocol.integrate(self.expected), "integrated")
                self.assertEqual(protocol.dispatch(), "integrated")
            self.assertEqual([operation for _, operation in self.adapter.sends], ["dispatch", "push", "integrate"])
            self.assertEqual(len(self.adapter.effects), 3)

    def test_duplicate_evidence_and_review_are_idempotent(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            self.assertEqual(self.evidence(protocol), "evidence-ready")
            self.assertEqual(self.evidence(protocol), "evidence-ready")
            self.assertEqual(protocol.publish(self.expected), "evidence-ready")
            self.assertEqual(protocol.review("demo-message", "demo-reviewer", self.expected, accepted=True), "reviewed")
            self.assertEqual(protocol.review("demo-message", "demo-reviewer", self.expected, accepted=True), "reviewed")
            with self.assertRaises(ProtocolError):
                self.evidence(protocol, passed=2)
            self.assertEqual(len(self.adapter.effects), 2)

    def test_stale_or_missing_evidence_blocks_integration(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            with self.assertRaises(ProtocolError):
                protocol.evidence("old-message", self.expected, exit_code=0, passed=3, total=3)
            with self.assertRaises(ProtocolError):
                protocol.evidence("demo-message", {**self.expected, "head": "d" * 40}, exit_code=0, passed=3, total=3)
            with self.assertRaises(ProtocolError):
                protocol.integrate(self.expected)
            self.assertEqual(protocol.state, "acknowledged")
            self.assertEqual(len(self.adapter.effects), 1)

    def test_failed_tests_block(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            self.assertEqual(self.evidence(protocol, exit_code=1, passed=2), "blocked")
            with self.assertRaises(ProtocolError):
                protocol.integrate(self.expected)
            self.assertEqual(len(self.adapter.effects), 1)

    def test_inconsistent_pass_evidence_blocks(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            self.assertEqual(self.evidence(protocol, passed=2), "blocked")
            self.assertEqual(len(self.adapter.effects), 1)

    def test_independent_exact_review_required(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            self.evidence(protocol)
            protocol.publish(self.expected)
            for reviewer, message, expected in [
                ("demo-developer", "demo-message", self.expected),
                ("demo-reviewer", "old-message", self.expected),
                ("demo-reviewer", "demo-message", {**self.expected, "head": "d" * 40}),
            ]:
                with self.assertRaises(ProtocolError):
                    protocol.review(message, reviewer, expected, accepted=True)
            with self.assertRaises(ProtocolError):
                protocol.integrate(self.expected)
            self.assertEqual(len(self.adapter.effects), 2)

    def test_rejected_review_blocks(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            self.evidence(protocol)
            protocol.publish(self.expected)
            self.assertEqual(protocol.review("demo-message", "demo-reviewer", self.expected, accepted=False), "blocked")
            self.assertEqual(len(self.adapter.effects), 2)

    def test_q05_repeat_stale_head_and_test_identity(self):
        for current in ({**self.expected, "head": "d" * 40}, {**self.expected, "test_hashes": {"tests/example.py": "d" * 64}}):
            with self.subTest(current=current):
                with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
                    self.adapter = FakeAdapter()
                    with Journal(Path(directory) / "checkpoint.json") as journal:
                        protocol = self.reviewed(journal)
                        self.assertEqual(protocol.integrate(current), "blocked")
                        with self.assertRaises(ProtocolError):
                            protocol.integrate(self.expected)
                        self.assertEqual(len(self.adapter.effects), 2)

    def test_scope_denial_stops_before_dispatch(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.assertEqual(protocol.dispatch(scope=False), "blocked")
            self.assertEqual(self.adapter.sends, [])

    def test_permission_denial_stops_before_dispatch(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.assertEqual(protocol.dispatch(permitted=False), "blocked")
            self.assertEqual(self.adapter.sends, [])

    def test_denied_git_push_never_retries_or_merges(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            self.evidence(protocol)
            self.adapter.plans["push"] = [Outcome("denied")]
            self.assertEqual(protocol.publish(self.expected), "blocked")
            with self.assertRaises(ProtocolError):
                protocol.publish(self.expected)
            with self.assertRaises(ProtocolError):
                protocol.integrate(self.expected)
            self.assertEqual(len(self.adapter.sends), 2)
            self.assertEqual(len(self.adapter.effects), 1)

    def test_uncertain_push_requires_reconciliation_before_review(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            protocol.dispatch()
            self.evidence(protocol)
            self.adapter.plans["push"] = ["timeout-after-success"]
            self.assertEqual(protocol.publish(self.expected), "waiting")
            with self.assertRaises(ProtocolError):
                protocol.review("demo-message", "demo-reviewer", self.expected, accepted=True)
            self.clock.advance(30)
            self.assertEqual(protocol.publish(self.expected), "evidence-ready")
            self.assertEqual(protocol.publish(self.expected), "evidence-ready")
            self.assertEqual(protocol.review("demo-message", "demo-reviewer", self.expected, accepted=True), "reviewed")
            self.assertEqual(protocol.integrate(self.expected), "integrated")
            self.assertEqual([op for _, op in self.adapter.sends], ["dispatch", "push", "integrate"])
            self.assertEqual(len(self.adapter.effects), 3)

    def test_denied_integration_never_retries(self):
        with Journal(self.path) as journal:
            protocol = self.reviewed(journal)
            self.adapter.plans["integrate"] = [Outcome("denied")]
            self.assertEqual(protocol.integrate(self.expected), "blocked")
            with self.assertRaises(ProtocolError):
                protocol.integrate(self.expected)
            self.assertEqual(len(self.adapter.sends), 3)
            self.assertEqual(len(self.adapter.effects), 2)

    def test_q04_repeat_timeout_after_success_no_duplicate_dispatch(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.adapter.plans["dispatch"] = ["timeout-after-success"]
            self.assertEqual(protocol.dispatch(), "waiting")
            for _ in range(3):
                self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(30)
            self.assertEqual(protocol.dispatch(), "acknowledged")
            for _ in range(3):
                self.assertEqual(protocol.dispatch(), "acknowledged")
            self.assertEqual(len(self.adapter.sends), 1)
            self.assertEqual(len(self.adapter.effects), 1)

    def test_timeout_after_merge_reconciles_without_duplicate(self):
        with Journal(self.path) as journal:
            protocol = self.reviewed(journal)
            self.adapter.plans["integrate"] = ["timeout-after-success"]
            self.assertEqual(protocol.integrate(self.expected), "waiting")
            self.clock.advance(30)
            self.assertEqual(protocol.integrate(self.expected), "integrated")
            self.assertEqual(len(self.adapter.sends), 3)
            self.assertEqual(len(self.adapter.effects), 3)

    def test_retry_only_proven_not_delivered_with_retry_after(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.adapter.plans["dispatch"] = [Outcome("not-delivered", 45), Outcome("not-delivered"), Outcome("applied")]
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(44)
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(1)
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(59)
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(1)
            self.assertEqual(protocol.dispatch(), "acknowledged")
            self.assertEqual(len(self.adapter.sends), 3)
            self.assertEqual(len(self.adapter.effects), 1)

    def test_retry_budget_and_q07_synthetic_owner_escalation(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.adapter.plans["dispatch"] = [Outcome("not-delivered")] * 3
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(30)
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(60)
            self.assertEqual(protocol.dispatch(), "blocked")
            self.clock.advance(120)
            self.assertEqual(protocol.dispatch(), "blocked")
            self.assertEqual(len(self.adapter.sends), 3)
            self.assertEqual(len(self.adapter.effects), 0)
            escalations = [event for event in journal.data["events"] if event["kind"] == "owner-escalation"]
            self.assertEqual(len(escalations), 1)
            self.assertIs(escalations[0]["synthetic"], True)

    def test_transport_loss_ambiguity_never_resends(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.adapter.plans["dispatch"] = [Outcome("unknown")]
            self.assertEqual(protocol.dispatch(), "waiting")
            for delay, expected in [(30, "waiting"), (60, "waiting"), (120, "blocked")]:
                self.clock.advance(delay)
                self.assertEqual(protocol.dispatch(), expected)
            self.assertEqual(len(self.adapter.sends), 1)
            self.assertEqual(len(self.adapter.probes), 3)
            self.assertEqual(len(self.adapter.effects), 0)

    def test_reconciliation_can_prove_not_delivered(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            key = protocol.key("dispatch")
            self.adapter.plans["dispatch"] = [Outcome("unknown")]
            self.adapter.probe_plans[key] = [Outcome("not-delivered")]
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(30)
            self.assertEqual(protocol.dispatch(), "waiting")
            self.clock.advance(30)
            self.assertEqual(protocol.dispatch(), "acknowledged")
            self.assertEqual(len(self.adapter.sends), 2)
            self.assertEqual(len(self.adapter.effects), 1)

    def test_persisted_restart_after_success_before_response(self):
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            key = protocol.key("dispatch")
            self.adapter.plans["dispatch"] = ["crash-after-success"]
            with self.assertRaises(RuntimeError):
                protocol.dispatch()
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.assertEqual(protocol.key("dispatch"), key)
            self.assertEqual(protocol.dispatch(), "acknowledged")
            self.assertEqual(len(self.adapter.sends), 1)
            self.assertEqual(len(self.adapter.effects), 1)

    def test_persisted_review_and_merge_restart(self):
        with Journal(self.path) as journal:
            protocol = self.reviewed(journal)
            self.adapter.plans["integrate"] = ["crash-after-success"]
            with self.assertRaises(RuntimeError):
                protocol.integrate(self.expected)
        with Journal(self.path) as journal:
            protocol = self.controller(journal)
            self.assertEqual(protocol.integrate(self.expected), "integrated")
            self.assertEqual(len(self.adapter.sends), 3)
            self.assertEqual(len(self.adapter.effects), 3)

    def test_corrupt_checkpoint_fails_closed(self):
        with Journal(self.path) as journal:
            self.controller(journal)
        wrapper = json.loads(self.path.read_bytes())
        wrapper["data"]["assignment"]["state"] = "integrated"
        self.path.write_text(json.dumps(wrapper), encoding="utf-8")
        with self.assertRaises(JournalError):
            with Journal(self.path):
                self.fail("corrupted checkpoint opened")
        self.assertEqual(self.adapter.sends, [])

    def test_writer_conflict_and_correlation_mismatch(self):
        with Journal(self.path) as journal:
            self.controller(journal)
            with self.assertRaises(JournalError):
                with Journal(self.path):
                    self.fail("second writer acquired lock")
        with Journal(self.path) as journal:
            with self.assertRaises(ProtocolError):
                self.controller(journal, message="different-message")
        self.assertEqual(self.adapter.sends, [])
