# UPMS Gate B: review of the B-3 glue amendment r6 and the R13 socket-sidecar amendment draft r3

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Reviewer** Claude (Anthropic), Opus 5.5. Cross-family review. The author is GPT-6.2 Sol (Codex). I wrote none of the subject. · **Mode** Independent D4 review under the software-design Independent Review contract.

R is the repository root. S is `R/.dev/wip/i16c/snap-b3r6`, an export of commit `7ded8ac` on branch `upms-increment-16c-merged`. I compared all 2,005 tracked files of `7ded8ac` with S using `git hash-object`. All match. (`src/upms/_hostcheck_tool.py` is a symlink in Git and in S, with the same target.) I checked every row of staging manifest r6. All rows match except `workplans/README.md` (F-R7-08). I changed nothing in S or in the worktree and made no git writes. My only written file in R is this review. Test copies, mutant copies, the PostgreSQL source extract and the initdb experiment were under `$TMPDIR` only and are not kept. The appendix lists every edit so the work can be rebuilt.

## Verdicts

| Part | Verdict |
|---|---|
| B-3 glue r6 (amendment draft r6, staging manifest r6, report r6, code diff `a5f572a..7ded8ac` in `src` and `tests`) | **PASS with repairs.** Every F-R6 finding closes in the code, some with small residuals. The capacity pins match the capacity numbers, are read back on the peer-checked session and refuse on mismatch. The source no-spill rule is not weakened. I found no wrong-result defect. Three Medium items remain. Almost none of the new r6 guards has a test that fails when the guard is removed (F-R7-01). B-3 r6 is built to capacity r5, but capacity r6 is the version going to the owner, and r6 asks for verifier per-operation deadlines that B-3 r6 does not have and does not hold (F-R7-02). The report tells the owner the shell "and its runtime" are bound, but only the shell file is bound (F-R7-03). |
| R13 socket-sidecar amendment draft r3 | **PASS.** It binds B-3 r6 by hash, keeps the option (a) rows held until an owner record is bound, and states what the inventory checks. It touches only the held option (a) rows. It matches the code. |

**Readiness for owner ratification.** B-3 r6 plus R13 r3 is ready for owner ratification **only together with the owner's SC-R4-1 decision**, and only if that decision is option (a). The ratification must also:
- keep SC-R5-INIT as an open hold on every installed anchor and verifier start, with the corrected route (i) wording from F-R7-03;
- resolve F-R7-02 in the record itself: state that capacity r6 governs, and that the verifier restore route stays held until it has per-operation deadlines (or until B-3 is rebound to capacity r6);
- carry F-R7-01 and F-R7-04 to F-R7-08 to the next revision, as earlier ratifications carried text gaps.

If the owner chooses option (b), r6 is not ready. The held anchor and selection code would have to go first.

**Counts.** Two SERIOUS CHALLENGES. SC-R4-1 is carried and still waiting for the owner. SC-R5-INIT is carried and sharpened. New findings: 0 High, 3 Medium, 5 Low (F-R7-01 to F-R7-08).

## SERIOUS CHALLENGES

### SC-R4-1 · Anchor cluster and selection workdir. Carried, held for the owner

**Route to:** the product owner, as owner of 0.42 §B3 and of the E24 key-free launch decision.

r6 keeps option (a) as a held proposal. It also fixes the one place where r5 had made the proposal live. The installed recovery inventory now refuses `anchor-data`, `archive-selection` and `anchor-socket` until `_OPTION_A_OWNER_DECISION_SHA256` is set (S `src/upms/gateb_recovery.py:136-148`). It is `None` today (`:140`). The names still refuse at every other root. My R16 re-run and the new test `test_option_a_inventory_requires_owner_binding_and_exact_root` show this. The installed reader still refuses. Nothing is lost by holding.

**Owner decision still needed** (Q-1 below). My recommendation is unchanged: option (a).

### SC-R5-INIT · An installed `initdb` starts unattested host programs. Carried and sharpened

**Route to:** the product owner as owner of 0.42 §B3.2 (children and workload attestation), and the D4 E24 owner.

**What r6 does.** Both clusters now have a named producer, `anchor-init` and `verify-init` (S `src/upms/gateb_b3_helper.py:48-49`). The helper requires an empty held verifier directory (`gateb_b3_workload.py:360-363`). Before `initdb` runs, the draft supervisor resolves `/bin/sh`, checks owner, mode and SHA-256 against `Workload.init_shell_sha256`, and sets `PATH` to an empty package directory (`gateb_b3_workload.py:408-425`, `gateb_b3_glue.py:235-237`). Before a scratch postmaster starts, the holder reads stopped control data, checks checksums off, 8 KiB blocks and 16 MiB segments, and refuses a shared system identifier (`gateb_b3_helper.py:609-629`, `gateb_b3_capacity.py:17-33`). Installed production stays held: `init_shell_sha256` defaults to `None`, so the shell check always refuses outside the fixture.

