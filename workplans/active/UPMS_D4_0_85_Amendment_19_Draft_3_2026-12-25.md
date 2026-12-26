# D4 0.85 · Amendment 19, draft 3: when a backup copy counts

25 December 2026 · Written by Claude (AI, Opus 5.6), the new rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future behavior.** A backup is a saved copy used to restore your memory. The existing restore safety rule remains in force. This vote sets how backup copies count for protection, upgrades, retention and deletion.

**Yes (recommended).** A saved file can pass the checks for an ordinary restore before the program has finished recording it as a success. Until then it does not count as protection or qualify as the backup for an upgrade. An upgrade chooses the backup with the newest saved state among those recorded as successful. If that file cannot pass the checks, the upgrade stops. If the program can no longer check that a backup is there, it stops counting toward current protection. The last success stays on record. An old backup is removed only after a newer one succeeded. If a removal fails, the program keeps it on the list and tries again.

First the program accounts for copies it manages. It says whether it checked removal, relied on the provider's stated storage time, or used your confirmation. A provider's time passing gives no proof of erasure. Even after that accounting, a backup that might have held the text, including an unfinished run's temporary file, means the deletion stays short of complete until you confirm that no outside copy remains.

**The price.** If your text was included in a backup build, expect to confirm even when the build never saved a successful backup. If the records of a build are lost, a possible temporary copy can also hold up the program's own accounting. While the service that unlocks your texts is out, new backups can fail and protection grows older. The code needs changes. Nothing is measured.

This vote also updates the core's backup section and two required checks: when old backups can be removed and how many remain, and how a deletion accounts for old copies.

**No or blank.** Today's rules stay. They already require confirmation about outside copies when an archive holding the text was written. This vote makes the bookkeeping for temporary files and unfinished attempts explicit.

**Not part of this vote:** what must be saved before a restore replaces newer data (Amendment 17); replies during an outage and the order of deletions (Amendment 14).

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §12.7 and two of its tests (D3). The vote also updates core 6.34 tests T175 and T177 to check these archive rules. Nothing here is needed for the vote. The base is D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (D-209 to D-212, D-214 to D-216, D-219 to D-222, D-224, D-225). The five rules of the core's amendment (D-223) are not in use yet, and nothing here uses them. No file is edited. These rules stood in Amendment 14 up to its draft 9; review 9 asked for the split and gave F-A14I-01 to -06. Review 1 of this text gave F-A19-01 to -10, review 2 F-A19-11 to -21. **The safety backup before a restore over live data is no longer here.** Its rule, its start and its tests go to Amendment 17; today's ratified words stay until then.

**"Old" and "New", or a row of a table "Small places":** the old text stands exactly once in the named file, and no accepted amendment replaces it. Where an accepted amendment holds the present words, the place names that amendment and the old text stands in its file. In a table row `\|` is the character `|`.

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§5.2, 12.6 ("Surfaces", "Completion", "Status"), 14.1 (`archive_copy`), 14.5, 18 (`archive_failed`), 24 (R-22) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | BK-2, BK-5 to BK-7, C-12.6-25 to -27, C-14.5-8, -11, -14, -16, -17, -18, -19, -23, -25, -26; the new row W-78 in §4.10 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | its §5.4 point 3 and U5 |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §12.7 (six places); §15.1, T175 and T177 |

**With Amendment 14, in either order.** No place stands in both. Without 14, an open archive entry holds a later deletion in log order, as §14.2 says today; the definition below does not change that. With 14, its rule on earlier entries governs archive entries like any other, and W-78 (f) tests it. The copy rules in force under §§12.6 and 14.5 govern in either order. "Published" asks for a sealed result, which §§6.2 and 15 already demand; 14 defers sealing for a committed deletion only.

**Scientific record: none material,** because these are rules for backup, recovery and accounting; no meaning of D1 or method of D2 changes.

**With Amendment 17, in either order.** No place stands in both. Until 17 is ratified, §14.4 step 1, core §12.7 "Over a live instance", BK-1 and C-14.4-22 keep today's words: a local archive of the live instance is written first. That archive is a copy like any other for the deletion.

**SERIOUS CHALLENGE, from reviews 9, 1 and 2, answered here:** the history of a possible staging write could be lost with the file or in a restore, and be taken for proof that no backup was written; target reconciliation could close while a staging copy is missing from the restored inventory (§§12.6, 14.5, against core §12.7). **Not answered here, open with either answer:** SC-P36R-01, the safety backup before a restore and the start that makes it (§§14.2, 14.4 step 1; F-A19-11 and -12), for Amendment 17; and **F-B33-01** (the working code keeps results of archive copies in the clear while the key store is out). The code needs a repair with either answer.

## The definition

Old (D4 §14.5, before "Archive content and cut"):
> **Archive content and cut.** `upmsd`'s archive writer

