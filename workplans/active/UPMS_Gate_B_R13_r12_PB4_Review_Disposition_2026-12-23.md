# UPMS Gate B R13 r12 · PB4 · disposition of the Claude review

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `c127f89`. **Review:** `UPMS_Gate_B_R13_r12_PB4_Claude_Review_2026-12-23.md`, SHA-256 `eaad98ad28541941f060115d39a2e11fb2ebb109bb4870f9b67e2779f0c8913b`, **NO-PASS** on row T14 alone. All nine findings are accepted. F-PB3-03, -04, -05 and -07 are closed; F-PB3-06 stays a recorded limit.

The integrator checked the three blocking findings by reading the code, and did not repeat the reviewer's runs.

## The course: a simpler rule, not a longer list

T14 failed in two rounds for the same reason. The code recognizes PostgreSQL's faults by a list of message forms, and it proves "capacity available" by a look at the scope after the stop. A list can always miss a form, and a late look can always miss a full scope. Round 5 replaces both.

1. **Detection.** A few structural signals instead of the list: the error number of our own system calls, PostgreSQL's error class where it carries one, and the system's own error text at the end of a message or detail line. Text that can come from stored data is not a signal.
2. **Classification.** A quota signal anywhere wins. A write fault is recorded only with positive proof that the capacity was there when the fault happened. Everything else that says a writer ran out of space is a qualification failure. If its line cannot be told, it is one of the cluster's lines together (r12 §§5 and 15).

The second point is a reading. Capacity r6 line 238 asks for a write fault only "with capacity proved available". PostgreSQL also prints "No space left on device" after a short write that named no cause, as the review saw. So that text alone, or room found after the stop, is no such proof. This reading never makes a record milder.

## Findings

| Finding | Disposition |
|---|---|
| F-PB4-01, a quota hit recorded as a write fault | **Repair** by the rule above. |
| F-PB4-02, faults in status files are lost | **Repair** by the rule above. Test texts come from a real server. |
| F-PB4-03, the test restore finds a mismatch and records nothing | **Repair**, both cases. |
| F-PB4-04, a WAL overrun leaves no row | **Repair.** Line 238 says "record a qualification failure and hold" when an admitted writer exceeds its envelope, and r12 §5 calls the crossing sample an admitted-phase qualification failure. So it needs a row, on the WAL line. A stop-tail sample above the full sub-budget is a failed stop. It gets a row as the first fault. After an earlier fault it adds a note, and the first attribution stays. |
| F-PB4-05, guards without a test | **Repair.** The twelve edits must be caught, or the guard goes if it can never matter. |
| F-PB4-06, socket lock file charged to the data lines | **Repair:** never charge it to the data lines. |
| F-PB4-07, the first fault silences a later one | **Repair with a note.** One row for each attempt stays. |
| F-PB4-08, restored text can pass as a quota message | **Repair** by the rule above. |
| F-PB4-09, faults that PostgreSQL only logs | **Decide in the round:** a quota signal at level `LOG` is taken if the rule covers it without extra code. Otherwise it is a named limit. |

## Next

Round 5 does the above and nothing else. The next review looks at its change and at T14. Then come one full run on the merged code and one request to the owner, which also names the two limits that the review adds: a fault while a cluster starts has no product caller yet that records it, and each attempt gets one row.

If T14 fails once more on how messages are read, there is no sixth round of this kind. The integrator then puts the choice to the owner: a narrower T14 in the fixture with the rest named as a limit until T15, or a change of design.

Part B stays unbound, and every hold stays in force.
