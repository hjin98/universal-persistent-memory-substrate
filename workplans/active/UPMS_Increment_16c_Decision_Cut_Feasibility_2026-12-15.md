# UPMS 16c predecessor decision-to-row feasibility

15 December 2026 · Codex (OpenAI, AI) · Synthetic disposable PostgreSQL fixture.

This is a partial witness for the ratified D3 0.3 rule and proposed 0.14 gate A. It uses the exact schema-44 predecessor at `314044e5a5db183f9573f5e07badc3628a2ce63a`, archived from Git, and the existing local PostgreSQL 16 test envelope. The predecessor's ordinary backup path wrote a verified archive. A read-only transaction joined the authenticated operation and decision positions to their canonical idempotency rows. It checked operation, principal, keyed request binding, outcome, result ID and applicable commit position and used the actual result reader. The test made no upgrade attempt.

| Fixture | Observation |
|---|---|
| As verified by the ordinary archive writer | Canonical cut 12, ten frames, five matching commit decisions and readable results. |
| After a logged operation interrupted before its commit and resolved by the predecessor after a conflicting revision | Canonical cut 13, twelve frames, the same five commits and one actual void with its matching idempotency row and readable error receipt. The harness supplied the conflicting revision through the SQL fixture control used by predecessor `ReplayDecisions`. |
| Authenticated void with its idempotency row missing | A rollback-only deletion of that row changed the result to `required_decision_row_absent` while leaving the byte-identical original log. The prior observations were recovered after rollback. |

The fixture admitted one realized void history. It neither estimates eligibility across stored instances nor checks a disposition history, role/ACL reconstruction, log field erasure, fully deployed capture, latest-position provenance after migration failure, copy custody or recovery publication. Its checker provides a feasibility witness rather than a product gate. The selection was fixed before the run to cover the existing ordinary archive, one recorded void and its missing-row counterfactual. Any final gate must use the real upgrade entry point and independently observe the original receipt and output custody state.

Local evidence in `.dev/wip/i16c/r14/` includes `decision-cut.sh` (`7a74241c2fedd2fe8f82c40161eded7293457cadf28343b21d2fa53c2e8da9d9`), `decision-cut.py` (`d303bd824bd207ea99715d3d96164d884717ae5c210b133e8f9ea36a72085cb8`) and `decision-cut.log` (`93bfc49c919f9556075f0028c59d676fd71444551e363dc950ca38b67f46ad31`).
