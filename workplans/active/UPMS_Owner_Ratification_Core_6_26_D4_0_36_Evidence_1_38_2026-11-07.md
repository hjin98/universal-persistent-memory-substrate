# UPMS Owner Ratification of Core 6.26 with Retrieval Annex 6.26, and of D4 0.36 with Evidence 1.38 and the Host Check, with Decisions D-148 and D-149, 7 November 2026

7 November 2026 · ratified and decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification.** The author listed five questions, each with a recommendation, in `UPMS_Gate0_Owner_Questions_5_2026-11-07.md` (SHA-256 `7caa93e42b44259b072e344312a074c1c66d035d1c99801b7508c6d91a37413a`). The owner answered **"Approve as recommended"** (7 November 2026).

The author reads that answer as approving the recommendations of questions 1 to 4. Question 5 (the second machine and OpenBao) recommended only that the owner supply them when convenient; it is not decided here.

Before answering, the owner was told:

- core 6.26 and its annex were reviewed by Astra (OpenAI family), outside the Claude author family;
- the checker and tests were written by Codex on GPT-6.1 Sol (OpenAI family), so Astra's review is not independent of their implementer;
- Gemini's blind review from the Google family concurred, but earlier Gemini PASSes had been overturned;
- the author also made one small edit to the checker;
- HC-1's daemon integration, the syscall tracer and the periodic and status duties remain designed but unexecuted until `upmsd` exists;
- the checker found eight warnings and no unknowns on this host.

## 1. Ratified texts and files

Ratified at exactly these hashes; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Accepted-current D3 core for UPMS, replacing core 6.25 (`9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e`) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` | Accepted-current retrieval-and-scale annex, replacing the annex of 6.21 (`1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f`) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.22 (`afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Accepted executable evidence specification for Slice 1a-core, replacing evidence 1.24 (`e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3`) |
| `tools/hostcheck/upms_hostcheck.py` | `d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c` | The initial default of D4 0.36 §16.1 |
| `tools/hostcheck/test_upms_hostcheck.py` | `dadd2cdd6731f0eb7107374551bc15086050f2147170b91a5bee409ddf0e24b5` | Its unit tests, as realized for evidence HC-1(a) |
| `tools/hostcheck/TEST_MATRIX.md` | `478f65730ea37012e9884f8a8b98f7dfd91b2906cfb5e24060180c4ff20da8ab` | Its source-and-form test matrix |
| `tools/hostcheck/mutants.py` | `7b4fb9b6df64384fa0286c139a99bc50f50aa253f04228f5cd43aa9b677e67e5` | Its mutant runner and classifier, as realized for evidence HC-1(a) |

**The D3 set.** Unchanged by this record and still part of accepted-current D3:

- the anonymous-review annex 6.7 (`UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md`, `ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e`);
- the annexes core 6.26 names as unchanged parts of it;
- the D2 retrieval method 1.11 (`3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f`).

Core 6.26 changes no rule of 6.25. It:

- moves the 6.18–6.25 chronology into `UPMS_Architecture_Manual_Core_Chronology_6_18_to_6_25.md` (`06b09cc9caf9fd9f1ef7307401e06a645465d4ef0c75e500474a71bb1c040eb9`);
- binds the annexes by hash and makes §4.4 cite the invariants;
- records the R-20 dispositions;
- qualifies T148 in the annex (F621-01).

Where D1 1.20, D2 1.11 or an annex cites core 6.25 or the annex of 6.21, it is read as citing these successors.

**The D4 and evidence pair.** D4 0.36 and evidence 1.38 are ratified **as a pair**: each names the other in its "Bound with" line. D4 0.36 also names profile 0.42, which stays a **proposal** (§4).

Since 0.22, the D4 and evidence texts carry these changes:

- **Owner decisions:** D-145 (warnings for kept crash dumps and for hibernation onto unencrypted swap), D-146 (systemd-coredump needs both `Storage=none` and `ProcessSizeMax=0`) and D-147 (the check states its limits rather than emulating host software).
- **Author's scoping under D-147:**
  - systemd-coredump is never `INFO`;
  - storage presented as local is `INFO`, never `OK`;
  - a mutant catch is differential evidence, and no timeout is scored.
- **Repairs:** those found in review packages 1.28 to 1.40.

