# UPMS Owner Decision D-174: The Library-Level P-13 Run Counts for Gate 0, 21 November 2026

21 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · owner decision record

**This is an owner decision.** It answers the question Claude put to the owner on 21 November 2026, after the P-13 rerun under profile 0.60: does this library-level P-13 run count as P-13's evidence for Gate 0?

The run:
- **Record:** `workplans/active/UPMS_Gate0_Probe_P13_Full_Profile_0_60_2026-11-21.md`, SHA-256 `b0a1f52778243d933a542bb63fb47f78658b3ef79d42ab74c216a800e5b86819`.
- **Result:** `probes/gate0/results/p13_full_0_60.json`, SHA-256 `7f87a98e39fa13f44c15bbb3ac93f26fb80a70d483b3efae1b1915be739d4d69`.
- **Outcome:** passed at library level under the ratified profile 0.60 §6, all 20 checks. Credential replacement (D4 0.51 §14.7) was included, and there was no daemon, socket or front end.

## 1. What the owner said

> "Yes, it counts."

## 2. Decision

| ID | Decision |
| --- | --- |
| **D-174** | **The P-13 run of 21 November 2026 counts as P-13's evidence for Gate 0, at library level.** Gate 0 does not require P-13 to be repeated through a daemon, socket or front end. The limits of the run's record (its §5) stay attached to this evidence. |

**Not decided here:**
- **Gate 0 passage.** P-8 has not run, and Gate 0 needs every probe the profile requires.
- **Earlier runs.** The P-13 run of 19–20 November 2026 (`UPMS_Gate0_Probe_P13_Full_2026-11-20.md`) ran under profile 0.58's oracle, before §14.7 was built. D-174 does not make it P-13's evidence.
- **The open findings.** F-P13S1-RUN-01 (download at 92% of the per-call timeout, proposed medium) and the language-tagging cost finding stay open at D4. D-174 neither closes nor accepts them.
- **Acceptance.** It accepts no implementation and authorizes no deployment.

## 3. What this means

- For Gate 0, P-13 is met at library level. P-14 and P-15 have also run and passed. P-8 remains, and so does whatever else Gate 0 requires that this decision does not address.
- **Revisit:** if a ratified revision changes P-13's oracle, or a change to §14 invalidates the code this run exercised (commit `f6de58c`).
- **Unchanged:** every accepted text, and owner decisions D-1 to D-173.
