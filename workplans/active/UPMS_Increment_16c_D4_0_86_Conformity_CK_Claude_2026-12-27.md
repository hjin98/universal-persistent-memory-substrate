# Increment 16c · Conformity of the merged program with D4 0.86 and core 6.35 · Part CK

**Date:** 27 December 2026 · SSDP 7.2.1 · Written by a Claude agent (AI, Opus 5.6)
**Status:** Findings for repair. Same model family as the authors of the texts and the program, so this is **not an independent review**. Nothing was repaired and no product file was changed.
**Texts:** D4 0.86 and evidence 1.90 with Amendment 1, draft 6 (D-242, D-244); core 6.35, annex 6.33 and profile 0.61 (D-243).
**How:** reading, then probes with the program's own handlers on a disposable PostgreSQL. The sandbox refuses Unix sockets, so the database and the log copy ran over loopback TCP, and no `upmsd` or `upms` process was started. The probes are in `scratch/probes` of this copy. They print what the program does and assert little.

Three findings are `must`, one is a `note`. All four need a change of the program, none a change of a ratified text.

## Findings

### F-CK-01 · must · A deletion says that the mirror's copy was removed and verified while it is still there

- **Sentences.** D4 §12.7: the purge deletes the payload object on the mirror while the replica is enabled, "otherwise it lists the secondary's copies, §12.6". D4 §12.6: after a disable the secondary's standby and mirror are listed copies. They leave by the verified purge of a resynchronization or by the owner's attestation.
- **Place.** `purge._step`, last part (`src/upms/purge.py`, line 344), then `deletion.secondary_copies`.
- **Case.** A purge step fails at the mirror, for example because its disk refuses one file. The deletion becomes `purge_failed` and gets the surface `mirror`, `failed`. The owner then disables the replica. The next step purges the primary and marks every recorded surface except `keys` as `complete`, the failed `mirror` too. A complete `mirror` surface reads as exit basis `verified_removal`.
- **Seen.** At `purged_live` the mirror is listed as `removed`, `verified_removal`, `may_exist` false. The staging copies and the standby are listed as `unreachable`. The owner is asked about these two only. After both answers the deletion is `managed_complete`, and the sealed text is still on the mirror. In the control run, without the failed step, all three are listed and asked about.
- **Proof.** `ck_purge.py`, `test_a_failed` and `test_b_control`.
- **Smallest repair.** When no secondary is in use, leave the names in `deletion.REPLICA_SURFACES` out of the surfaces that this step marks complete. Program.

### F-CK-02 · must · A rendering that is being saved and a removal wait for each other, and the removal misses its deadline

- **Sentences.** D4 §16, processing queue: "Among waiting requests, removals always go before saves", and a removal "can still wait for one write that has begun". Core §14.2: serving-block acknowledgement, target 2 s. The program's README, P72: "a save that waits for a removal is no reader".
- **Place.** `capture.add_rendering` (`src/upms/capture.py`, line 501) runs all of `_capture` inside `committer.reading()`. At its commit `_capture` finds the waiting removal, gives way and calls `wait_for_barriers`, still as a registered reader of the source. The removal waits until that reader is gone. Only the removal's 2 s deadline ends this.
- **Case.** An agent adds a rendering. While its file is written, the owner corrects, redacts or deletes a note. The note need not be the rendering's source: another note of the same scope was enough.
- **Seen.** With the rendering registered as it is now, all 10 removals ended with `barrier_deadline_failed` after 2.07 to 2.14 s: 4 corrections in a first run, and in a second run one of each kind for the source and for another note. The restriction was in force, and the same request sent again was answered as applied. In 7 control runs without the registered reader, the same removals were applied after 0.10 to 0.27 s.
- **Not affected, by probe.** A note that names the record as a referent: the removal was acknowledged. By reading: `record_coordination` leaves its reader before it commits.
- **Proof.** `ck_wait.py`; first seen in `ck_races.py`, `test_2_saves`.
- **Smallest repair.** End the reader in `add_rendering` once the sealed text is staged, before the commit loop. The opened text is already dropped there. Program.

### F-CK-03 · must · The protection statement still promises what an archive would save

