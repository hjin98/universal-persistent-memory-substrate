# D4 0.85 · Amendment 19, draft 8: which backup counts, and when an older one may go

25 December 2026 · Written by Claude (AI, Opus 5.6), most rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future behavior: which backup counts, and when an older one may be removed.**

**Yes (recommended).** Before updating, the program chooses the most recent saved state among backups it can prove were saved successfully. It leaves out files it has recorded as removed or as destroyed on your confirmation. It stops the update if there is no eligible backup, if no eligible copy of the chosen saved state can be reached, or if the chosen backup fails any check. It does not try an older saved state. A backup that lacks proof of success can still be usable for recovery. Before removing an older backup, the program checks that the number of newer backups required by your settings were saved successfully and are still there with the same data.

**What it costs.** Checking can take extra reads or downloads. While the program cannot check a location, it stops counting its files as current protection and still shows any past success it can prove. Older copies can stay until the checks succeed, using space and keeping a deletion waiting. An older backup holding deleted text still needs its own recorded removal or another valid reason to take it off the list. After a restore or with backups made by older code, you may need a fresh successful backup before updating. Nothing has been measured.

**No or blank.** Today's rules stay. Before updating, the program checks the most recent saved state among the backups it has verified. Before removing an older backup, it verifies the newer one and records it as current. Today's rule calls for no fresh check of the newer file at removal time.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §§12.7 and 13, T175 and T177 (D3). The base has Amendments 1 to 10, 12 and 13 (up to D-225); D-223's rules are not in use. **Scientific record: none material:** rules for backup only. Each old text stands exactly once in the named file, and no accepted amendment replaces it.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |

**The split.** How copies count for a deletion is out: staging, claims, exits, outside copies, replies. Today's ratified words stay there, except where they let verification alone stand for a removal (F-A19-50). This text needs no other amendment and shares no place with one.

**Open with either answer:** the SERIOUS CHALLENGE of reviews 3 and 4 (staging and the promise of a finished deletion), SC-P36R-01 and F-B33-01.

## The definition

Old (D4 §14.5, before "Archive content and cut"):
> **Archive content and cut.** `upmsd`'s archive writer

New:
> **When an archive counts.** These words govern publication, protection, retention and the choice of an archive for an upgrade. They change neither which copies a deletion lists nor the exit bases of §12.6.
> - **Verified.** Bind verification of the final name to the archive identity and written bytes. After a move, verify that the final name refers to those verified bytes. For an incoming restore file, use Discovery's full validation. After restart, replay or restore, or when presence is missing or uncertain, re-establish the identity and presence of the file before relying on them. A name listing alone does not do that.
> - **Published.** Publication succeeds when the verified final copy's current transition, its bound sealed result and its authenticated commit decision are all durable as required by §14.2. A void, a disposition or a current row alone does not establish success. The latest proved publication is the target's last verified success. Keep it as a past success after removal and through replay. After restore, credit a past publication only on surviving evidence of the same bound transition, sealed result and commit decision with the durability required by §14.2. Otherwise show it as unproved. Apply §§14.2 and 14.4 to resolve an open transition. Credit a publication only when that resolution establishes every required fact.
> - **Protects now.** A published archive protects now only while the same file's presence is verified. Base each statement of current protection on evidence that establishes the file's presence and identity for that statement. If either cannot be established, do not count the file. Keep the past success and the latest attempt separately. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.
>
> **Archive content and cut.** `upmsd`'s archive writer

## The rules that use it

Old (D4 §14.5, "Copy policy and inventory", Single and Dated):
> - **Single:** after the new archive is recorded `current`, the previous one is deleted, so one copy remains; for a moment there are two.
> - **Dated:** after the new archive is recorded `current`, the oldest copies beyond `keep_latest` are deleted.

