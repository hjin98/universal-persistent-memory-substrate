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

Every `python -m tests` run ends with the content-free log scan of W-4 and S-6 (`log_custody.py`).
It prints one summary line, and the run fails if a log holds payload. `python -m unittest` does not scan.

`python -B tests/review_mutants.py --check-anchors` checks the full registry.
Each mutant applies its edits in order, and each anchor must match exactly once.
A named test must pass on the control and fail on the edit to show that the mutant is caught.

## What maps to the evidence specification

| Test | Evidence 1.40 case or D4 0.38 clause | Part realized |
| --- | --- | --- |
| `test_committer.Commits.test_same_request_returns_first_result`, `test_capture.Capture.test_same_request_is_one_event` | T10 (a) | In-process committer and capture |
| `test_committer.Commits.test_same_request_other_arguments_conflicts` | T10 (b) | In-process |
| `test_capture.Capture.test_ingestion_identity`, `CaptureRepairs.test_f10_duplicate_delivery_at_full_quota` | T10 (c) | Direct capture. The captured-turn branch is exercised by `test_session_capture.Turns`. |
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
| `test_migrate` | D4 §5.4; no migration narrows the control kinds an earlier one allowed (Migration 7 restates the list) | — |
| `test_committer.KeyCacheBounds`, `ReviewRepairs.test_f02_*` | D4 §15 cache bound and barrier drop (S-7 part) | — |
| `test_backup.KitAndBuild` | BK-1 (build, the pin, the incomplete build, negatives (a) to (e), test restore), BK-8 (kit; no recovery private key stored; new key pair keeps the signing key; only the owner configures), BK-7 (part: names and bytes carry no marker) | No restore over a live instance or replay (§14.4 steps 2 to 5); no re-authentication; no command line |
| `test_backup.Publication` | BK-2 (first and seeded publication under every crash point, deletion only after the new `current` record, verification failure, no name written over, dated `keep_latest` 3, the disk reserve, discovery rejecting a bad digest) | Local targets; the ten-minute stalled upload is in `test_stalled_upload_db` |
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
| `test_credentials.Replacement` | Evidence 1.53 BK-11 (D4 0.51 §14.7): the archive holds P undecided and no server key; (a) the archive alone, C1 at load completion, every credential replaced, the old and an absent credential refused, the acknowledgment refused without the replacement owner credential, C3's record, entry and line, the earlier session ended, C4's set-aside and review by the replacement credential, the scan of the instance, the places, the decrypted archive, a database dump and the environment; (b) proven, C2, the session kept and resumed only through the transmitter's new secret; (c) an interrupted load replacing nothing, authenticating nothing, its files removed by the next restore; (d) start-up held between renames, with the product start-up's trace passing the oracle and the mutant start-up's failing it; (f) a later archive of the restored instance restored again, acknowledged by the third owner credential, with its C3; (g) part: before and after a test restore beside the live instance; F-R6A6A-01: two instances restored from one archive, neither accepting the other's or the source's gate or credential; F-R6AR-01 and F-R6AS-01: an absent, unreadable, malformed or non-object target key store, one whose server key does not decode, or one nested past the parser's limit, refusing all three owner commands without creating or changing anything | C3 in (c) and (d) (their restores are not completed); (g) during the load; (e) over a live instance (refused, I-44); (g)'s interrupted run and scratch-only keys (I-56); tokens at the search (not built); no daemon or socket, so "connect" is a call to `credentials.Authenticator` |
| `review_mutants.py` (labels `c6a_`) | BK-11's mutant column in the parts built: the server key exported, an old hash kept, the owner's credential replaced but not the services', a rename during the load, a start-up that authenticates first, a hash in the record, the owner not re-authenticated, stale pending files kept, an interrupted load that authenticates; F-R6A6A-01's gate not bound to its target; F-R6AR-01's store created on lookup and store failures escaping; F-R6AS-01's key decoding outside the normalization; and F-R6AT-01's parser nesting escaping | Tokens under the old key and a test restore renaming into the provisioned places are not built |
| `test_keys.ScopeKeys`, `test_keys.Backfill` | Increment 7 (D4 0.51 §15, §5.2, R11; readings I-61 to I-68; P-8's scope-key operations): every scope's version 1, and its backfill for a scope without one; rotation rewrapping every key version, the copies history, every payload still opening, later captures under the new version, and a capture wrapped before a rotation committing under the new one; rotation with the KMS unavailable at its start changing nothing, and during the rewrap changing no key or scope and leaving an abandoned candidate the KMS no longer holds; a rotation stopped after rewriting a row leaving only an abandoned candidate, listed and unrecoverable; a candidate left pending when its abandonment fails, listed, refusing a second rotation, deferring its destruction and completed by `complete_destructions`; destruction deferred while the version is live, while a key version is wrapped under it, while an archive build pins the keys (a stand-in and a real pin), while an archive between its build and its publication may hold it (alone), while a crashed writer's staging remains (its directory and record, until the next run clears both), a successor writer under another staging root removing that directory before its record, staging that cannot be inspected kept with its record and refusing the run until access returns, a writer whose own final check fails keeping its record, and while an archive copy cut during its use may exist, then destroyed once that copy is replaced, the key gone from the store and a later archive's test restore missing no key; an interrupted removal completed later; a named secret never destroyed; reads denied with the KMS down while a release barrier still fences; the inventory's copies: wrapped forms with their wrappers' states, the cache (an expired copy included until removed), staging and each archive with its wrapper; an archive after rotation restoring with every payload opening and the versions equal | Destruction of data, index, segment and hub key versions (purge and the serving plane are not built); deletion barriers and incomplete purge with the KMS down; a restore of an archive of schema version 4 (no such archive is built here; the backfill itself is tested); no command or schedule rotates |
| `review_mutants.py` (labels `c7_`) | Increment 7: no rewrap, a capture not rewrapped, the scope not moved, a live version destroyed, citations ignored, the pin ignored, archive copies ignored, the archive interval unbounded, the KMS copy kept, an interrupted removal never completed, a named secret destroyable, no version 1 at bootstrap, archive copies missing from the listing, and the copies history lost; and, for the repairs of Astra's first review, a candidate kept in the KMS, a pending candidate never completed, candidates missing from the listing, staging ignored by destruction, staging never recorded, a crashed writer's staging never cleared, and expired cached copies hidden; and, for Astra's second review, a staging record deleted without removing the directory it names; and, for Astra's third review, an inspection failure read as absence, in cleanup and in the writer's final check | — |
| `test_daemon` | Increment 8a (D4 0.51 §3.2, §5.1, §17; readings I-69 to I-72), realizing branches of AUTH-1, S-1, S-2, S-4, S-7, TOKEN-1 and CONF-1: a hello authenticating both credentials, every wrong pairing `unauthenticated` with no content and the connection closed; each operation only through its transmitter; one session per connection; only `ping` and `config apply` served until the newest committed revision's digest equals the file's; an invalid file refused with its field named; revisions append-only and tenant-bound; tokens bound to principal, tenant, kind and server key, expiring at 24 h, every refusal one content-free code; for the repairs of Astra's review: an option-carrying, spaced or quoted path and a non-integer schema version refused, connection strings keeping the path one value, `config apply` refused for a file other than the loaded one (and, in `InitCase`, through the command line with an edited file), no commit position in any receipt, the worst JSON-escaped 1 MiB text within a frame, `upms` holding no key store or committer, and `upmsd --bootstrap` committing revision 1; for the repairs of Astra's second review: a bootstrap refused over a partial instance, a live one, a stopped provisioned one and one whose key store is missing, each leaving the key store and credential files byte-identical, and a request committed before still replaying after restart (`BootstrapRefusal`); for the repairs of Astra's third review, in the same test: a bootstrap refused while another holds the bootstrap lock, and over a live daemon idle past its lease without a takeover, the daemon keeping its generation and writing again without a restart, and a failed cluster start followed by a stop (`FailedStart`); another user's peer refused before any read; and, in `SocketCases` and `InitCase` (Unix-domain sockets, the owner's terminal only), the socket's modes, a stale socket replaced and `upms init` giving a peer-authenticated cluster with no TCP listener | No case closes (workplan §4.1); `save_note`, `expand`, release accounting and `upms-mcp` are increment 8b |
| `review_mutants.py` (labels `c8a_`) | Increment 8a: the peer's user ignored, the owner's or the transmitter's kind unchecked, an operation served through either transmitter, a pending configuration served, the revision's digest ignored, a failed hello continuing, a session reopened, a token's principal, age or kind unchecked, and an unknown configuration key accepted; result in `review_mutants_result_increment_8a.md`. For the repairs of Astra's review (F-I8A-01 to F-I8A-06): a path alphabet left open, the applied file's digest unchecked, a bootstrap that commits no revision, a commit position in a receipt, a frame too small for escaped text and a schema version of any type; result in `review_mutants_result_increment_8a_repair1.md`. For the repairs of Astra's second review (F-I8AR-01, F-I8AR-02): a bootstrap that opens an existing key store, one that does not check the database for a principal, and a failed start left unstopped; result in `review_mutants_result_increment_8a_repair2.md`. For the repairs of Astra's third review (F-I8AS-01): an admission that takes over the committer, and bootstraps not serialized; result in `review_mutants_result_increment_8a_repair3.md` | — |
| `test_skeleton` | Increment 8b (D4 0.51 §8.1, §8.4, §10.5, §10.8 to §10.10, §13.1 to §13.3, §19; readings I-73 to I-82), realizing branches of T64 and T64-sum (the note), FRAME-1, T63, CM-1, CM-2 (`expand`), CM-3 (`upms_save_note`), CM-5, CM-6 (`expand`), CM-7, CM-8, TOKEN-1's continuation, RETRY-1 (e), S-4 and, in process, I-2 (a): marks giving R and X and never A or C; the frame from authenticated metadata; declarations required and referents readable; a note's classes from what was released to its group; the exposure edge covering exactly the earlier releases; acknowledgements that echo nothing and are accounted; a retry returning the note; layers and fallback; the release record's sizes equal to the parts sent; absent and unreadable targets refused alike; cut results continued to the end; continuations bound to their session and expiring at 1 h; the envelope alone at a zero bound; the task allowance under concurrent calls; a failed release record or entry sending nothing, the write kept and its retry acknowledged; nothing handed over until the entry commits; rights begun only by their connection, revoked when fenced with a control, uncertain then aborted when the connection and then the process go; `upms-mcp`'s initialize, tools, procedure, results, revocation, write timeout and lost connection. After Astra's first review: `expand` refused as `scope_contained` while its scope is contained, to sessions opened before the scope's review, and when containment begins between the check and the release commit (F-I8B-01); an expansion through MCP carrying the record's inherited classes apart from its spans' (F-I8B-02); the `MemoryResult` with every field, its snapshot token and no memory text, sized in `C_ref` with the rendering (F-I8B-03); every refusal of a recognized tool an accounted envelope, JSON-RPC errors only outside any operation (F-I8B-04); an exit seen through an unbound handle settling nothing (I-81). After Astra's second review: the `MemoryResult` checked against every field of core §10.3 and annex R4, listed in the test from those texts, with counts naming unit and status and `budget.selected_tokens` the rendering's size (F-I8B-03 residual); a `begin_send` that fails other than revoked written as `release_unavailable` alone, an `end_send` that fails after the write adding no second response and leaving the right `sending`, and an operation code outside I-78's set written as `release_unavailable` (F-I8BR-01, the fence simulated by the client raising `fenced`); arguments named `op` or `self` refused by `upmsd` with an entry (F-I8BR-02); and, in `ProcessExit` (the owner's terminal), a real send owner that exits while sending | Sizes by the stand-in (I-74); `Tokenizer` needs the pinned file; no case closes (workplan §4.1). Containment is written directly, the restore that sets it being `test_restore`'s; a referent in a contained scope other than the note's own is not exercised, since this slice provisions one scope per owner. The committer takeover of F-I8BR-01 is simulated at the client, not run with a second committer |
| `devcheck_codex.py` (not a unit test) | Development checks I-1 under the conservative grouping and I-2 (a) through the real Codex client and `upms-mcp`, record in `devcheck_result_increment_8b.json` and `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_2026-11-22.md` | Stand-in sizes; one Codex build and model; I-2 (b) is increment 13's |
| `review_mutants.py` (labels `c8b_`) | Increment 8b: marks allowing A or C, the release union ignored, declarations optional, no exposure edge, an acknowledgement echoing its text, the allowance unchecked, a failed record sent, a size-only entry skipped, an unbounded envelope, an unserved layer served, a cut reported complete, an unbound continuation, any connection beginning a right, no revocation control, a lost connection aborting at once, an unsent right kept, an unaccounted refusal, a revoked right's content written, no `begin_send`, and Migration 7 narrowing the control kinds an earlier migration allowed. After Astra's first review: containment skipped at `expand` or at the release commit, record classes dropped from the item, the operation's JSON left out of the tool result or out of `C_ref`, `upms-mcp` refusing tool arguments itself, and an unbound handle's exit aborting a right. After Astra's second review: `budget` or an R4 coverage dimension dropped, `selected_tokens` wrong, a failed `begin_send` or an operation's code written bare, a failed `end_send` answered a second time, and the operation name colliding with an argument. Results: `review_mutants_result_increment_8b.md` (the first run, 20), `review_mutants_result_increment_8b_repair1.md` (27) and `review_mutants_result_increment_8b_repair2.md` (34) | The advisory task lock is not discriminated by a mutant: the committer's own lock serializes commits in one process |
| `test_index.py` | Increment 9, evidence 1.53. ML-1 storage and original citations. T60 analyzer coverage and `und`. T144 publication, delta and pinned snapshots. T145 complete surviving merge and seeded agreement with the independent canonical matcher while inserts, merge and rebuild overlap. T146 version mismatch, T147 pruning and phrase boundaries, SUMM-1 metadata failures, T156 E1 readiness after an archive restore, S-1 worker role and authenticated socket. Includes keyed terms, key rejection, TTL and crash-dump checks | Synthetic data and development branches under workplan §4.1. The live worker-role and CLI test needs Unix-domain sockets. Set `UPMS_INDEX_TRIALS` for a larger seeded run |
| Increment 9 review repairs | Stream-specific query paths, Chinese digits and kana, independent raw-predicate oracle, unrepresentable spans, operational and reference-detected pruning containment, lease watchdog and SQL timeouts, front-end dump protection, publication fences, manifest inputs, pinned catalog and authenticated version mismatch, cadence coverage, and the readings table | Fixed synthetic counterexamples and a subprocess stall check run offline. Publication and PostgreSQL timeout checks use the database fixture |
| `review_mutants.py` (labels `c9_`) | Analyzer normalization, script paths, HMAC domains, leases, encryption, manifests and publication, worker grants and process role, cadence, delta, negation, phrases, version separation, summary integrity and incidents, merge inputs, restore availability, reference matcher and F-I8BS-01 sizing | Each definition names its intended test. The full mutant run belongs to the integrating reviewer. The intended test for `c9_worker_core_connection` requires Unix-domain sockets to observe the live worker role |
| `test_index_e2.py` | Increment 10a, evidence 1.53. T163 and X23 cover insertion-only edits, links and bases, declarations, encrypted capture, accounted MCP output, positional rendering matches and original citations. T142 covers the extraction family, offsets and version, structural lookups, canonical confirmation, empty assessments, declarations and tags, key failures, pending extraction and independent agreement. F1-man and V-31 cover the manifest and output classes and tags. T144 and X27 cover E2 stage, interruption, pinned reads and atomic rebuild. CH-3 covers rendering dependency rejection at canonical barriers and omission from replacement exact bodies. S-1 covers the worker grants and manifest-bound input operation. | Offline fixtures cover the extractor, the CLI argument flow and sealed-body evaluation against the independent oracle. The other tests require PostgreSQL. CH-3 injects barrier facts and exercises the exact tiers. Model, vector and purge-controller evidence belongs to later increments. |
| `review_mutants.py` (labels `c10a_`) | Insertion validation and dependencies, write classes and accounting, rendering encryption and representation, copied-match deduplication, E2 categories and exact facts, versioned keyed values, key and delta coverage, input accounting, atomic rebuild, dependency barriers and scoped worker grants | Use `UPMS_MUTANT_MODULES="tests.test_index_e2"` with `UPMS_MUTANT_PREFIX=c10a_`. Each mutation names the intended test. |
| `test_index_e2.py`, increment 10a round one | F-I10AC-01 and F-I10A-01 exercise copied structural truth, double negation, both De Morgan forms, copied-only citation fallback and independent agreement. T163 covers split words, the copied R class without a release, and nonzero source span coordinates. T142 pins version-1 spelling and the 4,096-byte cap with period and hyphen timing fixtures. S-1 checks minimized metadata, status and legacy readiness invalidation. The CH-3 branch includes an injected `redaction_of` edge and checks replacement exact bodies | Offline checks exercise recognition, Boolean results, the CLI transport seam and anchor preflight. Database and Unix checks belong to integration. |
| Round-one hand mutants and preflight | 16 new `c10a_` mutants name the repaired claims. Five historical anchors and the affected existing 10a anchors bind the current enforcing paths. | Run `python -B tests/review_mutants.py --check-anchors` for every definition without running PostgreSQL. The full runner performs the same preflight. |
| `test_index_e2.py`, increment 10a round two | F-I10AC2-01/F-I10AR-01 check the rendering identity, source citation, empty ranges and non-absence for lexical and mixed negation, with original-only deduplication when the source satisfies. F-I10AC2-02/F-I10AR-02 check migration refusal with canonical provenance and readiness intact, then successful readiness invalidation. O2-4 pins the dotted drive-prefix spelling | The agreement and spelling checks run offline. The migration fixture requires the integration database. |
| Round-two hand mutants | Re-aim the two witnessless rendering mutants and add three `c10a_` mutations for false original attribution, missing migration guard and scalar classes through expand | Run `python -B tests/review_mutants.py --check-anchors` to check all sequential anchors. |
| `test_index_e2.py`, increment 10a round three | F-I10AC3-01/F-I10AR2-01 compare the refusal of a readable rendering through `expand` with the refusal of an unreadable event. T163 retains its lexical span-class check | The integration fixture exercises the real targeted-read and accounting path. `c10a_expand_serves_rendering` restores the widened target query and replaces the retired scalar-class mutant. |
| `test_session_capture.Checkpoints` | Increment 12, evidence 1.53. X1 DECL-M's checkpoint guard, missing and unreadable referent equivalence, explicit empty declaration, and C-1's size, quota and never-store checks. Tests cover the latest task checkpoint, ciphertext, the exact commit position, direct R, authored claim labels, and the accounted MCP retry. | Typed A awaits I-72. Coordination projection is later work (I-106). |
| `test_session_capture.Turns` | T64-sum's note, checkpoint, rendering and captured-turn release classes and exposure edges. T150's turn frame, preserved declarations, omissions, defect counts and ingest retry. | Synthetic adapter calls exercise the operation boundary. Coordination and adapter qualification remain open. |
| `test_session_capture.Recovery`, `Offline` | C-1 invalid UTF-8 and ZIP refusal. C-2 and V-29 check no response at either the staging or pre-publication fault, expiry cleanup, startup publication, durable acknowledgement and repair listing for lost payload. W-14 observes two overlapping run-owned names and independent expiry. The D-141 check exercises the default-off authentication boundary. | Faults close a connection at the named hooks. Mirror, newest-backup lookup and process-kill recovery are outside these fixtures. |
| `test_session_capture.Grants`, `UnixSessionCapture` | GRANT-1, V-21 and W-5 exercise live own-record rights, attribution, scope narrowing, latest append-only revision, log replay, post-review renewal and direct CLI admission. V-18 exercises the reachable stale grant-revision branch. The Unix fixture drives the CLI, MCP and adapter principals over real sockets. | T55 and V-65 need the lifecycle operations of increments 13 and 14. The CLI command fixture uses the in-process transport. |
| `review_mutants.py` (labels `c12_`) | Checkpoint declarations, claims, source classes, payload protection, read and accounting, adapter admission and attribution, durability and expiry, repair reporting, append-only grants, authorization order, explanation and fencing. | Use `UPMS_MUTANT_MODULES="tests.test_session_capture" UPMS_MUTANT_PREFIX=c12_`. Each definition names its intended test. |
| Increment 12 round one, `test_session_capture.Checkpoints` | F-I12-A01 exercises refused-first and successful-first request identities. F-I12C-02/A04 covers R for stdin and refusal of `--typed`. F-I12-A05/C-04 covers all detail layers, the authorized-reference rule, author attribution, opaque watermark verification and projected pagination. | Public search and task continuation must keep the generated numeric span out of rendering. |
| Increment 12 round one, `Turns` and `Recovery` | F-I12C-01 counts only missing agent declarations and refuses supplied user/tool declarations. F-I12-A02 preserves the expired valid stage alongside a conflicting committed object and lists the loss for repair. | Startup time scales with committed payload bytes. C-1 type detection exercises ZIP. X26 newest-backup recovery awaits the owner ruling under SC-I12C-01. |
| Increment 12 round one, `Grants` and `Offline` | F-I12-A03/C-06 covers withheld output on failed accounting and both size-only recipients. F-I12C-03/C-05 exercises the shared replay log and parent sync. F-I12C-10 exercises scope-add rights and the independent transmitter check. | Replay uses a missing grant row on the test database and the actual log. Complete archive restore remains separate integration evidence. |
| Increment 12 round-one `c12_` mutants | Refusal identity in both directions, startup cleanup, direct release accounting, declaration roles, the public checkpoint view and token, log custody, and grant admission. The direct provenance mutant now injects unobserved A. | All labels are covered by the anchor preflight. Runtime kills require the integration run. |
| `test_coordination.KeysAndConflicts` | T55, W-6, X30, X31(q), V-5, V-21, V-22 and V-38. Exercises the three key choices, a system key and duplicate registry refusal, release custody and offer pagination, attributed same-key conflicts, non-author conflict, curator supersession, private duplicate cues and overdue fields. | PostgreSQL fixture. Tier A criterion deferred to 10b. |
| `test_coordination.DecisionIntegrity` | DEC-0 and DEC-1. Exercises exact readable basis, interpretation refusals and labels, required exposure from each front end, status, coverage and an author withdrawing a coordination basis. | PostgreSQL fixture. Event retraction awaits 13b. Search and history await 11. |
| `test_coordination.AgentWrites` | X1 DECL-M and T64-sum for coordination. Exercises both declarations guards and equal refusals, ciphertext and provenance, close classes (X26), release and request identity, T63 offer failure and COORD-1 receipts. | PostgreSQL fixture. |
| `test_overview.OverviewCases` and `OverflowIntegration` | COORD-1, F-I12C-R1, T36, T46, T56, OVL-1, T63, V-13 and X21. Exercises latest checkpoint and its cut, absence of rendering promotion, invalidation hook, paused outbox, commit and time bounds, overflow, exact release line/source accounting, older-source tag and grant controls. | PostgreSQL fixture. Lifecycle writer branches are deferred; T36 supplies canonical correction metadata as input. |
| `test_coordination.LexicalAndTransport` and `test_overview.LineLogic` | V-23 lexical criteria and near-miss, new tool routes, CLI send ownership, T64/V-39 quoting, V-13 tag union, OVL-1 page counts and T56 stale-token absence. | Offline. Tool budget uses the stand-in unless the pinned encoding test is available. |
| `review_mutants.py` (labels `c13a_`) | 62 hand mutants for the 13a branches, each naming its intended test. | Use `UPMS_MUTANT_MODULES="tests.test_coordination tests.test_overview tests.test_migrate" UPMS_MUTANT_PREFIX=c13a_`. Preflight checks the anchors independently of PostgreSQL. |
| `test_index_e2.py`, increment 10a round-three mutant run | T163 adds `test_T163_inherits_released_classes_beyond_the_copied_span`: a record of class A released to the session, with an R-class copied span, so only the release union supplies A. `c10a_rendering_release_classes_dropped` now names it; its earlier intended test copied A from the span and could not tell. | Integration. Results: `review_mutants_result_increment_10a_repair3.md` (175 of 176) and `review_mutants_result_increment_10a_repair3_survivor.md` (the retargeted mutant, killed). |
| `review_mutants.py` (labels `b5_`, `r5_`, `s5_`, `t5_`, `u5_`, `v5_`, `v6_`, `w7_`, `x8_`, `y9_`) | One mutant per claimed rule and per repair of the nine reviews of increment 5; result in `review_mutants_result_increment_5.md` | — |
| 13a round one, `test_overview.ReviewRepairs`, `UnavailablePayloads` and `DeadlineFallback` | F-I13aC-01 to C-03, C-07, C-09, and F-I13A-A02/A03. Paired absent/hidden expansion and pre-delivery authorization, explicit archive access, L1/context coverage, missing event and checkpoint objects and a lost coordination key, checkpoint fallback, exact cut timestamp and partial deadline release. | PostgreSQL fixture. The race fixture forces the earlier routing decision. The deadline fixture advances a synthetic clock inside the relationship loop. |
| 13a round one, `test_overview.LineLogic` and `OverviewCases` | A03/A04 deterministically expire inside relationship enumeration, serialization and token fitting, preserve the known fallback count, and fit a compact index without the long decision purpose. A06 seeds a nonzero historical content charge and exhausts the combined legacy and current allowance. | LineLogic runs offline. Spending uses the release ledger in PostgreSQL. |
| 13a round one, `test_coordination.DecisionIntegrity`, `ExposureViews`, `KeysAndConflicts` and `LexicalAndTransport` | F-I13aC-05/C-06, F-I13A-A05/A06, O-2/O-7. UTC JSON and text under a non-UTC session, empty offers refused as exposure, no coordination row on prohibited decision requests, cues excluded on system keys, and restored bounded MCP schema guidance. | Admission mutants route prohibited requests to valid stored enum values so database checks cannot mask application admission. Schema checks use the stand-in count offline. |
| `review_mutants.py` (labels `c13a_r1_`) | 18 round-one mutations distinguish routing, archive access, deadline checks, compact index, UTC, admission, coverage, unavailability, exposure, checkpoint visibility, as-of, system cues and schema guidance. Older decision-code labels now claim refusal-code fidelity. | The same `c13a_` prefix checks include these definitions. Inspect runtime kills for intended assertion failures. |
| 13a round two, `test_overview.QualifiedFallback` and `MissingCoordinationRelationships` | F-I13AR-A01–A03. Expiry after assembly preserves a reported outcome's withdrawal and route labels and an attributed conflict. A reassembly retry uses the original deadline. Missing ownership payloads preserve conflicts in the hub and explicit expansion. Missing values make value-dependent conflicts unknown. Equal excerpts can still have unequal originals. | PostgreSQL fixture. The deadline and key-retirement inputs are synthetic. |
| 13a round two, `test_overview.LineLogic` and `test_coordination.LexicalAndTransport` | A01/A03 and N-1. The fallback keeps claimed fulfillment, counts an oversized line as omitted, and preserves decision qualifications. A 180-record population checks conflict and source caps and tokenizer input size. A clock advanced inside a long Unicode serialization piece checks fingerprint chunking. The tool schema keeps declaration guidance and omits top-level combinators. | Offline. The schema size uses the development stand-in. |
| `review_mutants.py` (labels `c13a_r2_`) | Ten mutations for fallback qualifications, missing-payload relationships, relation and source caps, page and fingerprint work, reassembly deadline, value excerpts, and schema compatibility. Six inherited anchors follow the repaired implementations. | Use the `c13a_` prefix to include all rounds. |
| 13a round three, `test_overview.MissingCoordinationRelationships` and `test_coordination.DecisionIntegrity` | R3-1 checks capped hub excerpts, whole targeted expansion at `full` and `excerpt`, and a usable index call on budget exhaustion. F-I13AR2-A01 checks the tenth claim's omitted ninth peer in the release ledger and a later note's inherited X class. R3-2 checks an interpretation label and its supporting revision after retiring the decision's unit key. | PostgreSQL fixtures. The ninth peer's class and tag are seeded on its canonical row. |
| 13a round three, `test_overview.LineLogic` | Counted ownership and unknown conflicts retain classes, tags and release items. A 65th dependency omits a hub coordination or Change line as a unit. A Change line with 64 dependencies unions and accounts for all of them. Full values beyond the page ceiling return a budget hint. The 180-row cap fixture uses groups that fit the dependency bound. | Offline. The Change fixture supplies synthetic outbox and record rows to the production overlay and packer. |
| `review_mutants.py` (labels `c13a_r3_`) | Eight retained mutations for explicit value truncation, full-layer negotiation, budget hints, counted conflict dependencies, incomplete lines, and the interpretation label after payload loss. Round four replaces the counted duplicate cue contract and its mutant. | The same `c13a_` prefix includes these definitions. Five round-three mutants target offline tests. |
| 13a round four, `test_overview.CoordinationPopulation` and `LineLogic` | R4-1. Thirty-three shared-word records remain in the paged hub and expand individually. Displayed cues release their support. Overflow gives a generic notice without a count or dependencies. Targeted assembly releases all 71 dependencies of an overbound fixture. | The shared-word trajectory includes a PostgreSQL fixture. The 71-dependency fixture supplies synthetic canonical rows to production assembly and packing offline. |
| 13a round four, `test_overview.QualifiedFallback` and `MissingCoordinationRelationships` | R4-1 and F-I13AR3-A01. A clock advanced inside conflict collection yields an accounted, content-free expansion hint. The task-budget test follows the actual hint for a non-fitting value and for zero requested content with the default allowance exhausted. Both retries debit the named task. | PostgreSQL fixtures. |
| `review_mutants.py` (labels `c13a_r4_`) | Six mutations for omitting the target, counting or sourcing overflow cues, dropping displayed cue support, refusing at expiry, and dropping the named task binding. | Four target offline tests. Re-anchored inherited mutants cover the bounded hub path, pair deadline, and hidden-cue exclusion. |

| `test_lifecycle.PureLifecycle` | T04 and X23 byte boundaries and offsets, HIST-1 changed text, V-66 command routing, MCP surface and its stand-in budget. | Offline. |
| `test_lifecycle.HistoryAndVisibility` | HIST-1, V-44, V-47, OV2, T36, SUPP-1, DEC-1, W-15, R4-3, T55 and T150. Exercises current eligibility, grant narrowing, revision pairs and private endpoints, proactive and explicit reads, coordination and checkpoint correction, and exact citation qualifications. | PostgreSQL fixture. SUPP-1 search intents follow increment 11. |
| `test_lifecycle.Grants` and `Redaction` | GRANT-1, X2, V-18, W-8(c), X31, T04, X23 and V-12. Drives grant widening, distinct requests, typed stale refusal, byte-exact replacement, offset map, ancestry, both interruption points and ordinary restart. | PostgreSQL fixture. Purge and old-backup restore follow later increments. |
| `test_lifecycle.ReleaseBarrier` and `SocketBarrier` | T02(a–d), I-2(b), X15 and V-59. Captures output at the scripted MCP send owner and over a process-owned Unix stream. Exercises revoked, pending, sent, cancelled, uncertain and aborted states and prior exposure. | PostgreSQL fixture. Socket branches require a kernel-bound peer process handle. Real Codex is qualification. |
| `test_index_e2.LifecycleIndex` and `test_migrate.AppliedSchema` | CH-3/V-11 exercise real controls with previously published E1 and E2 bodies, and assert replacement visibility from the delta. Migration checks the protected local stage inventory and role. | PostgreSQL fixture. Rendering vectors and physical purge follow later increments. |
| `review_mutants.py` (`c13b_`) | 40 hand mutants, each naming its intended test. | For integration use `UPMS_MUTANT_MODULES="tests.test_lifecycle tests.test_index_e2 tests.test_migrate" UPMS_MUTANT_PREFIX=c13b_`. Anchor preflight runs offline. |
| 13b round one, `test_lifecycle.Redaction` | F-13B-C02 checks exact context-frame equality after resealing, original declaration state and omission of declaration rows. | PostgreSQL fixture. |
| 13b round one, `test_lifecycle.HistoryReview` | F-I13B-A01 checks both full and paired-excerpt decision qualifications and the release ledger for interpretation and withdrawal support. F-I13B-A02 removes payloads and checks per-revision availability and comparison sides. HIST-1's redaction assertion distinguishes deliberate withholding. | PostgreSQL fixtures. |
| 13b round one, `test_T04_V12_staging_and_atomic_interruption` and `c13b_` mutants | The fixture retains its pre-restart and recovered observations. `c13b_stage_expiry` leaves a pre-log stage at ordinary restart. `c13b_redaction_split_transaction` commits the replacement separately before the interruption point. Other mutants cover frame synthesis, decision qualifications, their release support and hidden unavailability. | The stage mutant checks ordinary startup cleanup. The split mutant addresses transaction atomicity under the injected interruption. The evidence owner has the V-12 wording referral. |
| 13b round two, `test_lifecycle.QuotaBarrier` and `c13b_barrier_quota` | N-1 checks terminal, stored, unlogged replacement refusals for an event, a coordination record and a checkpoint at full quota. Redaction and retraction still commit. The mutant drops the step-1 check. | PostgreSQL fixture. Disk reserve and concurrent capture are outside this test. |
| 13b round two, `test_lifecycle.Redaction` and `HistoryReview` | N-2 checks equality of the original and replacement exposure edges. N-3 checks the full-history body markers for a rendering and control, and the checkpoint refs marker alongside a stripped payload. | PostgreSQL fixtures. The intended mutants drop the exposure edge or one of the two history markers. |
| 13b round three, `test_lifecycle.PendingQuota` and `QuotaBarrier` | F-I13B-R2-A01 uses a real local log and the recovery-log suite's switchable off-site copy. Only one of three equal-size corrections is admitted. Capture sees the reservation, and an intervening capture is admitted after adding its own headroom. Replay consumes the reservation and canonical usage matches the admitted bytes. L-2 adds a rendering correction at full quota. | PostgreSQL fixtures. The pending-stage mutant drops the reservation from shared quota accounting. The pre-stage concurrent capture window is not measured by this fixture. |
| 13b round three, `test_lifecycle.HistoryReview` | F-I13B-R2-A02 and L-1 verify truthful checkpoint omission markers at full detail and on both excerpt sides, and full-body omission markers for rendering, control, registry, processing and release kinds. | PostgreSQL fixture. The marker mutants cover body omissions, the other record kinds, and each checkpoint projection path. |


### Increment 14a branch inventory

| Evidence | Test or mutant owner | Branch exercised and limits |
| --- | --- | --- |
| T153, C-12.6-6, X11, X30 | `test_deletion.DeletionCase.test_T153_*`, `test_X11_*`, `PureDeletion.test_X30_*`; `c14a_preview_*`, `c14a_r1_hidden_digest`, `c14a_r1_no_commit_recheck`, `c14a_cli_skips_confirmation` | Changed tag-selected targets, bounded and paged fresh previews, final token after a completed send, explicit CLI prompt. X11 covers grant narrowing, a newly readable citation, a hidden authored citation that leaves confirmation valid, and a readable citation arriving between log preparation and commit. The hidden byte-copy rendering signal remains with D4. |
| BULK-1, V-57 | `PureDeletion.test_BULK1_*`, `DeletionCase.test_BULK1_*`; `c14a_bulk_*`, `c14a_r1_early_execute` | Classifier thresholds and whole readable population, a real schedule and restart, one deletion per preview even with distinct request IDs, direct-entry cancellation, early-controller and late-cancellation refusals, changed due plan and unchanged due execution. `test_BULK1_V57_*` covers cancellation by the requesting MCP session and refusal for a peer. The 1,000-event trajectory is in `test_bulk_delay_db` (closure tests, part 3). |
| T02, GRANT-1, V-65 | `DeletionCase.test_T02_*`, `test_GRANT1_*`; `c14a_delete_skip_fence`, `c14a_delete_write_grant`, `c14a_status_other_session` | A committed right is fenced, a sending right holds acknowledgement until deadline and later closes, and its prior release remains visible. Own/direct/peer writes, grant widening and wrong-session status. `test_lifecycle.ReleaseBarrier` and `SocketBarrier` run the same delete path for process exit, uncertain send and prior exposure. |
| T03(a), T150, OV2, T55 | `DeletionCase.test_T03_*`, `test_OV2_*`; `c14a_authored_*`, `c14a_lifecycle_erase_registry_hmac` | A cited authored note survives with an input-deleted evidence marker. A deleted registry digest leaves a readable attributed coordination line, which then disappears on deletion of the record itself. Tier A, learned label matching and Slice 2 review obligations are outside these branches. |
| T04, I-131, BK-1 | `DeletionCase.test_T04_*`, `test_I131_*`, `ReplayDeletion.test_BK1_*`; `c14a_ingestion_identity_reused`, `c14a_replay_forgets_ingestion_binding` | Physical original purge and stable replacement, then a refused duplicate delivery. A library fixture distinguishes revisions of the same message before and after purge. A separate archive fixture replays a post-cut deletion where source identity survives only in the log. T04's old-backup redaction and restore over serving stay at 16. |
| T154, X31(t) | `DeletionCase.test_T154_*`; `c14a_delete_payload_stays`, `c14a_stage_survives` | Identical source bytes retain distinct keys and objects. Purge removes the selected primary object and unexpired stage. |
| T84, CH-3 | `DeletionCase.test_T84_checkpoint_*`, `test_CH3_*`; `c14a_r1_omit_checkpoint_edges` | Direct checkpoint citations in all four lists, preview and confirmation, and input-deleted markers on a surviving checkpoint. A link-only rendering survives with the marker. A hidden byte-copy rendering changes confirmation and is purged without disclosing its identity in preview rows. T84's archive branches move to 14b and Tier A's CH-3 vector branch to 10b. |
| T155, V-6, CH-3, T168, P-9 | `DeletionCase.test_T155_*`, `test_T168_*`, `PureDeletion.test_T155_*`; `c14a_segment_*`, `c14a_e2_*`, `c14a_debt_*`, `c14a_overdue_*`, `c14a_ingestion_admission_off` | E1/E2 bodies are rewritten through the controller with real debt, survivor and locator checks and warm key-cache eviction. Clock-aged fixtures cover throttle expiry, retained deadline evidence and isolation of due-schedule failures. They are small fixtures. P-9 and T168 against 24 h under D-128 move to 14b and Tier A's V-6 branch to 10b. |
| KMS-1, ENC-1(k), BK-8 | `DeletionCase.test_KMS1_*`, `test_ENC1k_*`, `test_unused_derived_key_cleanup_*`, `test_BK8_*`; `c14a_kms_required_for_barrier_receipt`, `c14a_ack_before_protected_receipt`, `c14a_key_wrap_retained`, `c14a_r1_ignore_index_dependencies`, `c14a_no_startup_destruction` | KMS refusal, barrier during outage, failed purge, protected acknowledgement on recovery, and startup finishing scope-key removal. The unused-key fixture clears seeded wraps and preserves the live sentinel. The index guard fixture isolates a real published E1 segment and a ready marker. Registry-backed retention, Tier A and persisted hubs are outside that fixture. |
| BK-1, BK-2, BK-7 | `DeletionCase.test_BK1_*`, `test_BK2_*`, `test_BK7_*`, `ReplayDeletion.test_BK2_*`; `c14a_pin_ignored`, `c14a_key_archive_ignored`, `c14a_r1_archive_stops_at_retirement` | Held archive pin, cut-bounded copy visibility and key hold, seeded exit and outside-copy attestation, and a content-free deletion log. The two-archive test inspects the later archive's wrapped key and verifies retention after removing the earlier archive. Provider exits, backup triggers, reconciliation and BK-5's standing line move to 14b. |
| Schema and anchors | `test_migrate.AppliedSchema`, `test_skeleton.McpServer`, `review_mutants.py` | Schema 17 inventories core-private checkpoint citation metadata. The 36 `c14a_` hand mutants name their intended tests. Run the PostgreSQL control and mutants with `UPMS_MUTANT_MODULES="tests.test_deletion tests.test_lifecycle tests.test_migrate"` and `UPMS_MUTANT_PREFIX=c14a_`. |
| `test_lifecycle.SocketBarrier`, skip probe (Claude, 24 November 2026) | T02(c) and T02(d) now run whenever `upmsd` gets the kernel-bound peer handle (`SO_PEERPIDFD`, I-81). The earlier condition tested `os.pidfd_open`, the unbound fallback, so a Python built without it skipped both tests on a kernel that supports the bound handle. Found by the 12-to-14a mutant run (`c13b_uncertain_nonblocking`). | Unix sockets. Results: `review_mutants_result_increments_12_to_14a.md` (413 of 421), `_rerun.md` (6 TCP), `_unix.md` and `_unix2.md` (Unix). |
| Replica handoff | PURGE-M, D2-status, BK-3, BK-6 and other replica stimuli | Increment 15 owns mirror/staging acknowledgement, standby replay and disable/resynchronization evidence. Those surfaces stay pending in 14a. |
| Mutant follow-up, increments 12–14a | `test_session_capture` (§5.2, C-2), `test_overview` (COORD-1, T36), `test_deletion` (T150) | Checkpoint acknowledgements and retries use the default accounting bucket (`c12_checkpoint_task_ref_in_accounting`). C-2 loses the object again after on-demand publication and checks the exact content-free refusal (`c12_lost_payload_invented`). COORD-1 consumes every page and excludes a change before the watermark and the checkpoint at it (`c13a_context_overlay_cut`). T36 exercises the projection guard on a corrected source still readable through inspection (`c13a_overview_regeneration_hook`). T150 requires the marker on the declaration itself across all evidence pages (`c14a_authored_marker`). |


None of these is a full qualification of its case; each realizes the part named.

### Increment 14b archive branch inventory

| Evidence | Test and mutant owners | Branch and limits |
| --- | --- | --- |
| T84, BK-5 DEL-COPY, C-12.6-25–29, C-14.5-15/16/18/24 | `test_archive_ops.ArchiveDeletion`, `ReconcileAfterRestore`, `ArchiveOpsLogic`; `c14b_provider_*`, `c14b_archive_closure_hidden`, `c14b_unknown_provider_*`, `c14b_hide_outside_notice`, `c14b_done_without_outside_attestation`, `c14b_known_copy_*`, `c14b_reconcile_*`, `c14b_scan_*`, `c14b_source_*`, `c14b_remote_residual_*`, `c14b_residual_*`, `c14b_ignore_reconciliation_on_replay`, `c14b_no_deletion_trigger` | A purged cut triggers a single-copy target while dated targets wait for their own schedule. The earlier copy leaves, and a new archive can hold the pending key. An ordinary provider-held copy waits for its stated bound or the owner's attestation under unknown retention. A listed restore target, an empty listing with an invisible residual, interrupted and unreachable scans, both scan states across another restore, `--none`, policy expiry at the bound, and the standing untracked-copies line have separate assertions. Closure is projected next to copy state. The historical log record without closure and failed managed removal after replay remain an assembled BK-5(f) trajectory. |
| BK-1 ARCH-RT, BK-2 COPY-POL, BK-4 CONTAIN | `test_backup.KitAndBuild`, `Publication`, `Remote`, `test_restore.ArchiveOnly`, `Containment`, `test_deletion.DeletionCase`, `ReplayDeletion`, and `test_archive_ops.ArchiveDeletion` | Existing checked paths include archive format, isolated restore, pin delays, failed publication, post-purge key custody and purge under containment. New target transfer uses the existing publication owner. Restore over a live instance, redaction from an old backup, and full contained-scope review across F-MULTI remain later branches. |
| BK-7 PRIV-TRIG, §3.2 | `test_archive_ops.ArchiveOpsLogic`, `ArchiveDeletion.test_BK7_missed_slot_runs_once_after_start`, `TransferProcess`; `c14b_no_missed_schedule`, `c14b_daily_slot_*`, `c14b_shutdown_*`, `c14b_transfer_collision_refusal_removed`, `c14b_archive_agent_admitted` | Local wall time, catch-up from durable state, a budgeted L0 warning, open request handling while the shutdown attempt runs, elapsed-time recording, and the separate transfer's descriptor and collision behavior. The bound provider, private configuration scans, actual SIGKILL and SIGTERM with a stalled F-REMOTE and concurrent capture, and a server-side transfer after local cancellation need the integrated fixture. |
| BK-8 BK-CONF, §15, O-5 | `test_archive_ops.ArchiveDeletion.test_BK8_*`, `test_O5_*`, `test_backup.KitAndBuild` and `test_keys.ScopeKeys`; `c14b_backup_config_no_reauthentication`, `c14b_kit_confirmation_ignored`, `c14b_schedule_rotates_too_early` | Owner reauthentication and kit confirmation, public recovery-log fields, wrapper creation and rotation on the due boundary, stable registry uniqueness digests and duplicate refusal. Recovery-key replacement and signing-key continuity reuse the archive and restore fixtures. Production profile custody of the recovery kit remains owner-controlled. |
| X8, C-6.2-10, KMS-1 | `ArchiveDeletion.test_X8_*`, `test_deletion.DeletionCase.test_KMS1_*`; `c14b_result_surface_missing`, `c14b_offer_retry_loses_receipt` | The offered record and deletion preview are released, live purge clears both protected result records, and retries keep their identities and outcome. Status exposes the result-record surface. KMS-1 retains the 14a outage and barrier fixture. Legacy protected results without recorded reverse dependencies remain open. |
| P-9, T168, U2 | `ArchiveDeletion.test_P9_T168_development_real_segment_and_interrupted_rewrite`, `DeletionCase.test_T155_V6_CH3_debt_and_physical_E1_E2_rewrites` and `test_T168_overdue_target_is_failed_and_admission_throttles`; `c14b_deleted_postings_serve_after_rollback` | Real encrypted E1 rewrite, local elapsed time and barrier-to-purge time against 24 h, visible debt, and an injected in-transaction crash. The test covers a small burst with interleaved ingestion. The 10 GiB pilot workload needs a bound maximum segment size, sustained 1 event/s ingestion for P-9, and D-128's lifecycle mix, 1,000 deletions/hour burst, tier concurrency and reserved I/O for T168. D-179's proxy remains Gate 0 feasibility only. |
| Deferred | T84 replica, PURGE-M, D2-status, BK-3, BK-5(r1,r2), BK-6 replica | Increment 15 owns mirror and standby, disabled secondary, resynchronization and replica continuity. Increment 16 owns restore over the serving instance and old-backup redaction restore. Increment 10b owns Tier A. |

The 41 `c14b_` hand mutants each name their intended tests. For the PostgreSQL run, select `UPMS_MUTANT_PREFIX=c14b_` and include `tests.test_archive_ops`, `tests.test_deletion`, `tests.test_backup` and `tests.test_restore` in `UPMS_MUTANT_MODULES`. The anchor preflight is offline. The descriptor test uses rclone's local backend. The separate-process transport test requires working Unix socket data transfer.

#### Increment 14b round-one review repairs

| Finding | Development checks and mutant labels |
| --- | --- |
| F-1 | `ArchiveDeletion.test_BK8_reconcile_requires_direct_entry_and_logs_owner` covers both reconcile modes. The unknown-provider case covers copy attestation. Both reject absent or wrong credentials, a missing reason, and an MCP peer without committing an attestation. Positive cases check logged principals. The restored-snapshot replay case checks the owner's idempotency bindings. Mutants `c14b_reconcile_no_reauthentication`, `c14b_attest_copy_no_reauthentication` and `c14b_reconcile_attributed_to_service`. |
| F-I14B-A01 | `ArchiveDeletion.test_BK7_maintenance_reads_committed_configuration_and_survives_exception` pauses a real committer transaction after a provisional insert and coordinates the scheduler before rollback. A later injected exception records its class and the next tick runs. Mutants `c14b_archive_reads_committer_transaction` and `c14b_maintenance_dies_on_unexpected_exception`. |
| F-I14B-A02 / F-2 | `FreshArchiveOverview.test_BK7_never_configured_L0_warns_and_accounts_on_paged_delivery` follows continuations and compares each rendered page size with the release ledger and L0 bound. The configured case remains. Context fixtures follow continuations and the checkpoint retains its leading position. Mutant `c14b_unconfigured_L0_warning_hidden`. |
| F-3 | `ArchiveDeletion.test_BK5_attest_copy_refuses_managed_archive_states` refuses attestation in staged, verified and current states. It checks the inventory and deletion status. Mutant `c14b_allow_managed_copy_attestation`. |
| F-5 | `ArchiveDeletion.test_BK7_shutdown_timeout_records_only_stalled_target` uses the shutdown clock and local target boundary. The first target retains success, the second records timeout under the same archive identity, and its prior claims remain possible. Mutant `c14b_timeout_duplicates_completed_target`. The actual signal and provider-stall branch still needs the assembled fixture. |
| F-7 | The T168 interruption case checks explicit reads and real published E1 evaluation after transaction rollback. `c14b_deleted_postings_serve_after_rollback` removes E1's tombstone filter. `ArchiveOpsLogic.test_BK7_unrecorded_refusal_backs_off_until_clock_boundary` verifies both refusal reasons and the retry boundary. Mutant `c14b_unrecorded_refusal_never_backs_off`. The two `c14b_*_excludes_exact_deadline` mutants test equality with the stated deadline. `c14b_transfer_collision_refusal_removed` exercises the explicit refusal and keeps rclone's ignore-existing guard. |

#### Increment 14b round-two review repair

| Finding | Development checks and mutant label |
| --- | --- |
| N-1 / F-I14BR-A01 | `ArchiveDeletion.test_BK5_failed_publication_attestation_releases_deletion_and_key_holds` disconnects a local target after a partial write. `test_BK5_ownership_unproven_copy_exits_after_owner_removal` damages a claimed name's header and checks the I-22 refusal to remove it. Both verify that a failed copy holds deletion completion and data-key destruction until owner attestation updates the inventory. `ReplayDeletion.test_BK5_failed_copy_attestation_replays_after_restore` replays a post-cut failed inventory record and its owner attestation, preserving attempt, claims and closure. Mutant `c14b_failed_copy_attestation_leaves_inventory_held`. |

### Increment 15a replica core branch inventory

Run the local two-cluster suite with the pinned environment on a host that supports owner-private Unix sockets. Both PostgreSQL clusters use the same selected transport. The log remains a separate Unix endpoint in both runs. The replica pair owns an isolated primary, a physical slot and a standby built with `pg_basebackup`. The class fixture registers both cleanup actions before startup and the outage cases restart the current standby handle.

```bash
UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -B -m tests tests.test_replica
UPMS_PG_TCP=1 UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -B -m tests tests.test_replica
PYTHONPATH=src:. ENV/bin/python -B tests/review_mutants.py --check-anchors
```

| Evidence | Test names in `test_replica.py` | Branch and mutant oracles |
| --- | --- | --- |
| RL-1(a), C-6.1-4, C-14.2-2/9/11, C-14.3-7, C-18-26 | `test_RL1a_log_only_outage_does_not_block_capture_or_release`, `test_RL1a_deadline_covers_the_whole_pending_prefix`, `test_RL1a_deadline_expires_without_ack_even_after_durable_write` | Pending receipt, same-request retry, real direct capture and MCP expand/send during log-only outage, previously resolved receipt amid a new outage, shared 5 s send budget and a response after expiry. The two deadline tests use deterministic streams and clocks. Mutants `c15a_log_deadline_relaxed`, `c15a_operation_without_remote_ack` and `c15a_replay_waits_for_unrelated_log_work`. |
| RL-1(b,c), C-13.1-5, C-14.3-8/9, C-18-28 | `test_RL1b_c_standby_and_shared_outages_withhold_acknowledgement_and_release`, `test_RL1b_native_sync_commit_uses_bound_standby`, `test_RL1b_local_commit_remains_unacknowledged_until_replay` | Standby stopped alone, both services stopped, recovered same-ID capture, real native synchronous settings, paused replay after local commit, and an exact release error. Mutants `c15a_no_native_sync_commit`, `c15a_commit_ack_before_standby_proof`, `c15a_stored_result_without_standby_proof` and `c15a_wrong_release_refusal`. |
| RL-1(d–j), C-14.2-2/4/13 | `test_RL1d_service_durable_lost_ack_and_retry`, `test_RL1f_g_each_copy_precedes_its_ack_and_existing_outcome_is_reused`, `test_RL1e_f_g_i_startup_decides_after_each_interruption`, `test_RL1h_j_remote_suffix_replaces_missing_or_torn_local_tail` | Lost ACK after append, conflicting duplicate bytes, canonical outcome visibility before and after the operation ACK, injected interruptions at the three boundaries, reported durability failure after a complete local write, and local loss or torn tail with and without a remote replacement. The restart tests reopen the live instance. Mutants `c15a_log_acks_before_durability`, `c15a_log_acks_conflicting_bytes`, `c15a_log_ignores_remote_suffix` and `c15a_decision_without_remote_ack`. |
| BK-6, C-14.5-1/2/3/17/22/25 | `test_BK6_disable_overtakes_pending_work_and_signed_marker_survives_restart`, `test_BK6_restart_resynchronizes_but_core_is_not_full_protection`, `test_BK6_marker_binds_identity_position_and_time` | Simultaneous outage during a logged operation, restart after both switch failpoints, signed UTC marker on each reachable local target, WAL and log catch-up, and configured versus effective status. The full `replica` row is checked at the statement renderer. Its end-to-end positive control needs the mirror. Mutants `c15a_disable_waits_for_log_copy`, `c15a_pending_disable_ignored_at_restart`, `c15a_restart_omits_log_resync`, `c15a_unsigned_marker`, `c15a_marker_only_first_target` and `c15a_core_claims_full_replica`. |
| T13(c), X18, V-4, C-14.3-2/3, C-15-5/6 | `test_V4_X18_new_scope_key_is_secondary_durable_before_first_wrap`, `test_T13c_X18_promoted_standby_has_canonical_result_and_rotated_key`, `test_X18_second_file_has_complete_state_after_primary_key_store_loss` | Failed new-key copy preserves the old live version. Successful rotation is followed by secondary promotion and loss of the primary log and key file. Increment 15b adds loss of the primary payload directory and verifies secondary payload decryption. Mutants `c15a_use_key_before_second_member` and `c15a_snapshot_omits_named_keys`. |

The 27 `c15a_` entries in `review_mutants.py` give intended methods. The 8 round-one entries use the `c15a_r1_` prefix. Select `UPMS_MUTANT_PREFIX=c15a_` and include `tests.test_replica` and `tests.test_archive_ops` in `UPMS_MUTANT_MODULES`.

| Still owed | Case branches and Appendix B |
| --- | --- |
| 15b | See the replica branches and transport matrix below. |
| 16 | Assembled node/site and corruption restore, including T13(c,d,f,g) and the coverage, no-resurrection and idempotency checks. RL-1 assembled restore outcomes, correction/deletion voids (k), restored identities and receipts (l,m), reverse comparison of ordinary restart and recovery-cut restore (n), and prior-restore containment. BK-3 restore over the live/serving instance. X18 and V-2 recovery sequencing per fault class, inventory, full surface scans, and RPO/RTO tests at the designated boundary. |
| 18, 20 and deployment | Apply the workplan §4.1 exceptions for adopted values and qualification. Optional online-replica P-2, P-3 and P-10 stay unrun. Profile 0.60 keeps its archive binding. |

#### Increment 15a round-one repairs

| Review finding | Tests and mutant |
| --- | --- |
| F-1 | `test_BK6_preflight_accepts_only_this_instances_marker_names` checks own final and staging names and rejects adjacent instance and invalid-position names. `ReplicaArchiveCase.test_BK6_marker_targets_stay_exclusive_through_archive_rotation` uses a dedicated single-tenant database (profile §3, F-I7-01), validates a replica-mode archive with a captured payload, and checks that both markers survive subsequent local and F-REMOTE rotation. `test_BK6_reconcile_does_not_add_disable_markers_as_copies` checks a restored inventory scan. Mutants `c15a_r1_markers_are_foreign` and `c15a_r1_markers_are_archives_in_reconcile`. |
| F-15A-A01 | `test_BK6_committed_enable_survives_lost_reply_in_live_daemon` and `test_BK6_committed_disable_survives_lost_reply_in_live_daemon` inject loss after a separate primary connection observes the new revision, before the daemon updates runtime. They check recovery by same-ID retry and background resolution, subsequent commits with the standby absent, and an old receipt after a newer switch. Mutant `c15a_r1_uncertain_switch_keeps_old_runtime`. |
| F-15A-A03 | `test_BK6_local_marker_stages_recovers_and_keeps_a_valid_final` checks the actual local target's interrupted move, retry and existing final inode. `test_BK6_interrupted_marker_transfer_recovers_local_and_remote_worker` leaves a partial final through the transfer adapter after staging, then retries and verifies both signatures and identical bytes. F-REMOTE uses rclone's local test backend and the separate worker. Mutant `c15a_r1_marker_published_in_place`. |
| F-2 | `test_RL1_disabled_replica_binding_propagates_startup_kms_failure` leaves an undecided log entry with the replica bound and disabled. The startup KMS fault propagates while serving is gated. A later healthy startup resolves the same request. Mutant `c15a_r1_disabled_startup_ignores_kms_failure`. |
| F-3 | `test_BK6_mode_and_protection_are_independent`, `test_BK6_restart_resynchronizes_but_core_is_not_full_protection` and `test_BK6_marker_targets_stay_exclusive_through_archive_rotation` check configured mode, warnings and loss row at status and in a verified archive manifest. Mutant `c15a_r1_mode_depends_on_synchronization`. |
| F-4 and SC-I15A-01 | `test_RL1h_j_unreachable_copy_refuses_start_after_torn_or_missing_local_tail` checks a torn frame, an empty file and a clean cut that omits a recorded canonical position. `test_BK6_frame_boundary_media_loss_stops_serving_on_position_conflict` supplies a clean prefix that conceals an off-site pre-canonical operation. It checks the re-enable conflict, the serve gate and the preserved off-site frames. Mutants `c15a_r1_accept_missing_or_torn_log` and `c15a_r1_serve_after_position_conflict`. |

| Increment 15a mutant follow-up | Strengthened oracle |
| --- | --- |
| `c15a_wrong_release_refusal` | RL-1(b,c) obtains a committed release right before the outage and checks the bare `release_unavailable` on `begin_send` over the owning MCP connection. The recall checks also remain. The send control exposes the refusal without a second release accounting attempt. |
| `c15a_restart_omits_log_resync` | BK-6 checks that startup log reconciliation stays pending while the copy is unreachable. It establishes a local suffix missing from the off-site copy before retry, then verifies that all its frames reached the off-site copy. The WAL replay and protection assertions also remain. |

### Increment 15b replica branch inventory

`ReplicaMirrorCases`, `ReplicaBackups`, the V-4 test in `ReplicaCases` and the promotion test in `ReplicaNodeLoss` need two PostgreSQL clusters on the selected TCP or Unix transport plus the independent Unix log socket. `ReplicaBackups` uses a dedicated single-tenant database and the real PostgreSQL archive command. `ReplicaContinuityLogic` uses files and crypto without PostgreSQL or Unix sockets. `ReplicaArchiveCase` retains the 15a dedicated single-tenant archive fixture and additionally needs rclone. Use `UPMS_MUTANT_PREFIX=c15b_` and include `tests.test_replica` for the 24 hand mutants.

| Evidence | Test names in `test_replica.py` | Branch and intended mutants |
| --- | --- | --- |
| C-2, V-29, C-8.2-9/10/13/15 | `test_C2_mirror_stage_is_required_and_recovers_missing_primary`, `test_C2_V29_mirror_rechecks_staged_bytes_before_publication` | Refusal before commit, durable mirror publish, ciphertext recovery and a read after restart, and the repair list when both copies are missing. `c15b_capture_without_mirror_stage`, `c15b_mirror_ack_before_publish`, `c15b_startup_ignores_mirror`. |
| BK-6, C-14.5-2/3/25 | `test_BK6_healthy_replica_with_no_archives_has_no_L0_warning`, `test_BK6_marker_targets_stay_exclusive_through_archive_rotation` | No warning with a synchronized replica and zero archives. An unavailable mirror object withdraws effective protection. Portable archive validation observes effective protection at the cut. `c15b_ignore_mirror_in_protection`, `c15b_healthy_replica_warning`, `c15b_manifest_omits_synchronized_replica`. |
| PURGE-M, D2-status, C-12.6-20/21/22, C-12.7-3/4/8, X31(t/u) | `test_PURGE_M_D2_status_waits_for_mirror_and_standby` | Separately block mirror removal and standby replay. Inspect pending replay under the outage, then page `deletion_status` after replay resumes and before advancing purge. Verify mirror staging removal, mirror debt, releases and retained exceptions. `c15b_purge_skips_mirror`, `c15b_purge_skips_staged_mirror`, `c15b_purge_skips_replay`, `c15b_status_hides_release`, `c15b_status_hides_mirror_debt`. |
| BK-5(r1/r2), L-6, C-14.5-22 | `test_BK5_r1_disabled_secondary_leaves_by_verified_resynchronization`, `test_BK5_r2_disabled_secondary_leaves_only_by_owner_attestation` | Preserve disabled mirror, staging and standby custody until verified removal or owner attestation. `c15b_disabled_copies_disappear`, `c15b_no_resync_exit`, `c15b_no_secondary_attested_exit`. |
| BK-3(ii/iii/vi/vii), C-14.4-23/28/30 | `test_BK3_ii_iii_replica_head_requires_both_witnesses` | Marker observed and continuity refused, target unreachable and owner declines, no marker with affirmative continuity, and unknown continuation. `c15b_continuity_ignores_marker`, `c15b_continuity_assumes_attestation`. This checks the library decision. Increment 16 owns the assembled owner command, log record and serve gate. |
| T84, V-16, C-14.3-6, V-58 | `test_V16_T84_matched_physical_cut_and_rotation`, `test_V16_wal_interval_and_daily_7_day_retention`, `test_V16_spool_durability_collision_and_secondary_uses_encryption`, `test_V16_one_base_a_day_with_its_snapshots_and_expiry_at_seven_days`, `SecondaryWalInRealTime`, `SecondaryWalPath`, `WalOutcomes` | Preview before confirm, ordered deletion states while a fixed set of backups holds it, rotation, matched cuts over eight simulated days, exact named WAL coverage and encryption. T84 completion under continuous backup production is open (I-164 and SC-I15B-01). `c15b_weekly_base`, `c15b_fourteen_day_retention`, `c15b_skip_serving_blocked`, `c15b_wal_gap_allowed`, `c15b_keys_at_next_cut`, `c15b_ship_plaintext_wal`. |
| V-4, T13(c), X18 | `test_V4_X18_new_scope_key_is_secondary_durable_before_first_wrap`, `test_T13c_X18_promoted_standby_has_canonical_result_and_rotated_key` | Mirror capture after rotation, and actual decryption from the promoted standby's mirror with only secondary key state. Existing `c15a_use_key_before_second_member`, `c15a_snapshot_omits_named_keys` and the 15b mirror mutants apply. |
| BK-6, N-1/N-3, SC-I15A-01 | `test_BK6_configuration_pending_refuses_the_old_mode`, `test_BK6_log_conflict_status_overrides_the_mode`, `test_BK6_frame_boundary_media_loss_stops_serving_on_position_conflict` | Pending admission refusal and structured conflict in status and RPCs. `c15b_ack_old_mode`, `c15b_hide_log_conflict`. |

At 16, assemble restore into a serving instance, BK-3 head selection and durable attestation, RL-1's restore branches, T13(d/f/g), the rest of X18's fault-class recovery, and the assembled no-resurrection and status checks. X26's archive-key authorization remains SC-I12C-01. The workplan §4.1 adopted-value and qualification exceptions stay at 18 and 20. P-2, P-3 and P-10 stay unrun under the archive pilot binding.

#### Increment 15b round-one repairs

| Finding | Test and intended mutant |
| --- | --- |
| C01 / A02 | BK-5(r2) forces asynchronous replay of a post-disable capture, stops the standby, then checks its listed copy and pending key until attestation. The offline custody test checks the verified-resync boundary. `c15b_r1_post_disable_standby_unlisted`. |
| A01 | PURGE-M leaves young publication files on both stores before purge. The offline object-store test checks that cleanup is unit-scoped within the same shard. `c15b_r1_purge_leaves_publication_temps`. |
| C06 / A03 | T84 closes a real WAL segment, keeps it in the bound primary spool while disabled, and checks the deletion and key holds without shipment. `c15b_r1_uncatalogued_wal_spool`. |
| A04 | T84 checks that a later physical base lists custody of an already purged unit. V-16 checks the common recovery cut and distinct base and logical-snapshot ranges. `c15b_r1_logical_interval_for_physical_base`. |
| C03 / C04 | BK-6 retains the synchronized protection row with a pending mirror deletion. The offline CLI test requires a mirror or the explicit `--test-replica-core-only` flag. `c15b_r1_pending_purge_withdraws_replica`, `c15b_r1_replica_flag_omits_mirror`. |
| C05 | BK-3 rejects affirmative continuity when the signed marker equals the head. `c15b_r1_marker_at_head_ignored`. |
| C07 | The historical-base test rotates the last current cut, injects a build failure and checks both status RPCs. `c15b_r1_physical_backup_failure_hidden`. |
| T02(c) / X15 | `SocketBarrier.test_T02c_X15_owner_exit_aborts_after_partial_write` waits for the committed replacement by inspecting canonical rows. The history poll could itself be fenced at `begin_send`. The partial-write, still-pending mutation, owner exit, abort and exposure assertions remain. The other socket and release barrier polls inspect a failpoint or database state. |

The added replica host cases need two PostgreSQL clusters over TCP or Unix and a Unix log-copy socket. The physical backup tests each own a single-tenant database. T84 feeds closed WAL segments into its bound spool to keep the fixed-copy phase finite. The offline cases in `ReplicaContinuityLogic` require neither PostgreSQL nor a socket. V-16 with Amendment 5: `SecondaryWalInRealTime` asks that each commit is durable on the secondary within 900 s, in three cases side by side of up to about seven minutes. It stops once every outcome is known; `UPMS_V16_FULL_WINDOW=1` keeps the worker running through the final deadline (about 21 minutes), and only such a run can be kept as evidence for V-16. It prints what the run is bound to before the first commit (`V-16 bound`) and what it saw at the end (`V-16 record`). Each required chain starts at the published base backup, which is opened and checked first. PostgreSQL logs each switch by its timer, so another switch makes a case inconclusive. `SecondaryWalPath` checks the same path, a commit across a segment boundary, PostgreSQL's backup history files (F-S1-05) and the faults without the timer, `WalOutcomes` the comparison with the deadline (offline), and `ReplicaDailyBases` eight simulated days of base backups, each opened and compared with its own cut. Restore from a physical cut remains unrun.

#### Increment 15b round-two repairs

| Finding | Test and intended mutants |
| --- | --- |
| F-15BR2-A01 | `test_T84_secondary_wal_process_death_residue_is_catalogued_and_rotated` exits the publisher process immediately before the final link. It inventories the surviving named file, retries publication and checks filesystem absence before the rotation records an exit. `test_T84_unidentified_physical_files_hold_until_absence_is_verified` exercises conservative holds in both directories and checks that a missing repository path cannot establish removal. Mutants `c15b_r2_physical_residue_survives_rotation` and `c15b_r2_unknown_physical_files_unlisted`. The files and process are real and the database boundary is a test double. |
| F-15BR2-A02 / N-1 / N-3 | `test_BK5_pre_enable_deletion_keeps_recorded_state_and_exits_only_standby` exercises both recorded completion states, the effective status and flag while disabled, and verified standby-only exit. `test_BK5_effective_status_holds_all_copy_kinds_without_reversing_recorded_state` checks the projection and forward-only rule offline. Mutants `c15b_r2_status_hides_secondary_custody`, `c15b_r2_moves_recorded_state_backwards`, `c15b_r2_completed_secondary_exits_skipped` and `c15b_r2_pre_enable_deletion_lists_mirror`. Populated upgrade from the unreleased revision is outside this round under D-147. |
| N-2 | `test_BK5_side_effect_result_key_follows_disabled_standby_custody` verifies replay of a sealed preview result before standby loss, then checks its listed standby and pending key until verified resynchronization. Mutant `c15b_r2_side_effect_key_loses_standby_hold`. |

The BK-5 host regressions use two PostgreSQL clusters over TCP or Unix and a Unix log-copy socket. Select the seven round-two mutants with `UPMS_MUTANT_PREFIX=c15b_r2_`.

#### Increment 15b round-three repairs

| Finding | Test and intended mutants |
| --- | --- |
| F-15BR3-A01 / R3-1 | `test_BK5_side_effect_result_key_retires_after_verified_resynchronization` verifies the replica before purging the unit, then checks retirement and destruction of its preview result key and replay of the destruction. `test_BK5_result_key_retirement_requires_resync_after_disable` exercises the retirement path on both sides of the verification boundary with database doubles. `c15b_r3_later_result_retirement_keeps_hold` restores the stale hold. The offline test also detects `c15b_r2_side_effect_key_loses_standby_hold` through its unverified branch. |
| R3-2 | `test_BK5_physical_residual_attestation_can_exit_unreachable_or_disabled_secondary` checks both exits, the refusal while healthy and the per-deletion scope of the attestation. `test_T84_secondary_ignores_only_empty_root_lost_found` checks the empty directory and the hold for a recovered file. |
| R3-3 | `test_T84_secondary_listing_error_preserves_holds_and_allows_custody` injects `EIO` at the secondary root and inside a bundle, checks failure status and proceeds with primary spool custody. |
| Unix PURGE-M failure | `test_PURGE_M_removes_young_publication_residue_on_both_nodes` waits for `complete`, since a tick can advance past `purged_live` before the fixture reads status. It still checks removal of both young temporaries. The existing `c15b_r1_purge_leaves_publication_temps` mutant covers residue cleanup. |

The BK-5 and PURGE-M host cases use two PostgreSQL clusters over TCP or Unix and require a Unix log-copy socket. The `ReplicaContinuityLogic` cases run offline.

#### Increment 15b round-four repairs

| Finding | Test and intended mutants |
| --- | --- |
| F-15BR4-A01 | `test_T84_incomplete_secondary_scan_holds_uncatalogued_custody` puts recovered bytes before a nested `EIO`, then checks the canonical residual, pending key and deletion through the real catalogue and purge controller. A readable scan preserves the hold until the bytes are removed. The offline `test_T84_secondary_listing_error_preserves_holds_and_allows_custody` checks the catalogue writes at the database boundary, including recognized artifacts found before failure. `test_T84_incomplete_secondary_scan_blocks_custody_if_hold_write_fails` checks that the custody guard stays closed and the backup tick can attempt primary rotation first. Mutant `c15b_r4_secondary_scan_error_omits_hold`. |
| F-15BR4-A02 / R3-2 | `test_BK5_physical_residual_attestation_can_exit_unreachable_or_disabled_secondary` now checks the attested exit on the deleted unit's key, the surviving global row and the unaffected unit's hold. It and the offline `test_BK5_physical_residual_attestation_requires_unreachable_or_disabled_target` target `c15b_r4_reachable_residual_attestation_allowed`. |
| R3-3 / `lost+found` | `test_T84_secondary_listing_error_preserves_holds_and_allows_custody` also targets `c15b_r4_secondary_scan_error_aborts_custody`. `test_T84_secondary_ignores_only_empty_root_lost_found` targets `c15b_r4_empty_lost_found_holds_custody`. |

The T84 incomplete-scan and BK-5 attestation host tests use two PostgreSQL clusters over TCP or Unix and require the Unix log-copy socket. Select the four mutants with `UPMS_MUTANT_PREFIX=c15b_r4_`.

### Increment 16a restore branch inventory

The implementation is based on `621b508` under SSDP 7.2.1. Cases remain open for assembled reconciliation. The process fixtures run the owner commands and serving `upmsd` over the Unix control socket. Replica stimuli use the 15b F-MODE fixtures with an independent Unix log service. The source test cluster can use TCP or Unix. Recovered clusters use the product's Unix-only PostgreSQL setting. The local-target return fixture does not exercise a provider. `RestoreLogic` needs no PostgreSQL.

| Evidence | Tests in `test_restore_assembly.py` | Branch and intended mutants |
| --- | --- | --- |
| BK-3 (v), (viii), C-14.4-23/29 | `test_BK3_v_viii_head_selection_checks_length_and_local_provenance` | A local copy lacks provenance even when numerically current. A newer replica obstructs proof from the live writer's older log. `c16a_in_place_ignores_newer_replica`, `c16a_copied_log_proves`. |
| BK-3 (iii), C-14.4-28/30, C-14.1-15 | `test_BK3_iii_owner_attestation_is_durable_before_serve_and_replays` | Recovery-only socket refuses capture. Wrong live owner credential refuses affirmation. Affirmation binds the head and markers, commits the canonical and log observations, opens the gate and survives replay into the older cut. `c16a_missing_continuity_reauthentication`, `c16a_capture_before_proof`, `c16a_continuity_record_omitted`, `c16a_continuity_replay_omitted`. |
| BK-3 (ii), (vi), (vii) | `test_BK3_ii_vi_marker_blocks_affirmation_and_vii_unknown_stays_closed` | Disable marker defeats affirmative continuity. An unreachable target and an unknown answer stay unproven until archive acknowledgment. `c16a_marker_ignored`, `c16a_unknown_opens`. |
| BK-1 live, BK-11(e), T156, C-14.4-17/18/22 | `test_BK1_BK11e_T156_live_archive_is_first_and_new_credentials_gate_reading` | Confirmed old-cut replacement requires live reauthentication and leaves a verified local archive. The restored endpoint uses the new credentials and rejects the old history snapshot. E0 reads while E1 and A are unavailable. Gap appears in targeted and history coverage. `c16a_live_archive_not_published`, `c16a_live_confirmation_skips_reauthentication`, `c16a_gap_omitted`, `c16a_e1_claimed_ready`. |
| BK-11(g), BK-1 test restore | `test_BK11g_test_restore_loads_keys_replays_and_preserves_live_secrets` | Hold at mid-load to inspect scratch files and authenticate to the live instance. Kill the job and rerun. Compare live credential bytes and pending files and exercise loaded-cut validation and replay. Standalone scratch clusters have no service socket. `c16a_test_writes_provisioned_pending`, `c16a_test_stops_before_replay`. |
| T04, C-12.5-2/6 | `test_T04_old_backup_with_retained_revision_preserves_only_exact_retained_bytes` | Use an old cut containing the replacement. The original is unavailable and the retained UTF-8 bytes are exact. `c16a_drop_restored_redaction_replacement`. SC-I16A-01 governs the different pre-redaction-cut trajectory. |
| T13(d–f), V-17/V-62, X18 | `test_T13d_physical_metadata_rejects_bad_names_identity_and_naive_time`, `test_T13f_cut_between_replica_append_and_commit_replays_acknowledged_deletion` | Encrypted physical cut between durable append and canonical deletion, with widely separated position spaces. Replay permission, quota, processor and session narrowing, tag and correction, including the missing correction replacement. Purge before serving. `c16a_replay_uses_canonical_cut_as_log_position`, `c16a_tombstones_wait_for_serving`, `c16a_tag_replay_skips_restriction`, `c16a_skip_scope_config_replay`, `c16a_skip_session_grant_replay`, `c16a_missing_replacement_unlabelled`, `c16a_gap_omitted`. |
| T13(g), V-2, X18, C-15-16 | `test_T13d_g_X18_earlier_physical_cut_uses_keys_and_contains_missing_outcome`, `test_T13g_X18_promoted_cut_keeps_credentials_and_recovers_commit_by_outcome`, `test_X18_site_loss_promotes_survivor_and_replays_before_open` | Compare the earlier physical cut's missing second outcome with the promoted survivor's committed row. Load scope keys and validate payloads, preserve the server key, report physical copy custody and name the fault class. `c16a_missing_row_runs_like_startup`, `c16a_skip_scope_config_replay`, `c16a_physical_scope_keys_omitted`, `c16a_site_loss_recorded_as_node_loss`. |
| RL-1(k), (l), C-14.4-5/11 | `test_RL1k_l_voided_deletion_and_correction_never_apply_to_earlier_archive`, `test_RL1l_committed_confirmation_retry_matches_old_digest_and_returns_receipt` | Interfere after a durable append and preserve the terminal refusal. Apply neither voided operation after the earlier cut. The old confirmation matches its historical digest for the retry, rejects altered bytes and cannot authorize a new request. A missing result returns its receipt and original identities. `c16a_retry_reauthenticates_old_capability`. |
| RL-1(m), (n), C-14.4-6/8 | `test_RL1m_promotion_recovers_durable_void_before_serving`, `test_RL1m_physical_cut_holds_void_row_and_returns_original_preview`, `test_RL1n_restore_contains_undecided_entries_that_normal_restart_resolves` | Both durable copies lack the decision. A recorded void is recovered in a physical cut and promotion. For operations with absent outcomes the isolated restore keeps scopes closed, while ordinary restart resolves the same interrupted prefix. `c16a_void_outcome_recovered_as_commit`, `c16a_missing_row_runs_like_startup`. |
| BK-5, I-154/I-155, C-12.6-20/21/22, BK-1 remote read | `test_BK5_I154_only_pre_restore_units_and_keys_have_restore_holds`, `test_BK5_I155_returning_copy_must_authenticate_before_current`, `test_BK5_BK1_verified_remote_return_and_remote_scratch_read` | The pre-restore unit and key include the unresolved-copy hold. A later unit and key exclude it. Reconciliation's residual keeps the same creation bound. A returning corrupt same-name archive stays unreachable, and the authentic bytes regain current status. The F-REMOTE local backend supplies the remote download and scratch read. `c16a_retained_copy_holds_new_unit`, `c16a_retained_copy_holds_new_key`, `c16a_return_list_is_proof`, `c16a_remote_fetch_skips_bytes`. |

The first Unix-run repair adds `test_X18_without_replacement_standby_keeps_replica_enabled_but_unavailable` in `test_replica.py`. The physical metadata test also admits the producer's custody deadline that precedes seven days from the matched cut. The review repair gives RL-1(n) isolated copies of the same authenticated prefix for restore and ordinary restart (§§14.2, 14.4). RL-1(k/l) starts from a fresh archive destination with surviving off-site log proof. Its protected operations resume after the owner's disable.

The second Unix-run repair checks typed restore and log diagnostics with local fault fixtures. The BK-6 frame-boundary test now disables the replica with no background retry thread and checks that the next capture succeeds. BK-3 (iii) and RL-1 (k/l) assert archive mode after the owner's disable. RL-1 (m) promotion observes degraded replica mode and tests the terminal receipt after local-only recovery. The physical cut cases still need a PostgreSQL run with the stage-specific diagnostics.

The third Unix-run repair adds an offline V-16 publication check that withholds the final segment across a WAL boundary. The real writer fixture checks the boundary using PostgreSQL's WAL filename. Restore fixtures distinguish connection refusal, read-only recovery and migration failure and verify the stop-before-record option for new cuts. The three physical replay trajectories still require PostgreSQL execution.

The fourth Unix-run repair tests delayed physical replay through restore orchestration. The fixture models an initial connection refusal, successful connection while still in recovery, and successful connection after replay. It also exercises the recovery deadline and an early postmaster exit with content-free diagnostics.

T13(f) uses a synthetic `per_session` binding for both the primary and the restored daemon so one resumed session can exercise its replayed grant independently of the other (§4.3). The fixture checks that both keyed, open session rows are in the physical cut and survive the proven restore with the KMS present (§14.7). The T13(d/g) physical and RL-1(m) physical cases exercise other recovery properties and do not test session resumption.

#### Increment 16a review repairs

| Finding | Test and branch | Intended mutant |
|---|---|---|
| A01, BK-3(iii) | `test_BK3_iii_owner_attestation_is_durable_before_serve_and_replays` checks both actual log copies, both commit decisions, and later replay of the owner's disable. `test_BK3_iii_offsite_lost_acknowledgments_leave_restore_closed_and_retryable` loses first the attestation decision response and then the restore decision response. Each refusal keeps capture closed, and the same authorization resumes. | `c16a_r1_archive_drops_offsite_endpoint` |
| A02/F1, BK-3(iii), D-123 | The fresh archive fixture commits a capture after the cut. After affirmation the point lies inside the reported possible loss interval and the event is absent. Status, history, targeted expand and overview agree on the gap. | `c16a_r1_affirmation_erases_canonical_gap` |
| A03, D-123 | `test_D123_deadline_after_reading_restore_gap_keeps_coverage` expires the scan just after reading the gap. `test_D123_empty_locator_fallback_charges_mandatory_restore_coverage` forces the empty-locator fallback and the bounded refusal when the mandatory lines cost too much. Both are in `test_overview.py`. | `c16a_r1_deadline_drops_restore_coverage`, `c16a_r1_empty_locator_drops_restore_coverage` |
| F2, BK-1/BK-11(e), T13(d/g) | `test_BK1_BK11e_stopped_instance_requires_live_owner_and_verified_archive` checks a wrong credential, an unreadable destination and a valid guarded exchange. The T13(d/g) corruption fixture checks retention, protection reporting and refusal of a second exchange while the original remains. | `c16a_r1_stopped_archive_skips_guard`, `c16a_r1_physical_deletes_unarchived_cluster` |
| F3, BK-1/BK-5 | `test_BK5_BK1_crashed_staging_is_custody_until_startup_sweeps_it` kills the restore after loading and before exchange, inspects deletion custody and verifies startup removal. `test_BK5_restore_start_sweeps_staging_and_keeps_retired_custody` checks stop and sweep at the next restore while keeping a marked retired directory. | `c16a_r1_startup_leaves_staging`, `c16a_r1_staging_is_not_custody`, `c16a_r1_restore_start_leaves_staging` |
| F4, BK-1/X12 | `test_BK1_X12_proven_pre_redaction_cut_purges_original_and_labels_missing_replacement` inspects the object store after replay purge and before open. It checks the refusal on the original and the missing replacement in the restore record and history. SC-I16A-01 remains open for the replacement guarantee. | `c16a_r1_redaction_replay_skips_deletion` |
| F5, BK-3(ii) | `test_BK3_ii_new_marker_invalidates_the_offered_candidate_before_commit` publishes a signed marker after the owner sees the offer. It checks the revision conflict, the ineligible fresh candidate and the closed gate. | `c16a_r1_continuity_uses_stale_offer` |
| F6, I-154 | The existing I-154 deletion and key case skews timestamps in opposite directions on both sides of the restore position. | `c16a_retained_copy_holds_new_unit`, `c16a_retained_copy_holds_new_key` |
| F7, BK-11(g) | The F-REMOTE scratch test plants one stale restore-reader configuration snapshot and checks that the next read sweeps it. | `c16a_r1_restore_reader_never_sweeps` |

#### Increment 16a round-two review repairs

| Finding | Regression and mutant |
|---|---|
| A01 / N4 | `test_BK5_BK11g_crashed_test_restore_holds_deletion_until_swept` kills `upms restore test` at `restore.after_load`, verifies that the scratch payload is present, then drives the ordinary purge controller and reads public deletion status after verified archive exits. On restart the daemon removes the abandoned job and clears its custody. A second readable capture keeps the deletion off the one-hour whole-scope schedule. The test checks `serving_blocked` and drives the transition and zero-rewrite live purge in two ticks. The fixture verifies archive removal and records it through the writer's inventory transition, isolating the scheduler from continuous archive rotation. `test_BK11g_test_restore_loads_keys_replays_and_preserves_live_secrets` restarts the daemon while an independent job holds the lock and checks that it remains in custody; the next test restore sweeps it after the kill. Offline `test_BK11g_scratch_sweep_waits_for_lock_and_verifies_removal` checks lock exclusion, empty-root handling and continued custody on failed removal. Mutant `c16a_r2_test_restore_is_not_custody`. |
| A02 / N1 | `c16a_r1_affirmation_erases_canonical_gap` now drops the final recorded gap on the proven path after reconstruction. The existing BK-3(iii) oracle still checks the post-cut capture and all four coverage surfaces. |
| N3 | `test_D123_deadline_before_reading_restore_gap_reads_bounded_coverage` expires before the restore query, checks the real restored gap and SQL timeout on the fallback, and verifies content is withheld if that query is canceled. Mutant `c16a_r2_unread_restore_coverage_discarded`. |

For the review repairs, include `tests.test_overview` with `tests.test_restore_assembly` and select `UPMS_MUTANT_PREFIX=c16a_r1_,c16a_r2_`. The two I-154 fence mutants keep their original names. PostgreSQL execution and mutation evidence are pending integration.

Run the new host fixtures with `UPMS_PG_BIN=ENV/bin PYTHONPATH=src:. ENV/bin/python -m tests tests.test_restore_assembly`. Add `UPMS_PG_TCP=1` for the source test clusters over TCP. Select the hand mutants with `UPMS_MUTANT_PREFIX=c16a_` and include `tests.test_restore_assembly`. Their intended host tests and the primary control have not been executed by the implementation author. Existing mutants whose anchors moved keep their original intended mutations.

| Case | Remaining evidence or dependency |
| --- | --- |
| T04 | The cut containing the retained replacement is exercised. A cut before redaction with no other copy of the replacement is routed to SC-I16A-01. Retrieval scans of old derived forms need 10b and 11. |
| T13 | Earlier library branches and 15b promotion remain part of the control. Claude's first Unix run exposed repairable startup and cut-verification defects. The repair awaits the next PostgreSQL run. Full retrieval-facing D-123 coverage and absence use 11. |
| RL-1 | Earlier outage and startup branches remain in 15a/15b. The assembled void and retry fixtures need execution. The fixture shows a committed-position failure before replication of the void. Per-operation interruption timing across all original terminal-result and transfer trajectories still needs reconciliation. |
| X18 | Physical fixture sequencing and inventory need execution. Live provider/site transport, bounded RPO/RTO at the profile envelope and comprehensive scans are pending. The prior rotation and associated-data tests remain applicable. |
| T156 | The remaining lexical execution and absence assertions need 11. A-tier production and rebuild need 10b and 11. |
| BK-1 | Negatives, pinning and copies remain in earlier suites. The live and scratch paths need host execution. Post-restore retrieval checks need 10b and 11. |
| BK-2 | Publication and discovery are covered by earlier tests, and captures during a stalled upload by `test_stalled_upload_db`. Final reconciliation remains. |
| BK-3 | Library results for (i), (iv) and (viii) remain applicable. The continuity command and local-head variants are mapped above. Embedding, language-defer/review and processor-gate trajectories need complete fixtures and 10b/11 for retrieval. |
| BK-4 | Earlier containment and direct-entry review tests remain. The whole trajectory is in `test_contained_restore_db` (closure tests, part 3). |
| BK-5 | Earlier lost-inventory, provider and replica exits remain. The new local, F-REMOTE and residual-boundary fixtures need host execution. Continuous physical-copy retirement stays SC-I15B-01. An adopted provider retention value is needed only for the corresponding value-bound run. |
| BK-6 | Earlier mode, resync and protection fixtures remain. The recovered system stays degraded until the owner rebinds or disables its former standby. |
| BK-7 | Existing trigger and privacy cases remain. The provider and service-manager interruption scan and qualification are pending. |
| BK-8 | Earlier target configuration and mixed-mode coverage remain. Assembled reconciliation is pending. |
| BK-9 | Earlier archive/none mode cases remain. Assembled reconciliation is pending. |
| BK-10 | Previous resolution and replay cases remain. The owner socket command is available. Full fresh-preview/new-execute-at reissue for other operation kinds is pending. |
| BK-11 | See closure tests, part 4, for the branches and the secret scan. |

### Increment 16b command, resource and host branch inventory

SSDP 7.2.1, workplan candidate 4, starting commit `8e05a79`. These are development branches. Appendix B and the assembled D4 cases remain open.

| Cases and Appendix B clauses | Executable branch | Limits and remaining owner |
| --- | --- | --- |
| AUTH-1, X23, X30, V-66, BULK-1; C-4.2-1–4, C-20-1–3 and C-20-7–8 | `test_increment16b.CliAndResources` covers directory defaults, declared-file wire and bulk terminal flow. `test_increment16b_db.DaemonBranches` drives the built reads, restrictive writes, backup inspection and configuration over authenticated owners. Existing backup/restore CLI and lifecycle cases retain their own assertions. | The D4 §20 commands that require retrieval or escalation are owed to 11. The typed-span branch awaits paste-detecting input. |
| C-1, T64, T17; C-16-1–2, C-20-2 | Separate inline and declared-file limits, ZIP and malformed UTF-8, exact bytes and class R. The earlier C-1 scope quota branches run under `test_capture`, `test_session_capture` and `test_lifecycle` with the same quota owner. | The automated C-1 file subprocess/socket branch and qualifier run are pending. |
| W-18/N-18, V-37, X25, X31(w), T17, T97; C-16-3–8, C-16-13–15, C-20-5–6, C-18-11 | Real directory measurement with a controlled host-volume report, independent reserve floors, versioned allocation, competing lane admission, queue saturation, index staging recheck and status. Round one adds the startup-only margin interval, disappearing-directory errors, cached accounting without an admission-time walk, the post-staging publication reserve breach with cleanup and retry, and log-writing permission narrowing and a non-bulk deletion barrier at the reserve. Earlier debt, scheduling and purge stimuli remain under `test_deletion` and `test_archive_ops`. | W-18's growth by concurrent work is `test_allocation_growth_db` (closure tests, part 2). Pilot storage, T97's accelerated year, timing and Tier A depend on later assembly or qualification. |
| X6, T168; C-16-13–15 | Tier-0 oldest-first reserved lane, capture priority and deterministic elapsed-time accounting. | 16c-2 tests bounded append and D-205 B12 window accounting in `test_increment16c_db.Sweep` and rebuild recovery in `Rebuild`. The timed X6 run belongs to 20. Round-two fixtures in the same module cover retry after low-level failures, old-set retention, partial outcomes, a 1 MB capture, and upgrade sweep dispatch. |
| T56, X31(p); C-16-12 | Existing `test_overview.OverviewCases.test_T56_gaps_over_commit_or_time_budget_are_stale` exercises the commit cap and deadline in the same overview owner. | Preserve its PostgreSQL and assembly rerun. CAP-1, T165 and C-16-9–11 are owed to 11. |
| X5, T17, BULK-1, T84; C-16-16, C-16-18 | `DaemonBranches` lowers the preview bound, checks the cut and its constant safety statement, and verifies the actual tombstones, the authored sentinel and an authored descendant marked `input deleted`. A synthetic manifest just above 1 MiB exercises typed refusal before a deletion acknowledgement, log entry or tombstone. | SC-I16B-02 keeps BULK-1, X5 and T84 open at the corpus envelope. C-16-17 belongs to the later lineage-exclusion slice. |
| HC-1(a–f); C-16.1-1–6, including lettered clauses | Standalone fixtures cover source forms, the deadline, reaping and confidentiality. `HostWiring` checks startup and on-demand reports, the BOOTTIME schedule, private notice persistence across restart, validation, partial-reply timeout, supervisor respawn and text/JSON rendering. `DaemonBranches` checks authenticated CLI/MCP separation, status and notice consumption. | HC-1(c) runs through `test_increment16c_db.HostEntryPoint` on a host that permits local Unix sockets and ptrace. |
| Profile §3.1, W-20/N-20 | `EgressDevelopment` exercises role/endpoint policy and kernel syscall denial when a workload parent reaps its child. It covers compat and x32 on hosts that expose those notifications, the descriptor rules in both modes, and separate native netlink counts. | The outer sandbox can mask Internet, compat and netlink calls and deny `SO_DOMAIN` and `SO_PASSCRED`. Real cgroup attachment, endpoint reachability, role migration, enforcement and assembled observation require the qualification host at 20. |

The 42 `c16b_` entries in `review_mutants.py` name their intended tests. For the integration run, select `UPMS_MUTANT_PREFIX=c16b_` and `UPMS_MUTANT_MODULES="tests.test_increment16b tests.test_increment16b_db"`. It covers XDG defaults, file transport, file limits and source class, terminal confirmation, preview display, CLI owner routing, both reserve components, legacy allocation, disk admission at capture and both index boundaries, restrictive bypass, both queue priorities and saturation, cut reporting and the actual deletion barrier, host scheduling, projection, notice scope and logging, role and endpoint binding, and the native exit on a denied descendant attempt. The native guard mutant is built from its copied tool source. 10b and 11 precede 16c's study machinery and complete reconciliation; frozen egress qualification is at 20.

The X23/V-66 owner-route cases have separate methods. The CLI loads a fixture TOML file and applies it through the registered handler, which checks the file digest against the daemon's loaded configuration. `c16b_no_direct_expand` targets `test_X23_V66_owner_expand_route` and fails its CLI success assertion. `c16b_wrong_evidence_route` targets `test_X23_V66_owner_evidence_route` and fails its first-operation assertion. The first PostgreSQL run at `dddff56` had a failing config fixture in their shared intended test, so the recorded kills for those two mutants require a rerun.

Round one adds separate X23/V-66 methods for `set-permissions` and the routed
owner `context` projection. Increment 11e adds the retrieval component and covers its two layers through MCP. The 26 `c16br1_` mutants target the repaired and strengthened
branches above. Use the same module list as 16b with
`UPMS_MUTANT_PREFIX=c16br1_`. The five native mutants compile from the guard
source in the mutation workspace. Their compat, netlink and declared-role
cases require a host that exposes the corresponding kernel observations.
The backup snapshot test covers the scoped pre-transaction allocation sample,
local write charges, and independent host-volume reserve.

16b contains the built operation owners, admission controls, host-check
wiring and egress machinery. 16c-1 owns F-PLANT, oracle isolation, `k*`
adjudication and the analysis programs. 16c-4 owns assembled Appendix B closure. The bound egress qualification remains at increment 20.

Round two adds ten `c16br2_` mutants. `test_increment16b.CliAndResources`
drives archive export to its payload boundary with another writer's growth
published through the shared sampler. It also checks stale refusal and walk
completion age and duration. `HostWiring` verifies that a retired supervisor
collects a real pending child, and that an owner request during a stalled run
receives the completed findings. A separate handshake fixture checks the
exchange clock starts at readiness. `EgressDevelopment` uses both filter
installation APIs in a reaped descendant and checks the guard's counter.

### Increment 10b chunks, embeddings and A tier

Run the offline checks with the pinned environment and `ORT_DISABLE_TELEMETRY=1 UPMS_E5_DIR=/absolute/path/to/onnx PYTHONPATH=src python -B -m unittest tests.test_increment10b`. Run `tests.test_increment10b_db` with PostgreSQL 16 over Unix sockets in the integration environment. The model tests skip with an explanation when `UPMS_E5_DIR` is absent. The files are read from that directory and verified under their pinned digests. No case closes in 10b under workplan candidate 4 §4.1.

| Cases and clauses | Development branch | Outstanding branches |
| --- | --- | --- |
| CH-1, X27; C-9.7-1–7 | `Contracts.test_CH1_every_constituent_names_a_different_embedding_version`, `PinnedModel.test_CH1_*`. Fixed structural regions, clipped citations, deterministic short-region oracle over 1,000 seeded structural revisions, fitting units, a Chinese semicolon, oversized sentences and code lines, UTF-8 and overlap with the pinned tokenizer, including a multi-token scalar witness. | SC-I10B-03 owns exact overlap at a shared scalar offset. 11 owes query-plan treatment of incompatible segments and enclosing-section selection. The independent full reference chunker and designated F-ENV slice need assembled evidence, including arbitrary Markdown and Unicode conformance. |
| CH-2, F1-man, V-30/31; C-5.2-15, C-9.2-5, C-9.2-7–8, C-9.6, C-9.7-8–9 | `Contracts.test_CH2_*`, `PinnedModel.test_CH2_*`, `Manifest.test_F1_man_CH2_manifest_precedes_fields_and_sealed_storage`. Real ONNX recomputation, the two passage transformations and shared query transform, digest refusals, header truncation, encrypted locator and vector round trip, lease expiry, committed manifests, per-revision exclusions, and tag union under the fixture's explicit test binding. | SC-I10B-04 owns the production F-TAG policy. 11 owes the production query/cache path, its expiry, shutdown and barrier stimuli (ENC-1/S-9), and attributable retrieval result evidence. SC-I10B-01 addresses oversized rendered input. 20 owes assembled P-7, complete process and temporary storage traces, and envelope qualification. |
| CH-3, V-6, V-11; C-9.4-4, C-12.7-2/5 | `Removal.test_CH3_V6_A_barrier_and_physical_purge_for_each_target` drives correction, rendering deletion, source redaction and source deletion through their registered connections, checks fresh readers, and decrypts all affected published A bodies after their rewrites. | 11 owes the similarity-only response attribution, original-span citation, interpretation label, send-owner barrier trajectory and cache branch. 20 owes timed purge on the frozen workload. |
| X3, X27, V-30; C-5.2-28, C-9.3-1/3, C-9.5-1–2, C-12.7-2 | `Publication.test_X27_atomic_A_rebuild_uses_served_version_and_cleans_staging`, `Interrupted.test_X3_X27_A_interrupted_attempt_and_purge_orphan_staging`, `Contracts.test_V30_X27_flat_groups_before_topk_and_uses_stable_ties`. Old set availability during build, failed publication rollback, independent version 2, processing attempt uncertainty, purge retry and abandoned bytes, flat grouping before the cap. | 11 owes query over the A delta while unpublished, incompatible-version fallback and TOPK-1 against the full eligible population. 16c-2 exercises bounded tier-1 batches in `MultiSegment`. 20 owes the actual publication age/count workload and segment sizing. |
| T55, V-23, V-15; C-12.1-2, C-3.2-11 | `Contracts.test_V23_inclusive_threshold_and_three_exact_criteria`, `PinnedModel.test_T55_V23_pinned_label_pairs_and_cross_language_query_branch`, `CoordinationLabels.test_T55_V23_live_offer_and_reciprocal_duplicate_cues`. Real cross-language and English label criteria, scalar 0.84 and 0.85 boundary stimuli, reciprocal cues, and scope-based refusal of label inference. | SC-I10B-02 owns foreground invocation provenance. 11 owes the projections on its public retrieval operations. |
| Q2-2, T60; C-9.2-11, C-10.1-9/10, C-10.2-4 | `AlternativePrerequisite.test_Q2_2_A_keeps_chinese_lexical_evidence_on_its_exact_route` and the real-model mixed-language query transform provide prerequisites. | All alternative-specific behavior belongs to the 11 query/release path, including route grouping, best rank, explicit formula, 9 alternatives, and the 256/257 reference-token boundary. |
| X25, X6, W-18, V-37; C-16-3–8/13–15, N-18 | `Scheduling.test_X27_A_scheduler_honors_age_span_and_lane_admission` and `Disk.test_X25_W18_A_disk_reserve_at_begin_and_publish_preserves_old_set`. A shares the ordinary and sweep lanes, respects capture priority on the ordinary lane, and rechecks reserve after staging. | 16c-2 drives the real sweep scheduling pass at the 20% boundary with a controlled clock. The sustained pilot share belongs to 20. The concurrent disk and purge growth is `test_allocation_growth_db`; 20 owes it on the pilot host. |
| BK-3, T156, S-1; C-3.1-2, C-5.2-28, C-9.5 | `AppliedSchema.test_A_private_staging_and_core_owned_publication` inspects migration 20 and 21 grants. Publication and scheduling tests exercise ready, unbuilt and processor-disabled states. | Restore and containment trajectories on the assembled host, public retrieval coverage, S-1 process inspection. |

Search tracks and caps embedding tokens. W-17/X31(b) still requires the dedicated whole-path resource witness. W-27/N-27 still needs 20's frozen envelope qualification for the exact flat index. X27 supplies a lower-threshold scheduling stimulus in 10b. The actual 10,000-span and 60-second publication trajectory remains open.

`review_mutants.py` registers the `c10b_` variants with exact source anchors and intended tests. Offline cases discriminate changed version identity, window/region policy, model/tokenizer digests, prefix/header rules, encryption, exact ranking, representation and threshold. Database cases discriminate committed binding, old-version exclusion, interrupted publication, scheduling, disk and processor admission, barrier filtering, physical rewrite and aborted staging cleanup. The full mutation run requires PostgreSQL and the model binding.


#### Increment 10b round-one repair

| Finding | Test and behavioral check | Mutants (`c10b_r1_` prefix) |
| --- | --- | --- |
| C01 | `test_X27_C01_tagged_revisions_and_their_renderings_leave_other_vectors_publishable` requires APPEND and MERGE to publish the eligible event, record excluded sources and dependent renderings, and retain the excluded span in status coverage. | `whole_job_refusal` fails the APPEND publication assertion. |
| A01/C04 | `test_T55_C04_protected_first_offer_never_calls_model` detects any model call for an embargoed caller label, preserves exact matches, and separately requires a readable stored key to satisfy processor tags. | `incoming_label_ignores_tags` fails the no-model-call assertion for the embargoed caller label; `stored_label_ignores_tags` fails the exclusion of the processor-ineligible candidate (since round six the untagged request is always embedded). |
| A04/C02 | `test_T55_C02_saturated_offer_leaves_capture_and_barrier_available` requires a saturated offer to avoid the model. `test_T55_C02_stalled_offer_times_out_without_holding_the_committer` requires capture and the barrier to complete while native inference is stalled, and cancellation at the deadline. `test_T55_F1_man_stored_labels_have_a_committed_manifest_before_inference` checks for the committed uncertain attempt from inside the native call and the completed stored result afterwards. | `foreground_skips_admission` fails the no-model-call assertion. `inference_holds_commit_lock` fails capture/barrier progress. `timeout_leaves_native_running` fails native cancellation. `label_input_precedes_manifest` fails the committed-attempt assertion. |
| A02 | `test_CH3_A02_correction_cleans_abandoned_bodies_with_or_without_publication` scans every A body and checks key retirement after the correction. | `correction_leaves_A_staging` fails the abandoned-body absence assertion. |
| A03/C05 | `test_CH1_A03_uax29_ignored_characters_and_paragraph_boundaries` checks Unicode boundaries including `ä.B`. `test_CH1_A03_version_two_requires_pinned_sentence_properties` checks that version 2 requires the pinned regex data. `test_CH1_C05_large_table_uses_whole_rows_at_gap_and_end` checks pinned-model chunk endpoints against row boundaries. | `sb5_only_right` fails the combining-mark witness. `ignores_sentence_data_version` fails the dependency refusal. `blank_loses_table` fails the row-boundary assertion. |
| C03 | `test_X27_C03_merge_and_same_version_rebuild_reuse_prior_vectors` checks exact preserved vectors and model calls only for new text. `test_X27_C03_projection_refuses_before_inference_and_append_fits` checks no inference before cap refusal and a scheduled APPEND after refusal. | `merge_reembeds_prior` fails the new-passage-only call assertion. `late_cap_refusal` fails the zero-call assertion. `cap_drops_append` fails scheduled APPEND progress. |
| C06 | `test_CH3_V6_A_barrier_and_physical_purge_for_each_target` exercises all four cases with the renderings in a later APPEND. `test_CH3_V6_C06_corrected_source_rewrites_later_rendering_segment` and `test_CH3_V6_C06_deleted_edit_link_selects_later_A_segment` independently test each segment-selection clause. | `correction_ignores_rendering_source` and `deletion_ignores_A_dependencies` each fail late-segment selection. |
| C07 | `test_CH2_C07_overlong_rendering_is_reported_and_other_vectors_publish` requires unaffected physical vectors and a per-chunk coverage reason. | `hides_overlong_rendering_coverage` fails exact coverage. |
| C08/C09 | `test_CH2_C08_served_worker_fields_match_manifest_and_processor_hash` requires no v1 channel field and the exact hash-bound processor in the manifest. | `v1_worker_gets_channel` fails channel absence. `bare_model_binding` fails processor identity. |
| C10, SC-I10B-01–04 | I-192 and I-196–198 record the line and setext behavior and the open D4/evidence readings. | Documentation, with behavior exercised in the named rows above. |

#### Increment 10b round-two review repair (written by Claude under D-147)

| Finding | Test (`tests/test_increment10b_db.py`) | Mutant |
| --- | --- | --- |
| F-C10B-R01 = F-I10BR-A01 | `RoundTwoLabels.test_T55_R01_overlong_label_is_recorded_once_and_later_labels_embed`: an over-long label is refused once (`failed`, reason `embedding_input_too_long`, no vector), a later label is embedded, and nothing is retried | `c10b_r2_label_failure_retried` |
| F-C10B-R04 | `RoundTwoLabels.test_T55_R04_saturated_offer_says_the_embedding_criterion_was_not_evaluated`: a saturated lane yields `criteria_unevaluated` with `worker_saturated`; a free lane yields none | `c10b_r2_offer_hides_unevaluated` |
| F-I10BR-A03 | `RoundTwoLabels.test_T55_A03_foreground_label_inference_stops_at_the_disk_reserve`: with the reserve exhausted, the foreground offer calls no model | `c10b_r2_offer_ignores_disk_reserve` |
| F-C10B-R02 = F-I10BR-A02 | `RoundTwoCarry.test_X27_R02_corrupt_prior_body_is_rebuilt_from_canonical_text` (a corrupt prior body; the scheduled MERGE publishes a complete set through REBUILD) and `RoundTwoCarry.test_X27_R02_explicit_rebuild_reembeds_every_span`. The C03 test now covers MERGE only | `c10b_r2_carry_failure_not_rebuilt`, `c10b_r2_rebuild_carries` |
| F-C10B-R03 | `RoundTwoCarry.test_X27_R03_overcap_merge_is_refused_before_any_commit`: no processing row is committed and the incumbent stays | `c10b_r2_overcap_merge_commits` |
| F-I10BR-A04 | The SC-I10B-01 and SC-I10B-04 paragraphs in `src/upms/README.md` now describe the repaired behavior | Documentation |

#### Increment 10b round-three review repair (written by Claude under D-147)

| Finding | Test (`tests/test_increment10b_db.py`) | Mutant |
| --- | --- | --- |
| F-I10B3-A01 | `RoundThreeCarry.test_X27_A01_carried_plaintext_is_released_before_new_inputs_are_embedded`: weak references to every carried vector are dead when the MERGE embeds its first new input | `c10b_r3_carry_keeps_plaintext` |
| F-I10B3-A02 | `RoundThreeLabels.test_T55_A02_transient_failure_is_retried_after_backoff_and_does_not_block_others`: a transient failure gets a retry time, a later label is embedded, nothing is pending before the retry time, and the label is embedded after it | `c10b_r3_transient_is_terminal` |
| F-I10B3-A03 | `RoundThreeLabels.test_T55_A03_pending_stored_vector_is_reported_as_unevaluated`: a candidate without a stored vector yields `stored_vector_unavailable`; after embedding, none | `c10b_r3_missing_vectors_unreported` |

#### Increment 10b round-four review repair (written by Claude under D-147)

| Finding | Test (`tests/test_increment10b_db.py`) | Mutant |
| --- | --- | --- |
| F-I10B4-A01 | `RoundFourLabels.test_T55_R4A01_high_attempt_failure_still_advances_and_later_labels_progress`: from 1,020 recorded attempts, another failure commits, moves `retry_after` into the future, and a later label is embedded | `c10b_r4_backoff_unbounded_exponent` |
| F-I10B4-A02 | `RoundFourLabels.test_T55_R4A02_retried_offer_reports_current_vector_availability`: a retried offer recomputes `stored_vector_unavailable` from the current population instead of releasing the stored flag | `c10b_r4_release_stored_flag` |

#### Increment 10b round-five review repair (written by Claude under D-147)

| Finding | Test (`tests/test_increment10b_db.py`) | Mutant |
| --- | --- | --- |
| F-I10B5-A01 | `RoundFiveLabels.test_T55_R5A01_initially_unflagged_offer_reports_a_later_unavailable_candidate`: an offer stored without the flag releases it once a readable candidate without a vector appears, so release does not depend on the stored flag. `RoundFourLabels.test_T55_R4A02_retried_offer_reports_current_vector_availability` covers the reverse | `c10b_r5_flag_gated_on_history`; `c10b_r3_missing_vectors_unreported` now targets the shared predicate. The equivalent round-four mutant on the stored-flag filter was removed |

#### Increment 10b round-six repairs (written by Claude under D-147)

Each test compares two histories that differ only in a candidate that is no longer open when the offers are retried.

| Finding | Test (`tests/test_increment10b_db.py`) | Mutant |
| --- | --- | --- |
| F-I10B5-A01 (named key) | `RoundSixLabels.test_T55_R6A01_named_key_flag_is_the_same_without_the_former_candidate`: Astra's witness with a withdrawn candidate in place of a revoked scope; both histories release the same diagnostic, and with no readable candidate the unavailable named key does not set `stored_vector_unavailable` | `c10b_r6_named_key_alone_flags` |
| F-I10B6-C01 | `RoundSixLabels.test_T55_R6A02_stored_saturation_reason_is_the_same_without_the_former_candidate`: under lane saturation, an offer made with a vector-bearing candidate and one made without it store and release the same `worker_saturated` reason | `c10b_r6_request_vector_gated_on_population` |
| F-I10B5-A01 (validation) | `RoundSixLabels.test_T55_R6A03_change_between_assembly_and_validation_releases_the_current_flag`: a candidate's stored vector disappears while the assembled page is held before commit; validation sees the change, the page is assembled again and the current flag is released | `c10b_r6_validation_reuses_assembled_flag` |

#### Increment 10b round-seven repair (written by Claude under D-147)

| Finding | Test (`tests/test_increment10b_db.py`) | Mutant |
| --- | --- | --- |
| F-I10B6-A01 | `RoundSevenLabels.test_T55_R7A01_unreadable_candidate_does_not_decide_the_stored_request_reason`: under lane saturation, one offer is prepared while a candidate's registry payload fails authentication and the candidate leaves the population before the offer commits; another is prepared with no candidate. Both store and release the same `worker_saturated` reason. The payload failure and the interleaving are staged by patching `_open` and wrapping `_prepare_offer`; leaving the population is a withdrawal, not a revocation | `c10b_r7_candidate_failure_resets_request`; `c10b_r6_request_vector_gated_on_population` and `c10b_r2_offer_ignores_disk_reserve` re-anchored |

#### Increment 10b round-eight repair (written by Claude under D-147)

| Finding | Test (`tests/test_increment10b_db.py`) | Mutant |
| --- | --- | --- |
| F-I10B7-A01 | `RoundEightLabels.test_T55_R8A01_failing_candidate_refuses_and_never_erases_a_healthy_match`: for a label request and a named-key request, with a healthy embedding-only match (`db-choice` against `database`) and successful inference, a second candidate whose registry payload fails authentication refuses the offer with `payload_unavailable` and stores no request-bound result; once that candidate has left the population, a retry of the same request names the same records and total as the history that never had it. The failure is staged by patching `_open`. Since round nine (F-I10B8-A01) the candidate leaves as soon as preparation ends, by wrapping `_prepare_offer`, so commit-time enumeration never meets it and only a preparation refusal passes; leaving is a withdrawal, not a revocation | `c10b_r8_failing_candidate_erases_matches` |

#### Increment 11a: `search` (written by Claude under D-147)

Database tests are in `tests/test_increment11a_db.py`, through the registered daemon handler with the pinned model bound; offline tests are in `tests/test_increment11a.py`. The tool-size bound (CM-7) is checked with the pinned `o200k_base` file in `test_skeleton.Tokenizer` when `UPMS_TOKENIZER_DIR` names it; the stand-in proxy in `test_skeleton` carries a documented margin (2,400), because the stand-in overcounts this JSON by about a fifth.

| Case and branch | Test | Mutant |
| --- | --- | --- |
| T143 absence text; budget skip states none | `Search.test_T143_exact_answer_absence_and_the_recorded_plan` | `c11a_absence_without_complete_execution`, `c11a_budget_skip_unreported`, `c11a_plan_text_in_clear` |
| P-RES first person, identifiers | `Search.test_P_RES_mentions_resolve_by_rule_and_identifiers_are_exact` | `c11a_identifier_not_resolved` |
| P-RES invalid formula, Q2-1/Q2-2 request limits, W-16, R11-11 | `Search.test_Q2_P_RES_request_refusals_name_their_reason` | `c11a_formula_repaired` |
| Q2-2 other-language alternative, one item per record | `Search.test_Q2_2_an_alternative_in_the_other_language_is_an_exact_route_and_items_appear_once` | — |
| R11-1 BM25 over the eligible population (corrected-away text in postings) | `Search.test_R11_1_hidden_records_never_order_visible_ones` | `c11a_bm25_counts_hidden_records` |
| T14 tagged record (search branch) | `Search.test_T14_tagged_record_never_reaches_the_reader` | `c11a_population_not_bound_to_caller` |
| T165 pages, continuations, totals | `Search.test_T165_pages_continue_and_totals_hold` | `c11a_continuation_restarts` |
| CAP-1 candidate cap | `Search.test_CAP_1_candidate_cap_is_a_lower_bound_not_a_page_limit` | `c11a_candidate_cap_as_page_limit` |
| POS-1 | `Search.test_POS_1_min_position_beyond_the_reached_position_is_refused` | `c11a_min_position_ignored` |
| CM layer and envelope (search) | `Search.test_CM_search_serves_the_index_layer_within_its_envelope` | — |
| T141 similarity-only proposal | `SimilaritySearch.test_T141_similarity_only_hit_is_a_labeled_uncounted_proposal` | `c11a_proposals_counted_as_exact` |
| PG-1 overlap is a route match; Q2-1 `semantic_text` shown | `SimilaritySearch.test_PG_1_a_similarity_hit_on_an_exact_item_is_a_route_match_never_a_proposal` | — |
| ORD-1 configuration 2 recorded, reported at session open | `ConfigurationTwo.test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open` | `c11a_configuration_not_recorded` |
| ORD-1 version 2 equals the reference; ties by version 1 | `OrderingVersion2` (offline) | `c11a_v2_group_dropped`, `c11a_v2_ties_ignore_version_1` |
| ORD-1 unspecified configuration refused | `Configurations.test_ORD_1_an_unspecified_configuration_is_refused_at_start` | `c11a_unspecified_configuration_accepted` |
| SRCH-1 guidance only under configuration 2; tools fit | `Configurations.test_SRCH_1_guidance_only_under_configuration_2_and_the_tools_fit`, `test_skeleton.Tokenizer` | `c11a_guidance_always` |

**Branches left for 11a-3 or 11b:** TOPK-1's distinct-chunk count against the vector-first mutant (needs more than 50 vectors), PG-1's content cut and continuation over proposals, T165's 120-item run, the full 3-month V-46 grid (11b), DENY-1 and T148/T167 over search, X24's whole-schema check, CAP-1's internal-token cap through the daemon, ordering version 2 over real data, and every §10.6–§10.9 branch (11b).

#### Increment 11a round-one review repairs (written by Claude under D-147)

| Finding | Test (`tests/test_increment11a_db.py` unless named) | Mutant |
| --- | --- | --- |
| F-I11A-01 configuration tuple and served version | `ConfigurationTwo.test_ORD_1_configuration_2_records_its_versions_and_reports_at_session_open`, `ConfigurationTwo.test_F01_ordinary_scheduling_builds_and_search_reads_the_served_version`, offline `Configurations` | `c11a_r1_configuration_2_ordering_2`, `c11a_r1_scheduler_ignores_served_version` |
| F-I11A-02 candidate cap stops and resumes | `Search.test_CAP_1_candidate_cap_stops_generation_and_its_continuation_reaches_every_item` | `c11a_candidate_cap_as_page_limit`, `c11a_r1_window_cut_silent` |
| F-I11A-03 the budget stops inside a route | `RepairsOne.test_F03_the_work_budget_stops_inside_a_route` (a patched clock) | `c11a_r1_no_checkpoint_inside_routes` |
| F-I11A-04 small pages | `RepairsSimilarity.test_F04_a_small_page_never_exceeds_its_size_and_both_groups_continue` (sizes 1 to 5, both groups) | `c11a_r1_page_overflow` |
| F-I11A-05 suppression by intent | `RepairsOne.test_F05_suppression_leaves_current_state_but_explicit_recall_labels_it` (all five intents) | `c11a_r1_suppression_ignores_intent` |
| F-I11A-06 coordination records | `RepairsOne.test_F06_coordination_records_are_found_by_revision_key_and_text`, including closure | `c11a_r1_coordination_unsearched` |
| F-I11A-07 source classes | `RepairsOne.test_F07_source_classes_use_the_canonical_vocabulary` | `c11a_r1_source_class_vocabulary` |
| F-I11A-08 continuation snapshot and floor | `RepairsOne.test_F08_continuations_keep_their_snapshot_and_refuse_a_later_floor` | `c11a_r1_continuation_unbound` |
| F-I11A-09, SC-I11A-02 coverage and the strict absence reading | `RepairsOne.test_F09_SC02_without_a_query_vector_the_tier_is_named_and_absence_is_not_stated`, `SimilaritySearch.test_T143_an_incomplete_exact_route_states_no_absence_even_with_similarity_evaluated` | `c11a_r1_similarity_skip_silent`, `c11a_r1_absence_ignores_similarity_tier`, `c11a_absence_without_complete_execution` |
| F-I11A-10 proposal schema and rendering | `SimilaritySearch.test_T141_similarity_only_hit_is_a_labeled_uncounted_proposal` | — |
| F-I11A-11 "this session", a term with no lexical character | `RepairsOne.test_F11_this_session_resolves_and_a_term_without_letters_is_refused_with_its_position` | `c11a_r1_this_session_unresolved`, `c11a_r1_formula_leaf_unchecked` |
| I-203 F-I9CR-01 regression | `RepairsOne.test_I203_a_chinese_query_finds_the_chinese_span` | — |

`c11a_budget_skip_unreported` was removed as equivalent: since round one the checkpoint inside the route reports the same skip. The T143 absence test moved to `SimilaritySearch`, since absence now needs a built A tier.

**Fixture budget.** `SearchCase` gives every test a 60 s work budget, so machine load never turns a complete answer into a budget-limited one; the budget tests (T143's, F03's) set their own.

#### Increment 11a repairs from Claude's own bug hunt before the second review (not independent review)

| Issue | Test | Mutant |
| --- | --- | --- |
| H1 the cap counts distinct new candidates; offsets, not window numbers | `RepairsTwo.test_R2_H1_multi_span_records_and_an_overlapping_alternative_are_each_reached_once` (two-span records, an overlapping alternative, cap 2) | `c11a_r2_cap_counts_spans` |
| H2 proposals only with the first window; a later window's candidate never a proposal | `RepairsTwoSimilarity.test_R2_H2_proposals_never_cross_a_window_boundary` | `c11a_r2_proposals_in_later_windows`, `c11a_r2_cut_tail_proposed` |
| H3 ranking statistics stop for the work budget only | the H1 test (no BM25 skip under the cap) | `c11a_r2_statistics_stop_on_cap` |
| F-I11A-03 statistics and E2 checkpoints | `RepairsTwo.test_R2_F03_statistics_and_E2_lookups_stop_at_the_checkpoint` (engine called directly) | `c11a_r2_statistics_ignore_checkpoint`, `c11a_r2_e2_ignores_checkpoint` |
| F-I11A-08 a later matching event and coordination record stay out of a continuation | `RepairsTwo.test_R2_F08_a_later_matching_commit_stays_out_of_a_continuation` | `c11a_r2_continuation_population_unbound` |
| F-I11A-05 suppression in the similarity group | `RepairsTwoSimilarity.test_R2_F05_suppressed_records_leave_the_similarity_group_too` | — |
| M5 the served version for tenant-only readers | `ConfigurationTwo.test_R2_M5_status_reads_the_served_version` | `c11a_r2_served_not_registered` |

M1 (discovery follows the population order) and M3 (a budget stop in the coordination scan is an event) have no discriminating test yet: staging a segment compaction between pages, or a deadline exactly inside the coordination scan, is left as a limit.

#### Increment 11a repairs from the Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Claude_Review.md`) recommended NO-PASS on N-1, N-2, N-3 and N-5. Candidate windows were redesigned around a key-ordered cursor; the cap tests also shrink `BLOCK_ITEMS` so generation stops between blocks.

| Finding | Test | Mutant |
| --- | --- | --- |
| N-1 windows across segments and the delta | `RepairsThree.test_R3_N1_candidates_across_segments_and_the_delta_are_each_reached_once` (a segment, an appended segment, a delta) | `c11a_r3_cursor_ignored`, `c11a_r3_window_not_by_key` |
| N-2 the cap on combined results, not leaves | `RepairsThree.test_R3_N2_a_structural_conjunction_under_the_cap_still_reaches_its_match` | — |
| N-3 no later-window exact item proposed | `RepairsTwoSimilarity.test_R2_H2_proposals_never_cross_a_window_boundary` (five exact items, cap 2) | `c11a_r3_proposal_unconfirmed`, `c11a_r3_proposals_in_later_windows` |
| N-4 eligibility under the budget | `RepairsThree.test_R3_N4_fixing_eligibility_stops_at_the_checkpoint` | `c11a_r3_eligibility_unbounded` |
| N-5 structural members and coordination records | `RepairsThreeSimilarity.test_R3_N5_a_structural_member_withholds_absence_over_coordination_records` | `c11a_r3_structural_coordination_absence` |
| N-10 the specified budgets | offline `Budgets.test_N10_the_work_budget_and_class_caps_are_the_specified_values` | `c11a_r3_budget_values` |
| F-I11A-02 generation stops at the cap | `Search.test_CAP_1_candidate_cap_stops_generation_and_its_continuation_reaches_every_item` | `c11a_r3_generation_never_stops` |
| M5 through `upms status` | `ConfigurationTwo.test_R2_M5_status_reads_the_served_version` | `c11a_r2_served_not_registered` |

Mutants for the replaced window design (`c11a_r1_window_cut_silent`, `c11a_r2_cap_counts_spans`, `c11a_r2_proposals_in_later_windows`, `c11a_r2_cut_tail_proposed`, `c11a_r2_statistics_stop_on_cap`) were removed with that design.

#### Increment 11a repairs from the third Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_3_Claude_Review.md`) recommended NO-PASS on R3-1, R3-2 and R3-3. R3-4, R3-5, R3-10 and the population sort of R3-8 are stated as limits in `src/upms/README.md` I-207. R11-1's intermittent ordering failure was a BM25 defect, fixed here too.

| Finding | Test (`tests/test_increment11a_db.py` unless named) | Mutant |
| --- | --- | --- |
| R3-1 a budget stop never moves the cursor past unsearched keys | `RepairsFour.test_R3_1_a_budget_stop_inside_a_block_never_skips_its_unsearched_keys` (a read hook and a frozen clock stop the budget inside a block) | `c11a_r4_budget_cut_ignored` |
| R3-2 an earlier window's unevaluated part keeps the total unknown | `RepairsFour.test_R3_2_an_earlier_window_left_unevaluated_keeps_the_last_total_unknown` | `c11a_r4_unknown_not_carried` |
| R3-3 a rendering is keyed and generated with its source | `RepairsFour.test_R3_3_a_rendering_is_generated_with_its_source` (three records between source and rendering) | `c11a_r4_rendering_own_key` |
| R3-6 a proposal withheld for unknown exactness is named | `RepairsFive.test_R3_6_a_proposal_whose_exactness_is_unknown_is_withheld_and_named` | `c11a_r4_unknown_proposal_silent` |
| R3-7 continuation walks end; the F-I11A-03 stop is inside the delta scan; N-5 with E2 built | every continuation walk is bounded at 40 windows (`SearchCase.bounded`); `RepairsOne.test_F03_the_work_budget_stops_inside_a_route` requires part `E1 delta`; `RepairsThreeSimilarity.test_R3_N5_a_structural_member_withholds_absence_over_coordination_records` builds E2 | `c11a_r3_cursor_ignored`, `c11a_r1_no_checkpoint_inside_routes`, `c11a_r3_structural_coordination_absence` |
| R3-8 coordination matching stops at the checkpoint | `RepairsFive.test_R3_8_coordination_matching_stops_at_the_checkpoint` | `c11a_r4_coordination_unchecked` |
| R3-9 coverage after a stop counts records too | the R3-8 test (`records` on the skipped part) | — |
| R11-1 a query unit counts once in BM25, by its best form | offline `Ranking.test_R11_1_a_query_unit_counts_once_whatever_its_forms` | `c11a_r4_bm25_forms_summed` |

`c11a_r3_proposal_unconfirmed` was re-anchored on the new confirmation call.

#### Increment 11a repairs from the fourth Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_4_Claude_Review.md`) recommended NO-PASS on R4-1, R4-2 and R4-3. R4-4 and R4-7 are stated as limits in `src/upms/README.md` I-207.

| Finding | Test (`tests/test_increment11a_db.py` unless named) | Mutant |
| --- | --- | --- |
| R4-1 a stop in the only block keeps what it checked | `RepairsFive.test_R4_1_a_stop_in_the_only_block_keeps_what_it_checked` (default blocks; the delta is decided, the segment is not) | `c11a_r5_first_block_discarded` |
| R4-1 a stop inside a block resumes at the first undecided key | `RepairsFive.test_R4_1_a_stop_inside_a_block_resumes_at_the_first_undecided_key`, `RepairsFive.test_R3_8_coordination_matching_stops_at_the_checkpoint` (the authored match is kept, the record comes next) | `c11a_r5_block_boundary_clamp`, `c11a_r4_budget_cut_ignored` (re-anchored) |
| R4-2 identifiers before generation | `RepairsFive.test_R4_2_an_identifier_below_the_cursor_is_released_after_a_budget_stop` | `c11a_r5_identifiers_after_generation` |
| R4-2 nothing past the generation frontier | `RepairsFive.test_R4_2_an_identifier_keyed_past_a_capped_window_waits_for_its_window` | `c11a_r5_identifier_past_frontier` |
| R4-3 cuts at group ends | `RepairsFive.test_R4_3_a_cap_cut_never_separates_a_rendering_from_its_source` (five sources; caps 1 to 3) | `c11a_r5_cursor_inside_group` |
| R4-5 a phrase counts each of its words | offline `Ranking.test_R4_5_a_phrase_counts_each_of_its_words`, `Ranking.test_R4_5_units_are_built_from_the_compiled_plan` | `c11a_r5_bm25_phrase_best_word`, `c11a_r4_bm25_forms_summed` (re-anchored) |
| R4-6 every coverage field present | the first R4-1 test | — |

`index.positive_tokens`, left without a caller, was removed.

#### Increment 11a repairs from the fifth Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_5_Claude_Review.md`) recommended NO-PASS on R5-1. Its residue (a window whose fixed work or first group exhausts the cap) is stated in I-207 and asked of the owner.

| Finding | Test (`tests/test_increment11a_db.py` unless named) | Mutant |
| --- | --- | --- |
| R5-1 blocks grow from one group, so a stop keeps an earlier block | `RepairsFive.test_R5_1_a_stop_in_the_first_window_offers_a_continuation` (a stop at each of the first three reads) | `c11a_r6_blocks_not_growing` |
| R5-1 a stop before generation keeps what it found | `RepairsFive.test_R5_1_a_stop_before_generation_keeps_what_it_found` | `c11a_r5_first_block_discarded` |
| R5-1 an unordered window is never trimmed | — (with blocks of one group first, it needs more identifier hits than the cap) | — |
| R5-2 only budget-stopped parts clamp the window | — (needs a second scope with an unbuilt tier) | — |
| R5-3 an incident rescan starts undecided | — (needs a segment dictionary defect) | — |
| R5-4 an n-gram path counts its best n-gram | offline `Ranking.test_R5_4_an_ngram_path_counts_its_best_ngram_once` | `c11a_r6_ngram_summed` |
| R5-5 a cut inside one oversized group resumes inside it | — | — |
| R5-6 the group-cut test is deterministic | `RepairsFive.test_R4_3_a_cap_cut_never_separates_a_rendering_from_its_source` now makes pairs until a rendering sorts after its source | `c11a_r5_cursor_inside_group` |

`RepairsFive.test_R4_1_a_stop_in_the_only_block_keeps_what_it_checked` was replaced by the two R5-1 tests, since blocks of one group make that layout impossible; the R4-1 resume test was renamed `test_R4_1_a_stop_inside_a_block_resumes_at_the_first_undecided_key`.
`RepairsOne.test_F03_the_work_budget_stops_inside_a_route` and `RepairsFive.test_R3_8_coordination_matching_stops_at_the_checkpoint` test a checkpoint inside one block, so they generate in one block (`SearchCase.one_block`).

#### Increment 11a repairs from the sixth Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_6_Claude_Review.md`) recommended NO-PASS on R6-1. Blocks now grow by items from `FIRST_BLOCK_ITEMS` (256), so tests of block growth patch it to 1.

| Finding | Test (`tests/test_increment11a_db.py` unless named) | Mutant |
| --- | --- | --- |
| R6-1 a stopped coordination population counts no hidden record | `RepairsFive.test_R6_1_a_stopped_coordination_population_counts_no_hidden_record` (an embargoed record; the budget runs out before the population) | `c11a_r7_hidden_count` |
| R6-2 only candidates generation reached count toward the cap | `RepairsFive.test_R6_2_identifier_hits_keyed_ahead_do_not_shorten_windows` | `c11a_r7_cap_counts_ahead` |
| R6-3 blocks grow from 256 items | `RepairsFive.test_R5_1_a_stop_in_the_first_window_offers_a_continuation` (growth from one item) | `c11a_r6_blocks_not_growing` (re-anchored) |
| R6-4 the stated limit and the owner question | I-207 and owner questions 16 §9 restated | — |
| R6-5 an unordered window keeps the cap and names its trim | `RepairsFive.test_R6_5_an_unordered_window_keeps_the_cap_and_names_what_it_trims` | `c11a_r7_unordered_trim_silent` |
| R6-6 the group-cut test is deterministic | `RepairsFive.test_R4_3_a_cap_cut_never_separates_a_rendering_from_its_source` (one block, cap 1, a plain source after the pair whose rendering sorts after its source) | `c11a_r5_cursor_inside_group` |

`c11a_r3_generation_never_stops` was re-anchored on the new cap check. Skipped parts now also carry `candidates` (null where it does not apply).

#### Increment 11a repairs from the seventh Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_7_Claude_Review.md`) recommended NO-PASS on R7-1, the rest of R6-1.

| Finding | Test (`tests/test_increment11a_db.py` unless named) | Mutant |
| --- | --- | --- |
| R6-1, R7-1 a stopped coordination population shows nothing of hidden records | `RepairsSix.test_R6_1_R7_1_a_stopped_coordination_population_shows_nothing_of_hidden_records` (two worlds, before and after an embargoed record, in a tenant of its own) | `c11a_r7_hidden_count` (now: the stop checked before the reader's filter, without the check before the rows) |
| R7-2 an unordered trim counts after the group cut | `RepairsFive.test_R7_2_an_unordered_trim_counts_after_the_group_cut` | `c11a_r8_trim_count_before_cut` |
| R7-3 the stated texts | I-207, the `_blocks` docstring and owner questions 16 §9 corrected | — |
| R7-4 tests | the R7-1 test compares two worlds; the R7-2 test reaches the group back-off. The 256-item first block and the doubling itself are pinned by no test (cost only) | — |

`RepairsFive.test_R6_1_a_stopped_coordination_population_counts_no_hidden_record` was replaced by the two-world test. `c11a_r7_unordered_trim_silent` was re-anchored.
The similarity route now reads and names only A segments that hold some span of the reader's population (O-1, from the round's observation); no test builds an A segment of hidden records only. `RepairsOne.test_F03_the_work_budget_stops_inside_a_route` now passes the deadline on the first canonical read, in the delta scan, instead of counting clock calls.

**Survivors of the mutant run at `3ef0bfc`** (`tests/review_mutants_result_increment_11a_r5_shard*.md` on branch `upms-increment-11a`), each answered by a stronger test:
- `c11a_r1_configuration_2_ordering_2`: `served()` always takes the configured ordering, so the mutant shows only in the plan's `evaluation_ordering`, which the ORD-1 configuration-2 test now asserts false.
- `c11a_r2_e2_ignores_checkpoint`: a per-row checkpoint inside the segment still stopped the test's atom; the test now also looks up an atom the segment does not hold.
- `c11a_r3_window_not_by_key`: an untrimmed capped window resumes at the frontier, so key order matters only when a window is trimmed; the mutant now also runs the R4-3 test, which trims every window.
- `c11a_r3_proposals_in_later_windows`: later windows compute no query vector, so the mutant changes only the similarity status; the H2 test now asserts that no later window reports similarity `unevaluated`.

**Whole-suite regressions at `3ef0bfc`**, fixed here: `test_index_e2.Offline`'s fake `Jobs.evaluate` takes the new `stop`; `session_open`'s retrieval fields moved inside its result, so a receipt's own fields stay `outcome`, `result`, `replayed` (F-I8A-04, `test_daemon`); the stand-in proxy bound in `test_coordination` and `test_lifecycle` is 2,400 as in 11a, the binding 2,000 being the pinned tokenizer's (`test_skeleton.Tokenizer`).

#### Increment 11a repairs from the eighth Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_8_Claude_Review.md`) recommended NO-PASS on R8-2, a finding in 10a's E2 build reached through 11a's coverage. R8-4 (the whole-suite failures) was repaired in `93a3939`.

| Finding | Test (`tests/test_increment11a_db.py` unless named) | Mutant |
| --- | --- | --- |
| R8-2 a record whose tags no reader can satisfy stays out of E2 | `RepairsSix.test_R8_2_a_tagged_record_no_reader_may_read_leaves_coverage_unchanged` (two worlds; one segment holds the readable and the embargoed record) | `c11a_r9_e2_keeps_unsatisfiable_tags` |
| R8-1 hidden coordination rows checkpointed | — (stated: every 256th row counted over all rows) | — |
| R8-3 non-covering A segments skipped before their bodies are fetched | — | — |

Three 10a tests of tag propagation into E2 (`test_index_e2`: `test_T142_exact_E2_provenance_values_and_reference`, `test_F1_man_job_manifest_precedes_input_and_propagates_classes_tags`, `test_S1_worker_fields_bound_to_E2_job_and_SQL_grants`) now register the two tags they use as satisfiable (`SATISFIABLE`), since E2 leaves out records whose tags no reader can satisfy; they still check propagation, for tags a reader can meet. Evidence V-31's E2 branch is therefore realized only under that test binding, as I-198 records for E5 (SC-I10B-04). `RepairsSix.test_R8_2_…` leaves similarity parts out of its comparison because no A tier is built in it. **Mutant run at `d0a94fe`** (`tests/review_mutants_result_increment_11a_r9_shard1-4.md`): 57 of 58 killed by their intended tests. `c11a_r5_identifier_past_frontier` survived and is removed as equivalent: since R6-2 the in-loop cap counts only hits up to the frontier, so in a capped window an identifier hit past the frontier is cut by the key-ordered trim anyway and found again by the next window; the mutant changes only where that window resumes (more re-work, the same answers). The frontier filter still acts after a budget stop, which `c11a_r4_budget_cut_ignored` and the R4-2 budget test cover. The whole suite at `d0a94fe`: 944 tests OK (`.dev/logs/wt11a_unix7.log`).

Untested (round nine, R9-3): APPEND with an excluded record, a rendering of an excluded source, a tag added after a build, caller-less evaluation of an excluded record (R9-1), R8-1's every-256th-row checkpoint and R8-3's skip before fetching.

#### Increment 11a repairs from the independent (Astra) round two review

The review (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md`) recommended NO-PASS on F-I11AR2-01 to -05. The tests run in three classes with tenants of their own: `AstraTwo` adds 257 coordination records, and `AstraTwoWindows` needs a stream of only its own records.

| Finding | Test (`tests/test_increment11a_db.py`) | Mutant |
| --- | --- | --- |
| F-I11AR2-01 a stopped coordination population is reported alike whether or not hidden rows meet a 256th-row check | `AstraTwo.test_F_I11AR2_01_trailing_hidden_rows_leave_a_stopped_population_unchanged` (two worlds: none and 256 embargoed records after the readable one; the deadline passes as its value is opened) | `c11a_r10_no_final_check` |
| F-I11AR2-02 a readable record whose key is unreadable is named `key_unavailable` | `AstraTwoOther.test_F_I11AR2_02_a_readable_record_whose_key_is_unreadable_is_never_a_silent_absence` | `c11a_r10_key_silent` |
| F-I11AR2-03 a page no item fits offers an executable re-issue (I-212) | `AstraTwoOther.test_F_I11AR2_03_a_page_no_item_fits_offers_a_call_that_obtains_it` (orientation, then `max_content`; re-issue refusals) | `c11a_r10_recovery_page_size`, `c11a_r10_reissue_any_arguments` |
| F-I11AR2-04, R10-1 the query embedding gets only what the exact routes left | `AstraTwoOther.test_F_I11AR2_04_the_query_embedding_gets_only_what_the_exact_routes_left` (a slow inference and a cut one at orientation, a cut one at recall; the exact record is found each time) | `c11a_r11_inference_unbounded_in_execute`, `c11a_r10_inference_unbounded` |
| F-I11AR2-05 a stop in the first group continues with a smaller first block | `AstraTwoWindows.test_F_I11AR2_05_a_stop_in_the_first_group_continues_with_a_smaller_first_block`, `AstraTwoWindows.test_F_I11AR2_05_every_window_stopping_in_its_first_group_still_ends` (with a spy on each window's first block) | `c11a_r10_no_shrink`, `c11a_r10_shrink_not_carried` |
| R10-2 a stop in the fixed work is not halved | `AstraTwoWindows.test_R10_2_a_stop_in_the_fixed_work_is_not_halved` | `c11a_r11_halve_before_first` |
| R10-4 the window after one that served no proposals serves them | `AstraTwoWindows.test_F_I11AR2_05_a_stop_in_the_first_group_…` (its second window) | `c11a_r11_owed_ignored`, `c11a_r11_owed_not_carried` |
| R5-1 blocks grow and never cut a group | `test_increment11a.Blocks.test_R5_1_blocks_grow_from_the_first_block_and_never_cut_a_group` | `c11a_r6_blocks_not_growing` (its R5-1 walk test no longer discriminates it: a halving continuation now absorbs a one-block stream) |

Three earlier tests of the unordered window (`RepairsFive.test_R5_1_a_stop_before_generation_keeps_what_it_found`, `test_R6_5_…`, `test_R7_2_…`) now set `FIRST_BLOCK_ITEMS` to 1, so their first block is one group and the window is the terminal case that I-207 still states; with more groups it now continues. The `one_block` helper takes the new `first` argument. The F-I11AR2-04 test sets orientation's content limit to 50,000 so that the coverage can be read (F-I11AR2-03 is the size question). Mutant anchors moved by these repairs: `c11a_r3_proposals_in_later_windows`, `c11a_r4_unknown_not_carried`, `c11a_r6_blocks_not_growing`, `c11a_configuration_not_recorded` (now: the plan recorded with configuration 1).

**Round ten** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_10_Claude_Review.md`, Claude, not independent) recommended NO-PASS on `649e6b9`. At `649e6b9` the modules ran 178 tests OK (`.dev/logs/i11r_r10_mod.log`) and 11 of 13 mutants were killed (`tests/review_mutants_result_increment_11a_r10.md`: `c11a_r6_blocks_not_growing` incidental, `c11a_r10_shrink_not_carried` survived; both now have discriminating tests). The round-eleven repairs: the query vector is computed inside `execute` after the exact routes, with what they left of the cap (R10-1; each build runs under the whole cap, R10-7); a budget stop before the first block is evaluated is not halved (R10-2); a window after one whose proposals the budget stopped is the proposal window (token `q`, R10-4); readable records whose key the reader cannot read are one aggregated part with their count, and the coordination count becomes a lower bound (R10-5). `c11a_r10_fresh_deadline` is retired with the search-level deadline; `c11a_r10_shrunk_window_first` is replaced by `c11a_r11_owed_ignored`. Still untested: `issue()` carrying `b` into a later shrunk window's page tokens, and the `UpmsError` to `work_budget` mapping on its own (R10-6).

**Round eleven** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_11_Claude_Review.md`, Claude, not independent) recommended NO-PASS on `49f9d51` for R11-1. At `49f9d51` the modules ran 180 tests OK (`.dev/logs/i11r_r11_mod.log`) and 14 of 15 mutants were killed (`tests/review_mutants_result_increment_11a_r11.md`); `c11a_r10_key_silent` was incidental because its replacement left an empty block, and now replaces the body with `pass`. The round-twelve repairs, tested in `AstraTwoProposals` (an A tier built, a tenant of its own):

| Finding | Test | Mutant |
| --- | --- | --- |
| R12-1 past the first cursor no window serves proposals, and each says none was served (replacing R11-1's confirmation and R11-2's proposals-only window) | `test_R12_1_past_the_first_cursor_no_window_proposes_and_each_says_so` (with an identifier-only record), `test_R12_1_a_window_whose_proposals_were_cut_ends_with_them_unevaluated` | `c11a_r13_unserved_silent`, `c11a_r13_owed_past_first_cursor`; `c11a_r3_proposal_unconfirmed` and `c11a_r3_proposals_in_later_windows` re-anchored |
| R11-3 the pages of a window whose vector was cut replay the cut | `test_R11_3_the_pages_of_a_window_whose_vector_was_cut_replay_the_cut` | `c11a_r12_cut_not_replayed` |
| R13-2 a vector refused for another cause is replayed on pages and stated by later windows; no tokens for an inference that never started (R13-3) | `test_R13_2_a_vector_refused_for_another_cause_is_replayed_and_stated_by_later_windows` | `c11a_r14_never_served_ignored`, `c11a_r14_tokens_before_inference` |
| R13-5 a shrunk window at the first cursor serves the cut proposals, with records like the matches that no exact route finds | `test_R13_5_a_shrunk_window_at_the_first_cursor_serves_the_cut_proposals` | — |
| R13-5 later windows past the second, paged, keep the unserved mark | `test_R12_1_past_the_first_cursor_…` (a cap of two, one item per page) | `c11a_r14_unserved_not_paged` |
| R10-5 readable records with unreadable keys are one part | `AstraTwoOther.test_F_I11AR2_02_…` now with two such records (`records: 2`) | `c11a_r10_key_silent` |

**Round twelve** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_12_Claude_Review.md`, Claude, not independent) recommended NO-PASS on `56dbb5a` for R12-1: an owed window past the first cursor proposed an identifier-route exact item of an earlier window. At `56dbb5a` the modules ran 183 tests OK (`.dev/logs/i11r_r12_mod.log`) and 20 of 20 mutants were killed (`tests/review_mutants_result_increment_11a_r12.md`). Since three rounds each found a new defect in owing proposals past the first cursor, the round-thirteen change simplifies rather than repairs: proposals are owed only to a shrunk window still at the first cursor (nothing has been released before it), every later window says that none was served (`first_window_cut`), the proposals-only window and the query-vector cache are withdrawn (R12-3, R12-5 fall away), and a page replays its window's vector (`v` cut, `w` served). The `c11a_r12_` mutants of the withdrawn paths are retired.

