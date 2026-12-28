# Increment 16c · Conformity of the merged program with D4 0.86 and core 6.35 · Part CL

**Date:** 27 December 2026 · SSDP 7.2.1 · Written by a Claude agent (AI, Opus 5.6)
**Status:** Findings for repair. Same model family as the authors of the texts and the program, so this is **not an independent review**. Nothing was repaired and no product file was changed.
**Texts:** D4 0.86 and evidence 1.90 with Amendment 1, draft 6 (D-242, D-244); core 6.35, annex 6.33 and profile 0.61 (D-243). Amendment 1 changes nothing in D4 §§5.4 and 12.7. In §14.4 it changes the words of the gap lines (step 4), which are a known limit.
**How:** probes on a disposable PostgreSQL over loopback TCP, and reading. The upgrades ran on two instances made by the real earlier code: commit `d623bf4` (schema 40) and commit `d0a90b4` (schema 45). The probes are in `scratch/probes` of this copy. They print what the program does and assert little.

No finding is a `must`. Two are `should`, one is a `note`. All three can be repaired in the program, and none needs a change of a ratified text.

In the cases run, the upgrade, the interrupted purge and the interrupted restore lost no data except what the restore's warning names. They undid no deletion or restriction and stated no success that had not happened.

## Findings

### F-CL-01 · should · An earlier worker can work on the upgraded store, and a search then answers "0, exact" for a text that is there

- **Sentences.** D4 §5.4, Serving: "`upmsd` and every worker open a session of their own … and check the registry. If the registry does not fit or cannot be read, they refuse with `schema_unsupported` and exit." D4 §9.1: "Changes to the versioned analyzer rules create a new analyzer identity."
- **Place.** `Connection.op_index_begin` (`src/upms/daemon.py`, line 2164): `attempt = args.get("attempt", new_id())`. A worker that names no attempt is served.
- **Case.** The owner upgrades an instance of schema 40 and starts the new `upmsd`. An `upms-worker` of the earlier build is started again, for example by its supervisor. That build checks no registry, and the greeting and the replies still fit it.
- **Seen.** The real worker code of `d623bf4` built and published an E1 and an E2 part. `upmsd` labelled the E1 part with analyzer version 2, but the text had been analyzed by version 1. The query 备份 for the text 数据库备份完成 (`zh`, `Hani`) then gave total 0, `exact`. The control with this code's worker gave total 1, `exact`.
- **How far.** Of 16 sample texts only the one in Han characters without a known variant is analyzed differently. By reading: the wrong part stays until a rebuild, and the earlier worker never asks which leases were revoked, so a removal can meet its deadline.
- **Not affected.** `upmsd` of both builds, and the database check that workers have made since schema 45, refuse the new store with `schema_unsupported`.
- **Known part.** README, "Operator step (M8)", leaves it to the owner to stop such a worker and its supervisor. The reviews of the migration contract accepted that for a supervised pilot. They did not name the untrue "exact". The owner's numbered steps ("After an upgrade of the code") do not say that an earlier worker must stay stopped. For these reasons the class is `should`.
- **Proof.** `cl_old_worker.py` with `cl_old_worker_child.py`; the analyzers alone: `cl_an.py`. The earlier worker's calls went over a pipe instead of the Unix socket.
- **Smallest repair.** Refuse an `index_begin` that names no attempt. By reading, every worker that the product starts names one; some tests do not. Program.

### F-CL-02 · should · An instance set up for physical backups is refused by the upgrade, and nothing says why

- **Sentences.** D4 §5.4 point 3: "Otherwise the command refuses and says what is missing or contradicts." README, "After an upgrade of the code", step 3: "A refusal changes nothing and is explained in one line." README, "Database settings": "physical backups need `archive_mode=on` and `archive_timeout=60`."
- **Place.** `Server.require_maintenance_profile` (`src/upms/upgrade.py`, line 297) and `_UPGRADE_HELP` (`src/upms/cli.py`, line 518).
- **Case.** The cluster has `archive_mode = on`, as README asks for physical backups. The owner runs `upms upgrade`.
- **Seen.** Exit 3 with `{"error": "schema_unsupported", "reason": "maintenance_profile"}` and no other line. The setting is not named. Nothing was changed.
- **More of the kind.** By reading, these reasons have no line either: `cluster_target_unverified`, `configuration_unreadable`, `socket_path`, `archive_selection_changed`, `archive_ahead_of_store`, `instance_mismatch`, `registry_changed`, `key_deadline`. By probe: `upgrade_interrupted`, when the mark cannot be written.
- **Proof.** `cl_faults.py`, `test_1_archive_mode` and `test_4_mark_cannot_be_written`, on both earlier builds.
- **Smallest repair.** Add a line for each of these reasons to `_UPGRADE_HELP`; the one for `maintenance_profile` names the settings that must be off, `archive_mode` first. Program.

