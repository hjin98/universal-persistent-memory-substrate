# UPMS increment 16c boost P51S · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6); builder: Codex (Sol) · Base F89, merged tree F95

# NO-PASS

The full disk, the damaged old copy and the failing tick are repaired. Two faults block: a large archive never counts and is downloaded again and again (01), and the warning says the wrong thing in ordinary cases (02).

## Findings by weight
**F-RP51S-01 · HIGH · An archive that needs more than 30 seconds to read never counts, and is read again every minute.** `archive_ops.py` 23, 166, 174; `backup.py` 1525.
- Run: a published remote archive that needs 50 s. Three checks: each reads 30 s and is cut off; result `could_not_check`, loss `unknown`, though the backup is good.
- Computed: at 10 MB/s this hits every archive above about 300 MB, and costs up to 300 MB a minute, about 430 GB a day, for good. The publication has just read the whole file, but that check earns no credit.
- Every restart and every change of the settings, even of the hour, drops all full checks (run: 5 copies, 5 full reads again).
- Repair: (1) at publication take the listing before and after the full check; if they agree, keep it as the full check. (2) Keep full checks when target and binding are unchanged. (3) When one is due and does not fit, do one full read without the 30-second limit, one at a time, beside the listings, and wait longer after each failure.

**F-RP51S-02 · HIGH · The warning is wrong when nothing was published off this machine, and right after a good backup.** `backup.py` 2278–2282, 2321.
- With only a local target, or with a remote one that never got a good backup, status and L0 say "not checked yet", or "could not check". Core §12.7 and T178 want "no verified off-machine archive", also "when the first upload fails verification". That follows from the records; no file need be looked at. It hits every owner without an off-machine backup after each start and settings change, and longer while a local folder cannot be read. (Older tests 1 to 3 below.)
- Run, the other way round: right after the first good remote backup, status and L0 say "no verified off-machine copy", because the last look was before it.
- Repair, tried in a copy (`scratch/rp51s/proto.diff`): only a remote target with a recorded final copy that has not left can be "not checked" or "could not check"; if no remote copy counts, show that, else "no verified"; a copy newer than the last look is "not checked yet". 36 of the 37 tests of P51 pass; the one that fails asks for the fault (below).

**F-RP51S-03 · MEDIUM · The line shows the time of another target.** `backup.py` 2340. It takes the latest check of any target. Run: the remote was last tried at 13:36:04 and failed, the local one was checked at 13:36:34: "could not check (last checked 13:36:34)". Repair, tried: take the time from the remote targets only; show none if the answer comes from the settings.

**F-RP51S-04 · MEDIUM · The replica row lost its time.** `backup.py`, `protection`. The two lines that added `replica_observation.checked_at` to "nothing acknowledged" are gone, and the report does not say so. F-RP51R-06 spoke of the archive time only; its words "only for the two rows above" were too broad. Repair: put the two lines back (tried; test 5 passes).

**F-RP51S-05 · MEDIUM · The new tests miss the main faults.** I planted four; all three P51 modules and the five P51 database tests stayed green each time:
- one shared window for all targets (the very fault of F-RP51R-03);
- each listing renews the full check (a mutant that Amendment 23 names for BK-6);
- the observation is dated at its end, not its start;
- no new check after a scheduled backup.
- Repair: one test for each. For the second, move the clock in two steps, with a listing between.

**F-RP51S-06 · MEDIUM · A damaged copy is read in full every minute, and keeps a warning on.** `backup.py` 1525, 1537, 2282. Run: 4 whole remote copies and a damaged old one: loss row right, but "could not check" stays, and each of three checks reads the file again. Repair: remember listing and "other bytes"; read again only when the listing changes or the full check is due. The warning goes with 02.

**F-RP51S-07 · MEDIUM · More downloads than any text asks for.** `backup.py` 1550, 2232. The new copy is read twice (publication, first check), then each kept copy once a day. Seven copies of 1 GB: about 8 GB a day. Amendment 19 accepts a provider's digest; draft 2 of Amendment 23 says 30 days. Repair: 30 days, the digest allowed at publication, and 01 (1).

**F-RP51S-08 · LOW.** One failed listing withdraws a good result a second old. If no publication proof survives, status says "could not check" and L0 "no verified". Time asleep does not age a full check (read: `time.monotonic`), and a clock set back makes a listing look younger.

