# Independent review: UPMS 16c staged capture third repairs, delta over `b5406ea`

## Subject

| Item | Bound value |
|---|---|
| Executable baseline | `b5406ea787ae7b504c6c2662e0111d73768fb6a7` |
| Worktree base | `8a0ee9ce8fb48a571ecf9e4cae013443f94c485b` |
| Executable and test diff | `778fd24d…a130a30d` |
| Intervening record diff | `efa6a64c…2eb8d493eb2d8` |
| `src/upms/upgrade_capture.py` | `d2a2d4d9…` (changed) |
| `tests/test_upgrade_image.py` | `d0f7b1de…` (changed) |
| `src/upms/upgrade_roles.py`, `upgrade.py`, `upgrade_source.py` | `e0028017…`, `5013d1e5…`, `f0883ba4…` (unchanged) |
| Operator procedure supplement | `4d85f189…` |
| Evidence record | `655d6419…` |
| Prior review / disposition | `84328ab4…` / `75a11ad3…` |
| Mutant control manifest | `9b04ba64…` |

### Consistency checked by reading

- **Digest agreement.** The changed-file digests agree in four places: the evidence table, the source-context headers, `image-final.log` and `affected-final.log`.
- **Test count.** The image suite went from 36 to 42 tests, which matches the six new test methods in the diff. The `max_connections = 101` positive sits inside an existing test.
- **Affected suite.** The count stays at 117, which fits the absence of changes to affected modules.
- **Mutant logs.** All six carry the following:
  - parent diff `778fd24d…` and control `9b04ba64…`;
  - exactly one changed file, whose digest differs from control;
  - every other file at control digest.
- **Dirty-path counts.** The counts (2, then 4) match the stated sequence: the procedure draft, then the unrelated Gate B proposal.
- **Record diff.** It contains only the README index rows plus the verbatim prior review and disposition.

### Reviewer and method

Claude Opus 5.5, working only from this packet.

- I made no tool calls.
- I ran no tests.
- I recomputed no digest.
- I changed nothing.

PostgreSQL 16 behaviour cited below comes from my recollection of its source. Where possible I cross-checked it against the supplied passing tests.

## Staged-only verdict

**PASS for the narrowed staged claim.**

- **N1 to N5.** N1 is resolved as narrowed to the TCP listener. N2–N5 are resolved.
- **No High.** None found.
- **New findings.** There are two Low-Medium and three Low findings (T1–T5).

**The proposed operator procedure is not yet sufficient as D4 operator text.**
- It covers the TCP listener and names the principal path parameters.
- It misses three things:
  - a pre-start resolution step (T1);
  - the maintenance-excluded parameters on the anchor and stage (T2);
  - several socket and authentication specifics (T4).
- Amend it before it is adopted into D4 or relied on for Gate B.

This verdict authorizes none of the following:
- an attempt;
- Gate A, B, C or D;
- host, KMS, reader or peer qualification;
- protected allocation;
- custody after reboot;
- a capacity budget;
- a writable migration;
- an exchange.

Production, migration and exchange remain governed by the public pre-write refusal and the separate owner gates. The affected log reports that the pending-predecessor refusal test still passes, with migration 45's row and grant absent.

## Serious challenges and counterexample trajectories

### T1 (Low-Medium; fix the procedure now, add the witness before Gate B): file equality can point an anchor or stage postmaster at the fenced source allocation

**Mechanism.**
- C5 requires the anchor and stage files to carry the source's file assignments, including `data_directory`.
- Admission explicitly permits a source whose files assign `data_directory`, as long as it resolves to the pinned directory. `pin_stopped_cluster` runs `require_target(config_value(…, "data_directory"))` for exactly this case.
- In PostgreSQL's `SelectConfigFiles`, a `data_directory` assignment in the file overrides `-D`.

**Trajectory.**
1. The source's `postgresql.conf` contains `data_directory = '/srv/upms/pg'`, which points at itself. Admission accepts it.
2. To pass `image_role_database`, the stage's copied `postgresql.conf` carries the same line.
3. The operator starts the stage with `pg_ctl -D /stage/pg -o "-c listen_addresses= -c unix_socket_directories=…"` and omits `-c data_directory=`.
4. The postmaster opens `/srv/upms/pg`, which is the fenced original:
   - it takes the lock file;
   - it checkpoints;
   - it serves the original under whatever hba is in effect.
   Meanwhile `pg_ctl -w` times out, because it is waiting on `/stage/pg/postmaster.pid`.
