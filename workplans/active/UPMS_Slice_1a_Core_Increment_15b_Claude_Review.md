# UPMS Slice 1a-core Increment 15b Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), model Opus 5.5 (`claude-opus-5-5`). This is the independent review, from outside the author's family. The author is GPT-6.2 Sol (OpenAI).
- **Harness:** Claude Code, as a read-only subagent. I wrote no files and ran no tests, PostgreSQL or mutants. I used only reading, grep, `sha256sum` and `git log/show/diff`. I did not read any Astra review of 15b.
- **Date:** 24 November 2026.
- **Subject:**
  - `6a8e975..83fef98` in `.dev/wt15b`; HEAD is `613b7939ee1586a71169ce4071cc500b6c313bcf`.
  - `2988e15`, `cf25171` and `613b793` change only `tests/**`, as `git show --stat` shows. I read them as context and found no conflict with 15b.

## 2. Files and hashes checked

The review request itself: `cd822f075fbf414f3036155a7effada454777471d41558d872065c3092054ef6`, which matches.

I compared all 52 rows of the request's table with `sha256sum -c`. **Every hash matches; there are no mismatches.**

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Repairs_Claude_Review.md` | `1d3bcea988bd2237d76dfbbf98236cd52e39fb3d69fef7c25019233c9fa8beef` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Repairs_Astra_Review.md` | `9d4f31becf4d24aa045a6a3049904b1ef54c061d520637f1ac85eba7897e5152` |
| `.dev/runs/s15b/brief.md` | `5faa3243ad6a2a608c117cd947b23043e0090eb1b2a4f25ac33ca1193f213267` |
| `.dev/runs/s15b/report.md` | `ef7d0a3ede483b2f9b3e41d0739bd79c33c1eb8a61483a53ff6110a4db937442` |
| `.dev/runs/s15bf1/brief.md` | `2e61069b0dea30c5d1f4a6083e969b00819187d317b23d995ada2fe2ed9d7e9b` |
| `.dev/runs/s15bf1/report.md` | `e874c4b2a16c939d4bbbb64f2ac4dd02437e956e82bb0506b50a613f6560f5d6` |
| `.dev/wt15b/src/upms/README.md` | `893e7fa4ccfab3c54a9db5c527a0c63f5b0707cfea9e20edd0c88bc0797b1d3d` |
| `.dev/wt15b/src/upms/archive.py` | `d367251151a7d503863ce45a2cda70a6a452a9f8f381bb4c22a9b0e6a1ebeb13` |
| `.dev/wt15b/src/upms/archive_ops.py` | `d443745ee6f150f362d50cc8f116256701d26610116276137743c57254889f89` |
| `.dev/wt15b/src/upms/backup.py` | `b77fe1dd214a921c8e16c8221a1aeb4e7b037d6435b34e8d7ec120a3b49d9c67` |
| `.dev/wt15b/src/upms/capture.py` | `800f09316300f909093075ace95baa4621582f456cc435b093521699c5da62b0` |
| `.dev/wt15b/src/upms/daemon.py` | `25c4dafe98f4c8a0f296b8be80e4249272818202c1b091cf753e35add38498c1` |
| `.dev/wt15b/src/upms/deletion.py` | `16564defbd2dc58b2a873fd499931df49906d538637cba7eb7fd95dfde80ac77` |
| `.dev/wt15b/src/upms/delivery.py` | `17b133892c3dc7f049989e509621275500b60fd29702ae72bb32eff210f36df8` |
| `.dev/wt15b/src/upms/disable_marker.py` | `9101c4456f18bb72a20f8f855077cadbe460eb1811480f9cf26a71d77d879998` |
| `.dev/wt15b/src/upms/keys.py` | `e2488b627dade1e7b6d2511681ac0d328592e6d5f810c873ee3e45b34f0e4f70` |
| `.dev/wt15b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| `.dev/wt15b/src/upms/mirror.py` | `9b71c424b341a93c5908db1c6ddcc994610fb5b23af507e935245eb27fd07626` |
| `.dev/wt15b/src/upms/objectstore.py` | `34d60f9fbe5f34154069c7b7cedba9d33ec9b4e4f6841066693152b3f9fda30d` |
| `.dev/wt15b/src/upms/overview.py` | `fe818bea628d4b2022507f4baa25f409467419286e161b5de1dd4531831adce1` |
| `.dev/wt15b/src/upms/purge.py` | `0b369a30a9659ae70218ca4ae32796eb3f8f71ca517d993ca6f157494a760287` |
| `.dev/wt15b/src/upms/replica.py` | `88caf788105b38c58203a5aacadfe2935ffc94b3cd0f7c23e3a445630ac01b70` |
| `.dev/wt15b/src/upms/replica_backup.py` | `cc650f49e6f25b066e07c500c7de890fdb8194e268bdd63bb041db21f9ca3df1` |
| `.dev/wt15b/src/upms/restore.py` | `26d288a9143696467bd4731d272c3cbd05dd3cd8b061d9e036f32715521943ba` |
| `.dev/wt15b/tests/README.md` | `134c3fc5831faf2f0a51235c9fd237d88d4a26f808df35627d1937004f7529f2` |
| `.dev/wt15b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |
| `.dev/wt15b/tests/pgcluster.py` | `2ba2ac0f17432a81e83966d961f3275070f651c1fd1ae55846c8d89591ba072e` |
| `.dev/wt15b/tests/review_mutants.py` | `22122e3a313e0dbe3ff8239cabbd69f3283491cd6723e2498f92e76151f0b330` |
| `.dev/wt15b/tests/test_overview.py` | `406b5226aad16997cc6afbd6173e57ba5da872463f98d1a8037c8f27b54c8977` |
| `.dev/wt15b/tests/test_replica.py` | `7f27df5b94102f294306c527ec1233775e9b201d5ccda9da7c5bc3dec8bf1016` |
| `.dev/wt15b/tests/review_mutants_result_increment_10a_repair3.md` | `81df8e3664e5cb788cde4b42240bab3563054abffee43c9ab67f4b4fac5272cd` |
| `.dev/wt15b/tests/review_mutants_result_increment_10a_repair3_survivor.md` | `a0875ed48123e7d4fa3ec50715195c31501c877bbf18cc80b3cf0dc72ae1e122` |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a.md` | `7c0981eaaf5540596356fceeb2746fffd0c3f50254429166551f685de5a58730` |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a_rerun.md` | `f722856f4fbbcf9c0d1cf87aba4d8f5e9c5927b6c47cb65715e2b1854d324158` |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a_unix.md` | `a9c53552b66eed9bf0011bdbf21108873fd2a7070528b26059cd1c7fc6c53f77` |
| `.dev/wt15b/tests/review_mutants_result_increments_12_to_14a_unix2.md` | `f31b9bca19f128917794d088741f7d914340d1ae15937f7238bfea47c3b64f2b` |
| `.dev/wt15b/tests/test_deletion.py` | `68a0c629b8bc8eeb1b48343cfc63d8b2c4ba5d0f0afa972a769989dc0d742029` |
| `.dev/wt15b/tests/test_index_e2.py` | `1c3ebd7f93275dac2c1f04286d8308c0a58264c6119a80e7f931c92fbd369e8e` |
| `.dev/wt15b/tests/test_lifecycle.py` | `143d91a778aa30cd6464af6373b81ceb73d6df436956b4f51230d89eb91ac214` |
| `.dev/wt15b/tests/test_session_capture.py` | `214ac950cc17252e9d09fe7be092f1405af7c01550ddd35d5e06a7df6676309f` |
| `.dev/wt15b/src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` |
| `.dev/wt15b/src/upms/logged.py` | `d24f572b3243da9d6b9a5f0496a0942d0382cbbfcaa879b9a9607f24e247cdb9` |
| `.dev/wt15b/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15b/src/upms/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` |

## 3. SERIOUS CHALLENGE

### Disposition of Sol's SC-I15B-01: sustained, routed to D4 and merged with SC-I14AR-C01

**What the authority says:**
- **D4 §15** has two rules:
  - a purged unit's key "is destroyed when the last backup holding it rotates";
  - a superseded version "is destroyed when the last backup holding what it protected rotates".
- **D4 §14.3** requires physical base backups daily and continuous WAL archiving (`archive_timeout = 60 s`) in `replica` mode. **Profile §3.5** binds the same.
- A pending key's wrapped form lives in `canonical.key_inventory`, inside the backed-up PostgreSQL cluster.

**Consequence:**
- Every base and every WAL segment written while the key is `destroy_pending` copies the wrapped form. This includes full-page images of the `key_inventory` page.
- Bases and WAL never stop being produced, so a backup holding the key always exists. The key is therefore never destroyed, and the deletion never reaches `complete`.
- The implementation makes this structural. `replica_backup.py:280` records each WAL segment with `Range(0, position + 1)`. `keys.py:526-531` then treats every segment shipped after the unit's creation as holding it.

**This is real and is not an implementation defect.** It is the physical-backup form of SC-I14AR-C01, with the same root cause in §15. Owner Questions 11, question 9, should be extended to cover it.

**One material addition for the owner.** Option (a) of question 9 ("keeping pending wrapped forms in a store that is not archived") resolves the physical form only if that store is also outside the PostgreSQL cluster whose base backups and WAL are shipped. Moreover, under any resolution, WAL inventory rows need a real lower bound: the positions the segment could actually contain, not 0. Otherwise every later segment still "holds" every earlier key, and destruction still never terminates.

**Safety.** The interim behaviour is on the safe side: no key is destroyed while a recorded physical copy may hold it. No per-unit erasure is claimed anywhere (D4 §15, profile §3.6). Deletion status shows `keys: destroy_pending` and lists the physical copies with their rotation dates. T84's completion is shown only for a fixed set of holding copies, which the README states (I-164, SC-I15B-01). That is acceptable as a stated limit until D4 rules.

### My own

I raise no new SERIOUS CHALLENGE. F-I15B-C01 below is an implementation defect against unambiguous D4 §12.6 text. D4 §14.5 could state explicitly whether a disable stops the secondary from receiving data, but that clarification is not needed to repair the defect.

## 4. Findings

### F-I15B-C01: copies a disabled secondary receives after the disable go unlisted

**Severity:** Medium, conformance. **This is the one blocking finding.**

**Locations:**
- `src/upms/deletion.py:612-621` (`secondary_copies`): `prior = max(disable position)`, then `if prior is None or not any(unit["created"] <= prior ...): return []`.
- `src/upms/keys.py`, the new `inventory_copies` branch (about lines 444-451): `created <= disabled_at`.
- `src/upms/keys.py`, `destroy_retired` (about lines 516-524), which uses `secondary_copies` to hold back destruction.
- Reading I-163: "keeps secondary custody discoverable for units present by the disable revision".

**Requirement.** D4 §12.6 says the surfaces of a deletion include "a disabled or unreachable secondary's standby and mirror, which leave by resynchronization's verified purge or by the owner's attestation". It does not limit them to units that existed at the disable. D2-status asks for "evidence for every live surface on both nodes".

**Why the restriction does not hold.**
- A disable changes nothing at PostgreSQL. `Core.disable` (`replica.py:91-94`) only clears flags and unbinds the KMS member. Disabled transactions run with `SET LOCAL synchronous_commit = local` (`replica.py:101-103`).
- The fixture's standby streams over the slot `upms_fixture` (`tests/pgcluster.py:63-64`), and I-156 notes that the slot is kept.
- A reachable standby therefore keeps receiving every commit made after the disable. That includes new units' canonical rows, their sealed columns and their wrapped data keys.
- The secondary KMS still holds the scope-key versions created before the disable, so it can unwrap those keys.

**Counterexample:**
1. Mode is `replica` and healthy. The owner disables the replica while the secondary is reachable, at position `p_d`.
2. Capture U at a position greater than `p_d`. It streams to the standby asynchronously.
3. The secondary is lost or disconnected for good: decommissioned, stolen or partitioned, as `halt_standby()` does in the fixture.
4. Delete U and purge it. `secondary_copies` returns `[]` because `U.created > p_d`.
   - `_status` adds no standby, mirror or staging surface, since the configuration is disabled and nothing was observed (`deletion.py:736-742`).
   - `inventory_copies` lists no replica copy, and `destroy_retired` does not wait.
5. With no other backups, the deletion reaches `complete`, and U's key is recorded `destroyed`. Meanwhile the lost standby still holds U's wrapped key and sealed rows, and nothing lists them.

**Bounded repair:**
- Change the listing predicate in `secondary_copies`, and the same one in `keys.inventory_copies`. A disabled secondary's copies are listed for a deletion when either of these holds:
  - some unit was created at or before the latest disable (the current rule); or
  - the deletion's purge, or the present moment while it is unpurged, falls after that disable and before the next completed, verified resynchronization.
- Keep the existing exits: verified surfaces from `purge.resynchronized`, or the owner's attestation.
- Optionally, list only `standby` (not `mirror`/`mirror_staging`) for units created after the disable. The mirror receives nothing once `pending_copy` returns `None`.
- Add a BK-5 (r2) variant: disable with the standby reachable, capture Y, halt the standby, delete Y. Three secondary copies (or at least the standby) must stay listed until attestation, and the key must not be destroyed. Add a `c15b_` mutant that restores the `created <= prior` predicate.
- The alternative repair is to stop streaming at the disable and bind listing to the last position streamed. It is harder to make verifiable; I do not recommend it.

### F-I15B-C02: the commit lock is held across work proportional to the store, in `replica` mode

**Severity:** Medium, non-blocking within 15b's scope; it must be repaired before P-10 or any replica deployment.

**Locations:**
- **`daemon.py:213-219`.** `Instance.retry_replica` runs every second (`daemon.py:1370-1373`) and calls `mirror.current` under `committer._commit_lock`.
  - `mirror.current` (`mirror.py:76-88`) calls `make_durable` on every live object.
  - `make_durable` calls `_check_existing` (`objectstore.py:329-363`), which reads each whole object and issues three `fsync` calls.
- **`replica_backup.py`:**
  - lines 157-166: `_send_wal` encrypts and publishes every spooled 16 MiB segment under the lock;
  - lines 169-171: `_finish` copies, hashes and fsyncs the whole sealed base bundle under the lock;
  - lines 213-243: the payload snapshot reads every payload and writes it to a tar under the lock.

**Why it matters.** Every canonical commit takes `_commit_lock` (`committer.py:402`, `:485`).

**Counterexample.** Take a replica-mode store whose mirror holds N objects totalling B bytes.
- Each second, commits block for about B divided by the read rate, plus 3N fsyncs.
- Each day, commits block for the whole payload copy and the bundle publication.
- At a few GB this exceeds core §14.2's serving-block acknowledgement target (≤ 2 s) and sustained-capture figure, which P-10 measures ("barrier acknowledgement (≤ 2 s)").

**Bounded repair:**
- Compute mirror currency without the commit lock, or incrementally: track mirror publication in the write paths, and check existence and size rather than re-reading and re-fsyncing every object.
- For physical backups, defer purge with an archive-style pin. Serialize with a disable through a dedicated lock that the mode switch also takes. Hold `_commit_lock` only for the snapshot statement and the inventory commits.
- Until then, record it as a limit in I-162 and I-164.

### F-I15B-C03: a healthy replica loses its `replica` row during every pending deletion

**Severity:** Low.

**Location:** `mirror.py:85-86`. `current()` returns False if the mirror still holds the object or staging copy of any tombstoned unit.

**Counterexample.** In mode `replica` with archives disabled and everything synchronized, delete a unit.
- Between the tombstone and the purge's mirror removal, `backup_status` shows `replica_synchronized: false`, `replica_core: resynchronizing` and the "no verified off-machine copy" warning. L0 also carries the warning line.
- That gap is up to 24 h, or indefinitely under `purge_failed`.
- Nothing has desynchronized, and this is BK-6's negative-control configuration.

**Repair.** Exclude units whose deletions are still in a live purge state; they are already reported as `purge_debt.mirror_objects`. Require absence only for deletions past `purged_live`, or for tombstones whose deletion was dropped while disabled.

### F-I15B-C04: a replica binding without a mirror acknowledges captures with no mirror copy

**Severity:** Low; it is a fixture flag.

**Locations:** `daemon.py:1571-1576` accepts `--test-replica` without `--test-replica-mirror`. `mirror.pending_copy` (`mirror.py:9-11`) then returns `None` while the replica is active.

**Effect.**
- Captures are acknowledged with no mirror copy, contrary to D4 §8.2 steps 4 and 6.
- It is safe in effect: `Instance.protection` never shows the `replica` row (`daemon.py:223`), and purge stalls (`purge.py:180-181`).

**Repair.** Refuse the combination outside the 15a core fixture, or record it as a fixture-only limit in I-162.

### F-I15B-C05: a disable marker at the replica head does not obstruct the proof

**Severity:** Low; for increment 16.

**Location:** `restore.py`, `prove_replica_head`: `not any(marker["position"] > position ...)`.

**Counterexample.**
1. The replica is disabled at position p.
2. It is re-enabled, and the reconciliation sends entry p, then is interrupted before the re-enable entry.
3. The replica head is now p, equal to the marker's position, while the local log holds commits after p.
4. The marker does not obstruct, so an affirmative attestation proves an incomplete head.

The owner's attestation remains a second witness, so the exposure is narrow.

**Repair.** Use `>=`, since a marker at the head means the head is the disable itself. Add the case to BK-3.

### F-I15B-C06: WAL spooled or kept on the primary while disabled is outside the key inventory

**Severity:** Low; record it as a limit next to SC-I15B-01.

**Locations:**
- `replica_backup.py:121-122`: `tick` returns while the replica is disabled, so `spool_dir` only grows, as I-164 says.
- `replica_backup.py:280`: the coverage `Range(0, pos + 1)`.

**Effect.**
- Spooled plaintext WAL, and the `pg_wal` the slot keeps, hold wrapped unit keys. `destroy_retired` does not see either.
- A key can therefore be recorded `destroyed` while such a segment holds its wrapped form.
- On re-enable that segment ships and is inventoried, and its zero lower bound lists it against the already-destroyed key.

This is consistent with "erasure not claimed", but the inventory's "every recoverable copy" (D4 §15) is not met.

**Repair.**
- Inventory segments when they are spooled (`spool`), or treat a non-empty spool as a hold.
- Give WAL rows real position bounds, which is also needed for SC-I15B-01.

### F-I15B-C07: physical cuts can rotate to zero with no warning

**Severity:** Low.

**Locations:** `replica_backup.py:353-376` (`_rotate`) and `replica_backup.py:228` (`_build`).

**Counterexample.**
1. One live event's primary payload is missing (repair-listed).
2. Every daily `_build` then fails at `instance.store.get`.
3. After 7 days, `_rotate` removes the last bundle.
4. No recovery cut for corruption remains. Only `_log("replica_backup_retry")` reports it, not `upms status`.

**Repair.** Surface the physical-backup failure and the absence of a current cut in status.

### Test and evidence notes (Low, non-blocking)

- **V-16's "WAL gaps ≤ 60 s"** is asserted only by configuration: `tick` requires `archive_timeout = 60`, and the T84 test checks `SHOW archive_timeout`. `test_V16_wal_interval_and_daily_7_day_retention` tests WAL-name coverage, not gaps. `c15b_wal_gap_allowed` mutates completeness of the required WAL, not the gap. I-164 states wall-clock delivery as unrun.
- **V-29's "delay the mirror ack → ack withheld"** is checked at the unit level (`mirror.publish` raises) and by C-2's `mirror.exists` after acknowledgement. No end-to-end test delays the post-commit mirror publish. Deleting `capture.py:211-213` would still be killed, so the ordering is effectively covered.
- **The 24 `c15b_` mutants:**
  - I traced each of these against its intended test, and each would be killed for the stated reason:
    - `c15b_capture_without_mirror_stage`;
    - `c15b_startup_ignores_mirror`;
    - `c15b_ignore_mirror_in_protection`;
    - `c15b_purge_skips_replay`;
    - `c15b_keys_at_next_cut`;
    - `c15b_weekly_base`;
    - `c15b_continuity_*`;
    - `c15b_ack_old_mode`;
    - `c15b_hide_log_conflict`.
  - `c15b_fourteen_day_retention`'s offline kill is a constant assertion. Its T84 kill, from `_rotate` at +7 days, is the meaningful one.
  - None is run yet, and the PASS conditions in the request still apply.

### Answers to the request's §4 questions

1. **Mirror.**
   - In `replica` mode with a bound mirror, a capture cannot be acknowledged before the mirror holds its payload:
     - `mirror.stage` runs inside the committing transaction under the commit lock (`capture.py:690`, and `lifecycle.py:410` under the logged-operation lock);
     - `ensure_published` publishes the mirror copy durably before any return (`capture.py:211-213`).
   - The only exception is F-I15B-C04's fixture binding.
   - Start-up recovers from the mirror with digest-verified copies (`capture.py:250-258`, `mirror.py:46-53`).
   - A copy that is missing on both stores goes to `payload_repairs`, never invented. A conflicting mirror object withdraws protection.
2. **Protection.**
   - The `replica` row requires `core_synchronized` (standby head, authenticated log and KMS equality) and `mirror.current`, in status, `backup_status`, L0 (`overview.py:385-388`) and the manifest (`archive.py:535-538` through `protection_view`).
   - It is withdrawn otherwise. F-I15B-C03 withdraws it too eagerly.
3. **Purge and custody.**
   - `purged_live` in `replica` mode waits for mirror and staging removal, and then for a separate fenced transaction whose admission confirms standby replay (`purge.py:182-191`, `replica.py:118-119`).
   - Copies of units that existed at the disable stay listed until verified resynchronization or attestation.
   - Copies of units created after the disable do not (F-I15B-C01).
4. **Physical backups.**
   - The base, payload and key-inventory snapshots share one `covered_positions` cut.
   - WAL and the bundles are encrypted to a key made durable in the secondary KMS before use (`crypto.py:155-157`).
   - Bases are daily in UTC days, and rotation is at 7 days.
   - Limits: SC-I15B-01, F-I15B-C02, C06 and C07.
5. **SC-I15B-01.** See §3. No erasure is claimed while a copy may exist.
6. **15a follow-ups.** Complete:
   - **N-1:** recorded as a limit in I-158.
   - **N-2 and F-15AR2-A01:** worded as requested in the SC-I15A-01 paragraph.
   - **N-3:** a typed `recovery_log_unavailable{reason: log_conflict}` (`daemon.py:376-381`), `replica_core: log_conflict` (`replica.py:144-145`), and the manual recovery listed as owed.
   - **The `configuration_pending` gap:** mutant `c15b_ack_old_mode`.
7. **`83fef98` is a test defect, not a hidden product change.**
   - With no replica bound, `Instance` sets `committer.replica_protection = None` (`daemon.py:111`), and `test_overview` binds none.
   - So L0 takes the unchanged `backup.protection` path (`overview.py:387-388`). No other 15b change touches page sizing without a replica.
   - The repaired test still checks:
     - that the task key is protected (`stored[4] == budget.task_key`, task absent);
     - that the ledger equals the measured charge;
     - that the legacy spend is counted;
     - that a positive remainder is spent and then refused with `budget_limited`, with no content and no right.
   - **Residual:** the page was at least 862 units in the TCP run, but 319 in Sol's offline probe. That gap stays unexplained and is not attributable to 15b product code. I recommend logging the page's lines once in the next TCP run.
8. **Tests and mutants.** They test what their names claim, with the caveats in the test and evidence notes.
9. **Regression with no replica (the pilot):**
   - `pending_copy` is `None` everywhere.
   - `_step`'s new `purged_position` branch is reachable only from `replica` mode's first pass, and the controller steps only `LIVE_STATES`.
   - `secondary_copies` returns `[]` when no disable exists.
   - `protection`, `inventory_copies` and `destroy_retired` are unchanged in effect.
   - `recover_publishes` now holds the commit lock, but only at start-up.
   - A local `PositionConflict` now returns a typed error instead of an untyped failure.
   - I found no regression.

## 5. Disposition of readings I-161 to I-165

| Reading | Disposition |
| --- | --- |
| I-161 | **Accepted.** Note that the mirror stage is written inside the open canonical transaction, which matters for P-10 latency. |
| I-162 | **Accepted with amendments:** F-I15B-C03 (tombstone check too eager), F-I15B-C02 (cost of the full mirror read under the commit lock) and F-I15B-C04 (core-only binding). |
| I-163 | **Rejected in part.** "Units present by the disable revision" is too narrow while a disabled standby keeps streaming (F-I15B-C01). The purge and standby-replay ordering part is accepted. |
| I-164 | **Accepted as a statement of limits.** Add F-I15B-C02 (the commit lock during the snapshot, WAL shipment and bundle publication), F-I15B-C06 (spool custody and WAL lower bounds) and F-I15B-C07 (rotation to zero cuts without a warning). |
| I-165 | **Accepted as a library decision for increment 16,** with F-I15B-C05's `>=`. |

## Decision

**NO-PASS for increment 15b within its stated scope.**

**The blocking counterexample.** F-I15B-C01 means L-6, BK-5 (r2) and D2-status do not list a disabled secondary's custody of units created after the disable. The concrete sequence: disable with the standby reachable, capture U, lose the secondary, delete U. The deletion then reaches `complete` with no secondary surface listed, and the key is recorded `destroyed`. The repair is bounded: one predicate, shared by `secondary_copies` and `keys.inventory_copies`, plus one test variant and one mutant.

**Everything else is non-blocking.** F-I15B-C02 must be repaired before P-10 or any replica deployment, or recorded as a limit now. F-I15B-C03 to C07 are Low.

**What I checked:**
- every hash in the request;
- the full product diff `6a8e975..83fef98`, plus the 15a replica, committer and logged-operation paths it depends on;
- the 15b tests and all 24 `c15b_` mutants;
- the authority: D4 §§8.2, 12.6, 12.7, 14.2 to 14.5, 15 and 16; core §12.7 and the §14.2 values; evidence rows C-2, T84, D2-status, PURGE-M, T13, V-4, V-16, V-29, BK-3, BK-5 and BK-6; profile §§3.5 and 3.6 and P-2, P-3 and P-10; Owner Questions 11 question 9 and the SC-I14AR-C01 review.

**Scope for the next round.** A round two limited to F-I15B-C01, ideally with C03 and C05, and subject to the request's pending runs and mutant conditions, would be enough for a PASS from me.

## Closing questions

1. **Material findings.** SC-I15B-01 is sustained as a D4 challenge merged with SC-I14AR-C01. It carries the addition that question 9's option (a) must also keep pending wrapped forms out of the physical cluster, and that WAL rows need real lower bounds. F-I15B-C01 is the blocking conformance defect. F-I15B-C02 is a Medium availability defect, a limit for P-10. F-I15B-C03 to C07 and the test notes are Low. I launched no tools or agents beyond read-only shell commands.

2. **Realized results and null envelope.** I ran nothing and prepared no gate evidence. I did review realized results to a limited extent: the TCP failure in `.dev/logs/wt15b_mod1.log` (the `test_overview.py:151` assertion, 390 tests with 1 failure), and partial, in-progress `wt15b_suite1.log` and `wt15b_unix*.log` files that showed no failures so far. I relied on none of them for the decision.
   - **Examined:** product and test source at `613b793` for the 15b diff and its dependencies; the review package's documents; those logs.
   - **Not examined:**
     - any execution behaviour: PostgreSQL streaming after a disable, which I inferred from code and fixture configuration, fsync and scan timings, and the WAL archive command in practice;
     - mutant outcomes;
     - restore code beyond `prove_replica_head`;
     - modules unchanged in 15b, except where cited;
     - the remainder of the full TCP and Unix runs;
     - Astra's 15b review, deliberately.

3. **Variants.** None. I evaluated no analysis, pipeline, model or parameter variants, and made no changes.

4. **D1/D2 authority.** My judgments rest on D3 core 6.29, D4 0.51, evidence 1.53 and profile 0.60, not directly on the D1 formulation or the D2 retrieval method. I searched `history/SEMANTIC_EVOLUTION.md` and the D1 1.22 and D2 1.11 ratification records for recorded tensions on erasure, replica, deletion or key destruction. I also located the references to F-D122-01 and F625-01, which Sol reports as editorial debts. I found no recorded tension bearing on this increment. I did not open F-D122-01 and F625-01 in full, and I could not reach any record outside this repository.
