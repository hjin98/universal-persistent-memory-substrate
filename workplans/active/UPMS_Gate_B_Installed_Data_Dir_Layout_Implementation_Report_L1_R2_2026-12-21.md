# UPMS Gate B installed data-directory layout r5 · Round L1 R2

21 December 2026 · SSDP 7.2.1 · D4 fixture repair candidate

## Binding

The input is the disposable export identified as `aef1190` in the brief. The file digests below bind the observed bytes. The behavioral authority is ratified layout r5 §§3–6, in particular §4.6, NI-6 and NI-8, and the ratification's fixture and qualification scope. The recheck names `d221d0a` as its reviewed R1 subject.

| Input | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md` | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md` | `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8` |
| `review-evidence/L1b-review.md` | `f2f8176a2c9aba63ba1c7b5eb75c7cce9debe074425679c8808e03f602c3fa9d` |

## Outcomes

### F-L1b-01 · Repaired before endpoint lock acquisition

`gateb_entry.require_external_socket_parent` uses the absolute path, lexical containment and resolved containment checks shared with full endpoint validation. It checks only the configured socket's parent. The explicit reconciler calls it through `upgrade._gate_b_endpoints`. Service start uses the enrollment result from `gateb_entry.route` to invoke the same check before the cutover and lease acquisitions. An unenrolled startup follows its existing branch.

Each row below exercises `stage/s`, a missing parent at `stage/run/s`, a parent link into stage and a parent spelled under stage that resolves outside it. Each case requires `target_allocation_unproved`, zero calls to endpoint acquisition and identical directory entries, including absence of the missing parent. The positive controls use the off-allocation socket and a backup symlink into stage. The negative cases change the configured socket and use fixture-only links to distinguish written and resolved placement. Tests also compare the relevant durable stores and keep the expected downstream transition in the positive control.

| Route | Witness and positive effect |
|---|---|
| Explicit supervisor-first policy | `EnrolledHost.test_layout_supervisor_policy_keeps_its_anchor_with_aliased_backup` records the supervisor witness and preserves the preparation ledger. |
| Explicit owner-first policy | `EnrolledHost.test_layout_owner_policy_keeps_its_anchor_with_aliased_backup_and_unknown_stage` records the exact owner-first witness and preserves the preparation ledger. |
| Automatic supervisor-first policy | `Enablement.test_W24a_automatic_policy_before_readiness_and_ordinary` records the supervisor witness and holds before postmaster classification. |
| Automatic owner-first policy | `Enablement.test_W24b_automatic_owner_first_witness_and_projection` records the owner-first witness, which the owner STUB then projects. |
| Explicit and automatic restricted dispositions | `DispositionHost.test_SC1_boot3_projects_exact_disposition_then_owner_publishes_readiness` projects the same exact owner disposition through each entry. On automatic start the projection is followed by `gate_b_reconciliation_advanced` before postmaster classification. |

The focused check depends on path placement alone. The full observer still validates all configured endpoints and the device rule. The entry hooks stay in their existing positions because a common name would still leave two call sites and the mapped fallback's full check.

### F-L1b-02 · Evidence added

- `test_layout_startup_in_process_refuses_aliased_backup` exercises `daemon.main` through real enrolled in-process admission. The fixture supplies the running-postmaster classification and stops at the run boundary. A normal backup reaches that boundary. The linked backup gives `target_allocation_unproved` before it.
- `test_layout_mapped_fallback_checks_backup_before_endpoint_locks` uses absent readiness and mapped scratch. A normal backup projects the disposition. With the stores reset, a linked backup gives the same refusal before either endpoint acquisition.
- The inventory table in `tests/test_gateb_layout.py` calls `check_live_inventory` directly on open directory descriptors. Every perturbation has its own passing tree. Ownership and device differences are supplied at the descriptor metadata read. The tokenizer test feeds small fixed bytes and supplies their expected hash, then changes only the bytes. The link count, names and mode cases use real filesystem entries.
- The final-listing test inserts an entry immediately after the first listing, independently for live and PGDATA. A separate test supplies a valid PGDATA tree under a different pin. The capture test moves the held PGDATA directory after its matching child stat and before the parent stat. Each test also exercises the passing control.