5. `verify_prepared` correctly refuses at `image_verification_target` (stage identifier equals the source's) before import.
6. The operator stops the stray postmaster and retries with a correct stage. Nothing in the attempt records the foreign start:
   - `require_clean_image_source` checks only for shut-down state, the same identifier and no marker files;
   - the planned pre-write recheck is a logical oracle.
   So a foreign start that made no canonical change is invisible. Under D3 cut rule 1, that start was an escaped writer.

The anchor has the same exposure. During capture it is caught only because the source shows as running. N2 catches it too, but only after the write.

**Repair.**
- **(a) Procedure.** Before starting either cluster, run `postgres -D <dir> <exact override set> -C <name>` for each of these parameters, and confirm each resolves inside that cluster's own allocation and never to a source path:
  - `data_directory`, `config_file`;
  - `hba_file`, `ident_file`;
  - `unix_socket_directories`, `port`;
  - `external_pid_file`, `log_directory`.
  State explicitly that `-D` alone is insufficient when a file assigns `data_directory`. Step 3 checks only the running cluster, which is too late for `data_directory`, `external_pid_file` and the socket bind.
- **(b) Gate B.** At the verified private stop, bind a physical witness of the source in the outside custody record:
  - `pg_controldata` latest checkpoint location and time;
  - the `postmaster.opts` digest;
  - the `global/pg_control` stat.
  Recheck it in `verify_prepared`, which today never re-examines the source, and before `migration_started`. Refuse on any change as an escaped writer.

### T2 (Low-Medium; code check next round, procedure now): maintenance-excluded parameters are unconstrained on the anchor and stage

**Mechanism.**
- `_file_settings` drops every name in `_MAINTENANCE_SETTINGS` from the projection: `archive_mode`, `archive_command`, `archive_library`, `restore_command`, the cleanup and end commands, and the three preload lists.
- On the source, `require_maintenance_profile` enforces these names, and `Server.connect` rechecks preloads.
- On the anchor and stage, nothing enforces them. C5 is blind to them by construction, and the procedure does not name them.

**Trajectory.**
1. The stage and anchor are initialized from the host's standard PostgreSQL template, which sets `archive_mode = on` and an `archive_command` that pushes WAL to the host's backup repository (pgBackRest or wal-g style).
2. `verify_prepared` passes.
3. The WAL from `pg_restore --single-transaction` of the image's database leaves the attempt's custody. That WAL carries canonical rows, old credential HMACs, wrapped keys and sealed results. The result is an uninventoried copy.

This contradicts D3 rule 3: "the encrypted image and scratch carry no authorization for export or host backup".

There is a second, related path through `shared_preload_libraries`. It loads arbitrary code into a postmaster that procedure step 4 requires to run with supervisor-readable access. If the UIDs are shared, that code can read the plaintext `stage_keys` store.

**Repair.**
- **Code.** Before import, require the stage's effective values for `_MAINTENANCE_SETTINGS` to equal the maintenance values. Apply the same check to the anchor before capture launch.
  - Use a measured expected tuple. Note that `archive_command` has a show hook that reports `(disabled)` when archiving is off.
  - Add a real negative: a stage with `archive_mode=on` and `archive_command='false'`.
- **Procedure.** Name these parameters, and also `ssl_passphrase_command` and `dynamic_library_path`.

### T3 (Low): the effective-listener check is stage-only

- The anchor holds the archive's database, including credential HMACs.
- Under C5 it must also carry the source's `listen_addresses` file value.
- The procedure covers this case, but the code does not.

**Repair.** Add the same `SHOW listen_addresses` refusal on the anchor in both `capture_prepared` (before launch) and `verify_prepared`, each with a negative.

### T4 (Low): socket and authentication specifics missing from the procedure

- **Abstract sockets.** PostgreSQL 14+ accepts `@name` entries in `unix_socket_directories`. These create abstract-namespace sockets, which have no file permissions. Forbid them. Require a socket directory owned by the cluster user with mode 0700, or state `unix_socket_permissions` and `unix_socket_group` explicitly.
- **Default trust auth.** `initdb` defaults to `trust` for local connections. The stage carries schema-44 LOGIN roles. Require a replacement `hba_file` admitting only `local all <bootstrap superuser> peer`, mirroring `Server.launch`. "Approved access rules" is too vague for D4 text.
- **Step 4 is the normal case, not an exception.** Any source file assignment to a parameter that the anchor or stage overrides on the command line produces a generic-error postmaster row there. That includes `listen_addresses`, `port`, `hba_file` and `unix_socket_directories`. So the locality obligation and the path-reopening parser branch apply to essentially every production-like configuration. State this unconditionally.
- **Further parameters to name:** `log_directory` and `logging_collector`, `krb_server_keyfile`, `ssl_passphrase_command` and `bonjour`.
- **Optional cheap code check.** Refuse when the named deployment-identity parameters show `pg_settings.source = 'configuration file'` on the stage. This mechanically enforces "on that cluster's own command line". It does not replace T1(a), because it runs after start.

### T5 (Low, hygiene)

- **Docstring wording.** The docstrings say "The anchor uses…" and "The stage uses its own command-line…". These describe caller obligations, so they should say "must use". Only the empty TCP listener is code-held.
- **TCP-mode suite.** With `UPMS_PG_TCP=1`, the stage listens on 127.0.0.1, so every `verify_prepared` positive and every later-check negative now fails at `image_verification_target`. Record that the image suite requires Unix sockets. Do not add a bypass.
- **N3 positive.** The `max_connections = 101` positive shows an error-free digest that differs from baseline. It infers, but does not observe, that the parser branch ran. A spy on `upgrade.config_value` with `data_fd` from `os.open` would pin it.
- **Mutant runner provenance.** The runner executed from `/tmp/upms-r20.GR3KGF/` and was retained under `.dev/wip/i16c/r20/`. The mutant logs do not record the runner's own digest.
- **README index.** Add rows for the third-repair evidence and the procedure proposal at integration.

## Traces

### Stage effective setting (N1)

The order of checks in `verify_prepared` is:
1. `_require_image_prepared`;
2. binding;
3. anchor identifier;
4. target re-proof;
5. archive currency;
6. empty stage store;
7. stage identity, version and recovery;
8. `SHOW listen_addresses != ""` → `image_verification_target`;
9. read-only role and settings digest;
10. only then `open_verified` (first scratch write), the key store, payloads and restore.

On the check itself:
- `listen_addresses` is postmaster-context, so no database, role or session setting can alter what `SHOW` reports.
- Whitespace-only values refuse, which is fail-closed.
- Choosing empty-only over "qualified loopback" is stricter than N1(a) offered. That is acceptable.

On the negative test:
- It replaces exactly that one SQL observation through an instance-level patch.
- `_assert_no_import` runs on the real connection after the patch exits.
- The real positive is the round trip, where `pgcluster` passes `listen_addresses=`.
- The mutant shows that without the guard the run proceeds through import.

### Source/anchor identity refusals (N2)

**Capture side.**
- The comparison `str(anchor_system_id % 2⁶⁴) == record["cluster"]["system_identifier"]` is the first statement in the `try`. It comes:
  - after the binding, prepared-pair and clean-source checks;
  - before `_selected_archive_target`, the log read, the KMS reads and `server.launch()`.
- `UpmsError` is not in the `except` tuple, so it propagates.
- `finally: server.stop()` returns True because no launch was attempted. There is no write.
- The distinct name `anchor_system_id` avoids a collision with the later `pg_export_snapshot` binding `anchor_id`.

**Verify side.**
- The query moved up. The same `anchor_id` integer is reused later for the existing `system_id == anchor_id` check, so semantics are unchanged.
- It precedes every read of the target or stage, and therefore every write.

### Physical clone witness

- `_cloned_source_anchor` copies the stopped source data directory, which is a read of the source.
- It then:
  - starts the copy on its own socket;
  - creates `cloned_anchor`;
  - runs the real `archive.test_restore`;
  - asserts identifier equality.
- Both placements behave correctly:
  - **Before launch:** `_launch_attempted` is False, there is no image, and the record is intact.
  - **After an honest capture:** `_assert_no_import` holds and the record is intact.

The two mutants are the strongest evidence in this round. Without each guard, the clone anchor passes everything else:
- the catalog digest;
- the role and file digest;
- the projection;
- the full oracle.

So capture seals an image, and verification imports it. That confirms concretely that N2's laundering trajectory was real.

### Clean target-edit witnesses (N4)

`_change_anchor_target` reads `backup.current_config` and edits exactly one leaf of the stored, normalized row in the same revision. It commits on context exit.

**Path edit.**
- `_selected_archive_target` matches the foreign copy and returns the authentic `target_id`.
- `_suffix` passes.
- `_projection` differs only at `canonical.backup_config.targets[0].locator.path`, giving `archive_projection`.
- The confound is removed.

**`target_id` edit.**
- Path matching returns the new ID.
- It refuses `!= binding["ordinary_archive_target"]` with `image_verification_binding`, before import.

### Local parser control (N3)

- The test writes `max_connections = 101` to the auto configuration without a reload, and the effective value stays unchanged.
- `pg_file_settings` re-reads the files per call and yields a generic-error postmaster row. That sets `needs_startup_check`.
- With `data_fd=None`, the function opens the path and runs `postgres -C` on the running cluster, which `-C` tolerates.
- The digest includes `max_connections: "101"` and differs from the baseline.
- The same case's `max_connections = 'invalid'` subtest shows that this branch refuses on parser failure.

### Isolated guard mutants

| Mutant | Single change | Why the named test discriminates |
|---|---|---|
| stage-listener | drop `!= ""` refusal | Patched `*` would otherwise flow to import. |
| capture-anchor-id | drop 4 lines | Clone anchor captures successfully. |
| verify-anchor-id | drop 2 lines | Clone anchor verifies and imports. |
| file-applied-filter | add exactly `WHERE f.applied` | The source's `listen_addresses='*'` row (`applied=false`) is dropped, so the digests match and capture succeeds. This is the precise old regression; the maintenance exclusion stays in Python. |
| file-error-context | drop `context != "postmaster"` | Real `default_text_search_config` row: the backend rejects it with context `user`, and startup accepts it. |
| file-error-message | drop exact-message clause | Synthetic specific error on a real postmaster row while the parser's file input stays valid. |

For each mutant:
- the runner asserts the substring occurs exactly once;
- the tree differs from control in one file;
- the control is restored afterwards.

Each log shows the intended assertion, one test, `FAILED (failures=1)` and exit 1.

### Event-trigger positive

- The test drops the trigger from the disposable source after the archive was taken. Cleanup re-creates it, and because cleanups run in reverse order it runs after `original.resume`.
- The anchor gets the same superuser-owned function.
- Capture seals the image and the source is clean.

Paired with the class's negative (function plus trigger, which refuses at `image_catalog`), the trigger is the only discriminator. That closes the S5 Low.

## Operator procedure assessment

**What it covers correctly:**
- independent initialization and the three identifier comparisons, all of which the code holds;
- command-line override of `listen_addresses`, socket directory, port, `data_directory`, `config_file`, `hba_file`, `ident_file`, TLS and `external_pid_file`;
- that only the empty listener is code-checked;
- the parser locality and stability obligation;
- the limits of `postgres -C`;
- an honest statement that provenance is beyond an identifier check.

**Gaps:**
- **T1:** there is no pre-start resolution step, and it does not warn that `-D` is insufficient.
- **T2:** maintenance-excluded archive, restore and preload parameters, and other command-executing parameters, are not named.
- **T4:** abstract sockets, socket directory mode, initdb's trust default and further path parameters are not covered. Step 4 is also phrased as conditional when it applies to essentially every production-like configuration.
- **Vagueness:** "Check all other deployment-specific parameters under the profile" is too open-ended to serve as operator text.

## Reassessment of N1–N5

| Finding | Status |
|---|---|
| **N1** | **Resolved as narrowed.** Effective empty TCP listener is code-held pre-import, with a negative and a mutant kill. Command-line override obligations are in the docstrings and procedure. T1–T4 record the remaining effective-isolation obligations. |
| **N2** | **Resolved.** Both placements refuse before any write. A physical clone witness is used, and both mutants show that laundering succeeds without the guard. C1 independent provenance remains a caller obligation. |
| **N3** | **Resolved.** The local restart-pending positive is accepted. The locality obligation is in the docstrings and the procedure. T4 notes it is the normal case; T5 covers the branch spy. |
| **N4** | **Resolved.** Single-leaf edits on the real normalized row. |
| **N5** | **Resolved.** Three precise single-clause mutants, all killed. The context test uses real backend-versus-startup divergence. Limits are recorded as Gate A items (parse scope, other-database refusals, mixed-case join, `lc_messages` transaction, double read, probe omission, catalog exclusions). The mixed-case limit has no behavioural effect, because a non-postmaster error row refuses whether its context is `user` or NULL. Event-trigger positive added. |

**Guard changes this round.**
- Three new refusals: the capture anchor identifier, the verify anchor identifier and the stage listener.
- The verify-side `anchor_id` query moved earlier, with semantics unchanged.
- No guard was weakened.

## C1–C7

| Finding | Status | Basis and residual |
|---|---|---|
| **C1** | **Narrowed, accepted.** | The N2 guard is in and mutant-killed; locality is stated. Residuals: independent, code-held anchor provenance (Gate A), and the T1 physical source witness (Gate B). |
| **C2** | **Resolved.** | The N4 witnesses are clean. Residuals unchanged: an honest pre-launch anchor, byte-identical replacement, and lexical paths with parent symlinks. |
| **C3** | **Settled and tested.** | The event-trigger positive closes the S5 Low. `pg_catalog` objects and extension members remain Gate A exclusions. |
| **C4** | **Resolved.** | New refusal points, each mutant-killed: anchor cluster (before capture launch, before verify import) and TCP listener (before import). |
| **C5** | **PASS as narrowed.** | Accept the evidence's reading, with these additions: maintenance-excluded names are neither compared nor constrained on anchor or stage (T2); only the stage's listener is code-held (T3); the restart-pending parser branch is the normal path for anchor and stage under production-like files (T4). |
| **C6** | **Recorded limit, unchanged.** | |
| **C7** | **Unchanged.** | The `ORACLE` and role-rules labels correctly stay unchanged, because binding fields and digest encoding did not change. `_time` and older-binary v4 handling remain limits. |

**F15-02.** Carried forward unchanged to Gate A. I agree with the evidence: this is a carry-forward for any profile that admits post-archive direct capture. It is not a new Serious Challenge against this delta or against ratified D3 0.3.

## What I examined and did not execute

**Examined:**
- the exact executable and test delta, and the record delta;
- the full current `upgrade`, `upgrade_capture`, `upgrade_roles`, `upgrade_source`, `upgrade_custody`, `upgrade_image`, `upgrade_log`, `canonical`, `test_upgrade_image`, `test_upgrade_source`, `pgcluster` and `tests/__main__`;
- the excerpts from `archive`, `backup`, `crypto`, `daemon`, `restore`, `objectstore`, `base`, `test_backup`, `test_restore` and `test_migration_contract`;
- the D3 0.3 ratification, disposition and proposal excerpts;
- the D4 0.15 excerpts, F15-02 and the 0.15 disposition;
- the prior review and disposition;
- the procedure supplement and the evidence record;
- all eight log bodies;
- both runner sources.

**Accepted as reported, not verified:**
- 42/42 image tests and 117/117 affected tests on Python 3.12.16 and PostgreSQL 16.15;
- the six mutant outcomes;
- the claim that `git diff --check` passed;
- every digest, including the packet's own.

**Not executed, owed:**
- T1:
  - (a) the pre-start resolution step in the procedure;
  - (b) the source physical witness, recorded and rechecked (Gate B);
- T2: the anchor and stage maintenance-setting refusal, with a real `archive_mode=on` negative;
- T3: the anchor listener refusal, with a negative;
- T4: the procedure amendments, and optionally the `pg_settings.source` check;
- T5: the docstring wording, the TCP-mode note, the N3 branch spy, the runner digest in the mutant logs and the README rows;
- any actual TCP bind, production peer or authentication check, or qualification of storage, custody, capacity, migration or exchange.