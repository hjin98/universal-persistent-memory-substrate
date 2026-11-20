# UPMS Slice 1a-core Increment 6a Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The requested invocation identifies GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex; read-only repository inspection; no subagents.  
**Date:** 20 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-design independent implementation-review skill used.

This is outside-family review of the stated Claude-authored repairs. It is not blind and shares documentary dependencies and model-family limitations with the preceding Astra review. Counterexamples below are source-derived, not executed.

## 1. Files and hashes

All nine supplied hashes matched at entry and completion. Observed HEAD: `e7eb5916858e47c63896fd9c7fe645030cfcc9b9`. Changes were compared with `f0e7d4d`.

Paths are repository-relative; `active/` means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Slice_1a_Core_Increment_6a_Astra_Review.md` | `465e58a3b833dfe203ed599623cc7365f27c3127d97631dfda744da6aa631428` |
| `src/upms/restore.py` | `0e9b7c0c39bbe1cc3ffcf0fb470767716a1955721f34c59751315313508284f0` |
| `src/upms/credentials.py` | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` |
| `src/upms/README.md` | `fc766dec3dc1d1b060e63452fa2ad4e5a749cbc5bb16ab8a0f72140d921060d1` |
| `tests/test_credentials.py` | `1f1a7d7b40f67a179e9091f202800be63220effbde46f1ebbc3977e327f7e0b4` |
| `tests/README.md` | `8b6c10bad3b3561209e2aa30462ddb9031346442f11a180073562dd3fcbbadb8` |
| `tests/review_mutants.py` | `49b90988d1e7045ae8dd4d64dc9f647c4df303e5e69a66df35d5376fe0c2a0fb` |
| `tests/review_mutants_result_increment_6a.md` | `12a25f41e9d48cac6065b56ed15116bbfebf47200721efafdeb828d1e3d6c132` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |

Supporting implementation, authority and evidence bindings:

| File | Verified SHA-256 |
| --- | --- |
| `src/upms/crypto.py` | `2aee9610fcb96715b3088ac64e052419297850f9173b7fb6b645729be555d1a2` |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` |
| `active/UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `workplans/README.md` | `f44587e75980b36476ebe157a8b4a4be53c6aa3b49bb911c88fbbf116052b98f` |
| `active/UPMS_Review_Request_Slice_1a_Core_Increment_6a_Repairs.md` | `85f15ffc85e50678e09a93feb8954f1794e18a39fdeacee0e735965f2a030425` |

I checked all 36 prior-review hash bindings outside the seven declared changed files. Thirty-five matched. `workplans/README.md` also changed: its diff adds the preceding review and this repair request. This is a disclosed package-description exception, not a semantic blocker.

The source-tree digest, recomputed using the mutant runner’s `.py`/`.sql` procedure, is:

`c95d0b45507ccfa4a86c3b77534192cc32b420c45c2d68622f563d7ab89ff5cf`

It matches the mutant report. This establishes source correspondence, not independent reproduction.

## 2. SERIOUS CHALLENGE

**No new Serious Challenge to D1, D2 or D3 is established.**

D-173 and ratified D4 0.51 §14.7 still provide a coherent answer to SC-R6A-01’s specification question. The cross-instance credential bypass is repaired.

A separate D4 implementation defect remains in the newly introduced target-key lookup: authentication can create a missing target key-store file, and actual backend read failures do not consistently become `unauthenticated`. This violates the submitted admission contract without requiring any upstream redesign.

**SC-R6A-01:** retain the specification-level answer and record the successful target-binding repair. Do not yet record completed implementation closure of the submitted owner-command boundary; F-R6AR-01 below remains. This does not reopen the choice to replace credentials under the kit.

## 3. Findings

### F-R6AR-01 — Medium, blocking: target-key lookup can mutate before authentication and does not normalize actual store failures

**Exact locations:**

- `src/upms/restore.py:315–316`: `acknowledge_unproven()` constructs `LocalKeyStore` before calling `owner_entry()`.
- `src/upms/crypto.py:75–86`: that constructor creates an absent file containing `{}`; `_load()` directly opens and decodes it.
- `src/upms/crypto.py:126–130`: `get_secret()` propagates filesystem and decoding exceptions.
- `src/upms/restore.py:538–543`: target-key failure handling catches only `UpmsError` and `KmsUnavailable`.
- `src/upms/credentials.py:251–266`: the gate’s key checks have the same exception limitation.

**Contract:** D4 0.51 §4.2’s authentication refusal, §14.7’s re-authenticated owner entry, and the repair’s explicit claim that failure is `unauthenticated` before anything changes. The request specifically includes unavailable target key stores.

**Concrete counterexample — mutation before refusal:**

