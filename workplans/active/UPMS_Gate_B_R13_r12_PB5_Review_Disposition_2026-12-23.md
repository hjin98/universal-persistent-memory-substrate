# UPMS Gate B R13 r12 · PB5 · disposition of the Claude review

23 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6), as integrator under D-147. It reads ratified text and changes none. The product owner may overrule it.

**Reviewed:** commit `2d14881`. **Review:** `UPMS_Gate_B_R13_r12_PB5_Claude_Review_2026-12-23.md`, SHA-256 `be028b75c4a4d4eb54cc6a94350e7de72c8eec3a9d90400d2b2bee17dd9ebc41`, **NO-PASS** on row T14, for one point. F-PB4-01 to -08 are closed and -09 is a named limit. All eight new findings are accepted.

The integrator checked F-PB5-01 against r12 §§5 and 15 and the change, and read the rest. The reviewer's runs were not repeated. Before the commit, `test_gateb_b3_glue` (141) and `test_gateb_b3_capacity` (7) passed over Unix sockets on the merged code, without skips.

## Is this the end of the course?

The PB4 disposition said: if T14 fails once more on how messages are read, there is no sixth round of that kind. It did not fail on that. The new way of reading held on a real server. What blocks is a step that round 5 removed. So one small round follows, limited to the table below. The rule stays in force: a new failure on message reading goes to the owner as a choice.

**The integrator's part in F-PB5-01.** The PB4 disposition said that a stop sample after an earlier fault "adds a note, and the first attribution stays". That is right for a second fault. It is wrong for the quota hit itself, because r12 §5 attributes that hit "from its samples and the stop observation". The sentence is corrected here.

## Findings

| Finding | Disposition |
|---|---|
| F-PB5-01, a quota hit is no longer attributed to WAL | **Repair, blocks.** r12 §§5 and 15. An anchor quota hit with a WAL sample or stop observation above the full sub-budget goes to line 107. An unattributed hit goes to lines 106 to 108 together. The removed test returns. |
| F-PB5-02, a later mismatch takes the place of the first fault | **Repair if small:** the check after the stop refuses, and the caller records in order. Otherwise a named limit. The attempt is held either way. |
| F-PB5-03, a slow or missing server gives a "failed stop" row | **Repair.** A false record on a busy disk would make a good attempt look like a capacity failure. The wait gets a bound that is derived and stated. A stop that does not finish within it stays a failed stop. A server that never started, or whose stop is already proved, gives no such row. |
| F-PB5-04, full shared memory recorded as a quota hit | **Repair.** Shared memory lies outside every scope, so it is no signal, in text or by code. |
| F-PB5-05, a backend at its temporary file limit leaves no row | **Repair.** See the reading below. |
| F-PB5-06, decrypted archive data stays behind | The behaviour is right (r2 §11). The next report corrects the sentence. The owner is told. |
| F-PB5-07, twelve guards without a runnable test | **Repair,** all twelve. r12 §17 asks for a test that kills an edit of each guard, or an explanation. |
| F-PB5-08, small limits | `WARNING` lines join the levels that are read if this needs no extra code. The rest is named. A pin of the log prefix and detail level at launch is taken if the ratified launch settings allow it. |

**The reading for F-PB5-05.** r2 §11 records a qualification failure when an "admitted writer hits its hard limit", and capacity r6 line 238 when it "exceeds its envelope". Capacity r6 binds `temp_file_limit` for the anchor and the verifier as the bound of their temporary files, and asks to enforce "the applicable application limits as well". So a hit there gets a row, on the temporaries line of that cluster, 108 or 111. This is the stricter of the two readings. It does not cover the source cluster: the owner decided on 19 December that a source query which needs a temporary file is an ordinary bounded refusal. The binding request names this reading.

**The six failed retrieval subtests** of the author's broad run have a known cause. The hub scan passed its 0.2 s limit on a slow host and served the partial page that the design foresees, always at the `index` layer. The test did not hold the clock. It is repaired at `e57700d`.

## Next

Round 6 does the above and nothing else. A narrow check of that change follows. Then come one full run on the merged code and one request to the owner. That request names the limits of the reports and those that this review adds: later faults are only notes on the error; a disk-full error of PostgreSQL is always a qualification failure; decrypted archive data stays on the scratch volume after a held attempt.

Part B stays unbound, and every hold stays in force.