**Round thirteen** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_13_Claude_Review.md`, Claude, not independent) recommended PASS on `a86cd4a`, with two Medium findings to fix or state. At `a86cd4a` the modules ran 184 tests OK (`.dev/logs/i11r_r13_mod.log`) and 20 of 20 mutants were killed (`tests/review_mutants_result_increment_11a_r13.md`). The round-fourteen changes: the served-vector page mode `w` is withdrawn, since it only let a page's inference run past the cap (R13-1, now a stated limit in I-204; `c11a_r13_served_not_replayed` retired); a page replays its window's missing vector for any reason in a closed set (`v` now carries the reason), and later windows state `first_window_unevaluated` whatever kept the proposal window from evaluating similarity (R13-2); tokens are counted only for an inference that started, and only `embedding_timeout` maps to the cap's stop (R13-3); a shrink token carries only what earlier windows left unknown (R13-4). Untested: the 5 ms timeout slack, R13-4's carried unknown, and fixed-work stops in the coordination population or identifiers (R11-6).

**Run at `f01af69`** (after round fourteen's repairs): the whole suite ran 957 tests OK (`.dev/logs/wt11a_unix8.log`, the control for the shards), and every `c11a_` mutant ran in four shards (`tests/review_mutants_result_increment_11a_r14_shard1-4.md`). 72 of 74 were killed by their intended tests. `c11a_r5_block_boundary_clamp` was killed only by a neighbouring test. Since F-I11AR2-05, a stop whose clamp falls at the block start halves the block instead of releasing nothing, and `RepairsFive.test_R4_1_a_stop_inside_a_block_…` asserted nothing that told those apart. It now requires the first window to release the groups decided before the first undecided key; it passes at the tip and fails against the mutant (`.dev/logs/i11r_r15_tip.log`, `.dev/logs/i11r_r15_clamp.log`). `c11a_r7_hidden_count` survived and is moved to `EQUIVALENT`. Since F-I11AR2-01 the coordination scan checks the deadline once more at its end, and the deadline is a monotonic clock. A stop at a hidden row therefore answers as the original's stop at the next readable row or at the end: hidden rows add nothing, and no readable row passes in between. The only difference is the number of clock reads. `RepairsSix.test_R6_1_R7_1_…` and `AstraTwo` still test that the answer does not depend on hidden rows.

**Astra round three** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_3_Astra_Review.md`, independent) recommended NO-PASS on `8a53773`, on three grounds:
- F-I11AR2-03's orientation residue (SC-R10-A);
- F-I11AR2-05's terminal window (owner questions 17 §4);
- the new F-I11AR3-01.