Their status lines predate this record. The texts are frozen and are not edited (`AGENTS.md`); this record is what changes their status.

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` | Astra (OpenAI): PASS for core 6.26 and retrieval annex 6.26; F626-01 nonblocking editorial |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_26_Change_History.md`, `..._6_26_Annex_Retrieval_Scale_Change_History.md` | `d1329b09b841cbc0cb46cab4d274a9dfa8ce3406ff71989f5a28c2fe50325ebf`, `fc94e5c3c7dbc5dbb747e79b06c6837eacbe4b6863e26255d7b273c8a0de8d5d` | Every edit from 6.25, quoted verbatim |
| `workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md`, `UPMS_R19_R20_Item_Closure_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9`, `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` | The findings ledger and the R-19/R-20 item closure behind 6.26 |
| `workplans/active/UPMS_Gate0_Specification_1_40_Astra_Review.md` | `d9c5543b44ac30690c608f35897be91a5e3033fa821f65a2d122ac77ea667008` | Astra: PASS for D4 0.36 and for evidence 1.38; checker and tests NO-PASS only for want of review outside their implementer family |
| `workplans/active/UPMS_Gate0_Specification_1_28_Astra_Review.md` to `_1_39_Astra_Review.md` | (bound in each round's request) | Astra: NO-PASS for the intermediate revisions, findings repaired in the successors; D4 0.34 and 0.35 PASS in packages 1.38 and 1.39 |
| `workplans/active/UPMS_Host_Check_Code_Review_Gemini_3_8_Flash.md` | `2c57ed7d324c54d2bd5a71f090593af32569443a4ab3986237d5febb2802cc89` | Gemini 3.8 Flash (Google), blind: PASS for the checker and tests and for the mutant runner; a concurring breadth review |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `526e4dbd6fd056562185779245f787946e9671316858a4ed01df0a0be4ecd708` | The author's mutant run against the ratified bytes: control 196 tests, 33 classifier checks, 95 mutants caught |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `1e2a3deb652066dade8d8456357a391ca6959d68362efa2759b54259855bb4c3` | The checker's run on the pilot host: eight warnings, no unknowns (a diagnostic snapshot, not qualification) |
| `workplans/active/UPMS_Owner_Decisions_Host_Check_Warnings_2026-11-06.md`, `..._Coredump_Processing_2026-11-06.md`, `..._Host_Check_Scope_2026-11-07.md` | `15bc6ce3be9516db38ea37bda5f23cdff17cc5bb34dd2daf0afde3cb43ca5ed4`, `1dcf14a53106a9fd1e1988ffab0e6bc729ca3f24823366d1d953ab7be284f39f`, `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` | D-145, D-146 and D-147, which these texts realize |

## 3. Decisions taken with the ratification

| ID | Decision (the recommendation as shown) |
| --- | --- |
| **D-148** | **TE-R11, TE-R17 and V4-12 are deferred explicitly.** Slice 1a keeps the bounded generic bearing and root-witness semantics of D1 1.20 and core 6.26. It claims no complete type-specific propagation (plausibility, adequacy, probability and other kinds) and no domain terminal-warrant rule ("where an argument may stop"). These items reopen in D1 before any capability relies on type-specific propagation or a terminal warrant. |
| **D-149** | **V4-15, the versioned SSDS exchange vocabulary, is deferred to the slice that integrates SSDS.** Slice 1a exchanges nothing with SSDS, and no accepted mapping is claimed until then. |

F626-01, the ambiguous sentence in the retrieval annex's status line, remains nonblocking editorial debt for the next annex revision, as the question stated.

## 4. What this does not decide

- **Gate 0 is not passed.** The pilot profile (candidate 0.42) stays a proposal. It waits on the second machine (identity, endpoints, failure domain) and an OpenBao deployment, then probes P-2, P-3, P-8 and P-10 (question 5). Nothing is implementation-qualified.
- **HC-1's integration duties** (daemon start, periodic and on-demand runs, the syscall tracer, status notices, restricted logging, exclusion from agent-facing results) remain unexecuted until `upmsd` exists. The standalone results come from Python 3.10, not the profile's Python 3.12.
- **Open items:** the core §18.1 ledger items not closed by 6.26, other than those D-148 and D-149 defer, remain as the ledger and the 6.26 review record them.
- **Unchanged:** D1 1.20, D2 1.11 and owner decisions D-1 to D-147.
