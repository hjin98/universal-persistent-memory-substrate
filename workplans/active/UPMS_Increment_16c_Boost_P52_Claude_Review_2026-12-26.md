# UPMS P52 · Review by Claude: repair list, comparison refusal, Chinese hint

**PASS, with one Medium finding to repair.** SSDP 7.2.1. Reviewer: Claude (AI, Opus 5.6); Codex built the piece. Measured against Texts 2 to 4 of Amendment 20 (draft 5, D-231), in the merged tree F95. The three product changes are right. The finding is in older code that P52 reported as already complete.

## Findings
**F-RP52-01 · Medium · A text that is back can stay listed without end when other housekeeping fails (Text 2, §8.2).**
- *Place:* `daemon.py`, `_expire_staging`. The five-minute recheck is the third step of one `try`, after `capture.expire_uncommitted` and `lifecycle.expire_stages`.
- *What goes wrong:* if either earlier step fails in a round, that round rechecks nothing. A lasting fault, such as one unreadable folder in the object store, therefore stops every recheck. Status goes on showing "Last checked" for texts that are readable again. This is likeliest after a disk fault, when the list matters. No data is lost; the kit repair still works; the log says only `staging_cleanup_failed`.
- *Also:* a `LogError` from `expire_stages` is not caught there. It ends the task, so staging cleanup and rechecks stop until `upmsd` starts again.
- *Why it breaks the text:* Text 2 asks for a recheck at an initial interval of five minutes and excuses a *stalled* check. Here no check is started.
- *How I know:* `scratch/probe_p52.py`, `test_b_housekeeping`. I put the listed text's file back and made the listing of one other shard folder fail with EIO: after three rounds the text was still listed. An injected `LogError` left the task as an exception. One healthy round then took the text off. Both faults were injected; I did not produce a real `LogError` in this step.
- *Shortest repair:* give `recheck_repairs()` its own `try` in the loop, so that it runs whatever the cleanup did, and catch `LogError` for the cleanup. Add the EIO case to the W-79 test. The report's line "Background rechecks start at five minutes" then holds.

**F-RP52-02 · Low · One condition can go.** In `coordination.py`, `(bool(semantic) or compared is not None)` equals `compared is not None`: `_prepare_offer` returns matches only together with `compared`. Reasoned from its returns.

## Answers
**a. Texts and cases.** Text 2 is met except for F-RP52-01; Texts 3 and 4 are met. The builder's claim that most was present holds otherwise: cached list, per-text removal, abandoned reads only, five tries, nothing stored on refusal. W-80, W-56 and W-58 pass here. W-79 passes in the parts that I could run; its archive part (X26) needs a Unix socket, which this sandbox refuses.

**b. Repair list.**
- *Restart:* the list is made anew from the files. *Kit repair during a recheck:* each removes its own entry, and both removals stay. *Second scan:* a removal made while it runs wins over its result.
- *Hung disk:* the list stays old and status still answers, as Text 2 allows. One hung text also holds up the recheck of all others and the cleanup.
- *Missing text that vanishes:* only if it is verified and then lost again during the same scan. That is very rare, and the next start finds it. By reading only.
- *Deleted text:* it leaves the status with its purge (probe). Until a delayed deletion runs it stays listed, which is right.
- *"Last checked":* true as a label for a cached state, and it is what the text orders. Without a time the owner cannot see how old the state is; F-RP52-01 makes that matter. A time would need a new text, so I do not ask for it here.

**c. `coordination.py`.** I found no way to save a stale comparison. When the new gate is closed, the commit drops every vector match, so an outdated vector cannot shape the offer. If the named key lost its eligibility, the offer keeps the mark that this key was not compared. When the gate is open, a new, replaced or newly permitted vector forces another preparation. Refusal needs a change at each of five tries and stores nothing, so the same request can succeed later. Hidden records are filtered before digests are read: in the test, a hidden vector published at every try changes neither the answer nor the number of preparations. I did not measure time.

**d. The hint.** It appears in data and text together, and only for spans that the search may read; the hidden-note test passes. It is right for simplified text (two characters) and for text corrected to traditional (three). A query of three Chinese characters gets no hint, so nobody is told to do what they just did. **Text 4 settles F-GP43R3-03 for corrected traditional text.** For traditional text that was only detected, a two-character search is still reported as `atom_not_representable` without a hint. That is Amendment 13's rule, not a fault of P52, and the hint is not false there.

**e. The four re-anchored mutants.**

| Mutant | Result |
| --- | --- |
| `p42_changed_vector_ignored` | caught: 5 failures, no second preparation |
| `p42_status_reads_the_text` | caught: "status opened a listed payload" |
| `c12_lost_payload_hidden` | caught: the lost text is not in `[]` |
| `c16c6c_r2_x26_no_startup_payload_repair_listing` | **not shown:** the anchor fits once, but its test is skipped here ("needs a local daemon"). It makes the same edit as `c12_lost_payload_hidden`, and the test compares the full list, so I expect it to be caught. Run it once where Unix sockets work |

Two mutants of mine on the new line were caught as well: the check without its gate (F91's form), and the gate open only when a match exists.

**f. The tests.** They show what their names claim, with these limits. "Hidden" in W-80 is a patched `authz.readable`, not a withdrawn right. The kit overlap uses an injected archive part, as the report says. The case of the ineligible named key checks the rows and the number of tries, not the mark in the offer. I saw no dependence on the date. Waits of 10 to 15 s could fail only on a very loaded host.

## Not checked
X26 and every other test that needs a Unix socket, the live mirror, the full suite, the builder's 14 mutants and logs, real disk faults, and timing as a channel. I did not read D1 or D2 and rest nothing on them. Every line that the diff adds is present in the merged tree.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P52.diff` | `3ffa9e40e907dac6a12223b417600b28e2c5d4c9221de82809be093d3aa4f808` |
| `workplans/active/UPMS_Increment_16c_Boost_P52_Report_2026-12-26.md` | `b1f0285fc48dc63deef3280841e1481a1d6802f64a89bcd18525ace53bfdab51` |
| `src/upms/coordination.py` | `db9929d75e95989796a4a3dd807e14fd742d7256f0afe2497835a0d49fcde268` |
| `src/upms/daemon.py` | `edb1c370b3eadf30e96b133f4c76ba2d0c6795fd79fcc67186fd775db0e33baf` |
| `src/upms/search.py` | `676bf1025217ef3b31c38adb4df49af4113d9c3b3a9f4992178c351c281769dc` |
| `tests/test_deletion.py` | `e2d3d46044c8ca6668312f1f5c30b05421777677c9e5d21335b9f8cc8d244d5e` |
| `tests/test_increment10b_db.py` | `178098aa4e4decbe7f3f186d4bcd7af5c6fe8a29627ba8372e0d1554811b2713` |
| `tests/test_increment16c6c_db.py` | `3bac4c84ba5b57d9b6fbe9bf55084b057db17d1a6d62e3aee2909b18699237f6` |
| `tests/test_increment16c8a_db.py` | `e5393f2005b49f80ca8eaf2c64916139e2349b3492c60e60d52cf7e2525cff16` |
| `tests/test_session_capture.py` | `18af2e18255b6d7a2923dea0dbefa93f3c3b19e41ed5aa3ae3c5e8c87335b442` |