The first two are owner items. Astra confirmed the `c11a_r7_hidden_count` equivalence within its observation model, and the strengthened clamp test. The repairs:

| Finding | Test | Mutants |
| --- | --- | --- |
| F-I11AR3-01 a proposal window that read no A segment, though its vector succeeded, is unevaluated for every later window | `AstraThree.test_F_I11AR3_01_an_unbuilt_A_tier_is_stated_by_every_later_window` | `c11a_r15_nothing_read_partial` |
| F-I11AR3-01 a proposal window that read part of the A tier is partial for every later window and its pages (token `y`) | `AstraThree.test_F_I11AR3_01_a_partly_read_A_tier_is_stated_by_every_later_window` | `c11a_r15_partial_not_carried`, `c11a_r15_partial_not_paged`, `c11a_r15_partial_ignored` |
| F-I11AR3-01's converse: an evaluated proposal window without proposals leaves later windows `first_window_only` | `AstraThreeEvaluated.test_F_I11AR3_01_an_evaluated_first_window_without_proposals_stays_first_window_only` | `c11a_r15_evaluated_as_partial` |
| F-I11AR3-02 a page whose recomputed vector fails is refused, though no proposal was served | `AstraThreePage.test_F_I11AR3_02_a_page_whose_recomputed_vector_fails_is_refused_without_proposals` | `c11a_r15_fingerprint_without_similarity` |