**What I checked.**
- **The `PATH` pin works.** Experiment E1 ran the 16.15 `initdb` from `R/.dev/env/bin` three ways. With a spy `locale` on `PATH`, the backend ran it with `-a`. With the empty directory, the shell printed `locale: not found`, PostgreSQL warned "no usable system locales were found", and the cluster had 5 collations. With no `PATH` at all, the shell's default path found the host `locale` and the cluster had 46 collations. `initdb` succeeded all three times.
- **So nothing in the suite would notice the pin missing.** My mutant G01 drops the `PATH` assignment. It survives here, and by E1 it would also survive the PostgreSQL fixture, because `initdb` still succeeds. No test looks for the warning or the collation count.
- **Only the shell file is bound, not its runtime.** On this host `/bin/sh` is `/usr/bin/dash`. It is dynamically linked against the host `/lib64/ld-linux-x86-64.so.2` and `/lib/x86_64-linux-gnu/libc.so.6`. The `initdb` environment is only `LC_ALL`, `TZ`, `TMPDIR` and `PATH` (`gateb_b3_workload.py:358`, `gateb_b3_glue.py:237`). So the shell runs on the host loader and libc. Neither is in the attested package inventory. The report's owner question 2 says "with the shell and its runtime bound" (report r6, line 135). That is not true of the code (F-R7-03).
- **The fixture fingerprint is self-made.** The test computes the expected hash from the host `/bin/sh` at test time (`tests/test_gateb_b3_glue.py:1612`). The fixture therefore proves the mechanism, not a pinned shell.
- **Descendants.** The draft still asks the owner whether containment in the attempt group is enough for descendants (`postgres --boot`, `--single`, the shell). That question stays open. r6 states it correctly.

**Owner decision needed:** yes (Q-2). Route (i) must now name three host files, not one: the shell, the host loader and the host libc. Or it must run the shell under the package's own loader and libc, or use a package-owned shell. Until the owner decides, every installed anchor and verifier start stays held. r6 keeps it held.

## Findings

### F-R7-01 · Medium · Almost no new r6 guard has a test that fails when it is removed

**Where.** The guards in the table below. The appendix gives each edit.

