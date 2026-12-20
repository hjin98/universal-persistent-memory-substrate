# UPMS Gate B: delta review of B-0d r4 and the B-3 glue amendment r3

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Reviewer** Claude (Anthropic), Opus 5.5. Cross-family review. The author is GPT-6.2 Sol (Codex). I wrote none of the subject. · **Mode** Independent D4 review under the software-design Independent Review contract.

R is the repository root. S is `R/.dev/wip/i16c/snap-b3r3`, an export of commit `e13f8ff` on branch `upms-increment-16c-merged`. I checked that every tracked file in S has the blob of `e13f8ff` (the one apparent difference is a committed symlink). I edited nothing in S or in the live worktree and made no git writes. My scratch copies and logs are under `R/.dev/wip/i16c/review-b0dr4-b3r3/`.

## Verdicts

| Part | Verdict |
|---|---|
| B-0d r4 (amendment, design, report) | **PASS with repairs.** F-R-05 and F-R-06 are closed. One Low text repair (F-R4-05). It can be made at ratification or carried. B-0d r4 is ready for owner ratification on its own. |
| B-3 glue r3 (amendment, staging manifest r3, report r3) | **NO-PASS.** By its own disposition F-R-01 (High) is still open: no enrolled E24 caller and no key-free creating process. The owner has since chosen a launch helper for B-3 r4. SC-R4-1 and F-R4-01 must also be resolved in r4. Most r3 mechanism parts are sound and can carry forward. |

New findings: one SERIOUS CHALLENGE (SC-R4-1), 1 Medium (F-R4-01), 5 Low (F-R4-02 to F-R4-06). Carried from the joint review and still open: F-R-01 (High), F-R-04 (to B-3 real procfs), MX4 under F-R-07, F-R-10 (to L-act).

## SERIOUS CHALLENGE

### SC-R4-1 · The anchor cluster is a plaintext sink and a child that no Gate B text covers

**Route to:** the product owner as owner of 0.42 §B3, and the D4 E24 owner under C2 F-launch. It is an input to the B-3 r4 helper design. It does not block B-0d r4.

**What the code does.** The E24 capture and verification use three PostgreSQL clusters, not two. Besides the source and the verification cluster there is the "anchor": "an empty isolated database built by the known migrations in an independent cluster, then loaded through archive.test_restore's data-only path" (`src/upms/upgrade_capture.py:208-216`). `archive.test_restore` (`src/upms/archive.py:1004-1028`) takes a `Validated` archive, which carries the owner recovery identity (`archive.py:994`). It decrypts the ordinary archive and runs `pg_restore --data-only` into the anchor. So the anchor holds decrypted archive rows. The capture compares source rows with anchor rows table by table (`src/upms/upgrade_source.py:252-271`, `:340-356`) and dumps the anchor schema (`upgrade_capture.py:280`). Verification uses it too (`upgrade_capture.py:406-409`).

**What the authority says.** 0.42 §B3.2 "Scope" lists the children the rule governs: "readers, decompressor, verification cluster, diagnostic and status tools, and the source postmaster". §B3 item 2 lists the bound sinks of decrypted content. Neither names the anchor or decrypted ordinary-archive content. C2, R13 r7, producer contracts r8 and the witness table r7 do not mention it. B-3 r3 rule 4 binds "both postmaster starts". The E24 decision says the helper creates "the source and verification postmasters and the client programs".

**Failure scenario.** B-3 r4 designs the helper for the two named postmasters and their clients. The anchor is then started by the caller as in 16c, on an unbound data directory, from a process that holds the recovery identity, with its `pg_restore` born from that process. That breaks §B3.1 (no child input holds the recovery key), §B3.2 requirement 2 and the sink rule, and nothing in the record would show it.

**What is needed.** The owner decides one of:
- (a) the anchor is an allocation-using child. It lives in a named class (most naturally `scratch:verify`, as a second verification-class destination). The helper creates its postmaster, the `test_restore` `pg_restore` and the anchor schema dump. R13 gets its destination name and sidecar rule. Its decryption runs in the key holder and reaches the anchor only through a pipe.
- (b) the anchor is out of Gate B scope, with the reason recorded and with the capture redesigned not to need decrypted archive rows outside a bound sink.

