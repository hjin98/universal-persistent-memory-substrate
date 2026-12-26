# D4 0.85 · Amendment 22, draft 2: when a deletion is finished while backups exist

26 December 2026 · Written by Claude (AI, Opus 5.6), after review 1 by Codex (Sol) · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote: when may the program call a deletion finished, if backups were made?**

**Yes (recommended).** Once a deletion takes effect, the program stops serving the text, as today. A backup that got far enough to copy your text counts, even if it failed. It also checks the places where it makes and restores backups. When its own copies are settled, it asks whether a copy that you or someone else took still exists. One yes can answer for all the deletions shown. A separate yes says that what lay on a lost disk or at a lost backup place is destroyed.

**What you take on.**
- **More questions,** after failed backups and after restores. After a move to a new machine you are also asked about the old folder, and asked again for later deletions of old text.
- **Your word is not checked.** A wrong yes makes a deletion look finished while a copy exists. It can also take that backup out of the choice for an upgrade. If the copy turns up later, a finished deletion may stay marked as finished.
- **Waits without a limit.** A running backup, an open restore question, an unplugged disk, an unknown file, or a failure that cannot be recorded can hold a deletion open for days or for good. The status shows what holds it.
- **Your hands.** The program removes only its own leftovers. An older installation kept after a restore only you may remove, and that is final.

**No or blank.** Today's rules stay. They leave open whether a failed backup counts and say nothing about leftovers in the work places. A deletion can then be called finished too early.

The code still has to be changed. Nothing has been measured.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 to 17, 19 and 20 (up to D-231). D-163 (refinement 2), the core, annex R11, T177 and BK-5 keep every word. **Scientific record: none material:** rules for backups only. Each old text stands exactly once in the named file, and no accepted amendment replaces it.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§12.6, 14.5 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | C-12.6-27, C-14.5-8; new C-12.6-33 and W-91 |

**The idea.** Whatever UPMS may still hold becomes a *listed copy*. The rules for listed copies then apply unchanged: `purged_live` lists them, `managed_complete` waits for their exits (core §12.7, D4 §12.6), and a key is `destroyed` only when the last one leaves (§15). The live cleanup and its 24 h do not wait for them.

## Text 1: D4 §14.5

Old:
> - **Staging.** The archive is staged inside the instance's allocation. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}` and no record changes.

New:
> - **Staging.** The archive is staged inside the instance's allocation. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}`. Before the snapshot no record changes; after it the failure is recorded.
> - **What counts as written** (§12.6). A build counts for a unit from the moment when its snapshot could have been taken, whatever became of the build, unless the service's records rule out that the snapshot held the unit. For a unit older than a restore of this instance, and wherever records are missing, nothing is ruled out. So that records can answer, each build leaves a durable note before its snapshot. Until the outcome of the build is recorded, the note stays, and the build is a listed copy for each deletion for which it counts.
> - **Work places.** The service builds, sends, fetches, unpacks and restores backups in and beside its data directory. Backup copies there are archives and their parts, physical backups in the making, restored instances that do not serve, an older instance kept after a restore, and an upgrade's image. All of them at one data directory, the present or a former one, are together one listed copy (a **work place**) of each unit that was in the live stores at any time while that directory was in use. Live staging, readable data and unwrapped keys keep their present rules and deadlines word for word (§§12.6, 15).
>   - **Clear.** A work place leaves by `verified_removal` when it is clear: the service recognizes the storage as the one it used there, by a mark that it left on it, and finds none of these copies while nothing can write there. The service removes what it can prove to be its own leftover; the owner removes the rest. Later work at the place needs a new look.
>   - **Unknown.** If the service cannot look, or does not recognize the storage, the place is unknown. An empty folder proves nothing. An unknown place leaves in two ways only: it is reachable again and found clear, or the owner attests by its name that what lay there is destroyed (`attested`, by `attest-copy`).

## Text 2: D4 §12.6