F-L1-02 has positive controls for the two incident origins and both restricted-disposition entries. F-L1-01 and the sparse-file predicate are outside this repair's scope. The owner STUB hash pin and shared inventory code are identical to the input in the delivered tree.

## Verification

Runs used Python 3.12.16 and PostgreSQL 16.15 from the supplied environment, `nice -n 19 python -m tests`, `PYTHONPATH=src:.`, and the environment's bin for `PATH` and `UPMS_PG_BIN`. A private mount namespace mapped short temp paths to per-run directories under `scratch/`. The Unix socket probe passed, so PostgreSQL fixture runs used Unix sockets. Owner invocation used the fixture STUB. The launcher allowed at most three concurrent suite processes.

| Module | Passed | Failed | Skipped |
|---|---:|---:|---:|
| `tests.test_gateb_layout` | 4 | 0 | 0 |
| `tests.test_gateb_integration` | 46 | 0 | 0 |
| `tests.test_gateb_routing` | 66 | 0 | 0 |
| `tests.test_gateb_enablement` | 14 | 0 | 0 |
| `tests.test_gateb_upgrade` | 55 | 0 | 0 |
| `tests.test_daemon` | 34 | 0 | 0 |

The six final module runs passed **219 tests**. The focused replay of the two explicit policy witnesses also passed both tests. Each final module run, the focused replay and each mutation run reported zero real-host probes.

## Single-edit mutation campaign

The final unmutated selection first passed 6 tests. Each mutant was derived from a fresh restoration of the R2 product bytes in one disposable copy and run against one named test. The 12 edits to `instance_layout.py` each had the matching `LAYOUT_SHA256` in the copied owner STUB. All 15 runs reached a test assertion failure and emitted the fixture sentinel. The one directory-metadata edit disables its combined guard and has three independently discriminating subcases.

| Edit removed | Test that kills the edit |
|---|---|
| 1 · External-endpoint check in `_require_configured_live` | `test_layout_startup_in_process_refuses_aliased_backup`. The linked-backup start reaches the run boundary. |
| 2 · External-endpoint check before locks in the readiness-absent mapped fallback | `test_layout_mapped_fallback_checks_backup_before_endpoint_locks`. A later refusal still occurs and the endpoint acquisition spy records a call. |
| 3 · Directory UID, device and mode guard | `test_inventory_rules_reject_one_change_from_a_passing_tree`, directory owner, directory device and directory mode subcases. |
| 4 · Exact `kms.json` mode | Same table test, key file mode. |
| 5 · `pg.log` link count | Same table test, pg.log link count. |
| 6 · Tokenizer digest comparison | Same table test, tokenizer digest. |
| 7 · Credential name set | Same table test, credential name. |
| 8 · Exact credential mode | Same table test, credential mode. |
| 9 · Object shard prefix match | Same table test, object shard prefix. |
| 10 · Staged-object filename grammar | Same table test, staged object name. |
| 11 · Empty `pg_tblspc` | Same table test, nonempty tablespace directory. |
| 12 · Group and world write prohibition | Same table test, group write and world write subcases. |
| 13 · Final inventory re-listing | `test_inventory_relists_both_roots`, both live and PGDATA subcases. |
| 14 · Held PGDATA pin matches the live child | `test_inventory_requires_pg_pin_to_name_the_live_child`. |
| 15 · Capture role matches PGDATA's parent | `test_capture_identity_rechecks_pg_parent`. |

## Material findings and scope of realized evidence

The repair addresses F-L1b-01 and adds discriminating evidence for F-L1b-02. Mutation 2 confirmed the review's distinction between pre-lock refusal and a later refusal after acquisition. Mutation 1 established that the chosen fixture reaches the run boundary when the full placement check is removed. The first focused test run had a setup error because its synthetic config was a `SimpleNamespace`. The first full upgrade run and first mutation baseline exposed the second fixture issue, a persistent ledger lease after the passing projection. The final test uses the fixture's config type and takes its negative comparison snapshot after the passing projection and restoration of the ledger. No sub-agents or other models were launched. This round raised no new Serious Challenge.

