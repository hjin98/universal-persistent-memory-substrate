# UPMS Increment 16c Boost P47E · Claude review

26 December 2026 · SSDP 7.2.1 · merged tree F96, read against D4 0.85 with Amendment 14 (D-226)

**NO-PASS**, for F-RP47E-01 alone: a new reply breaks the fence rule of §14.2 in ordinary timing. No finding shows a false acknowledgement, a second effect or a disclosure. The rest of the piece holds in what I read and ran, with the limits below.

## Findings

- **F-RP47E-01 · must · `pending` can leave while the fence is open.** Place: `_retry_pending` in `logged.py`. It reads the request's row once. If the change has not committed yet, it skips the fence and selects `pending`. The reply is then accounted under the commit lock, which the change itself holds, so the reply goes out just after the change commits. §14.2: "Once the barrier commits, hold provisional … replies while either fence remains open".
  - Seen with a held commit: the retry got `pending` with the row committed and the older send still `sending`. The next retry got `barrier_deadline_failed`.
  - Seen without any hold: 12 corrections, each with a send under way and a same-ID retry 0 to 0.12 s later. 4 retries got `pending`, and all 4 were accounted after the commit. The other 8 got `barrier_deadline_failed`.
  - For the user: the reply says "being decided" and hides that older text is still being sent. Before this piece the retry waited and got the fence's answer.
  - Repair: look at the row again inside the accounting transaction (`acknowledge` already has a `validate` hook below it). If it is committed now, go back to the fence. Add the held-commit case as a test.
- **F-RP47E-02 · should · The child's deadline is missed when another worker has the operations' lock.** Place: `resolve` in `restore.py`. The look at the child runs only if the child is in `_working`. Otherwise the call first replays the parent R through `ops.run`, which waits for the lock without a fence watch.
  - Seen: child committed, decision missing, send open, deadline past. With the lock free the retry answered in 0.05 s. With the lock held elsewhere for 6 s it answered after 6.09 s, with the right code. The child's own watch, called directly at that moment, took 0.04 s.
  - §14.2 asks for the code "without another wait". The reconnect loop runs every second and can hold the lock for the copy's time limit, so an outage of the log copy leads here. The same wait arises at the resolution lock behind another entry's resolution (by reading).
  - Repair: once R is decided, find the child by its request reference in the log, not in `_working`, and check its fence before either lock. Use a connection of its own there: `_connection()` is the one that commits use.
- **F-RP47E-03 · should, older gap that now covers `pending` · Two owner operations do not account their refusals.** `backup_config_set` and `restore_review` raise `pending` directly, as they do their other refusals. `restore_resolve` and the controls go through `_refusal`. §14.3 as amended applies §13.1 to operation replies. By reading, not run. If these two are meant to be exempt, the text should say so.
- **F-RP47E-04 · should · Two new lines have no test that needs them.**
  - The second authority check in `_reply_fence`: I removed it on a copy and the whole of `tests.test_p47` passed. A right withdrawn during the wait is therefore untested there. I did not run the fault against other modules.
  - `_working_on(child)` in `complete()`: I removed it on a copy and the child's test passed. It matters while earlier entries are copied or settled.

## Answers

a. **Observer.** Not admitted: no; it needs an authenticated entry, and an uncertain append gives none. A decided result too early: no; it never delivers a result, and a decision whose off-site copy is missing counts as open. There is a moment inside `append` when a new decision looks copied; the retry then only waits for the lock. Another caller's work: no; the request reference contains the principal, and changed arguments get `idempotency_conflict` only after the authority check. After a withdrawn right: the check runs before the reply, and the piece's test shows `forbidden`. Before a fence is over: yes, F-01.

b. **`pending`.** The code, the request ID and the absence of the `pending` field fit §14.2 at all four places. For a restore the ID is the child's, which is the step that is blocked. Accounting: agents, controls and `restore_resolve` yes; see F-03 for the others. While the reconnect loop tries the copy, a retry gets `pending` instead of the log refusal. I read the text as allowing that, since no dependency has refused yet.

