# UPMS Gate B: review of the B-3 glue amendment r5 and the R13 socket-sidecar amendment draft r2

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Reviewer** Claude (Anthropic), Opus 5.5. Cross-family review. The author is GPT-6.2 Sol (Codex). I wrote none of the subject. · **Mode** Independent D4 review under the software-design Independent Review contract.

R is the repository root. S is `R/.dev/wip/i16c/snap-b3r5`, an export of commit `8e8294e` on branch `upms-increment-16c-merged`. I compared all 1,986 tracked files of `8e8294e` with S using `git hash-object`. All match. (One file, `src/upms/_hostcheck_tool.py`, is a symlink in Git; the S copy is the same symlink.) I changed nothing in S and made no git writes. My only written file in R is this review. Test copies, mutant copies and the experiment script were under `$TMPDIR` only and are not kept. The appendix lists every edit so the work can be rebuilt.

## Verdicts

| Part | Verdict |
|---|---|
| B-3 glue r5 (amendment draft r5, staging manifest r5, report r5, code diff `8e494f5..8e8294e`) | **PASS with repairs.** r5 closes the structure the r4 review asked for. The operation list is now complete for the fixture. Refusals come back over the channel and stop and drain stay available. A fork after intake can no longer start a helper. The holder takes its own locks for its write phases. The source reads are sort-free and keep exact results. I found no wrong-result defect in the cursor rewrites, the v5 oracle or the pipe-close change. What is left is mostly test debt: 19 of my 24 single-edit mutants of new r5 guards survive the non-PostgreSQL suite (F-R6-01). Two design points also need repair: the held option (a) names are already accepted by the installed recovery inventory (F-R6-02), and the environment guard makes the suite fail in an ordinary developer shell (F-R6-03). |
| R13 socket-sidecar amendment draft r2 | **PASS.** Both r3-review edits are present. The contradiction is gone. Creation is assigned to B-3 rule 4 and the helper. Two small text nits (F-R6-12) can be carried. The held option (a) rows bind only if the owner chooses (a). |

**Readiness for owner ratification.** B-3 r5 plus R13 r2 is ready for owner ratification **only together with the owner's SC-R4-1 decision**, and only if that decision is option (a). The ratification should also record SC-R5-INIT as an open hold on any installed anchor or verifier start, and carry F-R6-01 to F-R6-11 to r6, as the B-0d r4 ratification carried F-R4-05. If the owner chooses option (b), r5 is not ready: r6 must first remove the held anchor and selection code, including its live acceptance in `gateb_recovery.py`.

**Counts.** One SERIOUS CHALLENGE raised by the author, SC-R5-INIT, which I confirm and widen. SC-R4-1 is carried, still waiting for the owner. New findings: 0 High, 3 Medium, 9 Low (F-R6-01 to F-R6-12).

## SERIOUS CHALLENGES

### SC-R4-1 · Anchor cluster and selection workdir. Carried, held for the owner

**Route to:** the product owner, as owner of 0.42 §B3 and of the E24 key-free launch decision.

r5 builds option (a) as a held proposal, as the brief required. The helper now creates `anchor-data`, `anchor-socket` and `archive-selection` by exclusive `mkdir` under the verification scratch pin. It starts `initdb`, the anchor postmaster, the two data-only anchor restores, the anchor catalog dump and parser, and the two selection `pg_restore -f -` readers. The legacy program sites `archive.py` `_copy_column` (S `src/upms/archive.py:929-934`), `validate` (`:986-988`) and `test_restore` (`:1109-1110`, `:1124-1126`) now call `upgrade.require_legacy_programs()` first. The installed reader still refuses (`upgrade_capture.installed_reader`). Nothing is lost by holding: the option (a) code has no installed caller. One exception is F-R6-02.

**Owner decision still needed** (Q-1 below).

### SC-R5-INIT · An installed `initdb` starts unattested host programs. Confirmed and widened

**Route to:** the product owner as owner of 0.42 §B3.2 (children and workload attestation), and the D4 E24 owner.

**What r5 says.** `initdb` uses `popen`, so a shell and the bootstrap backend are descendants. The package inventory attests only PostgreSQL programs, the loader and files. r5 proposes two routes: an attested init closure, or an independently initialized empty cluster with checked provenance, distinct identity and an approved transfer.

**What I checked** in the pinned source (`R/.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2`):
- `src/bin/initdb/initdb.c:744` runs `popen` for the bootstrap and the post-bootstrap backends. `:1230` also runs `system()` for each trial `postgres --check` start. Both go through the host `/bin/sh`.
- `setup_collation` (`initdb.c:1744-1754`) always runs `SELECT pg_import_system_collations('pg_catalog')`. That backend function calls `OpenPipeStream("locale -a", "r")` (`src/backend/commands/collationcmds.c:832`). This is a second shell and the host `locale` program.
- The child environment is only `LC_ALL=C`, `TZ=UTC` and `TMPDIR` (S `src/upms/gateb_b3_workload.py:309`). With no `PATH`, the shell uses its built-in default path. So `locale` resolves to a host binary outside the package. `--no-locale` does not prevent this.

**Is the inventory complete?** No. The birth witness sees only the top-level `initdb` at birth. The descendants (several `/bin/sh`, `postgres --check`, `postgres --boot`, `postgres --single`, `locale`) are born later. They are contained in the attempt group, and they come from a key-free lineage, so I see no key exposure. But two of them, `/bin/sh` and `locale`, are not in the attested inventory, and no descendant has a first-access witness.

**Are the proposed conditions sound?** Yes, with three additions.
1. **The verifier has the same need.** `verify_prepared` requires the verification destination to hold an initialized empty cluster (`upgrade_capture.py:534-540`). No B-3 operation and no Gate B text names who creates it. The fixture runs `initdb` for the verifier directly, outside the helper (`tests/test_gateb_b3_glue.py:1341-1346`). SC-R5-INIT must cover the verifier too (F-R6-05).
2. **Attested closure route.** It must name `/bin/sh` and `locale`, or make `locale` unreachable. One way: set `PATH` to an empty, package-owned directory so `locale -a` fails. PostgreSQL then only warns that no system locales were found, which the C-collation clusters do not need. `/bin/sh` must then be pinned by hash in the workload inventory, as the package loader already is. The owner must also say whether containment in the attempt group is enough witness for descendants, or whether each descendant needs a first-access witness. The current backend cannot pause a descendant at birth.
3. **Template route.** `verify_prepared` refuses when the verifier and anchor system identifiers are equal (`upgrade_capture.py:538`). So one template copied to both always refuses. The route needs two separately initialized templates, or one fresh production per role. The copy into `scratch:verify` is an allocation write. It needs a named §B3.2 writer.

