# UPMS Gate 0 Owner Questions, Set 5: Core 6.26, the Host Check Successor and Deferred Scope, 7 November 2026

7 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority you delegated on 7 November (D-147) · owner questions, not decisions

While you were away I ran the revise-and-review cycle with Codex: GPT-6.1 Sol implemented the checker and test changes to my briefs, I verified them and wrote the runner, specifications and records, and GPT-6 Astra (high effort) reviewed. Astra is outside the Claude family but shares the OpenAI family with Sol, so for the checker and tests Sol wrote I also ran a blind review by Gemini (Google family). Regular decisions I made myself are recorded in the change histories and in `history/SEMANTIC_EVOLUTION.md`; the questions below are the ones that are yours. Nothing has been pushed.

## 1. Ratify core 6.26 with retrieval annex 6.26?

**What you are deciding.** Whether these replace core 6.25 and the retrieval-and-scale annex of 6.21 as accepted D3 architecture. They change no rule: they move the 6.18–6.25 chronology into its own file, bind the annexes by hash, make §4.4 cite the invariants, record dispositions for R-20 (7b, 8, 9, S8, S10) and qualify T148 (F621-01). The anonymous-review annex 6.7 and D2 1.11 stay as they are.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` |

Review: **PASS** for both in `UPMS_Candidate_6_26_Astra_Review.md` (`e9471d1b…`), from Astra (OpenAI family, outside the Claude author family), with one nonblocking editorial finding, F626-01 (an ambiguous sentence in the annex's status line), left for the next revision.

**Recommendation:** ratify with these hashes.

## 2. Ratify the host check successor (D4 0.36, evidence 1.38, the checker files)?

**Where it stands.** Since D4 0.22 was ratified, Astra (GPT-6 Astra through Codex, high effort) reviewed thirteen successor rounds (packages 1.28 to 1.40). The findings per round fell from 8 to 0. Round 1.40 gave **PASS for D4 0.36 and PASS for evidence 1.38**, with no Serious Challenge and no technical blocker in the checker or its tests (`UPMS_Gate0_Specification_1_40_Astra_Review.md`, `d9c5543b…`). A blind review of the code from the Google family, Gemini 3.8 Flash through `agy`, also gave **PASS** for the checker with its tests and for the mutant runner, with no finding (`UPMS_Host_Check_Code_Review_Gemini_3_8_Flash.md`, `2c57ed7d…`).

Under D-147 I made three scoping decisions instead of emulating host software:

- systemd-coredump is never reported as keeping nothing: `UNKNOWN` when disabling settings appear, a warning otherwise;
- a disk presented as local is `INFO`, with its physical backing stated as unexamined, never `OK`;
- a mutant catch is described as differential evidence under a stated assumption, and a timeout is never scored as a catch.

Other substantive changes since 0.22:

- **crash dumps:** apport always warns (D-145); systemd-coredump keeping nothing needs both settings (D-146);
- **dm-crypt:** findings relying on it state the null-cipher residual;
- **input validation:** numbers are read only as ASCII decimal digits and compared by value;
- **no account lookups:** none before the deadline;
- **evidence harness:** the mutant runner was rebuilt to place failures from the traceback.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` |
| `tools/hostcheck/upms_hostcheck.py` (the initial default of D4 §16.1) | `d2261be4a2dc98bd6ea2d23c23e246a625f95a37feca5c85d5002bb41efea18c` |
| `tools/hostcheck/test_upms_hostcheck.py` | `dadd2cdd6731f0eb7107374551bc15086050f2147170b91a5bee409ddf0e24b5` |
| `tools/hostcheck/TEST_MATRIX.md` | `478f65730ea37012e9884f8a8b98f7dfd91b2906cfb5e24060180c4ff20da8ab` |
| `tools/hostcheck/mutants.py` | `7b4fb9b6df64384fa0286c139a99bc50f50aa253f04228f5cd43aa9b677e67e5` |

**Independence.** The checker and tests were written by Codex on GPT-6.1 Sol (OpenAI), and Astra (also OpenAI) reviewed them, so Astra's review is not independent of their implementer; I (Claude) wrote the briefs, the runner and one small checker edit. AGENTS.md says same-family review is not independent. Gemini supplies the review from a third family. Its earlier PASSes were lenient and were overturned by Codex, so I treat this one as a concurring breadth review, not an adversarial search; read together with Astra's thirteen adversarial rounds, I judge the evidence sufficient for an advisory, never-blocking check.

**What stays open after ratification.** HC-1's daemon integration, the syscall tracer, and the periodic and status duties remain designed but unexecuted until `upmsd` exists. The standalone results come from Python 3.10, not the profile's 3.12.

**Recommendation:** ratify D4 0.36 with evidence 1.38 and the four checker files above as a pair, replacing D4 0.22 and evidence 1.24, recording that the outside-family code review is Gemini's concurring PASS and that integration duties remain unexecuted. Profile 0.42 stays a proposal (it waits on question 5).

## 3. Type-specific propagation and terminal warrants (TE-R11, TE-R17, V4-12)

**What you are deciding.** The findings ledger leaves these open as scope, not as defects: accepted D1 and core define a generic bearing and finite root-witness mechanics, but not propagation rules for every finding type (plausibility, adequacy, probability) or where an argument may stop in each domain.

**Recommendation:** defer them explicitly. Keep the bounded generic bearing and root-witness semantics for Slice 1a, record that no complete-propagation or terminal-warrant claim is made, and reopen them in D1 before any capability relies on type-specific propagation.

## 4. SSDS exchange vocabulary (V4-15)

**What you are deciding.** Whether a versioned exchange vocabulary with SSDS must exist before the next accepted slice.

**Recommendation:** defer to the slice that integrates SSDS; Slice 1a exchanges nothing with SSDS.

## 5. Gate 0: the second machine and OpenBao

Unchanged, and only you can supply them: the second machine (its identity, endpoints and failure domain) and an OpenBao deployment, then probes P-2, P-3, P-8 and P-10. On this host the check's run of record still shows eight warnings: `/swapfile` (you intend to turn it off), hibernation with that swap unencrypted, apport keeping crash dumps, and the session records of Codex (two places), OMP, Claude Code and Antigravity in your home directory (`probes/gate0/results/hostcheck_2026-11-06.json`).

**Recommendation:** when convenient, name the second machine and decide whether I may install OpenBao (a dev-mode install on this host would not satisfy P-8, which needs the profile's deployment).


## How to answer

A short reply is enough. For example, "Ratify 1 and 2, defer 3 and 4 as recommended" would let me write the ratification and deferral records with these hashes. Question 5 can wait until you have the machine.
