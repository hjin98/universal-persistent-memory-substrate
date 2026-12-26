# D4 0.85 · Amendment 19, draft 5: which backup counts, and when an older one may go

25 December 2026 · Written by Claude (AI, Opus 5.6), most rules in the words of Codex (Sol), the reviewer · **PROPOSED: not ratified.** An author cannot accept its own text: Codex checks it, then you decide.

# For you

**One vote on future behavior: which backup counts, and when an older one may be removed.**

**Yes (recommended).** Before an upgrade, the program checks the newest saved state among backups it recorded as successful. With no recorded success, or if that backup fails the checks, the upgrade stops. It does not try an older success. A newer file that never counted as a success does not take the place of an older success. The last success stays on record even if its file stops protecting you. Before trimming successfully saved backups, the program checks that the newer copies required by your settings are present.

**The rules for deleting your texts do not change by this vote.** A deletion can wait longer, because an older backup that holds the text may stay longer.

**The price.** While a backup place cannot be reached, its backup does not count as protection, and the program may warn you. Older backups may take space for longer. After the code changes, you may need one new backup before an upgrade. Nothing has been measured.

**No or blank.** Today's rules stay: a backup counts from its first check, and an older one may go without another look at the newer one.

# The texts, for the reviewer

SSDP 7.2.1 · D4 and evidence, with core 6.34 §12.7 and T175 (D3). The base has Amendments 1 to 10, 12 and 13 (up to D-225); D-223's rules are not in use. **Scientific record: none material:** rules for backup only. Each old text stands exactly once in the named file, and no accepted amendment replaces it.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` (the core) | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |

**The split.** How copies count for a deletion is out: staging, claims, exits, outside copies, replies. Today's ratified words stay there. This text needs no other amendment and shares no place with one.

**Open with either answer:** the SERIOUS CHALLENGE of reviews 3 and 4 (staging and the promise of a finished deletion), SC-P36R-01 and F-B33-01.

## The definition

Old (D4 §14.5, before "Archive content and cut"):
> **Archive content and cut.** `upmsd`'s archive writer

New:
> **When an archive counts.** These words govern publication, protection, retention and the choice of an archive for an upgrade. They change neither which copies a deletion lists nor how a copy leaves (§12.6).
> - **Verified.** For a target copy, bind the step 2 checks to the archive identity and written bytes, and after a move to the final name. For an incoming restore file, use Discovery's full validation. After restart, replay or restore, or when presence is missing or uncertain, re-establish the identity and presence of the file before relying on them. A name listing alone does not do that.
> - **Published.** Publication succeeds when the verified final copy's current transition, its bound sealed result and its authenticated commit decision are all durable as required by §14.2. A void, a disposition or a current row alone does not establish success. The latest proved publication is the target's last verified success. Keep it as a past success after removal and through replay. After a restore, credit past success only on surviving evidence of all three; otherwise show publication as unproved.
> - **Protects now.** A published archive protects now only while the same file's presence is verified. Base each statement of current protection on evidence that establishes the file's presence and identity for that statement. If either cannot be established, do not count the file. Keep the past success and the latest attempt separately. "Verified off-machine archive", here, in §14.3, in core §§12.7 and 14.2 and in Profile 0.60's Recovery row, means one on a `remote` target that protects now.
>
> **Archive content and cut.** `upmsd`'s archive writer

## The rules that use it

Old (D4 §14.5, "Copy policy and inventory", Single and Dated):
> - **Single:** after the new archive is recorded `current`, the previous one is deleted, so one copy remains; for a moment there are two.
> - **Dated:** after the new archive is recorded `current`, the oldest copies beyond `keep_latest` are deleted.

New:
> - After successful publication, apply the target's policy to all its published names: retain only the newest one for Single or the newest `keep_latest` for Dated once retention succeeds. Before removing a published copy under retention, verify that the newer published copies required by the current policy are still present with their verified identities. If the check cannot establish that, leave the older copy in place and report the reason. Reconcile pending removals on a later run for that target; no new publication is needed when the required newer copies are already proved usable.

Small places:

