# D4 0.85 · Amendment 19, draft 4: when a backup copy counts

25 December 2026 · Written by Claude (AI, Opus 5.6), most rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future behavior.** A backup is a saved copy used to restore your memory. This vote sets how backup copies count for protection, upgrades and deletion.

**Yes (recommended).** Before an upgrade, the program checks the backup with the newest saved state among those it recorded as successful. If none qualifies or that file fails the checks, the upgrade stops without trying an older backup. The most recent success stays on record even if the file stops counting as protection. When trimming old backups, the program verifies that the newer copies needed by your settings are still there before removing an older one. An unfinished removal stays on the list for another try.

For a deletion, the program first accounts for the copies it manages: it verified removal, waited out the provider's stated time, or used your confirmation. Waiting gives no proof of erasure. If any backup that might have held your text was begun at a backup place, you must then confirm that no copy remains in places the program does not manage.

**Simpler for unfinished backups.** Backups are first built in a working area on your disk. A deletion waits until that whole area is empty. A copy of that area that somebody made by hand is not tracked, and you are not asked.

**The price.** You may have to confirm after a backup that never succeeded. If the working area cannot be cleared, the deletion stays open. The code needs changes. Nothing is measured. The core's backup section and two of its checks change.

**No or blank.** Today's rules stay. They already ask for confirmation about outside copies when an archive holding the text was written. This vote changes which backups count for current protection and upgrades and how unfinished writes and removals affect deletion.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §12.7, T175 and T177 (D3). The base has Amendments 1 to 10, 12 and 13 (up to D-225); D-223's rules are not in use. **Scientific record: none material:** rules for backup and accounting only. Each old text stands exactly once in the named file, and no accepted amendment replaces it. `\|` stands for `|`.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |

**With other texts.** No place stands in two of them. Only W-78 (f) needs Amendment 14. This vote stands on today's restore rule. Review the exact Amendment 17 text for composition before either vote is used to change the safety writer or the replacement gate.

## The simpler staging rule, and whether it fits

**Staging is a managed surface, like the live store, for as long as anything recoverable is there. It is not an archive that was written.**

1. Core §12.3 names staging files among the surfaces of a deletion, and §12.4 lets `purged_live` wait for every live store.
2. Core §12.7 names no exit by clearing. The one reading below settles that: "written" begins at the first claim for a name at a target.
3. §§12.4 and 12.7 allow `complete` only when no untracked copy can hold the content. A hand-made copy of the staging area could, so the reading **narrows a promise of D3 and is part of the vote**. The live store is treated that way today.
4. Core §12.7's unresolved-copy entry speaks of targets only. The staging area of a lost or replaced installation is treated like its live store: a limit.
5. D1 leaves deletion mechanics to D3; I found no D1 rule against this.

**SERIOUS CHALLENGE of review 3** (staging history lost in a restore or crash): answered by this rule. **Open with either answer:** SC-P36R-01 (Amendment 17), F-B33-01 (code).

## The definition

Old (D4 §14.5, before "Archive content and cut"):
> **Archive content and cut.** `upmsd`'s archive writer

