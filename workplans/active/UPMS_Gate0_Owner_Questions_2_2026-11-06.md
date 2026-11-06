# UPMS Gate 0: Remaining Questions for the Owner, 6 November 2026 (second set)

6 November 2026 · prepared by Claude (AI, Opus 5.5) after the owner's decisions D-123 to D-132 and the Codex reviews of packages 1.7 and 1.8 · **not a decision record**: nothing here is decided

The first set (`UPMS_Gate0_Owner_Questions_2026-11-06.md`) was answered "I accept all. Proceed." (D-123 to D-132; erratum 1). What follows is what still needs the owner, after the probes that could run locally and two more Codex rounds (`UPMS_Gate0_Specification_1_8_Independent_Review.md` is the latest). Each says what it unblocks and what the author recommends; the recommendation is not a decision.

## 1. State

| Deliverable | Codex decision (package 1.8) |
| --- | --- |
| D4 specification 0.9 | **PASS**, D-123 satisfied; not yet ratified |
| Evidence specification 1.6 | **PASS**, D-123 satisfied; not yet ratified |
| Profile 0.10 | **NO-PASS**: owner bindings, P-2/P-3/P-8/P-10 and the context rule missing |
| SC-P6-01 (context allocation with Codex) | **Sustained**; revision 2's option D "not ready for adoption as written" (F-G0-65) |
| Confirmation record revision 3 | **Fit** for a "Confirm as listed" answer, read as direction-only acceptance plus the listed rows |

## 2. Questions

| # | Question | Unblocks | Author's recommendation |
| --- | --- | --- | --- |
| 1 | **Ratify** the D4 specification 0.9 and the evidence specification 1.6 at their hashes (`790ffd76…aaf21`, `827271d7…23e0a5`)? | Accepted-current specification and evidence for Slice 1a-core; Gate 0's specification items | Yes. Their context-allocation parts stay fail-closed until SC-P6-01 is resolved, which the reviews say is coherent |
| 2 | Answer the **confirmation record** (`UPMS_Gate0_Confirmation_Record_Proposal_D1_D100_2026-11-06_Revision_3.md`): "Confirm as listed", or name the rows to change? | The proposal and D-1 to D-100 items of Gate 0 | Confirm as listed. The core §18.1 check of earlier review findings stays open separately; the author will prepare a findings ledger for review |
| 3 | **Hook probe for SC-P6-01:** review the probe hooks through Codex's `/hooks` trust mechanism (or allow `--dangerously-bypass-hook-trust` for one synthetic run), so that the author can record what `PreModelRequest` and `PostModelRequest` deliver, including the failure and duplicate-call cases Codex asked for (F-G0-65)? | Whether option D can be made sound | Yes, trust the two logging hooks for the probe only. The author's own attempt to use the bypass flag was refused by the session's safety classifier and was not worked around |
| 4 | **Which weaker guarantee** should D3 develop if a conforming path is not found: a release cap tied to request boundaries and the room left at the last request (D), or a simple fixed byte cap per interval (C)? Either replaces "20% of remaining input" with a weaker, named guarantee | The context rule, without which no memory reaches Codex | Decide after question 3's probe; lean to C if the hooks cannot be made authoritative, since it is the simpler honest rule |
| 5 | **Secondary machine:** which machine, site, endpoints and failure domains (D-125)? | P-2, P-3, P-10; single-node durability | A second machine you control, off this site |
| 6 | **OpenBao recovery:** where are the unseal material and recovery credentials kept, off both nodes (D-126)? | P-8; payload encryption and erasure | Offline, for example a password manager plus a printed copy |
| 7 | **Encrypted 64 GiB volume** (D-127): will you create a LUKS2 volume for the UPMS data directory, and how should swap and temporary files be handled? | Storing real memory content; the allocation quota | A dedicated LUKS2 volume; encrypted swap or none |
| 8 | **Capture path** (D-129): MCP-only with its declared gap, or keep qualifying the session-log adapter? | Capture coverage | Start MCP-only; qualify the adapter in parallel |
| 9 | **D-130 reading:** do you confirm that running the probes that need neither the secondary node nor the KMS first was within your authorization (erratum 1)? | Standing of the probes already run | Confirm |
| 10 | After calibration: which qualification claims, limits and resources (D-132)? | Qualification | Unchanged: after calibration |

## 3. Not owner questions

The four findings of the package 1.8 review that the author can repair: F-G0-66 (telemetry trace), F-G0-67 (profile capacity row) and F-G0-68 (confirmation guidance) are repaired in probe results revision 3, profile 0.10 and confirmation revision 3, not yet re-reviewed; F-G0-65 is design work for option D that waits on question 3.
