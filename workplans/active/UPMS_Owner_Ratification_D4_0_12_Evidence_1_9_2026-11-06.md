# UPMS Owner Ratification of the D4 Specification 0.12 and Evidence Specification 1.9, with Decisions D-138 to D-142, 6 November 2026

6 November 2026 · ratified and decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification and decision record

**This is the product owner's ratification.** The author asked "Ratify D4 0.12 and evidence 1.9 at their reviewed hashes?" and listed the questions still open. The owner answered **"I ratify both, and I accept your recommendation for the open questions. If you still want me to answer, at least explain what I am deciding on."** (6 November 2026). The author reads "the open questions" as the open questions of the second set (`UPMS_Gate0_Owner_Questions_2_2026-11-06.md`, SHA-256 `e1eccd8f6b2b0ede173479cec5e2b5b4d36c2eb665d9a8b7d76a16dfc5df4aad`): its questions 2 and 5 to 10, which the third set left open. Where a recommendation names a fact or an action only the owner can supply, this record says so (§4) instead of deciding it. Before answering, the owner was told that Codex is the same, non-blind reviewer across all rounds, that the reviews are documentary, and that no case has run.

## 1. Ratified texts

Ratified at exactly these hashes; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_12.md` | `65f480342b1ea0291b39c5766265e629827445b1b592b3dd3d353e082bb42076` | Accepted bounded D4 specification for Slice 1a-core (core 6.25 §16, Gate 0) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_9.md` | `5375384215d4372768463cc8620fa368805648723945df92e264243f2d1b1d72` | Accepted executable evidence specification for Slice 1a-core (core 6.25 §16, Gate 0) |

Their own status lines ("PROPOSED. Not accepted, not ratified") predate this record; the texts are frozen and are not edited (`AGENTS.md`). D4 0.12's status line says implementation may not start "until the owner accepts it after independent review" (core §1.3); this record is that acceptance for the specification. **Gate 0 is not passed** (§4), and implementation evidence is owed under the evidence specification, none of which has run.

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Gate0_Specification_1_11_Independent_Review.md` | `4119e54bcdc88f18fb252d0700dc8b5a3d094795cbdfb1ddcfe9e6dca11bb5a4` | Codex: PASS for D4 0.12 and evidence 1.9 as Gate 0 deliverables; NO-PASS for profile 0.13 |
| `workplans/active/UPMS_Gate0_Specification_1_9_Independent_Review.md`, `_1_10_` | `a774641f…598f203`, `f4d4808d…557cb27` | Codex: NO-PASS for the 0.10/1.7 and 0.11/1.8 revisions, findings repaired in the successors |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_10_Change_History.md` to `_0_12_` | `8e234879…2e856`, `11072a5d…a395a24`, `f1974532…a94c` | D4 edits 0.9 → 0.12, reconstructed byte for byte by Codex |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_7_Change_History.md` to `_1_9_` | `c8b625bf…f073f5`, `c1be9245…617808`, `01020db9…b498` | Evidence edits 1.6 → 1.9, likewise |

The earlier Gate 0 reviews (packages 0.1 to 1.8) are indexed in `workplans/README.md`.

## 3. Decisions on the open questions (the recommendations as shown)

| ID | Question (second set) | Decision |
| --- | --- | --- |
| **D-138** | 2: the confirmation record | **"Confirm as listed"** for `UPMS_Gate0_Confirmation_Record_Proposal_D1_D100_2026-11-06_Revision_3.md` (SHA-256 `3191a1ed3e03b24be62aa9f9e2bdfe05d7280a24054ec6c2cce9c45d3fd2e579`): the proposal v0.1 (`UPMS_Theory_Evidence_Memory_Proposal_v0.1.md`, SHA-256 `0053686dad6d1ca88d6b95daa9c22120c8eb4a08c3f43dc58d6053735b3dcbdc`) is accepted **as the direction record only**, its own contracts not accepted as specifications, the ratified D1, D2 and D3 texts governing where they differ, and **no technical finding closed** by this confirmation; decisions D-1 to D-100 are confirmed with the record's recommended answer for each row and its resolutions §3. The core §18.1 check of earlier review findings stays open; the author prepares its ledger. |
| **D-139** | 6: OpenBao recovery | The OpenBao unseal material and recovery credentials are held **offline, off both nodes**: in the owner's password manager, with a printed copy kept apart from both machines. |
| **D-140** | 7: encrypted volume | UPMS data lives on a **dedicated 64 GiB LUKS2 volume** mounted as its data directory; **swap is encrypted or disabled**. The author observed the host's existing 64 GiB `/swapfile`, unencrypted and unused at the time of writing; it must be encrypted (for example with a random key each boot) or switched off before real memory content is stored. |
| **D-141** | 8: capture path | The pilot **starts MCP-only**, with its declared capture gap; the session-log adapter is qualified in parallel and enabled only by a later profile revision after its coverage is shown. |
| **D-142** | 9: D-130's reading | **Confirmed:** running the probes that needed neither the secondary node nor the KMS before questions 3 to 5 were answered was within the owner's authorization. |

Question 10 (qualification claims) stays after calibration, as D-122, D-132 and D-137 already say. Question 5's recommendation ("a second machine you control, off this site") restates D-125 and names no machine (§4).

## 4. What this does not decide, and what only the owner can supply

- **Facts and actions, not decisions.** The **second machine** (which one, at which site, how it is reached, and whether the recovery-log copy can sit on a third place); **creating the LUKS2 volume and handling swap** (both need root on this host); and **setting up OpenBao** on the two machines and storing its recovery material as D-139 says. The author cannot do these from its sandbox and does not hold credentials.
- **Gate 0 is not passed.** The profile needs those bindings, and probes P-2, P-3, P-8 and P-10 must run on them and be reviewed; the core §18.1 findings check is open.
- **Unchanged:** D1 1.20, core 6.25 with its annexes, D2 1.11, and owner decisions D-1 to D-137, now with D-1 to D-100 confirmed by D-138.