New:
> **Four facts about a copy.** They are judged separately for the staging file, for the copy under each name at each target and for each provider-held residual. Every rule on archives uses the words in this sense. Managed backup locations are staging areas and current or former backup locations whose copies UPMS is responsible for recording and clearing, including the local safety archive location. Judge an incoming source at the location it was obtained from.
> - **Possible.** It may hold the bytes of its cut, or once may have. Before a snapshot can supply bytes to a build, make its hold visible to the deletion completion check. Until the writer is fenced, that check must see continuous coverage for staging and for each target that can still receive bytes from the cut. Before a finished staging file can be written, commit its staging record to the inventory and recovery log, with its required durable decision. A durable claim makes its named copy possible. It takes over the hold's coverage only for that name. Keep coverage for staging and every other name or target the writer can still reach until its own claim takes over or the write is fenced. A provider-held residual is possible from the remote removal or the gap that requires it to be listed. Preserve evidence of every possible write after cleanup and replay, independently for staging and each target name. Clear that fact only on durable affirmative proof the write could not have occurred. Absence after cleanup supplies no such proof.
>
>   Use a verified restore source and its cut as evidence of an archive write even when its copy record is absent. List a source at a managed location until it has an exit basis. Include a source outside those locations in the outside-copy condition. On recovery or restore, merge proved copy history from the cut and surviving log. Where a gap could hide a staging or target write covering the unit, withhold the no-archive route to complete. For a history gap, keep a separate unresolved managed-copy entry for any staging location where a copy may still exist. Clear it only on recorded evidence of the applicable managed exit. Target reconciliation and `--none` do not clear it. Clearing it does not clear possible-write history. List any staging copy that may still exist in a managed location until its own exit is established. Reconciliation of targets or attestation that no target was used does not establish that staging never wrote a file.
> - **Verified.** Verification records which file passed which checks. For a target copy, bind the step 2 checks to the archive identity and written bytes. After a move, prove those bytes reached the final name, or verify the final file again. For an incoming restore file, use Discovery's full validation. A past check establishes that the checked bytes passed then. After restart, replay or restore, or when presence is missing or uncertain, re-establish the identity and presence of the file before relying on that observation. A name listing alone does not establish that it holds the verified file.
> - **Published.** Publication succeeds when the verified final copy's current transition, its bound sealed result and its authenticated commit decision are all durable as required by §14.2. A void, a disposition or a current row alone does not establish success. The latest proved publication is the target's last verified success. Keep proved publication as a past success after removal and through replay. If a restored cut lacks its result, credit past success only on surviving evidence that establishes that result was sealed and durable with that transition and decision. Otherwise show publication as unproved. A past success **protects now** only while the same file's presence is verified. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.
> - **Gone.** A copy is gone from managed accounting when no further write can reach it under its hold or claim and evidence of its applicable exit has been durably recorded for replay. For each managed name, including the source of a move, record verified removal, durable proof no write occurred, or the owner's attestation of destruction where the name is unreachable under §12.6. A successor's publication, an inventory label or a failed check alone gives no exit. Before or with a remote name's exit, record any residual that could remain, including after a move or an attested exit. Close a residual only after its applicable stated retention has passed, or on the owner's attestation when retention is unknown. Apply the reconciliation time rule below to residuals found by reconciliation. An owner attestation about one copy does not answer for outside copies. An exit does not erase evidence of a past possible write. Recheck exits if restore may have reintroduced a managed copy.
>
> **Archive content and cut.** `upmsd`'s archive writer

## The rules that use it

Old (D4 §14.5, "Copy policy and inventory", Single and Dated):
> - **Single:** after the new archive is recorded `current`, the previous one is deleted, so one copy remains; for a moment there are two.
> - **Dated:** after the new archive is recorded `current`, the oldest copies beyond `keep_latest` are deleted.

New:
> - After successful publication, apply the target's policy to all its published names: retain only the newest one for Single or the newest `keep_latest` for Dated once retention succeeds. Keep failed or interrupted removals pending until reconciled, including after a later publication, and record each exit independently under ‘Gone’.

Old (D4 §14.5, "Copy policy and inventory"):
> A replaced or removed copy on a remote target becomes `provider_held` until the target's retention statement says it has passed, and then becomes `expired_by_provider_policy`; with retention `unknown`, it stays `provider_held` until the owner attests otherwise.

New:
> Exits and provider-held residuals follow ‘Gone’ above.
>
> **When a result cannot be sealed.** Prepare a sealed result for the bound transition before its operation entry. A failure before append leaves no operation entry or inventory transition. If a later fault leaves an ordinary entry open, keep its binding and last recorded state. On the next run, settle it under §14.2 before touching the affected target, rechecking target facts needed for that transition. A restore-held entry still follows §§14.4 and 14.6.
>
> **After an interruption.** Before unlink, durably bind the retention attempt to the predecessor name, archive identity and successor publication. If interrupted, reconcile the pending removal and any residual before giving exit credit. If retention is interrupted after unlink, the publication success stays and the interrupted retention is reported. Where a recorded copy's presence is in doubt, show its last recorded state and its observed state, missing or unconfirmed.

Old (D4 §14.5, "Protection statement", its last sentence):
> counted within the L0 budget (§11.1).