**Owner decision needed:** yes (Q-2). Until then, any installed anchor or verifier start must stay held. r5 keeps it held.

## Findings

### F-R6-01 · Medium · Most new r5 guards have no test that fails when they are removed

**Where.** The guards listed in the table. My appendix gives each edit.

**Evidence.** I made 24 single-edit mutants of r5 guards (R01 to R24), each on a fresh copy of S. I ran each against `tests.test_gateb_b3_glue tests.test_gateb_b0d`: 96 tests, 3 PostgreSQL cases skipped. The baseline passed. For R17 I ran `tests.test_upgrade_image.ImageWire` (9 tests, no PostgreSQL).

| Mutant | Guard removed (S path) | Non-PG result | Would the PostgreSQL suite kill it? |
|---|---|---|---|
| R01 | intake latch in `start_public_helper` (`gateb_b3_helper.py:587`) | killed | - |
| R02 | original exec environment in the name check (`:594`) | **survived** | No test sets an original-environment name |
| R03 | close through the hard limit, not the soft limit (`:569`) | killed | - |
| R04 | latch in `DraftSupervisor.launch` `key_absent` (`gateb_b3_glue.py:152`) | **survived** | No |
| R05 | signal-file refusal before provisioning (`gateb_b3_helper.py:199`) | killed | - |
| R06 | stop of a child born before a post-launch refusal (`:228-229`) | **survived** | No test forces a post-birth refusal |
| R07 | `input_closed_early` set on `BrokenPipeError` (`:353`) | **survived** | No early-close case |
| R08 | verification restore refuses early input close (`upgrade_capture.py:485`) | **survived** | No early-close case |
| R09 | decompressed-byte limit (`archive.py:971`) | survived | Probably: `ImageCaptureCase.test_archive_opener_limits_expanded_bytes_and_members` |
| R10 | member-count limit (`archive.py:1029`) | survived | Probably: same test |
| R11 | launcher path requires both limits (`archive.py:991`) | **survived** | No |
| R12 | `test_restore` binds the anchor conninfo (`archive.py:1104`) | **survived** | No |
| R13 | `capture_prepared` binds the selection to this launcher (`upgrade_capture.py:332`) | **survived** | No |
| R14 | health check inside `write_phase` (`gateb_b3_helper.py:551`) | **survived** | No |
| R15 | `pg_hba.conf` recheck on each socket check (`gateb_b3_workload.py:194`) | **survived** | No tamper case |
| R16 | mode 0700 for `anchor-data` and `archive-selection` in the inventory (`gateb_recovery.py:292`) | **survived** | No |
| R17 | image opener plaintext ceiling (`upgrade_image.py:250`) | killed | - |
| R18 | stop only postmasters, cancel only clients (my own edit of H06) | killed | - |
| R19 | hold when a task gains the service UID inside one observation (`gateb_b3_glue.py:373`) | **survived** | No (the cross-scan case is tested) |
| R20 | ESRCH inside `_task_refs` (`gateb_b3_glue.py:375`) | **survived** | No (the test raises ESRCH before the `try`, so `_scan` catches it) |
| R21 | plan check refuses unknown nodes such as Sort and Hash (`upgrade_source.py:76`) | **survived** | No |
| R22 | ordered read must start with an index scan (`upgrade_source.py:82`) | **survived** | No |
| R23 | a table with no usable key refuses (`upgrade_source.py:143`) | **survived** | No |
| R24 | `postmaster.pid` refusal before a postmaster start (`gateb_b3_workload.py:322`) | **survived** | No |

Sol's 26 mutants (`R/.dev/logs/s16cb3h/final-mutants/mutation-summary.tsv`) cover only the r4 and r3 review lists. Each ran only its named test. I re-made three of them with different edits (O1 thread count, O2 port count, O3 reply FIFO type). All three were killed. So that report is credible for its own list. But it does not cover the guards r5 added.

The most important gap is the oracle's plan check. The large-table test (`WorkloadFixture`, 14,049,280 bytes) is a positive case only. No test shows that a Sort or Hash plan refuses, that an unsupported key refuses, that a keyless table refuses, or that a non-C collation refuses. My synthetic experiment E3 shows the plan walker's logic is right (appendix). But nothing in the suite would notice if it were removed.

**Repair.** Add direct negatives for R02, R04, R06 to R08, R11 to R16 and R19 to R24. Most are small fake-endpoint or socketpair tests like the existing `HelperDeath` cases. For the plan check, add PostgreSQL cases: a table with no unique key, a key on a nullable column, a key with an expression, a non-C database collation, and a query that forces a Sort. Run the mutant set over the whole affected suite, not only the named test.

### F-R6-02 · Medium · The held option (a) names are already live in the installed recovery inventory

**Where.** S `src/upms/gateb_recovery.py:140-142` and `:291-294`. `src/upms/gateb_b3_workload.py:24-26` (`SOCKET_DIRECTORIES` now includes `anchor-socket`).

**Failure scenario.** Before r5, a directory named `anchor-data`, `archive-selection` or `anchor-socket` at the `scratch:verify` root was unclassifiable, so the inventory held. With r5 it passes, today, with no owner decision. `anchor-data` and `archive-selection` are checked only for type, owner, device and mode 0700. Their contents are not looked at. `archive-selection` holds decrypted archive parts, including the plaintext `db/canonical.dump`. This is the inventory code that the owner tool and disposition use. So a held proposal already weakens an installed hold. If the owner chooses option (b), this has to be reverted.

**Repair.** Either keep these names unclassifiable until the owner's (a) decision is bound (for example behind one named constant set by the ratification), or state in the ratification request that ratifying R13 r2 activates these rows. Add a test that each name holds at any other root, and that each is accepted at `scratch:verify` only in the state that the owner approved.

### F-R6-03 · Medium · The environment guard is name-only, and the tests depend on the caller's shell

**Where.** S `src/upms/gateb_b3_helper.py:63-66` (`_PRIVATE_ENV`), `:591-595`. Tests `HelperDeath.*` and `WorkloadFixture.test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt`.

