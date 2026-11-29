# UPMS Owner Decision: the Recovery-Fit Increment (D-199), 29 November 2026

29 November 2026 · decided by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · decision record

**This is the product owner's decision.** Owner Questions 19 §3 (`UPMS_Owner_Questions_19_2026-11-28.md`, `bec18839173783dafe91741de1a1d71a44abac5e652ae44d171bae8de7b73c4b`) asked whether Claude may repair the other operations' routed recovery defects in their own "recovery fit" increment after 11b. Owner Questions 22 §3 (`UPMS_Owner_Questions_22_2026-11-29.md`, `72a8ea9256fa4c5d17a6216f7782f4e2c2bdc8f1d24eb9bd7ed474b8d08ef4ed`) carried it as still open.

After D-197 and D-198 (`UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md`, `3bada12f785e20ea4466930d735581037382da2214f793ecb00af225d338e37d`), Claude asked in the Code tab: "May I repair the other operations' recovery defects (set 19 §3) in their own increment?" The owner answered **"Yes start it"** (29 November 2026).

## D-199

- **Claude may repair, in their own increment, the recovery defects that D4 0.61 reading R-37 states as open and routed** (SC-I11AR7-01, F-I11AR7-01). Evidence row C-10.3-22 names them:
  - `delete_preview`, `delete_confirm`'s fresh preview and `deletion_status` copy their whole arguments into the recovery call, so a call over many targets can exceed the 256-token envelope;
  - event `expand`, the overview's fallback and `explain_access` offer calls without the task reference.
- **The increment is 11c, "recovery fit".** It starts from 11b as accepted at `dce85c8` (D-198), on its own branch.
- **What still needs the usual process.** Where the repair needs a contract change (for example, a recovery by reference for previews, as `plan_ref` serves `search` and `discover`), it goes into a D4 revision and its evidence revision. Those bind only after independent review and an owner ratification record that binds them by hash. 11c is accepted only by the owner's ruling after its review.

## The owner's direction on usage

In the same message the owner directed: "Balance the usage normalized for remaining days until refresh between you two." Claude and Codex split the work by each account's remaining usage per day until its reset, keeping a reserve on both for cross-family review. This is a working direction, not a product decision.

## What this does not decide

- **Owner Questions 16 §8 and §11 stay open:** SC-I11A-01 to 03, and the reading of core §7.4 for tagged records in the E2 index.
- **Not accepted:** increment 11c, any later increment, the assembled contract cases, Gate 1a-core and deployment.
- **No push, merge to `main` or tag** is authorized by this record.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-198.
