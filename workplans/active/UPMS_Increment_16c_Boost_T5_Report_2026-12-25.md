# Increment 16c boost T5 · 25 December 2026

SSDP 7.2.1 implementation evidence on the supplied P9 merge. D4 0.85 and evidence 1.89 through Amendment 6. Claude review and owner disposition remain open.

## Findings

- **F-B3-01, X25.** D4 §16 orders ordinary starts and reserves the age sweep separately. Release capture on the first A request or completion of the pass. Require actual priority refusal and no start during capture, then actual progress in a fresh pass if necessary. Compare the jobs before the first A by scope, tier and mode, including multiplicity. The process case checks the ordinary index start before A in the durable history. Either index tier may hold the age reservation after capture. The sweep may run first, between jobs or last. It retains the concurrent capture, reserve, object preservation and recovery checks. The original process run on P9 itself saw E1 beside capture. This probe cannot measure the ten-minute capacity guarantee.
- **F-B3-02, RL-1.** After continuity proof, require the exact unresolved position, enabled replication and the replacement-standby refusal on owner resolution. Recheck the restore row and the absence of a decision in the local log after refusal and after disable, then require a committed owner resolution (§§14.4–14.5). Replacement provisioning remains unexercised.

## W-22 map owner

T17 and T169 should qualify the original exhausted confirmation gap and cite T4’s repaired per-call matrix, four parallel reads and mixed race with two confirmations. Other simultaneous producer combinations remain open. For T149 and T170 add RetrievalCases.T149, four source reads around simulated compaction and same-key reconnect. Keep T149 partial and qualify T170 pending actual client compaction and key survival. T169 and T170 still lack §8 rows. These are T4 observations. T5 exercises X25 and RL-1 only.

## Controls and limits

One supplied product and eight isolated descendants. Each edit starts from P9. Paired runs use the original and repaired methods against identical overlays. The P9 controls were run against T5 here. The earlier failures are from the T1/T3 review.

| Edit | Earlier | T5 |
| --- | --- | --- |
| t5_drop_embedding, skip A after work in the unguarded lane | pass | E1 alone, no A |
| t5_wrong_outage, report a secondary key outage | pass | wrong refusal reason |
| p9_capture_forgotten | review reproduction | E1 missing before A |
| p9_contained_switch | review reproduction | restore_unresolved on disable |
| End the lane at capture refusal | checkpoint timeout | both QueueOrder cases pass |
| Claim successful resolution without standby | pass | missing refusal |
| Reverse the two readiness predicates | — | RL-1 passes |
| Sweep first in one-shot worker | — | QueueProcesses passes |

The permissive probe returns a success response only. It does not implement durable resolution. The review’s hypothetical permissive product should fail the refusal check. A correct alternative retains the standby gate. The review’s provisioning path needs a separate fixture.

All four P9 cases passed across QueueOrder, QueueProcesses and UnresolvedRestoreWithoutStandby. The three-class run passed both order cases and restore. Its process case fixed the wrong tier and passed separately after correction. A sweep-first pass can move A to the next sweep. Require an empty ordinary queue, at most one such carry and exact total starts. Anchor check passed for all 2469 definitions. Early harness failures included comparing a tuple with a job dictionary, holding the event lock through sweep completion, assuming a fixed record increment and fixing the sweep tier after release. Those runs give no mutant credit. The process fixture checks the ordinary tier against the other eligible index job after reserving one for age. Scratch used a short path and the environment and downloads one level above the stated locations. Serialized nice 19 runs with load checks and real local sockets. No socket skip.

I produced, ran and inspected realized synthetic results and reviewed the supplied reports. No agents. No additional material tool findings or F-T5 defect. My null envelope covers only these fixtures, interleavings and the specified restore cut. Missed work, priority inversion, an early decision or owner lockout would be material. No service qualification, unseen sample, live credentials, full suite or independent acceptance.

I searched W-22, semantic history and the supplied reviews for D1 hidden work and D2 exactness tensions. SC-16C8C-01/F-080-01 and F-A4-14 are settled as recorded. F-D122-01 and F-D207-R3-01 remain text debt. SC-D205-R3-01 was answered. Amendment 6’s single-span evaluation remains open. F-FS7-04 and F-FS7-02 concern scale evidence. No new D1/D2 tension found. Branch-only records and private probes were out of reach. I did not replay the studies.

## SHA-256

- `tests/test_increment16c8c_db.py` — `d00821359c3134caf0c8058c8a4590b046152d6e984c1e05ce74c32adb909948`
- `tests/test_restore_assembly.py` — `dbd1742e00235553cbd3fc1dc8658578bb7169c7ccc3e0482b334a3f2efe54d4`
- `tests/review_mutants.py` — `42eaefe1189b0924249ff1cbec0d592b407cf20efbcd758660aebe2f1406281a`
- `workplans/active/UPMS_Increment_16c_Boost_T1_T3_Sol_Review_2026-12-25.md` — `0226a57ee9aed05fce6a2f793f21bed11ae314632a3d338eda6509956c0798c0`
- `workplans/active/UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` — `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b`