| Place | Old | New |
| --- | --- | --- |
| "Surfaces" | whose cut lies after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5). | whose cut lies at or after the unit's creation and before its payload and its wrapped key left the live stores (§15), with its state and how it leaves (§14.5), and the builds without a recorded outcome and the work places that §14.5 lists. |
| "Completion", the first way | - no archive was written while the content existed; | - no archive was written while the content existed (§14.5, "What counts as written"); |
| "Status" | the archive copies with their states and exit bases, | the archive copies with their states and exit bases, what holds the deletion back (its path or file name only to the tenant owner by direct entry), |

Old ("Completion", the second way):
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains.

New:
> - the tenant owner attests, with `upms deletion attest-no-outside-copies ⟨deletion_id⟩`, that no copy made outside UPMS's targets remains. This is asked only at `managed_complete`; `--waiting` asks it for all deletions that wait for it.

Old ("Completion", its end):
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload.

New:
> Each attestation is an `attestation` log entry naming the deletion and the copy, with no payload. One yes covers exactly the deletions, copies and facts that were shown, with one entry for each deletion or copy; if anything shown has changed before the commit, nothing is recorded and the question is shown again.
>
> **Lost targets.** A target that is removed from the configuration or cannot be reached holds a deletion back only through its `backup_inventory` rows. The owner can end each such row with `attest-copy`, without a rescan first, or all that are shown with `attest-copy --target ⟨target⟩`. This is refused for a file that the service still sees there, and for a copy whose provider's stated time has not passed.

## Text 3: evidence

| Place | Old | New |
| --- | --- | --- |
| C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only without any archive written while the content existed, failed builds included, or after `attest-no-outside-copies` \| BK-5, W-91 \| |
| C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| BK-2 \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes before the snapshot, a recorded failure after it \| BK-2, W-91 \| |

After the row C-12.6-32, add:
> | C-12.6-33 | A work place leaves only when found clear on recognized storage or by the owner's attestation; a row at a lost target can be attested without a rescan; one yes covers exactly what was shown | W-91 | covered | Amendment 22 |

In §4.10, after its last row, add:
> | W-91 | §§12.6, 14.5; C-12.6-27, -33, C-14.5-8 | A deletion while backups exist | Use a local `dated` target and no scheduled run. **(a) A build that failed.** Write X. Export the snapshot of a build that holds X, then fail the build before any target write, once for a missing payload and once at the disk reserve. Wait for the recorded outcome and delete X → `managed_complete`, and `complete` only after the owner's answer. A note written after both records and then deleted → `complete` unasked. *Mutant:* the failure is recorded without the known cut, so the deletion does not see the build. **(b) A disk that is gone.** Leave a fetched archive that holds X at a former data directory on its own mount, let the archive's exit at its target be verified, and delete X. Unmount it, so that an empty folder stands there → `purged_live`, and the owner reads which place is unknown. On one copy mount it again and let the leftover be cleared → `managed_complete`. On another attest the place → `managed_complete`. *Mutant:* the empty folder counts as clear. **(c) A lost target.** Remove a target whose row is `current` and take its folder away, with no rescan; delete X → the row holds X until `attest-copy` ends it. A removed target without a row holds nothing. *Mutant:* a `current` row is refused. **(d) The yes.** Show two copies at a lost target with `--target`. Before the yes, bring back the file of one, with the same identities on the screen → nothing is recorded and the question is shown again. *Mutant:* only identities are compared |

## Who ends each wait

| Wait | Its end |
| --- | --- |
| Work place in use, or with a leftover | The job ends or the owner stops it, and a look finds the place clear |
| Unknown file, kept installation, upgrade image | The owner removes it; the next look |
| Unknown place | It is back and clear, or the owner attests |
| Build without a recorded outcome | The service records it when it can. **While it cannot, the wait stays and is shown** |
| Copy at a target | Verified removal, the provider's stated time, or the owner's attestation (§14.5, Text 2) |
| Open unresolved-copy entry | Only as §14.5 says. If a target that was used is gone and the owner cannot say that none was used, **this wait has no end today**; this text does not change that |
| The last answer | The owner |