- **Sentence.** Core §12.7, table of the protection statement, as changed by Amendment 23 (D-234). For a verified off-machine archive: "A basis for an estimate, not a promise that a restore will work" and "Changes after the saved point may be lost, including deletions, restrictive controls and objections. More may be lost if the backup cannot be used". For no such archive and no declaration: "No off-machine recovery established". Core §1 does not list this rule as waiting.
- **Place.** `backup._would_lose` (`src/upms/backup.py`, line 2617). Its comment still names core 6.29.
- **Seen.** With a verified archive: "everything committed after ⟨time⟩ (cut 41), including deletions, restrictive controls and objections (read …; listed …)". Without one: "everything". The first says that only later work is at risk. Nothing says that a restore may fail. By reading, the owner gets these words in `upms status` and `upms backup status`, after every change of the backup settings and before a restore over a live instance.
- **Proof.** `ck_words.py`: `status` of a running service without a backup, and `backup.protection` with one verified archive put in its place.
- **Smallest repair.** Use the table's words in those two rows, and keep the time, the cut and the dates of the looks. The manifest check reads the row's name and not its text, so older archives stay valid. Five assertions in three test files expect "everything". Program.

### F-CK-04 · note · A finished deletion still shows the reason of an earlier failure

- **Place.** `purge._step` and `purge._changes` keep `reason_class`; `deletion._status` returns it as `reason`.
- **Seen.** The deletion of F-CK-01 is `managed_complete` with `reason` `mirror`. No sentence says when a reason ends, but a reader will take it for an open fault.
- **By reading.** `_changes` also keeps the old reason instead of a later `backup_work_…` one. `_status` derives `work_pending` from the reason before it looks at the surfaces, so key versions could be shown as `destroyed` while the custody of backup work is unknown. This was not run.
- **Smallest repair.** Clear the reason when a step reaches `purged_live`. In `_status`, set `work_pending` from the `backup_work` surface before the key states are read. Program.

## Two sessions at once

Each row was run with real threads. One side was held at its last call before the commit until the other side's commit was visible.

| Held | Against | Result |
| --- | --- | --- |
| `expand`, `get_history`, `get_evidence` | redact, delete, correct, tag | `release_revoked`, no text; the barrier was acknowledged |
| `search`, `get_overview`, `get_context` | the same four | built again without the text; the barrier was acknowledged |
| `delete_preview` | the same four | not reached: the probe's session had no right to delete the record |
| `save_note` that names the record | the same four | `declaration_referent_unreadable`; the barrier was acknowledged |
| `add_rendering` of the record | redact, delete, correct | refused correctly, but the barrier missed its deadline: F-CK-02 |
| `add_rendering` of the record | tag | refused; the tag was acknowledged |
| Answer committed, not yet sent | the same four | `begin_send` is refused `release_revoked` |
| Answer in `sending` | the same four | another read is refused `release_unavailable`. The barrier ended at its deadline, because the probe itself was held up and closed the send late. The acknowledgement after a send in time was not seen here; `tests/test_release.py` has it |
| Two removals of one record at once | 8 pairs of redact, correct, delete and tag | never two new revisions, and the old text was not shown. In 7 pairs one was applied and the other refused: `revision_conflict` (4), `preview_changed` (2), `not_found_or_unauthorized` (1, after a tag). Two deletions were both answered `complete`; whether they are one deletion was not looked at |
| Index rebuild between start and publication | scope configuration, permissions, tag, correct | `revision_conflict`, `e1_barrier` |
| `save_note` | permissions without `write`; a smaller quota | `forbidden`; `quota_exceeded` |
| `expand`; an answer not yet sent | a session grant without `read` | `release_revoked` for both |
| `expand`; an answer not yet sent | permissions without `read` | still served, and served to a new call too: the owner of a record keeps `read` on it (`authz`). No fence for a committed answer; core §8.2 asks for the check at the commit of the release record |
| `search` | a session grant without `read` | built again; neither the text nor the record is named |

## Sections

