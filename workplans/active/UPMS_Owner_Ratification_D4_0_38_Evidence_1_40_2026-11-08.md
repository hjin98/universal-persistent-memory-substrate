# UPMS Owner Ratification of D4 0.38 with Evidence 1.40, 8 November 2026

8 November 2026 · ratified by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification record

**This is the product owner's ratification.** The author put one recommendation to the owner in `UPMS_Owner_Questions_6_2026-11-08.md` (SHA-256 `8b7c059ef9bf8f76aa1ca811d3507790f788f7d9fbc4da48f7d868234b1c5144`), question 1: ratify D4 0.38 with evidence 1.40. The owner answered **"Ratify as recommended"** (8 November 2026). Question 2 of that set (name the second machine, D-152) asked for information, not a decision, and remains open.

## 1. Ratified texts

Ratified at exactly these hashes; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_38.md` | `d6e0a9a6e71957140f03df43a02b2e78fc46ca78bc9abbf00a1bbf8e1b88bc7f` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.36 (`7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_40.md` | `09d5aab85c2af3112f2990b90e2693274385cd4c16c735d601c62308a040701b` | Accepted executable evidence specification for Slice 1a-core, replacing evidence 1.38 (`74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543`) |

**What they change.** They change exactly one rule, realizing owner decision D-150 (`UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md`, `d0712bbc…`) and resolving SERIOUS CHALLENGE SC-I2-01. The rule concerns an operation entry with no decision, no canonical idempotency row and failing preconditions:
- at **ordinary start-up** it is decided `void`, with its reason class and terminal receipt (§14.2(d));
- in **restore**, its scope is contained (`restore_unresolved`, §14.4).

Evidence 1.40 adds RL-1(n), which checks both dispositions on independent copies of one pre-resolution state, and maps C-14.2-13 to it. Nothing else changes. The change histories quote every edit:
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_37_Change_History.md` (`5570a53a…`);
- `…_0_38_Change_History.md` (`01428775…`);
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_39_Change_History.md` (`6554cc9e…`);
- `…_1_40_Change_History.md` (`a57829cb…`).

**Bound with.**
- The host-check files ratified with D4 0.36 (`UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md`) remain accepted at their hashes, since §16.1 is unchanged.
- Profile 0.44 (`UPMS_Pilot_Profile_Binding_Candidate_0_44.md`, `02176730…`) names these texts and stays a **proposal**.

Their status lines predate this record; the texts are frozen and are not edited (`AGENTS.md`). This record is what changes their status.

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Slice_1a_Core_Increment_2_Astra_Review.md` | `f34a3ddecd70c751b8822d7ee06149fa9ffc5757a1a785c1af05386cb75f94fd` | Astra (OpenAI): SERIOUS CHALLENGE SC-I2-01, the contradiction in D4 0.36 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_3_D4_0_37_Astra_Review.md` | `366f3c455afa7f116534c98f49c72402607fbb03a87bdc4be42a008b1cbb2e33` | Astra: the rule change sound on its own; SC-I3-01 in evidence 1.39 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_4_D4_0_38_Astra_Review.md` | `5cffb6bbfcef1997a8852d2c14964a05b9f94064fe001eba8691d52e40a6014d` | Astra: **PASS for D4 0.38 with evidence 1.40 as the successor pair of 0.36 and 1.38**; SC-I3-01 closed; change histories replay exactly |

Astra is outside the Claude author family.

## 3. Consequences

- The implementation moves from the interim start-up containment to the `void` decision at ordinary start-up; containment stays for restore, which is not yet implemented.
- RL-1(n)'s start-up half becomes realizable.

## 4. What this does not decide

- **Gate 0 is not passed.** It waits on the second machine and the OpenBao deployment (D-152), then probes P-2, P-3, P-8 and P-10.
- **Profile 0.44** stays a proposal.
- **The implementation** (`src/upms`) is not accepted: its tenth outside-family review gave a technical PASS, but implementation acceptance needs the Gate 1a-core evidence.
- **Unchanged:** D1 1.20, D2 1.11, core 6.26 with its annexes, and owner decisions D-1 to D-153.
