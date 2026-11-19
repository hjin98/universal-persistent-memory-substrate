# UPMS tests

Unit and contract tests for `src/upms`. They run against a real PostgreSQL 16 server: each run initializes a throwaway cluster with the profile's settings (data checksums, synchronous commit, `wal_level=replica`), and each test class gets a fresh migrated database. All data is synthetic.

## Environment

The pinned environment is the conda-forge lock in `probes/gate0/conda-explicit.txt` plus `probes/gate0/pip-freeze.txt`. The author keeps it in the git-ignored `.dev/env`:

```bash
CONDA_NO_PLUGINS=true conda create -p ENV --override-channels -c conda-forge --file probes/gate0/conda-explicit.txt
```

```bash
ENV/bin/python -m pip install --no-deps -r <(grep -v '^packaging @' probes/gate0/pip-freeze.txt)
```

## Running

From the repository root:

```bash
UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -m tests
```

The cluster listens on a Unix-domain socket. In a sandbox that forbids creating Unix sockets, add `UPMS_PG_TCP=1` to listen on 127.0.0.1 at a free port instead. The claims these tests make do not depend on the transport; the profile's socket-only setting is exercised by `probes/gate0/p1_migrations.py`.

## What maps to the evidence specification

| Test | Evidence 1.40 case or D4 0.38 clause | Part realized |
| --- | --- | --- |
| `test_committer.Commits.test_same_request_returns_first_result`, `test_capture.Capture.test_same_request_is_one_event` | T10 (a) | In-process committer and capture |
| `test_committer.Commits.test_same_request_other_arguments_conflicts` | T10 (b) | In-process |
| `test_capture.Capture.test_ingestion_identity`, `CaptureRepairs.test_f10_duplicate_delivery_at_full_quota` | T10 (c) | Direct capture; session-bound capture not yet built |
| `test_outbox.Outbox.test_duplicate_delivery_has_one_effect` | T10 (d) | A test effect table stands in for the indexer's postings |
| `test_committer.Fencing` | T10 (e) | Two committers in one process, not two `upmsd` processes |
| `test_outbox.Outbox.test_failed_position_blocks_successors` | T10 (f) | As (d) |
| `test_structure.Roles` | S-1 (database roles), S-5 (schema part) | No process configuration yet |
| `test_capture.Capture.test_no_plaintext_in_canonical_tables`, `CaptureRepairs.test_f05_no_plaintext_digest_is_stored` | S-5 | Tables written so far |
| `test_authz` | S-4 and D4 §7.1–§7.2 | No correction state or barriers yet |
| `test_capture.Capture.test_limits_refuse_before_storage` | C-1 | Inline text; no file input |
| `test_logged`, `test_recovery_log` | RL-1 (d)–(j) | File copies stand in for the off-site service; restore not built |
| `test_logged.StartupVoid` | RL-1(n), start-up half (D4 0.38 §14.2(d)) | The restore half needs restore, not yet built |
| `test_logged.ContainedScope` | D4 0.38 §14.4's containment, as restore will record it | Recorded directly; restore not yet built |
| `test_release` | T02 and T63 parts (§13): rights, fencing, the bounded wait, exposure; tenant and session binding | No send owner process, no `C_ref`/`E_ref` accounting yet |
| `test_migrate` | D4 §5.4 | — |
| `test_committer.KeyCacheBounds`, `ReviewRepairs.test_f02_*` | D4 §15 cache bound and barrier drop (S-7 part) | — |
| `test_backup.KitAndBuild` | BK-1 (build, the pin, the incomplete build, negatives (a) to (e), test restore), BK-8 (kit; no recovery private key stored; new key pair keeps the signing key; only the owner configures), BK-7 (part: names and bytes carry no marker) | No restore over a live instance or replay (§14.4 steps 2 to 5); no re-authentication; no command line |
| `test_backup.Publication` | BK-2 (first and seeded publication under every crash point, deletion only after the new `current` record, verification failure, no name written over, dated `keep_latest` 3, the disk reserve, discovery rejecting a bad digest) | Local targets; the 10-min stalled upload under capture load is not run |
| `test_backup.Remote` | BK-2 and BK-5 (part) on a remote target: rclone's local backend stands in for F-REMOTE (provider-held replaced copy, a target that cannot move, a corrupted upload, an unreachable target) | No real provider, hidden versions or retention transitions |
| `test_backup.Protection`, `ProtectionNone` | BK-6 (none, local and declared targets, configured versus effective, the age warning, the L0 line) | No replica configurations |
| `test_backup.Prefix` | BK-10 (b) and (d): the decision-closed prefix, its single deadline, closure `undecided` in the inventory, the `archive_copy` entries and the status | Restoring such an archive: `test_restore.ReplayDecisions` covers the committed-row case only |
| `test_backup.LogModeArchive` | BK-9 (part): mode `archive`, decided with local durability only; reconciliation with one copy | RL-1's crash points are not rerun in this mode; mode `none`'s process-kill case not run |
| `test_backup.Repairs` | The repairs of Astra's review of increment 5, F-I5B-01 to F-I5B-12: aliases, the archive lock, no unwrapped key in staging, two-phase kit activation, cleanup and *may exist*, the protection statement's boundary and surviving copies, admission before any record, the pin's deadline and cut, closure shapes and immutable copy fields, discovery's isolation of bad names, the bound payload set, and decryption in the test restore | Crash points are exceptions at hooks, not process kills; the remote stand-in is rclone's local backend |
| `test_backup.SecondRepairs` | The repairs of Astra's second review of increment 5, SC-I5R-01 and F-I5R-01 to F-I5R-10: the exclusive remote folder, claimed names across failed cleanup and a taken name, the alias preflight over historical targets and rclone `local` remotes, an interrupted direct upload, effective protection and the kept attempt outcome, the cut time before the export, the reserve during the build, the pin's lifetime, manifest schema, payload completeness against the dump, sealed records in the test restore; and four tests that isolate a guard a later check would otherwise mask (a historical target's place, the whole-attempt admission, no payload written once the space is gone, an unopenable payload with every sealed record opening) | As above; the exclusive-folder residual (a foreign writer between listing and upload) is not testable |
| `test_backup.ThirdRepairs` | The repairs of Astra's third review of increment 5, SC-I5S-01 and F-I5S-01 to F-I5S-05: no record or target changed by a reserve refusal during the build, a name taken after its claim surviving a crash (local and remote), a name too short to prove kept and listed, rebinding refused by configuration and by the preflight, a historical bind-mount alias (simulated by mapping one directory's `stat` to another's), two remotes of one provider type, an unresolved remote, local publication inside the allocation, a lost pin session | As above; a real bind mount, concurrent space consumption and a blocking call are not exercised |
| `test_backup.FourthRepairs` | The repairs of Astra's fourth review of increment 5, F-I5T-01 to F-I5T-07: a local folder holding a foreign name refused, a copy with a damaged header kept and reported (also once its target leaves the configuration), an unresolved historical remote refusing a local target, an alias remote and a local target on one directory refused, a wrapper remote refused, a class change past validation refused, publication admitted on the host volume and through an rclone local remote, and a pin lost during the last payload stopping the build before key export | BK-2, BK-7 (in part) |
| `test_backup.FifthRepairs` | The repairs of Astra's fifth review of increment 5, F-I5U-01 to F-I5U-05: a relative path through an alias unresolved and refused without writing anywhere, a lost lock session not letting a second writer in, a local-backed remote not counted off-machine, verification without a provider hash writing nothing locally and a stalled stream killed, and a pin lost during the log write or the key export stopping the build at the next boundary. Tests that need an off-machine copy mark the rclone `local` stand-in with `off_machine_stand_in` | BK-6, §12.7 |
| `test_backup.SixthRepairs` | The repairs of Astra's sixth review of increment 5, F-I5V-01 and F-I5V-02: an alias root ending in `/link/..` (over a symbolic link) unresolved and refused without writing in either folder, and a copy's place on or off this machine recorded when it is staged, so that a changed rclone configuration neither promotes a local copy off-machine nor lets the target be reused, in either direction | BK-6, §12.7 |
| `test_backup.SeventhRepairs` | The repairs of Astra's seventh review of increment 5, F-I5W-01 and F-I5W-02: an alias repointed in the owner's rclone configuration during the build leaves the archive where the preflight resolved it, since the run reads one checked, private copy of the configuration; and an attempt interrupted between its two records neither refuses the unchanged target nor needs the target to be closed | §12.7, §14.5 |
| `test_backup.EighthRepairs` | The repairs of Astra's eighth review of increment 5, F-I5X-01 to F-I5X-04: a configuration rejected when the run copies it stays rejected though it becomes valid before the preflight (missing or mode 0644); a short write is resumed and a failed one leaves no copy; a failure while making the copy leaves nothing, and the next run sweeps only its own tenant's leftovers; a FIFO is refused without waiting | §14.5 |
| `test_backup.NinthRepairs` | The repairs of Astra's ninth review of increment 5 (a PASS), nonblocking F-I5Y-01 and F-I5Y-02: a failed close of the original configuration gives no configuration; a removal that fails leaves the run's copy and the next run removes it | §14.5 |
| `test_restore.ArchiveOnly` | BK-1 (restore with the kit into a fresh instance: equality at the cut of the 11 tables in `COMPARED`, filtered by commit position, and ciphertext equality and decryption of every payload), BK-3's unproven branch (closed until acknowledged, the warning, containment, a direct capture tagged `und`), the confirmation and fresh-instance refusals, an interrupted restore refused by the committer at three hooks; F-R6A-06 damaged logs; F-R6A-08 an unappliable decided entry | Every canonical table (scope, session, epoch, outbox and inventory are not compared); zero processor invocations asserted directly; process kills; restore over a live instance; BK-1's negatives are increment 5's validation |
| `test_restore.SurvivingLog` | BK-3 (i) the live log in place proves and later commits replay; (iv) a copy of it does not prove; an altered log refused; BK-10 (c) a pending entry left unresolved and contained, start-up never deciding it (§14.2 (d)), `--set-aside` and `--reissue`, a repeated resolution; RETRY-1 (c) with the result record missing since the restore; a second archive, made after the disposition, keeping it; F-R6A-01 a scope-less unresolved retry, F-R6A-02 a resolution interrupted before its disposition, F-R6A-03 repeated resolutions; F-R6R-02 identical retries after a reissue; F-R6R-03 an archive made before the resolution with a later resolution log; F-R6R-04 a committed row without a handler; the backup writer under `restore_unresolved` | The replica branches (ii), (iii); RETRY-1 (c)'s surviving-result branch; interrupted reissue delivery by process kill |
| `test_restore.ReplayDecisions` | BK-10 (a) a void decided after the archive is not applied and its receipt returns; an entry committed at the cut without its decision (closure `undecided`) is decided by its row | BK-10 (b) under load |
| `test_restore.Containment` | BK-4 in part: the owner's direct entry served; an agent session `scope_contained`, an absent identity `not_found_or_unauthorized`; earlier sessions ended; the review with `restore_ref` on the configuration; a session from before the review still contained, a later one served; an MCP service principal cannot review; F-R6A-04 closed grants, F-R6A-05 a stable key reconnecting, F-R6A-07 a write-only session | F-MULTI's second principal; an owner principal carrying an agent session at review (front end not built); an unreadable existing record; the permission revision's `restore_ref`; review of a restore-unresolved scope; purge and processors other than the language identifier, which are not built |
| `review_mutants.py` (labels `b5_`, `r5_`, `s5_`, `t5_`, `u5_`, `v5_`, `v6_`, `w7_`, `x8_`, `y9_`) | One mutant per claimed rule and per repair of the nine reviews of increment 5; result in `review_mutants_result_increment_5.md` | — |

None of these is a full qualification of its case; each realizes the part named.