Yes, this work reviewed the R1 recheck and ran realized fixture evidence for a D4 review. The evidence covers the exact pre-lock refusal and store behavior, policy and disposition controls, live inventory grammar and capture identity under the listed perturbations, and the regressions exercised by the named modules. Materiality was whether an effect occurred early, its refusal or admission changed, a record changed, or an in-scope guard could disappear with its evidence still green. The exact refusal in daemon tests is observed at the typed refusal boundary and the startup return is asserted. The tests use synthetic allocation and project observations, and standalone layout witnesses use controlled descriptor metadata and scripted races. The inherited sparse cases run as part of the requested integration module.

The material areas outside this envelope include actual installed enrollment, real-host LUKS and mount topology, kernel quota and capacity qualification, positive installed READER, writable and terminal mirror sessions, corrected publication, live system crash and reboot qualification, and the parallel sparse-file change. The fixture outcomes support review of this repair under the existing holds. The supplied recheck's full integration result is a placeholder, so the module counts here come from this turn's runs.

## Variants and lineage

One product repair was exercised after inspection of the supplied export. The selection criterion was the r5 path and effect order, the exact refusal and the successful restricted controls. The local evidence had three test revisions. The first focused revision passed 5 of 6 tests with one config-construction error. The next used the right config type and the completed entry harness, with 54 of 55 upgrade tests passing and 5 of 6 mutation-baseline tests passing. Both failures on that revision came from the same ledger-lease snapshot assumption. The third revision snapshots the warmed fixture and retains the original refusal and acquisition oracles. The full affected upgrade module was rerun on that revision. The final fixture correction changed only the mapped-fallback test body. The other suites use identical imported helpers across that correction.

The 15 serial counterfactual edits were chosen from the L1b recheck and were each compared to the final unmutated fixture controls. Selection used the exact test assertion reached after the intended guard was removed. The targeted tests served as discriminators, with no held-out evaluation. These counts describe this turn. The earlier L1 and R1 experiments and the recheck's 22 edits are inherited evidence, with lineage described in those records.

The session loaded the required implementation skill file from the installed `~/.codex` skill directory. Follow-up specification reading used the repository skill copy.

## File digests

| File | Input SHA-256 | R2 SHA-256 |
|---|---|---|
| `src/upms/daemon.py` | `15dfcfc58aad742a18f24109341a5c7edd84adb17f2d9275f8d2c81d68e5eb43` | `9279eda55735c47e92b89c30865d5b5e9bf392a8fb063f455054ba70d94b176e` |
| `src/upms/gateb_entry.py` | `0466380e7138db26c5f5016d7c907696eb2ddba57b0894bfd9cdf0483a64744a` | `bac5053ddea1ff2e2c822a6f1a8f584ac8cde25cf734ee443d69147bba60b4ff` |
| `src/upms/upgrade.py` | `2a04663129e0eba164df5508fae863c9a57bdeda27f6012891ec486d89293a44` | `7cc48208540b5b4b1dce7da1ba3a33c0eeb75fc811747babf7aa7f7848fe5d0a` |
| `tests/test_gateb_enablement.py` | `013929d9a0c5bdb6a8210b41c82ee5c6667ffa94ec1d8e65eb96e0a28decb644` | `14d76eda103f69e4b1dee8a044c3e60131ad0d676d663b76f5851b29524fd8af` |
| `tests/test_gateb_integration.py` | `ab2ea5291d93676ca564a70e638d6ec6d50d136ac7999933596369858a999628` | `c1cc2dff2b13d2994d2e8724a508fcdcb5a205c7a975dfcf10777193da6ee7c5` |
| `tests/test_gateb_layout.py` | New file | `056e89aafc815528ed9394757b9733c318d17f4e1f0eac1db25db5d8667ce70a` |
| `tests/test_gateb_upgrade.py` | `81022a7bf707cde668daf61004763d76127badc6553163d164802a4dddac19bb` | `ee8cc4573b895508c285ee61e8daae5290d63224b914ba4a6e1ca59d89f687e3` |
| `UPMS_Gate_B_Installed_Data_Dir_Layout_Implementation_Report_L1_R2_2026-12-21.md` | New file | Delivered separately with the report link |

The protected files and `workplans/README.md` matched their input digests.