New:
> counted within the L0 budget (§11.1).
>
> **Attempt record.** Before an eligible run starts its build or target work, durably record the content-free attempt ID, each intended target and the start time, independently of the transition result and key access. If admission cannot be recorded, refuse before any build or target work, and preserve prior status. Use the admission record to identify each intended target. Record each target's outcome separately. A build failure before target work applies to the intended targets without changing any copy. For an admitted attempt, durably record a typed build or target failure before reporting the attempt as failed. If the failure record cannot be made, show the admitted attempt as interrupted until reconciled. An attempt left open by a crash is shown as interrupted with cause unknown until reconciled. Show the latest attempt separately from the last verified success and current protection.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §5.2 | `target?`, `name?`, `location`, | `target?`, `name?`, each claimed name, with its own possible-write history, recorded state and exit evidence (§14.5), `location`, |
| D4 §5.2 | `attested`), `rotation_due` \| | `attested`), `rotation_due`. Preserve possible writes at staging and at each target independently, across cleanup and replay (§14.5). \| |
| D4 §12.6, "Surfaces" | **archive copies**: every `backup_inventory` | **archive copies**: every copy that may hold the unit and is possible and not gone (§14.5), staged or at a target, published or not. The unit may be in every `backup_inventory` |
| D4 §12.6, "Surfaces" | , with its state and how it leaves (§14.5). A later archive holds neither | . Each is shown with its recorded and observed states and how it leaves (§14.5). A later archive holds neither |
| D4 §12.6, "Surfaces" | the open **unresolved-copy entries** of restores after which the unit existed | the open **target-history entries** of restores after which the unit existed, and every open **unresolved managed-copy entry** that may cover it (§14.5) |
| D4 §12.6, "Status" | the open unresolved-copy entries, the attestations | the open target-history and unresolved managed-copy entries, the attestations |
| D4 §12.6, "Completion" | and no unresolved-copy entry it depends on is open. | and no target-history entry or unresolved managed-copy entry it depends on is open. An archive copy has an exit basis only when it is gone (§14.5). |
| D4 §12.6, "Completion", the second way | that no copy made outside UPMS's targets remains. | that no copy made outside UPMS's managed backup locations remains. |
| D4 §12.6, the standing line | copies of archives made outside UPMS's targets may still hold it | copies of archives made outside UPMS's managed backup locations may still hold it |
| D4 §12.6, "Completion", the first way | - no archive was written while the content existed; | - No archive that held or may have held the content was written. Include a finished staging archive and a possible target copy, whether or not either was published or still exists. Exclude a hold or claim only on affirmative evidence that it could not have supplied or received such an archive. Absence after cleanup proves no such thing. |
| D4 §14.1 | until evidence establishes a stronger value \| | until evidence establishes a stronger value. A staging entry binds the instance, archive identity, staging identity or location, covered cut, time and transition. It has no target identity or claimed target name. Closure may be unknown until established. Replay uses the same identity for possible write, staging exit and proof that no write could have occurred. Keep that history for as long as it can affect deletion completion. \| |
| D4 §14.1 | \| `archive_copy` \| Archive identity, target identity, name, cut, | \| `archive_copy` \| Archive identity, target identity, name, each claimed name, with its own possible-write history, recorded state and exit evidence (§14.5), cut, |
| D4 §14.5, effective protection | the replica counts only while it is synchronized, and an archive target only after its first verified archive. | the replica counts only while it is synchronized, and an archive target only while it has a copy that protects now. |
| D4 §14.5, "Archive content and cut", step 2 | A deletion during the build therefore lists this archive among its copies (§12.6). | The hold, the staging record and the claims follow ‘Possible’ above. After an interruption or expiry do not use the staged cut for a target whose hold or committed claim cannot be proved. A deletion during the build therefore lists this archive among its copies (§12.6). |
| D4 §14.5, "Staging" | fails with `archive_failed{disk_reserve}` and no record changes. | fails with `archive_failed{disk_reserve}` before any target claim. |
| D4 §14.5, "Targets", before step 1 | The publication protocol for each target: | Before a write or move, commit a claim in the inventory and log for the destination name, archive identity, target and cut. Require the claim's sealed result and durable commit decision before the write or move. A refusal proved to precede any authenticated claim entry has no copy transition. Reconcile an uncertain or open entry under §14.2. The publication protocol for each target: |
| D4 §14.5, "Targets", step 3 | On a target that cannot move, the upload goes straight to `⟨name⟩`, and a copy that fails verification is deleted, never recorded as current. | On a target that cannot move, claim the final name before direct upload. If verification fails, attempt verified removal; the copy is never recorded as current. |
| D4 §14.5, "Targets", step 4 | Record it as `verified` and `current` in the inventory, durably, before any earlier copy is touched. | Publish it: record the verified `current` transition with its sealed result and decision, durably. Only then begin retention. |
| D4 §14.5, "Discovery" | Once a first archive has been recorded on a target, a crash at any point of publication leaves at least one complete, recorded archive there. | A verified candidate is enough here, published or not. Once a target has a published archive, an interrupted later publication leaves that predecessor intact. |
| D4 §14.5, "Copy policy and inventory" | Every write, verification, replacement, removal and failure is an `archive_copy` log entry (§14.1) and a `backup_inventory` row (§5.2). | Each copy transition is an `archive_copy` log entry (§14.1) and a `backup_inventory` row (§5.2). An attempt that fails without a copy transition stands in the attempt record below. |
| D4 §14.5, shutdown | shutdown continues and the attempt is recorded as failed. | shutdown continues. The attempt record shows the attempt as failed, or as interrupted if its failure could no longer be recorded. |
| D4 §14.5, "Protection statement" | compute it from the backup configuration and the inventory, as | compute it from the backup configuration, the inventory and the attempt record, as |
| D4 §14.5, "Unresolved-copy entry" | **Unresolved-copy entry.** Every restore from an archive writes one | **Target-history entry** (the `unresolved_copy` row; other sections and the core call it the unresolved-copy entry). Every restore from an archive writes one |
| D4 §14.5, "Test restore" | and writes no unresolved-copy entry. | and writes no target-history entry. |
| D4 §18 | An archive could not be built, written or verified (`disk_reserve`, `incomplete`, `target_unavailable`, `verification_failed`); earlier copies are kept and nothing incomplete is published (§14.5) | An archive attempt failed before successful publication, for example because of `disk_reserve`, `incomplete`, `target_unavailable` or `verification_failed`. Keep earlier copies and publish nothing incomplete. Report a later retention failure separately, without withdrawing the publication success. Report the failure for the unsuccessful target or for the build. Keep successes of other targets. Apply §§13.1 and 14.2 where those reply rules govern. (§14.5) |
| D4 §24, R-22 | Under the single policy, a target briefly holds two archives: the new one is published under its own name and recorded `current` before the old one is deleted. | Under the single-copy policy, with retention usable, the target can hold both files. Remove the old file only after successful publication of the new archive. Record the target exit only after verifying removal. Track any provider-held residual under its own exit rule. |
| D4 §24, R-22, the reason | a failed or interrupted backup leaves earlier copies intact (F-D442-04) | Interrupted or failed publication leaves predecessors intact. A failure after publication is a retention failure. (F-D442-04) |
| Amendment 8, §5.4, point 3 | Of the verified archives (§14.5) it takes the one with the newest cut; of two with the same cut, the one with the greater identity. | Of the published archives (§14.5) it takes the one with the newest cut; of two with the same cut, the one with the greater identity. |
| Amendment 8, U5 | Confirm in a fresh run and require success. | Confirm in a fresh run and require success. With an older successfully published archive and a newer verified file without a durable publication decision, require selection of the older archive and run its checks. |
| Core §12.7, "Copy policy" | A backup that fails or is interrupted leaves the earlier copies intact. | A publication that fails or is interrupted leaves earlier copies intact. Report retention separately. |
| Core §12.7, "Protection statement" | derived from the enabled methods and their last verified success: | derived from the enabled methods and currently verified protection, with the last successful publication shown separately: |
| Core §12.7, "Archives and deletion" | - a single copy, by its next verified replacement; | - a single copy, by verified removal after its successor is published, with provider-held residuals accounted for separately; |
| Core §12.7, unresolved copies | or attests that there were none. | or attests that there were none. D4 §14.5 also accounts for staging and for gaps in its history. |
| Core §12.7, `complete` | either no archive was written while the content existed, or the tenant owner attests that no copy made outside UPMS's targets remains. | either the service establishes under D4 §12.6 that no archive holding or possibly holding the content was written, or the tenant owner attests that no archive copy made outside the managed locations remains. |
| Core §12.7, the standing line | copies of archives made outside UPMS's targets may still hold it | copies of archives made outside UPMS's managed backup locations may still hold it |
| Core §15.1, T175 | after five archives exactly the latest three remain, and each older copy is removed only after its successor is verified | With retention usable, exactly the latest three remain after five successful publications. Verify each older copy's removal after its successor's successful publication. A failed or interrupted removal stays pending, after a later publication too, and each copy leaves by its own recorded exit. |
| Core §15.1, T177 | The deletion trigger's verified replacement removes the single copy. | The deletion trigger writes a replacement of the single copy. Under the single-copy policy, with retention usable, the target can hold both files. Remove the old file only after successful publication of the new archive. Record the target exit only after verifying removal. Track any provider-held residual under its own exit rule. A failed or interrupted removal stays pending, after a later publication too, and each copy leaves by its own recorded exit. |
| Core §15.1, T177 | It becomes `complete` only on the owner's attestation that no outside copy remains, or when no archive was written while the content existed. | It becomes `complete` only on the owner's attestation that no outside copy remains, or when the service establishes under D4 §12.6 that no archive holding or possibly holding the content was written. |
| Evidence, BK-2 | At the reserve: `archive_failed{disk_reserve}`, with no record changed. | At the reserve: `archive_failed{disk_reserve}`, before any target claim, and the status shows the failed attempt with its cause. Sealing faults and further cuts are in W-78. |
| Evidence, BK-2, dated stimulus | Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. | Dated policy with `keep_latest` 3: On an empty target with retention usable, publish five archives and verify that only the latest three remain under their target names. On a separate run from the same starting state, fail verification of the fifth attempt and require the previous three published copies to remain. |
| Evidence, BK-2, dated outcome | Dated: exactly the latest three remain, and a failed fifth leaves the previous three. | Dated: in the first run exactly the latest three remain; in the second the previous three published copies remain. |
| Evidence, BK-2, seeded targets | On the seeded targets: after every crash, at least one complete archive is recorded `current` and restorable, and discovery offers the newest valid one with its cut. | On the seeded targets: Before the new publication succeeds the predecessor is still present, restorable and accounted for. Fail A's removal after publishing B, then publish C and repair retention. Require A and B to leave by their own recorded exits and C to remain. Report each applicable provider residual separately. After every crash, discovery offers the newest valid archive with its cut. |
| Evidence, BK-2, first publication | the status shows no verified archive, | the status shows no published archive, |
| Evidence, BK-2, the old copy | The old copy is deleted only after the new one's `current` record is durable. | The old copy is removed only after the new one is published. On the target that cannot move, a failed verification whose removal cannot be verified gives no publication and keeps the copy listed. |
| Evidence, BK-2, the mutant | Replacing the old archive's name before the new one is recorded | Replacing the old archive's name before the new one is published |
| Evidence, BK-5, the single copy | The single copy leaves `replaced`. | The predecessor gets target exit `replaced` after verified removal. A provider-held residual stays listed until its own exit basis applies. On a remote move and on a separate unreachable-name attestation, check the name and residual exits independently. In a proved never-written claim require no residual for that claim. |
| Evidence, BK-5 (f) | The failed removal writes an `archive_copy` entry with closure `unknown`, | Keep logging, result sealing and decision durability usable for this run. The failed removal changes the copy's recorded state, so it writes an `archive_copy` entry, with closure `unknown`, |
| Evidence, BK-6 | Each statement matches its core §12.7 row; | Each statement matches its core §12.7 row; the latest attempt is shown separately from the last verified success and current protection; |
| Evidence, BK-6 | and the statement returns to `replica` only after synchronization completes | and the statement returns to `replica` only after synchronization completes. With one successfully published off-machine archive and no replica, make that archive unreachable without starting another publication. Require the last success to stay on record, the observed presence to be unconfirmed and current protection to stop counting that archive. Repeat with verified absence. The copy's deletion listing still follows its own exit rule |
| Evidence, BK-7 | abandoned at 120 s and recorded failed, | abandoned at 120 s and shown as failed, or as interrupted if its failure could no longer be recorded, |
| Evidence, C-12.6-25 | Archive copies listed per deletion with their states and exit bases \| BK-5 \| | Every archive copy that is possible and not gone (§14.5) listed per deletion with its states and exit basis. While a covering hold or staged copy remains unresolved, require neither completion state. \| BK-5, W-78 \| |
| Evidence, C-12.6-26 | and no dependent unresolved-copy entry is open \| BK-5 \| | and no dependent target-history entry or unresolved managed-copy entry is open. While a covering hold or staged copy remains unresolved, require neither completion state. \| BK-5, W-78 \| |
| Evidence, C-12.6-27 | `complete` only without any archive written while the content existed, or after `attest-no-outside-copies` \| BK-5 \| | `complete` only without any archive that held or may have held the content, by the first way of §12.6, or after `attest-no-outside-copies`; the staging branch is W-78 (e) \| BK-5, W-78 \| |
| Evidence, C-14.5-8 | Staging beyond the disk reserve fails `archive_failed{disk_reserve}`; no record changes \| | Staging beyond the disk reserve fails `archive_failed{disk_reserve}` before any target claim \| |
| Evidence, C-14.5-11 | ; on a target that cannot move, direct upload with a failed copy deleted | ; on a target that cannot move, direct upload to a claimed name, with verified removal of a failed copy attempted |
| Evidence, C-14.5-14 | every step an `archive_copy` entry and inventory row \| BK-2 \| | every copy transition an `archive_copy` entry and inventory row. A refused admission leaves no attempt entry, build, target work, claim or invented outcome. An admitted failure or interruption appears under its typed state. At disk reserve, require no staging file and no target claim, allowing a staging record already made. \| BK-2, W-78 \| |
| Evidence, C-14.5-16 | shutdown bound, deletion trigger, manual run \| BK-7, BK-5 \| | shutdown bound with its attempt shown as failed or interrupted, deletion trigger, manual run \| BK-7, BK-5, W-78 \| |
| Evidence, C-14.5-17 | including the L0 line within budget \| BK-6 \| | including the L0 line within budget; the latest attempt apart from the last verified success and current protection \| BK-6, W-78 \| |
| Evidence, C-14.5-18 | Unresolved-copy entry per archive restore, closed only by reconciliation of every target used or `--none`; | Target-history entry per archive restore, closed only by reconciliation of every target used or `--none`, neither of which clears an unresolved managed-copy entry (W-78); |
| Evidence, C-14.5-19 | nothing incomplete is published \| BK-1 \| | nothing incomplete is published. Check continuous coverage for staging and each destination. For a move require a distinct claim before each name is used and a separate exit for each name. \| BK-1, W-78 \| |
| Evidence, C-14.5-23 | verify, move to a new name, record `current` before deleting earlier copies; discovery validates fully \| BK-2 \| | claim, verify, move to a new name, publish before removing earlier copies; discovery validates fully. Check continuous coverage for staging and each destination. For a move require a distinct claim before each name is used and a separate exit for each name. \| BK-2, W-78 \| |
| Evidence, C-14.5-25 | Configured methods and effective protection are distinguished \| BK-6 \| | Configured methods and effective protection are distinguished, and the last success from what protects now \| BK-6, W-78 \| |
| Evidence, C-14.5-26 | the crash guarantee holds once a first archive is recorded | the crash guarantee holds once a first archive is published |

