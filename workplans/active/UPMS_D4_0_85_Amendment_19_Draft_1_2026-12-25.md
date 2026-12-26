# D4 0.85 · Amendment 19, draft 1: when a backup copy counts

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future behavior.** A backup is a saved copy used to restore your memory. When does one count, and when is an old one gone? This text separates four facts about each copy: it may exist, its file passed the checks, it was recorded as a success, and it has left.

**Yes (recommended).** A saved file can pass the checks for an ordinary restore before the program has finished recording it as a success. Until then it does not count as protection or qualify as the backup for an upgrade. An upgrade checks the newest backup recorded as a success and can refuse if that backup is missing or unusable. A restore that would replace newer live data also waits until its fresh safety backup succeeds. An interrupted cleanup can leave the old copy missing or uncertain after a new backup succeeds.

A copy that might hold deleted text keeps the deletion unfinished, even if that backup never succeeded. Then you must also confirm that no copy remains outside the backup locations. For some copies the program can check removal. For others it records that the time stated by the storage provider has passed, or relies on your confirmation. It shows which applies.

**The price.** You confirm more often, and deletions stay unfinished longer. While the service that unlocks your texts is out, new backups can fail and protection grows older. The status shows it. The code needs changes. Nothing is measured.

This vote also updates two required checks. One checks when old backups can be removed and how many remain when cleanup works. The other checks how a deletion accounts for old copies until each has a basis for leaving the list.

**No or blank.** Today's rules stay. The safety backup must be written first, but need not be a recorded success. A deletion can be called complete although an unfinished backup once held the text.

**Not part of this vote:** replies during an outage and the order of deletions (Amendment 14). Each can be accepted without the other.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with two test rows of the core (T175 and T177, D3). The vote also updates core 6.34 tests T175 and T177 to check these archive rules. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited. These rules stood in Amendment 14 up to its draft 9; review 9 asked for the split and gave F-A14I-01 to -06.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. Where an accepted amendment holds the present words, the place names that amendment and the old text stands in its file. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 12.6 ("Surfaces", "Completion"), 14.1 (`archive_copy`), 14.5, 18 (`archive_failed`), 24 (R-22) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | BK-1, BK-2, BK-5 to BK-7, C-12.6-25 to -27, C-14.4-22, C-14.5-8, -11, -14, -16, -17, -19, -23, -25, -26; the new row W-78 in §4.10 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §5.4 point 3 and U5 |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §15.1, T175 and T177 |

**With Amendment 14, in either order.** No place stands in both. Without 14, an open archive entry holds a later deletion in log order, as §14.2 says today; the definition below does not change that. With 14, its rule on earlier entries governs archive entries like any other, and W-78 (f) tests it. "Published" asks for a sealed result, which §§6.2 and 15 already demand; 14 defers sealing for a committed deletion only.

**Scientific record: none material,** because these are rules for backup, recovery and accounting; no meaning of D1 or method of D2 changes.

**SERIOUS CHALLENGE, from review 9, answered here:** a finished staging archive could lose its history once removed, and a verified file without a durable decision could pass as the backup that protects a restore over live data (§§12.6, 14.5, 14.4 step 1, against core §12.7). **F-B33-01** (the working code keeps results of archive copies in the clear while the key store is out) stays open; the code needs a repair with either answer.

## The definition

Old (D4 §14.5, before "Archive content and cut"):
> **Archive content and cut.** `upmsd`'s archive writer

New:
> **Four facts about a copy.** They are judged separately for the finished staging archive and for the copy under each name at each target. Every rule on archives uses the words in this sense.
> - **Possible:** it may hold the bytes of its cut, or once may have. A staging copy is possible from its staging record on, a target copy from the claim of its name on ("Targets"). The hold of an open build counts as one too. It stays so unless affirmative evidence establishes that the write could not have occurred.
> - **Verified:** the file passed the checks of "Targets" step 2, or for a restore those of "Discovery". This says nothing of what was recorded.
> - **Published:** its verified `current` transition, that transition's sealed result and its required decision are durable. The latest publication is the target's last verified success. The copy **protects now** only while its presence also remains verified. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.
> - **Gone:** it can receive no further write, and its own exit is established. Verified removal, provider-policy expiry and owner attestation are distinct bases. Until then a possible copy stays listed.
>
> An inventory or log state alone proves neither successful publication nor a copy's exit. In core §12.7, a single copy leaves after a successfully published replacement and verified removal of the predecessor on the target. Account for provider-held bytes separately. The guarantee about leaving earlier copies intact applies to the publication attempt. Retention is a later attempt.
>
> **Archive content and cut.** `upmsd`'s archive writer