New:
> - For Single retain one copy after successful retention. For Dated retain the newest `keep_latest` copies after successful retention. Rotation includes earlier final copies recorded as current or previously current, including records from earlier rules and restored records without full publication proof. Resolve any open transition that affects the removal under §§14.2 and 14.4 first. Before each removal under retention, take the newest proved publications for distinct final names on that target with no recorded exit, up to one for Single or `keep_latest` for Dated. Require the full number, require that each is newer than the copy to be removed, and re-establish the presence and verified identity of each. An unexpectedly missing, changed or unreachable name stays in this set until its authorized exit is recorded. If the check fails, keep the older copy and report why. On a later run recheck before retrying a pending removal. Retention can retry on the strength of existing publications. If only its record was interrupted, establish the earlier copy's exit under the existing rules and finish recording it. Step 3 still governs cleanup of a failed upload.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.5, effective protection | an archive target only after its first verified archive. | an archive target only while it has an archive that protects now. |
| D4 §14.5, "Targets", step 4 | Record it as `verified` and `current` in the inventory, durably, before any earlier copy is touched. | Publish it: record it as `verified` and `current` in the inventory, with its sealed result and decision, durably, before removing an earlier final copy under retention. On each target, a failed or interrupted publication leaves its earlier published copies intact. Report retention failures separately. Show each recorded target outcome separately. Keep a proved publication in force if subsequent retention fails. Apply the existing dependency rules to failures in the publication or failure records. |
| D4 §14.5, "Discovery" | Once a first archive has been recorded on a target, a crash at any point of publication leaves at least one complete, recorded archive there. | Discovery may offer a fully validated file even if publication is unproved. Until a successor is published, an interruption of publication preserves the usable predecessor, if present before the attempt. This guarantee covers damage from the interrupted publication. |
| D4 §18, `archive_failed{reason}` | An archive could not be built, written or verified (`disk_reserve`, `incomplete`, `target_unavailable`, `verification_failed`); earlier copies are kept and nothing incomplete is published | The build failed (`disk_reserve` or `incomplete`), or a named target could not admit, write or verify its copy (`disk_reserve` where the target's disk admission applies, `target_unavailable` or `verification_failed`). Existing target admission refusals keep their reasons. A build failure reaches no target publication. A target failure leaves that target's earlier copies intact and leaves other targets' successes in force (§14.5) |
| D4 §24, R-22 | Under the single policy, a target briefly holds two archives: the new one is published under its own name and recorded `current` before the old one is deleted. No archive is written over or renamed onto an existing name | Publish the new archive under its own name. Apply §14.5 retention on that target, with the required newer copies verified present before removal. Pending removals can leave extra names. Never overwrite or rename onto an existing name |
| Amendment 8, §5.4, point 3 | Of the verified archives (§14.5) it takes the one with the newest cut; of two with the same cut, the one with the greater identity. That archive is at its target now, with its recorded identity and a valid outer signature; no older one takes its place. | Consider copies with proved publication that have no recorded exit for that target name. If there are none, refuse before any migration. Choose the archive with the newest cut, then the greater identity. An unexpectedly absent, changed or unreachable copy remains in that choice until a separate exit procedure has established and recorded its exit under the existing rules. Require at least one eligible published copy of the chosen archive at its recorded target with its recorded identity and a valid outer signature. Refuse if the selected archive fails its checks. |
| Amendment 8, U5 | of two whole archives, the newest is then missing, damaged or another one at its target, while the older one stays whole | publish two archives and record both successes. Separately make the one with the newest cut missing, damaged or replaced by different bytes at its target. Keep the older published archive usable and require refusal without fallback |
| Amendment 8, U5 | Confirm in a fresh run and require success. | Confirm in a fresh run and require success. With an older proved publication still eligible and a newer unproved file, use a separate branch with no startup step that finishes the newer publication. Require the older identity and its checks. In another branch put the newer publication on a target that becomes unreachable. First require refusal. Then record the existing authorized exit for that name and require selection of the older archive. With no eligible publication, require refusal. |
| Core §12.7, "Triggers", on events | so that a single copy stops holding the deleted content. | so that a single copy stops holding the deleted content, subject to retention and the copy's applicable exit rules. |
| Core §12.7, "Copy policy", Single | one current archive per target, replaced by each new archive. | one current archive per target after successful retention. |
| Core §12.7, "Copy policy" | A backup that fails or is interrupted leaves the earlier copies intact. | On each target, a failed or interrupted publication leaves its earlier published copies intact. Retention on that target requires a successful publication and the required newer copies to be verified present. Report retention failures separately. |
| Core §12.7, "Copy policy", Dated | the target keeps the latest N, with N ≥ 1 set by the owner. | after successful retention the target keeps the latest N, with N ≥ 1 set by the owner. Under either policy, removal requires the full number of newer published names to be verified present under D4 §14.5. |
| Core §12.7, "Protection statement" | and their last verified success: | and currently verified protection, with the last successful publication shown separately: |
| Core §12.7, "Archives and deletion" | a single copy, by its next verified replacement; | a single copy, by verified removal under the target's retention policy after publication of its successor; |
| Core §13, an archive target unreachable | the protection statement shows the last verified archive; commits continue (§12.7) | the protection statement shows the last verified archive; commits continue (§12.7). Show past success separately from current protection under D4 §14.5. |
| Core §15.1, T175 | and each older copy is removed only after its successor is verified | and each older copy is removed only after its successor is published. Fail a predecessor removal, make a required successor missing or unconfirmed and retry. Require the predecessor to stay. Restore the required newer copies and retry without another publication. Require each excess name to leave by its own recorded exit |
| Core §15.1, T177 | The deletion trigger's verified replacement removes the single copy. | With retention available, the deletion-triggered publication is followed by verified removal of the single predecessor. If retention is blocked, keep that predecessor listed. The existing exit bases and separate accounting for provider-held copies continue to apply. |
| Evidence, BK-2, the dated run | Dated policy with `keep_latest` 3: run five archives, then fail the fifth's verification. | With `keep_latest` 3, branch after four successful publications. In one branch publish the fifth. In the other fail verification of the fifth. |
| Evidence, BK-2, the seeded crashes | On the seeded targets: after every crash, at least one complete archive is recorded `current` and restorable, and discovery offers the newest valid one with its cut. | Seed a usable published predecessor. With no independent fault on that file, require a usable published copy after each crash. Before the successor publishes, require the predecessor to remain intact. Discovery offers the newest valid file with its cut even when its publication is unproved. |
| Evidence, BK-2 | The old copy is deleted only after the new one's `current` record is durable. | No predecessor removal before the successor's durable publication. Observe the cut after the current transition and before the required commit decision is durable, including, in mode `replica`, a local decision still missing from the required second log. Require no credit for the new copy as a past success or present protection and no predecessor removal while that cut holds. After restart accept completion once all required evidence is durable, with current protection only if the file verifies. Separately restore with missing publication evidence. Require a valid unproved file to remain discoverable and to earn no publication credit. On a Single target fail removal of A after publishing B. Publish C and complete retention. Require separate recorded removal of names A and B, with C retained. On a moving target whose move response does not establish the final bytes, let temporary-file verification succeed and make the final name refer to different bytes before final verification. Require no publication credit for that name and preservation of the published predecessor. On a Dated target with `keep_latest` 3, seed three usable final copies previously recorded as current without publication proof. Publish one newer copy and require all three older names to stay. Publish two more newer copies and complete retention. Require the three proved newer copies to remain and each of the three older names to leave by its own recorded exit. Run T175's cases of a failed removal under both policies. Use two remote targets and seed B with a published copy. Publish to A, then cause a write failure on B. Use a write failure with failure recording available. Require the recorded target failure with its cause, A's success and current protection, and B's unchanged prior success after restart. Keep any reply checks under the applicable reply rules. Separately let the build fit and publish to A. At B, which writes to local storage subject to the reserve, deny space at target admission. Require B's recorded `disk_reserve` failure, no write of the new copy at B, B's earlier copies kept and A's publication still in force. Keep the staging-reserve case separate. |
| Evidence, BK-5 | The single copy leaves `replaced`. | With retention available, the deletion-triggered publication is followed by verified removal of the single predecessor. If retention is blocked, keep that predecessor listed. The existing exit bases and separate accounting for provider-held copies continue to apply. |
| Evidence, BK-6 | and the statement returns to `replica` only after synchronization completes | and the statement returns to `replica` only after synchronization completes. With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive |
| Evidence, C-14.5-23 | own names, verify, move to a new name | own names, verify the written bytes, and after a move verify the identity and bytes at the final name |
| Evidence, C-14.5-23 | record `current` before deleting earlier copies; discovery validates fully | publish before deleting earlier copies; retention on a target requires the required newer copies to be verified present; discovery validates fully. Observe the cut after the current transition and before the required commit decision is durable, including, in mode `replica`, a local decision still missing from the required second log. Require no credit for the new copy as a past success or present protection and no predecessor removal while that cut holds. After restart accept completion once all required evidence is durable, with current protection only if the file verifies. Separately restore with missing publication evidence. Require a valid unproved file to remain discoverable and to earn no publication credit. On a moving target whose move response does not establish the final bytes, let temporary-file verification succeed and make the final name refer to different bytes before final verification. Require no publication credit for that name and preservation of the published predecessor. |
| Evidence, C-14.5-26 | ; the crash guarantee holds once a first archive is recorded | . Discovery may offer a fully validated file even if publication is unproved. Until a successor is published, an interruption of publication preserves the usable predecessor, if present before the attempt. This guarantee covers damage from the interrupted publication. |

## Review 6, finding by finding

Review 6, SHA-256 `3701fc490ceb326b8f7e1d5a9d648f051810759493c33036d664997c333dbe65`; draft 7, SHA-256 `2268a053b2cf0d8c7ef9a7cced6ef2fc0e0d7b721e360340f15d8abf6ae5bf7f`. Its words stand exactly, with one departure in the table below; nothing else in the rules has changed since draft 7.

| Finding | Place |
| --- | --- |
| F-A19-59 (SERIOUS CHALLENGE) | D4 §14.5, copy policy; core §12.7, "Copy policy", Dated; BK-2 |
| F-A19-60 | D4 §18; BK-2 |
| F-A19-61 | C-14.5-23, both places; BK-2 |
| F-A19-62 | "For you" |
| F-A19-63 to -65 | Limits |

## Review 5, finding by finding

Review 5 read draft 5 (hashes under Lineage). Its words stand here as it wrote them, except as the next table says. The maps of earlier reviews stand in drafts 4 and 5.

| Finding | Place |
| --- | --- |
| F-A19-48 | D4 §18; §14.5 step 4; BK-2, the case with two remote targets |
| F-A19-49 (SERIOUS CHALLENGE) | D4 §14.5, copy policy and step 4; core §12.7, Single; R-22 |
| F-A19-50 | Core §12.7, "Triggers" and "Archives and deletion"; T177; BK-5 |
| F-A19-51 (SERIOUS CHALLENGE) | Amendment 8, §5.4 point 3 and U5 |
| F-A19-52 | Core §13 |
| F-A19-53 | "Verified" and "Published"; "Discovery"; BK-2; C-14.5-23 and -26 |
| F-A19-54 | BK-2, the dated run and the case with A, B and C. Provider-held residuals and the stalled upload (D-216) keep their words |
| F-A19-55 | "For you" |
| F-A19-56, -57 | Limits |
| F-A19-58 | Not this text: the design note on deletion and backups |

## Departures from the reviewer's words

| Place | What, and why |
| --- | --- |
| BK-2 and C-14.5-23, the cut before the decision | "a required second log" is now "in mode `replica`, … the required second log": only that mode has one |
| Core §12.7, "Copy policy", Dated | The old words end inside a sentence. "with N ≥ 1 set by the owner" keeps its place after N; the second sentence follows |
| The definition, scope sentence | "nor how a copy leaves (§12.6)" is now "nor the exit bases of §12.6": F-A19-50 changes the core's list of how a copy leaves and keeps the exit bases |
| "The split" | One exception added, for the same reason |
| BK-2, no early removal | "including after a crash with its current row but no decision" is out: "Observe the cut" says it with the restart |
| BK-2, the failed fifth | "Run the failed fifth separately from the same starting state" is out: the two branches of the dated run replace it |
| BK-2, two remote targets | Draft 5's last sentence is out: F-A19-48's second sentence asks for the same |
| "For you" | Draft 5's paragraph on deletions is out: "What it costs" says it |

The reviewer asks for three passages in two places each: Discovery and C-14.5-26, T177 and BK-5, BK-2 and C-14.5-23. Two sentences of draft 5 stand in both D4 step 4 and core §12.7, one for each document.

## Limits

- No product test ran; nothing is measured.
- The code does not yet seal the results of archive copies (F-B33-01). An archive recorded that way does not count as published.
- A failure that cannot be recorded, as while the key store is out, still has no record of its own. F-B29-01, F-B11-05 and the limits of D-172 stay.
- F-A19-63 (broad words in core §13 and R-22: read them with §14.5), -64 (controls that the tester adds) and -65 (existing gaps): see review 6.
- F-A19-56 (existing deletion and restore boundaries) and F-A19-57 (composition and fixtures): see review 5.

## Lineage

Draft 5: `UPMS_D4_0_85_Amendment_19_Draft_5_2026-12-25.md`, SHA-256 `bbc35ccc3f4169b15722bae06708eb5bd50b3e51692a91de6146658a5a2b2b6e`. Its review 5: `UPMS_D4_0_85_Amendment_19_Sol_Review_5_2026-12-25.md`, SHA-256 `7a400f7b6546c12b048ec3efe12e02b395b3b5affdbf0730359517ede4b4654a`.