Evidence §4.10 adds:

> | W-78 | §§5.2, 12.6, 14.1, 14.5, 18; BK-2, BK-5, BK-6, C-12.6-25 to -27, C-14.5-8, -14, -16 to -19, -23, -25 | The four facts about an archive copy, each at its own cut | Use the real writer, on an empty and on a seeded target. **(a) Sealing.** Inject the seal fault separately at the first copy claim of a run, at `current` after the ordinary verification, and at the record of a removal. After a failed first claim verify no target write. At a missing scope key require `payload_unavailable{reason:key}`, and at an outage `payload_unavailable{reason:kms}`. After repair exercise both completed transition and safe cleanup. **(b) Attempts.** Refuse at the staging reserve and inspect the durable typed failure. Separately fail attempt admission. A refused admission leaves no attempt entry, build, target work, claim or invented outcome. An admitted failure or interruption appears under its typed state. At disk reserve, require no staging file and no target claim, allowing a staging record already made. In one run publish to one target and fail at another, and require the first success to stay. Separately kill before the failure is recorded, and require the attempt shown as interrupted. **(c) Publication.** Separately stop after the canonical `current` transition and before its required decision. Before reconciliation, require no new publication success or protection credit and require that no attempt to remove the predecessor has started. On a seeded target require the predecessor still present and accounted for. Then reconcile and check success only when the decision is durable. An interrupted publication on the empty target gives no verified protection. On the seeded target the verified predecessor survives until publication succeeds. Replay a cut from before current with and without proof of publication. Repeat with the final file unreachable. Check historical success and current protection separately. **(d) Retention and claims.** Cut the separate retention attempt after unlink and before the removal record. Require the new publication to remain the last verified success, and the old target copy and any provider-held residual to stay listed until each is gone. Kill separately after the claim's entry, at a partial write, and after the move but before `current`. Restart, make the target unavailable, delete an item from the cut and require its possible archive copy to remain listed, with no `managed_complete`. On a remote move and on a separate unreachable-name attestation, check the name and residual exits independently. In a proved never-written claim require no residual for that claim. Interrupt a move at a cut where both names may survive, and require both names listed after restart. After restart remove just one move name and require the other to remain listed until its own recorded exit. Cut again between verified absence and the durable exit record. Require neither completion state while that exit or an applicable residual is unrecorded. On a lost claim acknowledgement, prove presence or absence before retry, require no duplicate claim or write for the present case, and verify that the surviving claim still covers its name after restart. Remove an unpublished target copy that could have held the content, verify its exit, clear every other managed surface and restart. Require `managed_complete` until the outside-copy attestation. Repeat from a cut before the claim with the surviving log through verified exit. **(e) Staging.** Stop before the staging entry has its required durable decision. Require that no finished staging archive can be written. Replay the pre-write cut and check the same condition. Hold a finished file before its first claim and, separately, hold a second target before its first claim while the first target has one. Delete an item from the cut. Require neither completion state while the staging hold is needed. Try to resume after interruption with neither a durable hold nor a committed claim for the held target. Require no bytes from that cut on that target. On a one-target run, commit the first claim, then clear it on proof that the target was never written. Keep the finished staging file and restart with its cleanup blocked. Require it to stay listed and prevent `managed_complete` and `complete` until the staging exit is verified. After verified staging removal, clear the other managed surfaces and restart. Require `managed_complete` until the outside-copy attestation. Repeat from an earlier cut with the surviving history. In the never-written control, prove separately that no finished staging archive and no target copy could have been written. Use a replay cut with no portable archive containing the unit, and clear any other managed surfaces before requiring `complete` without attestation. Restore with the source's own copy record absent and require the source to count. Separately lose the staging history after the cut, with no target used afterwards. Reconcile the target list. With all managed exits established, require managed_complete until the outside-copy attestation. **For (d) and (e):** Identify the tested copy or gap independently of the restore source. With all other managed exits established, first leave its managed staging exit unproved and require neither completion state after target reconciliation or `--none`. Then establish the exit and verify that this copy or gap still defeats the no-archive route. Use a recovery cut that does not independently make the unit an outside-copy case, or assert the surviving history of the tested copy separately. In the never-written run record a staging possibility, prove no staging or target write occurred, and verify that the proof clears it after replay. **(f) Joint replay. Only with Amendment 14 in force.** Use an archive transition with an independently identified possible copy covering the deletion target. Prepare the sealed success result and admit the transition durably. Then fail its target recheck and stall sealing of the resulting void while the log and the barrier's other prerequisites remain usable. An otherwise eligible deletion commits and takes effect once, and still lists every possible copy. After the barrier decision is durable and before the archive entry is decided, save separate copies. Repair the dependency and restart one. Restore the other from before both operations with the surviving log. In both runs require the restriction and one total barrier effect. In the restore run check before serving that the archive entry remains restore-held and its possible copies remain listed until their own exits. After the barrier and live purge require neither completion state while that copy has no exit. **(g) The reply.** For the manual run with reply accounting usable, at each cut assert the archive refusal and the exact presence or omission of the pending pair under the §14.2 rules in force. Run that reply check both without and with Amendment 14. **In every run,** after restart check the actual bytes, name claims, durable attempt, current protection and deletion copy listing. Mutants: an archive entry written after its result failed to seal; a failed or interrupted attempt missing from the protection statement; a copy of doubtful presence counted as protection; publication read from the `current` row alone; the staging history cleared with its file; an exit credited before it is recorded; a claim on one name that ends the coverage of another; a failed removal forgotten after the next publication |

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
| §14.4 step 1, core §12.7 Over a live instance, BK-1 and C-14.4-22 | incoming file verified; the local archive of the live instance as today's words have it (Amendment 17) |
| §14.5 target classes, core §12.7 Targets, C-14.5-12 | verification describes a write or target classification. Protection requires published and verified presence |
| §14.5 Copy policy and reconciliation, C-14.5-15/-24, C-12.6-28/-29 and BK-5 | possible until that copy is gone, including hidden provider residuals and the outside-copy warning |
| Q4-2 and C-15-8/-17; §15 `destroyed`, R-45 | possible during the pin and until each applicable exit. `destroyed` records managed exit bases |
| §18 `archive_failed`; R-22 | not published; published, then gone |
| Amendment 8 §5.4 point 3, U5 | published |
| BK-2, C-14.5-11, -14, -23, -26 | all four, each by name |
| BK-6, C-14.5-17, -25 | the last verified success, and protects now |
| §14.5 "Target-history entry", C-14.5-18; the unresolved managed-copy entry | targets that a restored inventory may not know; a staging copy that may still exist after a history gap |
| C-12.6-25, -26; C-12.6-27 | possible and not gone; possible at any time |
| C-14.1-15, C-14.5-19, -22, -27, C-12.6-30 | possible until gone |
| W-78 | all four, each at its own cut |
| Core §12.7, protection and warnings; §§13, 14.2, T178; Profile 0.60, "Recovery" | protects now, by the definition |
| Core §12.7, "verified before it replaces" | verified, a condition for removal; D4 asks for published besides |
| Core §12.7, deletion; T175; T177 | published, then gone, and possible at any time; published, then gone; all of these |
| Core §13, "the protection statement shows the last verified archive" | the last verified success |
| Core §12.4, "rotated or been verifiably purged" | gone, by the more specific rule of core §12.7 |
| Profile P-13/P-14 and core T176 | restore validation and observed provider behavior establish no publication success or proof of physical erasure by themselves |

