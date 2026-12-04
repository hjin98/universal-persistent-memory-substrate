**PASS — increment 16c-5, second repair of F-16C5R2-01**

4 December 2026. Reviewer: GPT-6 Astra, OpenAI family, independent of the repair author’s family. SSDP 7.2.1. Read-only review of `4df1974` → `d0d185c6c5fe7596e1b7bd09b6a992d7070815d4`, branch `upms-increment-16c5`. Shared tests and prior OpenAI-family reviews impose common-mode limits. No implementation acceptance is conferred.

**SERIOUS CHALLENGE: none.** F-16C5R2-01 is closed for the assembled backup path. The other four repairs stand; **the five repairs together PASS**.

All four supplied hashes match. Main-checkout authority matches D-208. Files remained unchanged.

| File | SHA-256 |
| --- | --- |
| `src/upms/db/migrations/0032_physical_custody.sql` | `0af40743d64dd59bbcee53f287af20fbd19944db9374c11eff0a4a3816fd43d4` |
| `tests/review_mutants.py` | `6bbcb042b8e70e9cb6e4f9ec706b363834136ff0e47bdab4a5c15f65e78488d8` |
| `tests/test_increment16c5_round2.py` | `0104e2dac17e1c251f5ff84487978ed41fe99cc5f137ff3446d8bf8b051cc116` |
| `tests/test_increment16c5_db.py` | `202b7d5f1fd55420cf1dd57ef1a2f782e0c05ee331624c568338fe242db36e70` |
| `src/upms/replica_backup.py` | `0ede5def14bbd5eb5d8b7d176cba5aa3b13e7cad07602128ec6b65f667b8ad3a` |
| `src/upms/committer.py` | `7bd7642d911e57330ba17e9ee0b74f6e4e619893f38584827823d878c3601c80` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16c5_Independent_3_Astra_Review.md` | `537e3d6ab64f31c7a9cc16f6ee0b2554c01af2cc20296e0db073d4d2d8fa368a` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16c5_Independent_4_Astra_Review.md` | `87593a2568855d3fbbf0ba55b59eb49b3c38100df0727fb09b423ca3e4c48211` |
| `AGENTS.md` — main checkout | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `workplans/active/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` — main checkout | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` — main checkout | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_34.md` — main checkout | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `.dev/runs/c16c5/test_increment16c5_round2.log` — main checkout | `3ff314c33c7fabc23f78d723bc059705a2c734e4a1fd4e04693e6b71c2e09dc1` |
| `.dev/runs/c16c5/test_increment16c5_db.PhysicalKeyExit.log` — main checkout | `638e62366af49e7ae3c2c5ce6a286970732195c25a7515483be94c3c4f55818e` |

**Repair assessment.** Authority: D4 0.77 §§12.6, 15; D3 6.34 §12.4.

`relfrozenxid` is **not invariably the removal cutoff**. PostgreSQL 16’s `copy_table_data` raises `FreezeLimit` to the old `relfrozenxid` when necessary. Nevertheless, this does not establish a false certificate for previously committed removals: a valid old freeze boundary already bounds surviving updater XIDs, including multixact members. An old boundary equal to `own` cannot conceal a surviving committed deletion below `own`; a newer boundary fails equality. [CLUSTER source](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/commands/cluster.c), [freezing invariants](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/access/heap/heapam.c).

The post-lock snapshot guard excludes completed later removals. Completion tracks child XIDs too, closing the older-parent/newer-subtransaction case. Conflicting unfinished writers prevent lock acquisition. Delayed feedback lowering a rewrite’s horizon is now reflected in its certificate check. [Transaction completion](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/access/transam/xact.c), [snapshot calculation](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/storage/ipc/procarray.c).

TOAST is rebuilt from retained parent tuples, rather than independently copying all old chunks; omitted parents do not preserve orphaned TOAST contents. [Heap rewriting](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/access/heap/rewriteheap.c).

**F-16C5R5-01 — Low, nonblocking: proof wording overstates the helper’s contract.** Location: `0032_physical_custody.sql:33–34,58–59`.

Concrete static trajectory: in an otherwise quiet READ COMMITTED transaction, clear a wrapped key, then invoke the helper. Its own deletion remains in progress; `CLUSTER` can retain that version while all twelve freeze values equal `own`. Thus “anything removed before the locks” is too broad. [Tuple-copy rules](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/access/heap/heapam_handler.c).

The actual backup path avoids this trajectory: `stage` calls the rewrite first, and `Committer._begin` changes only lease/position metadata. **Bounded repair:** correct the cutoff comment and document that certification covers prior committed removals, requiring no protected-row removals in the caller’s transaction. Reopen review if that call ordering changes.

The feedback test’s disabled early guard exercises the decisive rewrite/postcheck state, though not actual delayed network delivery. The base-backup test now places its reader before purge and checks retained bytes. Four mutant kills remain author-reported.

**Final disclosures.** No material correctness finding remains within the assembled path; one low documentation finding remains. Produced review evidence and reviewed synthetic test records; ran no tests or mutants. Inspected precommit logs contain a failed suite and a later focused pass, without sufficient source binding to certify candidate regression. Null envelope: SQL, caller ordering, PostgreSQL semantics and test design examined; live concurrency, physical backup execution and full regression unexamined. Materiality: truthful custody accounting. Variants: one candidate versus one baseline; static edge cases only, no held-out data; earlier selection history unknown. Tension search covered prior reviews, relevant D3/D4 clauses and semantic history; native issues unsearched. No D1/D2 scientific judgment relied upon; no new upstream tension identified.