c. **`finally`.** I found no lost cause. If the right is gone, `forbidden` replaces the deadline code, and the text puts authority first. If the database is gone, both errors are database errors.

d. **Child of a restore.** It has its own deadline on the first call and on a resumed one. A repeat while it works is answered, except as in F-02. After a crash the entry alone completes it (by reading). No deadlock: the resolution lock is always taken before the operations' lock, and no holder of the latter takes the former.

e. **Merge.** It holds together: every log read that the lead unwrapped in `logged.py`, `deletion.py` and `restore.replay` is wrapped at the call, and the piece's changes are all there. For the later outside review:
   - `backup_config_set` now calls `retry_replica` without the wrapper. A file error in its payload recovery would come out without a type, where it was wrongly named a log error before (by reading; I did not reach it).
   - In the sweep of `purge.py` a batch that meets an outage is dropped until the next round, although the comment speaks only of what was not reached. No harm: key retirement is checked again in its own transaction.

f. **W-66 and W-67.** The tests that I ran show what their names say. No test for:
   - the walk through two and three outages with `redact`, `set_session_grant`, `delete_confirm` or the controller (only `correct` has it);
   - a killed run at each phase, and one with an unrelated grant stalled;
   - a retry that meets the barrier's commit (F-01), and a child behind another worker (F-02).
   The author's report names the first two groups as open.

## What I examined

Read: the product diff in full, the piece's tests, the product part of the lead's diff, the rules of Amendment 14 for §14.2 and its two cases, and the callers of `run`. Ran on the merged tree: `HeldDecision` and the child's test (5 passed), three measurements, and two faults on copies of `src`.

Not run: **both replica tests that I started were skipped**, because this sandbox has no Unix sockets. So the outage walk, the reconnect `pending` and the overlapping backup configuration rest on reading and on the author's logs. I also did not run the archive-order test, the controller's multipart test or the author's faults again.

Runs that I do not count: a first held-commit run whose send had not begun; a first run without holds that a refused capture stopped; a first run of the authority fault with 33 errors beside another run, cause not established. It passed when repeated alone.

One product state was judged. The two fault copies were chosen for lines that no registered fault named. I relied on no D1 or D2 authority and searched no tensions there.

## Hashes (SHA-256)

- `P47E.diff` `86c5274b9ea8909efa6d3899e5234cbe248400d6b66e31a2dc459b67b72924ae`
- `F95-F96.diff` `df37538d0937de66eda6c66725bd6ccbbebfe7ffe5abb98af0229cbdf6858df9`
- `UPMS_Increment_16c_Boost_P47E_Report_2026-12-26.md` `9c5b927b8c84a78e1bc5426fa7bd94a51d2a175982645867367c96ec05f9d771`
- `daemon.py` `513d72250f086d22c39477c248804c8b4475a37a6b3096f393682e18d0e7d3aa`
- `errors.py` `ac18150a13907554c9e00bc347e17eb5e72d84f3eaad0eb925ee2424d571b957`
- `logged.py` `d82c1e1289070b5035eba700c86dd2a37bb5964d87f50bb5c163300cb9caf038`
- `restore.py` `d9a5f4dceb09311298e3e7b2f0bdcb5c5e30d701cdd8f202e3a6ff28656bb443`
- `review_mutants.py` `4ea7c08b722d1b24c962b8b9bda2bd2a16b56a7bb852edaf4bcb54c255dd7f5e`
- `test_deletion.py` `e32d2cec640daf9ae8d91d3039a6a8c3ba001991be717f98d7d1f869c41823d8`
- `test_increment16c5_round1.py` `6273bbdfbfaabfce6ea723f06aa094cc937ad6353fa6c6aa29671dd81f226187`
- `test_p47.py` `3b1ab10614ad7e19d22930241163d68c81acc9024be7ede814722c167f75b278`
- `test_replica.py` `2108206aa6241b2d5ff455621f1987b8d2ebfe1a11e6f6f3e81c214b4c2f94e3`