## The five older tests
| Test | Judgment |
| --- | --- |
| 1. BK-6, remote failure and staleness | **Product** (02), by T178. **The test too:** its stub `_maintenance = lambda self: None` does not take the new argument, so the check thread dies. Later steps want "verified" right after a good run (needs 01 (1) or a check) and after a clock jump (needs a check with the test's clock). The same stub stands in `test_increment16c8f_db` (three times) and `test_increment16c8b_db` (once) |
| 2. BK-7, W-28 | **Product** (02): only a local target. Test stays |
| 3. BK-6, marker targets | **Product** (02): at the first archive nothing is published. Test stays |
| 4 and 5. Time of the replica check | **Product** (04). No ratified text asks for the time in that sentence, and none forbids it; it is true, and dropping it was not decided. Tests stay |

One newer test must change: `test_p51r_agent_and_ordinary_status_do_no_target_checks` wants "not checked yet" with only a local target. Give it a remote one with a published copy.

## Answers
- **a.** 01, 02, 05: repaired (01 and 02 run, 05 by its test). 03: own window, one listing for each target, progress kept; open are F-RP51S-01, -06 and -07. Slow remote (0.8 s a call, 5 copies): 1.9 s warm, 6.2 s after a restart. 04: repaired, except right after a backup (02). 06: repaired, with 04 as the price. 07: right with one target, wrong with two (03).
- **b.** Wrong while it stands: yes, up to two minutes for a file deleted by hand, about a day for damage that leaves the listing unchanged. A recorded exit stops counting at once. Slow targets cost up to about 32 s each in turn: by computation three still fit into two minutes, four do not. Two remotes of the same provider type are refused, so this is rare.
- **c.** See 01. Such owners read "could not check" and an unknown loss for good, beside a correct last success.
- **d.** Full disk: 4 files became 1 at the first tick. Before each removal the newer copies are verified again, apart from the background check (read), so I found no way to lose the only good copy. The refused backup stays due.
- **e.** Against draft 2. The code should change: 24 hours, not 30 days (2232); the read at publication gives no credit (1534 only) and ignores the digest (1550); other bytes count as undecided, not ruled out (1537); warnings from any target and beside a copy that counts (2282); a failed try wipes valid evidence (`archive_ops.py` 187); full checks tied to the settings revision (166); sleep and clock steps (1514, 2274); the listing leaves out a digest that is free (1092) and gives up without a change time (1526). The text should change: it should say whether a missing remote folder is a complete listing (1082 says yes).
- **f.** Each of the 14 mutants fits its test by reading; the claims are wider than the tests (05).

**SERIOUS CHALLENGE, still open.** Amendment 19 asks for evidence "for that statement"; a result up to two minutes old, resting on a full check a day old, is not that. The owner's vote on Amendment 23 decides; until then this code is ahead of the text.

## What I ran and did not check
Realized results produced: `scratch/rp51s/s1.py` (a true network remote: rclone's WebDAV server on this machine, with delay, slow reading, failed listing, damage), the earlier `r1.py`, four planted faults, the prototype. Synthetic archives of about 16 KB, PostgreSQL over TCP. Reviewed: diff, report, the lead's logs of the five tests. My run with four hanging remotes proved nothing (the product refuses such targets) and is not used.
Not checked: tests 1 to 4 themselves (they need Unix sockets), real providers and sizes, sleep, a restore, power loss, the builder's mutants, the full suite.
Variants: the product, four single faults, and three forms of one prototype. I kept the form that repairs 02 to 04 and fails only the test named above; a form that also asked for an off-machine flag broke two more tests. D1 and D2 were not relied on; no tensions were searched.

SHA-256: diff `ca459d5d79282476a74bdb646955e75d77278eac58622942ba56563ba5154ef0`; builder's report `ed91769720f32b4e7581fdb251b347bfdc1ef94378862189a21a938bc6fe1262`. Eight of its 11 files match. The merged ones differ: `README.md` `fc59ff7d3604aecc972f699a9a219cef8f0e9df872bd88112979a188ba70e287`, `daemon.py` `edb1c370b3eadf30e96b133f4c76ba2d0c6795fd79fcc67186fd775db0e33baf`, `review_mutants.py` `23a6ffa7f2bd131fba0816a2d6f79bc85cb2a1a610cfea970563186cc2d9518d`.