**Evidence.** In my sandbox the first run failed 7 tests with `b3_helper_public_environment_unproved`. The matching names were `SSH_AUTH_SOCK`, `GIT_CONFIG_KEY_0`, `GIT_CONFIG_KEY_1`, `CLOUDSDK_PROXY_PASSWORD` and a `*_TOKEN` name. The integrating session's terminal run failed the same 8 tests (`R/.dev/logs/b3r5-snap-suite.log`: 393 run, 8 failures) because of `SSH_AUTH_SOCK` and `DEEPINFRA_API_KEY`. Under `env -i` they pass (`R/.dev/logs/b3r5-clean-env.log`: 48 run, OK). My own run with those names removed by `env -u` passed: 96 run, OK, 3 skipped.

**Why this matters.**
- **Tests.** The guard reads `/proc/self/environ`, which is the environment the test process was started with. A test cannot clean that by patching `os.environ`. So the suite passes only in a clean shell. That makes the evidence hard to reproduce and makes a real failure easy to dismiss as "environment".
- **Guard.** It is a deny-list of names. It is broad: `GIT_CONFIG_KEY_0` is a git setting, not a secret. It is also blind to values: `DATABASE_URL=postgres://user:secret@host` passes. It also cannot see secrets in pre-intake memory, which the r5 text admits ("no production admission attestation for the fork precondition").

**Repair.**
- Tests: run the fixture bootstrap in a fresh interpreter that `exec`s with an explicit, fixed environment. Then the test controls the very bytes the guard reads. Keep one negative test that `exec`s with a secret-like name.
- Guard: replace the deny-list with a closed allow-list of the names the supervisor's unit is allowed to set, and refuse any other name. Or, as the r4 review offered, `exec` the helper with an explicit empty environment. Then the guard checks what the helper actually receives. This is a D4 choice. I recommend the allow-list, because the B-5b producer will start the supervisor with a fixed unit environment anyway.

### F-R6-04 · Low · A slow reply can still strand a newly born postmaster

**Where.** S `src/upms/gateb_b3_helper.py:444-475` (holder side) and `:231`, `:301-316` (helper side).

**Failure scenario.** The holder waits 120 seconds for a birth reply and 5 seconds for a control reply. On timeout it raises `Held("b3_helper_lost")` inside its `try`. `Held` is a `ValueError`, so the holder closes the channel. The helper then finishes the birth and fails to send the reply. It enters watch mode with a live child that no one can stop. If that child is the source postmaster on the live data directory, this is the manual incident that F-R5-02 aimed to remove. The same happens if the helper raises any exception other than `Held` or `OSError` while serving (for example `KeyError`): the outer handler at `:301` closes the channel. Today a birth takes about one second (19 births and the fixture work took 19.19 s in `b3r5-clean-env.log`), so this is unlikely. It is still a path with no recovery but an out-of-band kill.

**Repair.** In the helper: if sending a launch reply fails, stop or cancel that child, as the post-launch failure path already does (`:228-229`). On channel loss while the holder is still alive, stop all live children before watching. Keep the current "hold and watch" rule only for holder death. Add a test that delays a birth past the holder deadline.

### F-R6-05 · Low · No producer is named for the verifier's empty cluster

**Where.** `verify_prepared` (`upgrade_capture.py:534-540`) requires an initialized, empty, non-recovery cluster in the held `.verify` destination. `_LAUNCHES` (`gateb_b3_helper.py:24-44`) has `anchor-init` but no verifier initialization. The fixture creates the verifier with a direct `initdb` (`tests/test_gateb_b3_glue.py:1341-1346`).

**Failure scenario.** The F-R5-01 call-graph completeness claim is true for the capture and verification code, but not for its inputs. The installed path has no lawful way to make the verifier cluster. This is the same `initdb` closure issue as SC-R5-INIT.

**Repair.** Name the verifier's producer in r6, under the owner's answer to Q-2. Add the verifier to SC-R5-INIT's scope.

### F-R6-06 · Low · Two anchor sessions skip the peer check

**Where.** S `src/upms/archive.py:1121` (`migrate.migrate(scratch_conninfo, ...)`) and `:1145` (`check_test_restore(v, scratch_conninfo)`), on the launcher path of `test_restore`.

**Failure scenario.** r5 rule 4 says to compare `SO_PEERCRED` on the actual libpq session with the recorded postmaster PID and service UID. These two sessions connect by conninfo and never check the peer. `capture_prepared` checks its own anchor session (`launcher.require_session`). So the row-by-row comparison is still bound, and I see no wrong-result path. But the anchor's schema load and its row-count check run over an unchecked session. The structural test flags `psycopg.connect` only inside `upgrade_capture` (`tests/test_gateb_b3_glue.py:622`), so it cannot see these.

**Repair.** Pass checked connections into `migrate` and `check_test_restore`, or call `launcher.require_session(launcher.anchor, conn)` on each. Widen the structural test to all connection sites on the call graph.

### F-R6-07 · Low · The hashed-subplan check cannot see subplans in the select list

**Where.** S `src/upms/upgrade_source.py:70-82`.

**Failure scenario.** The check looks for the text "hashed SubPlan" in node fields. PostgreSQL prints "hashed" only when it deparses an expression (`ruleutils.c:8956`, `:8979`). Without `VERBOSE`, select-list expressions are not printed. A hashed subplan in the select list would pass the check. Today this is safe: the two `EXISTS` in `_payloads` use `OFFSET 0`, and `simplify_EXISTS_query` refuses to turn a subquery with an offset into a hashable `ANY` (`subselect.c:1565`). But the guard claims more than it checks, and a later query could rely on it.

**Repair.** Use `EXPLAIN (VERBOSE, FORMAT JSON)` and also scan the `Output` fields, or refuse a SubPlan node unless its parent field shows it unhashed. Add one PostgreSQL negative.

### F-R6-08 · Low · The plan check bounds memory, not time

**Where.** `_STREAM_NODES` (`upgrade_source.py:64-67`). Experiment E3.

**Failure scenario.** A `Nested Loop` or a per-row SubPlan with an inner `Seq Scan` passes (E3, "nested loop inner seq"). With stale statistics the planner can pick that for the `_log_rows`, `_payloads` or `_key_refs` lookups. That is quadratic in the cut. The direct source session has no statement deadline, so capture could run for hours with the source live. The schema-44 keys exist (`record`, `result_record`, `tombstone` and `scope_key_version` all have the needed primary keys), so the normal plan is an index lookup.

**Repair.** For the lookup side of these three queries, require an Index Scan or Index Only Scan. Or set a source `statement_timeout` derived from the admitted bound.