New:
> **Four facts about a copy at a target.** They are judged separately for each name at each target and for each provider-held residual, and every rule on archives uses them. For this accounting a target is every present or former place where UPMS writes archives, the place of the local archive of §14.4 step 1 included. What is only in the staging area is no such copy.
> - **Possible.** It may hold the bytes of its cut, or once may have. A durable claim makes its named copy possible. A provider-held residual is possible from the remote removal or the gap that requires it to be listed. Preserve evidence of every possible write after cleanup and replay, independently for each target name. Clear that fact only on durable affirmative proof the write could not have occurred. Absence after cleanup supplies no such proof.
>
>   For a restore that installs the instance, use its verified source and cut as evidence of an archive write even when its copy record is absent. List a source at a target until it has an exit basis. Include a source elsewhere in the outside-copy condition. Merge proved copy history from the cut and surviving log. Where a gap could hide a target write covering the unit, withhold the no-archive route to complete.
> - **Verified.** For a target copy, bind the step 2 checks to the archive identity and written bytes, and after a move to the final name. For an incoming restore file, use Discovery's full validation. After restart, replay or restore, or when presence is missing or uncertain, re-establish the identity and presence of the file before relying on them. A name listing alone does not do that.
> - **Published.** Publication succeeds when the verified final copy's current transition, its bound sealed result and its authenticated commit decision are all durable as required by §14.2. A void, a disposition or a current row alone does not establish success. The latest proved publication is the target's last verified success. Keep it as a past success after removal and through replay. After a restore, credit past success only on surviving evidence of all three; otherwise show publication as unproved. A past success **protects now** only while the same file's presence is verified. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.
> - **Gone.** A copy is gone from managed accounting when no further write can reach it under its claim and evidence of its applicable exit has been durably recorded for replay. Only then has it an exit basis (§12.6). For each name, including the source of a move, record verified removal, durable proof no write occurred, or the owner's attestation of destruction where the name is unreachable under §12.6. Verify removal of a reachable name by listing. A successor's publication, an inventory label or a failed check alone gives no exit. Before or with a remote name's exit, record separately any residual that could remain, including after a move or an attested exit. Close a residual only after its applicable stated retention has passed, or on the owner's attestation when retention is unknown. Count a provider's stated retention from the proved removal time for that name, or from the time the exit is established if removal time is unknown. For a residual found by reconciliation use the reconciliation time. An attestation about one copy does not answer for outside copies.
>
> **Archive content and cut.** `upmsd`'s archive writer

## The staging rule

Old (D4 §14.5, "Staging"):
> The archive is staged inside the instance's allocation. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}` and no record changes.

New:
> The archive is staged inside the instance's allocation. The **staging area** is every place there in which an archive is built or a fetched one is checked, with all that is in it: packages, parts, wrapped keys, finished files. It is a managed surface like the live store; nothing in it is an archive that was written. One **archive lock** per instance admits one run or one clearing at a time. A run holds it from before its snapshot until it has ended, and it begins and ends by clearing the area. If the area cannot be cleared at the beginning, the run fails before its build.
>
>   The area leaves a deletion by verified clearing under that lock: inspect the whole area, remove whatever is in it, and establish that nothing is left. No record of its files is needed or stands in for the inspection, and a failed inspection establishes nothing. After a restart or a restore the area is inspected again. If staging would breach the disk reserve (§16), archiving fails with `archive_failed{disk_reserve}` before any target claim.

## The rules that use them

Old (D4 §14.5, "Copy policy and inventory", Single and Dated):
> - **Single:** after the new archive is recorded `current`, the previous one is deleted, so one copy remains; for a moment there are two.
> - **Dated:** after the new archive is recorded `current`, the oldest copies beyond `keep_latest` are deleted.

New:
> - After successful publication, apply the target's policy to all its published names: retain only the newest one for Single or the newest `keep_latest` for Dated once retention succeeds. Before removing a published copy under retention, verify that the newer published copies required by the current policy are still present with their verified identities. If the check cannot establish that, leave the older copy in place and report the reason. Reconcile pending removals on a later run for that target; no new publication is needed when the required newer copies are already proved usable. The next line is about reachable names.

Old (D4 §14.5, "Copy policy and inventory"):
> A replaced or removed copy on a remote target becomes `provider_held` until the target's retention statement says it has passed, and then becomes `expired_by_provider_policy`; with retention `unknown`, it stays `provider_held` until the owner attests otherwise.

New:
> Exits and provider-held residuals follow ‘Gone’ above.
>
> **After an interruption.** Settle an open entry under §14.2 before touching its target; a restore-held entry follows §§14.4 and 14.6. Before unlink, durably bind the retention attempt to the predecessor name, archive identity and successor publication. After fencing further writes, reconcile and retry cleanup of abandoned staging, unpublished destinations and move sources that may remain. This cleanup does not require a successor publication. A failed check keeps the copy listed.

Old (D4 §14.5, "Protection statement", its last sentence):
> counted within the L0 budget (§11.1).