Notes on the tests:
- **Separate classes.** The zero-proposal tests each have a class of their own, since any other record in the tenant would become a proposal.
- **No ready A tier.** The unbuilt-tier test patches `similarity.ready_scopes` to return no scope, since other tests of its class build the A tier.
- **R4-1 in the module run.** `test_R4_1_a_stop_inside_a_block_…` moved to a class of its own, `RepairsFiveAlone`. In `RepairsFive`, another test's coordination record held a lower key and was left undecided too, so the first window rightly halved. That failed round fourteen's new assertion in the module run, though not in isolation (`.dev/logs/i11r_r16_mod.log`). In its own tenant the first undecided key is the test's own, and the clamp mutant is told apart (`.dev/logs/i11r_r16b_mod.log`, `tests/review_mutants_result_increment_11a_r16b.md`).
- **Re-anchored mutants.** `c11a_r11_owed_not_carried` and `c11a_r14_unserved_not_paged` are re-anchored to the marks with `y`.

**Untested:** a token carrying more than one of `q`, `x` and `y`, which the verifier now refuses.

**Round sixteen** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review.md`, Claude, not independent) recommended NO-PASS for the F-I11AR3-01 repair and PASS for -02. The repairs:

| Finding | Test | Mutants |
| --- | --- | --- |
| R16-1 a scope is reached once a vector is read, or once its rows are read to the end; a segment whose key or body fails while read reaches nothing | `AstraThree.test_R16_1_a_segment_that_fails_while_read_leaves_later_windows_unevaluated` | `c11a_r16_reached_before_read` |
| R16-2 a ready tier whose every covering body is missing is unevaluated for later windows | `AstraThree.test_R16_2_every_covering_segment_missing_leaves_later_windows_unevaluated` | `c11a_r16_reached_before_problem` |
| R16-2 a partly read window that served proposals is partial for later windows | `AstraThreeServed.test_R16_2_a_partly_read_window_that_served_proposals_is_partial_for_later_windows` | `c11a_r16_partial_only_without_proposals` |
| R16-2 a page whose exact items' similarity matches changed is refused, the status staying `evaluated` | `AstraThreeMatches.test_R16_2_a_page_whose_similarity_matches_changed_is_refused` | `c11a_r16_matches_unbound` |

- **R16-3** is stated, not changed. A budget-cut window that served no proposals stays unevaluated past the first cursor, under the conservative R12-1 rule, and I-207 now says so.
- **R16-4.** The fingerprint binds the normalized reason a page replays. It is untested, since no reachable reason falls outside `REPLAY_REASONS`.
- **`AstraThreeServed` has a class of its own.** In `AstraThree`'s shared tenant, the proposal window paged through up to 50 proposals one at a time, and the walk ran out of the session's task allowance at the 23rd call.
- **`walk_checked`** fails at the first refused or envelope-only call, with its envelope.
- **Re-anchored.** `c11a_r15_fingerprint_without_similarity` is re-anchored to the three-line similarity field.

**Round sixteen's addendum** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_16_Claude_Review_Addendum.md`, Claude, not independent) recommended PASS for both F-I11AR3 repairs and found R16-1 to R16-4 repaired. Its one new Low finding:

