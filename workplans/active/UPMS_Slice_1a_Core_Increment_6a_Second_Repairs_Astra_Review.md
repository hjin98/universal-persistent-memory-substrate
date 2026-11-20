# UPMS Slice 1a-core Increment 6a Second Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The requested invocation identifies GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex, read-only repository inspection; no subagents.  
**Date:** 20 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-implementation and software-design independent-review skills used.

This is outside-family review of the stated Claude-authored repair. It is not blind and provides no additional model-family independence from the preceding Astra reviews. All counterexamples below are source-derived, not executed.

## 1. Files and hashes

All ten supplied hashes matched at entry and completion.

Observed HEAD: `58436da41c3307b42684c40a9470c29f87ad47df`.  
Compared predecessor: `9136ac2a6f59d78adfade06ff525038eb074d9b1`.

Paths are repository-relative; `active/` below means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Slice_1a_Core_Increment_6a_Repairs_Astra_Review.md` | `93ec379b46f87a20a1573e427acd45c18c527c1568507b1c8830040f88a13065` |
| `src/upms/crypto.py` | `18b527498b70204b92d4b7498fe33ed06f3d2c3544550a6bffdb97729b48691b` |
| `src/upms/restore.py` | `d497f8b38d3abcc83e9f05b768880f6ef68174456bb8d195b6cacbb957d7bf61` |
| `src/upms/credentials.py` | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` |
| `src/upms/README.md` | `b7451b8daffc9e9af64456ff49c430df52024bebe3899c1618e69dfe9a291169` |
| `tests/test_credentials.py` | `44bcfc59a7e7988a325e01dc88a1074c948ee466c38c92fc8644a3b4dfc82759` |
| `tests/README.md` | `4615e8ff97aaaaf13546f04906a34c7250fe19f9bdafd34322e91d2bf5f49ba8` |
| `tests/review_mutants.py` | `52b48461bc787c93acfc74e86073a830188a8cb2bda93dee6d3619c8a5ad332a` |
| `tests/review_mutants_result_increment_6a.md` | `aa2305ea61d2c8b95b7b956f6faf3d735d637dd1d4261f2a3490330005da7780` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |

Supporting implementation, authority and tension-record bindings:

