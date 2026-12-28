# P44 review · NO-PASS, narrow

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Builder: Codex (GPT-6.2 Sol). Measured against D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. Amendments 11 and 14 to 21 were not used as a measure.

One small repair decides the verdict: F-RP44-01. Question b passes: I found no way to a view that is called current and lacks something.

## Findings

**F-RP44-01 · must · The task page does not name its start if that checkpoint is closed or cannot be read.** `overview.py`, `assemble`: the marker "Changes since" comes after all coordination records, controls and events, unless an open checkpoint leads.
- *What goes wrong.* An agent asks `get_context` without a task after the reader's last checkpoint closed its task, which is an ordinary case. The first page does not say since when it reports. The open checkpoints of other tasks now come last of all.
- *How I know.* A store with 8 open records, 25 notes, one closed start and one open checkpoint of another task, at `index`: 22 pages. The start is first named on page 15, the other task's checkpoint on page 22. The base has the same late marker (page 14 of 21), and the other task's checkpoint led page 1 there.
- *Text.* D4 §12.2 by vote 8e: `get_context` names the actual starting checkpoint in data and text. W-63 (e): "Each `get_context` with a start names it". The report counts W-63 (e) as closed. Its test walks all pages of a tiny store, so it cannot see this.
- *Shortest repair.* If nothing is promoted and there is a start, put the marker first and the other checkpoints after it. A marker in front promotes no checkpoint, so vote 8b holds. Only the seven-day fallback then needs `unpromoted`. I tried this in a scratch copy: start and other checkpoint on page 1, and `TasklessCheckpoint` and `CheckpointPageMarks` pass. The test should ask it of the first page, with enough records for several pages.

**F-RP44-02 · should · During a longer barrier, a first overview is now an error instead of an honest cut page.** `overview.py`, `hold_wait_left`; `release.py`, `hold`.
- *What goes wrong.* A deletion, correction or redaction can wait up to 2 s for a sender or an index worker. A first `get_overview` or `get_context` in that time now ends after 0.2 s with a bare `release_unavailable`, without an envelope. That code tells the caller that the release could not be recorded (I-78).
- *How I know.* A fence of 0.5 s: P44 refuses. The base answers after 0.54 s with a stale page, `as_of` null and position unavailable; the same with 1.2 s.
- *Text.* §11.3 answers a spent budget with a stale and partial page, and W-65 names expiry before the snapshot. The other reading is possible: without a right no content may leave. So this is "should". `test_p44_expired_hold_wait_does_not_start_barrier_settlement` fixes the refusal, which no text asks for, and the report does not name it as a change for the caller.
- *Shortest repair.* Pass `hold_wait_left` only with a continuation, whose refusal is right. A first page then waits for the barrier's own bound, as before, and gives the cut page. If the refusal is wanted, say so in a text.

**F-RP44-03 · low · The README and a comment now say something else than the code.** I-118: only "a source page that the deadline cuts" is refused with `scan_deadline` (now every continuation); `hub_change` "says how far a projection version has come" (now all versions together). The docstring of `release.hold` still promises the wait to the barrier's deadline. Repair: three sentences.

**F-RP44-04 · low · Two X21 tests now depend on chosen handles.** `test_increment16c8c_db.py`, `compact_hub_handles` gives hub lines handles that cost few tokens, and an owner instead of an agent saves the checkpoint. The rules for split, order and continuation are still asserted. That a reused line fits beside two hits with ordinary handles is no longer shown. Repair: say this in the report, or keep one case with real handles.

## Answers

**a. The reply forms.**

| Form | Marks | Verdict |
| --- | --- | --- |
| Whole, page, last page, empty | Read time and current token in data and text; coverage, gap, checkpoint and backup notices in both | Agrees |
| Source page, also the last | The same marks, from the hub's cut | Agrees |
| Stale | Time null, no current token, position of the cut, "stale and partial" | Agrees |
| Cut by the deadline, first page | Time null; position if established, otherwise "unavailable" | Agrees, except F-RP44-02 |
| Cut by the deadline, continuation | Refused with `scan_deadline`, no content | Agrees; F-B35-04 allowed it |
| Context whose search part ran out | Time null, position, `work_budget`; the hub itself is not called stale | Agrees |
| Author at `index`, start marker | In data and text, also on a locator | Agrees (W-59) |
| Name of the start in `get_context` | | F-RP44-01 |

No mark is left out when space is short. If the marks do not fit, the answer is the bounded recovery without a warning, as vote 8c asks.

**b. Can a view be called current that lacks something? No.** The completed prefix only decides whether the backlog is small enough. A current view then takes the position of its own snapshot and reads records, controls, grants and the change list from the canonical tables in that one snapshot. It takes nothing from `hub_change`. A stored excerpt is used only for its own version, after the source's rights and key were checked. The consumer works in outbox order, so its highest position has no gap before it. Changes after the snapshot are caught at release by the epochs and the fence. Probe: version raised with no new commit, the consumer left behind, then suppression, correction, deletion, a restriction and a new record. `get_overview` and `get_context` stayed current and dated, and each was right at every step: the old texts gone, the controls listed, the new records there as lines.

**c. Loops, skipped rows, rows twice, rights.** No row is skipped or repeated: a refused continuation keeps its token, and the fingerprint refuses a changed list. Its retry ends at the latest when the token expires after 1 h. A cut first page has no continuation and offers no next call; on a hub that is too slow every time, the same call never gets further. That is older than P44 and documented (I-118: use `expand`). Every error after the right is taken cancels it; the new refusals in the wait come before a right exists.

How near that limit is: at low priority on a busy host (load about 12) the first page was cut 15 times of 15 already with 25 notes, in P44 and in the base. Without the limit it took 0.41 to 0.49 s with 25 notes and 2.8 to 3.2 s with 200, the same in both within a few per cent. P44 does not make it slower. These times say nothing about the pilot host, but they are a reason to measure it.