### F-CL-03 · note · A deletion that the earlier code left undecided is refused as "changed" although nothing changed

- **Sentence.** D4 §12.6, Confirm: "If the target set, any effect or the authorization differs, it is refused with `preview_changed` and a fresh preview. … Otherwise it commits the deletion request and its barrier."
- **Place.** `deletion.py`: `snapshot` (line 324) now makes the digest from the effect and the delay; `apply_live` compares it with the digest that the earlier code logged.
- **Case.** The earlier `upmsd` logs an immediate deletion and dies before its commit. The instance is upgraded, and the next start decides the entry.
- **Seen.** On both builds the entry became `void` and the record is still served. The stored result, read on `d623bf4`, says `preview_changed`. The deletion was never acknowledged, and the stored result holds a fresh preview, so the owner can confirm again. Nothing is lost.
- **Not affected.** Eleven of the twelve deletions that the earlier code had acknowledged and scheduled ran in their hour after the upgrade. The twelfth was cancelled as `preview_changed` because my probe had changed its effects. After I removed that cause, the same case ran on `d623bf4`; on `d0a90b4` it was not repeated.
- **Why the tests miss it.** `serves()` in `tests/test_upgrade_one_transaction.py` expects a commit, but its fixture writes the entry with this code.
- **Proof.** `cl_void.py`, `cl_old_up.py`; the scheduled ones: `cl_old_sched.py`.
- **Smallest repair.** For an immediate deletion, accept the earlier form of the digest too, as the unchanged `effect_digest` already does for a plan. Program.

## What the probes showed

**1. The upgrade stopped at each step** (D4 §5.4). "Old store" means that schema, rows and registry were compared and equal. The rows about the killed server, the second upgrade and the kit ran on `d623bf4` alone, the others on both builds.

| Stop | What the owner sees | What remains |
| --- | --- | --- |
| A step gets "disk full" (SQLSTATE 53100, raised by the probe) | `step_failed` with step 47 and the code; "The store is as it was"; the mark stands; both ways on | old store; `--give-up` and a new run both worked |
| The mark cannot be written | `upgrade_interrupted`, no explanation (F-CL-02) | no mark |
| Command killed before the commit | – | the next run upgraded |
| Private server and its sessions killed before the commit | `upgrade_interrupted`, `maintenance: unverified`; the mark stands | old store; the next run upgraded |
| Only the server's first process killed; its session still commits | exit 3 with `done: upgraded`, `stage: stop` | new store, no mark: the statement is true |
| Second `upms upgrade` meanwhile | `instance_busy`, "Stop upmsd, every worker …" | the first one is undisturbed |
| Earlier `upmsd` meanwhile | lock refused, `instance_running` | – |
| Earlier `upmsd` on the new store | `schema_unsupported` with both versions | – |
| Kit of another instance | `archive_identity_mismatch`, "or the kit, belongs to something else" | the right kit then worked |
| Both archive folders gone | `archive_failed`, "missing, damaged or incomplete at its target" | no mark |

After the upgrade of both builds a tag of before still refused, a purged deletion stayed purged, its status listed the archives that may hold it, and new archives became `current`.

**2. A purge ended at the named points** (D4 §12.7). The process ended at the point, just before the commit of that step, and just after it; a new instance then started on the same store.

| Point | After the restart | End |
| --- | --- | --- |
| `purge.mid_rewrite`, three places | the record is refused; `purging`, every surface `pending`; the old index part is `published` with its body, or, after the commit, `retired` without it | `managed_complete`; file gone; the surviving record is whole |
| `purge.before_mirror`, three places | the record is refused. Before the commit every surface is `pending`, also when both files are already gone. After it the surfaces are `complete`, but the standby is `pending` | `managed_complete`; both files gone |

No status said more than was done.

**3. A restore over a store that is not empty** (D4 §§14.4, 14.6). The restore job ran as its own process on the stopped instance of `d0a90b4` after its upgrade, with an archive that the earlier build had made. After that archive came one purged deletion of before the upgrade, and a deletion, a tag and a note of after it.

| Job killed at | The next start serves | Second run |
| --- | --- | --- |
| after the safety archive; in the middle and at the end of loading; after the proof; before the exchange | the present store, whole, the new note included; the staging is swept | restores |
| after the exchange; during and after the removal of the replaced store | the restored store, `proven`; what was left of the replaced one is removed | restores again |

The first start after a restore was also killed before the log was applied, after the replay, after the purge and after the restore record. The next start finished each time. In every restored store both deletions held, their files were gone, and both tags refused. The new note was missing, as the restore's warning says; the safety archive was written first.

