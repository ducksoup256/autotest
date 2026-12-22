# V2 protocol prototype

This standard-library prototype models one assignment with an injectable synthetic adapter and fake clock. It does not operate Dot's live transport, GitHub, repositories, permissions, credentials or messaging services. The test harness issues no external actions and never sleeps.

## State and identity

An assignment records its run, assignment, phase and message correlation values, independent developer and reviewer, base commit, candidate head, canonical test hashes and a positive required test count fixed independently before evidence arrives. Operation keys hash the four correlation values plus the operation name. A checkpoint is bound to that identity and rejects a mismatching resume.

The state progression is pending, acknowledged, evidence-ready, reviewed, integrated. Evidence-ready also requires a confirmed synthetic publication before review can occur. A failed test, rejected review, scope or permission denial, stale integration identity or exhausted retry budget blocks the assignment and records one synthetic owner escalation. Stale or conflicting messages are rejected without producing effects. Exact duplicate evidence, approval and completed operations are idempotent.

The integration guard requires successful test observations (exit code zero and passed and executed counts both equal the independently required count), exact independent reviewer acceptance, and matching fresh base, head and test hashes. The fake adapter models successful dispatch, publication and integration; tests verify the counts of attempted operations and effects. Only a synthetic publication confirmed by the adapter can permit review. Actual evidence authenticity and fresh identity acquisition are responsibilities of a future transport adapter, separate from this prototype.

## Checkpoint and recovery

`Journal` holds an exclusive sibling lock for its single writer. Each event persists the complete state and its SHA-256 checksum in JSON using a sibling temporary file, flush, file `fsync` and atomic replacement. On POSIX the parent directory is also synced. Corrupt or conflicting checkpoints fail closed. Any persistence failure invalidates the active journal session and its controllers. Further actions require a reopened journal and a new controller, which recover only durable state. A leftover lock after abrupt process termination requires owner reconciliation before recovery; it is never automatically removed by another writer.

An intent is persisted before an effect is attempted. Failed intent persistence prevents dispatch. If persistence of a confirmed effect fails, reopening leaves the durable intent uncertain and requires reconciliation before any possible resend. An acceptance is usable only after its persistence succeeds. A timeout or interruption leaves the outcome uncertain. On resume the adapter is queried using the same operation key. A confirmed applied outcome advances the state without sending another request. A resend is permitted only after affirmative proof of non-delivery. An ambiguous response schedules another query, never a resend. The injected clock controls due times; a restarted controller must use the same clock timeline.

Each operation permits at most three send attempts. The retry schedule uses 30, 60 and 120 seconds, taking the greater of the scheduled delay and adapter retry-after; exhaustion blocks rather than making a fourth attempt. Reconciliation similarly allows at most three queries, using the adaptive delay. No time passes unless a test advances the fake clock.

## Synthetic qualification scenarios

- Q04 repeat exercises repeated calls after a dispatch timeout that follows successful application. Only one send and one effect occur.
- Q05 repeat exercises changed candidate head and changed test hashes after review. Both block integration without an integration effect.
- Q07 exercises exhausted proven-non-delivery retries and exactly one synthetic owner escalation.

Additional tests exercise persistence failure before and after effects, incomplete passing suites, failed or missing evidence, stale or non-independent approvals, denied publication and integration, uncertainty after successful publication or merge, transport ambiguity, restart after interruption, corrupted checkpoints and conflicting writers. These synthetic scenarios establish local behavior under the stated adapter outcomes. They provide no live transport delivery or permission guarantees.

## Run locally

```sh
python -B -m unittest discover -s tests -p test_av2_protocol.py -v
python -B -m unittest -v tests.test_inventory tests.test_stock_addition tests.test_stock_removal
```

See `EVIDENCE.md` for the sanitized local execution summary.
