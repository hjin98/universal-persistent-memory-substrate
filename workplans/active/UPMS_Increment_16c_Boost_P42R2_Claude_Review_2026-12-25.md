# P42R2 file durability, second copy, publication: Claude review · NO-PASS

SSDP 7.2.1 · Reviewer: a Claude agent. Code and tests: Codex. The merged tree was reviewed, with the diff of the piece against F68. Measure: core 6.34, D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. The ratified amendments change nothing in the protection statement.

The file work holds: binding checks, generation, repair list, typed refusals. Three things must change: the statement of the second copy, the condition under which a check counts, and one lost publication.

## Findings

**F-RP42R2-01 · must · The statement never returns to `replica`.** `daemon.py`, `Instance.protection` (always `replica_unknown=True`, never `replica_synchronized`); `backup.py`, `protection` (row `unknown`, warning `replica_protection_unknown`).
- *For the user:* with a healthy second copy and no archive, status says "unknown", and every session start carries a backup warning that nothing can clear. A warning that is always there hides the real one.
- *How known:* the texts under question a, the code, and the changed assertions of `test_BK6_healthy_replica_with_no_archives_has_no_L0_warning`.
- *Repair:* under question a.

**F-RP42R2-02 · must · A check of the second copy counts only if nothing was committed while it ran.** `daemon.py`, `retry_replica`, `same_cut` (`Standby.head(conn, tenant) == head` and `log.frontier == frontier`).
- *What goes wrong:* `head` is read before all mirror files are hashed and synchronized. Any commit until the end discards the pass: captures, index jobs and other internal commits all move that position. The next pass starts again from nothing. While work goes on, no check is recorded, the resynchronization after a disable is never recorded, and the disabled copies stay listed for a deletion, which then cannot complete. An old observation also stays in place, even if the new pass found damage.
- *How known:* a probe on the real store and database, with the replica core simulated and one capture during each look. Six passes: no observation, no resynchronization recorded. Two quiet passes: both recorded. One look cost about 0.85 ms per text here, so about 8 s for 10,000 texts (extrapolated). F68 required only that no disable came between.
- *Against:* D4 §14.5, "The statement returns to `replica` only when resynchronization completes", and C-14.5-3. No text asks for a standstill.
- *Repair:* under the lock, require the same generation, the same window and a head at or after the observed one. Drop the two equalities. Let a deletion exit only if its `purged_position` is not after the observed position. Later commits need no new look: a commit is acknowledged only when the second copy has it, and a purged text gets no new name. `test_p42r2_resync_requires_the_same_canonical_cut_and_leaves_newly_disabled_copies` and the mutant `p42r2_stale_canonical_cut_verifies` fix the wrong condition and must change. Keep the test's second half, on the disable.

**F-RP42R2-03 · must · A completed correction can stay unpublished until a restart (F-B40-07 is still open).** `logged.py`, `_resolve` and `_resolve_before`; `lifecycle.py`, `publish_completed` and `finish`.
- *What goes wrong:* the correction commits, its decision is written to the log, and the write reports an error. `_resolve` raises before the text is queued. The next request finds the decision, so no later pass looks at the entry again. The worker reads only the queue. A client that does not repeat its request leaves the text staged.
- *Consequence:* the text is not lost. The stage is protected, and a read, a repeat of the request or a start publishes it. But archives read only the published object: until then every archive fails with `archive_failed{incomplete, payloads}`. With the second copy enabled, its task finds and publishes the text.
- *How known:* a probe on the daemon. Refusal `recovery_log_unavailable`, decision `commit`, a later change committed, then three rounds of the worker: queue empty, object absent, the archive's read fails. The recovery at start publishes it. The same holds when the request's own decision write fails, not only for a later request.
- *Repair:* in `_resolve`, queue the replacement and set the event as soon as the canonical commit stands, before `_decide`, in both branches (new commit and stored row). Drop the queueing in `_resolve_before`. `finish` already takes the text off the queue. Its database check of the reference stays the guard against deleted texts.

**F-RP42R2-04 · should · The removal of deleted texts from the second copy now holds the commit lock for the whole list.** `daemon.py`, `retry_replica`, `with self.committer._commit_lock: ... mirror.purge(secondary, mirror.tombstones(conn, tenant))`.
- *What goes wrong:* every tombstone the instance ever had is passed at once, with a directory listing and synchronization per shard. Captures wait. It repeats each second while the copy is unhealthy, for example while one text is missing in both stores. F68 held no lock here. The report names purge lock costs as remaining and does not say that this one is new. Known from the code, not measured.
- *Repair:* keep the generation check, but take the lock per small batch (`ObjectStore.purge` is written for one batch), and pass only units that `has_copy` finds.

**F-RP42R2-05 · limit · The publication worker has no pause after a failure.** `daemon.py`, `_publish_payloads`; `lifecycle.py`, `retry_publication`. A text that cannot be published is tried every second, with a database connection and a log line each time (about 86,000 lines a day, content-free). Before, it was every staging interval. An error outside the three caught kinds also ends the round, so texts behind it can wait. *Repair:* wait longer after a failed round, and catch per text.

