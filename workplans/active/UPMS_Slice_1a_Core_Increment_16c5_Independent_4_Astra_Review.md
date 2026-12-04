**NO-PASS — increment 16c-5 repair review**

4 December 2026. Reviewer: GPT-6 Astra, OpenAI family; independent of the repair author’s family. SSDP 7.2.1. Read-only review of `30d45de` → `4df19749a726a4b014eff808816329e11b45f07d`, branch `upms-increment-16c5`. Shared source, tests and prior OpenAI-family review impose common-mode limits. This review accepts no implementation.

**SERIOUS CHALLENGE: none.** F-16C5R2-01 remains open. The four earlier passes stand; the five repairs together receive **NO-PASS**.

All three supplied hashes match. Governing documents below were checked in the main checkout; D-208 binds the verified D4/D3 hashes.

| File | SHA-256 |
| --- | --- |
| `src/upms/db/migrations/0032_physical_custody.sql` | `21efd5813be10c2e16f2f991d165737e87086f87dfe36c98636ff3facfdd247d` |
| `tests/review_mutants.py` | `386c3644305cca5df08ecb3c3402eb888eedfdebf2b5df39dc2188cfb1136eb8` |
| `tests/test_increment16c5_round2.py` | `79fd3b5e24e8033bb8e9db99ca4eb32b71ef6136188e3e3134da214958bf9b7d` |
| `src/upms/replica_backup.py` | `0ede5def14bbd5eb5d8b7d176cba5aa3b13e7cad07602128ec6b65f667b8ad3a` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16c5_Independent_3_Astra_Review.md` | `537e3d6ab64f31c7a9cc16f6ee0b2554c01af2cc20296e0db073d4d2d8fa368a` |
| `AGENTS.md` — main checkout | `af69fa7430787541bcac1d455a9683c01564a4f0a9c57261cbe4ed20fa431f5b` |
| `workplans/active/UPMS_Owner_Ratification_D207_Package_2026-12-03.md` | `ebaf42714532f18198b534394ca44f55d1fd9afa1869d4b970a19b8209d166f0` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |

**F-16C5R2-01 — Medium, D4 correctness: delayed feedback escapes the check-to-rewrite boundary.**

Location: `0032_physical_custody.sql:35–66`; consumer: `src/upms/replica_backup.py:488–509`. Authority: D4 0.77 §§12.6, 15; D3 6.34 §12.4.

Concrete trajectory, established by source tracing, not runtime reproduction:

1. A slotless standby holds a snapshot predating a committed purge. Its initial feedback is delayed; the primary walsender still advertises no horizon.
2. A fresh READ COMMITTED caller acquires all twelve table locks and passes both guards. No competing primary transaction exists.
3. After the guards, before the first `CLUSTER` obtains its cutoff, the walsender receives the old feedback and sets its `xmin`. Table locks do not serialize this update. PostgreSQL explicitly permits feedback to move the horizon backwards. [PostgreSQL 16 walsender](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/replication/walsender.c).
4. `CLUSTER` separately computes its removal cutoff, now including that feedback, and copies recently-dead tuples. The function nevertheless returns `true`, and its consumer records an exclusion proof for a later base that can retain removed bytes. [Cutoff computation](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/commands/cluster.c), [horizon calculation](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/storage/ipc/procarray.c), [tuple copying](https://raw.githubusercontent.com/postgres/postgres/REL_16_STABLE/src/backend/access/heap/heapam_handler.c).

**Bounded repair:** bind certification to the actual cutoff used by every rewrite, or verify absence of obsolete protected tuples in rewritten heap/TOAST storage while retaining the locks. Refuse proof when that cannot be established. Another sampled precheck alone is insufficient. Add a deterministic delayed-feedback or reconnection test spanning this boundary, checking retained bytes and backup custody classification.

The new tests cover already-visible feedback and older callers; they do not exercise this interleaving. The isolation and later-transaction guards address the prior caller counterexample. A connected standby is not categorically excluded: a quiet, caught-up instance can satisfy the predicates. Indefinite refusal under sustained load remains the stated limit.

**Final disclosures.** Material finding: F-16C5R2-01 remains; no scientific finding. Produced review evidence and reviewed author-reported synthetic test outcomes; ran no tests or mutants. The reported 8 and 225 passes and two caught mutants remain unverified. Null envelope: guards, lock ordering, PostgreSQL horizon/rewrite semantics and immediate proof consumer examined; runtime concurrency, physical backups and full regression execution unexamined. Materiality is truthful custody accounting. Variants: one candidate against one baseline; static counterexample trajectories only, no data selection; earlier development selection history unknown. Tension search covered local prior reviews, relevant D3/D4 clauses and semantic-history terms; native issues were not searched. No D1/D2 scientific judgment was relied upon; no new D1/D2 tension identified.