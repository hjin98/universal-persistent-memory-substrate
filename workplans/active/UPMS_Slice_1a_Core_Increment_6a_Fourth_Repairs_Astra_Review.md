# UPMS Slice 1a-core Increment 6a Fourth Repairs Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The supplied invocation identifies GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex, read-only inspection; no subagents.  
**Date:** 20 November 2026, America/Chicago.  
**Governing method:** Task `protocol_version`: none; SSDP 7.2.1 applies. Software-design and software-implementation review skills used.

This is outside-family review of the stated Claude-authored repair. It is not blind and provides no additional model-family independence from the preceding Astra reviews. No tests, mutants or product code were run.

## 1. Files and hashes

All ten supplied hashes matched at entry and completion.

**Observed HEAD:** `e6212dfa9f05e36262801d018187da01935ff765`  
**Compared predecessor:** `e03fb1743c93874cee60becb2b6092724d5b9cab`

Paths are repository-relative; `active/` below means `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Slice_1a_Core_Increment_6a_Third_Repairs_Astra_Review.md` | `85dde53181ca83444ea7c32a57f52dd526d777207fc16d8ad3f6366611487269` |
| `src/upms/crypto.py` | `eebb1b09644a02affc322228b87dbc078501b953a26c1e6b1ab7d12cfe034854` |
| `src/upms/restore.py` | `d497f8b38d3abcc83e9f05b768880f6ef68174456bb8d195b6cacbb957d7bf61` |
| `src/upms/credentials.py` | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` |
| `src/upms/README.md` | `854a5bc1d24e0abda282a97ec18997476eb5f8c2e4de603be4e41f3a1341bdf9` |
| `tests/test_credentials.py` | `cfee0fba9cc2a348a334b0f6a1eb6de97a17dbc686d98ecd13013af7bad112a3` |
| `tests/README.md` | `ac3e06b43b527274daa491325d1d68f5c0a75bc5359232ed8acf62364a9bd734` |
| `tests/review_mutants.py` | `465e0bce9541accb4aac7559746a56c35de1e0c4ecfbc94486d1eaa1de58ed91` |
| `tests/review_mutants_result_increment_6a.md` | `38c964d9b0d3a4d14f36f142838d23c8562ec2875f2c5fa1fa0ea513d456c1f6` |
| `active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |

Supporting authority, prior reviews and tension records:

| File | Verified SHA-256 |
| --- | --- |
| `active/UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` |
| `active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_Slice_1a_Core_Increment_6a_Astra_Review.md` | `465e58a3b833dfe203ed599623cc7365f27c3127d97631dfda744da6aa631428` |
| `active/UPMS_Slice_1a_Core_Increment_6a_Repairs_Astra_Review.md` | `93ec379b46f87a20a1573e427acd45c18c527c1568507b1c8830040f88a13065` |
| `active/UPMS_Slice_1a_Core_Increment_6a_Second_Repairs_Astra_Review.md` | `93d9bf34895b242fafec664ed595fe75e09a2b91e5c1d55812abb8791728a9dc` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |
| `workplans/README.md` | `0238bd825de074f4799ee067d45e8c3ce670fd00091739727c330e53a3e3ffd6` |

Taking the latest explicitly tabulated binding per path across the four preceding increment-6a reviews, **42 inherited bindings matched** outside the six declared changed files. The additional changed inherited file is `workplans/README.md`: its diff adds the third review and fourth-repair request. This is a package-description exception, not a semantic blocker.

The independently recomputed source-tree digest matches the mutant report:

`69cc6364168884e06ea6968ea0747525333755be4c9aba70519d82ea6d5e508e`

## 2. SERIOUS CHALLENGE

**No new Serious Challenge to D1, D2 or D3 is established.**

D-173 and ratified D4 0.51 §14.7 retain their specification-level answer to SC-R6A-01. The fourth repair closes the remaining submitted implementation counterexample.

**SC-R6A-01 may now be recorded as closed for the implemented fresh-instance, library-level credential-recovery path, within the limits below.** This is not closure of every §14.7 feature or qualification of every BK-11 branch.

## 3. Findings

### F-R6AF-01 — Low, nonblocking: I-58’s limit sentence has an ambiguous attachment

**Exact location:** `src/upms/README.md:160`, I-58, the sentence beginning **“Limit:”**, particularly:

> “interpreter-level failures (`MemoryError`, a signal) are not normalized, which the binding turns into `unauthenticated`”