| Section | State | How |
| --- | --- | --- |
| D4 §12.7: steps, retries, lost parts, due times | F-CK-01, F-CK-04; otherwise conforms | `purge.py` read in full; probe of one failed step |
| D4 §12.7: a crash at each step | conforms, by reading | the hooks `purge.mid_rewrite` and `purge.before_mirror` were not fired |
| D4 §16, table to the graph row | F-CK-02; otherwise no deviation found | reading; load limits not run |
| D4 §14.4: restore, dialogs, a store that is not empty | conforms, by reading | `restore_command.py`, `restore.py` (most), `cli.py`; **no restore was run**, the stage cluster needs a Unix socket |
| D4 §14.5: backup work, exits, unresolved copies | conforms, by reading; words: F-CK-03 | `backup_work.py`, `reconcile.py`, `restore_coverage.py` read in full |
| D4 §14.5: `backup_worker.py` | **not reached** | CD read it |
| D4 §14.6: containment, review, resolve | conforms, by reading | a passing refusal of `--reissue` is not stored, so the default request can be repeated |
| D4 §14.7: credential replacement | conforms, by reading | `credentials.complete_renames`: owner first, repeatable after a crash |
| D4 §5.4: upgrade in place, points 2, 4 and 5 | conforms, by reading | `upgrade_in_place.py`, `upgrade_mark.py`, `upgrade_log.py` |
| D4 §5.4: points 1 and 3; the image route | **not reached** | `upgrade.py`, `upgrade_source.py`, `upgrade_capture.py`, `upgrade_image.py`, `upgrade_fallback.py`, `upgrade_custody.py`, `upgrade_roles.py` |
| D4 §13.2: barriers and holders | F-CK-02; otherwise conforms | `release.py` in full, commit paths of `committer.py`, `capture.py`, `delivery.py`, `index_jobs.py`; probes |
| Core §1: conditions of use | read; the waiting rules were not tested | questions 1, 3 and 4 and Amendment 21 |
| Core §9.4 | the rules in force: as D4 §13.2 | probes above |
| Core §10.5.3 | not compared again | an overview held at its commit answered `cut` |
| Core §10.5.5: the fixed notice | conforms | probe `ck_notice.py`: once in each form on overview and context pages, empty ones too; the status sentence alone on `expand`, `get_history` and `search` of a coordination record; none on a bare envelope |
| Core §10.5.5: the exception for writes | not reached | |
| Core §12.4: first confirmation, replay, a redaction's replacement | conforms, by reading | restore dialogs and `restore_coverage.py` |
| Core §12.7: the table | F-CK-03 | probe |
| Core §12.7: four warnings, the five minutes of L0 | conforms, by reading | `backup.protection`, `daemon.py` |
| Core §§4.3, 10.4.2, 13, 14.2 | not compared again | reports CB, CD, CF and CI |
| Annex R5, R11 | both changes wait under core §1 | reading |
| Profile 0.61 | the changes are references, one waiting rule and the Recovery row, which rests on core §12.7: F-CK-03 | reading |

## Required answers

- **Material findings.** F-CK-01, F-CK-02 and F-CK-03 (`must`). F-CK-04 is a note.
- **Realized results.** Produced and run here: the eight probes `ck_purge.py`, `ck_races.py`, `ck_wait.py`, `ck_scope.py`, `ck_perm.py`, `ck_notice.py`, `ck_words.py` and `ck_grant.py`. No result of others was reviewed as evidence.
- **Null envelope.** The controls are the runs without the suspected cause: no failed step (F-CK-01), no registered reader (F-CK-02). For F-CK-02 the control took 0.10 to 0.27 s, against 2.07 to 2.14 s. The times come from a shared computer at low priority, and serve only to tell a missed deadline from a met one. F-CK-03 and F-CK-04 compare words and fields and have no null.
- **More than one variant.** F-CK-01: 2 (failure, control). F-CK-02: 17 removals; kind of removal, the same or another note, with or without the reader; criterion: acknowledged or `barrier_deadline_failed`. All are reported, none was selected. The probe `ck_wait.py` was extended once, from corrections to the three kinds. `ck_purge.py`, `ck_races.py` and `ck_scope.py` had faults of my own (a missing argument, a preview without rights, two set-up errors); the first and the last were corrected and run again.
- **Recorded tensions with accepted D1 or D2.** No judgment here rests on D1 or D2. D1 1.22, D2 1.18 and `history/SEMANTIC_EVOLUTION.md` were searched by keyword only (barrier, purge, deletion, backup, attestation; open serious challenges). Not reached: a full reading of either. Found: none that bears on these findings.
- **Agents.** None were started.