| Finding | Test | Mutants |
| --- | --- | --- |
| R16A-1 a scope whose segment is read to its end without an eligible vector is evaluated, if vacuously, so later windows say `first_window_partial` | `AstraThree.test_R16A_1_a_segment_read_to_its_end_without_a_vector_is_partial_for_later_windows` | `c11a_r16a_reached_at_end` |

- **Whole suite at `263a629`:** 965 tests OK (`.dev/logs/wt11a_unix9.log`).
- **Run:** `AstraThree`, 5 tests OK (`.dev/logs/i11r_r18_mod.log`); the mutant is killed by its intended test (`tests/review_mutants_result_increment_11a_r18.md`).

**Owner decisions D-186 and D-187** (`workplans/active/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`). A search answer counts only its memory text as `C_ref`. Its structure part, `G_ref`, has a per-class bound and is charged to the task allowance with it (I-213, schema version 23). A terminal window offers one re-issue at the class with the next larger engine cap (I-207).

| Decision | Test | Mutants |
| --- | --- | --- |
| D-186 a one-item orientation answer is served; `C_ref` is the excerpt's two copies, `G_ref` the rest, both in the envelope and the release record | `OwnerD186.test_D186_1_a_one_item_orientation_answer_is_served` | `c11a_d186_whole_as_memory`, `c11a_d186_content_bounds_whole`, `c11a_d186_g_ref_unrecorded` |
| D-186 the task allowance is charged with `C_ref + G_ref` | `OwnerD186.test_D186_2_the_task_allowance_is_charged_with_memory_text_and_structure` | `c11a_d186_allowance_memory_only` |
| D-186 a structure over its limit re-issues at a class that holds it | `OwnerD186.test_D186_3_a_structure_over_its_limit_reissues_at_a_class_that_holds_it` | `c11a_d186_structure_unbounded`, `c11a_d186_recovery_structure_ignored` |
| D-186 memory text over the class limit re-issues at a larger class | `OwnerD186.test_D186_4_memory_text_over_the_class_limit_reissues_at_a_larger_class` | — |
| D-186 `max_content` bounds the memory text only | `OwnerD186.test_D186_5_max_content_bounds_the_memory_text_only` | — |
| D-187 a terminal window re-issues at the next larger class | `OwnerD187.test_D187_1_a_terminal_window_reissues_at_the_next_larger_class` | `c11a_d187_no_escalation`, `c11a_d187_terminal_unset` |
| D-187 a terminal window at the largest cap offers nothing | `OwnerD187.test_D187_2_a_terminal_window_at_the_largest_cap_offers_nothing` | `c11a_d187_escalation_same_cap` |