## Findings

### F-R4-01 · Medium · The source memory term is a whole-table sort, not catalog size

**Where.** `src/upms/upgrade_source.py:264-270` (`verify_starting_cut`: `SELECT to_jsonb(t)::text COLLATE "C" FROM canonical.<table> ... ORDER BY 1` for every canonical table). `src/upms/upgrade_capture.py:82-83` (`logical_digest`: the same shape for every table in four schemas). `src/upms/gateb_b3_workload.py:25-31` (`work_mem=4MB`, `hash_mem_multiplier=1`). B-3 r3 rule 5. Also the integrating session's capacity draft `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r1_2026-12-19.md` §6.1 (R_max: "source query memory grows with the catalog") and §6.3.

**Failure scenario.** Both queries sort the full JSON text of each table. No index can supply that order, so PostgreSQL sorts in memory up to `work_mem` and then writes a temporary file. Under `temp_file_limit=0` that write refuses the capture. So capture succeeds only if the largest table's sorted text, with sort overhead (roughly 1.5 to 2 times the text), fits in `work_mem`. A canonical table of 20,000 rows at 1 KiB of JSON each needs about 30 to 40 MiB. It refuses at 4 MiB. At the draft's L_max of 1 GiB a single table can hold hundreds of MiB, which also refuses at 64 MiB. The fixtures cannot show this; their tables are tiny. Point 3 at B-5b would then fail as a qualification failure, late. The same full-table sorts run on the verification side (`logical_digest(stage)`, `upgrade_capture.py:472`, and `verify_starting_cut(stage, ...)`), where they spill into `scratch:verify`. That spill is allowed, but it is a `scratch:verify` capacity term (k_V) the draft does not count.

