# UPMS Slice 1a-core Increment 7 and P-8 Probe Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The supplied invocation identifies GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex, read-only inspection; no subagents.  
**Date:** 21 November 2026, America/Chicago.  
**Governing method:** No task `protocol_version`; repository default SSDP 7.2.1 applies. Software-design and software-implementation review skills used.

This is outside-family review of the stated Claude-authored implementation. It is not blind and supplies no additional model-family independence from earlier Astra reviews. No tests, mutants, probes or product code were run. No files were modified.

## 1. Files and hashes

All **28 supplied hashes matched**, including on the final recheck.

**Observed HEAD:** `57cfe6e707caaa28a83a81df5e184197da5d97a7`  
**Increment predecessor:** `d6d130a8292956ecb3b957d20820d462fdd98b7b`  
**P-13 implementation binding:** `f6de58cca308cf4764faa4ef9baa115e957c16ef`

Paths are repository-relative. `active/` below means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `63ca3044d46227f28511484a49fe9b969d57791cac31832e9218f941f8ebcc22` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `active/UPMS_Owner_Decision_P13_Counts_For_Gate0_2026-11-21.md` | `3bbcd25aeb5cf2fce3b432e736c98119da6ec2674cd9476dd9e065ff12fe8f48` |
| `active/UPMS_Slice_1a_Core_Increment_6a_Fourth_Repairs_Astra_Review.md` | `6161f623420511b148517058af8e7db3cf446bf10c2fee31f2585f5f42ca8ed8` |
| `src/upms/README.md` | `f7f5cca4996ef0f357fba838b7129fe130b3735e4fc2585ff876ee62ae74b363` |
| `src/upms/keys.py` | `d6c6217ec22fbc42b31f6073ebd5c05e5e3792a68dfd98ad8bcaa232e537baa3` |
| `src/upms/db/migrations/0005_scope_keys.sql` | `a072cd6e44b34a869962dd2475f69b06ae2919d6ebb25886cdc79356ad76266d` |
| `src/upms/db/migrate.py` | `55e52983c78ffc38f1f70e922b69f4a690d3ccf59f7be47194deab86b9b278fa` |
| `src/upms/crypto.py` | `7ea7aa306ed26acc56330a6b6eb2d4d20dc448ae813d259b5aca84689052cf43` |
| `src/upms/capture.py` | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` |
| `src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/backup.py` | `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87` |
| `src/upms/release.py` | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` |
| `tests/test_keys.py` | `464ded0df26421d3f8c1ed5f4e139599ab7ef85b08645bf05883e14bfcfb1855` |
| `tests/test_migrate.py` | `0080413b05e281e750527151393b6153bef0726a93ee445913b400011130633a` |
| `tests/README.md` | `47974be5af6522c4a5cae1f66282e5d53aadbef8e6efcab8ace6308dccd9f09c` |
| `tests/review_mutants.py` | `bac98231c978603b9e4d3a200415d411220fd14f7c7d43435de41e9fbb332c80` |
| `tests/review_mutants_result_increment_7.md` | `800dbd85871b36d8802187ae6f65698ebebc84a88989aa9e026b6d45d748982a` |
| `probes/gate0/p8_kms.py` | `a214bf85352cdcfaf1bd8e6fcacb264a18403d8821687e77b876f91405d23bcd` |
| `probes/gate0/test_p8_kms.py` | `a646236385cb4d226633fbc6365718b3e1499600abf252fef90391c8ad55b8f8` |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` |
| `probes/gate0/README.md` | `d31fd37c845780aa2d8670c4a0bf14ed7c4ed2886de4eda58a0e2a307861aef0` |

Additional authority, evidence and tension-record bindings checked:

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `active/UPMS_Gate0_Probe_P13_Full_Profile_0_60_2026-11-21.md` | `b0a1f52778243d933a542bb63fb47f78658b3ef79d42ab74c216a800e5b86819` |
| `probes/gate0/results/p13_full_0_60.json` | `7f87a98e39fa13f44c15bbb3ac93f26fb80a70d483b3efae1b1915be739d4d69` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |

The independently recomputed source-tree digest matches the mutant report:

`4458c8b8888f18fafc63e8eb9a951e29b887bcc8df9f5e0d9d083255dba829ed`

## 2. SERIOUS CHALLENGE

**No new Serious Challenge to accepted D1, D2, D3 or D4 authority is established.**

The material defects below are failures of implementation composition and evidence discrimination under coherent requirements: inventory every recoverable copy, preserve archive holders, and compare the searched population with that inventory.

D4 §23 permits SQL layout and internal APIs. A supporting canonical scope-version table does not, by itself, require a D4 specification revision. Likewise, deriving archive-copy entries from their existing authoritative owner can faithfully realize a logical inventory contract. Neither permission excuses missing copies.

D-147 supports honest limits and simpler implementations. It does not authorize silently weakening ratified P-8’s pass condition.

## 3. Findings

All counterexamples below are **source-derived trajectories**, not executed reproductions. Findings are asserted by this reviewer; their status is open.

### F-I7P-01 — High, blocking: an aborted rotation can leave recoverable wrapped forms outside the inventory

**Locations:** `src/upms/keys.py:83–85, 99–117, 127`; `src/upms/README.md:184` (I-62); `tests/test_keys.py`, `test_rotation_with_the_kms_unavailable_changes_nothing`.

**Concrete counterexample:**

1. The scope has at least two inventoried keys under version V1.
2. Rotation creates V2 durably in the local store.
3. The first iteration unwraps a key, wraps it under V2, and executes its `UPDATE`.
4. A later iteration’s unwrap raises `KmsUnavailable`.
5. The canonical transaction rolls back. Its committed inventory still describes V1; no committed `scope_key_version` row records V2.
6. V2 remains in the local store. The first iteration’s new wrapped form can remain in PostgreSQL’s aborted row/WAL material.

SQL rollback establishes logical invisibility, not physical removal of the attempted updates. PostgreSQL documents the persistence of aborted changes under MVCC and WAL’s physical recovery role. [PostgreSQL WAL/MVCC description](https://wiki.postgresql.org/wiki/Operations_cheat_sheet#WAL), [PostgreSQL 16 WAL documentation](https://www.postgresql.org/docs/16/wal-intro.html).

The remaining wrapping key and ciphertext constitute a recoverable copy, but `inventory_copies()` reads only committed history and cannot name it. I-62’s statement that the abandoned version was “never used for a wrap” is directly contradicted by this execution order.

The outage test patches **every** unwrap to fail, so failure occurs before the first updated row. It establishes logical rollback for that stimulus, not completeness after a partially performed rewrap.

**Bounded repair:** Account for failed-rotation wrapping material until its fate is established. An unused candidate wrapping key may be removed only after a positively established abort and absence of committed references; interrupted cleanup needs a recoverable completion path. Unknown commit outcomes must not trigger destructive cleanup. Preserve inventory coverage while a candidate remains usable. Add a failure after at least one successful wrap and SQL update, and correct I-62.

Moving all cryptographic calls before the updates would reduce this particular window but would not, alone, address a later SQL failure or interruption.

### F-I7P-02 — High, blocking: the build-to-publication gap permits destruction while a staging archive holds the key

**Locations:** `src/upms/archive.py:419–425`; `src/upms/backup.py:1418–1455`, especially publication at line 1452; `src/upms/keys.py:175–184, 256–264`.

**Concrete counterexample:**

1. Enable archives, with no previously published archive holding V1.
2. Build archive A while V1 is live. A contains the V1-wrapped data keys and V1 itself, encrypted to the recovery key.
3. Pause the writer after `archive.build()` returns, before `publish()` records the target copy.
4. `archive.build()` has already deleted its pin and released the pin lock. A still exists in staging.
5. Rotate V1 to V2.
6. Destroy V1. No current inventory row cites it, no build pin remains, and no `backup_inventory` row yet represents A.
7. Destruction succeeds although A is a recoverable copy holding V1. The writer can subsequently publish A.

The inventory also omits A during this interval. The archive’s self-contained keys preserve its readability; this finding does **not** claim payload loss. It defeats the stated destruction eligibility and complete-copy claims.

The real-pin test stops inside the build, where the pin is still present. It does not cover transfer of responsibility from the build pin to the copy inventory.

**Bounded repair:** Give the existing archive lifecycle continuous ownership of this interval. For example, retain protection until every surviving staging/target copy is represented or removed, or serialize destruction against the existing whole-writer lifecycle with defined handling of leftover staging. An enforced, explicitly narrower no-overlap mode is another possible bounded implementation choice. Merely checking the build pin again leaves the same ownership gap.

### F-I7P-03 — High, blocking: expired cached keys remain recoverable but disappear from the inventory

**Locations:** `src/upms/crypto.py:263–284`; `src/upms/keys.py:252–255`; `probes/gate0/p8_kms.py:378–379`.

**Concrete counterexample:**

1. Unwrap a key into `KeyCache`.
2. Leave that key untouched for more than 60 seconds.
3. Its `_Cached.key` remains in `_entries`. `held()` returns `None` without removing it.
4. `inventory_copies()` omits the cache copy.
5. P-8 also uses `held()` to “find” cache copies, so both sides omit the same retained key.

`purge_expired()` exists, but no production caller was found in `src/upms`. Accessing another key does not remove this entry.

The serving rule can still refuse use of this expired entry. That is different from the inventory’s promise to list **every recoverable copy**.

**Bounded repair:** Separate physical cache occupancy from eligibility for reuse. The inventory’s introspection must report retained entries, including expired entries until removed. Test the search independently of the inventory helper. This needs no claim about zeroizing every Python allocator remnant; a key still strongly referenced by the cache itself is sufficient.

### F-I7P-04 — High, blocking for P-8: the comparison can pass with missing or unexplained copies

**Locations:** `probes/gate0/p8_kms.py:363–367, 391–437`; `probes/gate0/test_p8_kms.py`, `test_compare_classifies_each_place`.

**Concrete counterexamples:**

- **Missing historical form:** Start with the comparison test’s successful fixture. Remove the `database_files` result and remove the archive entry from both `found` and `listed`. Keep historical wrapped form `a` listed and recorded in `forms`, and current form `b` found in the live table. `compare()` returns no missing or unlisted copies although no searched place contains `a`. Its missing checks cover only the current form, archives and cache. The test explicitly skips the `database_files` removal.
- **Additional invented history:** Add a noncurrent wrapped entry `c` to `listed`, without any corresponding form or search hit. The comparison still passes: `set(forms) - listed_forms` checks only the opposite direction.
- **Header findings ignored:** For database and PostgreSQL-file results, the comparison extracts only `form:` hits. A header-only result has an empty `forms_hit` set and passes the subset check. A retired header accompanying the current form in the live table is likewise not assessed.
- **Extra form inside a listed archive:** A listed archive passes once its expected wrapper’s form is present. Additional unexpected forms in that archive are not rejected.

These defeat the docstring’s bidirectional comparison and profile P-8’s “none is missing from the search” condition.

**PostgreSQL interpretation:** Including heap and WAL material is appropriate. It is reasonable to group legitimate physical representations under a documented database store. It is not sound to turn **every file under PGDATA** into an automatically authorized location for any listed form, discard the file identities, ignore header findings, and omit reverse checks. F-I7P-01 also shows why aborted forms matter.

**Bounded repair:** Compare explicit copy identities and classified locations in both directions. Retain enough location information to distinguish expected heap/WAL representations from unexplained files. Assess every identifier/header candidate; unresolved candidates must remain unresolved rather than silently passing. Distinguish historical metadata from a claim that a recoverable copy currently exists. Add the four negative fixtures above.

The probe also needs independent cache occupancy inspection under F-I7P-03. Its current use of the same helper on both sides is not an independent search.

### F-I7P-05 — Medium, blocking for a full profile-bound P-8 result: the local fixture omits the bound cloud-copy population

**Locations:** profile 0.60 §3.5 and §6 P-8; `probes/gate0/p8_kms.py:118–123, 313–336, 493–521`.

**Concrete counterexample:**

Under the bound two-target profile, A1 exists both locally and on Google Drive. A later archive replaces its local copy, while the cloud copy remains current, unreachable or provider-held with `may_exist=true`. The old scope key must remain protected by that holder.

The probe creates only a local target. Its destruction check instead requires the old version to be destroyed immediately after that local A1 is replaced. It neither creates nor searches the cloud holder, and cannot discriminate its omission from the inventory.

**Disposition on the user’s question:** A local target is sufficient to demonstrate searching a decrypted archive in a **local library fixture**. It is insufficient, by itself, to establish the complete search over the pilot’s bound target population. P-13 and P-14 do not supply the missing per-key inventory comparison.

**Bounded repair:** Either cover the bound target classes and their retained-copy states, reporting inaccessible copies honestly, or label this a local supporting experiment and obtain an explicit owner decision on its limited Gate 0 applicability. D-174 is such a decision for P-13 only; it does not transfer to P-8. This review authorizes no cloud operation.

### F-I7P-06 — Low, nonblocking: a deferred destruction does change canonical coordination state

**Locations:** `src/upms/keys.py:181–187`; `src/upms/committer.py:327–339, 367–376`; `src/upms/README.md:185`.

**Concrete counterexample:** Call destruction on the live version. The callback returns `deferred`, but `Committer.internal()` commits `_begin()`’s tenant-position increment and lease renewal.

**Bounded repair:** Say “changes no key, key-version state or copy inventory” rather than “changes nothing,” unless a completely mutation-free refusal is intended. No new mechanism is needed for the narrower, accurate statement.

## 4. Readings and F-I7-01

| Item | Disposition |
| --- | --- |
| **I-61** | **Supported as delegated D4 representation.** SQL layout and internal APIs are delegated by §23; recording scope-key lifecycle metadata canonically is consistent with §15 and archive recovery. No D4 revision is required solely to add this supporting table. Bootstrap, migration and older-schema backfill are coherent by inspection. Actual schema-4 archive restore remains untested in the submitted evidence. |
| **I-62** | **Partially supported; not acceptable as written.** The successful canonical rewrap and capture recheck are sound within the inspected writer paths. Data keys remain unchanged. The failed-rotation statement is false under F-I7P-01. “Commits nothing” describes logical canonical rollback, not absence of new recoverable physical material. |
| **I-63** | **Not established for the composed archive lifecycle.** The live-version, current-reference, current-key-reference and registered-archive checks are sensible. Creation/retirement cut intervals correctly distinguish pre- and post-rotation registered archives. F-I7P-02 leaves a surviving staging holder outside those checks. F-I7P-06 qualifies “changing nothing.” |
| **I-64** | **Supported for the explicit library completion path, conditional on correct eligibility.** Canonical-first ordering leaves a retryable destruction intent; removal is idempotent, and named secrets are refused. `complete_destructions()` can finish the modeled `KmsUnavailable` interruption. Automatic startup completion is explicitly unimplemented. This is not general filesystem-failure or process-recovery qualification. |
| **I-65** | **Representation choice supported; completeness claim rejected.** Derivation from `backup_inventory` avoids competing copies of archive lifecycle state and can faithfully realize §5.2’s logical inventory. The present implementation misses failed-rotation material, staging holders and expired-but-retained cache entries. Historical wrapper metadata also needs to be distinguished from observed or possible recoverable copies. |
| **I-66** | **Supported within its declared partial scope.** Unavailable unwraps follow the existing refusal path, and release-right fencing does not require KMS access. P-8 manually drops the cache entry, so that observation proves the helper behavior, not wiring of a future deletion barrier. Full KMS-1, including deletion barriers and incomplete purge reporting, remains unestablished. |
| **F-I7-01**, the multi-tenant archive finding at `src/upms/README.md:177` | **Confirmed by inspection; open, nonblocking for this one-tenant pilot.** Whole-schema dumping and tenant-filtered key export disagree for multiple tenants. Low priority is defensible only within the explicit one-tenant boundary; multi-tenant archive support must not be claimed. Before admitting a second tenant, either enforce one tenant per supported archive instance or implement complete tenant-consistent export/restore. Moving the test to another database scopes the test; it does not repair the defect. This identifies the new archive finding, not the older reused F-I7-01 identifier elsewhere in the README. |

## 5. Increment 7 decision

**NO-PASS for increment 7 within its stated scope.**

The decision rests on concrete counterexamples F-I7P-01 through F-I7P-03. Complete recoverable-copy inventory and safe destruction eligibility are expressly claimed by this increment; these findings do not depend on unimplemented data-key purge, a daemon, an online replica or a qualifying KMS.

The following positive properties survived inspection:

- Rotation reads and changes canonical state under the committer fence, whose row lock serializes canonical commits.
- The rewrap query covers every non-destroyed inventory row under the old reference without restricting key kind.
- Capture rechecks the wrapper inside its transaction. The other existing key-creation path, `Txn.unit_key()`, reads and wraps inside that fenced transaction.
- Successful rewrap preserves the data key and consequently does not require payload re-encryption or cache invalidation.
- Destruction checks the live pointer as well as lifecycle state and current inventory references.
- Registered archive copies use `may_exist`, rather than treating replacement alone as proof of disappearance.
- Named secrets are rejected by the local-store removal operation.
- The modeled post-canonical removal failure has an explicit completion function.

I found no concrete trajectory in those successful fenced paths that commits a capture under a retired wrapper or permanently loses its payload. That bounded result does not cure the copy-accounting failures.

## 6. P-8 decision

**The submitted P-8 probe is not fit for one run as the profile 0.60 P-8 run of record.**

F-I7P-04 permits false passes independently of the implementation defects. F-I7P-03 defeats the cache comparison, and F-I7P-05 limits profile applicability.

Useful existing parts include real capture, fresh-cache unwrap and payload opening, successful rotation, registered local-archive destruction deferral, old-wrapper refusal after removal, explicit destruction completion, release-right fencing, and search of decrypted archive parts.

The probe’s local work-directory and cluster-cleanup design is suitable for a disposable experiment within its stated interruption limits. That operational suitability does not establish oracle suitability.

Before a run of record:

1. Resolve the increment’s recoverable-copy failures or explicitly reduce its supported scope without claiming the omitted requirements passed.
2. Repair the bidirectional comparison and independent cache search.
3. State and settle the target-population boundary.
4. Bind the revised probe and applicable evidence to their new hashes.

Retaining a qualified local supporting run is preferable to labeling its missing surfaces as a full P-8 pass.

## 7. Tests, mutants and regression

### What the submitted evidence supports

The source-tree digest matches the recorded 327-test control and 14-mutant campaign. I inspected the mutant edits, intended-test mapping and reported failures. The report records all 14 as killed by at least one intended test. I did not reproduce those outcomes.

The tests provide useful evidence for successful rewrap, capture’s prewrap race, current-holder guards, registered-archive retention, a real pin during a build, explicit completion after a modeled removal failure, named-secret refusal, and restore of an archive containing schema-5 version rows.

They do **not** establish the full breadth of the mapping:

- The during-rewrap outage fails the first unwrap; it does not examine partially written aborted forms.
- Pin tests do not cover the build-to-publication handoff.
- Cache tests cover a fresh entry, not an expired retained entry.
- The exercised inventory is principally unit-data keys at data-key version 1; all-kind/all-version behavior has stronger source support than fixture coverage.
- The backfill test deletes and restores a row; it is not an end-to-end schema-4 archive restore. `tests/README.md` correctly discloses that limitation.
- The five probe tests discriminate a stray instance file and archive omissions, but explicitly leave historical PostgreSQL-form absence untested.
- The simulated removal failure is not a process-kill or durability-fault experiment.

The claimed small smoke run and test totals remain author-reported evidence. Green controls and killed selected mutants do not contradict the counterexamples above.

### Increments 1–6a and D-174

I compared the changed implementation against both `d6d130a` and the P-13 code binding `f6de58c`. The supplied context modules `committer.py`, `archive.py`, `backup.py` and `release.py` are unchanged from the increment predecessor.

The significant new interaction with earlier increments is **F-I7P-02**: an existing archive lifecycle is now composed with a newly available destructive operation. Unchanged archive source does not make that composition safe.

I found no specific regression in increment 6a’s credential-replacement rules. The new restore branch backfills scope versions before key import and credential replacement; it does not bypass the loading state or the existing credential boundary.

**D-174 remains a valid owner decision about its pinned historical run.** Its record and JSON hashes match, and the JSON reports all 20 checks true. That run did not exercise scope rotation/destruction or schema-5 migration/backfill. It cannot qualify those additions.

The current findings do not establish that the earlier P-13 run was false or that its no-rotation workload is now broken. Therefore I do not recommend withdrawing D-174 or automatically repeating the full cloud envelope. After repair, focused evidence should cover the new archive/destruction composition, schema-5 round trips and a real schema-4 archive restored by the new code. Any broader P-13 applicability claim must retain its original limits and account for the changed code.

## 8. Findings, realized results, variants and tension search

**Material findings:** F-I7P-01 through F-I7P-05 are material to implementation or P-8 acceptance. F-I7P-06 is documentary. F-I7-01 remains an acknowledged, out-of-pilot implementation limitation. No additional scientific-domain finding was established.

**Realized results:** I produced and ran none. I reviewed the recorded mutant outcomes, the author’s reported tests/smoke run, and the retained P-13 record and JSON. This review prepares gate-relevant evidence but is not a probe result. Material areas not examined empirically include physical recovery of aborted tuples, crash timing, cache retention over elapsed time, cloud retention, envelope rotation latency, schema-4 archive migration and actual KMS/filesystem outages. Materiality was assessed against D4 §§5.2, 14.5 and 15, R11 and profile P-8.

**Variants:** I reviewed one submitted implementation/probe candidate, compared it with two historical commit bindings, and inspected 14 author-defined mutant variants plus their control. These are not 15 independent confirmations. The probe tests supply additional negative fixtures; my counterexamples are analytical trajectories, not additional executed trials. I made no candidate changes and selected no survivor after execution. The author’s complete development/search history is unavailable, so these counts are not a total experimentation count.

**Fresh tension search beyond earlier reviews:** I searched local `workplans/active/` decision, ratification, finding and closure records, implementation/test documentation and `history/SEMANTIC_EVOLUTION.md`. Search terms included current and predecessor D1/D2 identities—D1 1.22/1.20 and D2 1.11/1.7—plus F-39, F-45, F-53, SC-P6-01, R11, key/rotation/recovery terms and the retained TE-R11, TE-R17, V4-12 and V4-15 identifiers. I read the current owners’ scope/open-question sections and checked the relevant ratification bindings. I did not conduct a new exhaustive audit of every historical review.

The relevant recorded states remain:

- **TE-R11, TE-R17, V4-12 and V4-15:** the Astra closure ledger, bound to core 6.25 and its parents, records them open for type-specific propagation, capability-transfer obligations, terminal warrants and SSDS vocabulary. Current core 6.29 and D1 1.22 retain the corresponding deferred boundaries. They are not closed by this review.
- **R-19/R-20 and F621-01:** the older ledger records open obligations; the later item-closure record and current core record subsequent dispositions. I used that chronology as recorded, not as permission to infer blanket closure.
- **F-D122-01 and F625-01:** the ratification records retain these as editorial debts concerning predecessor labeling and a D2 unit cell. Their recorded dispositions remain attached.
- **SC-P6-01:** the core/D2 ratification records an accepted-authority answer while retaining operational closure. This key review supplies none of that operational evidence.
- **Language-tagging cost:** Claude’s 19 November finding remains open against capture implementation and latency qualification. Its single-host synthetic observations and proposed remedies remain qualified. Increment 7 does not resolve it.
- **F-P13S1-RUN-01 and F-P13F-RUN-01:** Claude’s P-13 record retains the download-timeout margin and lost earlier hook-occurrence findings. D-174 does not close them.

These records’ asserters are the named Claude author or Astra reviewer in their contents; recording accounts do not independently establish human authorship or disposition authority.

Native GitHub issues were **not queried**, and no local issue mirror or initialized PEM was found. That is a search-coverage limit. Within the searched local material, I found no additional recorded D1/D2 tension specifically defeating the key-lifecycle contract relied on here. The new findings route to D4 implementation and evidence; they do not amend D1 or D2.

This record grants no implementation acceptance, KMS qualification, per-unit-erasure claim, Gate 0 passage or deployment authority.