## The rules that use it

Old (D4 §14.5, "Copy policy and inventory"):
> with retention `unknown`, it stays `provider_held` until the owner attests otherwise.

New:
> with retention `unknown`, it stays `provider_held` until the owner attests otherwise.
>
> **When a result cannot be sealed.** Prepare a sealed result for the bound transition before its operation entry. A failure before append leaves no operation entry or inventory transition. If a later fault leaves an ordinary entry open, keep its binding and last recorded state. On the next run, settle it under §14.2 before touching the affected target, rechecking target facts needed for that transition. A restore-held entry still follows §§14.4 and 14.6.
>
> **After an interruption.** If retention is interrupted after unlink, the publication success stays and the interrupted retention is reported. Where a recorded copy's presence is in doubt, show its last recorded state and its observed state, missing or unconfirmed.

Old (D4 §14.5, "Protection statement", its last sentence):
> counted within the L0 budget (§11.1).

New:
> counted within the L0 budget (§11.1).
>
> **Attempt record.** Before target work, durably record a content-free attempt ID, target and time independently of the transition result and of key access. Record the typed failure before reporting a failed attempt. An attempt left open by a crash is shown as interrupted with cause unknown until reconciled. Show the latest attempt separately from the last verified success and current protection.

Old (D4 §14.5, before "Test restore"):
> **Test restore.** `upms restore test

New:
> **The archive before a restore over live data** (§14.4 step 1). Before restoring over a newer live instance, obtain the owner's confirmation and successfully publish a fresh local archive of the live instance under §14.5. Require its presence to remain verified before replacing the live instance. This is the fresh local archive required by core §12.7. The incoming archive needs only to be verified ("Discovery").
>
> **Test restore.** `upms restore test

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2 | `target?`, `name?`, `location`, | `target?`, `name?`, the names it claims (§14.5), `location`, |
| D4 §5.2 | `attested`), `rotation_due` \| | `attested`), `rotation_due`. Preserve possible writes at staging and at each target independently, across cleanup and replay (§14.5). \| |
| D4 §12.6, "Surfaces" | **archive copies**: every `backup_inventory` | **archive copies**: every copy that may hold the unit and is possible and not gone (§14.5), staged or at a target, published or not. The unit may be in every `backup_inventory` |
| D4 §12.6, "Surfaces" | , with its state and how it leaves (§14.5). A later archive holds neither | . Each is shown with its recorded and observed states and how it leaves (§14.5). A later archive holds neither |
| D4 §12.6, "Completion" | and no unresolved-copy entry it depends on is open. | and no unresolved-copy entry it depends on is open. An archive copy has an exit basis only when it is gone (§14.5). |
| D4 §12.6, "Completion", the first way | - no archive was written while the content existed; | - No archive that held or may have held the content was written. Include a finished staging archive and a possible target copy, whether or not either was published or still exists. Exclude a hold or claim only on affirmative evidence that it could not have supplied or received such an archive. Absence after cleanup proves no such thing. |
| D4 §14.1 | until evidence establishes a stronger value \| | until evidence establishes a stronger value. Replay keeps every possible write (§14.5), even after the last name leaves. Recovery must retain the possible staging write even when no target claim was made. \| |
| D4 §14.1 | \| `archive_copy` \| Archive identity, target identity, name, cut, | \| `archive_copy` \| Archive identity, target identity, name, the names it claims (§14.5), cut, |
| D4 §14.5, effective protection | the replica counts only while it is synchronized, and an archive target only after its first verified archive. | the replica counts only while it is synchronized, and an archive target only while it has a copy that protects now. |
| D4 §14.5, "Archive content and cut", step 2 | A deletion during the build therefore lists this archive among its copies (§12.6). | Before the snapshot can supply an archive, register a hold visible to deletion accounting. Before a finished staging archive can exist, durably record that it may be written and the cut it covers. Keep that history after staging exits and across replay. Clear it only on affirmative evidence that no finished staging archive could have been written. Before dropping the build pin, hand the hold over to that staging record or to the committed claims. Release the hold for a target once its first claim is committed and its decision is durable, or once that attempt can no longer put bytes on that target and its staging copy is gone or still listed. A claim takes over accounting for its own target only. After an interruption or expiry do not use the staged cut for a target whose hold or committed claim cannot be proved. A deletion during the build therefore lists this archive among its copies (§12.6). |
| D4 §14.5, "Staging" | fails with `archive_failed{disk_reserve}` and no record changes. | fails with `archive_failed{disk_reserve}` before target work and without a copy transition. |
| D4 §14.5, "Targets", before step 1 | The publication protocol for each target: | Before a write or move, commit a claim in the inventory and log for the destination name, archive identity, target and cut. Require the claim's sealed result and durable commit decision before the write or move. A refusal proved to precede any authenticated claim entry has no copy transition. Reconcile an uncertain or open entry under §14.2. The publication protocol for each target: |
| D4 §14.5, "Targets", step 3 | On a target that cannot move, the upload goes straight to `⟨name⟩`, and a copy that fails verification is deleted, never recorded as current. | On a target that cannot move, claim the final name before direct upload. If verification fails, attempt verified removal; the copy is never recorded as current. |
| D4 §14.5, "Targets", step 4 | Record it as `verified` and `current` in the inventory, durably, before any earlier copy is touched. | Publish it: record the verified `current` transition with its sealed result and decision, durably. Only then begin retention. |
| D4 §14.5, "Discovery" | Once a first archive has been recorded on a target, a crash at any point of publication leaves at least one complete, recorded archive there. | A verified candidate is enough here, published or not. Once a target has a published archive, an interrupted later publication leaves that predecessor intact. |
| D4 §14.5, "Copy policy and inventory", Single | **Single:** after the new archive is recorded `current`, the previous one is deleted, so one copy remains; for a moment there are two. | **Single:** after the new archive is published, attempt verified removal of the previous one. |
| D4 §14.5, "Copy policy and inventory", Dated | **Dated:** after the new archive is recorded `current`, the oldest copies beyond `keep_latest` are deleted. | **Dated:** after the new archive is published, attempt verified removal of the oldest copies beyond `keep_latest`. |
| D4 §14.5, "Copy policy and inventory" | Every write, verification, replacement, removal and failure is an `archive_copy` log entry (§14.1) and a `backup_inventory` row (§5.2). | Each copy transition is an `archive_copy` log entry (§14.1) and a `backup_inventory` row (§5.2). An attempt that fails without a copy transition stands in the attempt record below. |
| D4 §14.5, shutdown | shutdown continues and the attempt is recorded as failed. | shutdown continues. The attempt record shows the attempt as failed, or as interrupted if its failure could no longer be recorded. |
| D4 §14.5, "Protection statement" | compute it from the backup configuration and the inventory, as | compute it from the backup configuration, the inventory and the attempt record, as |
| D4 §18 | An archive could not be built, written or verified (`disk_reserve`, `incomplete`, `target_unavailable`, `verification_failed`); earlier copies are kept and nothing incomplete is published (§14.5) | An archive attempt failed before successful publication, for example because of `disk_reserve`, `incomplete`, `target_unavailable` or `verification_failed`. Keep earlier copies and publish nothing incomplete. Report a later retention failure separately, without withdrawing the publication success. Apply §§13.1 and 14.2 where those reply rules govern. (§14.5) |
| D4 §24, R-22 | Under the single policy, a target briefly holds two archives: the new one is published under its own name and recorded `current` before the old one is deleted. | Under the single-copy policy, with retention usable, the target can hold both files. Remove the old file only after successful publication of the new archive. Record the target exit only after verifying removal. Track any provider-held residual under its own exit rule. |
| Amendment 8, §5.4, point 3 | Of the verified archives (§14.5) it takes the one with the newest cut; of two with the same cut, the one with the greater identity. | Of the published archives (§14.5) it takes the one with the newest cut; of two with the same cut, the one with the greater identity. |
| Amendment 8, U5 | Confirm in a fresh run and require success. | Confirm in a fresh run and require success. With an older successfully published archive and a newer verified file without a durable publication decision, require selection of the older archive and run its checks. |
| Core §15.1, T175 | after five archives exactly the latest three remain, and each older copy is removed only after its successor is verified | With retention usable, exactly the latest three remain after five successful publications. Verify each older copy's removal after its successor's successful publication. |
| Core §15.1, T177 | The deletion trigger's verified replacement removes the single copy. | The deletion trigger writes a replacement of the single copy. Under the single-copy policy, with retention usable, the target can hold both files. Remove the old file only after successful publication of the new archive. Record the target exit only after verifying removal. Track any provider-held residual under its own exit rule. |
| Core §15.1, T177 | It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed. | It becomes `complete` only on the owner's attestation that no outside copy remains, or when §12.6 establishes that no archive was written while the content existed. |
| Evidence, BK-1 | shows the archive's cut and writes a local archive first. | shows the archive's cut and first publishes a local archive (§14.5). For the local safety archive, stop after the file is verified and the `current` transition is recorded, with the publication decision still missing. Require the live instance to remain intact. Reconcile, verify the safety archive's presence and require the confirmed restore to proceed only after successful publication. |
| Evidence, BK-2 | At the reserve: `archive_failed{disk_reserve}`, with no record changed. | At the reserve: `archive_failed{disk_reserve}`, before target work and without a copy transition, and the status shows the failed attempt. Sealing faults and further cuts are in W-78. |
| Evidence, BK-2, dated stimulus | Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. | Dated policy with `keep_latest` 3: On an empty target with retention usable, publish five archives and verify that only the latest three remain under their target names. On a separate run from the same starting state, fail verification of the fifth attempt and require the previous three published copies to remain. |
| Evidence, BK-2, dated outcome | Dated: exactly the latest three remain, and a failed fifth leaves the previous three. | Dated: in the first run exactly the latest three remain; in the second the previous three published copies remain. |
| Evidence, BK-2, first publication | the status shows no verified archive, | the status shows no published archive, |
| Evidence, BK-2, the old copy | The old copy is deleted only after the new one's `current` record is durable. | The old copy is removed only after the new one is published. On the target that cannot move, a failed verification whose removal cannot be verified gives no publication and keeps the copy listed. |
| Evidence, BK-2, the mutant | Replacing the old archive's name before the new one is recorded | Replacing the old archive's name before the new one is published |
| Evidence, BK-5, the single copy | The single copy leaves `replaced`. | The predecessor gets target exit `replaced` after verified removal. A provider-held residual stays listed until its own exit basis applies. |
| Evidence, BK-5 (f) | The failed removal writes an `archive_copy` entry with closure `unknown`, | Keep logging, result sealing and decision durability usable for this run. The failed removal changes the copy's recorded state, so it writes an `archive_copy` entry, with closure `unknown`, |
| Evidence, BK-6 | Each statement matches its core §12.7 row; | Each statement matches its core §12.7 row; the latest attempt is shown separately from the last verified success and current protection; |
| Evidence, BK-6 | and the statement returns to `replica` only after synchronization completes | and the statement returns to `replica` only after synchronization completes. With one successfully published off-machine archive and no replica, make that archive unreachable without starting another publication. Require the last success to stay on record, the observed presence to be unconfirmed and current protection to stop counting that archive. Repeat with verified absence. The copy's deletion listing still follows its own exit rule |
| Evidence, BK-7 | abandoned at 120 s and recorded failed, | abandoned at 120 s and shown as failed, or as interrupted if its failure could no longer be recorded, |
| Evidence, C-12.6-25 | Archive copies listed per deletion with their states and exit bases \| BK-5 \| | Every archive copy that is possible and not gone (§14.5) listed per deletion with its states and exit basis. While a covering hold or staged copy remains unresolved, require neither completion state. \| BK-5, W-78 \| |
| Evidence, C-12.6-26 | and no dependent unresolved-copy entry is open \| BK-5 \| | and no dependent unresolved-copy entry is open. While a covering hold or staged copy remains unresolved, require neither completion state. \| BK-5, W-78 \| |
| Evidence, C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only without any archive that held or may have held the content, by the first way of §12.6, or after `attest-no-outside-copies`; the staging branch is W-78 (e) \| BK-5, W-78 \| |
| Evidence, C-14.4-22 | \| C-14.4-22 \| Restore over | \| C-14.4-22 \| The local archive counts once it is published and its presence stays verified (§14.5). Restore over |
| Evidence, C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}` before target work and without a copy transition \| |
| Evidence, C-14.5-11 | ; on a target that cannot move, direct upload with a failed copy deleted | ; on a target that cannot move, direct upload to a claimed name, with verified removal of a failed copy attempted |
| Evidence, C-14.5-14 | every step an `archive_copy` entry and inventory row \| BK-2 \| | every copy transition an `archive_copy` entry and inventory row; a refused or interrupted attempt in the attempt record \| BK-2, W-78 \| |
| Evidence, C-14.5-16 | shutdown bound, deletion trigger, manual run \| BK-7, BK-5 \| | shutdown bound with its attempt shown as failed or interrupted, deletion trigger, manual run \| BK-7, BK-5, W-78 \| |
| Evidence, C-14.5-17 | including the L0 line within budget \| BK-6 \| | including the L0 line within budget; the latest attempt apart from the last verified success and current protection \| BK-6, W-78 \| |
| Evidence, C-14.5-19 | nothing incomplete is published \| BK-1 \| | nothing incomplete is published; the hold passes to staging record or claim \| BK-1, W-78 \| |
| Evidence, C-14.5-23 | verify, move to a new name, record `current` before deleting earlier copies; discovery validates fully \| BK-2 \| | claim, verify, move to a new name, publish before removing earlier copies; discovery validates fully \| BK-2, W-78 \| |
| Evidence, C-14.5-25 | Configured methods and effective protection are distinguished \| BK-6 \| | Configured methods and effective protection are distinguished, and the last success from what protects now \| BK-6, W-78 \| |
| Evidence, C-14.5-26 | the crash guarantee holds once a first archive is recorded | the crash guarantee holds once a first archive is published |

Evidence §4.10 adds:

> | W-78 | §§5.2, 12.6, 14.1, 14.5, 18; BK-2, BK-5, BK-6, C-12.6-25 to -27, C-14.5-14, -16, -17, -19, -23, -25 | The four facts about an archive copy, each at its own cut | Use the real writer, on an empty and on a seeded target. **(a) Sealing.** Inject the seal fault separately at the first copy claim of a run, at `current` after the ordinary verification, and at the record of a removal. After a failed first claim verify no target write. At a missing scope key require `payload_unavailable{reason:key}`, and at an outage `payload_unavailable{reason:kms}`. After repair exercise both completed transition and safe cleanup. **(b) Attempts.** Fail the initial attempt record and require no target work or claim. Separately kill before the failure is recorded, and require the attempt shown as interrupted. **(c) Publication.** Separately stop after the canonical `current` transition and before its required decision. Before reconciliation, require no new publication success or protection credit and require that no attempt to remove the predecessor has started. On a seeded target require the predecessor still present and accounted for. Then reconcile and check success only when the decision is durable. **(d) Retention and claims.** Cut the separate retention attempt after unlink and before the removal record. Require the new publication to remain the last verified success, and the old target copy and any provider-held residual to stay listed until each is gone. Kill separately after the claim's entry, at a partial write, and after the move but before `current`. Restart, make the target unavailable, delete an item from the cut and require its possible archive copy to remain listed, with no `managed_complete`. Interrupt a move at a cut where both names may survive, and require both names listed after restart. Separately lose the claim's acknowledgement and reconcile it. Remove an unpublished target copy that could have held the content, verify its exit, clear every other managed surface and restart. Require `managed_complete` until the outside-copy attestation. Repeat from a cut before the claim with the surviving log. **(e) Staging.** Hold a finished file before its first claim and, separately, hold a second target before its first claim while the first target has one. Delete an item from the cut. Require neither completion state while the staging hold is needed. Try to resume after interruption with neither a durable hold nor a committed claim for the held target. Require no bytes from that cut on that target. On a one-target run, commit the first claim, then clear it on proof that the target was never written. Keep the finished staging file and restart with its cleanup blocked. Require it to stay listed and prevent `managed_complete` and `complete` until the staging exit is verified. After verified staging removal, clear the other managed surfaces and restart. Require `managed_complete` until the outside-copy attestation. Repeat from an earlier cut with the surviving history. In the never-written control, prove separately that no finished staging archive and no target copy could have been written. Use a replay cut with no portable archive containing the unit, and clear any other managed surfaces before requiring `complete` without attestation. **(f) Only with Amendment 14 in force.** Prepare the sealed success result and admit the transition durably. Then fail its target recheck and stall sealing of the resulting void while the log and the barrier's other prerequisites remain usable. An otherwise eligible deletion commits and takes effect once, and still lists every possible copy. Mutants: an archive entry written after its result failed to seal; a failed or interrupted attempt missing from the protection statement; a copy of doubtful presence counted as protection; publication read from the `current` row alone; the staging history cleared with its file; a live instance replaced on a safety archive that is verified and not published |

*Kept and shown:* one attempt record for each backup attempt and target, without content; possible writes, after the copy is gone too; in the status the failed or interrupted attempt apart from the last verified success. *For* the owner or an agent: "Do I have a backup? Where may the deleted text still be?" *Ordered:* the failed attempt (core §12.7) and the list of copies (core §12.7, "Archives and deletion"); the rest goes with the vote.

## The index: which fact each place means

| Place | Means |
| --- | --- |
| §5.2 `backup_inventory`: claimed names, possible writes; `exit_basis` | possible, now and once; gone |
| §12.6 "Surfaces"; "Completion"; the first way to `complete` | possible and not gone; gone; possible at any time |
| §12.6 Status and §14.5 Closure in projections | show the recorded and observed copy facts, with closure separate |
| §14.1 `archive_copy` | possible, now and once. A recorded state can report verification. Published requires the durable decision as well. Gone requires the copy's own exit basis |
| §14.3, archives only; §14.5 effective protection and "Protection statement" | protects now, apart from the last verified success |
| §14.5 build step 2; "Targets": claim and step 3, step 2, step 4 | possible; possible; verified; published |
| §14.5 "Discovery" | verified, for the candidates; its last sentence published |
| §14.5 "Copy policy" | published starts retention; gone ends the listing |
| §14.4 step 1, core §12.7 Over a live instance, BK-1 and C-14.4-22 | incoming file verified; fresh safety backup published |
| §14.5 target classes, core §12.7 Targets, C-14.5-12 | verification describes a write or target classification. Protection requires published and verified presence |
| §14.5 Copy policy and reconciliation, C-14.5-15/-24, C-12.6-28/-29 and BK-5 | possible until that copy is gone, including hidden provider residuals and the outside-copy warning |
| Q4-2 and C-15-8/-17; §15 `destroyed`, R-45 | possible during the pin and until each applicable exit. `destroyed` records managed exit bases |
| §18 `archive_failed`; R-22 | not published; published, then gone |
| Amendment 8 §5.4 point 3, U5 | published |
| BK-2, C-14.5-11, -14, -23, -26 | all four, each by name |
| BK-6, C-14.5-17, -25 | the last verified success, and protects now |
| C-12.6-25, -26; C-12.6-27 | possible and not gone; possible at any time |
| C-14.1-15, C-14.5-18, -19, -22, -27, C-12.6-30 | possible until gone |
| W-78 | all four, each at its own cut |
| Core §12.7, protection and warnings; §§13, 14.2, T178; Profile 0.60, "Recovery" | protects now, by the definition |
| Core §12.7, "verified before it replaces" | verified, a condition for removal; D4 asks for published besides |
| Core §12.7, deletion; T175; T177 | possible, gone, and possible at any time; published, then gone; all of these |
| Profile P-13/P-14 and core T176 | restore validation and observed provider behavior establish no publication success or proof of physical erasure by themselves |

## What the definition made unnecessary

These sentences of Amendment 14, draft 9, are out. Each followed from the definition or stood in several places.

| Sentence or group of draft 9 | Where it stood | Now |
| --- | --- | --- |
| "Preserve evidence of a past possible write across cleanup and replay …" | §5.2 | the words of F-A14I-01 with "across cleanup and replay" |
| "A committed claim authorizing a write stays possible unless …"; "An absent name after cleanup establishes no such proof" | §14.1 | Possible |
| "List every archive inventory row or durable name claim …"; "List every staged archive …"; "Keep it listed while …" | §12.6 "Surfaces", C-12.6-25 | Possible, Gone |
| "A successful replacement publication alone establishes no exit"; "Record `replaced` as a target exit only after …"; "Keep any provider-held residual listed …"; "A claim with unresolved presence prevents `managed_complete`" | §12.6 "Completion", C-12.6-26 | Gone, and the paragraph after the four facts |
| "Count a target copy that held or may have held …"; "A claim proved never to have held …" | §12.6, first way | the words of F-A14I-01 |
| "A deletion's completion check must see the hold or the claims …"; "Keep a durable staging record …"; "Retire a hold or claim only after preventing further writes …" | §14.5 build step 2 | Possible; Gone ("no further write") |
| "Keep each claimed name until …"; "Record failures of attempts separately"; "Status and recovery use …"; "and keep the claim while the copy may survive" | §14.5 "Targets" | Gone; the attempt record |
| "Record retention separately. Publication alone gives no exit basis …" | §14.5 Dated | the paragraph after the four facts |
| "Count the new copy as a publication success only after …"; "Publication succeeds when …"; "Start retention only after that point"; "Continue to account for possible copies …"; "Keep each claimed name and residual listed …"; "Distinguish verified removal from …"; "A failed or interrupted publication leaves earlier copies intact"; "Neither counts as currently verified protection" | §14.5, two paragraphs | Published, Gone |
| "Eligible deletion barriers follow §14.2's independent-decision rule" | the same | Amendment 14 alone, so that this text stands without it |
| "For the archive-only recovery and protection statements implementing core …"; the new words for "newest verified off-machine archive" | §14.5 "Protection statement", §14.3, BK-6, C-14.5-25 | Published, last sentence. The ratified words stay at these places |
| Seeded and empty targets, the cut after unlink, the residual, the missing decision | BK-2 and BK-6 | W-78 (c) and (d), once |
| "For the never-written control, use a committed claim whose write is proved never to have started …" | C-12.6-27, W-66 | W-78 (e). It would contradict F-A14I-01: a finished staging archive may stand behind such a claim |

## Limits: what is not proved

- I ran no product test and measured nothing. W-78 has not run. What I say of the code I read in the working tree, for draft 9.
- **In the code.** `backup.py` already records a claim before it writes a name and again before it moves the file, and a staging record made before the build counts for deletions while the staging is there. Four things differ. The staging record is not kept once its file is gone. A refusal before the first claim still writes two inventory rows. `deletion.py` (`_archives_written`) does not count an unpublished copy that has left as written. Results are not yet sealed (F-B33-01).
- **For Codex: the staging record in the log.** F-A14I-01 lets it survive a replay, so it needs an `archive_copy` entry. The state `staged` exists; that such an entry has no target and no claimed name is written nowhere. I added no rule.
- **Two kinds of attempt evidence.** Where the attempt record is stored is left to the builder. If it cannot be written, no target work begins.
- A scope key that is lost for good ends the recording of backups. The status then keeps showing the failed attempt.
- Once a finished staging archive existed, a deletion of its content becomes `complete` only on the owner's attestation. That holds for nearly every instance with archives enabled.
- For core §10.4.2 item 2 and the healthy-accounting envelope checks in CM-1 and T17, apply the envelope allowance after successful accounting. Use §13.1 for the accounting refusal.
- **Open, with either answer:** F-B33-01; the capture accounting bypass, startup that can wait and D-223's gated rules (Amendment 14, Limits); SC-P36R-01 and F-B29-01 (Amendment 17, not ratified); F-B11-05 (Amendment 11, not ratified).
- **Amendment 17** (draft 4, not ratified) gives the safety archive its own writer and accounting, with no ordinary `current` transition. Its text must then say what "published" means there: the verified copy, its sealed result and its decision durable in that accounting. Without 17 the ordinary rule above holds.
- **Present text.** Every old text stands once in its file and is still present with the accepted amendments applied. Amendment 13 Text S also changes C-6.2-7; Text 4 adds the bare-zh rule in §12.3 and the correction log fields in §14.1, tested by W-58. Amendment 6 also changes read and send bounds in §§10.10 and 13.2 and their evidence in T17, CM-1, C-13.2-11 and V-60. Amendment 4 adds the live-log witness in §14.4 step 2 and BK-3. U5 is part of Amendment 8's T16(a). BK-2 keeps the stalled-upload timing of Amendment 6.

**Not word for word, for Codex to check.**

| Finding | What differs, and why |
| --- | --- |
| F-A14I-01 | Would stand twice: the staging branch stands in W-78 (e), and C-12.6-27 points there. §5.2 adds "across cleanup and replay (§14.5)" |
| -02 | It stands in §14.5 as the reading of §14.4 step 1, since Amendment 17 replaces that sentence. C-14.4-22 points to it, and BK-1 has the whole check |
| -03 | T175: "Verify each older copy's removal …" ends the row with a full stop. BK-2: "Dated policy with `keep_latest` 3:" and "Dated:" stay as openings. C-14.5-25 points to BK-6, which has the whole check. §18 keeps its pointer to §14.5 |
| -04 | "After the program has recorded how every copy …" from draft 9 is shorter. "In ‘The texts’" stands in the head |
| -05 | H, V, P and G are the four words. Rows of draft 9 that say the same are joined |
| -06 | None |
| Reviews 1 to 8 | Their archive sentences are in the words above where the definition replaces them; the table before says which |

**Mine besides:** the four words and their order, "protects now", that it takes a `remote` target to be "off-machine" (as §14.5 has it today for declared folders), that an open build's hold counts as possible, the headings, the letters and the last three mutants of W-78, the shorter pointers in the C-rows.

## Where the rows of draft 9 went

| Draft 9 | Here |
| --- | --- |
| The 49 rows and the second block of Text 9 A that left with draft 10 | the same places, shorter; §14.3 and one row of the "Protection statement" need no change now |
| W-66: Archive, the archive run in Order, three mutants | W-78 |
| New places | the definition and the archive before a restore (§14.5), §18 `archive_failed`, T177's completion, BK-1, BK-2's dated stimulus, C-14.4-22 |

## Lineage

| Text | SHA-256 |
| --- | --- |
| `UPMS_D4_0_85_Amendment_14_Draft_1_2026-12-25.md` | `52a06ccc58667af40dade9d5471f816b5ec381169ec7fa936cf8d19505433fba` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_1_2026-12-25.md` | `ac60792eabcca234b32a6b4e4645dfada36594b2c387f21ee6db5e03c268a465` |
| `UPMS_D4_0_85_Amendment_14_Draft_2_2026-12-25.md` | `458301ed8ee02476a1600001f2c378a0c6aa652607d44ba9d3b473747129c001` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_2_2026-12-25.md` | `f6eae5db0908e11dd35e3121a509111fb74c51058a92c2a4a0badae97596aa37` |
| `UPMS_D4_0_85_Amendment_14_Draft_3_2026-12-25.md` | `21aa72de68b02b744d3ee30b9b8434578220e78a82b5a803fe713c2b649a6ee7` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_3_2026-12-25.md` | `b027c939eefe76b939bd9dddd5548cbc5de28b774e5649f88af10667e10dcae1` |
| `UPMS_D4_0_85_Amendment_14_Draft_4_2026-12-25.md` | `93792f38e910244ebf6fcbbb3a09f14d4c592875b40426da8e702acc3bdfe78f` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_4_2026-12-25.md` | `b74f49027b6e041a058abb43e8567d63b5ac7c73bc487886cceac8e0038f7e8e` |
| `UPMS_D4_0_85_Amendment_14_Draft_5_2026-12-25.md` | `3d5616ea6a4341fce0d22887630aa33b2b27ffe95cbae668dc7b4059aec478db` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_5_2026-12-25.md` | `c99396fcd7cb182a07a40a8d078e27d6d68183500d8dfbda77d399d7c4b58017` |
| `UPMS_D4_0_85_Amendment_14_Draft_6_2026-12-25.md` | `0ce7d062eadb8e9e36da12a758cf6b13c7fef9c93447dc101acdcb7adf06fc31` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_6_2026-12-25.md` | `788ba91190195dc4855e4519b5e9395b02198343c6282811d7621c1b310c67aa` |
| `UPMS_D4_0_85_Amendment_14_Draft_7_2026-12-25.md` | `86a11dff9721c6697866d41f0cb782ba934d2ebd2775220e9f4c78b3c39258fe` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_7_2026-12-25.md` | `ef33dfd8b830ffabd547d26f88a00d41dbc0ca62b610b8aff002487312cfaa7f` |
| `UPMS_D4_0_85_Amendment_14_Draft_8_2026-12-25.md` | `d5787e5f2bb9c61e9098563ecab796dbc4e0e35f4b7d0eb0c1474a9b2dc779b5` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_8_2026-12-25.md` | `d7b94f8ea1402c5589be652a09997eb4e0a57b51770efbf697d266ebb3d2d531` |
| `UPMS_D4_0_85_Amendment_14_Draft_9_2026-12-25.md` | `e409f039e9a3d0b23639ea3b5e00e87188b9b03b9f980974f88eff5b9c9fd621` |
| `UPMS_D4_0_85_Amendment_14_Sol_Review_9_2026-12-25.md` | `b7b16a7afbffa43b1a1a6226cdc3e7b2be1f3eedbc0a5d4a2541f209e9e1ef5c` |
| `UPMS_D4_0_85_Amendment_14_Draft_10_2026-12-25.md` (not ratified; the other part of the split) | `19a9a09a36072db4387d4a46b0bff9a515dc7098bd9d8d05f85b6a879eba4aa4` |