**Repair.** Route to the E24 capture owner (D4) and the pilot profile owner. Choose one:
- State a per-table bound in the profile (largest table's sorted text bytes, T_max, read at admission with a non-sorting aggregate such as `sum(octet_length(to_jsonb(t)::text))`). Set source `work_mem` to at least about 2 × T_max, with a stated memory budget. Refuse admission above it.
- Or change both digests to a deterministic order that needs no sort (for example primary-key index order, with a check that the plan has no Sort node), or to an order-independent digest. Both sides use the same functions, so the binding stays symmetric. This is a D4 change to the capture and verification pair.

Either way add the verification-side spill to k_V. Keep `work_mem` marked as a proposed default until then. See also the answer on F-R-03.

### F-R4-02 · Low · The last-use sample still holds on unrelated privilege changes and on an exit race

**Where.** `src/upms/gateb_b3_glue.py:416` (UIDs re-read inside one observation for every task) and `:477-480` (UIDs compared across samples for every task present in both). `_read` at `:323-331`.

**Failure scenario.** The UID comparison applies to every stable task, including tasks of unrelated accounts. A normal host drops privileges all the time: cron forks as root and then calls `setuid` to the job's user; `sshd`, `sudo` and systemd do the same. If any such task changes UIDs between the two samples, the sample holds. Separately, if an unrelated task exits between `open` and `read` of its `stat` or `status`, the kernel returns `ESRCH`. That raises `ProcessLookupError`, not `FileNotFoundError`, so it holds too. Both fail closed. Both are liveness defects within the 10-second close cutoff, which allows no retry.

**Repair.** Hold on a UID change only if the service UID (or the observer) is in the before or the after tuple. A task that becomes or stops being a service task is still caught, the second also by the scoped-list comparison. Treat `ProcessLookupError` on an out-of-scope task like `FileNotFoundError`. Add a synthetic test for a root-to-other-user change that passes and a root-to-service change that holds. Measure both at B-3 on real procfs, as F-R-04 already requires.

### F-R4-03 · Low · Several new guards have no test that fails when they are removed

**Evidence.** I ran 15 single-edit mutants against `tests.test_gateb_b0d tests.test_gateb_b3_glue` (77 tests, PostgreSQL cases skipped in my sandbox):

| Mutant | Guard removed | Result |
|---|---|---|
| MY1 | UID drift across samples (`gateb_b3_glue.py:479`) | killed |
| MY2 | S observer holds on another service task (`_observe_refs`, `gateb_b3_glue.py:423-425`) | killed |
| MY3 | one port per socket directory (`gateb_recovery.py`, `len(ports) <= 1`) | **survived** |
| MY4 | sidecar child device, owner and link count | **survived** |
| MY5 | sidecar child type and mode | **survived** |
| MY6 | socket directory only at the verification root (`_classify`) | killed |
| MY7 | UID re-read inside one observation (`gateb_b3_glue.py:416`) | **survived** |
| MY8 | scoped task list equal across samples | killed |
| MY9 | `admit_source_catalog(source)` in `capture_prepared` (`upgrade_capture.py:246`) | survived here; PostgreSQL needed |
| MY10 | settings recheck before `pg_dump` in `E24Launch.start_dump` | survived here; PostgreSQL needed |
| MY11 | verification destination name grammar in `PostgresEndpoint` | **survived** |
| MY12 | socket directory identity stable within one endpoint | **survived** |
| MY13 | `pg_proc.proconfig` branch of the catalog refusal | survived here; PostgreSQL needed |
| MY14 | legacy seal recheck in `Acquisition.check` (old MX3) | killed |
| MY15 | peer PID and UID check in `PostgresEndpoint.connect` | survived here; PostgreSQL needed |

MY3, MY4, MY5, MY7, MY11 and MY12 need no PostgreSQL. No test exercises them. For MY9, no test in `tests/test_upgrade_image.py` seeds a spill setting on the capture path; the catalog refusal is tested only through the B-3 endpoint (`check_source_catalog_refusals`). I expect MY9 and MY10 to survive under PostgreSQL too, and MY13 to be killed by the function case.

**Repair.** Add negatives for MY3, MY4, MY5, MY7, MY11 and MY12 (all synthetic). Add one `capture_prepared` case with `ALTER ROLE ... SET temp_file_limit = -1` that must refuse with the catalog reason. Add an `E24Launch.start_dump` case where the source session's settings drift. Run the PostgreSQL leg with the command under Evidence.

### F-R4-04 · Low · The source-path inventory test is shallow

**Where.** `tests/test_gateb_b3_glue.py:500-517` (`test_capture_source_session_and_program_inventory`).

**Failure scenario.** The test parses only the body of `capture_prepared` and matches callee names literally. A new session opened inside `upgrade_source.verify_starting_cut`, `upgrade_roles.role_database_digest`, `logical_digest` or `_catalog_digest`, or through an alias, would not fail it. The clarification asks that "every SQL session and program ... against the source is enumerated and bound". The defence in depth (server command line plus catalog refusal) limits the harm, so this is Low.

**Repair.** Count actual source connections in the PostgreSQL capture fixture: run the source with `log_connections=on` and require the logged connections to be exactly the direct session and the two `pg_dump` sessions. Or walk the call graph reachable from `capture_prepared` inside `upms`.

### F-R4-05 · Low · B-0d r4's helper caller list omits the owner tool; rule 1 omits `provision-b0d`

**Where.** B-0d r4 amendment and design change maps, row F-R-06. `ops-draft/upms-luks.sh:404-405` (`self.b0d.acquire(..., verifier=self.verify_readiness)`), `:1683-1684` (`helper.observe_readiness(...)` on the B-0d module after the seal), `:411-412` (`provision-b0d`, which requires `STUB`).

**Failure scenario.** The row says `acquire(verifier=…)` "carries the host and entry verifier" and lists `observe_readiness` callers as host, adapter, entry and upgrade. The owner tool uses both. Replacement rule 1 lists the post-seal owner actions but is silent on `provision-b0d`, the one pre-seal action that writes B-0d names. A reader of the ratified text could not tell that it is fixture-only.

**Repair.** Add the owner tool to both caller lists. Add one sentence to rule 1: "`provision-b0d` exists only in the fixture build and refuses in the installed tool."

### F-R4-06 · Low · The maintenance overrides still leave a standby start open

**Where.** `src/upms/gateb_b3_workload.py:32-36` (`MAINTENANCE_SETTINGS`). Legacy admission `require_clean_image_source` in `upgrade.py`.

**Failure scenario.** F-R-08 is closed for the five command settings. But `primary_conninfo` and `primary_slot_name` still come from instance configuration. With a stray `standby.signal` and an operator-left `primary_conninfo`, the source postmaster would start a WAL receiver over TCP and could replay WAL into the live data directory. The `pg_is_in_recovery()` refusal comes only after that. Today the legacy admission refuses signal files, and the installed path is held. `E24Launch` has no signal-file check of its own. Socket decision point 5 forbids TCP for E24.

**Repair.** Add `primary_conninfo=` and `primary_slot_name=` to `MAINTENANCE_SETTINGS`, or bind the signal-file refusal under the pins in the B-3 caller.

## Answers

### 1. B-0d r4

- **F-R-05: closed.** The replacement rule 1 says what I asked: enrolled entries and the owner tool import the helper; they select it only after the exact seal; switch, selector and inner gate keep protected paths closed; after the seal only `status`, `authorize` and `activate` run, each under its existing checks; the allocation layout is kept.
- **Exact and consistent with the code.** The B-0d code is byte-identical to r3. Selection: `gateb_entry._uses_successor_locks` and the owner tool test mode `000` as a cheap pre-check. Then `Namespace.observe` and `acquire` require the exact seal (`_legacy_sealed`: owner UID and GID, regular file, one link, mode 0). A near-seal refuses; it never falls back to the legacy lock. `daemon.runtime_lock` refuses under B-0d (`protected_transaction_held_by_b0d`). The owner tool holds every action but the three after the seal (`upms-luks.sh:418-419`). The held-acquisition seal test exists and my MY14 (the old MX3) is killed by it.
- **Safe.** Yes. The rule permits only imports and a seal-gated selection. It grants no installed permit.
- **F-R-06: closed,** with the owner-tool omission in F-R4-05.
- **Hash bindings.** All match S: amendment 31 rows, design 19, report 18.
- **Ready for ratification on its own:** yes. F-R4-05 is a text repair. F-R-07's MX4 (cross-UID) and F-R-10 (identity at L-act) are carried honestly.

### 2. B-3 r3 dispositions

| Finding | Codex | My judgment |
|---|---|---|
| F-R-01 High | Open | **Correct and honest.** The fixture `E24Launch` runs both postmasters and the generated clients under one supervisor and checks the peer PID. The installed handoff is held. Add the anchor (SC-R4-1) to the open list. |
| F-R-02 Medium | Closed for packet and predecessor | **Closed, with Low test gaps.** Paths: in `capture_prepared` the direct session, the source catalog dump and the data dump are the only source sessions. The helpers use the passed session. No UPMS code sets a spill setting (I searched `src` for `SET`, `set_config`, `ALTER ROLE/DATABASE/SYSTEM` and the setting names; none hit). Catalog refusal: reads `pg_db_role_setting` for all roles and databases and `pg_proc.proconfig` in the connected database. It is a `SELECT` in a read-only session, and the PostgreSQL test checks that the catalog is unchanged. It is stricter than the clarification (it adds `hash_mem_multiplier` and the parallel settings); UPMS's own schema sets none of them, so no false refusal. Unlisted path test: exists but is shallow (F-R4-04). The capture-path catalog refusal is untested (F-R4-03, MY9). Small note: the B-3 data dump packet uses `--compress=none` and the legacy capture uses default compression. B-3 r4 should pick one. |
| F-R-03 Medium | Closed as proposed default | **Mechanism closed; value open** (F-R4-01). Settings are on the command line and in client options, read back before each phase, parallel workers off. See the advice below. |
| F-R-04 Medium | Carried to B-3 | **Honest.** The scoped double sample now tolerates unrelated process starts and exits, and it still catches a new service task, a service task's reference (O) and any other service task when S samples (MY1, MY2, MY8 killed). Residual: unrelated privilege drops and an `ESRCH` race still hold (F-R4-02). The within-observation UID re-read is untested (MY7). |
| F-R-05, F-R-06 | Closed in B-0d r4 | Agree (question 1). |
| F-R-07 Low | Carried to B-3 | **Honest.** Codex's MX1, MX2, MX3 and MX5 are killed (I re-confirmed MX3 as MY14). MX4 needs separate UIDs. New untested guards: F-R4-03. |
| F-R-08 Low | Closed | **Closed for the five commands.** Residual standby path: F-R4-06. |
| F-R-09 Low | Closed by narrowed rule | **Agree.** Rule 3 now claims only the static closure; NSS and loader policy go to the host owner, stated plainly. |
| F-R-10 Low | Carried to L-act | **Agree.** B-0d r4 names the L-act owner. |
| SC-R-1 | Resolved by owner clarification | **Agree.** Rule 5 now puts full-bound capture at B-5b and L3. |

**F-R-03 advice (the profile owner decides).** Between Codex's 4 MiB with multiplier 1 and the capacity draft's 64 MiB with multiplier 2, the draft is better justified, but neither value is derived from the actual workload.
- A too-small value buys no safety. Under the no-spill rule its only effect is a refusal, which at B-5b or L3 is a qualification failure.
- The cost of a larger value is small. `work_mem` is a cap per sort or hash node, not an allocation. With parallel workers off, the source runs one ordered cursor at a time in the direct session plus two `pg_dump` sessions whose catalog queries are small. At 64 MiB and multiplier 2 the realistic peak is well under 1 GiB, about 1 to 2 % of 62 GiB. With no swap, memory is used only if the data needs it, and an out-of-memory kill fails closed.
- PostgreSQL 15 and later ship `hash_mem_multiplier = 2`. So Codex's "stock setting" reasoning holds for `work_mem` 4 MiB but not for multiplier 1, which is below stock.
- But the binding term is the largest table's in-memory sort (F-R4-01). At the draft's L_max of 1 GiB that can exceed 64 MiB. The draft's statement that source memory "grows with the catalog" (R_max) misses it. I recommend the profile derive `work_mem` from a per-table bound, or that E24 remove the sorts.

### 3. Codex's R13 socket-sidecar challenge

**The challenge is sound.** Without a T-5 entry, the first postmaster start leaves `source-socket` or `verify-socket` at the verification root and the next inventory holds on an unclassifiable name.

**The proposal is exact and minimal.** It adds two names to one T-5 row and one paragraph. It does not touch copy destinations, formats or model fields.

**It is safe, and the code matches it.**
- Recognized only at the verification root. `_classify` refuses the names at any other root with `recovery_copy_at_wrong_root` (MY6 killed). The names are also reserved in `live`, so they hold there.
- Holds on unknown content. Only `pg_hba.conf`, `.s.PGSQL.<port>` and `.s.PGSQL.<port>.lock` are allowed. Each is checked by `lstat` for exact type and mode, same device, same owner, one link. Ports are canonical, 1 to 65535, at most one per directory. The enumeration and the directory identity are re-read. Sockets are never opened. An unknown child holds (tested).
- Grants no cleanup or identity. A recognized directory is skipped (`continue`), never added to copies, and carries no attempt number.

Three of these checks have no test (MY3, MY4, MY5; F-R4-03).

**Two small text repairs before ratification.**
- The paragraph says "the service UID". The code compares with the observer's effective UID, as the rest of the R13 inventory does. Say "the observing supervisor's UID, which is the service account", or compare with the configured account once F-R-10 lands.
- "Its presence grants no reuse" should become testable: "Creation is an exclusive `mkdir`; an existing directory holds until the separately authorized scratch removal."

**Ready to ratify with B-3:** yes, with those two edits. Ratify it with B-3 r4, not with r3, because r4 brings the provisioning that creates the directories.

### 4. Key-free launch

**r3 keeps the installed handoff held and claims no key-free creation.** `gateb_entry.reader_handoff` is unchanged and still refuses. No production caller uses `E24Launch` or `capture_prepared`. Rule 8 says the producer and its witness "remain open at F-R-01". The report says the fixture `key_absent` callback is fixture-only and proves dispatch and supervisor lifetime only. Moving the two KMS reads after source admission is described correctly as insufficient. The r3 records predate the E24 decision and do not bind it. B-3 r4 must bind `UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` (SHA-256 `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0`).

**Where key material reaches the creating process in r3.**

| Caller | Key material in the process | Children it creates |
|---|---|---|
| `upgrade_capture.capture_prepared` (`:201-345`) | `kit.recovery_identity`; `selected: archive.Validated`, which carries the recovery identity (`archive.py:994`); `reader: Committer` with the request key derived from the log key and the `kms` handle; after `:263-274` the log key, the signing key and `keys`, the plaintext scope keys and log key in JSON | status and configuration probes in `server.require_clean_image_source` (`pg_controldata`, `config_value`, `pg_status`); source postmaster (`server.launch`, `upgrade.py:311`, a fork of the Python process); catalog `pg_dump` for source and anchor (`:110`); data `pg_dump` (`:302`) |
| `upgrade_capture.verify_prepared` (`:383-`) | `kit`; `selected`; the decrypted image (`open_verified(..., kit=kit)`); plaintext scope keys and log key from the `keys` part; a new `LocalKeyStore` with imported scope keys; a `Committer` with the derived request key | `pg_restore` in `_restore_database` (`:352-356`); the verification postmaster is started by the unbound caller |
| `archive.test_restore` (anchor load, `archive.py:1004-1028`) | `Validated` with the recovery identity; decrypted archive bytes | `pg_restore --data-only` into the anchor; the anchor postmaster is started by the unbound caller (SC-R4-1) |
| `upgrade.Server` (`launch`, `_control_field`, `config_value`, `_cluster_status`) | whatever its caller holds | the legacy probes Codex lists as still outside the launcher |
| `gateb_b3_glue.E24Launch` and `DraftSupervisor.start_postgres` | none in the fixture; `key_absent` is a stub | both postmasters, `pg_dump`, `pg_restore` |

**What B-3 r4's helper must bind** to meet §B3.2 requirement 2 ("From creation onward, no child holds ... a copy of a live recovery key") and §B3.1 (no recovery key in any child input except the bound unwrap call):

1. **Start order.** The helper is a fresh `exec`, not a fork, made before the supervisor loads a kit, validates an archive, opens KMS or builds a `Committer`. Its environment and inherited descriptors are explicit and contain no KMS path or secret. Name the module set it imports.
2. **Every creation site above moves into the helper.** Source, verification and anchor postmasters (SC-R4-1); catalog and data `pg_dump`; `pg_restore` for verification and for the anchor load; the status and configuration probes, or a refusal before them. `E24Launch` becomes the helper's object.
3. **The channel.** Only public recipient and verification material, verified pins and exact admission inputs cross into the helper. Data crosses only through pipes the helper creates for the child. State the request format and that the helper refuses any field outside it.
4. **Lock tokens.** State whether the helper borrows the entry's exact held tokens or owns the endpoint, instance and lifecycle exclusions from entry. B-0d refuses a second open of the same lock inode. Say what happens to the children and the locks if the helper dies.
5. **The helper's status under §B3.2.** It holds pins and locks and creates children. Say whether it is part of the supervisor or a child. If it is a child, requirement 2 forbids it to hold the lifecycle lock, a use lock or the endpoint lease. Also say how it is contained (in or outside `upms-alloc`).
6. **Rule 7 conflict.** r3 rule 7 says that when S samples last use, "only the supervisor process may run as the service account". A separate service-account helper makes S's sample hold (the MY2 behaviour). Make the helper the S sampler, make it exit first, or admit its exact PID and descriptors as enumerated exceptions.
7. **Witness.** Per decision point 5: a test with canary key bytes in the key holder that reads the helper's memory, environment and descriptors, and each child's, at every creation, and finds no canary. The real-host check stays at B-3.

### 5. Frozen and committed files, machine paths

No change found between `2f2b246` and `e13f8ff`:
- The frozen model `src/upms/gateb_protocol.py` (`7b1cad41…`) and `tests/test_gateb_protocol.py` (`5f05ed5e…`) are not in the diff.
- The owner tool `ops-draft/upms-luks.sh` (`c6365c3c…`) is not in the diff. The allocation layout is unchanged.
- In `workplans/`, the diff adds eight files and adds rows to `workplans/README.md`. No committed review record or other record changed.
- No file under `ops-draft/` or `tools/` changed, so no L0 kit file changed.
- A search for home-directory and temporary-directory machine paths in all 16 changed and new files returned nothing.

## Evidence

**Executed by me:**
1. `sha256sum` of all 228 hash rows in the six candidate records (B-0d r4: 31, 19, 18; B-3 r3: 59, 43, 58). All match. The five manifest rows under `R/.dev` match from R.
2. A blob-by-blob comparison of S with the `e13f8ff` tree. `git diff --name-status 2f2b246 e13f8ff`, read in full for the five source files and two test files. The machine-path search.
3. `PYTHONPATH=src nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b0d tests.test_gateb_b3_glue` on a copy of S: 77 run, OK, 3 skipped (the PostgreSQL workload cases). Workload and native hashes match the suite log.
4. 15 single-edit mutants, each on a fresh copy (F-R4-03). Driver `R/.dev/wip/i16c/review-b0dr4-b3r3/driver/mutants.py`, results `logs/mutants-run2.out` and `logs/MY*.log`. A first run with a stripped environment failed every mutant on the same socket-fixture setup error. I discarded it (`logs/run1-badenv/`) and reran with the inherited environment.
5. Code reading: the E24 capture, verification and source-cut paths (`upgrade_capture.py`, `upgrade_source.py`, `upgrade_roles.py`, `upgrade.py`), `archive.test_restore` and `Validated`, the B-0d selection in entry, daemon, ledger and owner tool, `gateb_recovery` inventory, `ProcView`. Authority read: 0.42 §B3 and §B5.3, R13 r7 T-5, the four owner records, the capacity draft r1.

**Reused, not re-run by me:**
- The integrating session's suite on S: `R/.dev/logs/b3r3-snap-suite.log` (SHA-256 `b27536a8ad38310a40d9c3ec03f0693e55247445a5dea207bfc8c0833d420fcd`), `.DONE` says `exit=0`. It ran 320 tests in 798 s, OK, no skips, at snapshot `e13f8ff`. It printed the forced-sort refusal with temporary-file size 0 and unchanged verification scratch. The log does not list its modules, so I cannot confirm they are the ten intended.
- Codex's 35-mutant campaign (`R/.dev/runs/s16cb3f/mutation-results.json` `a4e60bea…`, driver `efa37b6a…`): 34 killed, MX4 survived. Codex ran each mutant only against its intended class and the PostgreSQL class.

**Missing:**
- PostgreSQL runs of MY9, MY10, MY13 and MY15. My sandbox cannot create Unix sockets. Command: recreate each mutant copy with the driver (keep the copy by removing its final `rmtree`), then in that copy run
  `PYTHONPATH=src:. UPMS_B3_RELOCATABLE_PG=R/.dev/fixtures/b3-pg-16.15/install UPMS_B3_PATCHELF=R/.dev/fixtures/b3-pg-16.15/tool/bin/patchelf nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue.WorkloadFixture tests.test_upgrade_image`
  with the same PostgreSQL environment the integrating session used for the suite.
- Real procfs, real cgroup, cross-UID locks, the real E24 caller, any key-free witness, any capture at a realistic table size.

## Bound inputs

| File (relative to S unless marked) | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r4_2026-12-19.md` | `f017324436f486ed45e9eb9082e8412eff811bc98c6641f354f20596fe6384bc` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r4_2026-12-19.md` | `ea92887d16fe529bba2bb3408f66b124334daca152c8a24aed3a8363e99a3b4b` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r3_2026-12-19.md` | `84c1ad204f8ad0ae062d9c921ecfd08c11ced802a585672ddf1c46cdd67d797a` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r3_2026-12-19.md` | `bfdf1e69153b3b570de4722e6f586e07d5f3ff822bf9e4bf55ab29a9b0dc9c29` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r3_2026-12-19.md` | `7803deba062ce14f409f28234f18d68f90c54ecbd368ce66c0f5999c88b10a88` |
| `workplans/active/UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` | `f96ede015eeba606055d43dd0996f5ef8a37f659b846502b28488366123b4b2d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `src/upms/gateb_b3_glue.py` | `f0803fd08a3169eccf46ea3c9e759b32ee36cdb6e0a31ba8b7482f326592830d` |
| `src/upms/gateb_b3_workload.py` | `fabc9933fb6d8d214ca8d832d564c79e9f83ffe3725ca85ddb56bfa6e7afa1da` |
| `src/upms/gateb_recovery.py` | `0720c13f5da5b47ad4b0a5ccaa549799ff5be5cfe9a96725dd0e03a45c79f1e0` |
| `src/upms/upgrade.py` | `42c9dbd07654648e69ee88d250463592db217ed224ea8bd12a0caa98972a4b36` |
| `src/upms/upgrade_capture.py` | `d55413018c5c59bc2f3971c2059578d4b0347dd095e0a8763bceb0140a6c2f74` |
| `src/upms/upgrade_source.py` | `f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952` |
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_protocol.py` (frozen) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_b0d.py` | `847eb749e6eacb8fa3186f134e94db130d790b97eeb9d5b2143b693fd7812648` |
| `tests/test_gateb_b3_glue.py` | `cfe017176a8f391794277fdabe8302c106780faf1b25c58b0ba6ea2b3f5f32cd` |
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| R: `.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r1_2026-12-19.md` | `6a5e5e9577cd7c8c50819c76b785262bc4842b5fc74df08e7c133cddc1ce68dd` |
| R: `.dev/runs/s16cb3f/findings.md` (Codex run report; same body as report r3 with run-relative links and a delivery table) | `833d63828c52433351c0f845dc2c9c6cc53ba49b17b1213db51c348e7c62d3f3` |
| R: `.dev/logs/b3r3-snap-suite.log` | `b27536a8ad38310a40d9c3ec03f0693e55247445a5dea207bfc8c0833d420fcd` |
| R: `.dev/wip/i16c/review-b0dr4-b3r3/driver/mutants.py` | `3e7ccdda7849a714aa563a8e2e6d1e137a66a2b94eb8469c614b75eb96ee9015` |

## Required disclosures

**Material findings.** SC-R4-1 and F-R4-01 to F-R4-06 above. I launched no agents. The tools I ran produced the evidence listed under Evidence.

**Realized results and gate evidence.** I ran and reviewed engineering fixture results that bear on Gate B admission: the 77-test pure-Python run and 15 mutants. I reviewed the reused 320-test suite log and Codex's mutation results. I prepared no gate evidence and recorded no acceptance. There are no scientific results.

Null envelope:
- **Examined:** B-0d rule 1 against the selection code; the B-3 source packet and client options; catalog admission; the capture-path session list; the socket sidecar inventory; the scoped last-use sample; where key material sits when children are created; the hash bindings; frozen and committed files.
- **Not examined:** real procfs, cgroup or cross-UID behaviour; any PostgreSQL run of my own; capture at a realistic table size; the verification cluster's and the anchor's actual start code (outside S's callers); production NSS and loader behaviour.

The materiality basis is 0.42 §B3 and §B5.3, C2's B-3 and F-launch rows, R13 r7 T-5 and the four owner records.

**Variants.** I evaluated 15 single-edit mutant variants (MY1 to MY15) plus one unmutated baseline. I chose them before running, one per guard I judged new or untested from reading the code. The criterion was whether the existing suite fails. A first run of all 15 used a stripped environment that broke a shared fixture; it measured nothing about the guards, and I discarded it and reran the same 15 edits unchanged with the inherited environment. There was no selection among variants and no held-out data. They are independent of Codex's 35 mutants, which I reused and did not re-run (MY14 repeats Codex's MX3 edit). I made no other changes after seeing results.
