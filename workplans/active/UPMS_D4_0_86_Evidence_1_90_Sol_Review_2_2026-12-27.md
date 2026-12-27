# NO-PASS · D4 0.86 and evidence 1.90

Codex Sol, independent of the Claude author, under SSDP 7.2.1, 27 December 2026. Material findings follow.

| Document | SHA-256 |
| --- | --- |
| D4 0.86 | `5801997f6a5bcb13d6c5a42da2822179ed12f3556202b81c7e12056f8bbb2974` |
| Evidence 1.90 | `eb2b80d331e6e4f0e9598beea9580dcad1d348129d05077e00d5524d3b4482b2` |
| Change map | `2f8feea51383eacbf17189f11071a689373c8556cb33b379aa6a0c260edae728` |

## Findings

- **F-B73-01 · Must · D4 §12.6 and evidence §4.10 W-90 (F-B72-08).** “Completion (core 6.29 §12.7)” now heads A22’s rule. The cited edition expressly allows completion when “no archive was written while the content existed,” which A22 disallows. Cite core 6.34 §§12.4 and 12.7 as amended by A22. In W-90, “Core §§9.4, 12.4, 15 (D1), 15.1” needs to point to core 6.34 as amended by A21. Evidence still labels the older versions “Parents (accepted-current)” and lacks D4’s new reading rule.
- **F-B73-02 · Must · D4 §5.4 point 4 (F-B72-05).** `If no authorized attempt can finish the comparison, “A refusal for time” (§15) applies.` This also directs a failed comparison read caused by a database fault to the time rule. A15 gives `key_deadline` for a pre-commit time refusal. Say “If the §15 time limit prevents completion of the comparison, apply §15’s time-refusal rule.” The §15 wording “This rule authorizes no partial durable checkpoint” preserves A15’s limit and A27’s separate authority for sealed parts.
- **F-B73-03 · Must · Evidence W-75.** A25 part B says “Idleness alone cannot establish private work.” The row drops that limit on what its report on reply time and cutoffs may infer. Carry the sentence into W-75. T56’s restriction and deletion checks, T144’s delta check and the release duties survive.
- **F-B73-04 · Must · Change map, “For the owner.”** Disclose the selection of Appendix B rows where coverage labels “hold for the unchanged duties only” (A15.N2 and A21.T4.27), the “unbounded write” mutant retained in V-60, the decision to leave A4’s “overview rows” unnamed, the retained 8c-only branch in W-64, and the omitted A25 inference limit. Identify the remaining core references in F-B73-01. Item 12’s “Two paragraphs with conditions” miscounts the paragraph in D-236 §4. Item 16’s “The whole rule stands in the column ‘Code’” describes the first build. A16 supplies prose.

## Recheck and coverage

F-B72-01, -02, -03, -04, -06, -07, -09 and -10 close. A10 expressly says “one write that has begun.” CM-8 copies A28’s `bare` fixture instruction, including proof that both controls fired. Its undefined label comes from the source. W-90 R3’s §5.4 identifies A8’s private verification and comparison without point numbers. Q1 is equivalent in all three places. The installation’s adoption preserves already recorded completion and existing holds. D-233 supplies no calendar date or schema trigger.

`python3 cons086/apply.py workplans/active --check` reproduced all three files. A one-byte mismatch exited 1. Replay through record 29 matched both prior specification hashes. Independently applying record 30 accounted for every specification delta, six D4 lines and nine evidence lines. The input manifest hash matches the first review. The former map is represented only by its hash here, so its prose delta could not be verified.

Fresh reads covered Appendix B’s A15/A21 coverage limits, W-39’s A9/A14/A28 restore controls, and W-75 with T56 and T144 under A25. Scope was A11 choice 1 and A27 part A. Text variants compared were the ratified sources and the two builds. Null realized-results envelope. No product or analysis variants compared. No judgment relied on a recorded D1/D2 tension.