**F-RP42R2-06 · limit · The report does not name the conflict.** It calls F-B39-03 valid and turns the healthy control of BK-6 from "no warning" into "warning", without saying that this contradicts the evidence row. That was a question for the owner of the text, not a test edit. It also does not list `test_BK6_marker_targets_stay_exclusive_through_archive_rotation`, which fails.

## Question a: which statement do the texts support?

**`replica`, when the last complete check succeeded and nothing since then has ended it. Otherwise the weaker row: archive, declared or `none`. An `unknown` row for the second copy has no support.** The words relied on:
- Core §12.7: "The instance always states its protection, derived from the enabled methods and their **last verified success**". Its table gives "Online replica" the entry "Nothing acknowledged (§14.2)". A statement based on a past check is therefore what the text asks for.
- Core §12.7 on the warning line: "in three cases". A replica whose last check is past is none of them. The first case requires that "no online replica is enabled".
- Core §12.7 on re-enabling: it "resynchronizes the replica before the statement changes back". So it does change back.
- D4 §14.5: "The statement returns to `replica` only when resynchronization completes", and "the replica counts only while it is synchronized".
- D4 R-10: without the replica "the protection statement states the archive or `none` row instead". This names the row for the unverified state.
- BK-6: "Each statement matches its core §12.7 row"; the warning appears "exactly in the warned cases" and "is absent in the negative control", which is "mode `replica`, healthy, with archives disabled"; "the statement returns to `replica` only after synchronization completes".

The table's only "Unknown to UPMS" belongs to declared folders. F-B39-03 was right on two points, and both stay: the age must be shown, and custody must not be recorded from an old look. Its "unknown effective state" goes beyond the texts. Damage to the second copy between two checks remains possible, and the shown time discloses it. No SERIOUS CHALLENGE is due: the texts agree with each other.

**Smallest repair** (not built or run):
1. `Instance.protection`: pass `replica_synchronized=True` if the observation is eligible as now (same generation, no later disable, ended by `at`) and `verified`, and the replica is active with its key store ready, with no pending start-up, replay, configuration change, log conflict or unsent log entry. On `status` and `backup status`, the live core check must also say `core_synchronized`.
2. A failed pass ends the claim. `_retry_replica` now only logs the error, and the old `verified` stays. Mark it `incomplete` there. Without this, session start and archives, which make no live check, would go on saying `replica` in an outage.
3. `backup.protection`: remove `replica_unknown`, the row `unknown` and the fourth warning. Always return `replica_observation` when there is one, and put its time in the text: "nothing acknowledged (last checked ⟨started_at⟩)".
4. `check_manifest`: admit the observation beside the row `replica`, and drop `unknown`. The bounds on time and position stay. Correct README I-162.
5. F-RP42R2-02 is needed as well. Otherwise the statement would rest on ever older checks under steady work.

**The tests.** `test_BK6_marker_targets_...` is right as it stands: its second copy has no payload mirror at first, so `none` with `no_verified_off_machine_copy` is due. Its later part and `test_BK6_healthy_replica_...` must again expect `replica` and no warning, now with the observation's time. The other new `unknown` assertions in `test_replica.py` and `test_deletion.py` go back to `none` or `replica`. `test_p42r2_local_archive_carries_only_a_past_replica_check` should expect `replica` with the time of the check. The mutant `p42r2_observation_is_live` plants what the texts ask for and must go. Plant instead: a failed pass, or a disable, leaves the claim standing.

## Question b: waiting texts

- **Lock and join:** right. `_settle(request_id)` runs under the operations' lock before the lookup, and publication runs outside both locks.
- **Lost wake-up:** harmless. The worker looks each second.
- **After a failure of the worker:** the text stays queued and is tried again (F-RP42R2-05).
- **Shutdown:** the queue is lost, the stage is protected, and the next start publishes every live reference. The archive at an orderly shutdown does not wait for the queue and can fail once on such a text.
- **Without a daemon:** `resolve_unresolved` publishes by itself, and an opened restore goes through `Instance.start` before the workers start. No gap found.
- **The one gap** is F-RP42R2-03.

## Question c: the generation

- **Capture refused:** a mirror error of a retired generation no longer refuses. If the replica is re-enabled between a capture's commit and its publication, the request owes a copy that was never staged there. It gets `replica_unavailable` until the task has copied the text, and a repeat then succeeds. This is the outage rule of D4 §14.3, not a loss.
- **Copy unlisted for a deletion:** none found. A name is given only under the commit lock with the generation checked, and the list uses the disable and resynchronization positions, not the counter in memory.
- **Failed enabling:** the mode is read again from the committed configuration. The counter rises only when an active replica is disabled, which is enough.
- **Deletion that never completes:** yes, by F-RP42R2-02 under steady commits.

## The four general questions

