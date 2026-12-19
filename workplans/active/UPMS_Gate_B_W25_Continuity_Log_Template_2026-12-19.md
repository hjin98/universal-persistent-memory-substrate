# Gate B W25 continuity log

Open this owner record at L0, before the earliest scratch key. Include every live setup, including the separate W40 and L2 setups. Retain the evidence with the log. Use UTC and the boot ID on each entry. Leave an unknown value marked `unknown`. Use generation and session IDs only. Keep key bytes off the record.

## Start of standing policy

| Field | Owner entry |
|---|---|
| Host ID, owner and first custodian | |
| OD-2 decision and applied-check references | |
| Start time and boot ID, before any provisioning | |
| First clean live policy sample and its payload SHA-256 | |
| How the owner keeps the policy in force and detects changes or gaps | |
| Evidence directory and custody rules | |

## Setups and key lifetimes

Add a row before each setup. Record its L0 evidence even if it shares a host with another setup.

| Setup ID and live row | Host | L0 record and policy start time / boot ID | First key creation time / boot ID | State or hold |
|---|---|---|---|---|
| | | | | |

Add one row for each scratch role and generation, and each recovery-key acceptance or session. Open a scratch entry when its generation is created. Record outstanding open intents if an incident affects them. A reboot, handoff, or next generation leaves earlier rows open until their own evidence closes them.

| Setup / attempt / enrollment IDs | Scratch role and generation or recovery session ID | Created or accepted (UTC / boot ID) and evidence | Policy start and applicable sample IDs | Incident and handoff IDs | State | Retired, explicitly disposed of or scrubbed (UTC / boot ID), proof and owner |
|---|---|---|---|---|---|---|
| | | | | | Open | |

## Policy samples and events

Append entries in time order. Record policy samples at pre-provisioning, before unlock, after child exits, at cleanup and at each retirement, as applicable to the caller. Record boot changes and handoffs. Attach the original sample or protocol record. Give its digest and note whether it came from the owner or supervisor. Include same-boot process restarts, missing records and uncertain sample-to-record intervals.

| Entry ID | UTC time / boot ID | Setup and exact affected keys or open intents | Event and actor | Evidence reference and digest | Result, gap or next owner action |
|---|---|---|---|---|---|
| | | | | | |

For a handoff, record outgoing and incoming custodians, the handoff time and boot ID, acknowledged open keys and incidents, the last sample and the next check due. Record both acknowledgments. Mark an unaccounted interval as a gap.

## Incidents and closeout

- Record policy changes, different boot configurations, violations, unknown readings and interrupted or missing records. Record the affected current generations and recorded opening intents, recovery sessions and any uncertain time window. Identify who observed the event and when. End the affected session and keep the affected scope held.
- Link the owner-first record and readiness withdrawal where applicable, the supervisor’s durable witness and the per-generation taint and resolution records. For a supervisor-first violation, link its durable witness and the owner’s projection. Record any missing step as open. Use the approved incident procedure for those effects. This log records the evidence.
- For each scratch key, attach its exact retirement or explicit disposition record. For an incident, link the applicable §B4.4 accounting or owner resolution. Record ciphertext remanence where relevant. For each recovery-key session, attach the exact scrub evidence and identify the actor and boundary.
- At closeout, check all setup rows, all generations and sessions, all dispositions and scrubs, and all incidents and gaps. List anything still open. Record the owner, final UTC time and boot ID, conclusion, and evidence location. Close the standing policy period only once the final scratch-key disposition and recovery-key scrub are accounted for.

Continuity between observations depends on the owner’s operating statement and its qualification. Preserve any unproved interval through disposition. A fresh sample cannot establish what happened before it. [0.42 §B3.3, §B4.4 and §B9 item 2](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md), [W25](UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md), [successor W25 closeout](UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md).
