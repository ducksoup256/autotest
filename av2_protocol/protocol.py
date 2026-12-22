import hashlib
import re
from dataclasses import dataclass

from av2_protocol.journal import canonical


class ProtocolError(RuntimeError):
    pass


@dataclass(frozen=True)
class Outcome:
    status: str
    retry_after: int = 0

    def __post_init__(self):
        if self.status not in {"applied", "not-delivered", "unknown", "denied"}:
            raise ValueError("unsupported outcome")
        if type(self.retry_after) is not int or self.retry_after < 0:
            raise ValueError("invalid retry-after")


def identity(base, head, test_hashes, required_tests):
    if not all(re.fullmatch(r"[0-9a-f]{40}", value) for value in (base, head)):
        raise ProtocolError("invalid commit identity")
    if not test_hashes or any(not path or not re.fullmatch(r"[0-9a-f]{64}", value) for path, value in test_hashes.items()):
        raise ProtocolError("invalid test identity")
    if type(required_tests) is not int or required_tests <= 0:
        raise ProtocolError("positive independently required test count needed")
    return {"base": base, "head": head, "test_hashes": dict(sorted(test_hashes.items())),
            "required_tests": required_tests}


class Protocol:
    """Local protocol state machine. Adapter outcomes and clock are injected."""

    DELAYS = (30, 60, 120)

    def __init__(self, journal, adapter, clock, *, run, assignment, phase, message, developer, reviewer, expected):
        journal.require_usable()
        self.journal = journal
        self.session = journal.session
        self.adapter = adapter
        self.clock = clock
        if not all(isinstance(value, str) and value for value in (run, assignment, phase, message, developer, reviewer)):
            raise ProtocolError("missing correlation or actor identity")
        if developer == reviewer:
            raise ProtocolError("independent reviewer required")
        spec = {"run": run, "assignment": assignment, "phase": phase, "message": message,
                "developer": developer, "reviewer": reviewer,
                "expected": identity(expected["base"], expected["head"], expected["test_hashes"], expected.get("required_tests"))}
        existing = journal.data["assignment"]
        if existing is None:
            journal.data["assignment"] = {"spec": spec, "state": "pending", "evidence": None, "approval": None}
            journal.event("pending", spec=spec)
        elif existing["spec"] != spec:
            raise ProtocolError("checkpoint correlation or identity mismatch")
        self.record = journal.data["assignment"]
        self.spec = spec

    def _check_session(self):
        self.journal.require_usable(self.session)

    @property
    def state(self):
        self._check_session()
        return self.record["state"]

    def key(self, operation):
        correlation = {name: self.spec[name] for name in ("run", "assignment", "phase", "message")}
        return hashlib.sha256(canonical({"correlation": correlation, "operation": operation})).hexdigest()

    def _transition(self, state, **details):
        self.record["state"] = state
        self.journal.event(state, **details)

    def _block(self, reason):
        if self.state != "blocked":
            self.record["state"] = "blocked"
            self.journal.data["events"].append({"kind": "blocked", "reason": reason})
            self.journal.event("owner-escalation", reason=reason, synthetic=True)
        return "blocked"

    def dispatch(self, *, scope=True, permitted=True):
        self._check_session()
        if self.state != "pending":
            return self.state
        if not scope or not permitted:
            return self._block("scope or permission denied")
        return self._effect("dispatch")

    def evidence(self, message, submitted, *, exit_code, passed, total):
        self._check_session()
        if message != self.spec["message"] or submitted != self.spec["expected"]:
            raise ProtocolError("stale or mismatched evidence")
        value = {"identity": submitted, "exit_code": exit_code, "passed": passed, "total": total}
        if self.record["evidence"] == value:
            return self.state
        if self.state != "acknowledged" or self.record["evidence"] is not None:
            raise ProtocolError("unexpected or conflicting evidence")
        if type(exit_code) is not int or type(passed) is not int or type(total) is not int or total <= 0 or passed < 0 or passed > total:
            raise ProtocolError("invalid evidence counts")
        self.record["evidence"] = value
        if not self._passed_evidence(self.spec["expected"]):
            return self._block("tests failed or required test count not met")
        self._transition("evidence-ready")
        return self.state

    def _passed_evidence(self, current):
        evidence = self.record["evidence"]
        return bool(evidence and evidence["identity"] == current
                    and evidence["exit_code"] == 0
                    and evidence["passed"] == evidence["total"] == self.spec["expected"]["required_tests"])

    def publish(self, current, *, scope=True, permitted=True):
        """Simulate publication of the exact tested head before independent review."""
        self._check_session()
        if self.state != "evidence-ready":
            raise ProtocolError("publication requires passed evidence")
        if not scope or not permitted:
            return self._block("publication scope or permission denied")
        if current != self.spec["expected"] or not self._passed_evidence(current):
            return self._block("stale publication identity or incomplete evidence")
        return self._effect("push")

    def review(self, message, reviewer, accepted_identity, *, accepted):
        self._check_session()
        if message != self.spec["message"] or reviewer != self.spec["reviewer"] or accepted_identity != self.spec["expected"]:
            raise ProtocolError("stale or non-independent review")
        approval = {"reviewer": reviewer, "identity": accepted_identity, "accepted": accepted}
        if self.record["approval"] == approval:
            return self.state
        if self.state != "evidence-ready" or self.record["approval"] is not None:
            raise ProtocolError("review requires exact passed evidence")
        if not self._passed_evidence(accepted_identity):
            raise ProtocolError("review requires exact required test count")
        publication = self.journal.data["operations"].get(self.key("push"))
        if not publication or publication["status"] != "applied":
            raise ProtocolError("review requires verified publication")
        self.record["approval"] = approval
        if accepted is not True:
            return self._block("review rejected")
        self._transition("reviewed")
        return self.state

    def integrate(self, current, *, scope=True, permitted=True):
        self._check_session()
        if self.state == "integrated":
            return self.state
        if self.state != "reviewed":
            raise ProtocolError("integration requires independent acceptance")
        if not scope or not permitted:
            return self._block("integration scope or permission denied")
        approval = self.record["approval"]
        if (current != self.spec["expected"] or not self._passed_evidence(current)
                or not approval or approval["identity"] != current
                or approval["reviewer"] != self.spec["reviewer"] or approval["accepted"] is not True):
            return self._block("stale head, test identity or acceptance")
        return self._effect("integrate")

    def _effect(self, operation):
        self._check_session()
        key = self.key(operation)
        operations = self.journal.data["operations"]
        entry = operations.setdefault(key, {"operation": operation, "status": "ready", "attempts": 0, "probes": 0, "due": 0})
        if entry["status"] == "applied":
            return self.state
        if entry["status"] == "denied":
            return self._block("operation denied")
        if self.clock.now < entry["due"]:
            return "waiting"
        if entry["status"] == "unknown":
            if entry["probes"] >= len(self.DELAYS):
                return self._block("unresolved transport ambiguity")
            entry["probes"] += 1
            self.journal.event("reconcile", key=key, probe=entry["probes"])
            outcome = self.adapter.probe(key)
            return self._resolve(key, entry, outcome)
        if entry["attempts"] >= len(self.DELAYS):
            return self._block("attempt budget exhausted")
        entry["attempts"] += 1
        entry["status"] = "unknown"
        self.journal.event("attempt-intent", key=key, operation=operation, attempt=entry["attempts"])
        outcome = self.adapter.send(key, operation, self.spec["expected"])
        return self._resolve(key, entry, outcome)

    def _resolve(self, key, entry, outcome):
        entry["status"] = outcome.status
        if outcome.status == "applied":
            state = {"dispatch": "acknowledged", "push": "evidence-ready", "integrate": "integrated"}[entry["operation"]]
            self._transition(state, key=key)
            return state
        if outcome.status == "denied":
            self.journal.event("denied", key=key)
            return self._block("operation denied")
        if outcome.status == "not-delivered":
            delay = max(self.DELAYS[entry["attempts"] - 1], outcome.retry_after)
            entry["due"] = self.clock.now + delay
            self.journal.event("proven-not-delivered", key=key, due=entry["due"])
            if entry["attempts"] >= len(self.DELAYS):
                return self._block("attempt budget exhausted")
            return "waiting"
        delay = max(self.DELAYS[min(entry["probes"], len(self.DELAYS) - 1)], outcome.retry_after)
        entry["due"] = self.clock.now + delay
        self.journal.event("uncertain", key=key, due=entry["due"])
        if entry["probes"] >= len(self.DELAYS):
            return self._block("unresolved transport ambiguity")
        return "waiting"