## What the code does, and what must change

Read by search in F80 to F82; nothing was run.

- An early build failure or a recovered interruption can be recorded with cut 0, although the pin knows the cut. A build stopped at the reserve skips its record. **Change** both, and count failed builds in `_archives_written`.
- The note before the snapshot exists (`archive_staging`), and so do the look under exclusion and the hold on `managed_complete` and on `destroyed` (`backup_work.custody`).
- An absent or empty former folder counts as clear. **Change:** a mark on the storage, a listed place, its attestation. Today single work folders carry a mark, and a lock file lies beside the data directory; neither names the storage of a whole place. Former places without the new mark start as unknown.
- A `current` row at a removed target is refused, and the rescan reaches configured targets only. **Change.**
- One answer covers one deletion or one copy. **Change:** `--waiting`, `--target`, and the check of what was shown.

I expect no new table, state or kind of log entry; whether today's records suffice is for the implementation to show.

## Review 1, must by must

| Finding | Answer |
| --- | --- |
| F-A22-01 | Repaired: only backup copies are listed; everything else keeps its rules, in one sentence. R11, §§5.2 and 15 need no edit, since a work place is a listed copy |
| F-A22-02 (SERIOUS CHALLENGE) | Repaired by "Clear" and "Unknown". Overlaps and aliases of targets: limit |
| F-A22-03 | Repaired in one rule: what the records cannot rule out counts |
| F-A22-04 | Repaired for the reserve and the note before the snapshot. Claims per name, retries and the shutdown words: limit, today's texts |
| F-A22-05 | Repaired in one sentence. Re-authentication for the last answer: limit, today's text |
| F-A22-06 | Repaired for removed targets. A copy that returns, and `replaced`: limit |
| F-A22-07 | Refused for the core, T177 and BK-5: every hold is a listed copy, so their words hold. The privacy sentence is cut |
| F-A22-08, -09 | Repaired by four cases with one fault each; the rest is under Limits |
| F-A22-10 | Repaired; the page uses much of the review's |

## Limits

- **A copy that returns.** Today's texts do not say what happens to an exit, a finished deletion or a destroyed key when a file is found again. This text does not say it either (F-A22-06).
- **Today's rules, unchanged:** outcomes at a target after a crash and the recorded failure at shutdown (§14.5, BK-7); verification by listing; `replaced` as an exit; the exclusivity of targets (D-171).
- **The mark** shows which storage it is, not that nobody copied it. A cloned disk carries it too.
- **Not tested by W-91:** a hold for an outcome that cannot be recorded, kept installations, a disabled replica's former folders, a long upload. A stalled upload is separate from the pin; repeated pins stay with T168 (F-A22-12).
- No product test ran, and nothing is measured. F-B33-01, F-B29-01, F-B11-05, SC-P36R-01 and the limits of D-172 stay open.
- Amendment 14's note that an unrecorded failure has no attempt record described its own vote; Text 1 now adds the note. Drafts 8 of Amendment 11 and 5 of Amendment 21 share no old text with this one.

## Lineage

Draft 1: `UPMS_D4_0_85_Amendment_22_Draft_1_2026-12-26.md`, SHA-256 `cde988db7d068bc75ea09f15a5bd33a710b710c28bbda6d880836fd18b9299a2`. Review 1: `UPMS_D4_0_85_Amendment_22_Sol_Review_1_2026-12-26.md`, SHA-256 `46c1b5451b194d04fa2c95101b870b351af4b98e589607cc6f71285fd930c81d`.

Fallen away since draft 1:
- the table of holds as a rule: the rules for listed copies say it;
- "an absent folder is no hold": it was the challenge;
- the pace of the looks: left to the code;
- the rule on exits and returning files: now a limit;
- the edits to `replaced`, to "Shutdown", to C-12.6-26 and to C-14.5-16: not needed;
- five of the nine cases of W-91.