1. F-B39-01, -02, -04 and -10 are repaired at the cause on the paths read. F-B39-05 is repaired, with the gap of F-RP42R2-03. F-B39-03 is repaired for custody and overshoots for the statement. The report names F-B39-06 and -08 as open.
2. Weakened: the truth of the statement (01), completion of deletions (02), commit latency (04). The changed BK-6 test demands what the text forbids. No weakening found in rights, content-free logs or restore.
3. The new file, generation, repair-list and typed-refusal tests fail for the fault they name, by reading. The same-cut test and the observation mutant hold wrong conditions.
4. Can go: `replica_unknown` and its row, warning and line; the second `Standby.head` comparison in `protection` on the status paths, which run in one snapshot and always compare equal.

## Limits of this review

- **Run:** two probes in the sandbox over TCP, one test process at a time, no mutants. The replica core was simulated in the second. **Read, not repeated:** the f70a logs. They ran on the merge before this tree. `test_replica` has the one BK-6 failure. `test_increment16c6c_db` has one error, in `test_X26_W13_...`, whose test in this tree already expects the typed refusal; that version was not run here.
- **Not checked:** a real second machine, log endpoint or KMS fault; power loss; the real cost at scale; the mutant catalogue beyond the entries of this piece; the proposed repairs.
- D1 and D2 were not relied on.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `scratch/P42R2.diff` | `792db1baab0a7556920be057139d036576c6bea74d483f51099849c77014f05f` |
| `workplans/active/UPMS_Increment_16c_Boost_P42R2_Report_2026-12-25.md` | `828f77ef9662b2ad9bc035822d383089dbcc559b09eedbee2410098d28eb1d71` |
| `src/upms/README.md` | `bfa665cb9cb952ede01ff13ce4e665d33a291b206e5fbe7748ef591b46a6f817` |
| `src/upms/archive.py` | `63eedcf0d0e7a6e87cff344f30f3d82d833a81c82b9afbb48028f7d75ef742dd` |
| `src/upms/backup.py` | `63592971ce73ef0a4764079ae64165f2e2fc175860b139fb1b2ebb9e797027ab` |
| `src/upms/capture.py` | `faed169598d0ae7eff5f062670f6ed353ab842e8be3b151d739167f1d11973d7` |
| `src/upms/daemon.py` | `5bfacb0c0a5581d0f665244934f77a2f689cc8183d0540bf5db5308d06b0d6a8` |
| `src/upms/lifecycle.py` | `82795026498e4d8520ba2734fc365c134f729419d6b6bff2a870055a45e60001` |
| `src/upms/logged.py` | `2966bbb68a52dc311933c2aa827dbc7df1a7747a21a0b15c383761901f5eb13d` |
| `src/upms/mirror.py` | `81e8472260db71c47dcc40a2f392b84ae8b880ec53e362f01bc1f221d70c90b5` |
| `src/upms/objectstore.py` | `e0a2392467726c82a69c7e39a0ad63b0e7ac067649599eb1b2efd99c840150a8` |
| `src/upms/purge.py` | `72c9ef8ebcc7e083c8418384927f061c4428e51c07e3cd17685e99a1edf66fff` |
| `src/upms/reads.py` | `80df4d916b7a7160b0dacfebc4ea9ed4197a50b40a74cfcbdfd62c2692795ced` |
| `src/upms/recovery_log.py` | `52ef29d0ca5a0c83c755bf3086558ac2978eda8b42517ed8f03f790b97110989` |
| `src/upms/replica.py` | `ef3a765f4fda430335fd940da3694ca6957c5908a775f411454a8ba8efa47f33` |
| `src/upms/restore.py` | `7b919473327a32da60acb9757335217d2685c8a7474c32c1a45921cd9468be5a` |
| `src/upms/restore_command.py` | `efc2d7fd316f2892a0dd05459c0b11280b7daafc76a6bb3d09f705d7c04a3c41` |
| `tests/review_mutants.py` | `4da5f97f169dbc599897e930bd658ff818afd03bc4982e8df99fae1713757af4` |
| `tests/test_capture.py` | `3e41695e7f00d2186273e61779cccdb109ecf0e05e36e8f3b62dd5b5a81bd275` |
| `tests/test_deletion.py` | `deb8b7d262a25487d250171d4f1d16ccc68f43cfe18b260539a43e9b40f86332` |
| `tests/test_increment16c5_db.py` | `619fb5037d0e09aa63cd22761895319a1b6ae4854ace98b2577b3043a8b6da4f` |
| `tests/test_objectstore.py` | `e716e0807b60796aa1dbb066669d45dad851ffc47eb1d805014a95333da48e6e` |
| `tests/test_replica.py` | `886356576bcd01ad5fe7c7876eec321d0cc7ea07859aa3d943e980af372a9aa2` |
| `tests/test_session_capture.py` | `e8b1799daed080d46ed10fe3bfcba5c9e3c196776041a98a97031c946a71b148` |

The hashes are of the merged tree. README, capture, lifecycle, logged, reads, recovery_log, review_mutants, test_deletion, test_increment16c5_db and test_replica differ there from the report of the piece, because other pieces were joined.