**Not possible here:** `upmsd` on its socket; the running-instance path (`restore_prepare_live`), where `upmsd` archives and stops itself; the `upms` command around the job; `peer` login of the stage cluster (the probe used loopback with `trust`). **Not fired:** `restore.mid_credential_rename`, which this start did not pass. **Not run:** an unproven restore, `resolve`, `review`, remote targets and physical restores.

**4. The owner's `delete_preview` held against redact, delete, correct and tag** (`cl_races.py`). Held before its own commit: refused `not_found_or_unauthorized` after a redaction, a deletion and a tag. After a correction it showed the old revision, still a valid target, and its confirmation was accepted. Held before the commit of its release: `release_revoked` in all four, with neither text, identity nor token. Every barrier was acknowledged.

**5. Two deletions of one record.** Always one deletion with one tombstone.

| Case | Answers |
| --- | --- |
| Two previews confirmed at once, 4 rounds | one `complete`, one `preview_changed` |
| One token with two requests; one request sent twice | both `complete`, the same deletion |
| Two selections that share one record | one `complete`, the other `preview_changed`; its other record stays |
| Two plans waiting for their hour | the first runs, the second is `cancelled`, `preview_changed` |
| A plan, then an immediate deletion | the plan is `cancelled`, `preview_changed`; the immediate one runs |

Each status stayed true to the end: `managed_complete` or `cancelled`.

## Sections

| Section | State | How |
| --- | --- | --- |
| D4 §5.4 point 1 | conforms | probes above; `upgrade.py`, `upgrade_custody.py` read |
| D4 §5.4 point 3 | F-CL-02; otherwise conforms | probes; `upgrade_fallback.py` read. The check of the log against the store never refused a sound store: 126 stores of `test_deletion` and `test_lifecycle` agreed. The other modules planned for this were not run |
| D4 §5.4 points 2, 4, 5 | conforms | as CK by reading; here also by the stops above |
| D4 §5.4, Serving, earlier programs | F-CL-01 | probe with the real earlier code |
| The image route: `upgrade_source.py`, `upgrade_capture.py`, `upgrade_image.py`, `upgrade_roles.py` | not reachable, by reading | no command calls `prepare_gate_b`, and `installed_reader` always refuses. `upgrade_roles.py` was read in full and `upgrade_source.py` for the most part; the bodies of `upgrade_capture.py` and `upgrade_image.py` were **not compared** |
| D4 §12.6, confirmations | F-CL-03; otherwise conforms | probes 4 and 5 |
| D4 §12.7, a crash at each step | conforms at the two points | probe 2 |
| D4 §14.4, a store that is not empty | conforms as far as run | probe 3 |
| D4 §14.6 | **not run** | only proven restores were made |

## Required answers

- **Material findings.** F-CL-01 and F-CL-02 (`should`). F-CL-03 is a note.
- **Realized results.** Produced and run here: the probes named above, with `cl_old_make.py`, `cl_old_start.py`, `cl_lost.py`, `cl_kit.py`, `cl_purge_crash.py`, `cl_restore.py`, `cl_tcp.py` and `cl_logstore.py`. No result of others was reviewed as evidence.
- **Null envelope.** F-CL-01: the same text and query with this code's worker gave 1, with the earlier worker 0; before any build both gave 0, `unknown`. One run of each in the final form. F-CL-03: nothing was changed between the entry and its decision; the scheduled deletions are the comparison. F-CL-02 compares words and has no null. The restore run without a kill is the control of part 3. No claim rests on a time.
- **More than one variant.** Upgrade: 2 earlier builds. Purge: 2 points with 3 places each. Restore: 1 uninterrupted run and 13 kill points, one of which did not fire. Preview: 2 places with 4 barriers. Double deletions: 9 pairs of 6 kinds. Criterion: is the record refused, is the file gone, and does the answer or status agree with the store. All are reported. For F-CL-01 the sample text was chosen from 16 because the two analyzers differ on it.
- **Faults of my own.** Several probes were corrected and run again: a wrong column for tombstones, a missing configuration step in the restore probe, a wrong greeting for the worker, and a first kill that left the server's session alive (kept as a row above). For short times a third test process ran beside the two that are allowed.
- **Recorded tensions with accepted D1 or D2.** F-CL-03 touches D1 F-53 (a command's target is an exact set): the refusal is on its safe side. No other judgment rests on D1 or D2. D1 1.22, D2 1.18 and `history/SEMANTIC_EVOLUTION.md` were searched by keyword only (upgrade, purge, crash, restore, deletion, containment, tension, serious challenge). Not reached: a full reading of any. Found: none that bears on these findings.
- **Agents.** None were started.