## What the definition made unnecessary

| Out | Where it stood | Now |
| --- | --- | --- |
| The long lists of draft 9 of Amendment 14 on listing, exits and publication | §§5.2, 12.6, 14.1, 14.5, C-12.6-25 to -27 | draft 1 of this text names them one by one; the four words cover them |
| Draft 1's own sentences for staging and hold, "Verified", the first three of "Published", and "Gone" | §14.5, the definition | replaced by F-A19-01 to -04 |
| "Before a finished staging archive can exist …", "Keep that history …", "Clear it only …", the handover and release of the hold | §14.5 build step 2 (F-A14I-01) | "Possible" says each |
| "Replay keeps every possible write …"; "Recovery must retain the possible staging write …" | §14.1 (F-A14I-01) | the staging entry of F-A19-01, which has no target; "Possible" |
| The paragraph "An inventory or log state alone proves neither …" to "Retention is a later attempt" | §14.5, after the four facts (F-A14I-03) | "A void, a disposition or a current row alone …", "A successor's publication, an inventory label or a failed check alone …"; core §12.7 itself now says the rest |
| Verified removal as the only exit of a name; the paragraph on a remote exit | §14.5 "Gone", "Copy policy and inventory" (draft 2) | F-A19-14, once in "Gone" |
| The separate rules for Single and Dated | §14.5 | one rule for all published names (F-A19-16) |
| "without a copy transition" at the disk reserve | §14.5 "Staging", BK-2, C-14.5-8 | "before any target claim": the staging entry can now stand before the reserve is hit |