| File | Verified SHA-256 |
| --- | --- |
| `src/upms/backup.py` | `b64bdd162441e1d263505ac25bfac0000bcc5b274a6cb3f26decbc71f352da87` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |
| `active/UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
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
| `workplans/README.md` | `025bebd71f6a2c05d111ab0bdbd10d32347660bdef6728ede34718420e236f84` |

Of the preceding repair review’s directly tabulated bindings outside the seven declared changed files, 19 matched. `workplans/README.md` also changed: its diff adds the preceding review and this second-repair request. This is a package-description exception, not a semantic blocker.

The recomputed source-tree digest, using the runner’s `.py`/`.sql` procedure, is:

`31f502f85a0b282d7cde1f91a725e98ec9136f8658ddb584cd20f8dfdaa36ce0`

It matches the mutant report.

## 2. SERIOUS CHALLENGE

**No new Serious Challenge to D1, D2 or D3 is established.**

D-173 and ratified D4 0.51 §14.7 remain a coherent specification-level answer to SC-R6A-01. The defect below is incomplete D4 normalization of persisted key-store data. It requires no new recovery policy or architectural mechanism.

**SC-R6A-01’s completed implementation closure should not yet be recorded.** The target-binding and no-creation repairs stand, but F-R6AR-01’s failure-contract obligation remains partly open.

## 3. Findings

### F-R6AS-01 — Medium, blocking: key decoding remains outside unavailable-store normalization

This is a residual of **F-R6AR-01**, not a renewed finding against the repaired constructor.

**Exact locations:**

- `src/upms/crypto.py:131–138`: the exception handler protects `_load()` only; `keys.get(name)` and `bytes.fromhex(v)` execute afterward.
- `src/upms/restore.py:538–541`: `owner_entry()` normalizes only `UpmsError` and `KmsUnavailable`.
- `src/upms/restore.py:315–316`, `752–753`, `943–944`: acknowledgment, resolution and review call that shared guard.
- `src/upms/credentials.py:251–266`: the gate likewise does not normalize decoding exceptions.
- `tests/test_credentials.py:523–530`: the malformed-store fixture writes invalid JSON syntax, so it never reaches the unprotected hex decoder.

**Contract:** D4 0.51 §4.2 requires `unauthenticated` without other information; §14.7 requires authenticated owner entry. I-58 and this repair explicitly promise that an unreadable target store becomes unavailable and then `unauthenticated`.

**Concrete counterexample:**

1. Restore target C normally, obtain its genuine owner credential and start its genuine gate.
2. While C is `closed_unproven`, damage only the persisted `upms/server_key` value: replace one hexadecimal character with `g`, leaving the JSON object and all other entries intact.
3. Call `acknowledge_unproven()` for C with its gate and owner credential.
4. `LocalKeyStore(..., create=False)` performs no write. `_load()` successfully returns the JSON dictionary.
5. `bytes.fromhex(v)` at line 138 raises `ValueError` because the stored key is no longer hexadecimal.
6. That exception is outside `get_secret()`’s handler and is not caught by `owner_entry()`. The caller receives raw `ValueError`, not `UpmsError("unauthenticated")` with empty fields.

For `resolve()` and `review()`, construct the operations object while the store is intact, then introduce the same damaged server-key value. Both commands reach the same failing lookup before their intended mutations.

A related shape failure exists at line 137: a file containing valid JSON `[]` loads successfully, then raises `AttributeError` at `.get()`. Both cases are malformed persisted data, not unrelated programming defects.

**Consequence and severity boundary:** These trajectories do not establish unauthorized access, warning display, logging, key-store rewriting or canonical mutation. They establish that the promised refusal interface still fails for an unreadable stored key. That is the remaining medium-severity obligation of the preceding blocking finding.

**Why the reported evidence can remain green:** The malformed fixture stops at JSON parsing. Neither new mutant discriminates successful JSON parsing followed by failed key decoding. Twelve intended mutant kills therefore do not establish complete normalization of this read path.

**Bounded repair:**

- Keep `create=False`.
- Validate the loaded container and selected value at the local-store boundary.
- Translate invalid persisted shape/type and failed hex decoding into `KmsUnavailable`; preserve the existing missing-secret behavior.
- Keep catches local to data loading and decoding, so unrelated programming errors still surface.
- Extend the existing test with a valid JSON object containing a damaged server-key encoding and a non-object JSON root. Require the same empty-field `unauthenticated`, unchanged store/state/log/revisions, and no warning for all three commands.

This is a small completion of the existing decoder boundary. It does not require general corruption recovery or a new schema framework.

No other material finding was established in the inspected repair surface.

## 4. Repair dispositions

| Item | Disposition |
| --- | --- |
| **F-R6AR-01: creation on lookup** | **Closed within the inspected command paths.** Acknowledgment and `restore.instance()` use `create=False`; that constructor branch performs no filesystem provisioning. |
| **F-R6AR-01: missing, inaccessible and syntactically malformed store** | **Original concrete trajectories repaired by inspection.** Their `OSError`/JSON-decoding failures become `KmsUnavailable`, then `unauthenticated` at owner entry. |
| **F-R6AR-01 overall** | **Partially repaired; remains open through F-R6AS-01.** Persisted-key decoding and shape failures still escape. |
| **I-58** | Read-only lookup is supported. Its general unavailable-store/refusal statement remains broader than the implementation. |
| **F-R6A6A-01 and F-R6A6A-02** | Their preceding bounded closures remain undisturbed: the cross-instance bypass is repaired, and the checkpoint wording remains narrowed. |
| **SC-R6A-01** | Specification answer retained; completed implementation closure remains pending the residual refusal defect. Deferred front ends, tokens and BK-11 branches remain outside this increment’s evidence. |

The narrowed catch does not hide an identified unrelated programming defect: it surrounds file opening and JSON loading. Its problem is that the persisted-data decoding boundary extends beyond that catch.

## 5. Regression and evidence assessment

I checked the predecessor diff, all production `LocalKeyStore` construction sites, named-secret consumers, the three owner-command admission paths, the new test, mutant definitions and recorded outcomes.

- **Load:** `restore._load()` retains default creation at line 156. It creates the fresh store, imports archived keys and writes signing/log keys before credential replacement. The constructor’s default remains `create=True`.
- **Provisioning and fixtures:** Existing creation calls retain their initialization behavior. A valid empty dictionary still returns `None` for an absent secret, allowing normal provisioning.
- **Existing-instance construction:** `restore.instance()` no longer provisions a missing store. A missing/unreadable store fails its log-key read before committer acquisition.
- **Backup writer:** `archive.build()` reads its signing key through `get_secret()`. The writer already catches both `OSError` and `KmsUnavailable`; the normalized failures still enter its failed-attempt path. They are not mistaken for an absent signing key and do not trigger replacement-key creation.
- **Committer:** Its scope-key wrap/unwrap paths are unchanged; the new normalization is confined to `get_secret()`. This is not evidence that every local-KMS operation now normalizes store corruption.
- **Owner commands:** For the three tested failure classes, authentication precedes warning display and intended state/log/revision changes. Source inspection supports that ordering.

The new test checks absence preservation, warning suppression, unchanged restore state, unchanged log head, no configuration review revision, and successful acknowledgment/resolution after restoration of the store. Its corruption coverage does not include F-R6AS-01.

The author’s report records **311 passing control tests** and **12/12 intended mutant kills in one run**. I verified the source digest, all twelve mutation edit digests and uniqueness of their source anchors. I reviewed the recorded outcomes; I did not reproduce them or inspect raw execution logs.

**NO-PASS for increment 6a within its stated scope.**

The concrete blocker is F-R6AS-01: a syntactically valid target store with an undecodable server key causes all three owner commands to escape the promised `unauthenticated` refusal. The repaired creation path and original filesystem/JSON-parser failures should retain their bounded closures.

No Gate 0 passage, owner acceptance, deployment authorization or renewed P-13 qualification follows from this review.

## 6. Disclosures and fresh recorded-tension search

**Material findings:** One material implementation finding, F-R6AS-01, preserving the unresolved part of F-R6AR-01. No new empirical scientific finding or upstream Serious Challenge was produced. Materiality was assessed against authentication-before-change, the specified refusal interface, preservation of restored state and accuracy of evidence claims.

**Realized results:** I produced hash, diff, mutation-anchor and source-inspection observations and this review record. I ran no tests, mutants, restores, probes or product code. I reviewed the author’s realized test/mutant report and the existing language-tagging timing record. Raw runtime traces, durability, operational outages, performance, cloud behavior and full BK-11 execution were not independently evaluated.

**Variants:** Yes. I compared two implementation states—the named predecessor and submitted tree—and inspected twelve hand-mutant definitions and their reported outcomes. I also reasoned about intact, absent, inaccessible, invalid-JSON, invalid-hex and wrong-container stores. These are overlapping source comparisons and hypothetical trajectories, not additional executed trials. I created or executed zero product variants, used no held-out data and selected no empirical winner. The author’s complete development/selection history remains unknown.

**Fresh tension search beyond the previous reviews:** I reran local searches over `workplans/README.md`, `history/SEMANTIC_EVOLUTION.md`, repository finding/closure/ratification/issue-like filenames, and the relevant closure and ratification records. Search terms included current and predecessor D1/D2 revisions, F-31, F-39, TE-R09, TE-R20, SC-R6A-01 and F625-01. I inspected D1 1.22’s historical-reading rule and D2 1.11 §0.2’s assignment of recovery and product behavior to D3/D4.

| Recorded source and content-stated asserter | Status/applicability retained |
| --- | --- |
| Core-6.25 closure ledger — Astra, carrying earlier findings; bound to D1 1.20, D2 1.11 and core 6.25 | TE-R09, TE-R20, R-03 and F62-07 are recorded closed under those historical contracts. This review does not extrapolate those entries into archive-only runtime qualification. |
| Same ledger — Astra | TE-R11, TE-R17, V4-12 and V4-15 remain recorded open for propagation, terminal-warrant and integration obligations. This repair closes none of them. |
| Ledger, R19/R20 item record and core-6.26 review — Astra | The ledger records R-19, R-20 and F621-01 open. Later records supply bounded R-19 closure and candidate-text dispositions of R-20 and F621-01. Their successive entries are retained; none is runtime qualification. |
| D1 1.22 and D2 1.11 ratifications — Claude recording owner decisions | F-D122-01 remains carried editorial debt; F625-01 is editorial debt under D-135. SC-P6-01 retains its operational-qualification obligation. |
| Language-tagging finding — Claude, 19 November | Open capture-cost concern, bound to D4 0.48 §§8.2–8.3 and core 6.29 §14.2, supported by limited synthetic timings. No remeasurement or closure here. |
| D-173, D4 ratification and increment-6a review records | Specification answer recorded; implementation closure open. This review supplies the bounded dispositions in §4. |

Within that searched scope, I found no additional unraised D1/D2 tension changing this implementation verdict. The verdict rests directly on D4’s refusal contract.

No relevant connected native issue-search capability was available. External issue systems, original owner conversations and the complete historical evidence chains were not accessed. Asserter identities above follow record contents rather than independently verified authorship.

Memory supplied review conventions only; current package and authority identities were checked from repository files.

No file was created, edited, renamed or deleted. This response is the review record for the invoking process to save.

