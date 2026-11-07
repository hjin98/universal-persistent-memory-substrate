# UPMS Gate 0 Owner Questions, Set 4: the Host Confidentiality Check, 6 November 2026

6 November 2026 · prepared by Claude (AI, Opus 5.5) · owner questions, not decisions

The host check that D-144 asked for has passed technical review: Codex reviewed it in twenty rounds (packages 1.17 to 1.26), and the last two gave **PASS** for the D4 specification 0.22 and then for evidence 1.24 with the checker package (`UPMS_Gate0_Specification_1_22_Independent_Review.md`, `UPMS_Gate0_Specification_1_26_Independent_Review.md`). Codex is the same, non-blind reviewer as in every earlier round. No ratification follows from a review; these questions are yours.

## 1. Ratify the host check?

**What you are deciding.** Whether the host check becomes accepted D4 authority, so implementation can follow it. It reads the host and reports; it never changes a setting and never blocks UPMS (D-144).

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_22.md` | `afab1a1500c002c90363189bab6e51c8aa60516e74a3f064bb5d57ff5e144b3f` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_24.md` | `e57355bef5cf87c5def6210b4a265f0aa0999e0179884f9f7a8f2b1b7594a2a3` |
| `tools/hostcheck/upms_hostcheck.py` (the initial default of D4 §16.1) | `897082d62655b349822286d03097c398930f5ee92d55773d3e7881051a673dc5` |
| `tools/hostcheck/test_upms_hostcheck.py` | `c5e8e55579e349df7caf59508dee7e75f831753bae68e6a819e16166a23182d4` |
| `tools/hostcheck/TEST_MATRIX.md` | `69df0a0906ff0f7f8c77e2f5bfe32cb76fc65b573333496bcbd316cb935c898f` |
| `tools/hostcheck/mutants.py` | `cdcc1dafdafdaee5b91f5e708d39d1a186b0f04e878a30b382e5b13e49a28abe` |

They would be ratified **as a pair**, as D4 0.16 was with evidence 1.14: D4 0.22's "Bound with" line names evidence 1.20, which 1.24 replaces by four edits to the mutant-evidence rule alone. Ratifying would replace D4 0.16 and evidence 1.14 as accepted. What it carries, beyond 0.16: §16.1 and §20. In particular, `upms status` shows unknowns as well as warnings (the question the round 27 review raised), every warning and unknown says what you can do, and a setting that cannot be read is never reported safe.

**Recommendation:** ratify, with the hashes above. What stays open after ratification: HC-1's daemon integration, the syscall tracer and the periodic and status duties are specified but unexecuted until `upmsd` exists. They remain recorded as unexecuted, as Codex asked.

## 2. A fresh reviewer for the next work?

**What you are deciding.** Whether later candidates are reviewed by a second reviewer outside both the Claude and OpenAI families, besides Codex. Codex has asked this in the last several rounds, because one reviewer that has seen every round shares more blind spots with the author over time. It needs a second CLI and account (for example Gemini) that I can run the same way, or your choice of reviewer.

**Recommendation:** yes for the next D1 to D3 change, and for Gate 0 passage itself; not required for this ratification, which Codex reviewed adversarially down to its test harness.

## 3. What remains for Gate 0

Unchanged by this work: the second machine and an OpenBao deployment, then probes P-2, P-3, P-8 and P-10; the core §18.1 findings ledger. On this host, the check's run of record (`probes/gate0/results/hostcheck_2026-11-06.json`) still warns about `/swapfile` (you intend to turn it off) and the session records Codex, OMP and Claude Code keep in your home directory.
