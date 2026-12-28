# Independent review of piece P42 (lost, unreadable or key gone)

**Verdict: NO-PASS.** SSDP 7.2.1, D4 implementation review by Gemini Helium. Subject: `scratch/P42.diff` and `workplans/active/UPMS_Increment_16c_Boost_P42_Report_2026-12-25.md`. Authority in force: D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13 (core Amendment 1 rules are not in use yet).

P42 repairs most of F-B33-05 to -09 cleanly, and its offer re-preparation logic (`coordination.py`, `label_index.py`) holds up under the concurrency and privacy checks I traced. Three `must` items keep the verdict at **NO-PASS**: one missed path in mirror repair (F-GP42-01), one missed missing-key diagnostic path at owner verification (F-GP42-02), and the blocking file I/O under shared locks that the report itself leaves open (F-GP42-03, matching report F-P42-03).

---

## Summary of brief questions

### 1. Is each finding closed at its cause and on every path?

| Finding | Status | Notes |
| --- | --- | --- |
| **F-B33-05** (consistent I/O & key loss) | **Almost closed** | `capture.py` (`_publish_ref` / `_publish_object` / `expire_uncommitted` suppression), `restore.py` (`_raise_passing`, redaction reissue `OSError`), `deferred_language.py` (`stop` on `key`, `LeaseEnded` mapped to `"lease"`), `objectstore.py` (fresh staging name via `expiry += 1`, `publish(..., repair=True)` replacing unreadable committed files) are all closed. **Gap:** `mirror.copy(..., repair=True)` in `src/upms/mirror.py:53-62` does not catch `OSError` from `destination.make_durable`, so mirror repair still aborts on an unreadable committed mirror file (**F-GP42-01**). |
| **F-B33-06** (saturation, locks, `status`) | **Partly closed** | `deferred_language.py` now admits restricted-note exclusions while all 8 read slots hang. `daemon.py` `status` no longer reads `payload_repairs` files; `recheck_repairs()` runs on the 5-minute staging sweep. **Still open (acknowledged in report):** file I/O under `_commit_lock` / operations' lock (**F-GP42-03**) and `status` calling `mirror.current` (`src/upms/daemon.py:448`, `src/upms/mirror.py:92-102`). |
| **F-B33-07** (offer missing a late vector) | **Closed** | `_prepare_offer` records SHA-256 digests of `serving.a_label.sealed` for permitted readable candidates and the named key; `_offer` re-checks `label_index.stored` under `_commit_lock` and rolls back via `_ComparisonChanged` (not an `UpmsError`, so no idempotency row, result, release, or log entry). Retries up to 5 times, then returns `processing_deferred{reason: comparison_changed}` with nothing stored. |
| **F-B33-08** (owner outage causes) | **Almost closed** | Missing log key (`daemon.py:143`), stopped-instance load (`restore_command.py:714`, with `OSError` falling through to outer `checked`), missing backup key (`physical_restore.py:93`), `live_owner_not_asked` (`physical_restore.py:441-445`), and `upgrade_capture.py` / `upgrade_source.py` / `restore_command.py:38` are covered. **Gap:** `credentials.server_key` (`src/upms/credentials.py:103-107`) raises bare `UpmsError("unauthenticated")` with no `cause="key"` when `SERVER_KEY_SECRET` is absent, erasing `cause=key` in both `_guard_stopped` and `_ask` (**F-GP42-02**). |
| **F-B33-09** (P42's part of tests) | **Almost closed** | Fixed clock added to mirror and contained-repair tests; real file deleted in `test_increment16c6b_db.py`; 8 real hanging reads started sequentially in `test_large_capture_db.py`; stand-in outage tests added in `test_upgrade_image.py`. Missing test cuts for F-GP42-01 and F-GP42-02 are noted under those findings; minor diff/report issues are listed as F-GP42-04 and F-GP42-05. |

### 2. The offer that is prepared again

I checked `_prepare_offer`, `_offer`, `record`, `_record_prepared` (`src/upms/coordination.py:483-666`), `label_index.stored` (`src/upms/label_index.py:215-224`), `embedding.request_vector` (`src/upms/embedding.py:234-266`), and `Committer._commit` (`src/upms/committer.py:755-825`).

- **Wrong or incomplete answer:** `_prepare_offer` reads `compared` from the same `REPEATABLE READ` snapshot that loaded each vector (`known` in snapshot 1, `rows` in snapshot 2; merging with `**compared` on the right preserves snapshot 1's digest for `known` if it also appears in `rows`). `key_registry_entry` rows are immutable (`revision_id == key_id`, labels never updated in place). A candidate that was hidden or ineligible at prepare time and becomes readable and permitted before commit is absent from `compared` and triggers `_ComparisonChanged`. A newly published vector for `known` (initially recorded as `{known.revision: None}`) also triggers `_ComparisonChanged`. If caller-label inference fails, `compared` is `None` and the offer records `criteria_unevaluated` without looping.
- **Repeated effect:** `_ComparisonChanged` is not an `UpmsError`. When `apply(txn)` raises it inside `Committer._commit`, the transaction rolls back with no `idempotency`, `result_record`, `record`, log entry, or release record, and nothing is passed to delivery or allowance accounting. After 5 tries, `processing_deferred{reason: comparison_changed}` is returned through `_refusal` with no stored result.
- **Lock or slot held too long:** `_commit_lock` is released on every `_ComparisonChanged` before the next `_prepare_offer`. Each try enters and leaves the ordinary processing slot around `embedding.request_vector` (up to 1 s per try, so up to 5 s total before deferring). A timeout returns `compared=None` and does not loop.
- **Hidden-note leak:** `_open_rows` and `load_key` filter by the caller's read rights in both `_prepare_offer` and `_offer`. A hidden candidate is never placed in `compared` or `keys`, and `label_index.stored` never opens a sealed row and checks `permitted`. A revoked candidate disappears from `rows` before the commit check. The final refusal carries no counts, revisions, or candidate names.

I found no defect in the retry loop. (As the report already notes, if an offer commits while a vector is absent and the vector arrives before a retry of the same request ID, the repeat recomputes `stored_vector_unavailable` at release time and drops the warning; that is tracked in question 1 below.)

### 3. Does any new cause or changed answer reach a non-owner client or change a stored result?

- `kms`, `key`, and `io_error` appear only on owner CLI/startup paths (`daemon.py:143`, `restore_command.py:38,714,722`, `restore.py:391`, `physical_restore.py:441,445`, `upgrade_capture.py:472,608`, `upgrade_source.py:318,432`, and `errors.restore_diagnostic`).
- External authentication boundaries stay uniform: `Authenticator.authenticate` (`src/upms/credentials.py:265-268`), `Authenticator.holds` (`src/upms/credentials.py:256-259`), `restore.owner_entry` (`src/upms/restore.py:1164-1167`), and `_backup_reauthenticate` (`src/upms/daemon.py:988-996`) strip causes and return bare `unauthenticated` or `forbidden{reason: reauthentication_required}`.
- On a non-owner read (`src/upms/reads.py:242`), `_publish_ref` now turns a raw `OSError` into typed `payload_unavailable{reason: payload_io}`, matching `lexical.py:286`; it is not stored.
- `processing_deferred{reason: comparison_changed}` can reach an agent client on `record_coordination`; it is retryable, content-free, and not stored.
- In `deferred_language.py`, `reason` (`"key"`, `"lease"`) is not written to any canonical table (`_record` stores only the outcome).

### 4. Can the owner's repair replace a good file or write text of a deleted note?

- **Good file:** In `src/upms/objectstore.py:327-339`, `repair=True` calls `os.replace(tmp, staged.unit)` only after `os.link` fails with `FileExistsError` and `_check_existing` raises `ObjectConflict` or `OSError`. Before reaching `os.link`, `publish` already checked `len(data) == staged.size` and `_digest(data) == staged.digest` and `fsync`ed `tmp`. If `_check_existing` fails with `OSError` on `os.fsync(fd)` or `os.fsync(shard)` after the existing good file's digest already matched, `os.replace` swaps in a freshly `fsync`ed copy of the **exact same verified bytes** (reproduced in Probe B below). If the existing file has different bytes (`ObjectConflict`), it is replaced with the canonical digest verified against `canonical.event.payload_ref` and the archive manifest (`restore_command.py:394-400`). Non-repair publications still leave an existing unreadable or conflicting file untouched.
- **Deleted note:** All callers pass `repair=True` only from `restore_command.repair_payloads` (`src/upms/restore_command.py:408,411`), which holds `instance.committer._commit_lock` while reading `mirror.live_references(conn, cfg.tenant)` (excluding tombstones on both `revision_id` and `logical_id`). Because canonical deletions commit under `_commit_lock`, no deletion can commit between that query and `publish(..., repair=True)` or `mirror.copy(..., repair=True)`. (A note deleted after startup is filtered out by `live_references`.)
- **Minor edge case:** If the committed file disappears between `os.link` raising `FileExistsError` and `_check_existing`'s `os.open`, `_check_existing` raises `ObjectUnavailable("staged_missing")`, which is not caught by `except (ObjectConflict, OSError):` (reproduced in Probe C). That fails safely without writing wrong bytes or a deleted note.

### 5. Is choice B sound under D4 §§7, 12.6 and 13.2, and is it the smallest sound repair?

**Yes, B is sound and is the smallest sound repair** under ratified D4 §§7, 12.6 and 13.2:
- **§7:** Doing reads and hashing outside the lock alters no authorization check or disclosure.
- **§12.6:** Re-checking `_live_payload` (no tombstone on `revision_id` or `logical_id`) inside `_commit_lock` immediately before `os.link` / `os.replace` preserves the deletion guarantee; choice A can leave a deleted note's file on disk across a crash, and choice C lets an abandoned write thread publish after a deletion commits.
- **§13.2:** Moving long reads, hashing, and temporary-file writes/fsyncs off `_commit_lock` stops a slow or hanging read from blocking barrier commits and their 2 s target (while D leaves F-B33-06 open). As the report states, a hang in the filesystem metadata journal during the final `os.link`/`os.replace` or directory `fsync` can still block.

**Exact points B must bind** between the off-lock prepare/verify phase and the in-lock commit step:
1. **Canonical identity and ref:** Re-read `_live_payload(conn, tenant, revision_id)` under `_commit_lock` and require exact equality with the prepared `(unit, digest, run)` (and no tombstone on `revision_id` or `logical_id`).
2. **Verified file identity (fd/inode):** Write to a unique `.tmp.<unit>.<token>` in the shard directory (`O_CREAT | O_EXCL | O_NOFOLLOW`), verify size and SHA-256 against `digest` on that file descriptor, `os.fsync` it off-lock, and verify `os.samestat` against the kept open fd when linking/replacing inside `_commit_lock` so a concurrent swap or symlink cannot intervene.
3. **Store and shard binding:** Call `store.check_available()` (and `secondary.check_available()` for mirror work) and confirm the shard directory fd still matches `self._objects`.
4. **No-clobber vs. repair authority:** Keep `os.link` (put-if-absent) for ordinary publication (`ensure_published`, `publish_live`, `recover_publishes`); permit `os.replace` only when `repair=True`, and in `repair_payloads` re-check `instance.payload_repairs.get(revision) == ref` under `_commit_lock` before replacing.
5. **Mirror configuration binding:** Re-read `mirror.pending_copy(committer)` inside `_commit_lock` and confirm it refers to the same secondary store (`samestat` / `check_available`) as the off-lock prepare step; if disabled or detached meanwhile, skip rather than writing to it.
6. **Abort cleanup:** If any in-lock check fails (deleted, tombstoned, ref/repair-list/mirror changed), unlink the owned `.tmp.*` file without linking, replacing, or syncing the shard.
7. **Acknowledge/clear ordering:** Acknowledge `ensure_published`, discard from `self.unpublished`, or remove from `payload_repairs` only after the link/replace and shard directory `fsync` succeed.
8. **`publish_live` lock change:** Replace `publish_live`'s reliance on the operations' lock with the same `_commit_lock` re-check of `_live_payload`, so moving its I/O off the operations' lock cannot race with deletion.

### 6. The report's three questions for the text

None of the three is already answered by ratified D4:
1. **D4 §12.1 (keep first `stored_vector_unavailable` on retry):** Not answered by D4 §12.1 or Amendment 13 Text S (`§6.2`). Text S requires delivering the *recorded* result under current release rules; only the non-ratified reading `I-199` currently chooses to recompute `stored_vector_unavailable` at release time so hidden candidates cannot leak through stored history.
2. **D4 §18 (`comparison_changed` as a `processing_deferred` reason):** Not answered. D4 §18 lists `processing_deferred` only for queue saturation (§16) and enumerates no reasons (Amendment 9 A2 added reasons only for `payload_unavailable`). Only `I-188` (not ratified D4) names `comparison_changed`.
3. **D4 §21 (repair list up to five minutes old):** Not answered. D4 §8.2 item 7 says startup lists unavailable payloads for repair, and §21 gives no freshness bound for `status.payload_repairs`. Note also that because `recheck_repairs()` runs inside the same 5-minute sweep after `expire_uncommitted()`, a hanging read in either step stalls the list beyond five minutes.

---

## Findings

### F-GP42-01 · must · Medium · Mirror repair still fails with raw `OSError` on an unreadable committed file

- **Where:** `src/upms/mirror.py:53-63` (called from `src/upms/restore_command.py:411`).
- **Case:** The owner runs `upms restore repair-payloads` while the replica mirror has a committed file under `unit` that raises `OSError` (for example `EIO`) when read. `repair_payloads` repairs the primary and then calls `mirror.copy(instance.store, secondary, unit, digest, run, repair=True)`. `mirror.copy` calls `destination.make_durable(unit, digest)` and catches `ObjectUnavailable` and `ObjectConflict` (when `repair=True`), **not** `OSError`. So `mirror.copy` raises raw `OSError` and never reaches `destination.publish(staged, repair=True)`, even though P42 updated `objectstore.publish(..., repair=True)` specifically for this case.
- **Evidence:** Reproduced in Probe 1 (`PROBE1: FAILED raw OSError errno=5 Input/output error`). Note that `tests/test_objectstore.py:100` exercises `store.publish(..., repair=True)` directly, not `mirror.copy(..., repair=True)`.
- **Smallest repair:** In `src/upms/mirror.py:57`, change `except ObjectConflict:` to `except (ObjectConflict, OSError):` (keeping `if not repair: raise`, so non-repair callers `capture.py:314,325` preserve put-if-absent/no-clobber semantics). Add a regression check in `tests/test_replica.py` calling `mirror.copy(..., repair=True)` when `destination.make_durable` raises `OSError`.

### F-GP42-02 · must · Medium · Missing server key still drops `cause=key` at both owner-verification paths

- **Where:** `src/upms/credentials.py:103-107`, called by `src/upms/restore_command.py:717` (`_guard_stopped`) and `src/upms/restore_command.py:441` (`_replaced_instance` → `src/upms/restore.py:387-391` `_ask`).
- **Case:** The key store answers normally, but `upms/server_key` is absent or JSON `null` (`kms.get_secret` returns `None`). `credentials.server_key(kms)` raises `UpmsError("unauthenticated")` with no `cause` field. Both `_guard_stopped` and `_ask` build the owner diagnostic with `**crypto.outage(error)`, which returns `{}` for a bare `UpmsError("unauthenticated")`. So both return `forbidden{reason: reauthentication_required}` with **no `cause=key`**, contradicting F-B33-08 and the P42 report's claim that `key` appears at the owner's verification there and before a surviving log.
- **Evidence:** Reasoned from the code paths above, plus Probe A confirming `crypto.outage(UpmsError("unauthenticated")) == {}` and `crypto.outage(UpmsError("unauthenticated", cause="key")) == {'cause': 'key'}`. (`tests/test_restore_assembly.py:194` tested only `KmsUnavailable` at owner verification, not `get_secret -> None`.)
- **Smallest repair:** In `src/upms/credentials.py:106`, raise `UpmsError("unauthenticated", cause="key")`. I checked all callers of `credentials.server_key`: `Authenticator.authenticate` (`credentials.py:266`), `Authenticator.holds` (`credentials.py:257`), and `restore.owner_entry` (`restore.py:1165`) all catch `UpmsError` and discard `cause`, so no non-owner client learns it. Add missing-server-key assertions for both `_guard_stopped` and `_ask` in `tests/test_restore_assembly.py`.

### F-GP42-03 · must · Medium · Blocking file work remains under `_commit_lock` and the operations' lock (and `status` reads mirror files)

- **Where:** `src/upms/capture.py:245-254, 257-263, 297-331`; `src/upms/restore_command.py:381-416`; `src/upms/lifecycle.py:548-559`; `src/upms/daemon.py:448` / `src/upms/mirror.py:92-102`.
- **Case:** A hanging read or write in `ensure_published`, `recover_publishes`, `expire_uncommitted`, `repair_payloads`, or `publish_live` blocks all commits or logged operations; in replica mode, `upms status` still calls `mirror.current`, which reads every live mirror payload synchronously.
- **Evidence:** Reasoned from code; already acknowledged in the P42 report as "Not done" and F-P42-03.
- **Smallest repair:** Implement choice B as a separate piece, binding the eight points listed under question 5 above, and have `status` report the mirror task's last observed state instead of reading mirror payloads synchronously.

### F-GP42-04 · limit · Low · `recheck_repairs` checks only the primary store and shares the staging sweep with `expire_uncommitted`

- **Where:** `src/upms/daemon.py:413-419, 2465-2468` and `src/upms/restore_command.py:384,415`.
- **Case:** At startup (`capture.py:310-317`), a revision whose primary copy failed and whose mirror recovery also failed is listed in `payload_repairs`. If the primary later becomes readable while the mirror is still missing or broken, `recheck_repairs()` checks only `self.store.get(unit, digest)` and removes the revision from `payload_repairs` (though `status.protection` still calls `mirror.current`). Separately, a concurrent `repair_payloads` call writes back a snapshot `remaining = dict(instance.payload_repairs)`, which can briefly re-add a revision popped by `recheck_repairs()` until the next 5-minute sweep. And if a listed file hangs in `recheck_repairs()`, it stalls `publish_waiting`, `expire_uncommitted`, `expire_stages`, and later rechecks (the hang effect is already noted in the report).
- **Evidence:** Reasoned from code.
- **Smallest repair:** Record the limitation in `I-109` / D4 §21, or update `recheck_repairs` to check any active mirror (and pop/merge atomically under a small dedicated dict lock, never a disk-waiting lock).

### F-GP42-05 · wish · Low · Duplicate test hunks in `scratch/P42.diff` and two hash mismatches in the report

- **Where:** `scratch/P42.diff` (lines around the `tests/test_objectstore.py` hunk) and `workplans/active/UPMS_Increment_16c_Boost_P42_Report_2026-12-25.md` ("Changed files" table).
- **Case:** `scratch/P42.diff` contains two consecutive identical copies of `test_p42_a_copy_of_the_same_second_gets_a_name_of_its_own` and `test_p42_a_repair_replaces_a_committed_file_that_cannot_be_read` in `tests/test_objectstore.py`. In the merged workspace itself, `tests/test_objectstore.py` has only one copy of each (`lines 92, 100`). All 12 `src/upms/` SHA-256 hashes and 11 of 13 `tests/` hashes match the report; `tests/test_objectstore.py` (`366c289f...` vs. reported `a140b047...`) and `tests/test_replica.py` (`3292103a...` vs. reported `85cb73c6...`) differ in this merged export (the `test_replica.py` P42 change at line 1862 is present and clean).
- **Evidence:** Reproduced by `sha256sum` and `grep -n "def test_p42"`.
- **Smallest repair:** Note the export/hash difference in the merge record if this diff is archived as review evidence.

---

## Files read, checks run, and what I did not examine

- **Read:** `scratch/P42.diff`; `workplans/active/UPMS_Increment_16c_Boost_P42_Report_2026-12-25.md`; `workplans/active/UPMS_Increment_16c_Boost_P37R3_Sol_Review_2026-12-25.md`; `workplans/active/UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md`; `workplans/active/UPMS_Owner_Ratification_D4_0_85_Amendment_13_2026-12-25.md`; `workplans/active/UPMS_D4_0_85_Amendment_12_Draft_8_2026-12-25.md`; relevant sections of `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` (§§7, 8.2–8.4, 12.1–12.2, 12.6–12.7, 13.1–13.3, 15–16, 18–22); relevant sections of `src/upms/objectstore.py`, `capture.py`, `lifecycle.py`, `mirror.py`, `restore_command.py`, `restore.py`, `deferred_language.py`, `lexical.py`, `index_jobs.py`, `errors.py`, `crypto.py`, `credentials.py`, `coordination.py`, `label_index.py`, `committer.py`, `physical_restore.py`, `daemon.py`, `upgrade_capture.py`, `reads.py`, `cli.py`, `embedding.py`, `tests/test_objectstore.py`, and `tests/test_replica.py`.
- **Targeted searches:** `grep` across `src/upms/` for `repair=True`, `mirror.copy`, `payload_io`, `ScopeKeyAbsent`, `OUTAGE_CAUSES`, `outage(`, `recheck_repairs`, `payload_repairs`, `checked`, `recovery_profile_unavailable`, `_refuse(`, `_publish_ref`, `ensure_published`, `publish_live`, `recover_publishes`, `expire_uncommitted`, `reason="key"`, `owner_entry(`, `restore_diagnostic`, `server_key(`, `LocalKeyStore(`, `startup_error`, `coordination.record(`, `key_registry_entry`, `processing_deferred`, `repair_payloads`, `schema_unsupported`, `upgrade_capture`, `upgrade_source`; `grep` across Amendments 4, 8, 9, 10, and 12 for Q6 terms.
- **Commands / probes run:** `sha256sum` on all 25 files listed in the report; one stdlib probe for `mirror.copy(..., repair=True)` hitting `OSError(5)` (reproduced **F-GP42-01**); one stdlib probe for `crypto.outage` on `UpmsError("unauthenticated")` with and without `cause="key"` (supported **F-GP42-02**), `objectstore.publish(..., repair=True)` when `os.fsync` fails on a matching good file (replaced with identical bytes), and `objectstore.publish(..., repair=True)` when the committed file disappears between `os.link` and `os.open` (`ObjectUnavailable: staged_missing`).
- **Did not run / examine:** No test modules or suites, no mutants, no database-backed probes (`psycopg` is absent in the system Python here), no Unix-socket/daemon/image round trips, no `ops-draft/upms-luks.sh`, no files outside the disposable workspace (aside from temporary probe directories). The review of `coordination.py`, `deferred_language.py`, `restore.py`, `restore_command.py`, `daemon.py`, `upgrade_capture.py`, `upgrade_source.py`, and `physical_restore.py` is by code reading and targeted probes only.

---

## Required closing answers

- **Material findings:** F-GP42-01 (`must`, Medium, reproduced), F-GP42-02 (`must`, Medium, reasoned + `crypto.outage` probe), and F-GP42-03 (`must`, Medium, reasoned, matching open report F-P42-03), plus limit F-GP42-04 and wish F-GP42-05. I launched no agents.
- **Realized results / gate evidence:** No gate evidence was prepared and no benchmark, quality, or timing results were produced or reviewed. I ran only two short stdlib fault probes on temporary directories. Null envelope: examined code in `src/upms/` and two local `ObjectStore` probes; did not examine real owner data, real KMS or disk failures, PostgreSQL transactions, Unix-socket daemon behavior, `test_upgrade_image` round trips, `test_gateb_routing`, physical restore, standby/replica qualification, or any full test module or mutant run.
- **Variants evaluated:** None. I evaluated only the provided P42 code and diff (one state per check) and proposed no competing product variants.
- **Accepted authority tensions:** I searched D4 0.85 (§§7, 8.2, 12.1, 12.6, 13.2, 15, 16, 18, 21), Amendment 12 draft 8, Amendment 13 draft 7 (with ratification D-225), and targeted terms in Amendments 4, 8, 9, and 10, alongside the P37R3 Sol review. I could not reach external issues, other branches, Git history, or private discussions. I found no new contradiction in accepted authority beyond what P37R3 already recorded (F-B33-01 parked for Amendment 14, and F-B33-07's bearing on D1 F-46/F-49); the report's three text questions (D4 §§12.1, 18, 21) remain unanswered in ratified D4.
