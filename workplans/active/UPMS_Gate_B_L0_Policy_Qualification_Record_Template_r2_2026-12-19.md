# Gate B L0 policy qualification record r2

Blank owner template under SSDP 7.2.1. Copy it into the evidence directory for each setup. Use it before any scratch key is created. Include separate records for W40 and L2.

| Owner entry | Value or evidence reference |
|---|---|
| Owner and date/time (UTC) | |
| Disposable host ID, recorded hostname, setup ID and authorized live row | |
| Expected r2 commit, observed archive commit and owner binding reference | |
| Expected vs observed SHA-256 for each manifest file and the three sample source fields | |
| Owner tool revision and SHA-256 for this setup | |
| OD-2 decision and applied check reviewed | |
| Optional before-reboot observation only, with sample ID, UTC, boot ID, both raw power readings and hibernation verdict | |
| Old and new boot IDs where available, and evidence of the `nohibernate` configuration | |
| Standing policy start time and boot ID | |
| Attached post-reboot sample filename, payload SHA-256, saved marker and exit code | |
| Sample window in UTC, both boot IDs, raw non-secret readings and any failed or unknown reading | |
| Owner confirmation of persistent OD-2 settings and evidence | |
| W23a supervisor fixture results, owner stub result and cross-check, with exact tested versions | |
| Owner’s SC-1 decision reference and live fault rows open for B-3 and L3 | |
| W25 log location, starting entry ID and custodian | |
| L0 disposition, effective time, owner sign-off and reason | |

## What to confirm

- Confirm OD-2 for this host and setup. Record the absence of active swap, a resume device and a loaded crash kernel. Record the hibernation controls, the regular-file core pattern, persistent settings and apport off and held. Record any change from the OD-2 applied check, including the `nohibernate` boot.
- Check the committed export against the delivery manifest. Attach the original sample, verify its payload hash and compare the three sample source hashes with their expected values. Copy the seven statuses or reference the attached file. Preserve an incomplete attempt. A hold, incomplete sample or evidence mismatch holds the setup.
- Confirm when the standing policy began and how it will stay in force. Identify who can change it and how they will record changes, reboots and unattended intervals. Carry the policy through every scratch-key disposition and recovery-key scrub. Log any gap in W25 and keep the affected scope held.
- Record the owner’s SC-1 decision and the fixture refusal evidence with its actual caller and scope. The fault table was pending SC-1 at review. Live fault evidence remains open for B-3 and L3 under separate owner authorization.
- Open the W25 log and record the setup before the first key. Write the owner’s decision explicitly. An `OK` sample alone leaves L0 open.

## Evidence limits

Under D-147, the live sample qualifies only the supervisor sampler. The owner tool’s separate `policy_failures` has fixture coverage from its existing W23a stub test and the r2 fixture cross-check. Link the tested revisions and recorded parser differences. The before-reboot observation supplies a hibernation reading only.

The supervisor sampler checks seven fields. `dumpable` and `core_limit` describe the sampler process after it sets its own controls. The hostname identifies the host in the record. The raw readings come from separate reads in the same sample window. They contain no swap paths. The payload hash checks the saved bytes.

This is a point-in-time observation. Evidence between samples comes from the qualified owner statement and W25. A crash between a sample and a durable record can leave a gap under §B9 item 2. A later `OK` leaves that gap open. Live W23a refusals, W23b, child checks and mid-session incidents require evidence at their assigned boundaries.

## Change map from r1

| Finding | Change |
|---|---|
| F-2 | Added the expected and observed commit and hash rows. |
| F-3 | Recorded the live qualification limit and the separate owner fixture checks. |
| F-4, F-6 | Added saved status, host ID and raw readings. |
| F-7 | Added the optional before-reboot observation and boot record. Linked the owner’s SC-1 decision and the open live fault rows. |

## Source records

- [OD-2 decision](UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md) and [applied check](UPMS_Owner_Decision_Gate_B_OD2_Applied_Check_2026-12-19.md).
- [Candidate 14 live rows](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md), [D4 witness table r7, W23 and W25](UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md), and [0.42 §B3.3 and §B9 item 2](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md).
- [L0 kit r1 Claude review](UPMS_Gate_B_L0_Kit_R1_Claude_Review_2026-12-19.md) and [r2 run sheet](UPMS_Gate_B_L0_Owner_Run_Sheet_r2_2026-12-19.md).
- [Owner’s SC-1 decision](UPMS_Owner_Decision_Gate_B_L0_SC1_Live_Refusals_2026-12-19.md).