## The checks of draft 9, row by row

I compared every sentence of the evidence rows, the core and Amendment 8 rows and W-66 of Amendment 14, draft 9, with Amendment 14, draft 11, and this draft. A check that only moved or was shortened is not listed. These were in neither text after draft 1. The places are those of draft 3:

| Check in draft 9 | Keep or drop | Why, and where |
| --- | --- | --- |
| After a move, each of two names stays listed until its own exit | keep | F-A19-04; W-78 (d) |
| The removed old copy stays listed until its removal is durably recorded | keep | F-A19-04; "Gone", W-78 (d) |
| Restart, and restore from before both operations, with an open archive entry behind a deletion | keep | F-A19-07; W-78 (f) |
| An interrupted publication on an empty target gives no verified protection | keep | W-78 (c), draft 9's words |
| On a seeded target the verified predecessor survives until publication succeeds | keep | W-78 (c), draft 9's words |
| After restart the actual bytes, claims, attempt, current protection and deletion listing are checked | keep | W-78, "In every run" |
| The reply fields before and after the append, for an archive run | keep | W-78 (g), without and with Amendment 14 (F-A19-17) |
| The replay of an unpublished copy runs through its verified exit | keep | W-78 (d) |
| The status shows the cause of a failure at the disk reserve | keep | BK-2 |
| The never-written control with a cleared target claim only | drop | It contradicts F-A14I-01; review 1 confirms this. W-78 (e) proves both places |
| "Prove no other archive was written while the content existed", in that control | drop | It asks for the write time. W-78 (e) asks for no source archive that holds the unit (F-A19-06) |
| No copy transition at the disk reserve | drop | It would contradict the staging entry of F-A19-01. "Before any target claim" stays checked |

