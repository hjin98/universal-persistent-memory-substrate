**NO-PASS — increment 16c-5, round-two repairs**

4 December 2026. Reviewer: GPT-6 Astra, OpenAI family. SSDP 7.2.1. Read-only review of `f169686159ab63abf407f864c1ec419dc9a1f27b` → `30d45de26fb5428316c6e06c2fe7d571fee62659`, branch `upms-increment-16c5`.

Independent of the repair author’s family; shares a family with the original increment and regression-test author. Shared code, tests and prior review impose common-mode limits. This review accepts no implementation.

**SERIOUS CHALLENGE: none.** One D4 correctness finding remains.

All seven supplied hashes match. Authority hashes match D-208. Authority files below are from the main checkout, except proposed D4 0.79 from `wt16cr`; that proposal remains unaccepted. Supporting implementation was inspected at the bound candidate commit.

| File | SHA-256 |
| --- | --- |
| `src/upms/cli.py` | `078eac1f1aa650f937b804622a141181c95da63b9b71cc07aefce80e0de15d0c` |
| `src/upms/db/migrations/0032_physical_custody.sql` | `de99c320d9279e2832159e9a9b92b261c393ae4c94c976ff3f23e45e6aed89bc` |
| `src/upms/lifecycle.py` | `d740ed743e19c794faf37e051d805e6d6dde44b65b6fb2ee5f6afb34d24b7ba2` |
| `src/upms/purge.py` | `ad58ba0a175c65dbeb50a89c8b29a693fee30cdfce07fb2c35a1c5d99abd055f` |
| `src/upms/restore.py` | `ed1d236581f6628f7370ab5cd654789fd74fe2be1c8b57987ed6faf9db58ef14` |
| `tests/review_mutants.py` | `4bb43d10e3eafbd9c5bd06fb5682c2fefd705ec1a3661eeb3cfd2b0a0b098a1f` |
| `tests/test_increment16c5_round2.py` | `e183c7c017c377a7dc27e0cd1fce7b5b2034f6289601a1ea5a0e2441c9b57494` |
| `AGENTS.md` — main checkout | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `workplans/active/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_79.md` — proposed | `ab13f7e63ffcba109a285e4f145b245d42468754a8e8ba18effb17e885459ebc` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16c5_Claude_Independent_Review_2.md` | `9109beacdf17d6abe24b29940673148eb51016781e139673cfc24c2d1128ad44` |
| `.dev/runs/c16c5/test_increment16c5_round2.log` — main checkout | `e91ded42c87e6eb65519ea1e6b98be8a6af80b6128345b0be508b9a40052e43b` |

**F-16C5R2-01 — Medium: the horizon predicate can certify a rewrite that retains deleted bytes.**

Location: `0032_physical_custody.sql:33–49`; consumer: `src/upms/replica_backup.py:488–509`. Authority: D4 0.77 §§12.6, 15; D3 6.34 §12.4.

Concrete trajectory, inferred from the candidate and PostgreSQL 16 source, not runtime-reproduced:

1. A physical standby uses `hot_standby_feedback` without a replication slot and holds a snapshot predating a purge.
2. Its primary walsender advertises an old `backend_xmin`, with no database association or assigned transaction ID. The database-filtered activity guard ignores it; no slot exists to trigger the slot guard.
3. The rewriting caller’s `backend_xmin = backend_xid` can nevertheless hold: PostgreSQL’s snapshot calculation skips processes without an assigned XID. Its removal-horizon calculation separately includes feedback affecting all databases. [PostgreSQL 16 process-array source](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/storage/ipc/procarray.c), [walsender source](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/replication/walsender.c).
4. `CLUSTER` retains recently-dead tuples, yet the function returns `true`. `_physical_rewrite` records an exclusion proof, allowing a later base containing removed keys or text to escape the corresponding custody accounting. [PostgreSQL 16 heap rewrite source](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/access/heap/heapam_handler.c).

A second counterexample defeats the claimed repeatable-read protection: caller A establishes a snapshot and XID `x` while alone; transaction B subsequently removes protected bytes and commits; A invokes the function. A’s xmin still equals `x`, so the check passes although the removal transaction is newer than the horizon. PostgreSQL retains such tuples. This is a direct SQL-call counterexample; the production committer’s serialization constrains that particular trajectory. [PostgreSQL 16 visibility rules](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/access/heap/heapam_visibility.c).

**Bounded repair:** account for database-independent feedback and all applicable slot horizons; enforce a fresh, fenced rewrite transaction whose horizon postdates the removals being certified. Alternatively, refuse proof where these conditions cannot be established. Add real PostgreSQL tests for slotless feedback and an already-assigned repeatable-read caller, checking physical retained bytes and subsequent backup classification—not merely the Boolean return.

**Other repairs and limits.** No additional material defect survived source tracing. Due attempts retain identities through exceptions and renew them after returned outcomes; canonical schedule-state checks prevent a second barrier. Startup resolution and restore containment constrain restart retries. Duplicate confirmations are rejected before the new resolution write. Staged correction text remains protected until the child has a canonical result; a pending child independently retains its own stage. The warning precedes confirmation.

The horizon guard can refuse indefinitely under sustained activity. Backup construction then continues without exclusion proof and keeps custody conservative; this is a recorded operational limit, not evidence of unsafe deletion.

**Evidence and closure.** The warning test passed when its unchanged test class was loaded separately against the real CLI. Normal module loading failed because imported fixtures require a writable temporary directory. No PostgreSQL tests or mutants ran. The inspected run log reports 39 passing tests; the stated 543 passes and four caught mutants remain author-reported. Files remained unchanged. Repair 2 lacks closure; the remaining four have bounded source-review support.

**Final disclosures.** Material finding: F-16C5R2-01; no scientific finding. This work produced review evidence, ran one isolated assertion and reviewed reported realized test results. Null envelope: five repairs and their immediate recovery/custody consumers examined; physical backup execution, concurrency, deployment scale and the full suite unexamined. Materiality rests on truthful copy accounting and retained-data safety. Variants: one candidate against one baseline; no implementation variants or mutants executed, no held-out data used; prior development selection history is unknown. Tension search covered the bound prior review, relevant D3/D4 clauses, tests and semantic-history terms. Native issues were not searched. No D1/D2 scientific judgment was relied upon; no new D1/D2 tension was identified.