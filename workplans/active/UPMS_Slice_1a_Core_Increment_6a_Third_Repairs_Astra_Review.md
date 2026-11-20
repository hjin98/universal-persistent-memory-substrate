# UPMS Slice 1a-core Increment 6a Third Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The requested invocation identifies GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex, read-only inspection; no subagents.  
**Date:** 20 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-design and software-implementation review skills used.

This is outside-family review of the stated Claude-authored repair. It is not blind and supplies no additional model-family independence from the preceding Astra reviews. Counterexamples below are source-derived, not executed.

## 1. Files and hashes

All ten supplied hashes matched at entry and completion.

**Observed HEAD:** `98375d280f81ed6a405f202f1ac281774fca5a18`  
**Compared predecessor:** `748dcc2ee6915435e327a63ffb722ab2b3cddbb7`

Paths are repository-relative; `active/` means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Slice_1a_Core_Increment_6a_Second_Repairs_Astra_Review.md` | `93d9bf34895b242fafec664ed595fe75e09a2b91e5c1d55812abb8791728a9dc` |
| `src/upms/crypto.py` | `a5b8d83a10e3c9ae056ac1b397d5eda94b70622dcc98437d5052182271aa2367` |
| `src/upms/restore.py` | `d497f8b38d3abcc83e9f05b768880f6ef68174456bb8d195b6cacbb957d7bf61` |
| `src/upms/credentials.py` | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` |
| `src/upms/README.md` | `3e0dda1fd02ee7d96c164429e7f3352fcd190a6b5bd69cbd2bcbd4f52a5c5373` |
| `tests/test_credentials.py` | `87411152dabf388b1684b346b9d384755d7c6709caa164a627147564be0eba6f` |
| `tests/README.md` | `5dd644d54b6c7f54d19f0e9cf62e4e00c5a509fa2bf39821915e06965216d2eb` |
| `tests/review_mutants.py` | `5e3496707ff0be7fd0a4e543b368cd69ce5829c37c7eeb4e71eade85b5dd2739` |
| `tests/review_mutants_result_increment_6a.md` | `7d2455e1373a71e05e048a289031fc84af6f4b944e98468f249a2170f68b1d77` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |

Supporting authority and evidence bindings:

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `workplans/README.md` | `8c071fdc1857db5ed6094ba3b9ebf5cd23b1105debeb7d533068e26e6d047430` |

Twenty-one directly tabulated bindings from the preceding review matched outside the six declared changed files. `workplans/README.md` also changed: it adds the preceding review and this request. That is a package-description exception, not a semantic blocker.

The independently recomputed source-tree digest matches the mutant report:

`45e4a186ad51a4a3f699adf2f464bbd05961572942912bf1e808f00a04f580cc`

## 2. SERIOUS CHALLENGE

**No new Serious Challenge to D1, D2 or D3 is established.**

D-173 and ratified D4 0.51 §14.7 retain their specification-level answer to SC-R6A-01. The remaining issue is the concrete local backend’s refusal interface, not a need for another credential-recovery policy.

**Completed implementation closure of SC-R6A-01 should not yet be recorded under the submitted claim.** The two F-R6AS-01 counterexamples are repaired, but another persisted-shape failure still escapes that claim.

## 3. Findings

### F-R6AT-01 — Medium, blocking: JSON nesting failure escapes owner-command refusal

**Exact locations:**

- `src/upms/crypto.py:86–88`: `_load()` delegates parsing to `json.load()`.
- `src/upms/crypto.py:131–144`: `get_secret()` catches `OSError` and `ValueError`, but not `RecursionError`.
- `src/upms/restore.py:538–541`: target-key lookup normalizes only `UpmsError` and `KmsUnavailable`.
- `src/upms/restore.py:315–316`, `752–753`, `943–944`: the three owner commands use this guard.
- `tests/test_credentials.py:525–541`: the five fixtures do not exercise parser nesting failure.

**Contract and scope:** D4 0.51 §4.2 specifies empty-information authentication refusal; §14.7 requires authenticated owner entry. I-58 expressly includes unreadable and non-object target stores. The review request asks whether any persisted shape still escapes refusal. No parser-depth exclusion is stated.

**Concrete counterexample:**

1. Restore target C normally, obtain its genuine owner credential and start its genuine gate.
2. Leave its database in `closed_unproven`, but replace its key-store contents with the valid JSON text represented by:

   ```python
   "[" * 100000 + "1" + "]" * 100000
   ```

   This describes the counterexample; I did not construct or execute it.

3. Call `acknowledge_unproven()` for C.
4. `json.load()` encounters excessive nesting and raises `RecursionError` before returning a value for the new dictionary check.
5. `RecursionError` is neither `OSError` nor `ValueError`. It escapes `get_secret()` and then `owner_entry()`.
6. The command therefore raises a raw parser exception instead of `UpmsError("unauthenticated")` with empty fields.