## Limits: what is not proved

- I ran no product test and measured nothing. W-78 has not run. What I say of the code I read in the working tree, for draft 9 of Amendment 14.
- **In the code.** `backup.py` already records a claim before it writes a name and again before it moves the file, and a staging record made before the build counts for deletions while the staging is there. The staging row is dropped after cleanup. A refusal before the first claim still writes two inventory rows. `deletion.py` (`_archives_written`) does not generally credit an unpublished copy that has left; it already recognizes a restore source. Results are not yet sealed (F-B33-01). The new contract requires implementation and evidence. These existing gaps remain open.
- **The split.** The existing restore safety rule remains in force. This vote sets how backup copies count for protection, upgrades, retention and deletion.
- The storage layout of the staging and attempt records, and of the unresolved managed-copy entry, is left to the builder.
- A scope key that is lost for good ends the recording of backups. The status then keeps showing the failed attempt.
- The existing warning rules name a failed last attempt in core §12.7 and T178. An interruption is shown separately.
- **Inherited** (F-A19-20): core §12.4's rotation shorthand needs core §12.7. Amendment 14 carries the replica disable and the replies in BK-6 and C-14.5-2.
- Once a finished staging file could have held a text, its deletion becomes `complete` only on the owner's attestation. How often that happens is not measured.
- For core §10.4.2 item 2 and the healthy-accounting envelope checks in CM-1 and T17, apply the envelope allowance after successful accounting. Use §13.1 for the accounting refusal.
- **Open, with either answer:** SC-P36R-01 and F-B29-01 (Amendment 17, not ratified); F-B33-01; the capture accounting bypass, startup that can wait and D-223's gated rules (Amendment 14, Limits); F-B11-05 with the restored replacement gaps (Amendment 11, not ratified).
- **Read whole for contradictions:** §§12.6, 14.1, 14.4 and 14.5 and core §12.7, with this text applied. "Unresolved-copy entry" stays in §§5.2 and 14.4, BK-1, BK-5 and the core as the other name of the target-history entry; §14.5 says so. "Written first" in §14.4 step 1 stays weaker than "published". That is today's rule and not part of this vote.
- **Present text.** Every old text stands once in its file and is still present with the accepted amendments applied. Amendment 13 Text S also changes C-6.2-7; Text 4 adds the bare-zh rule in §12.3 and the correction log fields in §14.1, tested by W-58. Amendment 6 also changes read and send bounds in §§10.10 and 13.2 and their evidence in T17, CM-1, C-13.2-11 and V-60. Amendment 4 adds the live-log witness in §14.4 step 2 and BK-3. U5 is part of Amendment 8's T16(a). BK-2 keeps the stalled-upload timing of Amendment 6.

