# UPMS Gate B R13 r12 · PB3 · disposition of the Claude review

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `1379dd8`. **Review:** `UPMS_Gate_B_R13_r12_PB3_Claude_Review_2026-12-23.md`, NO-PASS, F-PB3-01 to -07. All seven are accepted. F-PB2-01, -02, -03, -05, -06 and -07 are closed; F-PB2-04 stays open in part; F-PB2-08 stays a recorded limit.

The integrator checked F-PB3-01, -02 and -03 against the code by reading, and did not repeat the reviewer's runs.

| Finding | Disposition |
|---|---|
| F-PB3-01, a quota hit loses its class | **Repair.** Only the quota and the disk-full number decide the class. Any other error number leaves the question to PostgreSQL's own output. The message forms are taken from the pinned program, all of them, and not only those that the review names. A short write names no cause, so the scope's own view decides. |
| F-PB3-02, a mismatch loses its record | **Repair at one place.** A mismatch keeps its type wherever it is found, and the recording step looks for the type in the chain of causes. No new class and no new incident type. |
| F-PB3-03, the path has no test | **Repair.** A fault of each class goes from the place that raises it, through the real helper channel, to its ledger row on an enrolled fixture host. All 23 edits must be caught. |
| F-PB3-04, wrong scope in the record | **Repair.** A misfit of the whole disk names no scope. |
| F-PB3-05, a second row for one fault | **Repair.** |
| F-PB3-06, the row and the protocol model | **Recorded limit** for the installed caller (O-8). It goes into the binding request by name, with its three points. |
| F-PB3-07, small test gaps | **Repair.** Six cases. |

T14 is not put to the owner as a limit. The ratified text asks for it in the fixture, and the repair is small.

## Next

Round 4 does the above and nothing else. The next review looks at round 4's change and at T14. The other rows of the acceptance table stand as this review states them, unless the change touches them. Then come one full run on the merged code and one request to the owner. That request names the recorded limits: T15, the installed parts, F-PB2-08, F-PB3-06, and that a quota hit is only imitated until T15. Part B stays unbound until then, and every hold stays in force.