1. Restore C to `closed_unproven`. Its database remains accessible.
2. C’s key-store file becomes absent while its containing directory remains writable. This is a missing-store failure, not a forged gate or modified credential hash.
3. Call `acknowledge_unproven()` for C’s real restore identity, supplying another instance’s genuine gate and credential.
4. The restore-state lookup succeeds.
5. Evaluating the `kms=` argument invokes `LocalKeyStore(Places(data_dir).keys)`. Its constructor creates C’s missing key-store file and writes `{}`.
6. Only afterward does `owner_entry()` request the server key and return `unauthenticated`.

C remains `closed_unproven`, but the rejected command has changed its filesystem before authenticating anyone. The new binding call introduced this pre-authentication creation path.

**Concrete counterexample — unavailable store gives the wrong failure:**

With C’s key file present but unreadable by the process, the target lookup raises `PermissionError`, not `UpmsError("unauthenticated")`. With malformed JSON, it raises `JSONDecodeError`. Neither reaches the stated exception normalization. For `resolve()` and `review()`, an already constructed target key-store object similarly propagates a subsequent missing-file or read failure through `owner_entry()`.

These cases do **not** establish unauthorized opening, resolution, review, or credential disclosure. They establish a pre-authentication filesystem mutation and a failure-contract violation. The distinction limits the severity; it does not satisfy the explicitly requested failure behavior.

**Evidence gap:** The new test exercises intact stores and gate/credential mispairings. It does not exercise these target-store failures. The new mutant removes the two binding checks; it does not discriminate a read-only lookup from one that provisions an empty store.

**Bounded repair:**

- Make this authentication lookup open an existing target store without creating or initializing it.
- Translate expected missing, inaccessible and unreadable-store failures into the backend’s unavailable result, then into `unauthenticated` at the authentication boundary. Avoid a blanket catch that hides unrelated programming defects.
- Cover acknowledgment with an absent store and a wrong credential: the file must remain absent, the confirmation callback must not run, and restore state must remain unchanged.
- Cover target-store read failures for all three commands, requiring `unauthenticated`, unchanged log/revisions, and no provisioning side effects.

No new registry, instance identifier or recovery procedure is required.

## 4. Repair dispositions

| Item | Disposition |
| --- | --- |
| **F-R6A6A-01** | **Original cross-instance bypass closed within the fresh-instance library scope.** All three commands pass their target connection and key store to the shared guard. The separate failure-path defect is F-R6AR-01. |
| **F-R6A6A-02** | **Closed.** I-56 now distinguishes the actual checkpoints, and branch (f) reaches and checks its second C3. |
| **I-58** | **Target-binding mechanism supported; unconditional refusal/no-change wording not yet established.** Retain the binding repair and correct F-R6AR-01. |
| **SC-R6A-01** | **Specification question answered; target-binding obstruction removed; completed implementation closure remains pending F-R6AR-01.** Deferred front ends, tokens and other BK-11 branches remain outside this increment’s evidence. |

### Target binding

For genuine, correctly constructed instances with independently generated server keys, the inspected sequence is sufficient to reject the preceding counterexample:

1. Read the target’s server key.
2. Require the supplied gate to hold that key.
3. Authenticate through the gate, preserving its startup readiness check.
4. Authenticate the same credential against the target database under that key.
5. Require the same principal, then check ownership and tenant membership in the target database.

`acknowledge_unproven()` supplies its `core_conninfo` and `data_dir`; `resolve()` and `review()` supply their committer’s connection, key store and tenant. Authentication precedes the intended restore-state update, resolution execution and review submission.

The new test checks five acknowledgment mispairings and three mispairings for each of resolution and review. It checks unchanged acknowledgment state, unchanged log head and absence of a new configuration review revision. It also checks correct owner success and service-principal refusal. The unchanged branch-(a) test retains successful review and both configuration and permission revision checks.

This is source-level support for the mechanism, not exhaustive empirical testing of every pairing. The two guards’ redundancy concerns the stated genuine-instance mispairings; it is not a guarantee against copied key material, compromised stores or arbitrary mutation of in-process objects.

For a backend that actually raises `KmsUnavailable`, or returns no server secret, the new guard refuses before the intended mutations. F-R6AR-01 concerns the concrete local backend’s additional behavior.

### Checkpoint wording

The revised I-56 correctly states:

- (c) and (d) do not complete their restores and provide no C3;
- (g) observes before and after, not during, the test restore;
- source resources remain available for comparison;
- live-instance replacement, interrupted/full scratch restoration and opaque tokens remain unexercised.

For (f), `tests/test_credentials.py:319–333` rejects the second owner credential, acknowledges with the third, checks `open`, and calls `check_record()` for the second restore. That helper checks the record, corresponding restore-log entry, principal inventory, absence of credentials/hashes in that metadata, and status line. The test also checks that both restore records remain, with distinct replacement times and matching principal inventories.