**Not word for word, for Codex to check.**

| Finding | What differs, and why |
| --- | --- |
| F-A19-01 to -04 | As draft 2 had them, where review 2 did not replace them. "Possible" has a second paragraph for -02. "Protects now" is set in bold |
| -05 | Out, to Amendment 17 |
| -06 | The new words of core §12.7 "Over a live instance" are out, to Amendment 17. The last sentence for T177 begins as the row does. Mine besides: the standing line of core §12.7 gets the words of D4 §12.6, or the two would disagree |
| -09 | Replaced by -19 where that speaks of the same thing. Two sentences stand shorter in "No or blank" and "The price" |
| -11, -12 | Out, to Amendment 17. The words "next ordinary run" of draft 2 went with them |
| -13 | None |
| -14 | The remote-exit paragraph had taken the place of a ratified sentence, so a pointer to "Gone" stands there |
| -15 | The addition to W-78 (d) and (e) stands once, for both: it would stand twice. "Call it the target-history entry" is done in §§12.6 and 14.5 and C-14.5-18, and mine besides in C-12.6-26, which has the same condition as §12.6; there and in §12.6 the unresolved managed-copy entry is named too, or it would block nothing |
| -16 | BK-2: the last sentence on discovery is the rest of the ratified one. T175 and T177, "apply the revised retention rule": the sentence is mine, since the review gives none |
| -17 | "in (d)" is left out, since the sentence stands in (d). The order branch is (f), the reply check (g), so that only (f) depends on Amendment 14. Draft 2's sentence on the two fields is out |
| -18 | "Before an eligible run …" stays as the first sentence. Mine besides: one run with two targets in W-78 (b) |
| -19 | The four sentences on a restore, and that on the safety copy in "No or blank", go to Amendment 17; so does "A restore with an unverified history cannot undo a completed upgrade", which D-219 has already |
| -20 | None |
| -21 | Its sentence for this vote stands on the page and in Limits |
| F-A14I-01 to -04 | Superseded where the table "What the definition made unnecessary" says so. -02 is out, to Amendment 17. On the page the sentence on the two checks (-04) is shorter and names the core's backup section, since -06 changes it; that on interrupted cleanup is replaced by the two on removal |

**Mine besides:** the four words and their order, "protects now", that it takes a `remote` target to be "off-machine" (as §14.5 has it today for declared folders), the headings, the letters and the last five mutants of W-78, the two sentences on removal on the page, the shorter pointers in the C-rows.

## Change map: draft 2 to draft 3

| Finding | Where |
| --- | --- |
| The split (F-A19-21) | Out: §14.4 step 1, the safety archive in §14.5, Amendment 8 §14.2 and U4, core §12.7 "Over a live instance", BK-1, C-14.4-22, two mutants. Changed: "For you", the head, the index, Limits |
| F-A19-13 | §§5.2, 14.1, 14.5 "Possible"; C-14.5-19, -23 |
| -14 | §14.5 "Gone", "Copy policy and inventory"; BK-5, W-78 (d) |
| -15 | §14.5, the four facts, "Possible", "Target-history entry", "Test restore"; §12.6; C-12.6-26, C-14.5-18; W-78 (d) and (e) |
| -16 | §14.5 "Copy policy and inventory"; R-22; T175, T177; BK-2 |
| -17 | W-78 (d), (f), (g) |
| -18 | §14.5 "Attempt record"; §18; C-14.5-14; W-78 (b) |
| -19 | "For you" |
| -20 | Limits |
| -11, -12 | Amendment 17 |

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
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` (passed its review, not yet ratified) | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` |
| `UPMS_D4_0_85_Amendment_19_Draft_1_2026-12-25.md` | `a98876db968275dbd449e14fcf501d75ab1a5a8545466b4ee2ce6eceab3ef0cc` |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_1_2026-12-25.md` | `673b11f4c6834abfd18865c7e75c11e1d70693cd636811df0465610a689f40c9` |
| `UPMS_D4_0_85_Amendment_19_Draft_2_2026-12-25.md` | `4176257307c593d8ef5f3cdf1670dcd475d4b60581747792fbedfd13072918a0` |
| `UPMS_D4_0_85_Amendment_19_Sol_Review_2_2026-12-25.md` | `cddba12ee79b1d5751e69482b387eafa19e2ba7d3d722b3cfa7f4feea686edfa` |
| `UPMS_D4_0_85_Amendment_14_Draft_10_2026-12-25.md` (the other part of the split) | `19a9a09a36072db4387d4a46b0bff9a515dc7098bd9d8d05f85b6a879eba4aa4` |
