# Gate B L0 policy qualification record

Blank owner template under SSDP 7.2.1. Copy it into the owner’s evidence directory for each setup. Use it before any scratch key is created. Include separate records for W40 and L2.

| Owner entry | Value or evidence reference |
|---|---|
| Owner and date/time (UTC) | |
| Disposable host ID, setup ID, and authorized live row | |
| Worktree branch and commit, kit SHA-256, sampler SHA-256, supervisor entry SHA-256 | |
| Owner tool revision and SHA-256 for this setup | |
| OD-2 decision and applied check reviewed | |
| Standing policy start time and boot ID | |
| Attached live sample filename, payload SHA-256 and exit code | |
| Sample window in UTC, both boot IDs, and any unknown or failed reading | |
| Owner confirmation of persistent OD-2 settings and evidence | |
| W23a live refusal evidence or open action | |
| W25 log location, starting entry ID and custodian | |
| L0 disposition, effective time, owner sign-off and reason | |

## What to confirm

- Confirm OD-2 for this host and setup. Record the absence of active swap, a resume device and a loaded crash kernel. Record the hibernation controls, the regular-file core pattern, persistent settings and apport off and held. Record any difference from the OD-2 applied check.
- Confirm when the standing policy began and how it will stay in force. Identify who can change the policy and how they will record changes, reboots and unattended intervals. Carry the policy through every scratch-key disposition and every recovery-key scrub. Enter any gap in W25 and keep the affected scope held.
- Attach the original sample. Check its digest and copy the seven statuses to this record or reference the attached file. `dumpable` and `core_limit` measure the sampling process after it sets its own controls. A `HOLD`, a missing record or inconsistent boot IDs leaves the setup held.
- For each W23a case, record the setting or observation, authorized scope, exact shipped caller and revision, UTC time and boot ID, refusal and its point before key creation, and restoration evidence if applicable. Record fixture results with their fixture scope. Leave the live row open until the owner has evidence under an approved procedure for the required live subset. See the run sheet for the current gap.
- Open the W25 log and record this setup before the first key. Write the owner’s decision explicitly. An `OK` sample alone leaves L0 open.

## Evidence limits

The script calls the shipped supervisor sampler for the seven checks. It records a time window, boot IDs and source hashes. The payload hash checks the saved bytes. It supplies no owner sign-off.

This is a point-in-time observation of the host and the sampling process. Evidence between samples comes from the qualified owner statement and the continuity log. A crash between a sample and the durable record can leave a gap under §B9 item 2. A later `OK` leaves that gap open. The script does not run the owner tool, a live W23a refusal, a child after `exec`, or a mid-session incident. W23b and the full later W23 checks remain in their assigned stages.

## Source records

- [OD-2 decision](UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md) and [OD-2 applied check](UPMS_Owner_Decision_Gate_B_OD2_Applied_Check_2026-12-19.md).
- [Candidate 14 live rows](UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md), [D4 witness table r7, W23 and W25](UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md), and [0.42 §B3.3 and §B9 item 2](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md).