- **Changed test.** `test_F_I11AR2_03_…` now patches orientation's structure limit, since a one-item orientation answer fits.
- **Re-anchored.** `c8b_allowance_unchecked`, `c8b_result_unsized` and `c11a_r10_recovery_page_size` follow the changed lines.
- **The test harness's sizer** is the stand-in sizer, so the tests check sizes against `self.sizer`. The limits' rationale (a one-item structure of about 1,950) is the pinned tokenizer's (`.dev/logs/i11r_measure.log`).
- **Runs.** The affected modules: 158 tests OK (`.dev/logs/i11r_d186b_mod.log`). The 12 targeted mutants were killed by their intended tests (`tests/review_mutants_result_increment_11a_d186.md`). After the size was renamed `g_ref`, the three renamed mutants were run again (`.dev/logs/i11r_d186c_mod.log`, `tests/review_mutants_result_increment_11a_d186b.md`).

**The Claude review of `a32291a`** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_D186_D187_Claude_Review.md`, not independent) recommended NO-PASS. The package review (`..._D4_0_52_D2_1_12_Evidence_1_54_Claude_Review.md`) found SC-P52-01, repaired in core candidate 6.30 and D4 0.53. The repairs:

| Finding | Test | Mutants |
| --- | --- | --- |
| SC-D186R-A the structure limit grows by 600 per further scope | `tests.test_increment11a.StructureLimit.test_the_structure_limit_grows_per_scope` | `c11a_d186r_per_scope_dropped` |
| D186R-1 a page only the task allowance keeps out is the owner's escalation, stating `estimated_structure_ref` (D186R-2); an envelope-only search states its structure fields (D186R-4) and the scope note | `OwnerD186.test_D186R_1_a_page_only_the_task_allowance_keeps_out_is_the_owners_escalation` | `c11a_d186r_escalate_without_structure`, `c11a_d186r_whole_unbounded`, `c11a_d186r_envelope_only_unstructured` |
| R-34 every read of records states `scope_note` in its envelope (D1 F-46.2) | `OwnerD186.test_D186_1_a_one_item_orientation_answer_is_served` | `c11a_r34_scope_note_missing` |
| D187R-1 a fixed-work stop with nothing ordered is terminal | `OwnerD187.test_D187R_1_a_fixed_work_stop_with_nothing_ordered_is_terminal` | `c11a_d187r_fixed_work_not_terminal` |
| D187R-2 only a terminal window's last page offers the re-issue | `OwnerD187.test_D187R_2_only_a_terminal_windows_last_page_offers_the_reissue` | `c11a_d187r_reissue_every_page` |

- **Stated, not tested.** D186R-3, D186R-5, D186R-6 and D187R-3 are stated in I-207, I-212 and I-213.
- **The per-scope term** has a unit test only, since the 11a tests read one scope.
- **The one-key-group route to a terminal window** (a stop inside the first block) is untested (D187R-2).
- **`explain_access` carries no scope note.** It reports the reader's own rights in its envelope, and its full answer would not fit 256 tokens beside the note.
- **The first page's continuation** can be dropped from an orientation envelope beside the new fields. It stays in the JSON (I-77).
- **Re-anchored.** The D-186 mutants follow `accept`'s and `_recovery`'s `limit`.
- **Runs.** The affected modules: 302 tests OK (`.dev/logs/i11r_d186d_mod.log`). The 17 targeted mutants of D-186, D-187 and this round were killed by their intended tests (`tests/review_mutants_result_increment_11a_d186c.md`).

**Astra round four** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_4_Astra_Review.md`, independent) recommended NO-PASS for both the package and 11a at `8ea7507`. The code repairs:

| Finding | Test | Mutants |
| --- | --- | --- |
| F-I11AR4-01 a recovery keeps the caller's task, also at the longest `task_ref` | `OwnerD186.test_F_I11AR4_01_a_recovery_keeps_the_callers_task` | `c11a_r4a_recovery_task_dropped` |
| F-I11AR4-01 an allowance short of the page is escalated before `max_content` | `OwnerD186.test_F_I11AR4_01_an_allowance_short_of_the_page_is_escalated_before_max_content` | `c11a_r4a_allowance_judged_last` |
| F-I11AR4-01 a terminal re-issue keeps the caller's task | `OwnerD187.test_F_I11AR4_01_a_terminal_reissue_keeps_the_callers_task` | `c11a_r4a_terminal_task_dropped` |
| F-I11AR4-04 an answer without memory text names its content parts | `OwnerD186.test_F_I11AR4_04_an_answer_without_memory_text_names_its_content_parts` | `c11a_r4a_parts_from_memory` |

- **F-I11AR4-02.** Increment 11e adds the `approval_ref` and `upms approve` to the R-41 recovery path.
- **Specification only.** SC-I11AR4-01 is the specification's (D4 0.54 R-35); the code already cut inside an oversized group. F-I11AR4-03 and -05 are the evidence's and the change maps'.
- **Re-anchored.** `c11a_r10_recovery_page_size` and `c11a_d186r_escalate_without_structure` follow the changed recovery.
- **Runs.** The affected modules: 306 tests OK (`.dev/logs/i11r_d186e_mod.log`). 21 targeted mutants were killed by their intended tests (`tests/review_mutants_result_increment_11a_d186d.md`).