**Concrete counterexample to the latter reading:** Suppose reading the store raises `MemoryError`. `get_secret()` does not catch it, and `owner_entry()` catches only `UpmsError` and `KmsUnavailable`. The failure therefore propagates; the binding does not turn it into `unauthenticated`.

This is a source-derived trajectory, not an executed allocation-failure experiment. It agrees with the explicit exclusion and review request, but contradicts a reading in which “which” refers to the immediately preceding interpreter-level failures.

**Bounded repair:** Separate the two statements:

> Failures raised as `OSError`, `ValueError` or `RecursionError` become `KmsUnavailable`; the owner-command binding converts that result into empty-field `unauthenticated` before warning display, logging or mutation. Other failures, including `MemoryError` and process interruption or termination, are outside this normalization guarantee.

No code change or broader exception catch is needed. The intended scope is already explicit enough to support the decision below; this is editorial debt, not a concealed implementation blocker.

**No new material implementation finding was established.**

## 4. Repair dispositions

| Item | Disposition |
| --- | --- |
| **F-R6AT-01** | **Closed by source inspection, with supporting author-reported execution evidence.** The parser call is inside the `try`; `RecursionError` now becomes `KmsUnavailable`, then empty-field `unauthenticated` at owner entry. |
| **F-R6AT-02** | **Closed by accurate documentation of retained behavior.** Missing and JSON-null selected secrets return `None`; `server_key()` refuses that result. Other non-string selected values and strings that fail hexadecimal decoding become unavailable. |
| **F-R6AS-01** | Earlier invalid-hex and non-object-root counterexamples remain closed. The parser-nesting residual is now closed through F-R6AT-01. |
| **F-R6AR-01** | Earlier closures retained: authentication lookup uses `create=False`; missing, inaccessible and malformed stores do not trigger provisioning and enter the refusal path. |
| **F-R6A6A-01** | Target-binding closure retained. The target server key, gate binding and target-side credential verification remain intact. |
| **F-R6A6A-02** | Coverage-wording closure retained. I-56 continues to distinguish actual BK-11 checkpoints and deferred branches. |
| **I-58** | **Supported within its explicit exception-class and library boundaries**, with the nonblocking wording repair F-R6AF-01. It does not promise whole-store validation or general corruption recovery. |
| **SC-R6A-01** | **Implementation closure may be recorded within the implemented scope.** The specification answer and repaired authentication boundary now support that bounded closure. |

### Refusal trajectory checked

The original counterexample—`"[" * 100000 + "1" + "]" * 100000`—now follows this inspected path:

1. `LocalKeyStore._load()` parses inside `get_secret()`’s protected region (`crypto.py:131–145`).
2. A parser `RecursionError` becomes `KmsUnavailable`.
3. `credentials.server_key()` propagates that unavailable result.
4. `restore.owner_entry()` converts it into `UpmsError("unauthenticated")` without fields (`restore.py:538–541`).
5. Acknowledgment encounters this before its warning callback and state update; resolution and review encounter it before their operation submissions (`restore.py:315–319`, `752–755`, `943–945`).

The selected-secret checks also make the null distinction accurate. Parsing still examines the JSON document, so malformed or excessively nested content elsewhere can make the store unreadable; “selected secret only” does not mean partial JSON parsing.

I found no additional content-induced failure class requiring repair within the stated exception envelope. This is not proof against every interpreter, resource or host failure. Keeping `MemoryError` and process-level interruption outside the promise is preferable here to catching all exceptions or attempting general corruption recovery.

## 5. Evidence and overall decision

**PASS for increment 6a within its stated scope.**

I checked:

- the submitted hashes, predecessor diff and inherited review bindings;
- the accepted credential-recovery contract and applicable D1/D2/D3 boundaries;
- the new exception handler and all three owner-command refusal paths;
- retained target binding, read-only lookup and null behavior;
- the six failure fixtures and their command-level assertions;
- all fourteen increment-6a mutant definitions, their unique source anchors, edit digests and reported outcomes;
- affected named-secret consumers and the earlier review dispositions.

The new fixture is included in `KINDS` and writes the exact 100,000-deep array (`tests/test_credentials.py:29`, `536–538`). Acknowledgment tests it with both the target’s and another instance’s gate; resolution and review test it through already constructed operations. Assertions require empty-field refusal, suppression of the warning, retained closed state, unchanged log head and no configuration review revision.

The test does not compare every damaged file’s bytes before and after refusal. The additional no-write conclusion comes from source inspection of this path. The test’s explicit absent-file assertion remains useful but does not independently establish all filesystem invariants.

