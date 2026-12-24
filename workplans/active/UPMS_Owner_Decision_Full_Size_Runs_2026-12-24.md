# UPMS owner decision · where the full-size test runs close (D-217)

24 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (AI, Opus 5.6)

## Decision

The product owner answered **"Yes, move them"** on 24 December 2026. The question was: "Should I move T159, T145 and the 100,000-record versions of T155 and T168 to increment 20: yes, move them, or no, keep all of them in increment 16?" The table that came with it named the runs that stay in increment 16.

## What changes

Workplan candidate 4 (D-183) closes every deterministic case of evidence sections 3 and 4 at increment 16, except W-27 and N-27. This decision adds the following exceptions. The workplan is not edited.

| Case | Closes at increment 16 | Closes at increment 20, on the frozen candidate |
| --- | --- | --- |
| T159 | Its rules, on a small F-ENV store | The same over the full F-ENV (100,000 records, 10 GiB) |
| T145 | Agreement with the reference on a small store | The full-size part. Its wording is still to be fixed; see below |
| T155 | Its rules without a background store, at 1 event per simulated second | The same beside 100,000 records |
| T168 | The burst of 1,000 deletions within an hour (D-128), starting from an empty store | The same burst beside 100,000 records |

**Unchanged, at increment 16 and at full size:** BK-1 over 100,000 records, T97 with 100,000 events in the year and its burst of 1,000 deletions, and X6 with one capture per second.

## Why

- The scaling study of 24 December estimates 14 to 20 hours for T159 and about a year for T145 as written. Neither can pass at full size today. T155 and T168 with 100,000 records take 9 to 19 hours each. These are estimates from smaller runs, not measurements, and nobody outside this model family has reviewed them.
- Increment 20 already measures latency over the same F-ENV store (W-27).

## Limits

- **No text of D4 or of the evidence changes.** What each case asks for stays as ratified. In particular, T159 still has to state the sizes of the unexplored parts.
- T145 cannot be run as its row stands. A new wording needs an amendment of evidence 1.89, an outside review and the owner's ratification.
- A fault that shows only at full size in a moved run is now found after the freeze (increment 19). Its repair would reopen the freeze. The owner was told this before deciding.
- No case is closed by this record, and no run made so far counts as evidence for a full size.

## Authority

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` (D-183) | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `workplans/active/UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md` | `0f19045e4d9f461c57480e8a9c87c581b9adaef83d75b6d7f33d2edf589159e1` |
| `workplans/active/UPMS_Increment_16c_Full_Size_Scaling_Integration_Check_2026-12-24.md` | `4df4feeb596454814474e447faa463e10f2e882c3be2ef1a933a1f0d138ffe26` |

Claude proposed the split and wrote this record. It states the owner's decision and accepts nothing on Claude's own authority.