**d. The joined `reads._text`.** Sound. `ScanExpired` is neither an `OSError` nor an object error, so `payload_io` lets it pass; `open_copy` calls the steps outside its own catch-all. A file error stays `payload_io`. If the time ran out as well, the next check cuts the page.

**e. No absolute deadline over release and protection work.** No breach. §11.3 limits the scan: the application of the projection to the commits, including the assembly of L0. Reading the gap and the backup line afterwards (at most 2 s to connect, 200 ms for each statement) and settling the right are not a scan, and the notices are required on the cut page. The report says it openly.

**f. The older fixtures.** They still test what they did, except F-RP44-04. The changed bounds in `fixed_context_rows` follow from the new marks. The whole page stays under 1,500 tokens in R3. The second commit in `AuditProjection` is needed, because one commit is now within the limit. The shorter checkpoint in R3 shows a real price of W-65: time and position take about 80 to 90 tokens in the text of a page over one area, about 350 to 370 over 20 areas, and nearly as much again in the data. Vote 8d asks for this; it is no fault of the piece.

**Findings that the piece names.** F-B35-03 and -05, W-59, W-64 and W-63 (b): repaired at the cause. F-B35-04: repaired, with F-RP44-02 as a side effect. W-65: met except F-RP44-02. W-63 (e): open by F-RP44-01. F-B35-01 and -02 are left open, and the report says so.

**Would the new tests fail for the right reason?** By reading, yes, except the two named above. They use fixed clocks, so load and date do not matter. I ran no mutant.

**Smallest change?** Nearly. With the repair of F-RP44-01 the list `unpromoted` serves only the fallback.

## Evidence and limits

- Read: the product diff in full; the test diff, with a few repeated call-site changes in `test_overview.py` only skimmed; of the mutant catalogue the new names and aims. Texts: D4 §§10.8, 10.9, 11, 12.2, 13.1, 13.2; Amendment 12 texts 5 and 8a to 8e; the places of Amendments 9, 10 and 13 on these sections; the core's row on the scan budget; the P32R3 review; the D-224 record.
- Ran, on artificial data in throwaway stores: seven probes on P44, three of them also on a copy of the base (the time probe twice on each), and two existing test classes on the repaired copy. A probe of 150 refused reads under a standing fence found no other error.
- Variants: the piece, its base, and one scratch repair of F-RP44-01; none was selected by results.
- Not checked: the merged tree's test logs, the mutants, the coordination and search code beyond the changed lines, a real upgrade or restore, times on the pilot host.
- I judged nothing on D1 or D2 authority.

SHA-256, as in the tree. `coordination.py`, `lexical.py`, `reads.py`, `review_mutants.py` and `test_increment16c8c_db.py` differ from the report's table because the tree is merged.

| File | SHA-256 |
| --- | --- |
| `scratch/P44.diff` | `232dc15ad0bc369fa0f02f947a6b05869e4b2c99af25111d048f6773291ee1b1` |
| `workplans/active/UPMS_Increment_16c_Boost_P44_Report_2026-12-25.md` | `057428d02d89cb28a5b80ff9f97d354dd0811f617fe4430a0d60708c9c432c73` |
| `src/upms/checkpoint.py` | `03d44ef0727307232f33b83bfc5609ce4ebf496d3d0ece418887badf86495ef8` |
| `src/upms/coordination.py` | `00b465a1b2aac0d190e02296b813ed1ce7b9e150dffb3819d8f5beabfe60e66a` |
| `src/upms/delivery.py` | `12197783e00dde585642eac7765a2f0c03303e15b00a3e9340241d4e66e289c5` |
| `src/upms/hub_storage.py` | `fbcc9209a5b0fc786a5438f32df093d460e9d4c737635d42ffd4ad94b38874f4` |
| `src/upms/lexical.py` | `54513fb7826bfcce20a02c01de7b9e05f67f799b41b86b136c93ee48536fc033` |
| `src/upms/overview.py` | `e61a855daea3fd553ceb1e3f36463bb62ce66a6259d44d05fef4e9fca8d09975` |
| `src/upms/reads.py` | `80df4d916b7a7160b0dacfebc4ea9ed4197a50b40a74cfcbdfd62c2692795ced` |
| `src/upms/release.py` | `e365aeb9db0f61b7e28dfbde715b36a01db77b96eb93ce4362b0d12fb40c4443` |
| `tests/review_mutants.py` | `4da5f97f169dbc599897e930bd658ff818afd03bc4982e8df99fae1713757af4` |
| `tests/test_increment11e_db.py` | `198ec1c127685e7d7bc59c8beea998f89c0f7a7451df9ee0113b47ac0460c527` |
| `tests/test_increment11e_repair3_db.py` | `d7e76c1b48368965c0e7ced035c39cdad60b9d4014a88763806368c726e867c6` |
| `tests/test_increment11e_repair_db.py` | `576a19d2f92ae708c05d4188f0b5fe664d4f9c69c028c04e4d02be3bba1765a9` |
| `tests/test_increment16c6a_db.py` | `d4b414827c7da061914869369cff74e4f4e21bfa9b533ecf40798bc4a0faf8a9` |
| `tests/test_increment16c8c_db.py` | `a598d790842d40320d7738ff7ad22586ab58be8eef34442a70eb2ddea88d1f1d` |
| `tests/test_increment16c8d_db.py` | `46b3f9ac28b568bf556ca8adce4710c3031be98bbfdb841bfed91d2f7de32e1f` |
| `tests/test_overview.py` | `ad65d46fb269745573573d62abbb9ee677eff55d14547ef430c781e89351356f` |
