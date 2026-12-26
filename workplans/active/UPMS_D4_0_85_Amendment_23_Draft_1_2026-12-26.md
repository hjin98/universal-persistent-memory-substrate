# D4 0.85, evidence 1.89 and core 6.34 · Amendment 23, draft 1: what a protection statement rests on

26 December 2026 · Written by Claude (AI, Opus 5.6), partly in a Claude reviewer's words · **PROPOSED: not ratified.** Codex checks it, then you decide.

# For you

**One vote: how fresh must the statement "your backup protects you" be?** A yes corrects a rule that you accepted today (Amendment 19) and the program's main design text.

**The price.** The statement can be wrong. A backup file that vanished can still count for up to two minutes. Damage that the storage place does not show can stay unseen until the file is next read in full: up to 30 days, or about a day with daily backups.

**Yes (recommended).** The program looks at each storage place about once a minute. It shows when it last looked and when it last read the file in full. If it could not look for two minutes, it says so instead of guessing. A backup that stays the newest for 30 days is read again, which can mean a large download. Before removing an old backup, updating or restoring, the program still checks the files themselves.

**No or blank.** The files must be checked for every statement. With large or distant backups that cannot be done in the time that your start page has.

The code must still change; nothing is measured.

# The texts, for the reviewer

SSDP 7.2.1 · D4, evidence and core §12.7, T178 (D3). The base is everything ratified up to D-231. **Scientific record: none material.** Each old text stands once in its file; no other accepted amendment and no open draft (11, 21, 22) changes it.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_19_Draft_8_2026-12-25.md` (A19) | `b546ebc33dce34c1922243204e1e8757cc515c7fe0e92efa0906a47a2f738f6e` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |

**Why** (SERIOUS CHALLENGE, P51R review, f). A19 wants the file established "for that statement", which the start page shows within 200 ms (D4 §11.3). No large or remote archive can be read so fast.

**Is a listing enough for "protected"?** Not alone. A copy counts only on a listing *and* an earlier full check; the statement shows both times.

## The rule

Old (D4 §14.5, "Protects now", in A19):
> A published archive protects now only while the same file's presence is verified. Base each statement of current protection on evidence that establishes the file's presence and identity for that statement. If either cannot be established, do not count the file. Keep the past success and the latest attempt separately.

New:
> A protection statement may rest on a check at most two minutes old and shows the time of that check. Without such a check it says that protection could not be checked. Retention, upgrade and restore never rely on it. A published archive protects now only while its last check is that recent and found it unchanged.
>   - **Full check.** At publication, the verification of step 2 and of the final name. Later, a read of all bytes, also where the provider offers a digest. An archive counts for 30 days (initial default) after its last full check. Then, and after an instance restore, it must be read first. Only the newest published archive on a target needs this; if it fails, the next one takes its place.
>   - **Check.** One listing of the target is compared with the listing at the last full check: name, size and, where given, digest, change time and file identity. A difference ends the count until a new full check succeeds. Nothing else may use a listing in place of "Verified". A try without an answer is no check. Judge each archive and target by itself.
>   - **What a check cannot see.** Damaged bytes behind an unchanged listing, or an old listing that the provider still serves. So the statement also shows the last full check, with time and kind.
>
>   The statement waits for no check. Past success and latest attempt come from the records, separately. A row that follows from the configuration alone shows no time.

## Places that must follow

| Place | Old | New |
| --- | --- | --- |
| D4 §14.5, "Protection statement" | - the newest verified off-machine archive; | - the newest verified off-machine archive, with the times of its last check and its last full check; |
| D4 §14.5, same | whether one of core §12.7's three warnings holds. | whether one of core §12.7's four warnings holds. |
| Core §12.7, "Protection statement" (in A19) | and currently verified protection, with the last successful publication shown separately: | and the protection found at the last check (D4 §14.5), with the last successful publication shown separately: |
| Core §12.7, the table, last row | \| Online replica \| Loss of this machine or its site \| | \| Archive with a remote target that has no recent check (D4 §14.5), and none that counts \| Process failure and restart; more could not be checked \| Could not be checked; the last successful publication is shown \|⏎\| Online replica \| Loss of this machine or its site \| |
| Core §12.7, the warnings | carries one warning line, in three cases: | carries one warning line, in four cases: |
| Core §12.7, same | in which case the status shows both the failure and the last verified success. | in which case the status shows both the failure and the last verified success;⏎- no online replica is enabled, no verified off-machine archive counts, and a remote target has no recent check (D4 §14.5). This takes the place of the first case. |
| Core, T178 | It warns, without blocking work, in three cases: | It warns, without blocking work, in four cases: |
| Core, T178 | or the latest attempt failed, shown with the last success. | the latest attempt failed, shown with the last success; or protection could not be checked (§12.7). |
| Evidence, C-14.5-17 | Protection statement and the three warnings, | Protection statement and the four warnings, |

⏎: line break.

Old (evidence, BK-6, in A19):
> Require the last success to stay on record and current protection to stop counting that archive

New:
> Require the last success to stay on record and current protection to stop counting the absent archive at the next check, and the unreachable one at the latest two minutes after its last check. The first gives "no verified off-machine archive", the second "could not be checked", each within the start page's budget. With two published archives, damage the older one: the newer one still counts. Change the newer one's listing: it stops counting at the next check. Separately damage it and keep every listed fact: it counts, with the time of the last full check, for 30 days; then the read finds the damage. Retention finds it before any removal. *Mutants:* a check renews the time of the full check; a missing answer reads as "no archive"

## What stays

A19's "Verified" and "Published"; BK-2 and C-14.5-23 ("if the file verifies": the full check); core §13. Both numbers are author-proposed.

## What the code does, and what must change

Read in F89, not run: a background check with a two-minute limit reads the files each minute, with one time window for all targets. **Change:** a listing between full checks, a record of these (perhaps a new field), each archive and target by itself.

## Limits

- A provider may charge for the download. Its digest shows only what it received.
- The statement can lapse during a long backup.
