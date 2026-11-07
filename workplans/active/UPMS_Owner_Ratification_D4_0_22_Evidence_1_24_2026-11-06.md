# UPMS Owner Ratification of the D4 Specification 0.22 and Evidence Specification 1.24, with the Host Check, 6 November 2026

6 November 2026 · ratified by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification record

**This is the product owner's ratification.** The author asked "Ratify D4 0.22 with evidence 1.24 and the checker package?", with the recommendation in `UPMS_Gate0_Owner_Questions_4_2026-11-06.md` (`1edabbe61fb534cac887896103c712cf1eca615aa8239ecb73b11ac46ee01276`) §1. The owner answered **"Ratify as recommended"** (6 November 2026). Before answering, the owner was told: that Codex is the same, non-blind reviewer in every round; that the parts of HC-1 needing `upmsd` (daemon integration, the syscall tracer, the periodic and status duties) are specified but unexecuted; and that the checker found five warnings and no unknowns on this host.

## 1. Ratified texts and files

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.16 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` | Accepted executable evidence specification for Slice 1a-core, replacing evidence 1.14 |
| `tools/hostcheck/upms_hostcheck.py` | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` | The initial default of D4 0.22 §16.1 |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` | Its unit tests, as realized for evidence HC-1(a) |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` | Its source-and-form test matrix |
| `tools/hostcheck/mutants.py` | `cdcc1dafdafdaee5b91f5e708d39d1a186b0f04e878a30b382e5b13e49a28abe` | Its mutant runner and classifier, as realized for evidence HC-1(a) |

D4 0.22 and evidence 1.24 are ratified **as a pair**: D4 0.22's "Bound with" line names evidence 1.20, which 1.24 replaces by four edits to HC-1(a) alone, reviewed in packages 1.23 to 1.26. Their status lines predate this record and the texts are not edited. With D4 0.22 the owner accepts §16.1 and §20 as written, in particular that `upms status` shows unknowns as well as warnings.

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Gate0_Specification_1_26_Independent_Review.md` | `4832291febbfee42a5a5cf42261f4ee2a74ac7a4646f78c6bdb5611591d80863` | Codex: PASS for evidence 1.24 and the checker package; D4 0.22 PASS retained |
| `workplans/active/UPMS_Gate0_Specification_1_22_Independent_Review.md` | `3cd4ab54587078f040736ce074758819795ee9ae24e7d0423dd402f21553bd88` | Codex: PASS for D4 0.22 |
| `workplans/active/UPMS_Gate0_Specification_1_17_Independent_Review.md` to `_1_21_`, `_1_23_` to `_1_25_` | (bound in the review requests of each round) | Codex: NO-PASS for the intermediate revisions, findings repaired in the successors |
| `probes/gate0/results/hostcheck_mutants_2026-11-06.md` | `0160cce311bd9f83b1807d0b139ff27460aa585bb2ab37228f87396a7b91836b` | The author's mutant run against the ratified bytes: control 110 tests, 13 classifier checks, 38 mutants caught |
| `probes/gate0/results/hostcheck_2026-11-06.json` | `2c96bc16a58d82fd8ed7bd6e2406400549cd0ad9a102631886dfd502e6ac347a` | The checker's run on the pilot host: five warnings, no unknowns (a diagnostic snapshot, not qualification) |
| `workplans/active/UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md` | `cb20a7fefc2c3b5428ade0ce2266394aabcbec606da5452b41299b8680cda05c` | D-144, which these texts realize |

## 3. What this does not decide

The question of a fresh reviewer outside both the Claude and OpenAI families (owner questions set 4, §2) remains open. Gate 0 is not passed: the profile (candidate 0.28) awaits the second machine and OpenBao, probes P-2, P-3, P-8 and P-10, and the core §18.1 findings ledger. HC-1's daemon integration, syscall tracer and periodic and status duties remain unexecuted until `upmsd` exists. Owner decisions D-1 to D-144 stand.
