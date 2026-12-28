# UPMS increment 16c boost P51W · Claude review

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6); builder: Codex (GPT) · Base F118

# PASS

No must, for the trial build under draft 13. I found no forbidden statement of protection, no lost data, no good archive removed, and no status that never recovers from a single fault. Finding 01 needs a decision.

## Findings

**F-RP51W-01 · limit · The status stays "protected" after a retention check has read bad bytes.** `backup.py`, `_apply_policy`, `_archive_status`.
- Run (`q3.py`): newest archive damaged, same size. Retention finds it bad and rightly keeps the older one. The status names the damaged one as verified until its read on day 29; `retention_failure` says only "pending". F118 could say "retention_verification_failed".
- No must: draft 13 leaves retention its own checks, and BK-6 asks only that removal is withheld. But the estimate is one backup too new, where the provider lists no SHA-256.
- Repair: record a definite mismatch there as a bad read (about six lines and a sentence in the draft). At least show the reason.

**F-RP51W-02 · limit · After an uncertain append, an idle service shows "could not be checked" until the next log entry.** `archive_ops.check_protection`.
- Run (`q2.py`, `idle`): append and reload failed, then the disk was well. Three idle hours changed nothing; the next backup ended it: a day at most.
- Repair: call `log.settle()` in each look turn and tolerate its log errors.

**F-RP51W-03 · limit, tests only · `V54Barriers` in `test_upgrade_serving` still fails** in the branch "killed before the commit": the same missing step-47 function, now in `purge_ends`. The report does not mention it. F126 skips the sweep in both places: take that at the merge, with P51W's `make_box` and step number.

**F-RP51W-04 · wish · A read of a missing file counts as failed, not bad.** `rclone cat` ended with code 3 (local backend); `_read_digest` expects 4. The next listing finds the loss.

**F-RP51W-05 · wish · A planted fault survived:** an uncertain log that hides a bad result. The product is right.

## 1. The six repairs, each with my own case

| P51V | Result |
| --- | --- |
| 01 | closed. Real start with an open read and listing, three copies, two targets: doubt for one copy; late answers change nothing |
| 02 | closed. Wrong folder refused; right folder back: credit returns |
| 03 | closed. Commit answer lost at entry and at settlement: one read, then protected |
| 04 | closed, but see 02 above. The new archive's own entry uncertain: C, no early credit; the next run recovers |
| 05 | closed. Provider away three days: 12 tries, protected half an hour after its return. It can take a day |
| 06 | closed. Declared folder gone: bad; back: good at the next turn |

## 2. Protection and recovery

Also run: a restore record (inserted by hand) with an open read, then a real start: doubt until both checks are good. A damaged log entry: N until it is whole.

## 3. Merge

The product differs from F118 only by P51W's changes. Order at the start: a pending restore, lease, first clock, log and open operations, open reads, custody sweep. Typed log errors and the required proof for removals are intact.

## 4. The changed fixture

It still proves its statement: the purge and its log entry run, and the restore must find the text gone. Only the later sweep for spent keys and finished deletions is skipped, which this test does not claim.

## 5. BK-6 without a test

Run: older stale copy, bad newest, declaration (right); two conditions on one line (right); retention (removal withheld, but see 01). The configuration refuses a move (only read). Not run: a read longer than a listing turn; the one-hour limit.

## What I ran

Realized results in `scratch/rp51w-probes`: 15 cases, six planted faults (five killed), 150 existing tests (one skipped, no failure), and `test_upgrade_serving` (17: five skipped, one error, see 03). Synthetic archives, a local folder as provider, stepped clock, restarts in one process.

Not checked: Unix-socket tests (unavailable here; the builder's process-kill test only read), real providers, reboots, power loss, a physical restore, the full suite. D1 and D2 not relied on.

**SERIOUS CHALLENGE F-RP51-01 stays open.** Diff SHA-256: `80ad431f1d80b6bc6c34fd5a276c2e3ac694cf6d3f37e6ab904130a815186a1e`. The builder's file hashes match.
