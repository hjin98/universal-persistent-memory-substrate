# P41 Claude review · 25 December 2026

**NO-PASS.** SSDP 7.2.1, D4 implementation review. Claude (Opus 5.6) reviewed the code and tests that Codex (GPT-6.2 Sol) wrote. Two must findings: a provider without SHA-256 no longer gets any backup, and a crashed writer's leftovers can stop every later backup. The cut check, the revision check, the final-name check and the attempt records do what F-B33-02 to -04 asked.

Method: the diff in full, the D4 and evidence texts, the merged tree, my own probe (`scratch/probe_p41.py`) on the merged tree and on the tree before P41 (F57) as the control, and six registered mutants.

## Findings

**F-RP41-01 · must · A remote that can move but offers no SHA-256 never gets a backup.** `backup.py`, `publish` and `RcloneTarget.verify(allow_stream=False)`.
- *What goes wrong.* The partial is uploaded, streamed back and found good. After the move the writer may not stream again, so the final name counts as unverified and is deleted. This repeats at every run. The first backup never exists, or the last one grows older.
- *The text.* D4 §14.5 step 2 names this case: check the provider's hash when it offers the same algorithm, "and otherwise download and hash". Step 3 then moves it. No sentence permits a refusal. The product admits `drive`, `onedrive` and `mega`, with `can_move` true by default. To my knowledge rclone gives no SHA-256 for the last two; I contacted no provider. The pilot's Google Drive gives one, so the pilot is probably not hit.
- *Evidence.* Hashes removed from the listing and no local directory behind the remote: P41 gave `failed/verification_failed` in 4 of 4 runs with 0 files left, under `single` and under `dated`. F57 gave `current` in 4 of 4.
- *Same cause, second effect.* With `can_move` false and `dated` keep 2, P41 publishes but never prunes: 4 files after 4 runs, against 2 on F57.
- *Why the tests miss it.* `test_u04_verification_without_a_provider_hash_writes_nothing_locally` uses a remote with a local directory behind it. It also requires that only the partial is streamed, which the text does not demand.
- *Shortest repair.* Let the final name be streamed when the provider offers no hash. That costs a second download on such providers only. For older survivors on such a provider, accept the witness with the listed name and size, or stream them too. Change the test's stream count, and add a case without a local directory.

**F-RP41-02 · must · Leftovers of a crashed writer can stop every later backup.** `backup.py:_run`.
- *What goes wrong.* `admission.require(estimate)` now runs before `_clear_staging`, which is reached only in `_run_with`. Before P41 the order was the reverse. If a crashed run leaves a large staging directory and the space left is below one estimate, each run refuses with `disk_reserve` before it removes the leftovers. Nothing else removes them. The refusal rightly writes no inventory row, so the crashed attempt also stays open. The kept `archive_staging` row goes on holding scope-key versions (`keys.py:214`).
- *Evidence.* Crash after the partial, leftover of 144 MiB, room for one build: P41 refused 3 of 3 runs and the leftover stayed. F57 cleared it and published 3 of 3.
- *Shortest repair.* Call `_require_staging_root()` and `_clear_staging()` before the estimate is admitted. `_clear_staging` already keeps the `.attempt` receipt, so the attempt's identity survives. Add this case as a test.

**F-RP41-03 · should · Copies without the new private witness lose rights they had.** `backup.py:verify_returns`, `_apply_policy`.
- *What goes wrong.* The witness lies in `.archive-publications` in the data directory. Copies made before P41 have none, and the archive does not carry it, so I expect none after a restore either (read, not run). Such a copy that was away once, for example on an unplugged disk, stays `unreachable` although its bytes and signature are good. README I-174 still promises its return after the signature and identity verify.
- *Evidence.* Witness removed: P41 `unreachable`, F57 `current`. `dated` keep 3: files after each run 4, 5, 3, 3 on P41, against 3, 3, 3, 3 on F57. The surplus clears itself after `keep_latest` runs, if the target has the space.
- *Shortest repair.* Where no witness exists, fall back to the check that P41 removed, `archive.verify_signed_copy` against the signing key, and compare the archive identity. For a local target this can read the file in place.

