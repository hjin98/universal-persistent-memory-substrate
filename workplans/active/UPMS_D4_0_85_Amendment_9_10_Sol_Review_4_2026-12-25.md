# Sol review 4 · 25 December 2026 · SSDP 7.2.1

**Overall PASS. Amendment 9 draft 5 PASS for owner ratification. Amendment 10 draft 3 PASS for owner decision on the recommended choices.** Sol reviewing Claude's D4 and evidence changes. Review 3's limits carry forward. Only must blocks.

## Material finding

**F-A9-36 · limit · Amendment 10 Q4, Today.** “Your own last one in both cases” overstates what the exported program selects. In W-48 before C, with only that task, `checkpoint.latest_rows` yields B alone. Then `overview.assemble` filters by principal, drops B and has no watermark in either view. The owner could expect the overview already to start at A. Replace the last sentence with “Today both views can lose your starting point when a colleague saves a newer checkpoint for the same task.” This affects the description of the program only.

## Decisions

1. **PASS.** F-A9-34 closed. While restore still requires the secondary, a missing log copy blocks ordinary reads without admission (A9). Establish readiness with all three services first. Immediate log-only loss then permits search and leaves a logged correction pending (§§14.2–3). Disable with proof, replay and a complete local log, and refusal while awaiting attestation, agree with §14.5.
2. **PASS.** A10 Q4 PASS. F-A9-33 closed. §12.2 chooses readable, unsuppressed B by any author. Amendment 2 gives it page-one priority and continuation uses B's watermark. §11.1 independently names the reader's own eligible A across tasks and sessions, then C, with seven days absent an eligible personal checkpoint. W-48 distinguishes the intervening change. W-47 requires one constant warning even with no open task. Q1 PASS, F-A9-35 closed by both stale re-deliveries without tokens and independent addition during the delay. Q5 PASS, I-5 specifies a non-bulk follower subject to the clock. Q2, Q3 and Q6 retain Review 3's PASS.
3. **PASS for each text and jointly.** Both parent hashes match Review 3. Regenerated unified diffs matched both supplied bodies byte for byte excluding path and timestamp headers. Only the mapped edits and change maps changed.

## Evidence and limits

Two complementary textual revisions evaluated, A9 4→5 and A10 2→3, each against its parent. Static comparison, searches and source inspection yielded F-A9-36 only. No agents. Zero realized variants. No realized results produced, run or reviewed. Null envelope includes no tests, datasets, measurements, selection or qualification. Source inspection covers the exported selection path only.

Searched W22 and Open Text for D1 F-46.3 (D-209), F-46.2 (F-A4-14/21, D-214), F-54 sizes, F-D122-01 (F-39 editorial debt), F-W26-01 (deleted status), D2 SC-D205-R3-01 (D-207/208), F-D207-R3-01 (§10.8 wording) and Amendment 6's one-span evaluation limit. Found the recorded dispositions, including open editorial, status and measurement issues. No new conflict in these edits. External registers and history beyond the export were unreachable.

### Inputs read in whole or part · SHA-256

- `UPMS_D4_0_85_Amendment_9_Draft_4_2026-12-25.md` `dd9133a3986a5851837473ee9792f8dd8ff3ffed338bb9a02d1a1dce0d5c41d4`
- `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f`
- `UPMS_D4_0_85_Amendment_10_Draft_2_2026-12-25.md` `3ccbfce850ec57c76a7aa1405d0a81b53a60abd0a05048181670abe035f9cda1`
- `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md` `18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681`
- `UPMS_D4_0_85_Amendment_9_10_Sol_Review_3_2026-12-25.md` `e584bbd784e81cab265ad90a3ebcd0495a2a8c6980bf48d7d50d44649d9a76c7`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md` `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c`
- `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`
- `UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b`
- `UPMS_Increment_16c_Open_Text_Points_2026-12-25.md` `d683e86d09fc7ea3b5c1c48ecfd0f06ece3cf07571e12bbf128fcd880f46bb6e`
- `overview.py` `ffd46feda3e3bc69ac8288fe38fb06300a5d3bcaf2afb4f79633d2a308b73a21`
- `checkpoint.py` `206622e58cb009039dcae4654c22a435dee26c5ed9713194d63d57ee616d784d`
- `a9.diff` `b270060e4b34f69c841be1b2e7002187fa4339fa3bccccaf4dd1e66cea1f5eeb`
- `a10.diff` `993a05fd60fcce4df3ecd0946a2c59a37e65c37695250ce8e0ef4e35cccc2945`