**Astra round five** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_5_Astra_Review.md`, independent) recommended NO-PASS for both, and judged the deferred escalation an acceptable 11a limit. The repairs:

| Finding | Test | Mutants |
| --- | --- | --- |
| SC-I11AR5-01 a search's `task_ref` over 32 reference tokens is refused; at the bound, in the densest text, the recovery call still fits | `OwnerD186.test_SC_I11AR5_01_a_task_reference_over_its_token_bound_is_refused`, `OwnerD186.test_F_I11AR4_01_a_recovery_keeps_the_callers_task` | `c11a_r5a_task_ref_unbounded` |
| F-I11AR5-01 a recovery allows for the re-issued page | `OwnerD186.test_F_I11AR5_01_a_recovery_allows_for_the_reissued_page` | `c11a_r5a_no_reissue_margin` |
| F-I11AR5-02 an inference refused for its tokens counts none | `OwnerD186.test_F_I11AR5_02_an_inference_refused_for_its_tokens_counts_none` | `c11a_r5a_refused_tokens_counted` |

- **The recovery test's fixed task.** `test_F_I11AR4_01_a_recovery_keeps_the_callers_task` used a random 128-character reference, which made it depend on the sizer (Astra saw it fail). It now builds the densest reference at the token bound.
- **Re-anchored.** `c11a_r4a_allowance_judged_last` and `c11a_d186_recovery_structure_ignored` follow the margin.
- **Runs.** The affected modules: 309 tests OK (`.dev/logs/i11r_d186f_mod.log`). 24 targeted mutants were killed by their intended tests (`tests/review_mutants_result_increment_11a_d186e.md`).

**Astra round six** (`workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_6_Astra_Review.md`, independent) recommended NO-PASS for both. The repairs:

| Finding | Test | Mutants |
| --- | --- | --- |
| SC-I11AR6-01 a task reference is bounded by its JSON string: quotes, newlines, tabs and dense text over the bound are refused | `OwnerD186.test_SC_I11AR5_01_a_task_reference_over_its_token_bound_is_refused` | `c11a_r6a_raw_task_count` |
| SC-I11AR6-01 references at the bound, escaped ones included, keep the recovery call | `OwnerD186.test_SC_I11AR6_01_escaped_references_at_the_bound_keep_the_recovery_call` | — |
| F-I11AR6-02 the dispatcher's check covers `expand`, whose recovery keeps its call and task | `OwnerD186.test_F_I11AR6_02_an_expand_recovery_keeps_its_call_and_task` | `c11a_r6a_dispatch_unchecked` |
| F-I11AR6-01 the margin over a page of fixed sizes | `tests.test_increment11a.ReissueMargin.test_the_margin_decides_between_a_reissue_and_the_escalation` | `c11a_r5a_no_reissue_margin` |

- **One rule in one place.** `search`'s own raw-count check is withdrawn, with its mutant `c11a_r5a_task_ref_unbounded`. That mutant survived once the dispatcher refused first, so the check was redundant.
- **Runs.** The affected modules: 312 tests OK (`.dev/logs/i11r_d186g_mod.log`). 25 targeted mutants were killed by their intended tests (`tests/review_mutants_result_increment_11a_d186f.md`).

### Increment 11b (written by Claude under D-147)

| Case | Test (`tests/test_increment11b_db.py`) | Mutant |
| --- | --- | --- |
| EXP-1 a span in a section that fits | `Expand.test_EXP_1_a_span_in_a_section_that_fits_returns_the_section` | `c11b_section_never_chosen` |
| EXP-1 a section that does not fit, `neighbors` 0, 1, 2 | `Expand.test_EXP_1_a_section_that_does_not_fit_returns_the_target_with_its_neighbours` | `c11b_section_fit_unchecked`, `c11b_neighbors_ignored` |
| EXP-1 a proposal's chunk | `Expand.test_EXP_1_a_proposal_chunk_expands_to_its_section_and_its_bytes` | `c11b_chunk_ignored` |
| EXP-1 refusals, `full`, CM-6 layers | `Expand.test_EXP_1_refusals_full_and_layers` | — |
| EXP-1 without a model | `Expand.test_EXP_1_without_a_model_a_chunk_is_refused_and_spans_are_the_neighbours` | — |
| EXP-1 a chunk in a section that does not fit: the chunk alone by its own bytes | `Expand.test_EXP_1_a_chunk_in_a_section_that_does_not_fit_returns_the_chunk_with_its_neighbours` | `c11b_r3s_chunk_section_always` |
| EXP-1 a chunk of a revision that became unreadable: the same refusal as a span or an absent revision | `Expand.test_EXP_1_a_chunk_of_a_revision_that_became_unreadable_is_refused_like_any_unreadable_target` | — |
| EXP-1 chunk identity follows the served embedding version (I-210) | `Expand.test_EXP_1_chunk_identity_follows_the_served_embedding_version` | `c11b_r3s_chunk_version_one` |

**Round four (Claude, not independent; `UPMS_Slice_1a_Core_Increment_11b_Repairs_3_Claude_Review.md`).**

| Claim | Test | Mutants |
| --- | --- | --- |
| R4-01 `discover`'s narrowing template and continuation keep the task, and a followed continuation draws on it | `RepairsFour.test_R4_01_discover_offers_its_template_and_continuation_with_the_task` | `c11b_r4_template_no_task` |
| R4-01 `discover`'s recovery keeps the task and allows the re-issue margin, and following it releases the page | `RepairsFour.test_R4_01_a_recovery_keeps_the_task` | `c11b_r4_recovery_no_task`, `c11b_r4_no_margin` |
| R4-01 a narrowing's unexplored calls keep the search's task | `RepairsFour.test_R4_01_a_narrowings_unexplored_calls_keep_the_task` | `c11b_r4_unexplored_no_task` |
| R4-02 a page the task allowance cannot hold is the owner's escalation | `RepairsFour.test_R4_02_a_page_the_task_allowance_cannot_hold_is_the_owners_escalation` | `c11b_r4_allowance_ignored` |
| R4-02 a page over the orientation limit offers no call (the limit lowered, since bounded filters no longer reach it, D-194) | `RepairsFour.test_R4_02_a_page_over_the_class_limit_offers_no_call` | `c11b_r4_over_class_offered` |
| R4-03 a narrowing's unexplored counts stay within the held right's scopes | `RepairsFour.test_R4_03_a_narrowings_unexplored_counts_stay_within_the_held_right` | `c11b_r4_unexplored_within` |

**Astra's independent round one (`UPMS_Slice_1a_Core_Increment_11b_Independent_Astra_Review.md`, NO-PASS).**

| Claim | Test | Mutants |
| --- | --- | --- |
| F-I11B-01 `discover`'s recovery fits the envelope whatever the filters (at D-194's bound, a task reference at its bound), and following it releases the plan's page | `RepairsAstraOne.test_I11B_01_a_recovery_fits_the_envelope_whatever_the_filters` | `c11b_a1_recovery_copies_filters` |
| F-I11B-01 `plan_ref` names a `discover` plan of the session, by itself | `RepairsAstraOne.test_I11B_01_a_plan_reference_names_a_discover_plan_of_the_session_by_itself` | `c11b_a1_plan_any_session` |
| F-I11B-02 a record the served version excluded is unknown structure | `RepairsAstraOne.test_I11B_02_a_record_the_served_version_excluded_is_unknown_structure` | `c11b_a1_watermark_only` |
| F-I11B-03 an event-only count past its deadline is budget-limited; the count checks while counting | `RepairsAstraOne.test_I11B_03_an_event_only_count_past_its_deadline_is_budget_limited`, `RepairsAstraOne.test_I11B_03_the_count_checks_its_deadline_while_counting` | `c11b_a1_no_final_check`, `c11b_a1_no_loop_check` |
| Astra round two: F-I11BR2-01 `plan_ref` is judged before the filters; a plan of another session is refused alike; a re-issue records `reissue_of` | `RepairsAstraOne.test_I11B_01_a_plan_reference_names_a_discover_plan_of_the_session_by_itself`, `RepairsAstraOne.test_I11B_01_a_recovery_fits_the_envelope_whatever_the_filters` | `c11b_a2_filters_first`, `c11b_a2_any_session`, `c11b_a2_no_reissue_of` |

**The owner's decisions D-193 and D-194 (`UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`; D4 candidate 0.59 §10.7, evidence candidate 1.61 Q3-8).**

| Claim | Test | Mutants |
| --- | --- | --- |
| D-194 raw filters with duplicates and escaped text whose normalized JSON measures exactly 256 pinned reference tokens run and echo the normalized filters; at exactly 257 they are refused with `plan_invalid{reason: filters}` before any plan is recorded; `plan_ref` beside them is judged first. The test builds and measures the fixtures itself and fixes 256 itself (F-I11BR3-04) | `OwnerD193D194.test_D194_filters_at_the_bound_run_and_over_it_are_refused_before_the_operation` | `c11b_d19_filters_unbounded`, `c11b_d19_size_before_plan_ref`, `c11b_a3_request_unchecked` |
| D-194 a narrowing offers its merged-filter call only within the bound, its root's always | `OwnerD193D194.test_D194_a_narrowing_offers_the_merged_filter_call_only_within_the_bound` | `c11b_d19_merged_always` |
| D-193 an allowance between the one-cell page and that plus the margin is the owner's escalation; well above it, the re-issue by reference | `OwnerD193D194.test_D193_within_the_re_issue_margin_the_allowance_is_the_owners_escalation` | `c11b_d19_allowance_without_margin` |

The rest of Q3-8 is in the round-one rows above: (a) the recovery by reference and `reissue_of`, (b) the refusals. The allowance test stays clear of the margin's edges, since the one-cell page's size varies by a few tokens between builds (R-36). The narrowing test shows the merged-filter call dropped, not that a dropped call is reported: the answer offers no count of it, and the root's call and the cells' sizes stay.

**Astra's independent round three (`UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`, NO-PASS; evidence candidate 1.62 Q3-8).**

| Claim | Test | Mutants |
| --- | --- | --- |
| F-I11BR3-01 the allowance is judged against the one-cell page plus the margin before the class's limit clips the call: Astra's pages of 1,490 and 1,600 against 1,500, with 1,500 and 1,550 left, are the owner's escalation; with room, no call over the limit and a clipped re-issue near it | `RepairsAstraThree.test_I11BR3_01_the_allowance_is_judged_before_the_class_limit_clips` | `c11b_a3_allowance_clipped` |
| F-I11BR3-02 a plan whose stored filters exceed the bound is refused on re-issue and on continuation, and a narrowing of it reports its unexplored sizes and offers no call | `RepairsAstraThree.test_I11BR3_02_a_stored_plan_over_the_bound_is_refused_and_never_offered` | `c11b_a3_reissue_unchecked`, `c11b_a3_continuation_unchecked`, `c11b_a3_root_unchecked` |
| F-I11BR3-03 a re-issue counts a record committed since the plan, and no longer one embargoed since | `RepairsAstraThree.test_I11BR3_03_a_reissue_counts_what_was_committed_since_and_drops_what_became_ineligible` | `c11b_a3_reissue_old_snapshot` |
| F-I11BR3-03 a re-issue under another task is released to that task, with the key an ordinary call of that task establishes, and draws its content from that task's allowance, not the first task's (F-I11BR4-01) | `RepairsAstraThree.test_I11BR3_03_a_reissue_under_another_task_is_charged_to_that_task` | `c11b_a3_reissue_no_task` |

The stored-filter test writes the oversized filters into a recorded plan directly, as a plan recorded under no bound would hold them; no supported path records one. The eligibility step of F-I11BR3-03 has no mutant of its own: eligibility is computed at every count and a plan records none to restore, so the clause-deletion principle applies to it; the old-snapshot mutant fails at the snapshot step first. F-I11BR3-01's test calls the recovery directly, since a one-cell page near the class's limit is not reached with the fixtures' sizes.

**The owner's ruling D-196 on SC-11B-01 (D4 candidate 0.61 §10.7, R-39; evidence candidate 1.63 X31(n), C-10.7-3).**

| Claim | Test | Mutants |
| --- | --- | --- |
| X31(n) over eight similar events, which a search with text proposes, `discover` lists no proposal, states similarity `not_evaluated` with reason `no_query_text`, and names `upms_get_overview` as hub orientation in its result and its rendering, not among its next calls | `OwnerD196.test_X31_n_no_proposal_over_many_similar_spans_and_get_overview_named_as_hub` | `c11b_d196_proposal_served`, `c11b_d196_hub_dropped` |

Runs: at `c6c4371`, `test_increment11b_db` and `test_overview` ran 103 tests OK (`.dev/logs/i11b_d196_mod.log`); both mutants were killed by their intended test (`tests/review_mutants_result_increment_11b_d196.md`). The whole suite at `ecbcf7d`: 1,044 tests OK, no leaked directories (`.dev/logs/wt11b_d196_unix.log`).

F-I11B-01's test of `plan_ref` refuses an absent plan, a `search` plan, a malformed reference, the plan from another session, and a reference beside valid or malformed filters or a continuation token, all alike; it also re-issues the session's own plan. A plan of another principal takes the same check and has no test of its own, since a session belongs to one principal. F-I11B-02's test inserts the exclusion row directly, as `index_jobs` writes it for an overlong rendering (`test_increment10b_db`), rather than embedding an overlong input. F-I11B-03's tests drive the count's clock past the cap during the span population.
| continuation keeps its range | `Expand.test_EXP_1_a_continuation_keeps_the_first_pages_range` | — (in this layout the recomputed range is the same) |
| T159 counts with units and a snapshot; no proposal, and `get_overview` named as hub orientation (D-196) | `Discover.test_T159_counts_by_scope_month_and_kind_with_units_and_a_snapshot` | `c11b_coordination_uncounted` |
| T159 eligible records only | `Discover.test_T159_counts_only_eligible_records` | `c11b_counts_ignore_eligibility` |
| T159 narrowing, unexplored with sizes | `Discover.test_T159_a_narrowing_search_reports_the_unexplored_cells_with_their_sizes` | `c11b_unexplored_empty` |
| C-10.7-5 only the caller's plan | `Discover.test_C_10_7_5_only_the_callers_own_plan_can_be_refined` | `c11b_refine_any_plan` |
| T17 the tool | `Discover.test_T17_discover_is_an_mcp_tool_and_refuses_unknown_arguments` | — |

`test_overview`'s refusal of `chunk: "slice"` is now `plan_invalid{reason: chunk}`, a chunk being a number.

#### Increment 11b repairs from the Claude review (not independent)

The review (`workplans/active/UPMS_Slice_1a_Core_Increment_11b_Claude_Review.md`) recommended NO-PASS on F-11B-01 to -07 and raised SC-11B-01 (the query-less similarity sample, for the owner). The mutant run at `d33326e` killed 9 of 9 (`tests/review_mutants_result_increment_11b.md`).

| Finding | Test (`tests/test_increment11b_db.py`, class `RepairsOne`) | Mutant |
| --- | --- | --- |
| F-11B-01 a second narrowing keeps its root | `test_F01_a_second_narrowing_still_reports_what_the_first_left_out` | `c11b_root_not_carried` |
| F-11B-02 a filter inside a cell; F-11B-03 counted now | `test_F02_a_filter_inside_a_cell_reports_what_it_left_out_and_F03_counts_now` | `c11b_unexplored_empty`, `c11b_counts_ignore_eligibility` |
| F-11B-04 the text carries the unexplored parts | the F01 test | `c11b_unexplored_not_in_text` |
| F-11B-05 neighbours count whole chunks | `test_F05_neighbours_count_chunks_on_one_long_span` | `c11b_neighbors_ignored` |
| F-11B-06 a chunk at `full` | `test_F06_a_chunk_at_full_returns_the_revision` | `c11b_chunk_refused_at_full` |
| F-11B-07 `discover` pages | `test_F07_discover_pages_its_cells_with_a_continuation` | `c11b_discover_unpaged` |
| F-11B-12 V-46 three months by two kinds; the unknown count | `test_V46_three_months_by_two_kinds_against_a_reference`, `test_F12_the_unknown_structure_count_has_its_value` | `c11b_month_dropped`, `c11b_unknown_uncounted` |

F-11B-08 (the `detail` enum), F-11B-09 (the next call marked as a template needing `query_text`) and F-11B-10 (the no-fit next call keeps the target) are repaired without tests. X31(n) and C-10.7-3 stayed unevidenced until SC-11B-01 was answered (answered by D-196; see the D-196 table below).

At `90fd222` the wider module set ran 276 tests, all OK (`.dev/logs/wt11b_t2.log`), and 13 of 14 `c11b_` mutants were killed (`tests/review_mutants_result_increment_11b_r1.md`). `c11b_chunk_ignored` survived, because with neighbours counted by chunk number a wrong target still yields a range holding the chunk; the chunk test now requires the exact enclosing section, and the rerun kills it (`tests/review_mutants_result_increment_11b_r1b.md`).

#### Increment 11b repairs from the second Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11b_Repairs_Claude_Review.md`) recommended NO-PASS on F-11B-R2-01 to -04.

| Finding | Test (`tests/test_increment11b_db.py`, class `RepairsTwo`) | Mutant |
| --- | --- | --- |
| R2-01 the unexplored list is bounded | `test_R2_01_a_narrowing_over_many_cells_still_fits_and_summarizes` | `c11b_r2_unexplored_unbounded`, `c11b_unexplored_not_in_text` |
| R2-02 every page counts again | `test_R2_02_every_page_counts_the_unexplored_parts_again` | — |
| R2-04 a budget stop in the counts is named | `test_R2_04_a_budget_stop_in_the_unexplored_counts_is_named` | `c11b_r2_budget_stop_silent` |
| R2-05 case-blind languages (the filtered root and UTC months: the R3-01 rows below) | `test_R2_05_a_narrowing_inside_a_filtered_root_and_utc_months` | `c11b_r2_language_case` |
| R2-05 unindexed spans are unknown structure | `test_R2_05_unknown_structure_counts_spans_not_yet_indexed` | `c11b_r2_unindexed_not_unknown` |
| R2-06 a later discover page: refused after an eligibility change, not after a write | `test_R2_06_a_discover_page_after_an_eligibility_change_is_refused_but_not_after_a_write` | `c11b_r2_discover_refusal_off`, `c11b_r2_discover_unbound` |

R2-03 (one engine deadline) and R2-07 to -09 are repaired without dedicated tests; R2-09 (a coordination record whose key the reader cannot read is named as skipped) changes 11a's `search`. The owner ruled SC-11B-01 on 29 November (D-196), so the Discover table's T159 row and the D-196 table below evidence X31(n) as evidence candidate 1.63 states it; and `c11b_counts_ignore_eligibility`'s intended test is `test_T159_counts_only_eligible_records`, not the F02 test.

**Observation for 11a's independent review:** a `search` answer with even one exact item does not fit orientation's 1,500 reference tokens, narrowing or not (`fit_page` finds no page), so an orientation-class search that finds anything is answered envelope-only `budget_limited`. The R2-01 test therefore runs at recall.

At `5fee060` the wider module set ran 282 tests, all OK (`.dev/logs/wt11b_t2.log`), and 19 of 20 `c11b_` mutants were killed (`tests/review_mutants_result_increment_11b_r2.md`). `c11b_r2_language_case` survived because the test's root had no language filter; the root now filters `en` and the narrowing `EN`, and the rerun kills it (`tests/review_mutants_result_increment_11b_r2b.md`).

#### Increment 11b repairs from the third Claude review round (not independent)

The round (`workplans/active/UPMS_Slice_1a_Core_Increment_11b_Repairs_2_Claude_Review.md`) recommended PASS with F-11B-R3-01 to repair before the independent pass. The tests are in `RepairsThree` (dated months of their own) and `RepairsThreeHidden` (a tenant of its own, 257 coordination records).

| Finding | Test (`tests/test_increment11b_db.py`) | Mutant |
| --- | --- | --- |
| R3-01 a narrowing keeps the root's filters inside its cells | `RepairsThree.test_R3_01_a_narrowing_keeps_the_roots_filters_inside_its_cells` | `c11b_r3_merge_request_only` |
| R3-01 a merged time range: the later start, the earlier end | `RepairsThree.test_R3_01_a_narrowing_takes_the_later_start_and_the_earlier_end` | `c11b_r3_earlier_start`, `c11b_r3_later_end` |
| R3-01 cells are by UTC month | `RepairsThree.test_R3_01_months_are_utc_months` (the month function at UTC-6 and UTC+5) | `c11b_r3_local_month` |
| R3-01 a partly stopped narrowed count leaves its sizes unknown | `RepairsThree.test_R3_01_a_partly_stopped_narrowed_count_leaves_its_sizes_unknown` | `c11b_r3_absent_cell_exact`, `c11b_r3_zero_unknown_dropped` |
| R3-03 past the listed cells, both counts are offered | `RepairsThree.test_R3_03_past_the_listed_cells_both_counts_are_offered` | `c11b_r3_root_call_only` |
| F-I11AR2-01's rule in `discover`: a stopped coordination count is reported alike with trailing hidden rows | `RepairsThreeHidden.test_F_I11AR2_01_trailing_hidden_rows_leave_a_stopped_count_unchanged` | `c11b_r3_no_final_check` |
| R3-01 (F-11B-R2-03) the unexplored counts get only the engine time the search left, and R3-04 their stop: `status`, every field, the envelope `budget_limited`, the search's own `evaluated` and `events` kept | `RepairsThreeSearch.test_R3_01_the_unexplored_counts_get_only_the_engine_time_the_search_left`, `RepairsThreeSearch.test_R3_04_unstopped_counts_are_complete` | `c11b_r3s_deadline_whole_cap`, `c11b_r3s_own_clock`, `c11b_r3s_status_ignored`, `c11b_r3s_evaluated_all_skipped`, `c11b_r3s_no_status`, `c11b_r3s_stop_fields` |
| R3-01 a write into a left-out cell between pages leaves its size (`bound`) | `RepairsThreeSearch.test_R3_01_a_write_between_pages_leaves_the_unexplored_size_unchanged` | `c11b_r3s_unbounded` |
| R3-06 `search` and `discover` count only the scopes the held right covers | `RepairsThreeSearch.test_R3_06_search_counts_only_the_scopes_its_right_holds`, `RepairsThreeSearch.test_R3_06_discover_counts_only_the_scopes_its_right_holds` | `c11b_r3s_search_all_scopes`, `c11b_r3s_discover_all_scopes` |

