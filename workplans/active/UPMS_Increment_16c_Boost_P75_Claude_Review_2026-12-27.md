# UPMS increment 16c · P75 · Claude review · 27 December 2026

SSDP 7.2.1. Reviewer: Claude (Opus 5.6). Author: Codex. Subject: P75 in the merged state F159. **Verdict: NO-PASS, for one must with a short repair.**

## Findings

**F-RP75-01 · Must · A rebuild accepts an old ID with other arguments.** `index_jobs.py:816–822`, opened by the new option at `cli.py:882–883`. `rebuild --tier E2` under the ID of an E1 rebuild queued a second rebuild. An ID used by `add` passed too. D4 §6.2: "same `request_id` with a different digest returns `idempotency_conflict`". Amendment 28 does not exempt `rebuild`. `keys rotate-index` (`index_jobs.py:738–748`) also took the ID of an `add` and made a new key version; its option is older than P75. The harm is small: nothing is lost. Repair: in `queue` and `rotate`, refuse an ID found in another tier's queue, in `index_rotation` or in `canonical.idempotency`, about eight lines (not tried).

**F-RP75-02 · Limit · A killed client shows no ID.** Ctrl-C prints it. SIGTERM, SIGHUP and SIGKILL print nothing. Output blocked for one second ends in `os._exit(3)` (`_print_released`), also silently. I found no text in force that asks for more. Repair for blocked output: let the timer print the line first.

**F-RP75-03 · Limit · The encoding notice cannot help every installation.** With `tiktoken` absent, `refsize.py:58` raises `ModuleNotFoundError` and `upmsd` does not start. `pyproject.toml` does not list `tiktoken`, so a packaged installation can meet this. The notice says "the pinned file" without its hash or source, and the package omits the README. Repair: treat `ImportError` as `TokenizerUnavailable`; name the SHA-256.

**F-RP75-04 · Limit · "The same input" is not enough for typed text.** Text typed at the `add` prompt and pasted on the repeat gives `idempotency_conflict`. Only the README warns of it.

**F-RP75-05 · Limit · Settings to paste.** The terminal cuts long lines: 16 backup targets (3,638 bytes) passed, 20 (4,538) failed. After a lost `target add` the line also shows the other targets' paths, which `backup status` shows the same owner.

**F-RP75-06 · Limit · Kit activation that never reached `upmsd`.** The printed `backup retry` ends in `kit_not_confirmed`, since the offer belongs to the old connection. Nothing changed, and the message is true.

**F-RP75-07 · Limit · Two IDs after an outage in a reissue.** The error line carries the inner request's ID, the retry line the right one (read, not run).

**F-RP75-08 · Limit · Test gaps.** Four faults of mine survive `test_cli`: no `result_available` check, no pending `outcome` check, only two codes in `_RETRY_ERRORS`, no `confirm_kit`. The scope-review test uses a mock client.

**F-RP75-09 · Wish · What can go.** `cli.py:963`: `is_id` is now always true. `cli.py:994–995`: the ID is already in the output. `cli.py:709–719, 743–745`: a repeat seems to need only the old `restore_id`; an option for it could replace the pasted JSON (not tried). `backup retry` has its reason: a new run computes another revision and target list.

## Answers

1. The printed line worked as printed after a lost reply in 25 cases, two of them stored refusals: every bound command except those named below. Row counts showed no second effect. Failed accounting gave the same where I cut it.
2. No credential, kit code, key, token or saved text appeared in a retry line. P75 adds only IDs to the shell history.
3. Other arguments were refused, except in F-RP75-01.
4. Missing, wrong and unreadable files and another `tiktoken` version give true notices. The right file and a restart clear them. Agents see none.
5. F-RP75-09. The CLI grew by 183 net lines.
6. All 17 planted faults fail in the intended assertion.

## Envelope

Examined: synthetic instances over socket pairs, one real restore. Not examined: a lost reply of `rebuild`, `search` or a valid `set-session-grant`; an installed package; a real `upmsd` killed in a request; remote targets; modules other than `test_cli`. One product state, 17 planted and 5 own faults, fixed before their results. No judgment relied on D1 or D2; I searched no tensions there.

| Input | SHA-256 |
| --- | --- |
| `src/upms/cli.py` | `0896f650b6cc481604ac6a6137f0094cc11c864ee65375d75bd1adfa16d3c195` |
| `src/upms/daemon.py` | `e686e82088c259894f5654011efb51e2cf0fc145e698aaa07fbfa986a42ef08f` |
| `src/upms/refsize.py` | `8ff066aa5d96060e74250ad0281f087932fd4c31685f42301b4e61cc6c7e2fea` |
| `src/upms/index_jobs.py` | `d26588386fe3c0752a447d3365d547054609d8ce34e2482bc2d60d071339ad2a` |
| `tests/test_cli.py` | `1d2dcf64d3d8921276aab72875f5aa28d4270e5030c5676703727f3869a8abdc` |