This removes the preceding review’s concrete second-C3 coverage gap.

## 5. Evidence, regression and increment decision

**NO-PASS for increment 6a within its stated scope.**

The blocking counterexample is F-R6AR-01: the newly introduced acknowledgment key-store construction writes to the target before authentication when its store is missing. Actual local-store failures also escape the promised `unauthenticated` result. These are within the request’s explicit unavailable-target-store question.

I checked the supplied identities, predecessor diff, target-binding call sites, authentication and ownership sequence, startup guard, local key-store constructor/read behavior, revised test assertions, mutant definitions and report, and the revised coverage wording.

The author’s record reports:

- a passing **310-test** control;
- **10/10** intended mutant kills;
- a second run for `c6a_owner_not_reauthenticated` after its obsolete anchor initially made that mutant invalid.

I reviewed that report and its source correspondence. I did not inspect raw execution logs or reproduce any outcome. The invalid first anchor is not counted as a kill.

Beyond F-R6AR-01, I found no additional regression in the inspected repair surface. The source diff leaves credential generation, principal-HMAC replacement, pending-file publication, restore metadata, replay and resolution internals unchanged. Earlier implementation/dependency hashes were rechecked, but increments 1–6 were not independently requalified.

The P-13 probe and its tests match their preceding reviewed hashes. This review does not replace the prior bounded fitness decision or establish an envelope result. No Gate 0 passage, owner acceptance or deployment authorization follows.

## 6. Disclosures and fresh tension search

**Material findings:** F-R6AR-01 is the new material implementation finding. The two preceding findings are disposed as above. No new empirical scientific finding was produced. Materiality was assessed against authentication-before-change, correct failure behavior, preservation of restored state, and accuracy of evidence claims.

**Realized results:** I produced hash, diff and source-inspection observations and this review record. I ran no tests, mutants, restores, probes or network operations. I reviewed the author’s recorded test/mutant outcomes and the existing language-tagging finding. I did not independently evaluate raw runtime traces, durability, operational outages, cloud behavior, performance or full BK-11 execution.

**Variants:** I compared two implementation source states, `f0e7d4d` and the submitted tree; inspected ten hand-mutant definitions and the product/mutant startup alternatives; and reasoned about intact, absent, unreadable and malformed key-store trajectories. I created and executed zero implementation or experimental variants. These counts overlap—the product startup is part of the submitted implementation—and are not a count of independent trials. No held-out data or empirical winner selection was used. The author’s complete development and selection history remains unknown.

**Fresh recorded-tension search beyond the preceding reviews:** I reran local searches across the workplan index, semantic history, finding/closure/ratification records and repository issue-like filenames. Searches included current and predecessor D1/D2 identities, F-31/F-39, recovery and credential terms, TE-R09/TE-R20, F625-01 and F-R6-01. I inspected the current authority bindings, D2’s ownership boundary, relevant ledger entries and later R-19/R-20 dispositions.

| Record family and content-stated asserter | Entries retained in this review |
| --- | --- |
| Core-6.25 closure ledger — Astra carrying earlier findings | TE-R09, TE-R20, R-03 and F62-07 are recorded closed under their bound historical contracts. Those entries do not independently qualify archive-only recovery under core 6.29. |
| Same ledger — Astra | TE-R11, TE-R17, V4-12 and V4-15 remain open propagation, terminal-warrant and integration obligations. This repair supplies no closure. |
| Ledger, item-closure record and core-6.26 review — Astra | The ledger records R-19, R-20 and F621-01 open; subsequent records establish bounded R-19 closure and candidate-text dispositions of R-20 and F621-01. These are not runtime qualifications. |
| D1 1.22 and D2 1.11 ratifications — Claude recording owner decisions | F-D122-01 remains carried editorial debt; F625-01 is owner-decided editorial debt under D-135. SC-P6-01 has a design response with operational qualification still required. |
| Language-tagging finding — Claude, 19 November | Open capture-cost concern, bound to D4 capture rules and core latency qualification, based on limited synthetic timings. No remeasurement or closure here. |
| D-173, D4 ratification, preceding increment review and implementation record | Specification answer recorded; implementation closure remained open. This review updates that trajectory through the dispositions above. |

D1 1.22 preserves the relevant historical-reading obligation; D2 1.11 assigns recovery structures and product behavior to D3/D4. Within the searched material, I found no additional unraised D1/D2 tension changing this bounded implementation verdict.

No connected native issue-search tool was available. External issue systems, original owner conversations and complete historical evidence chains were not accessed. Asserter identities follow record contents, not independently verified authorship.

Memory supplied review conventions only; current package and authority identities were verified from repository files.

No file was created, edited, renamed or deleted. This response is the review record for the invoking process to save.