New:
> counted within the L0 budget (§11.1).
>
> **Attempt record.** Before an eligible run starts its build or target work, durably record the content-free attempt ID, each intended target and the start time, independently of the transition result and key access. If admission cannot be recorded, refuse before any build or target work. Record each target's outcome separately; a build failure is that of every intended target. An attempt without a recorded outcome, after a crash or at shutdown too, is shown as interrupted until reconciled. Show the latest attempt separately from the last verified success and current protection.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2 | `target?`, `name?`, `location`, | `target?`, `name?`, each claimed name, with its own possible-write history, recorded state and exit evidence (§14.5), `location`, |
| D4 §12.6, "Surfaces" | **archive copies**: every `backup_inventory` | the **archive staging area** (§14.5), a live surface: it is clear for this deletion once a verified clearing, made after the unit's rows and payload left the live stores, has found or left it empty; **archive copies**, read after that clearing: every copy at a target that may hold the unit and is possible and not gone (§14.5), published or not. The unit may be in every `backup_inventory` |
| D4 §12.6, "Completion", the first way | - no archive was written while the content existed; | - No archive that held or may have held the content was written. An archive counts as written from the first durable claim for a name at a target, whether or not it was finished, published or still exists. Exclude a claim only on affirmative evidence that nothing could have been written under it. |
| D4 §14.5, effective protection | an archive target only after its first verified archive. | an archive target only while it has a copy that protects now. |
| D4 §14.5, "Archive content and cut", step 2 | A deletion during the build therefore lists this archive among its copies (§12.6). | A deletion during the build therefore lists the staging area, and every copy that this run has claimed (§12.6). |
| D4 §14.5, "Targets", before step 1 | The publication protocol for each target: | Before a write or move, commit a claim in the inventory and log for the destination name, archive identity, target and cut. Require the claim's sealed result and durable commit decision before the write or move. A refusal proved to precede any authenticated claim entry has no copy transition. Reconcile an uncertain or open entry under §14.2. The publication protocol for each target: |
| D4 §14.5, "Copy policy and inventory" | Every write, verification, replacement, removal and failure is an `archive_copy` log entry (§14.1) and a `backup_inventory` row (§5.2). | Each copy transition is an `archive_copy` log entry (§14.1) and a `backup_inventory` row (§5.2). An attempt that fails without one stands in the attempt record below. |
| D4 §14.5, "Test restore" | and writes no unresolved-copy entry. | and records no copy or unresolved-copy change in the live instance. |
| D4 §18 | An archive could not be built, written or verified (`disk_reserve`, `incomplete`, `target_unavailable`, `verification_failed`); earlier copies are kept and nothing incomplete is published (§14.5) | A build or a target failed before publishing its archive (`disk_reserve`, `incomplete`, `target_unavailable`, `verification_failed`). Keep earlier copies and publish nothing incomplete. Report a later retention failure separately, without withdrawing the publication success. Keep successes of other targets. (§14.5) |
| Amendment 8, §5.4, point 3 | Of the verified archives (§14.5) it takes | Of the published archives (§14.5) it takes |
| Amendment 8, U5 | of two whole archives, the newest is then missing, damaged or another one at its target, while the older one stays whole | publish two archives and record both successes. Separately make the one with the newest cut missing, damaged or replaced by different bytes at its target. Keep the older published archive usable and require refusal without fallback |
| Amendment 8, U5 | Confirm in a fresh run and require success. | Confirm in a fresh run and require success. With an older successfully published archive and a newer verified file without a durable publication decision, require selection of the older archive and run its checks. |
| Core §12.7, "Protection statement" | and their last verified success: | and currently verified protection, with the last successful publication shown separately: |
| Core §12.7, `complete`: **the one reading** | either no archive was written while the content existed, | either no archive was written while the content existed (an archive counts as written from the first durable claim for a name at a target; what is only in UPMS's staging area is a live surface under §§12.3 and 12.4 until the whole area is verified clear, and a copy of that area made by hand is not tracked, as with the live store), |
| Core §15.1, T175 | and each older copy is removed only after its successor is verified | and each older copy is removed only after its successor is published. Fail a predecessor removal, make a required successor missing or unconfirmed and retry. Require the predecessor to stay. Restore the required newer copies and retry without another publication. Require each excess name to leave by its own recorded exit |
| Core §15.1, T177 | The deletion trigger's verified replacement removes the single copy. | The deletion trigger's published replacement removes the single copy, and T175's cases of a failed removal hold for it too. |
| Evidence, BK-2 | At the reserve: `archive_failed{disk_reserve}`, with no record changed. | At the reserve: `archive_failed{disk_reserve}`, before any target claim, and the status shows the failed attempt with its cause. Fail A's removal after publishing B, then publish C and repair retention. Require A and B to leave by their own recorded exits and C to remain. Run T175's cases of a failed removal under both policies. Fail removal after direct-upload verification fails, then repair access and retry without a successful publication. Require the copy to leave by its own recorded exit and keep any provider residual until its separate exit. |
| Evidence, BK-2, dated | run five archives, then fail the fifth's verification. | publish five archives; on a separate run from the same starting state, fail the fifth's verification. |
| Evidence, BK-5 | The single copy leaves `replaced`. | The single copy leaves `replaced`. On a remote move and on an unreachable-name attestation, check name and residual exits independently, each on its applicable clock (‘Gone’). Require that proof a claim never wrote clears only that claim, leaving any residual from a reconciliation in place. |
| Evidence, BK-6 | and the statement returns to `replica` only after synchronization completes | and the statement returns to `replica` only after synchronization completes. With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive |
| Evidence, C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}` before any target claim \| |
| Evidence, C-14.5-14 | every step an `archive_copy` entry and inventory row \| BK-2 \| | every copy transition an `archive_copy` entry and inventory row. Exits follow ‘Gone’. At an initial reserve refusal require no staging file and no target claim. At a later reserve refusal require no target claim and account for any material already staged until its exit. \| BK-2, W-78 \| |
| Evidence, C-14.5-18 | test restore writes none and changes no live credential file | test restore records no copy or unresolved-copy change in the live instance and changes no live credential file |

Evidence §4.10 adds:

> | W-78 | §§5.2, 12.6, 14.1, 14.5, 18; BK-2, BK-5, BK-6, C-12.6-20, -25 to -27, C-14.5-8, -14, -18, -19, -23, -25 | The four facts about a copy, and the staging area, each at its own cut | Use the real writer, on an empty and on a seeded target. **(a) Sealing.** Inject the seal fault separately at the first claim of a run, at `current` and at the record of a removal. After a failed first claim verify no target write. **(b) Attempts.** Refuse at the initial and at a later reserve check (C-14.5-14). Fail attempt admission: no build, target work or claim. Kill before a failure is recorded: shown as interrupted. Use two remote targets and seed B with a published copy. Publish to A, then cause a write failure on B. Require A's success and current protection, B's typed target failure and unchanged prior success, and both target outcomes under the same attempt after restart. **(c) Publication.** Stop after the `current` transition and before its required decision, and replay such a cut. Require no publication success, protection credit or removal of the predecessor until the decision is durable. **(d) Claims and exits.** Cut after a retention unlink and before its record, after the claim's entry, at a partial write, and after the move but before `current`. Restart and delete an item of the cut: every name that may survive stays listed until its own recorded exit. Cut between verified absence and its record: still listed. On a lost claim acknowledgement require no duplicate claim or write. A claim proved never to have written does not stop `complete` without attestation. Restore with the source's own copy record absent and require the source to count. Withhold the tested target name's exit. After every other exit is established, require neither completion state. Then record the withheld exit and verify that its possible-write history still defeats the no-archive route, also after replay of a cut from before the claim with the surviving log. **(e) Staging.** With no claim made and no archive holding the unit, stop separately at a package, at parts with wrapped keys and at a finished file. Delete an item from the cut. Require the area listed and no `purged_live` while anything is there, also after a restart, a restore of an earlier cut that knows nothing of the files, and a failed inspection or removal. Then clear the area, establish every other exit and require `complete` without attestation. Repeat with one claim that may have written, and require `managed_complete` until the outside-copy attestation. Start a run during the purge, and require that nothing staged after the clearing holds the unit's rows or payload. **(f) Only with Amendment 14 in force.** Leave an archive transition with a possible copy open: its target recheck fails after admission, and sealing of the void stalls. Require an eligible deletion to take effect once and to list every possible copy, after a restart and after a restore from before both with the surviving log; there the entry stays restore-held. **(g) The reply.** Keep authorization, admission and reply accounting usable. In a live manual run withhold the archive result's scope key before any authenticated operation entry and require `payload_unavailable` with reason `key`. In a separate live run keep the key usable, prove the matching entry is authenticated, then withhold its required off-site decision acknowledgement and require `recovery_log_unavailable`. Assert the exact pending pair or its omission at each cut under §14.2. Run both cuts with and without Amendment 14. **Mutants:** an entry written after its result failed to seal; publication read from the `current` row alone; a copy of doubtful presence counted as protection; a predecessor removed while its successor is missing; an exit credited before it is recorded; the area judged by a record and not by its content; a build in staging counted as an archive written |

*Kept and shown* (goes with the vote): a content-free attempt record; possible writes at targets, after the copy is gone too.

## Review 3, finding by finding

| Finding | Answer |
| --- | --- |
| F-A19-22, -23 | **The simpler rule.** No gap entry is left to close, and material counts from its first byte without a record. An area that cannot be cleared stays open; no attestation closes it. The reserve sentences of -23 stand in C-14.5-14 |
| -24 | Word for word in §14.5 and T175; T177 and BK-2 point to T175. BK-2 keeps the A/B/C case |
| -25 | Word for word in §14.5, BK-2 and BK-5, but its second sentence is worked into ‘Gone’; in BK-5 "target-history residual" is "residual from a reconciliation". R-22 and T177's exits go back to today's words. "Verified by listing" stays, an anchor of Amendment 17; the line before it limits it |
| -26, -29 | Word for word; -26 in §18 and W-78 (b). R-22 has today's words again, without the sentence it objected to |
| -27 | (d) and (g) word for word; (e) **the simpler rule** |
| -28 | The source sentence word for word. "Target-history or managed-copy change" is "unresolved-copy change": **the simpler rule** leaves no other entry |
| -30 to -33 | Taken: page (shortened, with the new paragraph for its staging sentences), "With other texts", Limits |

**Out with the staging history:** its entry, hold and handover; the unresolved managed-copy entry; the names "target-history entry" and "managed backup locations"; their rows and tests. **Back to today's words,** which the definitions cover: §12.6 Status and standing lines, §14.1, Discovery, steps 3 and 4, shutdown, R-22, four places of core §12.7, BK-7, eight C-rows. **Shortened by me:** "Verified", "Published" after a restore, sealing, attempts, W-78 (out: the key-store outage reply in (a), and the steps by which (f) is set up). **Mine:** the staging rule and its lock, the reading, W-78 (e), what counts as a target, "published" for "verified" in T175 and T177.

## Limits

- No product test ran and nothing is measured.
- **A hand-made copy of the staging area** is not tracked. It matters only where no archive ever had a claim at a target; otherwise the outside-copy confirmation is due.
- **An old installation** (a lost machine, a replaced allocation) can keep its staging area with its live store. Today's rules list neither; Amendment 17 has restore.
- The code already locks its runs, clears old builds at the start and holds a deletion while a build directory is recorded. It judges by that record, can leave other working folders in the area, and does not seal results (F-B33-01).
- A long upload delays `purged_live`, since the run holds the lock. A missed 24 h target shows as `purge_failed`.
- Existing repair and qualification items remain open. This vote supplies no new interruption warning, provider erasure proof or deployment evidence.

## Lineage

Draft 3 holds the earlier lineage: `UPMS_D4_0_85_Amendment_19_Draft_3_2026-12-25.md`, SHA-256 `a3913c2d751d820a689153c79bfc7ba2a8ad75561cf024dc44e4b230750d76c9`. Its review: `UPMS_D4_0_85_Amendment_19_Sol_Review_3_2026-12-25.md`, SHA-256 `bd719eb0f709b7de9e183139483a0d7902fa99c27f707dcbe7f0e9b32509c9e5`.