`c6a_nesting_escapes` removes precisely `RecursionError` from the handler. Its edit digest is `06a9f81e87f7`, matching the report. All fourteen edit digests matched, and every edit anchor occurred exactly once.

The report records **311 passing control tests and 14/14 mutants killed by intended tests in one run**. I reviewed that summary and its source correspondence; I did not reproduce those outcomes or inspect raw execution logs.

The shared `get_secret()` change also affects other callers encountering excessive nesting: they now receive `KmsUnavailable` instead of raw `RecursionError`. Valid-store behavior is unchanged by inspection. Scope-key creation, wrap/unwrap and export/import remain outside this repair’s corruption-handling claim.

This PASS retains the existing limits:

- fresh-instance library restoration, with genuine instance contexts and the previously stated credential-file assumptions;
- no daemon, socket or front-end authentication qualification;
- opaque tokens, live-instance replacement, `attest-continuity` and full/interrupted scratch restoration remain deferred;
- BK-11 coverage is checkpoint-specific as I-56 states;
- no general store-repair, resource-exhaustion or process-failure normalization guarantee.

It does not pass Gate 0, establish owner acceptance or deployment authorization, qualify the local store as a KMS, or renew P-13 qualification.

## 6. Disclosures and fresh tension search

**Material findings:** None newly established. F-R6AF-01 is nonblocking editorial debt. No empirical scientific finding was produced. Materiality was assessed against authenticated control of the target instance, refusal before change, preservation of credential-recovery semantics and accuracy of evidence claims.

**Realized results:** I produced hash, diff and static-inspection observations and this review record. I ran no tests, mutants, restores or product probes. I reviewed the author’s realized test/mutant summary and the recorded language-tagging observations. Raw runtime traces, operational durability, cloud recovery, performance and complete BK-11 qualification were not independently evaluated.

**Variants:** Yes, by inspection: the current code and named predecessor, fourteen mutant definitions and reported outcomes, and the six failure fixtures, alongside null and excluded allocation-failure reasoning. The four earlier review records supplied overlapping history; these are not additional executed trials. I created or executed zero product variants, used no held-out data and selected no empirical winner. The author’s complete development and selection history remains unknown.

**Fresh search beyond the previous reviews:** I reran local searches over the workplan index, semantic history, finding/closure/ratification records and issue- or tension-like filenames. Terms included current and predecessor D1/D2 revisions, F-31, F-39, TE-R09, TE-R20, F625-01 and SC-R6A-01. I inspected the relevant current owner passages and successive disposition records rather than relying solely on the earlier reviews’ summaries.

| Record and content-stated asserter | Recorded status and limits retained |
| --- | --- |
| Core-6.25 closure ledger — Astra; bound to D1 1.20, D2 1.11 and core 6.25 | TE-R09, TE-R20, R-03 and F62-07 are recorded closed under their historical contracts. Those entries do not establish archive-only operational recovery qualification. |
| Same ledger; subsequent owner ratification recorded by Claude | TE-R11, TE-R17, V4-12 and V4-15 remain open in the ledger. D-148 explicitly defers type-specific propagation and terminal warrants; D-149 defers SSDS exchange. Those deferred capabilities are not claimed here. |
| Ledger, R19/R20 item record and core-6.26 review — Astra; successor ratification recorded by Claude | Initial open entries are retained alongside later bounded R-19 closure, R-20 documentary dispositions and F621-01’s candidate-text repair followed by successor ratification. These are not runtime qualification. |
| D1 1.22 and D2 1.11 ratifications — Claude recording owner decisions | F-D122-01 remains editorial debt; F625-01 is owner-decided editorial debt under D-135. F-39’s permitted author relations do not enable an unaccepted author-aware retrieval method. |
| Language-tagging finding — Claude, 19 November | Open timing/availability finding against D4 0.48 capture and core 6.29 latency expectations; synthetic, single-host observations. This repair neither resolves it nor qualifies capture performance. |

No additional recorded tension changing this bounded credential-repair judgment was established. D1 1.22 F-31’s historical-reading distinction and D2 1.11 §0.2’s assignment of recovery/product behavior to D3/D4 remain respected.

External native issue systems, original owner conversations and complete historical evidence chains were not inspected. Asserters are identified from record contents, not independently authenticated authorship. This is not a renewed acceptance review of D1 or D2.

Memory supplied review conventions only; current authority and package identities were verified from repository files. No file was created, edited, renamed or deleted. This response is the review record for the invoking process to save.