### F-R6-09 · Low · Descriptors are listed in the witness but nothing is asserted

**Where.** `tests/test_gateb_b3_glue.py:1430-1441`.

**Failure scenario.** The witness prints `(fd, class)` pairs. Every named file is the class "path". The helper holds about 60 descriptors at birth 0, growing to 64 by birth 18 (`b3r5-clean-env.log`). No test says which ones are allowed, so a leaked lock or key-file descriptor would print as one more "path". The child list is taken before the fixture's own `closerange`, so it does not show what the real native birth leaves after `exec`. The non-PG test checks only that one planted descriptor is absent (`:1104-1129`).

**Repair.** Assert the helper's set by identity: stdio on `/dev/null`, the channel, the holder pidfd, the named pins and the lock tokens. Record each by device and inode, not by class. State that the post-exec descriptor set of native children is an installed-qualification item.

### F-R6-10 · Low · On the sealed side, backup discovery hides the B-0d refusal

**Where.** S `src/upms/backup.py:1690-1702` calling `archive.validate` (`archive.py:986-988`).

**Failure scenario.** `validate` now refuses first on the sealed side. That is what the r4 review asked for. But `discover` catches every `UpmsError` per candidate and records it as a rejected archive. A restore on a sealed host would then report that every archive was rejected, rather than "held by B-0d". It also fetches each candidate's ciphertext into the workdir before the refusal.

**Repair.** In `discover`, call `upgrade.require_legacy_programs()` once before the loop, or re-raise the B-0d refusal code instead of recording it as a rejection.

### F-R6-11 · Low · Stream deadlines and selection writes are not tied to the admitted bounds

**Where.** `child_output(..., timeout=120)` (`gateb_b3_helper.py:318`) used for the data dump, the verification restore, the anchor restores and the selection reads. Key-holder writes into `archive-selection` by path (`archive.py:1016`, `:1021`, `:940`).

**Failure scenario.**
- One fixed 120-second deadline covers a whole stream. A verification restore near the admitted size, with index builds and WAL at `wal_level=replica`, can exceed it on the slow disk. The step then refuses at an admitted bound.
- The key holder decrypts into `archive-selection` by path, after the helper created and pinned it. Each part is checked against the signed manifest by path, then reopened by path for `pg_restore`. A service-account process that swapped the directory or a file between those steps would not be seen. The B-0d exclusions make this unlikely, and the anchor rows are compared again against the source, so I see no wrong-result path.

**Repair.** Derive the stream deadline from the admitted byte bound and a measured floor rate, or use a progress deadline. Open the selection workdir once, by `dir_fd` from the scratch pin, compare its identity with the helper's pin, and write and read parts through that descriptor. Hash each part while streaming it to the child.

### F-R6-12 · Low · Two R13 r2 text nits

**Where.** S `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r2_2026-12-20.md`, last lines.

- The draft ends with a bare link to B-3 r5 and no SHA-256. The staging manifest binds both files, so this is cosmetic. Bind B-3 r5 by hash in the draft's input table.
- "Count their contents and any residue in scratch demand and the protected last-use boundary" reads as an inventory duty. The code does not look inside these directories (F-R6-02). Say that the capacity amendment counts their contents, and that the inventory checks only the directory itself.

## Attack points the coordinator asked about

**SC-R5-INIT.** Confirmed and widened (above). The inventory and witness are not complete for `initdb`'s descendants. The proposed conditions are sound with the three additions above.

**The version-5 ordered oracle.**
- *Determinism under C collation.* Each table is read in `ORDER BY` of a complete unique B-tree key on NOT NULL columns. The key's opclasses must be defaults and its collations must be `default`, `C` or `POSIX`. `require_c_collation` checks `datcollate = 'C'` and provider `c` on the source and anchor (`_snapshot`, `upgrade_source.py:146-157`) and on every connection that computes `logical_digest` (`upgrade_capture.py:77`), which includes the verifier. The anchor's `initdb` uses `--no-locale`. `ORDER BY` fixes the order whatever plan is chosen. A unique key on NOT NULL columns gives a total order.
- *Soundness does not depend on the order.* Equality of two ordered row sequences implies equality of the row sets. So a key chosen differently on two sides can cause only a false refusal, never a false pass. The same holds for `_projection`, where the anchor is forced onto the source's key columns.
- *Plan check.* E3 fed 15 synthetic plans to `require_streaming`. Sort, Incremental Sort, Hash Join, Hash, Materialize, Memoize, Aggregate, Gather, bitmap scans and a filter with a hashed subplan all refused. An ordered read whose top node is not an Index Scan refused. Index lookups under a Nested Loop passed. The logic is right, but it is untested in the suite (F-R6-01), blind to select-list subplans (F-R6-07), and bounds memory, not time (F-R6-08). The check runs `EXPLAIN` on `DECLARE ... NO SCROLL CURSOR`. The real cursor is a psycopg cursor with no scroll option. Both give the same planner flags, so the plan is the same.
- *Keyless table.* `ordered_rows` refuses with `source_unique_key` (`upgrade_source.py:143`). Untested (R23).
- *Oracle identifier.* `ORACLE` is `schema-44-logical-cut/v5` (`upgrade_capture.py:30`). Its only consumers are the capture binding (`:407`) and the verification check (`:515`). No document, test or tool names v4. The bump is complete.

**Cursor rewrites: same rows, order and dedupe.**
- `_payloads` (`upgrade_source.py:367-399`). The inner `JOIN ... USING (tenant_id, revision_id)` became a `JOIN LATERAL` with the same equality, so the rows are the same. The tombstone test `logical_or_revision_id IN (e.revision_id, r.logical_id)` became two `EXISTS` joined by `OR`. They are equal, including when `r.logical_id` is NULL: the old form then matches only `revision_id`, and so does the new one. The consumer is order-free: a duplicate live unit refuses whatever the order, and a unit both live and tombstoned refuses through `live.keys() & removed`. The new `is_id(revision)` check only adds refusals.
- `_log_rows` (`:184-203`). The `LEFT JOIN ... ON` became a `LEFT JOIN LATERAL ... ON true` with the same equality in the subquery. Same rows. The consumer builds a dict keyed by `log_position` and refuses duplicates, so order does not matter.
- `_key_refs` (`upgrade_capture.py:196-219`). `UNION` became `UNION ALL`. The per-row check is a pure function of the row, so checking duplicate rows gives the same answer. The result is a set, then `sorted`, as before. The retired list moved from SQL `ORDER BY 1` to Python `sorted`. Under the checked C collation, UTF-8 byte order equals code-point order, so the order is the same. It is used only for `kms.has_scope_key`, where order does not matter.
- *The tombstone plan change after the regression* is semantically neutral, as shown above. `OFFSET 0` keeps each subquery a per-row lookup and blocks hashing.