**F-RP41-04 · should · One damaged key row or result stops all backups, and nothing says which.** `archive.py:_check_cut`, `_cut_ok`.
- *What goes wrong.* Any wrap that does not open, derived index and segment keys included, and any sealed result that does not open now refuses the whole build. That protects the older copy, as F-B33-02 asked. But the damage is permanent in the live store, so every later capture stays without a backup until someone repairs a row by hand. The owner sees only `part=keys` or `part=sealed_records`.
- *The text.* §14.5 speaks of a *missing* object or key version. It does not settle a damaged one that the live store cannot open either.
- *Shortest repair.* Name the key's or result's identity and kind in the owner's diagnostic (both are content-free). Put to the owner whether such damage should refuse the build, or publish beside the older copy and withhold its removal.

**F-RP41-05 · should · Unencrypted receipts are widened while the challenge to them is open.** `committer.py:_store_result`, `ArchiveCopy.apply_live`.
- D4 §6.2 requires an encrypted result record. Before P41 an `archive_copy` result was stored in the clear only when the key service failed. Now every failed attempt is, also with a healthy key. F-B33-01 raised this storage as a SERIOUS CHALLENGE, and I found no ratified amendment that settles it. The report calls it "existing content-free result storage" and does not name the open question.
- The fields are an inventory identity and a state, so I see no loss of content. Repair: state the dependence in the report and hold acceptance of this part until the text is ratified; or seal when the key passes the cut check.

**F-RP41-06 · small · Texts and names that now mislead.**
- README I-24 (preflight first), I-68 (row deleted once the directory is gone) and I-174 (signature check on return) describe the old behaviour.
- `test_p37r3_one_damaged_row_does_not_condemn_its_scope_key` now asserts that a damaged row does refuse the build.
- `_check_cut` reads all sealed results through a client-side cursor inside `upmsd`, so memory grows with their total size. The report's cost section does not say so. A named cursor would bound it.
- `dated` on a local target rereads every kept copy at each publication. The report does not state that cost either.

## Answers

1. **Repaired at the cause?**
   - *F-B33-02:* yes for new archives. Build and test restore share one check of every wrap, payload, sealed result and the packaged log. Receipts already stored under a wrong key stay a blocker, and the report says so.
   - *F-B33-03:* yes on local targets and on remotes with a digest. The hashless remote is repaired by refusing it (F-RP41-01).
   - *F-B33-04:* yes for listing, setup, staging, put, move and interruption. An attempt behind F-RP41-02 stays open.
   - *F-B33-09, backup part:* yes. The earlier copy survives each fault and the retry passes a test restore.
2. **Weakened?** Yes: F-RP41-01, -02 and -03. No loss of a deletion, of content-free logs or of restore truth found. The changed upgrade test is stricter: changed bytes are refused at the first read.
3. **Tests.** The six mutants I ran each failed their named test on the assertion that names the fault, except `p41_lost_transfer_intent`, which fails on unpacking a missing row; that is still the right cause. I saw no dependence on the date. No test covers F-RP41-01 or -02, and one enshrines -01.
4. **Smallest change?** Mostly. For local targets the outer signature already proves what the witness proves. The witness earns its place only for remotes that report a digest.

## The points the report left open

| Point | Judgement |
| --- | --- |
| Moving remotes without a digest | Stated openly, but a **defect of this piece** (F-RP41-01). The report refuses promotion to avoid a second stream; §14.5 does not forbid one |
| Old receipts under a wrong key | Honest. Harmless for a store that never held a wrong key; otherwise all backups stop (F-RP41-04) |
| BK-2 stall, 2.513 s against 2 s | Honest, and **unproven**: the row's latency target was missed and no control was run. My 20-capture runs, not a BK-2 proof: 475 to 744 ms on the merged tree, 439 to 672 ms on F57, at a host load near 20. They show no clear slowdown. The 600-capture case needs a quiet rerun with a control |
| Serving cases that need more disk | Honest and a limit of the host. Not a defect, but unverified |