| Place | Old | New |
| --- | --- | --- |
| D4 §14.5, effective protection | an archive target only after its first verified archive. | an archive target only while it has an archive that protects now. |
| D4 §14.5, "Targets", step 4 | Record it as `verified` and `current` in the inventory, durably, before any earlier copy is touched. | Publish it: record it as `verified` and `current` in the inventory, with its sealed result and decision, durably, before any earlier copy is touched. On each target, a failed or interrupted publication leaves its earlier published copies intact. Report retention failures separately. |
| D4 §14.5, "Discovery" | Once a first archive has been recorded on a target, a crash at any point of publication leaves at least one complete, recorded archive there. | Discovery may offer a fully validated file even if publication is unproved. Once a target has a published archive, an interrupted later publication leaves a usable predecessor intact. |
| Amendment 8, §5.4, point 3 | Of the verified archives (§14.5) it takes | Of the published archives (§14.5) it takes |
| Amendment 8, U5 | of two whole archives, the newest is then missing, damaged or another one at its target, while the older one stays whole | publish two archives and record both successes. Separately make the one with the newest cut missing, damaged or replaced by different bytes at its target. Keep the older published archive usable and require refusal without fallback |
| Amendment 8, U5 | Confirm in a fresh run and require success. | Confirm in a fresh run and require success. With an older successfully published archive and a newer verified file without a durable publication decision, require selection of the older archive and run its checks. |
| Core §12.7, "Copy policy" | A backup that fails or is interrupted leaves the earlier copies intact. | On each target, a failed or interrupted publication leaves its earlier published copies intact. Retention on that target requires a successful publication and the required newer copies to be verified present. Report retention failures separately. |
| Core §12.7, "Protection statement" | and their last verified success: | and currently verified protection, with the last successful publication shown separately: |
| Core §15.1, T175 | and each older copy is removed only after its successor is verified | and each older copy is removed only after its successor is published. Fail a predecessor removal, make a required successor missing or unconfirmed and retry. Require the predecessor to stay. Restore the required newer copies and retry without another publication. Require each excess name to leave by its own recorded exit |
| Evidence, BK-2 | The old copy is deleted only after the new one's `current` record is durable. | No predecessor removal before the successor's durable publication, including after a crash with its current row but no decision. Fail A's removal after publishing B, then publish C and repair retention. Require A and B to leave by their own recorded exits and C to remain. Run T175's cases of a failed removal under both policies. Run the failed fifth separately from the same starting state. Use two remote targets and seed B with a published copy. Publish to A, then cause a write failure on B. Require A's success and current protection, B's typed target failure and unchanged prior success, and both target outcomes after restart. |
| Evidence, BK-6 | and the statement returns to `replica` only after synchronization completes | and the statement returns to `replica` only after synchronization completes. With one published off-machine archive and no replica, make that archive unreachable, and separately absent, without another publication. Require the last success to stay on record and current protection to stop counting that archive |
| Evidence, C-14.5-23 | record `current` before deleting earlier copies | publish before deleting earlier copies; retention on a target requires the required newer copies to be verified present |
| Evidence, C-14.5-26 | the crash guarantee holds once a first archive is recorded | the crash guarantee holds once a first archive is published; a fully validated file may be offered even if publication is unproved |

## Review 4, finding by finding

| Finding | Answer |
| --- | --- |
| F-A19-34 to -38, -42 to -44 | Out with the deletion half, to the design note |
| -39 | Word for word in core §12.7; shorter in step 4 and C-14.5-23. R-22 keeps today's words, read with "published" and the core. Step 3, C-14.5-11, T177 and BK-5 keep theirs: the test that contradicted them is out |
| -40 | Word for word. The status sentences stand under "Protects now" |
| -41 | Not needed: the attempt record is out |
| -45 | "Yes" word for word without its sentence on failed cleanups; the rest is out |
| -46, -47 | Limits |

**Also out:** W-78; what this half needs of it stands in BK-2 and BK-6, without "under the same attempt". **Mine:** the scope sentence of the definition, "protects now", the page after "Yes".

## Limits

- No product test ran; nothing is measured.
- The code does not yet seal the results of archive copies (F-B33-01). An archive recorded that way does not count as published.
- A failure that cannot be recorded, as while the key store is out, still has no record of its own. F-B29-01, F-B11-05 and the limits of D-172 stay.

## Lineage

Draft 4: `UPMS_D4_0_85_Amendment_19_Draft_4_2026-12-25.md`, SHA-256 `841ea67404dbcd4c8797d1740ecab64f5f6a83e6070ff969cc363c9c76e8236d`. Its review 4: SHA-256 `fb2e8f25f8c371cbd18acff48e6a2356d74a1e61eaed33bd161271b62cd593d2`.