The search-side items, repaired after 11a was merged at `fdf9689` (D-189) and listed in the rows above (`RepairsThreeSearch`): the shared engine deadline, the search-side `bound` between pages, R3-04 and R3-06. The `key_unavailable` test came with the merge (11a's `test_F_I11AR2_02_a_readable_record_whose_key_is_unreadable_is_never_a_silent_absence`). R3-06's tests hold the right over the home scope while a further scope, a name only, is readable when the answer is built; they show the reported scope lists, not that no record outside the right is counted, since Slice 1a-core has one scope per user and the window cannot hold records. The unexplored counts' own `within` is tested in round four (R4-03). The three EXP-1 branches F-11B-R3-01 item 7 owed are tested (the last three `Expand` rows): a chunk in a section that does not fit, a chunk of a revision that became unreadable, chunk identity under embedding version 2. `count` now takes its clock at call time, so a test can substitute it. **Mutant run at `4a37bd4`** (`tests/review_mutants_result_increment_11b_r3.md`): 8 of 8 `c11b_r3_` mutants killed by their intended tests; the module ran 30 tests OK (`.dev/logs/i11b_r4.log`). **Search-side run over `5583336`:** the affected modules, with `test_backup` and `test_restore` for the teardown fixes, ran 457 tests OK (`.dev/logs/i11b_r3s_mod.log`); 12 of 12 mutants were killed by their intended tests: the nine `c11b_r3s_`, and `c11b_r2_unexplored_unbounded`, `c11b_r2_discover_unbound` and `c11b_unexplored_not_in_text`, re-anchored (`tests/review_mutants_result_increment_11b_r3s.md`). The whole suite at `e361e07`: 1,022 tests OK (`.dev/logs/wt11b_r3s_unix.log`). **EXP-1 run over `e361e07`:** `test_increment11b_db` ran 38 tests OK (`.dev/logs/i11b_exp1_mod.log`); 2 of 2 `c11b_r3s_chunk_` mutants were killed by their intended tests (`tests/review_mutants_result_increment_11b_exp1.md`). **Round-four run:** `RepairsFour` and the 11b module ran 466 tests OK (the affected modules) (`.dev/logs/i11b_r4_mod.log`); 9 of 9 mutants were killed by their intended tests: the seven `c11b_r4_`, and `c11b_r3s_unbounded` and `c11b_r3_root_call_only`, re-anchored (`tests/review_mutants_result_increment_11b_r4.md`). `second_tenant`'s key directory is removed at exit, and `BackupCase` closes before it removes its tree (F-11B-R4-04). **Astra round-one repairs:** the affected modules ran 471 tests OK (`.dev/logs/i11b_a1_mod.log`); 6 of 6 mutants were killed by their intended tests: the five `c11b_a1_`, and `c11b_r2_unindexed_not_unknown`, re-anchored (`tests/review_mutants_result_increment_11b_a1.md`). The whole suite at `a6662e7` was stopped unfinished when Astra's findings arrived, and gives no evidence. **Astra round-two repairs:** the affected modules ran 471 tests OK (`.dev/logs/i11b_a2_mod.log`); 8 of 8 mutants were killed by their intended tests, the five `c11b_a1_` and the three `c11b_a2_` (`tests/review_mutants_result_increment_11b_a2.md`). The whole suite at `f5386cb` was stopped unfinished when Astra's round two arrived. The whole suite at `423fc9f`: 1,036 tests OK (`.dev/logs/wt11b_a2_unix.log`). **D-193 and D-194:** the affected modules ran 474 tests OK (`.dev/logs/i11b_d194_mod.log`); 8 of 9 mutants were killed by their intended tests: three `c11b_d19_`; `c11b_a1_recovery_copies_filters`, `c11b_a2_filters_first` and `c11b_r4_over_class_offered` over the changed tests; and `c11b_r3_root_call_only` and `c11b_r4_unexplored_no_task`, re-anchored (`tests/review_mutants_result_increment_11b_d194.md`). `c11b_d19_filters_unbounded` timed out instead: with the bound removed, the fixture's loop that grows filters to the bound never ended. The loop now stops at 64 entries and fails; rerun, `test_increment11b_db` ran 52 tests OK (`.dev/logs/i11b_d194b_mod.log`) and the mutant was killed (`tests/review_mutants_result_increment_11b_d194b.md`). The whole suite at `304c527` was stopped unfinished when Astra's round three arrived, and gives no evidence. **Astra round-three repairs at `6475c9d`:** the affected modules ran 478 tests OK (`.dev/logs/i11b_a3_mod.log`); 13 of 14 mutants were killed by their intended tests: the seven `c11b_a3_`, three `c11b_d19_`, and `c11b_r3_root_call_only`, `c11b_r4_no_margin` and `c11b_r4_allowance_ignored`, re-anchored (`tests/review_mutants_result_increment_11b_a3.md`). `c11b_d19_allowance_without_margin` survived: its test's allowance of the one-cell page plus 2 tokens lay within the page's variation between builds, so the mutant's rebuilt page could still exceed it. The allowance is now midway between the page and the page plus the margin; rerun, `test_increment11b_db` ran 56 tests OK (`.dev/logs/i11b_a3b_mod.log`) and the mutant was killed (`tests/review_mutants_result_increment_11b_a3b.md`). The whole suite at `20ec19f`: 1,043 tests OK, with no leaked directories (`.dev/logs/wt11b_a3_unix.log`). **Astra's round four** (`UPMS_D4_0_60_Evidence_1_62_Increment_11b_Independent_4_Astra_Review.md`) found F-I11BR3-01 to -04 resolved; its Low F-I11BR4-01, that the cross-task test did not pin the second task, is repaired at `90ad9e3`, where `test_increment11b_db` ran 56 tests OK on a clean tree (`.dev/logs/i11b_a4_mod.log`).

### Increment 11c recovery fit

Evidence 1.70 Q3-9 (RF-1) exercises D4 0.68. `tests.test_increment11c_db` uses the daemon, MCP argument conversion, PostgreSQL release accounting and the pinned tokenizer. `tests.test_restore_assembly.PreviewReferenceRestore` and `PreviewReferenceContained` use the local archive/replica restore fixture with resumable per-session binding and the pinned tokenizer in both daemons.

| Q3-9 branch | Evidence |
| --- | --- |
| (a)–(c) Preview recovery | 180 explicit targets, compact recovery by reference, first-page restart and a final-page-only token. Each re-delivered page leaves deletion, schedule, barrier, result and idempotency state unchanged. A changed confirmation uses its stored fresh preview. |
| (d) Deletion status | Cut-page restart, task-bound fresh-preview retrieval, and both complete paths to the cancelled schedule's fresh preview. Every page checks unchanged schedule state and stored-result bytes. |
| (e), (i) Preview admission | Unknown, non-preview and foreign references have the same refusal. Invalid pairings are rejected first, including with foreign references. Revoking target visibility or adding an authored descendant yields `preview_changed` with no token. |
| (f)–(h) Reads | Task-bound expansion and overview fallbacks. History and evidence restart, retain the cut token, and offer executable continuations at the served layer. A 33-token escaped reference is refused by access explanation and search. |
| (j1)–(j4) Restore | Proven restore resumes a surviving session with replacement credentials. The surviving preview re-delivers and the result missing since restore is refused. Old credentials fail authentication. A new session before review of an unproven restore receives the same refusal for the old reference and an unknown reference. A new readable preview receives `scope_contained`. |
| (k) Call matrix | Each offered call uses its emitted arguments. The named task's allowance and release ledger are compared with the default task. Access explanation accounts to the named task with zero content. For otherwise omitted continuations the case widens the envelope cap. See I-214 for reachability. |
| (l) Key offer | A compact recovery publishes `offer_ref`. Its verbatim continuations keep `offer_ref`, `max_content` and `task_ref` and count toward the second call, and every re-delivered page leaves non-release state unchanged. Foreign, unknown and non-offer references are rejected. Mixed arguments are checked first. |
| (m) Zero limit | Search with and without a hit, discover, coordination expansion, history and preview all recover at class capacity. An empty search releases and charges structure when its offered call is followed. |
| (n) Terminal reason | Overview, search and discover report `page_over_limits`. Overview coverage that exceeds the page limit stays mandatory. A failed coverage read yields `coverage_unavailable` at ample, short and zero allowances. Search and discover also exercise failed coverage reads and preserved coverage on successful pages. |
| (o) Allowance order | Short history and preview budgets and a spent overview task escalate. Discover's allowance fits its measured page and falls short of the R-36 margin, so it escalates. |

T150 exercises missing declarations on the committing key-offer form. The 11a D186-5 regression and 11b R4-01 regression exercise recovery at a zero requested limit. The 11b R4-02 over-class test checks the terminal reason. The D-123 overview regression retains its bounded SQL timeout and uses the page limit for restore coverage.

The independent code-review regressions exercise the later-page history fallback and evidence terminal outcome (F-11C-C01), targeted stale/partial index delivery and gap-query timeout retry (C02–C03), and measured estimates in compact recovery and escalation envelopes (C04). They use a migration-24 legacy preview row and a size-only offer receipt to check release admission, force index access-explanation overflow, check refusal attribution, and drive a validation refusal through size-only accounting (C05–C07). The mutant report records unittest assertion failures and errors separately.

The second code-review round tests the remaining allowance between the first page and a later page for history, evidence, deletion preview, deletion status, and key offers. History restarts at index and the other calls escalate with the later page's estimate. A unit test covers the final two-row page that saves a continuation token. A separate fixture serves and confirms a complete legacy binding with no release naming the preview reference. Each case has a reverting mutant. Run logs bind HEAD, the dirty-path count, and source and test digests.

The third code-review round checks that a later evidence page over the class limit yields `page_over_limits` when the first page fits the allowance, and that a later history failure with 150 tokens remaining estimates escalation using the measured index page. A projection unit test reaches the later-line window for overview and context and checks both the index continuation and excerpt fallback. Reverting mutants exercise each defect. Every final control log binds the same source and test digests as the mutant report.

This covers C-10.10-21, C-10.3-21, C-10.3-22, C-12.1-25 and C-12.6-31 under Q3-9, with cut-token retention under C-10.3-23. CM-7 measures both MCP tool configurations. The `c11c_` mutants and their intended assertions are linked in `tests/review_mutants_result_increment_11c.md`.

### Increment 11d: a later row no class holds (D-202)

Evidence 1.71 Q3-9 (p) exercises D4 0.69's order for a later row, on the 11c fixtures:

| Q3-9 branch | Evidence |
| --- | --- |
| (p1) Over-limit later row | `TerminalRecovery.test_C01_later_evidence_row_over_limit_is_terminal`: a later evidence row over the recall limit, with the first page within it, answers `page_over_limits` at ample allowance and at one token remaining, with no escalation; `test_R3_01_over_limit_evidence_row_cannot_use_more_allowance` keeps the allowance between the two pages. Mutants `c11d_allowance_before_over_class_later_row` (0.68's order) and `c11c_r6_escalates_for_over_class_later_row` (the check removed) |
| (p2), (p3) Class-servable later row | `later_escalation`, used by the evidence, preview, deletion-status and key-offer cases: at 1,100 remaining, between the first page and the later page, the escalation estimates the later page; at one remaining, below both, the same call. Mutant `c11d_short_allowance_estimates_first_page` |

After Astra's review of `b75ce99` (NO-PASS, F-11D-01 and -02):

| Finding | Evidence |
| --- | --- |
| F-11D-01 event expansion measures the page where it stopped | `ReadRecovery.test_F_11D_01_event_expand_later_page_controls_recovery`: a continuation starting in a character the sizer weights (an expansion page can be one character, so with the reference tokenizer alone the two smallest pages differ by about as much as a fresh token's size varies), after a 4,000-character ASCII prefix that the first page is asserted to pass; below both pages and between them, the escalation estimates the later page, and with that page's measure the continuation is served. Mutant `c11d_r2_expand_ignores_later_page` |
| F-11D-02 Q3-9 (p2), (p3) for direct `get_history` at index | `InspectionRecovery.test_F_11D_02_index_history_later_row_controls_recovery`: the later revision's index row widened by fixed control rows through `history._revisions`, then `later_escalation`. Mutant `c11d_r2_history_index_ignores_later_row`, which drops the later row only for a direct index request |

The F-11C-R4-02 follow-up adds `c11c_r6_overview_index_repack_from_zero`, which sizes the overview's index re-pack from the first row, for `test_R3_04_later_overview_and_context_line_controls_recovery`.

Test hygiene (Owner Questions 23 §4): `EmbeddingCase` in `test_increment10b_db` registers `release_model` as a class cleanup that runs after its instance closes. It drops the class's references to the e5 model, collects them and returns the freed heap, so an embedding class no longer keeps about 1.3 GB for the rest of the process. `test_increment10b_db`, `11a_db` and `11b_db` now run whole under the suite's memory cap; 10b_db's peak is 2.0 GB.


### Increment 11e

`tests.test_increment11e_db` drives the registered daemon, the CLI's owner transport and the MCP server's JSON-RPC and send path. It uses the pinned reference tokenizer and local model fixtures. The applicable Appendix B rows are exercised through these named cases.

| Cases | Exercise |
| --- | --- |
| T158, T166, V-50, Q3-2, C-10.6-1 and -4–8, C-20-4 | Independent task ledgers, an injected four-second predictor, actual bounded execution, direct approval, wrong-task and wrong-session refusals, expiry, one-time use, and invalidation by the proven restore-record operation |
| CM-6, X21, T160, Q3-9(k), C-10.5-13–16, C-10.8-1 and -9 | Retrieval of an independent hit at both context layers, cited unassessed support, an uncited orientation line, and verbatim continuation with its task |
| AC7, V-1, V-35, C-7.1-2, C-10.10-12, C-20-1 | The owner's CLI reads with a write-only/curate/manage scope entry, and a 30-item search above the agent payload bound |
| DEC-1, T62, T163, CH-3, P-RES, T164, C-9.4-2 and -4, C-10.5-8, C-12.1-10–13 | Search decision status and three qualifications, original beside rendering, a rendering-vector proposal checked across a barrier, declared resolution, and session capture indications |
| POS-1, SLICE-1, C-6.4-3, C-5.3-1 | A committed eligible delta position on both sides of an injected work stop, and refusal of later-slice coordination kinds through CLI and MCP |

`test_skeleton.Tokenizer` measures both tool configurations against CM-7. The 11e definitions measure 1,925 and 1,951 pinned reference tokens. The procedure measures 153. The 11e mutants are registered in `review_mutants.py` with the `c11e_` prefix. Execution and coverage limits are in [the 11e mutant report](review_mutants_result_increment_11e.md).

The round-one database controls in `tests.test_increment11e_repair_db` cover approval from a later page, exhausted engine allowance, reassembly, unavailable log copies, additive declared resolution, cold admission, the processor gate, context recovery sizing, keyed metadata lookup, refused-run accounting, independent checkpoint-derived retrieval, schema ownership and candidate-bound continuation. They include the final confirmation token in a paginated deletion preview and the final key-offer page before key choice. The two restored RF-1 and direct context assertions check the full offer shape and exact empty coverage projection.

Round two adds `tests.test_increment11e_repair2_db`. Its PostgreSQL matrix walks event and rendering results, all served coordination kinds and states, and decisions with withdrawn, missing and unreadable bases to terminal pages. Rendering results expand through their original citation. The CM-6 controls assert hub, checkpoint and cited retrieval on the first page when all fit and measure the released retrieval portion at both layers under load. The round also restores D-187’s largest-cap assertion and discriminates whole-phrase lookup, cold admission, checkpoint exclusion and capture-gap witness selection.

Round three adds `tests.test_increment11e_repair3_db`. At the default 1,500-token
bound, the PostgreSQL/MCP fixture walks eight English and Chinese hits and ten
hub lines at each layer. It checks checkpoint-first ordering, exact short
excerpts, expansion by citation, compact token bindings, and fixed structure
within 500 tokens on the measured first page. The CM-6 and item-kind matrix
also use the default context bound. The `c11e_r3_` mutants restore checkpoint
postponement and loss of an oversized hit.

### Increment 16c, closure tests, part 2

| Module | Cases | What it checks |
| --- | --- | --- |
| `test_overview_replay_db` with `reference_overview` | T36, T46 (evidence 1.89 §2.2) | The released L0 and L1 pages against a reference projection of every item of D4 §11.1 and §11.2. The reference plays all canonical commits from the first one. It is written from the text of D4 and imports nothing of the product. T36 also puts eight fixed questions to the L0 pages alone. T46 reads after every step while the outbox is paused. |
| `test_allocation_growth_db.FullGrowth` | W-18 | 12 GiB allocated and 8 GiB used, then about 1.6 GiB of growth by captures, indexing, embedding and purges side by side, with the PostgreSQL cluster inside the data directory and the daemon's own disk monitor. **Only with `UPMS_W18_FULL=1`.** About two minutes. It writes about 2 GB. Its file system needs about 5 GB free, since the reserve of 2.4 GiB holds for the volume too. |
| `test_allocation_growth_db.ShortGrowth` | none | The same steps from 256 MiB below the boundary, about 45 s. It is the daily run and the one the mutants name. **It is no evidence for W-18.** |
| `test_allocation_growth_db.WholeAllocationIsReserve` | W-18, second run | A 2 GiB allocation refuses captures, indexing and embedding at once, and a permission change goes on. |

- **Open points of D4.** `reference_overview.OPEN` names them. A comparison neither demands nor forbids what depends on one.
- **"Recent" events.** `reference_overview.recent` holds the period of 168 hours by commit time. This is D4 §11.1 with point 3 of Amendment 6 (D-216).
- **Budgets.** T36 and T46 raise the overview's 200 ms limit to 30 s, so that a busy machine does not decide a comparison. T46 sets the commit limit to 2 for the stale page.
- **Mutants.** `o1_` (overview) and `o2_` (W-18) in `review_mutants.py`. The `o2_` mutants name the short run.
- **Sockets.** None of these classes needs a Unix socket. With `UPMS_PG_TCP=1` they run in a sandbox that refuses them.

### Increment 16c, closure tests, part 3

| Module | Cases | What it checks |
| --- | --- | --- |
| `test_bulk_delay_db.ThousandEvents` | BULK-1 | One deletion of 1,000 real events. All payloads stay readable until `execute_at`, through retries and a restart. Then cancellation, and a changed plan. About seven minutes. |
| `test_bulk_delay_db.Classification`, `WholeScope` | BULK-1 | Both sides of each classification boundary, and the whole readable scope |
| `test_contained_restore_db` | BK-4 | The trajectory after BK-3's acknowledged restore: reads by the second person and by the owner's sessions, the owner's capture and search, a purge, the review of one scope, and a scope that stays `restore_unresolved` |
| `test_increment16c8d_db.Residue` | Q4-6 | Label and query text, and their vectors, searched for in every table, every file of the cluster and the instance, every open file, standard error and process memory |
| `test_increment16c8d.NativeScanControls`, `TokenizerCache` | Q4-6 | The memory scan tells a live copy from freed memory |
| `log_custody`, `test_log_custody` | W-4, S-6 | The log scan and its controls |

- **Clock.** `dbclock.InjectedClock` moves the database clock. These tests and all branches of Q4-1 let `execute_at` pass that way. Tests of other cases still change `execute_at` with SQL; part 6 names them.
- **Freed memory.** `with_freed_memory_overwritten` runs a test again in a child whose allocator overwrites freed memory. A copy found there is live. It relies on glibc's `GLIBC_TUNABLES`.
- **One test is held back.** The last English word of a search stays in the stemmer's native buffer (product defect F-CT3-01). Its test fails today and goes in with the repair; its text is in the integration check of closure tests, part 3.
- **The log scan.** It reads what UPMS code writes to standard error in any Python process of the run, and every PostgreSQL server log. It compares them with the strings that clients send and the daemon seals. A hit is a word or three words in a row that the product's source does not hold, or an unkeyed hash of a text or word. A word that the product's source also uses is found only as part of such a run. UPMS identities and plain numbers are not counted as payload.
- **Not read by the log scan:** a child that does not load the fixture's `sitecustomize` (`python -I` without `isolated_entry`, or a stripped environment), what a native library writes to standard error, and the traceback of a thread that dies inside the test process.
- **Mutants.** `o3_` in `review_mutants.py`, and `c16c8a_w4_log_query_text`.

### Increment 16c, closure tests, part 4

| Module | Cases | What it checks |
| --- | --- | --- |
| `child_environment` | BK-11 | Shims for Python, the PostgreSQL programs and rclone. Each saves the environment and arguments its process received, then becomes the real program. |
| `test_credentials.Replacement` | BK-11 (a), scan | `pg_restore`, `pg_dump`, the transfer worker and rclone receive no secret. `ChildEnvironmentControls` shows that a planted value is found, also in a grandchild. |
| `test_increment16c8b_db.ArchiveCases` | BK-11 (d), (e), (g) | The restore record in (d) and (e). Old, absent and new credentials at the running daemon. In (g): the live instance while the load runs, and the scratch secrets only in the scratch instance. |
| `test_increment16c8b_db.RotatedSecrets` | BK-11, scan | Every child of the restore job and of the restored daemon, the restore command's output, the decrypted and decompressed archive, the decoded log, all files, and a database export |
| `test_upgrade_matrix_db` | F-S16CM3-02, T16 (a) | A fresh install, four parents, an upgrade killed inside each open batch, 0043's refusal and repair, and records written by schema-40 code. All end in the same public turn and search. |

- **Sockets.** `ArchiveCases` and `RotatedSecrets` need Unix sockets. The others do not.
- **Predecessor code.** `UpgradeOfPredecessorRecordsDb` is skipped unless `UPMS_PREDECESSOR_TREE` names an export of schema-40 code: `git archive d623bf4 src tests tools`, unpacked in an empty directory. It runs that code's own fixture, so it also needs the E5 and tokenizer files.
- **Not `0adc30c`.** That earlier schema-40 commit has another text of migration 39. The migrator refuses such a database by design.
- **Unratified.** The operator's upgrade procedure is not ratified. The tests call the migrator directly, with no instance running.
- **Mutants.** `o4_` in `review_mutants.py`.

### Increment 16c, closure tests, part 5A (Amendment 6, D-216)

| Test | Cases | What it checks |
| --- | --- | --- |
| `test_increment16c8c_db.Tap` | T17, CM-1, V-60 | Reads every MCP write and counts its content, structure and envelope with the pinned tokenizer, each against its own bound. Checks the layer that the envelope states. |
| `AccountingCases.test_V60_*` | V-60, C-13.2-11, X15 | A structure larger than the content cap, a page of structure only, an allowance that holds either part but not both, zero allowances, content exactly at its bound, and the writes before, during and after a redaction |
| `AccountingCases.test_T17_CM1_the_four_added_lookups_are_cut_at_the_recall_limit` | T17, CM-1 | `expand`, `get_evidence`, `get_history` and `deletion_status` end a page at 4,000 tokens although the allowance is ample |
| `test_increment16c8b_db.RetrievalCases.test_CM_6_*` | CM-6 | Every read of the layer table at every requested layer, first with room, then with nothing left for the task |
| `test_increment16c8a_db.MixedQuery` | W-23 | The real splitter and analyzer. Both orders, the alternative, and similarity apart |
| `test_increment16c8a_db.DerivedCustody.test_T55_*` | T55 | `db-choice` and `database` as decisions: the offer before the second decision, then the cues. The pinned score is 0.8856 against 0.85. **A miss reopens the calibration. The pair is not changed.** |
| `test_increment16c8a_db.CaptureTime.test_V3_*` | V-3 | Observed time and precision, the October filter, and the 168 hours at the cutoff and one microsecond before it |

- **V-3 is not complete.** The stored projection counts seven calendar days in the database's time zone, so it is an hour off across a clock change (F-CT5A-01). The test that shows this waits for the repair and is not in the tree. The served overview is right.
- **W-23 and the splitter.** The splitter tags "部署" alone as `zh` with the ambiguous script `Hani`, and the analyzer then uses n-grams. The owner's tag correction makes it the zh-Hans record that the case asks for (F-CT5A-02).
- **`explain_access` without allowance.** Its layer travels inside the envelope. D4 §10.8 then asks for the layer and for `null` at once. The tests accept both there (F-CT5A-03).
- **Mutants.** `o5_` in `review_mutants.py`, and the older ones that name these tests.

### Increment 16c, closure tests, part 5B

Amendment 6 of D4 0.85 and evidence 1.89 (D-216), points 5 and 6.

| Module | Cases | What it checks |
| --- | --- | --- |
| `test_stalled_upload_db.FullStall` | BK-2, captures during a stalled upload | 600 captures over 600 s of real time while a real archive's upload is held in front of rclone. Each has its own deadline and thread, so a slow answer cannot delay or hide another. Latency counts from the deadline. **Only with `UPMS_BK2_FULL=1`.** About ten and a half minutes. It prints every latency. |
| `test_stalled_upload_db.ShortStall` | none | The same for 20 s. It is the daily run and the one the mutants name. **It is no evidence for BK-2**, and its output says so. |
| `test_increment16c5_db.WithdrawnRight` | Q4-1 (c) | Two whole-scope deletions, each stopped after its entry, which is written in parts. While the daemon is stopped, each session gets a later grant. The grants differ only in the right to write. Start-up commits one deletion and voids the other, once. The retry gets the stored receipt. |
| `test_increment16c6b_db.DetectionRace` | Q4-5, the race | The daemon's own deferred detection is paused inside the detector. The span is corrected. The detector then gives another tag. The correction, its generation, its history and the search by language survive, also a restart, while the next span is detected. |

- **The fixture of Q4-1 (c).** `revise_grant_while_stopped` is the only one of its kind, and no other branch may use it. The void row of branch (m) comes from a restriction that a real command commits between two parts.
- **Moved clocks.** `test_BK2_ten_minute_upload_stall_with_one_capture_per_second_and_maintenance` moves a clock and issues each capture after the last answer. It stays as a regression and does not count for BK-2.
- **Sockets.** These classes run with `UPMS_PG_TCP=1` in a sandbox that refuses Unix sockets. The process twins of Q4-1 (c) in `test_increment16c8f_db.RecoveryProcesses` need them.
- **Mutants.** `o5_q41_`, `o5_q45_` and `o5_bk2_` in `review_mutants.py`.

### Increment 16c, closure tests, part 6

D4 0.85 and evidence 1.89 with Amendments 1 to 6 (the last is D-216).

| Test | Cases | What it checks |
| --- | --- | --- |
| `test_increment16c8d_db.StatusSurvives.test_TE_02_*` | TE-02, retried results | A retried key offer keeps kind, status and author; a retried fresh deletion preview keeps what each unit is. Each runs at a bound that fits and at one token less, where it pages. A record of the offer that the reader may no longer see is not shown or counted. |
| `test_contained_restore_db.ArchiveRoundTrip` | TE-02, archive round trip | A decision, a closed commitment, an interpretation and a checkpoint, read before an archive and after its restore, in JSON and in text. Then `search` and `expand` at a bound that fits and at one just too small. |
| `test_increment16c6a_db.CoverageConditions` | O4, T60 | One instance goes through every incomplete state. Each stands in its own field, and no answer states absence. A complete search that finds nothing is the control. |
| `test_increment16c8b_db.RetrievalCases.test_T149_*` | T149 | `search`, `expand` and `get_history` send the source again: later in the same session, and after a resume on a new connection. |
| `test_increment16c5_db.LargeDeletion`, `RestoreParts`; `test_increment16c8f_db.RecoveryProcesses` | Q4-1 | The database clock passes `execute_at`. No test of Q4-1 rewrites it. |
| `test_increment16c8a.Structural.test_S8_W26_*` | S-8, W-26 | The names of the MCP tools and their arguments, the commands and options, the daemon operations, the tables, columns and allowed values, and the configuration keys, against the surfaces of D1 §11. The tools, the commands and the coordination kinds are closed lists. |

- **Two tests are held back.** The text of a key offer names neither kind nor status (product defect F-CT6-01), and the coverage of an answer gives only the number of spans that n-grams alone serve, not their languages (F-CT6-02; D4 §10.5). Their tests fail today and go in with the repairs; their texts are in the integration check of closure tests, part 6. Until then TE-02 and T60 are not met.
- **Compaction.** A client that compacts tells UPMS nothing, so the product sees one more call in the same session. That the real client keeps its session key is I-1.
- **Archived records.** This slice archives none (D4 §10.1), so O4 cannot build that state. The test checks that a request for archived records is refused.
- **W-26, open.** The test does not decide whether the status `deleted` in a history is one of D1's "deletion and withdrawal markers" (F-W26-01).
- **`execute_at` still set with SQL,** outside Q4-1: `test_deletion.due`, and one place each in `test_increment11c_db`, `test_increment16c5_round1`, `test_increment16c6c_db` (W-8) and `test_index_rebuild_db`.
- **Sockets.** `test_increment16c8f_db.RecoveryProcesses` needs Unix sockets. The others do not.
- **Mutants.** `o6_` in `review_mutants.py`.

### Increment 16c, size switches of the large cases

Seven acceptance cases run in the suite at a small size. Each now has a switch for the size. `tests/sizing.py` reads
them and prints whether the run is the full one. A run below the full size is no evidence for the full case.

| Case | Test | Switch (default, full size) |
| --- | --- | --- |
| T159 | `test_increment16c8c_db.DiscoverEnvironment.test_T159_discover_*` | `UPMS_T159_F_ENV_LIMIT` (240, 100,000 records) |
| T145 | `test_increment16c8b_db.IndexSequenceCases.test_T145_small_*` | `UPMS_T145_F_ENV_LIMIT` (12, 100,000 records). `UPMS_T145_PLANS` (1,000, 1,000) goes lower for probes only. |
| T168 | `test_increment16c8c_db.PurgeWorkload.test_T168_many_*` | `UPMS_T168_BURST` (8, 1,000 deletions), `UPMS_T168_F_ENV_LIMIT` (0, 100,000 background records; no text fixes the store) |
| T97 | `test_increment16c8c_db.PilotYear` | `UPMS_T97_EVENTS` (2,400, 100,000 in the year), `UPMS_T97_BURST` (0, 1,000 deletions) |
| T155 | `test_increment16c8c_db.PurgeWorkload.test_T155_*` | `UPMS_T155_F_ENV_LIMIT` (0, 100,000 background records; no text fixes the store) |
| X6 | `test_increment16c8c_db.SweepWindows` | `UPMS_X6_CAPTURES` (0, 60 real captures in each simulated minute) |
| BK-1 | `test_increment16c8f_db.EnvelopeArchive` | `UPMS_BK1_F_ENV_LIMIT` (24, 100,000 records) |

- **`UPMS_F_ENV_FIRST`.** F-ENV holds 10,000 records of 512 bytes, then 90,000 of 119 KB. With 10000 a run takes large
  records only. A prefix alone says nothing about them.
- **Phase lines.** Wall time, processor time of the test process, peak memory of the test and its database server,
  and disk use. They are measurements, not assertions.
- **Limits.** Some full sizes cannot finish as the test and the product stand. The scaling report of increment 16c
  (`workplans/active/UPMS_Increment_16c_Full_Size_Scaling_2026-12-24.md`) gives the numbers.