**Evidence.** I made 35 single-edit mutants of guards that r6 added (C01-C12, H01-H08, W01-W07, G01, A01-A05, P01, S01). Each ran on a fresh copy of S against `tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire`: 124 tests, 6 PostgreSQL cases skipped. The baseline passed. A positive control (K01, Sol's R02 edit) was killed, so the harness reaches the fresh-interpreter tests. Results: **1 killed, 34 survived.** For each survivor I read the PostgreSQL tests. I judge that only S01 would be killed there (by the hashed select-list negative in `check_oracle_refusals`). Every other new path is exercised only as a positive case. In the PostgreSQL fixture the 64 MiB WAL trigger never fires (each anchor restore paused 3 times: start, one 8 MiB slice, end; peak sampled WAL 32 MiB).

| Mutant | Guard removed (S path) | Non-PG | Would the PostgreSQL suite kill it? |
|---|---|---|---|
| C01 | duplicate field in stopped control data (`gateb_b3_capacity.py:21`) | survived | No |
| C02 | 16 MiB WAL segment in stopped control data (`:26`) | survived | No |
| C03 | system identifier range (`:31`) | survived | No |
| C04 | checksums off on scratch clusters (`:28`) | survived | No (only the source case is tested) |
| C05 | 288 MiB anchor WAL peak (`:88`) | survived | No |
| C06 | unknown entry in `pg_wal` (`:79`) | survived | No |
| C07 | redo and insert segments present after a checkpoint (`:81`) | survived | No |
| C08 | `redo <= checkpoint <= insert` ordering (`:96`) | survived | No |
| C09 | checkpoint must advance (`:105`) | **killed** | - |
| C10 | WAL trigger measured from the older redo point (`:142`) | survived | No (trigger never reached) |
| C11 | checkpoint deadline in `resume` (`:148`) | survived | No |
| C12 | split the write at the slice boundary (`gateb_b3_helper.py:403`) | survived | No |
| H01 | cancel clients before stopping postmasters (`:268`) | survived | No |
| H02 | scratch postmaster needs a clean stopped read first (`:216-217`) | survived | No |
| H03 | no stopped read while that postmaster is live (`:220`) | survived | No |
| H04 | no two clusters share a system identifier (`:626`) | survived | No |
| H05 | identifier unchanged after shutdown (`:625`) | survived | No |
| H06 | selection descriptor is the named directory (`:652`) | survived | No |
| H07 | selection descriptor on the scratch mount (`:654`) | survived | No |
| H08 | capacity readback on the source session before a dump (`:593`) | survived | No |
| W01 | `data_checksums` readback (`gateb_b3_workload.py:131`) | survived | No (the dict is filled from the return value) |
| W02 | no prepared transactions (`:137`) | survived | No |
| W03 | role, database and function overrides on scratch clusters (`:144`) | survived | No |
| W04 | full capacity override list on the source (`:142`) | survived | No |
| W05 | shell fingerprint (`:418`) | survived | No |
| W06 | empty search directory (`:423`) | survived | No |
| W07 | empty verifier directory before `initdb` (`:362`) | survived | No |
| G01 | `PATH` pin for `initdb` (`gateb_b3_glue.py:237`) | survived | No (E1: `initdb` succeeds either way) |
| A01 | one link per selection file (`archive.py:1021`) | survived | No |
| A02 | owner, device and mode of selection subdirectories (`:1006`) | survived | No |
| A03 | dump digest on the selection reader's input (`:955`) | survived | No |
| A04 | anchor restore refuses early input close (`:1231`) | survived | No |
| A05 | `open_part` uses the launcher's current descriptor (`:737`) | survived | No |
| P01 | verifier holds no user relations or large objects (`upgrade_capture.py:538`) | survived | No |
| S01 | scan list-valued plan fields such as `Output` (`upgrade_source.py:79`) | survived | Probably yes |

**The r5 list is closed.** I re-ran nine of my own r5-review edits on the r6 code (R04, R06, R07, R12, R14, R15, R16, R19, R20). All nine were killed by named tests. Sol's campaign (`R/.dev/logs/s16cb3i/final-mutants/summary.tsv`) shows all 24 R mutants killed. So F-R6-01 closes for the r5 guards. The gap is the new r6 guards. Sol's campaign has no mutant for them.

**Why this matters.** Several survivors protect real limits: the anchor WAL peak and inventory (C05-C08, C10), the checkpoint deadline (C11), the scratch checksum state (C04, W01), the SC-R5-INIT mitigations (W05, W06, G01), and the selection descriptor checks (H06, H07, A01-A03, A05).

**Repair.** Add direct negatives. Most need no PostgreSQL:
- `stopped_control`: duplicate field, wrong segment size, zero and 2^64 identifier, scratch with checksums on.
- `AnchorPace`: fake `pg_wal` trees (a FIFO, an unknown directory, missing redo segment, a 289 MiB file); fake positions out of order; a WAL trigger reached before the slice ends; an automatic checkpoint that moved redo forward; a stalled checkpoint inside `child_output`.
- `initializer_path`: wrong hash, group-writable shell, non-empty directory. In the PostgreSQL fixture, assert the "no usable system locales" warning or the 5-collation count.
- Selection: a hard link, a replaced subdirectory, a stale descriptor, a part changed after validation, an early close during an anchor restore.
- Capacity readback: a scratch cluster started with checksums on, a prepared transaction, a role setting.

Then rerun the mutant set over the whole affected suite.

### F-R7-02 · Medium · B-3 r6 is built to capacity r5. Capacity r6 asks for more, and B-3 r6 neither does it nor holds it

**Where.** B-3 r6 rule 5 ("Use capacity r5 §§4–5", draft line 80) and rule 8 ("Apply the 352-second budget through child exit", line 116). Staging manifest r6 binds capacity draft r5. Code: `stream_timeout` (S `src/upms/gateb_b3_helper.py:61-73`), `_restore_database` (`upgrade_capture.py:476-483`). Capacity r6 §4 verifier and anchor paragraphs (S `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md:179-191`) and change map row F-CAP5-03 (`:330`).

**What differs.** The settings pins are the same in capacity r5 and r6. I checked every value. But capacity r6 adds these duties:
- **Verifier.** "B-3 must size and enforce a separate deadline for each restore operation, including the COMMIT and its fsync … prove where each operation begins and ends … If the helper cannot observe or enforce the operation boundary, hold the route until it can." B-3 r6 uses one whole-child budget of 352 s. That is the shape capacity r6 says cannot supply the proof. The fixture route is not held.
- **Stage database.** Capacity r6 charges a `CREATE DATABASE` with its own deadline. B-3 r6 has none (the restore goes into the stage connection's database).
- **Anchor checkpoint session.** Capacity r6 binds the role's `pg_checkpoint` membership or superuser status. `AnchorPace` does not check it. A missing privilege comes back as a raw `psycopg` error, not a hold (F-R7-05).
- **In-flight backlog.** Capacity r6 asks to record the pause acknowledgement and unresolved backlog separately. B-3 r6 carries this to B-5b and L3, which is acceptable, but it should say so against capacity r6.

**Also inside B-3 r6.** The anchor stream budget gives 120 s to checkpoint work (`gateb_b3_helper.py:68`). At the 576 MiB ceiling there are 72 slices, each with a checkpoint allowed 30 s. The budget assumes about 1.7 s per checkpoint. A slow disk would cause a refusal at an admitted size. That is safe, but the deadline is not derived from its own inputs.

Capacity r6 itself says the B-3 code must be rebound before its obligations apply (capacity r6 §8). So the two drafts are not yet consistent.

**Repair.** Either rebind B-3 to capacity r6 and add operation boundaries for the verifier restore, or state in B-3 (and in the ratification record) that the verifier restore route and the stage database step stay held until those deadlines exist. Bind the checkpoint role check. Derive the anchor deadline from the slice count and the checkpoint bound, or use a progress deadline.

### F-R7-03 · Medium · The owner is told the shell's runtime is bound. It is not

**Where.** Report r6 owner question 2 (S report line 135: "with the shell and its runtime bound"). Code: `Workload.initializer_path` (S `src/upms/gateb_b3_workload.py:408-425`), the `initdb` environment (`:358`, `gateb_b3_glue.py:237`). Test: `tests/test_gateb_b3_glue.py:1612`.

**Evidence.** See SC-R5-INIT. The code hashes only the shell file. `ldd /bin/sh` on this host shows the host loader and host libc. The `initdb` environment has no library path. The test computes the expected hash from the host shell at run time.

**Why this matters.** The owner's choice between route (i) and route (ii) depends on how much host code route (i) admits. The text understates it.

**Repair.** Correct the report and the draft: route (i) admits the shell, the host loader and the host libc, unless the shell runs under the package's loader and libc. Put all three in the owner question, or change the design so the package supplies them. Pin the fixture hash from a recorded value, not from the host at test time.

### F-R7-04 · Low · The source statement timeout does not cover the source dumps

**Where.** B-3 r6 rule 5 ("The five-minute source statement timeout bounds an individual server statement", draft line 75). `_CLUSTER_SETTINGS["source"]` (S `src/upms/gateb_b3_workload.py:56-58`). `LaunchHelper.start_dump` (`gateb_b3_helper.py:586-594`).

**Evidence.** PostgreSQL 16.15 `pg_dump` runs `SET statement_timeout = 0` on every connection (`src/bin/pg_dump/pg_dump.c:1255` in the pinned tarball). It also clears `lock_timeout` and `idle_in_transaction_session_timeout`. The capacity readback in `start_dump` checks the supervisor's own source session, not the dump's session. So the dump's `COPY` statements have no per-statement bound. They are still bounded by the 160 s stream deadline. The memory and no-spill settings do reach the dump session, through the libpq `options` and the postmaster command line.

**Repair.** Say that the statement timeout covers the supervisor's direct source sessions only, and that the source dumps are bounded by their stream deadline.

### F-R7-05 · Low · `AnchorPace` error and thread handling

**Where.** S `src/upms/gateb_b3_capacity.py:47-56`, `:115-128`, `:136-156`.

**Findings.**
- A failure in the checkpoint thread (for example a role without checkpoint privilege, or a statement timeout) is re-raised by `resume()` as the raw `psycopg` error, not as a `Held` reason.
- `__exit__` joins the worker for up to 30 s, ignores its result, and does not stop it. The caller then closes the connection that the worker may still be using.
- `delivered` lists `pg_wal` and runs one SQL query for every write of at most 64 KiB. At 576 MiB that is about 9,200 round trips. This counts against the anchor deadline in F-R7-02.
- `stopped_control` raises `UnicodeDecodeError` for non-ASCII control output instead of `b3_postgres_stopped_state_unproved`.

**Repair.** Wrap worker errors in a closed `Held` reason. In `__exit__`, cancel the checkpoint (`conn.cancel()`) and join before the connection closes. Sample on a byte interval (for example every 1 MiB) rather than every write. Map decode errors to the stopped-state refusal.

### F-R7-06 · Low · Some selection parts are still reopened without a digest

**Where.** `Validated.keys` (S `src/upms/archive.py:741-743`), `check_test_restore` payloads (`:1262-1263` hash, then `:1285` reopen for decryption), `log/log.bin` (`:1318`, and `upgrade_source.py:464-465`).

**Evidence.** r6 closes most of F-R6-11. The selection directory is now held by descriptor. Every part opens relative to it, with no symlinks and one link. The two dumps are hashed on the very descriptor that feeds the child (`_PartStream`). But the keys part, the log and the payloads are checked once in `_validate` and later reopened without a new digest. The payload is hashed on one open and decrypted on a second open. A same-UID process could swap a file between these opens. The B-0d exclusions make that unlikely. The keys part is age-encrypted to a public recipient, so a swap is not excluded by decryption alone. I still see no wrong-result path, because the capture compares the anchor rows and the log prefix with the live source.

**Repair.** Read each such part once, hash the bytes, and use those bytes. Or compare each reopen with the digest in the signed manifest.

### F-R7-07 · Low · The verifier emptiness check is partial

**Where.** S `src/upms/upgrade_capture.py:538-544`.

**Evidence.** The new check refuses relations outside the system schemas and large objects, in the connected database only. It does not look at roles, other databases, functions, types or extensions. Capacity r6 asks for "a bound empty inventory". On the helper path this is mitigated: the verifier postmaster can start only after this helper ran `verify-init` into an empty directory and read clean stopped control data. P01 removes the check and survives.

**Repair.** Bind the empty inventory explicitly (for example a schema-only digest of the freshly initialized cluster), or widen the check. Add the negative from F-R7-01.

### F-R7-08 · Low · One staging manifest row does not match the commit

**Where.** Staging manifest r6 binds `workplans/README.md` as `035833a2…`. In S (commit `7ded8ac`) it is `08c5beb3de6ad9b70e51c4907ac72e8421e1949795b76b08294029ef2db1b90b`. All other rows match. The integrating commit most likely edited the README after the manifest was written. Record that, or rebind the row.

## Attack points the coordinator asked about

**Do the F-R6 findings close in the code?** Yes, all twelve, with the residuals noted. See the closure table.

**Capacity pins.**
- *Values.* Every pin in `COMMON_CAPACITY_SETTINGS` and `_CLUSTER_SETTINGS` (S `gateb_b3_workload.py:41-63`) matches capacity r6 §4 and §5. Capacity r5 and r6 have the same pins. Verifier: `wal_level=minimal`, `wal_skip_threshold=0`, `max_wal_senders=0`, `max_wal_size=4GB`, `checkpoint_timeout=1d`, `wal_recycle=off`. Source: `replica`, `4GB`, `1d`, recycling off. Anchor: `replica`, `128MB`, `5min`, recycling on. All three: `wal_log_hints=off`, 640 locks per transaction, no prepared transactions, one autovacuum worker slot, eight connections, and the rest of the table.
- *Effective.* The pins go on the postmaster command line, which outranks the configuration files. `check_capacity_settings` reads `current_setting` for every pin, plus `data_checksums`, block size, segment size, `listen_addresses`, socket permissions and `archive_command` (shown as `(disabled)`). It refuses on any difference. It refuses recovery, slots and prepared transactions. It refuses role, database and function overrides of every pinned name. It runs on every `LaunchHelper.connect` and `require_session`, and before each source dump (`gateb_b3_helper.py:564-583`, `:593`). The suite's negative is `test_verifier_refuses_wrong_startup_pin_before_load`. Other negatives are missing (F-R7-01).
- *No-spill rule.* Not weakened. The source keeps `temp_file_limit=0` on the command line, in the session options, in the readback and in the override check. The anchor and verifier move from no limit at all (r5) to 640 MB. That is tighter. The ordered reads still refuse sort plans on every cluster.

**SC-R5-INIT handling.** Sound as a hold. It overclaims in one place (F-R7-03). The `PATH` pin works (E1) but is untested (G01).

**New safety and containment checks.**
- *Key-free intake.* The helper still refuses any descriptor in a request (`test_channel_refuses_request_descriptors`). The only new descriptor flows from helper to holder (the selection directory). The environment check is now a closed allow-list of names, checked in both the current and the original exec environment. Values are not checked. That is acceptable for the fixture. An installed unit will need its own list.
- *Peer checks.* Every anchor session on the archive path now goes through `launcher.connect(launcher.anchor)`: migration, the checkpoint session and the cut inspection. The structural test asserts this (`anchor_calls`, `raw_calls`).
- *Lock ownership.* The checkpoint thread uses only its own psycopg connection and the scratch pin. It never calls the helper, whose calls are tied to the owner thread. Initializers run without holder write-phase locks. That matches r5 rule 8 (children hold no lock tokens and are covered by the populated parent).
- *Stranded children.* Fixed. A failed birth reply raises `EOFError`. Any exception now ends service. On channel loss with a live holder the helper cancels clients first, then sends fast shutdown to postmasters, then watches the parent. Holder death still skips the stop. Tests cover a reply timeout, a non-`Held` exception, a lost channel and a post-birth refusal. The client-first order is untested (H01).
- *Deadlines.* Per-operation budgets exist and run through child exit. Their sizing is open (F-R7-02, F-R7-05).
- *Archive opener limits.* Unchanged as mechanisms. They now write through the selection descriptor, with exclusive creation, no symlinks, one link, mode 0600 files and 0700 directories. A duplicate member refuses as `layout`.

**R13 r3.** It binds B-3 r6 by its exact hash (`d5b1921f…`), r2 and the r5 review. It keeps the option (a) row held until an owner record is bound. It says the inventory checks only type, identity, owner, device and mode of `anchor-data` and `archive-selection`, and applies the sidecar checks to `anchor-socket`. That matches `_classify`, `_lookup` and `_check_postgres_scratch`. It gives the content and residue charges to the capacity amendment. It changes nothing outside the option (a) rows.

## Closure of prior items

### The r5 review (`…B3_Glue_R5_and_R13_Sidecar_R2_Claude_Review_2026-12-20.md`)

| Item | State | Evidence |
|---|---|---|
| SC-R4-1 | **Held for the owner** | Option (a) rows now refuse in the installed inventory. |
| SC-R5-INIT | **Held; sharpened** | Both producers named. The shell's runtime is not bound (F-R7-03). The `PATH` pin is untested (G01). |
| F-R6-01 untested r5 guards | **Closed for the r5 list; reopened for r6 guards** | Sol 24/24, my 9/9 re-runs and K01 killed. New guards: F-R7-01. |
| F-R6-02 option (a) names live | **Closed** | `gateb_recovery.py:136-148`; test kills R16 and the binding cases. |
| F-R6-03 environment guard | **Closed** | Closed allow-list (`gateb_b3_helper.py:83-87`, `:711`). The fresh-interpreter fixture passes from my unmodified shell, which holds `SSH_AUTH_SOCK` and four other credential-like names. |
| F-R6-04 stranded postmaster | **Closed** | `:262-275`, `:347-352`. Four tests. |
| F-R6-05 verifier producer | **Closed for the fixture** | `verify-init`; installed held. |
| F-R6-06 unchecked anchor sessions | **Closed** | `archive.py:1204-1209`, `:1249-1250`; structural test widened. |
| F-R6-07 select-list subplans | **Closed** | `VERBOSE` and list scan; real PostgreSQL negative. |
| F-R6-08 plan bounds memory, not time | **Partly closed** | Five-minute statement timeout on supervisor sessions; not on dumps (F-R7-04). Full window carried to B-5b. |
| F-R6-09 descriptor identities | **Closed for the fixture** | Identity assertions in the PostgreSQL witness; passed in both suite runs. Native post-exec set carried. |
| F-R6-10 discovery hides the B-0d refusal | **Closed** | `backup.py:1685-1687`. |
| F-R6-11 deadlines and selection paths | **Mostly closed** | Descriptor-held directory, digest on dump input, per-operation budgets. Residuals F-R7-02, F-R7-06. |
| F-R6-12 R13 nits | **Closed** | R13 r3. |

### Capacity obligations

| Item | State | Evidence |
|---|---|---|
| F-CAP3-02 WAL settings | **Closed in the fixture** | Pinned, read back and refused on mismatch on all three clusters. |
| F-CAP3-03 lock table | **Closed in the fixture** | Pins plus the 8-session, 5,248-tag lock fixture on both scratch roles (`tests/test_gateb_b3_capacity.py`), passed in both suite runs. Full-size simultaneous peaks carried. |
| F-CAP5-01 stopped page ceiling | **Carried** | No code; B-5b owes the stopped walk. |
| F-CAP5-02 paced anchor | **Built; partly tested** | `AnchorPace`; positive fixture only (F-R7-01). In-flight backlog carried. |
| F-CAP5-03 verifier commit sync | **Not met against capacity r6** | Whole-child 352 s budget (F-R7-02). |

## What the next revision must do

1. Add the negatives in F-R7-01 and rerun the mutant set over the whole affected suite.
2. Rebind to capacity r6, or hold the verifier restore and stage database steps explicitly (F-R7-02).
3. Correct the route (i) wording and the fixture hash source (F-R7-03).
4. Small repairs: F-R7-04 to F-R7-08.

## Questions for the product owner

**Q-1 · SC-R4-1. May the comparison database and the unpacked archive live in verification scratch?**
- (a) Yes. The helper creates and runs them there, under the same locks as the verifier. The capacity amendment counts all three at once.
- (b) No. Redesign how the capture proves that the starting data matches the archive.

*My recommendation: (a).* It keeps the independent check that the capture rests on. If you choose (a), ratify B-3 r6 and R13 r3 with it, and bind the hash of your decision record into the inventory constant.

**Q-2 · SC-R5-INIT. How may an empty database cluster be created for the comparison database and the verifier?** The PostgreSQL setup program starts the system shell. That shell also loads the system's program loader and C library. Our package does not vouch for any of the three.
- (i) Allow it, pin all three host files by fingerprint, hide `locale`, and accept that the setup program's helper processes are contained in the job's group instead of being inspected one by one.
- (i′) As (i), but make the shell run on the package's own loader and C library, so only the shell file comes from the host.
- (ii) Build two empty clusters ahead of time by a separate, checked process, and copy them in.

*My recommendation: (i′) if the package owner can supply it cheaply; otherwise (i).* Both add no new component. The extra programs are contained and get no keys. (ii) needs a new producer, a copy step and two distinct templates. Until you decide, the installed path stays held.

**Q-3 · Which capacity draft governs the B-3 deadlines?** Capacity r6 asks for a deadline per restore operation, including the final commit, and says to hold the route if that cannot be enforced. B-3 r6 uses one deadline for the whole restore. *My recommendation:* capacity r6 governs. Ratify B-3 r6 only with a line that keeps the verifier restore route held until B-3 meets it.

## Evidence

**Executed by me.**
1. A blob comparison of all 2,005 tracked files of `7ded8ac` with S. All match.
2. SHA-256 of every row of staging manifest r6 (relative to S for repository files and R for `.dev` files). All match except `workplans/README.md` (F-R7-08). The three input hashes of R13 r3 match.
3. A full read of the diff `a5f572a..7ded8ac` for all nine source files and the four test files, and of `gateb_b3_capacity.py` and the changed parts of `gateb_b3_helper.py` in full. Reads of `verify_prepared`, `_lookup`, `_classify`, `migrate_connection` and the capacity r6 settings and anchor/verifier sections. A diff of the capacity r5 and r6 pins.
4. Reads of the pinned PostgreSQL 16.15 source: `pg_dump.c` (`:1255-1259`) and `collationcmds.c` (`locale -a`, the "no usable system locales" warning).
5. `nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire` on a copy of S: 124 run, OK, 6 skipped (PostgreSQL). `tests.test_gateb_b3_glue` from my unmodified shell: OK, 3 skipped.
6. 35 new single-edit mutants, one positive control (K01) and nine re-made r5 mutants.
7. Experiment E1: three `initdb` runs with a spy `PATH`, an empty `PATH` and no `PATH`, plus a collation count in single-user mode. `ldd /bin/sh`.

**Reused, not rerun.**
- The integrating session's run on S: `R/.dev/logs/b3r6-snap-suite.log` (521 run, OK, 4 skipped, zero real-host probes; `.DONE` says exit 0). It includes the PostgreSQL witness with 24 birth slots, checksum readback `{'source': 'on', 'anchor': 'off', 'verify': 'off'}`, 3 pauses per anchor restore at 32 MiB sampled WAL, both lock fixtures and the 14,049,280-byte ordered digest.
- Sol's logs under `R/.dev/logs/s16cb3i`, checked by hash: `postgres-final.log` (315 run, OK), `entry-recovery-final.log` (72 run, OK), `final-mutants/summary.tsv`.

**Missing.**
- Any PostgreSQL run of my own. The sandbox cannot create Unix sockets. My "would the PostgreSQL suite kill it" column is a judgement from reading the tests.
- An installed E24 path, real cgroup and cross-UID behaviour, the native birth library, the owner tool, and anything at the admitted size.

## Bound inputs

| File (relative to S unless marked R) | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r6_2026-12-20.md` | `d5b1921fb0b7c82ca0ac90e5cda2cc2cf8912005a8bf21ece698f04947f7cca8` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r6_2026-12-20.md` | `0245bb0ff81a1e6e87900405b1bbb41806f36497d5e5cc38f638129b3b2d697c` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r6_2026-12-20.md` | `788d09097b75c5d072cf817ab8bea3629c0264f762a9afe13d0a52d2a5175b12` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r3_2026-12-20.md` | `1bbe4b0a8dea7ce56534d85f99971e1ec58bf95624ee19b3c9da691456cb1744` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R5_and_R13_Sidecar_R2_Claude_Review_2026-12-20.md` | `37a8b95d3067b565c8c225933862d6746973427afc194bf570ed7c7e94e5205f` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r5_2026-12-20.md` | `101f33233efd4b0f6480525c6978d0c7c4f7dd85c9ccaeeeebf16fa4148bdd05` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `workplans/README.md` | `08c5beb3de6ad9b70e51c4907ac72e8421e1949795b76b08294029ef2db1b90b` |
| `src/upms/gateb_b3_capacity.py` | `fcfdc995b5e94f5676e3e9719a10436e1fd7135894d047bfc928fccbdcf20e69` |
| `src/upms/gateb_b3_helper.py` | `c1715130f28ae5ea2294fad9de3c862625d4ae7106a7b31c79da9a4b01f0462c` |
| `src/upms/gateb_b3_workload.py` | `7f095f859efc47383966931fefe41f2ad7dc7e2643882950d6264e781b0ac2c5` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/archive.py` | `621cf7b6ee88369bc76abca05065b31c825a46d5ab8a2a829dd33776a26d34cb` |
| `src/upms/backup.py` | `732b72bd27c83e324a8eaef3d5c3319e7dfdb077ff2630d3e0db3621b4e95831` |
| `src/upms/gateb_recovery.py` | `88b2b615aa64799496978106149d8f58ab77cab610a7d626761eb866e888d62d` |
| `src/upms/upgrade_capture.py` | `b585bab904840fd2dd9b1f959118a9da13b82eb73436efa3f3356a08cf8e60b7` |
| `src/upms/upgrade_source.py` | `d7292a8082f6aa96d6a0424c4fa923ae5274096336230c3534894a82207ea80d` |
| `tests/test_gateb_b3_glue.py` | `9c304562514266204fffb706b9ebfe52be052b590f6cb586c8ff2ab02f2bd5f3` |
| `tests/test_gateb_b3_capacity.py` | `d6f1c5b7d8dda5ad478f30e6e3505460e05fc1b23c39d8a6684dc98ae7336b5c` |
| R: `.dev/logs/b3r6-snap-suite.log` | `f766947e24e38dbde86c2f1572db2aacb47ad74a4e4cf4729ad2371fa0999b18` |
| R: `.dev/logs/s16cb3i/postgres-final.log` | `fb880455029f193870ab7b62a2e8016ba9b7fe03b7c6e4c4cd03945df7d15e74` |
| R: `.dev/logs/s16cb3i/final-mutants/summary.tsv` | `7bc475cfb621efebaed261d25b18055bcc877ad8697403cbd626685c528ed2f6` |
| R: `.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |

## Required disclosures

**1. Material findings.** SC-R4-1 (carried, held for the owner), SC-R5-INIT (carried and sharpened), and F-R7-01 to F-R7-08. I launched no agents. The tools I ran produced the evidence above. There are no scientific findings: the subject is launch, custody, exclusion, capacity and comparison machinery. The v5 oracle is unchanged in meaning, so the capture still proves exact equality.

**2. Realized results and gate evidence.** I ran and reviewed engineering fixture results: the non-PostgreSQL test runs, 45 mutant runs and experiment E1. I read the integrating session's suite log and Sol's logs. This review informs an owner ratification decision. I prepared no gate evidence and recorded no acceptance.

Null envelope:
- **Examined:**
  - capacity pins, readback, refusal and override checks against capacity r5 and r6;
  - the source no-spill settings;
  - `AnchorPace` pacing, sampling, checkpoint and deadline logic;
  - stopped control readback and identifier checks;
  - the two initializer routes, the shell check and the `PATH` pin (E1);
  - helper channel loss, reply failure and stop order;
  - the environment allow-list and the fresh-interpreter fixture;
  - descriptor-relative selection, part digests and the archive opener;
  - the option (a) inventory gate and R13 r3 against code;
  - per-operation stream deadlines;
  - hash bindings.
- **Not examined:**
  - any PostgreSQL run of my own;
  - real cgroup, procfs or cross-UID behaviour;
  - the native birth library;
  - the owner tool;
  - capture or restore at the admitted size;
  - the capacity amendment r6 beyond its pins and its B-3 duties.

The materiality basis is a change to launch authority, key inheritance, exclusion, descendant accounting, a protected sink, a capacity bound or the capture oracle, under 0.42 §B3, the E24 decision, C2 F-launch, the B-0d r4 ratification and the proposed capacity amendment.

**3. Variants.** I evaluated 45 single-edit mutant variants and one unmutated baseline, plus experiment E1 (four `initdb` runs: spy, empty and no `PATH`, and a repeat of the no-`PATH` run because my first try deleted its directory before the collation count).
- **Count and kind.** 35 new-guard mutants (C01-C12, H01-H08, W01-W07, G01, A01-A05, P01, S01), one positive control (K01, Sol's R02 edit), and nine re-made r5 mutants (R04, R06, R07, R12, R14, R15, R16, R19, R20).
- **Selection.** I chose the 35 edits from reading the r6 diff, before any run, one per new guard I judged material. After seeing 34 survivors I added K01 to check that the harness reaches the fresh-interpreter tests, and the nine r5 re-runs to check F-R6-01 for the old list. R20's text anchor matched three sites; I narrowed it to the `_task_refs` site, which is the one my r5 edit named.
- **Criterion.** Whether the existing suite fails.
- **Environment.** No environment names were removed for these runs. The suite now controls its own exec environment.
- **Scope.** No held-out data. No selection among variants. Sol's mutants were reused from his log, not rerun.

## Appendix: mutant edits and experiment

Each mutant replaces exactly one unique text span in a fresh copy of S. All paths are under `src/upms/`. Each ran with `PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue tests.test_gateb_b3_capacity tests.test_gateb_b0d tests.test_upgrade_image.ImageWire`, four at a time.

`gateb_b3_capacity.py`:
- C01: `if not separator or name in fields:` becomes `if not separator:`.
- C02: delete the line `or fields.get("Bytes per WAL segment") != str(16 * MIB)` (the condition closes after the block-size test).
- C03: `or not 0 < int(identifier) < 1 << 64:` becomes `:`.
- C04: `("1" if purpose == "source" else "0")` becomes `("1" if purpose == "source" else fields.get("Data page checksum version"))`.
- C05: `if self.peak > 288 * MIB:` becomes `if False:`.
- C06: `elif name not in {"archive_status", "summaries"} or not stat.S_ISDIR(info.st_mode):` becomes `elif False:`.
- C07: `if not set(required) <= segments:` becomes `if False:`.
- C08: `if not 0 < redo <= checkpoint <= inserted:` becomes `if False:`.
- C09: `if after <= before:` becomes `if False:`.
- C10: `inserted - min(self.redo, redo) < self.trigger` becomes `inserted - redo < self.trigger`.
- C11: `if time.monotonic() > self.deadline:` becomes `if False:`.

`gateb_b3_helper.py`:
- C12: `pending if pace is None else pending[:pace.remaining]` becomes `pending`.
- H01: `sorted(self.children, key=_POSTMASTERS.__contains__)` becomes the same with `reverse=True`.
- H02: in `launch`, delete `or control not in self.children or self.status(control) != 0`.
- H03: in `launch`, the `-clean-` test `if role in self.children and self.status(role) is None:` becomes `if False:`.
- H04: in `read_stopped`, delete `or any(other != role and value == identifier for other, value in self.stopped_ids.items())`.
- H05: `if ((after and self.stopped_ids.get(role) != identifier)` becomes `if ((False)`.
- H06: `if (not os.path.samestat(opened, entry) or opened.st_mode` becomes `if (opened.st_mode`.
- H07: in `prepare_selection`, delete `or scratch.fixture.mount_id(fd) != scratch.fixture.mount_id(scratch.fd)`.
- H08: in `start_dump`, `check_capacity_settings(self._source_session, role)` becomes `pass`.
- K01 (control): `if not (names | os.environ.keys()) <= _PUBLIC_ENV:` becomes `if not os.environ.keys() <= _PUBLIC_ENV:`.

`gateb_b3_workload.py`:
- W01: in `check_capacity_settings`, the `data_checksums` `_check_settings` line becomes `pass`.
- W02: `OR EXISTS (SELECT FROM pg_catalog.pg_prepared_xacts)` becomes `OR false`.
- W03: the scratch `_check_overrides(conn, capacity_settings(purpose), "b3_postgres_catalog_settings_present")` becomes `pass`.
- W04: `admit_source_catalog(conn, capacity=True)` becomes `capacity=False`.
- W05: `or file_digest(stream, "sha256").hexdigest() != self.init_shell_sha256` becomes `or False`.
- W06: in `initializer_path`, `if os.listdir(directory):` becomes `if False:`.
- W07: in `_require_empty_verification_data`, `if os.listdir(self.verification_data.fd):` becomes `if False:`.

`gateb_b3_glue.py`:
- G01: `args = argv, (*env, f"PATH={workload.initializer_path()}")` becomes `args = argv, env`.

`archive.py`:
- A01: `if (info.st_mode != stat.S_IFREG | 0o600 or info.st_nlink != 1` becomes `if (info.st_mode != stat.S_IFREG | 0o600`.
- A02: in `_selection_parent`, the `(st_dev, st_uid, mode) != (root dev, root uid, 0o700)` test becomes `if False:`.
- A03: in `_copy_column`, delete `checked.require_digest()`.
- A04: in `_test_restore`, `if child.input_closed_early:` becomes `if False:`.
- A05: in `open_part`, `if self._selection_launcher.selection_fd != self._selection_fd:` becomes `if False:`.

`upgrade_capture.py`:
- P01: `if launcher is not None and stage.execute(` becomes `if False and stage.execute(`.

`upgrade_source.py`:
- S01: `for expression in (value if isinstance(value, list) else (value,))` becomes `for expression in (value,)`.

Re-made r5 mutants (same edits as the r5 review appendix, on the r6 code):
- R04 `gateb_b3_glue.py`: `key_absent=lambda: key_absent() and admitted()` becomes `key_absent=admitted`.
- R06 `gateb_b3_helper.py`: in `launch`, `if operation in self.children:` before the stop or cancel becomes `if False:`.
- R07: `process.input_closed_early = True` becomes `pass`.
- R12 `archive.py`: delete `or scratch_conninfo != launcher.anchor.conninfo()`.
- R14 `gateb_b3_helper.py`: delete `self.require_healthy()` before `yield` in `write_phase`.
- R15 `gateb_b3_workload.py`: `if self._hba_identity is not None:` becomes `if False:`.
- R16 `gateb_recovery.py`: delete `and stat.S_IMODE(info.st_mode) == 0o700`.
- R19 `gateb_b3_glue.py`: `if (in_scope or self.service_uid in after_uids) and` becomes `if in_scope and`.
- R20: in `_task_refs`, `except (FileNotFoundError, ProcessLookupError) as error:` becomes `except FileNotFoundError as error:`.

Results: killed C09, K01, R04, R06, R07, R12, R14, R15, R16, R19, R20. All other new-guard mutants survived (table in F-R7-01).

**E1.** `initdb` is `R/.dev/env/bin/initdb` (PostgreSQL 16.15). Each run: `nice -n 19 env -i LC_ALL=C TZ=UTC TMPDIR=<dir> [PATH=<dir>] initdb -D <data> -U fixture --no-locale --encoding=UTF8 --auth=peer`. The spy directory holds an executable `locale` that appends its arguments to a marker file and prints `C`. Then `postgres --single -D <data> postgres` with `SELECT count(*) FROM pg_collation`.
- Spy `PATH`: exit 0, marker `called -a`, warning "no usable system locales were found" (the spy printed only `C`), 5 collations.
- Empty `PATH`: exit 0, `sh: 1: locale: not found`, the same warning, 5 collations.
- No `PATH`: exit 0, no warning, 46 collations.