## Merge

- `committer.py`: only the `check_read` line of the later piece differs from P41's version. P41's receipt rule is whole.
- `crypto.py`: P41's `open_wrapped_key` is whole beside the later outage causes and the withdrawn-key check. Archive checks do not use the key cache, so the two do not meet.
- `test_restore.py`, `test_upgrade_source.py`: both sides are present. `review_mutants.py`: the lines that differ from P41's version belong to other modules (coordination, similarity, restore); I did not check those edits.
- `archive.py`, `backup.py`, `backup_worker.py` equal the hashes in P41's report.

## Runs and limits

- Merged tree, all passed, no skips reported: `test_backup` 132; `test_upgrade_source`, `test_archive_ops`, `test_keys`, `test_committer` and `P41Replacement` 104; BK-2 reserve, BK-2 remote crash points and the short stall 3.
- Mutants, six of 17: `p41_skip_cut`, `p41_no_promotion_revision`, `p41_no_final_digest`, `p41_recovery_prunes_by_state`, `p41_abandon_pending_current`, `p41_lost_transfer_intent`. All caught.
- Not checked: a real provider; `test_gateb_routing` and the other Gate B modules; the rest of `test_restore`; replica, capture and upgrade serving modules; the ten-minute stall; the report's timing table; the other eleven mutants; memory at 100,000 records; a restore followed by a returning copy.
- Variants: eight source states (merged tree, F57 control, six one-edit mutants). Mutants were chosen to sample the cut, revision, final name, retention and attempt branches. No product variant was selected.
- D1 and D2: no judgement here rests on them. I searched no tension records for them beyond those listed in the P37R3 review and the P41 report.
- Amendments 11 and 14 to 17 were not used.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P41.diff` | `15f0177ab17519a424a1457196175cf911b4067b827c10b3318cba1203c72320` |
| `workplans/active/UPMS_Increment_16c_Boost_P41_Report_2026-12-25.md` | `52eff5139f2b520e69cdadff238dd5c727ff287864d5f1c466877836f1fa4f8e` |
| `scratch/probe_p41.py` | `b1509b0a2474399e6fc3e1766139fab2d0e96f1ed7590acbd5d2344d6442d742` |
| `src/upms/archive.py` | `043cf3cd073fda3418fede7f3a863a8ae1183a8428f412729c838479656aba2c` |
| `src/upms/backup.py` | `2f92cd7815d525fc7f78b954a7effe04a48673f977543c3db5c9c538ae616631` |
| `src/upms/backup_worker.py` | `203b30b1b8bd0643d643a2c9e0735b8b303e16fc148c709c6c5a84b69f86d576` |
| `src/upms/committer.py` | `a1b7af6c569cca01b7c3a1a906d92e5df895d79f0c5d4832ca60d514c5eba564` |
| `src/upms/crypto.py` | `0c0c00a3c2a90b58f9f4eca4f6c3327120c7776ea48fc5536ba1ac2c1fc9cc5f` |
| `tests/review_mutants.py` | `c1fedc1ae948fd8e82d19bc4f9e8be20f5017349ccfbbe3e961008cc933f1446` |
| `tests/test_backup.py` | `f6f087e5e47ddd51d919ad93b731eabd93788a2ca6a9e5cfc19d66561adb0a7f` |
| `tests/test_gateb_routing.py` | `042b82cd992eaed31a60c0d97d2a56483b4b857b932b34f05ad25f7a670670e6` |
| `tests/test_restore.py` | `e8f0fe2f307f2423067666a413b1fb5f1c461ddfb6d28603c910e106f1630bda` |
| `tests/test_upgrade_source.py` | `ef7baa2b015f9aefce7a2469ff2f230b1d9ba9b7bfc1f15ea23d42222a7ea3a7` |