**Intake latch (E2).** The latch is a module global set by `begin_private_intake()` right after `disable_dumps()` and before `accept_private` (`upgrade.py:557-561`). Forks inherit it. `start_public_helper` refuses when it is set, and the E2 test kills R01. Limits: it exists only on the `run_e24_fixture` path; R04 (the `DraftSupervisor` hook) is untested. The environment precondition is real but name-only (F-R6-03). The memory precondition is stated, not attested. Descriptor lists are printed in the witness but not asserted (F-R6-09).

**Refusal over the channel and drain (E1).** Fixed for refusals: every `Held` in a launch or control is answered with a closed reason, the channel stays open, and stop and drain work. `test_refused_operation_keeps_stop_and_drain_available` reproduces E1 (my R18 and Sol's H06 and H07 are killed by it). A postmaster can still be stranded after a holder-side reply timeout or a non-`Held` exception in the helper (F-R6-04), and by design after holder death.

**Pipe-close change.** `child_output` now treats `BrokenPipeError` on the child's stdin as "closed early", keeps reading output, and reports the exit status.
- *Verification restore.* Still refuses an early close (`upgrade_capture.py:485`), and also refuses unread image bytes (`image.left`). Good.
- *Selection readers and anchor restores* accept an early close and rely on the exit status. This cannot hide a truncated or changed archive. Every part's SHA-256 is checked against the signed manifest before these children run (`archive.py:1064-1071`). The selection result must match the signed `payload_units`, and `check_test_restore` compares the anchor's row counts with the manifest. The capture also compares every anchor row with the source. The remaining gap is the path reopen between the digest check and the read (F-R6-11).
- *Untested.* R07 and R08 survive (F-R6-01).

**`archive.py` fencing on the sealed side.**
- `_copy_column`, `validate` and `test_restore` each call `require_legacy_programs()` before any effect on the legacy path. The structural call-graph test checks that each program call is dominated by the fence.
- *Opener limits.* `_ExpansionLimit` counts every decompressed byte, including tar headers. After the last member it drains the zstd frame, so trailing bytes in the frame are counted too. The member count is checked before each extraction. The launcher path requires both limits and the exact `archive-selection` workdir. The image opener has its own plaintext ceiling, at most `maximum_bytes`. The limits are mechanisms; the profile owner still sets the values.
- *Legacy callers.* On an unsealed host they behave as before: no limits, `makedirs`, and `"xb"` on a freshly made directory. On a sealed host `backup.discover` hides the refusal (F-R6-10).

**Mutation testing.** See F-R6-01. Sol's 26 of 26 is credible for the r3 and r4 lists: I re-made three of them with different edits and all were killed. It does not cover the new r5 guards, 19 of 24 of which survive here.

**R13 r2.** Both edits are present: "the observing supervisor's effective UID, which is the service account", and exclusive creation by the helper under the launch exclusion, with an existing directory holding. The contradiction is fixed: T-5 grants no creation, reuse or cleanup authority, and points to B-3 rule 4, which grants creation. The code matches (`gateb_b3_workload.py:150-164`, `gateb_recovery.py:195-220`).

## Closure of prior items

### The r4 review (`…B3_Glue_R4_and_R13_Sidecar_R1_Claude_Review_2026-12-20.md`)

| Item | State | Evidence |
|---|---|---|
| SC-R4-1 | **Held for the owner; (a) built as a proposal** | See above. Legacy sites fenced. F-R6-02 is the one place where the proposal is already live. |
| F-R5-01 operation list | **Closed for the fixture** | `_LAUNCHES` has 19 slots, including control data before and after, the parser, `initdb`, the anchor and selection programs. The helper creates socket directories and `pg_hba.conf`. All 19 births ran in the PostgreSQL witness (`b3r5-clean-env.log`). The call-graph test exists. Open: installed `initdb` closure (SC-R5-INIT) and the verifier producer (F-R6-05). |
| F-R5-02 refusal strands postmasters | **Closed with a residual** | Refusals are replied and E1 is a test. Residual: F-R6-04. |
| F-R5-03 keyed fork, `exec` | **Closed for the fixture lineage** | Latch inherited by forks (R01 killed). Environment check of current and original names. No `exec`; the memory precondition is stated. Residuals: F-R6-03, R02 and R04 untested. |
| F-R5-04 untested guards | **Closed for the old list; reopened for new guards** | Sol's 26 killed; my O1 to O3 killed. New guards: F-R6-01. |
| F-R5-05 rules 4, 5, 7 | **Closed** | r5 restates them for `LaunchHelper` and `_Producer`. The key-holder supervisor is the sole S sampler, after the helper drains and exits and all service processes stop. The helper is the key-free launch part of the supervisor, outside `upms-alloc`, and its descriptors count in the census. |
| F-R5-06 write phases after helper loss | **Closed** | `LaunchHelper.write_phase` takes shared lifecycle and use locks in the holder, then checks health. Nested use refuses in B-0d (`b0d_nested_acquisition_requires_borrow`). The health call inside it is untested (R14). |
| F-R5-07 stderr | **Closed** | `child_output` drains both streams. A 16 KiB private tail is kept. Postmaster output is drained by a thread. |
| F-R5-08 hard limit | **Closed** | R03 killed. |
| F-R5-09 deadlines | **Closed; stream deadline is Low** | 30 s start, 120 s birth, 5 s control. F-R6-11. |
| F-R5-10 B-0d caller rows | **Closed** | "B-0d r4 carried text" in r5. |
| F-R5-11 dump compression | **Closed** | `dump_options` always adds `--compress=none` for data dumps. |
| F-R5-12 R13 | **Closed** | R13 r2. |
| Appendix E1, E2 | **Closed** | Both are now regression tests. E2 refuses. |
| "What r5 must do" items 1 to 11 | 1 held proposal, done; 2 done; 3 done with F-R6-04; 4 done with F-R6-03; 5 done for the old list; 6 done (oracle v5, 14 MB table, source reads rewritten); 7 done in code, two paths untested (R19, R20); 8 done (R24 untested); 9 done; 10 done; 11 done | |

### The r3 review (`…B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md`)

| Item | State | Evidence |
|---|---|---|
| SC-R4-1 | Held for the owner | As above. |
| F-R4-01 whole-table sorts | **Closed in code; negatives missing** | Ordered reads with a plan check. The 14,049,280-byte table passes under `temp_file_limit=0`. The verifier's digest uses the same ordered read, so no verification-side sort spill remains for it. F-R6-01 for negatives. |
| F-R4-02 UID scope and ESRCH | **Closed in code; partly tested** | `_task_refs` holds on a change only when the task was or became a service task, or is the observer. ESRCH is treated like a vanished file. Cross-scan cases are tested. In-observation cases are not (R19, R20). |
| F-R4-03 six untested guards | **Closed** | MY3, MY4, MY5, MY7, MY11 and MY12 killed in Sol's log. My O2 (a different edit of MY3) killed. |
| F-R4-04 session inventory | **Partly closed** | Call-graph walk with fence dominance and `connect_calls == {capture_prepared}`. It does not see connections made outside `upgrade_capture` (F-R6-06). |
| F-R4-05 B-0d text gaps | **Closed** | Carried in r5 with the ratification bound by SHA-256 `a9f8e8b0…`. |
| F-R4-06 `primary_conninfo`, signal files | **Closed** | `MAINTENANCE_SETTINGS` clears both. Signal files and `postmaster.pid` refuse under the pin before a postmaster starts. R05 killed; R24 survives. |
| R13 edit 1 and edit 2 | **Closed** | R13 r2. |
| Rule 7 conflict | **Closed** | r5 rule 7. |

### Capacity obligations

| Item | State | Evidence |
|---|---|---|
| F-CAP2-01 ID sizes | **Partly closed** | `is_id` now checks `revision_id` (`upgrade_source.py:387-388`) and `key_id` (`:422-423`) at capture. No test reaches these refusals. Row, dump and key-list content bounds are routed to the owner (author's question 3). |
| F-CAP2-02 opener limit | **Closed as a mechanism** | Byte and member limits in `validate`; required on the launcher path. Separate image plaintext ceiling (R17 killed). Values belong to the profile owner. |
| F-CAP2-05 growing source queries | **Closed for the named queries** | `_projection`, `logical_digest`, `_payloads`, `_log_rows` and `_key_refs` all run through checked cursors. Collation is checked. Residuals: F-R6-07, F-R6-08, and the Python-side maps and catalog queries that the author lists as open. |
| F-CAP3-02 WAL settings on verification clusters | **Not touched by r5** | `launch_inputs` still sets `wal_level=replica` and pins no `max_wal_size`, `min_wal_size` or `wal_keep_size` (`gateb_b3_workload.py:271-283`). |
| F-CAP3-03 lock table | **Not touched by r5** | No `max_connections`, `max_locks_per_transaction`, `max_prepared_transactions` or `autovacuum_max_workers` pins. The anchor and verifier get whatever `initdb` wrote. |

F-CAP3-02 and -03 came after r5 was written. They are code-side items for r6 once the capacity owner picks the values.

## What r6 must do

1. Add the negative tests for F-R6-01, including the PostgreSQL plan-check, keyless-table and collation cases. Re-run the full mutant set (Sol's 26 and my R01 to R24) over the whole affected suite.
2. Gate or explicitly activate the option (a) names in `gateb_recovery.py` according to the owner's decision (F-R6-02). If the owner chooses (b), remove the held anchor and selection code.
3. Make the tests independent of the caller's environment, and replace the deny-list with an allow-list or an explicit helper environment (F-R6-03).
4. Stop a child whose launch reply cannot be delivered, and stop live children on channel loss while the holder lives (F-R6-04).
5. Name the verifier's empty-cluster producer, and bind the owner's Q-2 route for both the anchor and the verifier (F-R6-05, SC-R5-INIT).
6. Peer-check the anchor sessions in `test_restore` and widen the structural test (F-R6-06).
7. Small repairs: F-R6-07 to F-R6-12.
8. Once the capacity owner decides, pin the WAL and lock-table settings on the anchor and verifier (F-CAP3-02, F-CAP3-03), with a fixture that runs the permitted concurrent sessions at those values.

## Questions for the product owner

**Q-1 · SC-R4-1. May the comparison database and the unpacked archive live in verification scratch?**
- (a) Yes. The helper creates and runs them there, under the same locks as the verifier. The capacity amendment counts all three at once.
- (b) No. Redesign how the capture proves that the starting data matches the archive.

*My recommendation: (a).* It keeps the independent check that the capture's evidence rests on. r5 already shows it working on the test fixture. (b) changes what the capture proves and would need its own review. If you choose (a), ratify B-3 r5 and R13 r2 together with it.

**Q-2 · SC-R5-INIT. How may an empty database cluster be created for the comparison database and the verifier?** The PostgreSQL setup program quietly starts the system shell and the system `locale` program, which our package does not vouch for.
- (i) Allow the setup program, but pin the system shell by its fingerprint, hide `locale` from it, and accept that its helper programs are contained in the job's group instead of being inspected one by one.
- (ii) Build two empty clusters ahead of time by a separate, checked process, and copy them in.

*My recommendation: (i).* It adds no new component. The extra programs are contained and get no keys. (ii) needs a new producer and a copy step, and needs two different templates because the two clusters must not share an identity. Until you decide, the installed path stays held.

**Q-3 · (Author's question 3.) May the content limits be checked after the source database starts, but before anything is sealed?** These are row size, dump size and key-list size.

*My recommendation: yes.* Nothing can check these on a stopped database without a large new component. A refusal at that point keeps the same safe hold as an earlier refusal. The source's own startup writes are already reserved.

**Q-4 · (Author's question 4.) When can the bounded fixture work go ahead before real Gate C needs are measured?** This belongs with the capacity amendment. *My recommendation:* agree to the author's proposal (hard writer limits before B-5b, real measurement before the first Gate C write), and decide it there.

The sort-free digest was a D4 choice made under delegated authority, and r5 asks you to ratify it. I found it sound: it keeps exact equality and cannot give a false pass.

## Evidence

**Executed by me.**
1. A blob comparison of all 1,986 tracked files of `8e8294e` with S. All match.
2. SHA-256 of all 68 rows of staging manifest r5 (relative to S for repository files, and to R for `.dev` files). All match. The three input hashes of R13 r2 and the B-0d ratification hash in B-3 r5 match.
3. A full read of the diff `8e494f5..8e8294e` for all ten source files and the two test files, and of `gateb_b3_helper.py` in full. Reads of `archive.validate`, `backup.discover`, the recovery inventory and the B-0d `acquire`.
4. Reads of the pinned PostgreSQL 16.15 source: `initdb.c`, `collationcmds.c`, `fd.c`, `subselect.c`, `explain.c`, `ruleutils.c`.
5. `nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue tests.test_gateb_b0d` on a copy of S. First run in my environment: 7 failures, all `b3_helper_public_environment_unproved`. With five names removed by `env -u`: 96 run, OK, 3 skipped (PostgreSQL). `tests.test_upgrade_image.ImageWire`: 9 run, OK. The other `test_upgrade_image` classes need PostgreSQL and errored in setup here.
6. 24 new single-edit mutants (R01 to R24) and 3 re-made old ones (O1 to O3).
7. Experiment E3: 15 synthetic plans through `require_streaming`.

**Reused, not rerun.**
- The integrating session's logs: `R/.dev/logs/b3r5-snap-suite.log` (393 run, 8 environment failures) and `R/.dev/logs/b3r5-clean-env.log` (48 run, OK, including the PostgreSQL witness with all 19 births, the 14,049,280-byte table and the forced-sort control). I read both.
- Sol's logs under `R/.dev/logs/s16cb3h`, checked by hash: `b3-r5-final.log`, `legacy-final.log`, `archive-r5-final.log`, `final-mutants/mutation-summary.tsv`.

**Missing.**
- Any PostgreSQL run of my own. The sandbox cannot create Unix sockets. So I did not run R09 and R10 against `test_archive_opener_limits_expanded_bytes_and_members`, or any mutant against `WorkloadFixture`.
- An installed E24 path, real procfs, cgroup or cross-UID behaviour, the native birth library, the owner tool, and a capture at the admitted size.

## Bound inputs

| File (relative to S unless marked R) | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md` | `c732490bb304e89267c37d304b4387716568f136e124dcb283c6d42b1f1a7b1b` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r5_2026-12-20.md` | `4f80a9cf05a77c6dac3225e6d22dbe7e9e8a1e506b93feec612ee66520d249a8` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r5_2026-12-20.md` | `21d9a1047deb593b50d2432fc573db6cb773e3844c0654847a24aaa913753446` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r2_2026-12-20.md` | `9a50b2591169222221a2f34368e5936a64bb78f141bf662013d08c73dcb591ec` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R4_and_R13_Sidecar_R1_Claude_Review_2026-12-20.md` | `df040da0aa1757ebb71d06611fb4d2121636cdc7dbc06fc1c9bccda3c4d2fbd6` |
| `workplans/active/UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md` | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `src/upms/gateb_b3_helper.py` | `9a9f7eb842cd6ef2ffe66bc2d0a9325269d726f1f0720a606787fda57cd2c973` |
| `src/upms/gateb_b3_glue.py` | `10cc70daf9c331fa60fbecb6bd5d496c1943fe37404dedea95307f044ce04bba` |
| `src/upms/gateb_b3_workload.py` | `26b6f303acd166d8de0795d06061fa1d391afac4ab820d7d44d843244734170b` |
| `src/upms/upgrade.py` | `1a9620a6dea4e97511e2b61162e3cc08dcd796861609f851ccdb8e0b2cba3d0a` |
| `src/upms/upgrade_capture.py` | `f7b2d9166b85585b217eedbe3225cd72ca9c268099669b4070a61894c132d3c0` |
| `src/upms/upgrade_source.py` | `edb110fce757ac3ed163fd0b6ed34a1f62c9c9df00e5647dd3514d6f0fdae1d7` |
| `src/upms/upgrade_roles.py` | `3a2dfb186f9f37c200cd7830c6c4a1281a930254e7b61158ed5e1606bf4ffbae` |
| `src/upms/upgrade_image.py` | `d4730efe27a1386b9fe1d9d19176877ebb3cd1826146f1994ba677dd492a3d89` |
| `src/upms/archive.py` | `db9e6d61c63e5ceb7bfe9b7e0fb4d0da0e13ad070937946e0546ae81becb6fe1` |
| `src/upms/gateb_recovery.py` | `2e4ad2d71092a58b15a731586f6d89853e2c4286f1c35db21f1995a35c517227` |
| `tests/test_gateb_b3_glue.py` | `824aeb2654baf00a276009aa34d67439cdca4705406706e5b99821609f5d786b` |
| `tests/test_upgrade_image.py` | `6395bafe2888ea35f6e191c6b1b312153d277ba587b92accffdd8941c4f94d6d` |
| R: `.dev/runs/s16cb3h/findings.md` (same bytes as report r5) | `21d9a1047deb593b50d2432fc573db6cb773e3844c0654847a24aaa913753446` |
| R: `.dev/runs/s16cb3h/brief.md` | `36eaa0142bf3fb1ea35dfe15f137d30e412c434c417ae96a1930da0a71985fa7` |
| R: `.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R2_Claude_Review_2026-12-20.md` | `0c696f116cba7006d775d25e78e3d87ad8a6118256b824bd360b2496656d25c1` |
| R: `.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R3_Claude_Delta_Check_2026-12-20.md` | `bca8e292809954ec719acbce0d31f2926cfb93d304896e69db4ca5575530194b` |
| R: `.dev/logs/b3r5-snap-suite.log` | `beca05853cb8d10574cd2770de05d0fa26d893ceb9b38eba0dac38b21ae8a4ce` |
| R: `.dev/logs/b3r5-clean-env.log` | `3b8abd0d68b0a17738ce67c99628ffb5b3a33deb81b0940b121c7c340d890e51` |
| R: `.dev/logs/s16cb3h/final-mutants/mutation-summary.tsv` | `b85b710abecad9918e9f4a4319ddeb73722754b47848bc2a87abe533dd68d56c` |
| R: `.dev/fixtures/b3-pg-16.15/postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed` |

## Required disclosures

**1. Material findings.** SC-R5-INIT (confirmed and widened to the verifier), SC-R4-1 (carried, held for the owner), and F-R6-01 to F-R6-12. I launched no agents. The tools I ran produced the evidence above. There are no scientific findings: the subject is launch, custody, exclusion and comparison machinery. The v5 oracle keeps exact equality, so it does not change what the capture proves.

**2. Realized results and gate evidence.** I ran and reviewed engineering fixture results: the non-PostgreSQL test runs, 27 mutants and experiment E3. I read the integrating session's two suite logs and Sol's logs. This review informs an owner ratification decision. I prepared no gate evidence and recorded no acceptance.

Null envelope:
- **Examined:**
  - helper operations, channel replies, refusal and stranding paths;
  - the intake latch and the environment check;
  - write-phase locks;
  - the `initdb` descendant closure in the pinned source;
  - the v5 oracle's order, determinism and plan check;
  - the semantic equivalence of the three cursor rewrites;
  - the pipe-close behaviour;
  - the archive and image opener limits and the legacy fences;
  - the recovery inventory changes;
  - R13 r2 text against code;
  - hash bindings.
- **Not examined:**
  - any PostgreSQL run of my own;
  - real procfs, cgroup or cross-UID behaviour;
  - the native birth library;
  - the owner tool;
  - capture or restore at the admitted size;
  - the capacity amendment r3 itself.

The materiality basis is a change to launch authority, key inheritance, exclusion, descendant accounting, a protected sink or the capture oracle, under 0.42 §B3, the E24 decision, C2 F-launch and the B-0d r4 ratification.

**3. Variants.** I evaluated 27 single-edit mutant variants and one unmutated baseline, plus one 15-case synthetic experiment.
- **Count and kind.** R01 to R24 (new r5 guards), O1 to O3 (different edits of three old guards: H03, MY3 and H10).
- **Selection.** I chose the edits from reading the r5 diff, before any run, one per new guard I judged material. Nothing was added or changed after seeing results, except one extra run: R17 against `ImageWire`, because its guard has no test in the two main modules.
- **Criterion.** Whether the existing suite fails.
- **Environment.** The first baseline run failed because of my environment. I reran it with five names removed, then used that environment for all mutants.
- **Scope.** No held-out data. No selection among variants. Sol's mutants were reused from his log, not rerun.

## Appendix: mutant edits and experiment

Each mutant replaces exactly one unique text span in a fresh copy of S. All paths are under `src/upms/`. I ran each with `nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue tests.test_gateb_b0d`, with `PYTHONPATH=src:.`, and with `CLAUDE_CODE_MESSAGING_TOKEN`, `CLOUDSDK_PROXY_PASSWORD`, `GIT_CONFIG_KEY_0`, `GIT_CONFIG_KEY_1` and `SSH_AUTH_SOCK` removed from the environment.

- R01 `gateb_b3_helper.py`: `if (not key_absent() or _started_pid == os.getpid()` becomes `if (_started_pid == os.getpid()`.
- R02 same file: `names | os.environ.keys()` becomes `os.environ.keys()`.
- R03: `_, limit = resource.getrlimit(...)` becomes `limit, _ = ...`.
- R04 `gateb_b3_glue.py`: `key_absent=lambda: key_absent() and admitted()` becomes `key_absent=admitted`.
- R05 `gateb_b3_helper.py`: the `endpoint._require_no_recovery(stopped=True)` line in `launch` becomes `pass`.
- R06: `if operation in self.children:` before `self.control(` in `launch` becomes `if False:`.
- R07: `process.input_closed_early = True` becomes `pass`.
- R08 `upgrade_capture.py`: `or image.left or pg.input_closed_early:` becomes `or image.left:`.
- R09 `archive.py`: `if len(data) > self.remaining:` becomes `if False:`.
- R10: `if maximum_members is not None and count > maximum_members:` becomes `if False:`.
- R11: drop `maximum_decompressed_bytes is None or maximum_members is None or` in `validate`.
- R12: drop `or scratch_conninfo != launcher.anchor.conninfo()`.
- R13 `upgrade_capture.py`: the selection-launcher check in `capture_prepared` becomes `if False:`.
- R14 `gateb_b3_helper.py`: delete `self.require_healthy()` before `yield` in `write_phase`.
- R15 `gateb_b3_workload.py`: `if self._hba_identity is not None:` becomes `if False:`.
- R16 `gateb_recovery.py`: drop `and stat.S_IMODE(info.st_mode) == 0o700` for `postgres-scratch`.
- R17 `upgrade_image.py`: `_Limited(scratch, maximum_plaintext_bytes)` becomes `_Limited(scratch, maximum_bytes)`. Run against `tests.test_upgrade_image.ImageWire`.
- R18 `gateb_b3_helper.py`: `if postmaster != (operation == "stop"):` becomes `if not postmaster and operation == "stop":`.
- R19 `gateb_b3_glue.py`: `if (in_scope or self.service_uid in after_uids) and` becomes `if in_scope and`.
- R20: in `_task_refs`, `except (FileNotFoundError, ProcessLookupError)` becomes `except FileNotFoundError`.
- R21 `upgrade_source.py`: `node["Node Type"] not in _STREAM_NODES` becomes `False`.
- R22: the `ordered` top-node check becomes `if False:`.
- R23: `raise _refuse("source_unique_key")` becomes `return conn.cursor(name="upms_ordered_rows"), []`.
- R24 `gateb_b3_workload.py`: `names = (*_SIGNAL_FILES, "postmaster.pid") if stopped else _SIGNAL_FILES` becomes `names = _SIGNAL_FILES`.
- O1 `gateb_b3_helper.py`: delete `or threading.active_count() != 1`.
- O2 `gateb_recovery.py`: `len(ports) <= 1` becomes `len(ports) <= 2`.
- O3 `gateb_b3_helper.py`: `any(not stat.S_ISFIFO(os.fstat(fd).st_mode) for fd in fds)` becomes `any(False for fd in fds)`.

Results: killed R01, R03, R05, R17, R18, O1, O2, O3. All others survived (table in F-R6-01).

**E3.** A fake connection returns a chosen JSON plan to `upgrade_source.require_streaming(conn, sql.SQL("SELECT 1"))`, with and without `ordered=True`.
- Refused, as expected: Sort; Incremental Sort; Hash Join with Hash; Seq Scan with filter `(NOT (hashed SubPlan 1))`; Nested Loop with Materialize; Nested Loop with Memoize; Aggregate; Gather; Bitmap Heap Scan.
- Accepted, as expected: a Seq Scan with a plain SubPlan child; a Nested Loop over a Subquery Scan with an Index Scan; a Nested Loop over a Subquery Scan with a Seq Scan (the quadratic case in F-R6-08).
- Ordered: an Index Scan was accepted; a Seq Scan and a Merge Append were refused.

All 15 cases matched expectation.