CPython’s own JSON tests explicitly expect `RecursionError` for this deeply nested array shape in both decoder implementations. This supports the source-derived trajectory; it is not a reproduced UPMS result. [CPython 3.12 JSON recursion tests](https://raw.githubusercontent.com/python/cpython/v3.12.0/Lib/test/test_json/test_recursion.py)

For `resolve()` and `review()`, construct their operations object while C is intact, then introduce the same store contents. Both encounter the failing target lookup before their mutations.

**Consequence:** This establishes a refusal-interface defect. It does **not** establish unauthorized authentication, warning display, canonical mutation, logging or store rewriting.

**Why the reported evidence can remain green:** The malformed fixture fails with `JSONDecodeError`; `[]` parses successfully and reaches the explicit shape check. Neither exercises a parser recursion failure. Moving hex decoding outside the catch does not test that boundary either.

**Bounded repair:** Normalize parser nesting failure at the local read boundary—preferably catching `RecursionError` specifically around `_load()`—and extend the existing command-level failure case. Preserve unrelated programming errors and the existing no-creation path. No corruption recovery, general schema framework or changes to wrap/unwrap/export/import are required.

The author’s preference for explicit limits is reasonable. A scope-based alternative must actually state the parser-limit residual in I-58 and the review claim. I have not silently inserted that exclusion into this submission.

### F-R6AT-02 — Low, nonblocking: present JSON `null` is still treated as absence

**Exact locations:** `src/upms/crypto.py:135–139`; `src/upms/README.md:160`, I-58.

**Concrete counterexample:** A store containing:

```json
{"upms/server_key": null}
```

returns `None` at line 137. It does not reach the non-string check or produce `KmsUnavailable`, although I-58 says a stored secret that is not a hex string reads as unavailable.

For owner commands, `credentials.server_key()` converts this `None` into `unauthenticated`, so the required command refusal still occurs. This behavior also predates this repair; it is not a newly introduced authentication regression.

**Bounded repair:** Prefer the requested scope discipline: describe the retained behavior precisely—missing or null selected values return `None`; other non-string values and undecodable strings become unavailable. If strict distinction between absence and present null is intended instead, check membership before reading the value and assess callers that provision on `None`.

Do not claim whole-store validation: `get_secret()` validates the selected secret, not every other entry.

## 4. Dispositions

| Item | Disposition |
| --- | --- |
| **F-R6AS-01: invalid hexadecimal server key** | **Concrete counterexample closed by inspection.** Decoding now occurs inside the normalization. |
| **F-R6AS-01: `[]` root** | **Concrete counterexample closed by inspection.** The dictionary check produces a normalized refusal. |
| **F-R6AS-01’s broader shape/refusal obligation** | **Incomplete through F-R6AT-01.** Parsing can fail before the new shape check. |
| **F-R6AR-01: creation on lookup** | **Closure retained.** The acknowledgment and existing-instance constructor paths use `create=False`. |
| **F-R6AR-01: original missing, inaccessible and malformed-JSON failures** | **Closures retained.** Their read failures remain normalized. The general refusal obligation retains the residual above. |
| **F-R6A6A-01 and F-R6A6A-02** | Earlier bounded closures remain undisturbed: target binding and checkpoint-specific coverage wording are unchanged. |
| **I-58** | Target binding and read-only lookup are supported. Its shape/refusal statement needs F-R6AT-01 resolved or explicitly scoped; its null wording needs correction. |
| **SC-R6A-01** | Specification answer retained. Completed implementation closure remains pending the refusal claim’s disposition. |

## 5. Affected callers, evidence and decision

The shared repair is appropriately located in `get_secret()`. No new wrapper, registry or duplicated authentication state was introduced.

I checked all production named-secret consumers:

- **Authentication:** ordinary parsed non-object roots, non-null non-string values and invalid hexadecimal strings now produce `KmsUnavailable`, which the gate and owner guard normalize.
- **Provisioning and replacement:** valid existing secrets still prevent inappropriate provisioning; absent values retain their existing behavior. Null retains its earlier absence semantics.
- **Backup-kit creation:** malformed selected signing-key values now raise `KmsUnavailable` instead of raw decoding/type errors. They do not become absence and trigger replacement-key creation.
- **Archive construction:** the backup writer already handles `KmsUnavailable`, so newly normalized selected-key failures enter its failure path.
- **Existing-instance construction:** malformed selected log secrets fail before committer acquisition. This constructor is not itself an owner-command authentication boundary.
- **Other local-store operations:** scope-key creation, wrap/unwrap and export/import are unchanged and have not been qualified for arbitrary corruption by this repair.

Thus other callers’ behavior **does change for malformed selected values**, through the intended shared exception normalization. Valid-store behavior is preserved by inspection.

The revised test exercises real owner-command paths for the five reported failure classes. It checks empty-field refusal, warning suppression, retained closed state, unchanged log head and absence of a configuration review revision. It checks that a missing file remains absent. It does not directly compare every corrupt file’s bytes before and after each call; source inspection supplies the additional no-write evidence.

The author’s report records **311 passing control tests and 13/13 intended mutant kills in one run**. I verified the source digest, all thirteen edit digests and uniqueness of their source anchors. The new decoder mutant corresponds to the repaired invalid-hex trajectory. I did not reproduce the outcomes or inspect raw execution logs.

**NO-PASS for increment 6a within its submitted scope.**

The concrete blocker is F-R6AT-01: a persisted non-object JSON store can fail during parsing with an unnormalized `RecursionError`. The submitted refusal claim includes that shape and states no parser-depth limit.

This decision preserves the repaired counterexamples and the earlier bounded closures. It requires neither general corruption recovery nor implementation of deferred front ends, tokens, live-instance replacement or unexercised BK-11 branches. It establishes no Gate 0 passage, owner acceptance, deployment authorization or renewed P-13 qualification.

## 6. Disclosures and fresh tension search

**Material findings:** One blocking implementation finding, F-R6AT-01, and one nonblocking documentation mismatch, F-R6AT-02. No new empirical scientific finding or upstream Serious Challenge was produced. Materiality was assessed against the promised authentication refusal, authentication-before-change and accuracy of the claimed coverage.

**Realized results:** I produced read-only hash, diff and static-inspection observations and this review record. I ran no tests, mutants, restores, probes or product code. I reviewed the author’s realized test/mutant summary and the recorded language-tagging timings. Raw runtime traces, operational recovery, durability, cloud behavior, performance and full BK-11 qualification were not independently evaluated.

**Variants:** Yes. I compared the submitted implementation with its named predecessor, inspected thirteen hand-mutant edit definitions and recorded outcomes, and reasoned about the five reported failure classes plus null and excessive nesting. These overlap earlier review trajectories; they are not additional executed trials. I created or executed zero product variants, used no held-out data and selected no empirical winner. The author’s complete development and selection history remains unknown.

**Fresh recorded-tension search beyond the previous reviews:** I searched the current local workplan index, semantic history, finding/closure/ratification records and issue-like filenames. Terms included D1 1.22 and predecessors 1.20/1.16, D2 1.11 and predecessors 1.10/1.7/1.3, F-31, F-39, TE-R09, TE-R20, F625-01 and SC-R6A-01. I inspected the relevant owner passages and successive disposition records rather than treating the preceding review’s summary as current authority.

| Recorded source and content-stated asserter | Entries and applicability retained |
| --- | --- |
| Core-6.25 closure ledger — Astra; bound to D1 1.20, D2 1.11 and core 6.25 | TE-R09, TE-R20, R-03 and F62-07 are recorded closed under their historical contracts. These entries do not qualify archive-only runtime recovery. |
| Same ledger; subsequent owner ratification recorded by Claude | TE-R11, TE-R17, V4-12 and V4-15 remain open in the ledger. D-148 explicitly defers type-specific propagation and terminal warrants; D-149 defers SSDS exchange. This repair claims none of those capabilities. |
| Ledger, R19/R20 item record and core-6.26 review — Astra | Initial open entries for R-19, R-20 and F621-01 are retained alongside later bounded R-19 closure and candidate-text dispositions of R-20 and F621-01. No runtime qualification is inferred. |
| D1 1.22 and D2 1.11 ratifications — Claude recording owner decisions | F-D122-01 remains editorial debt. F625-01 remains owner-decided editorial debt under D-135. D1’s refined F-39 does not authorize unaccepted author-aware retrieval. |
| Language-tagging finding — Claude, 19 November | Open timing/availability finding against D4 0.48 capture and core 6.29 latency expectations; synthetic, single-host measurements. This key-store repair neither resolves it nor establishes capture performance. |

No additional recorded tension changing this bounded credential-repair judgment was established in that search. D1 1.22 F-31’s historical-reading distinction and D2 1.11 §0.2’s assignment of recovery/product behavior to D3/D4 remain respected.

External native issues, original owner conversations and complete historical evidence chains were not inspected. Asserter identities follow record contents, not independently verified authorship. Conclusions retain those coverage limits.

Memory supplied review conventions only; current authority and package identities were verified from repository files.

No file was created, edited, renamed or deleted. This response is the review record for the invoking process to save.

