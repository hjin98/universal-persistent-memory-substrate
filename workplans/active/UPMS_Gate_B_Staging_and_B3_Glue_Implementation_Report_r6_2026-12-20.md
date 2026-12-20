# UPMS Gate B staging and B-3 glue implementation report r6

## Change map

| Finding | Evidence or remaining work |
|---|---|
| F-R6-01 | Add direct guard tests and pinned PostgreSQL negative plans. The campaign table records each variant. |
| F-R6-02 | Test exact-root classification with the owner binding absent and with a synthetic binding. |
| F-R6-03 | Run the suite from a shell with synthetic credential names. Test an unset name still present in the original exec environment. |
| F-R6-04 | Exercise the holder reply timeout, abandoned channel, non-Held exception and post-birth refusal. |
| F-R6-05 | Exercise two independently initialized scratch clusters and inspect both stopped identifiers. Keep installed creation held. |
| F-R6-06 | Route both restore sessions through the checked anchor connection. Walk migration and archive branches in the structural test. |
| F-R6-07 | Exercise a PostgreSQL plan with a hashed select-list subplan. |
| F-R6-08 | Pin a source statement timeout. Account for full-window and per-row lookup proof at B-5b. |
| F-R6-09 | Check live fixture descriptor identities. Leave the actual native post-exec set at installed qualification. |
| F-R6-10 | Exercise sealed-side discovery refusal before listing the target. |
| F-R6-11 | Hold the extraction directory by identity. Test part hash mismatch and verifier early close after the last read. |
| F-R6-12 | Deliver R13 r3 for the exact B-3 binding and wording. |
| F-CAP3-02, F-CAP3-03 | Exercise effective PostgreSQL settings, both restore shapes and separate lock stress controls. |
| F-CAP5-01, F-CAP5-02, F-CAP5-03 | Use 98,304 pages in the proposed bound, run the checkpoint handshake and size the verifier sync deadline. Leave actual capacity qualification open. |

20 December 2026 · SSDP 7.2.1 · Codex · Fixture evidence

## Material findings and owner holds

- **SERIOUS CHALLENGE SC-R4-1.** Contract 0.42 §B3 and the E24 launch decision
  need the owner's choice about the comparison database and archive selection
  in verification scratch. The fixture exercises option (a). The installed
  inventory has no decision hash and refuses the three added names.
- **SERIOUS CHALLENGE SC-R5-INIT.** The pinned PostgreSQL initializer starts
  descendants. Its shell invokes bootstrap backends and the default search
  could find a host program. The fixture pins a resolved shell fingerprint
  and makes the search path an empty package directory. Installed anchor
  and verifier production stays held. The owner still needs to decide
  whether descendant containment supplies sufficient evidence under
  0.42 §B3.2. Route (ii) would need an authorized writer and two distinct
  qualified templates.
- Capacity r5's proposed instance charge was 12.24 MiB above the reviewed
  geometry. The proposed 98,304-page limit gives a 7,624 MiB instance
  budget by the delta check's arithmetic. The limit is carried in the
  draft. An installed stopped walk, live geometry and actual hard quotas
  remain open. No new challenge to the frozen model or ratified B-0d
  mechanism was found in the exercised boundary.
- The fixture initially exposed PostgreSQL's `archive_command` readback
  as `(disabled)` when archiving is off. Command-line argv supplies
  an empty value. Effective checks expect the displayed value.
  The first regression attempts also reached the Unix socket pathname
  limit with long scratch paths. The suite runner holds a short descriptor
  alias to the designated scratch directory. Protected fixture roots
  resolve to their canonical paths.
- B-0d r5 is unnecessary for this glue proposal. All 31 r4 rows match
  their hashes. Installed control-group and quota provisioning will need
  the separate B-0d and owner-tool drafts named by the capacity proposal.

No agent was delegated work. No scientific result or independent review was
produced in this run.

## Engineering results and null envelope

The exercised boundary covers supervisor birth and channel behavior, archive
opening and restore, checked libpq sessions, the ordered v5 oracle,
scratch and source startup and shutdown controls, and the effect of
fixture-local guard faults. Test runs use synthetic data. The sentinel
reports accesses to protected real-host locations. The staged evidence
retains the closed refusal names, fixture stdout, sampled WAL allocations,
lock holder and waiter counts, and the campaign results.

The combined B-3 witness includes 24 named slots, including three postmasters,
two initializer births, and stopped control reads. It verifies the descriptor
identities of stdio, the control socket, holder pidfd, named directory
pins, lifecycle lock and bounded pipe set. The fixture child still has
its parent descriptors at pre-exec observation. The separate native
first-access witness checks its own small exec case. Installed cgroup
placement, cross-UID observations and the real native post-exec descriptor
set remain qualification work.
The witness finds all eight synthetic canaries in the holder and finds
none in the helper or the observed pre-exec child memory.

The anchor fixture paused at each slice and across both restore boundaries.
Each real fixture restore observed three completed checkpoints and sampled
32 MiB of allocated WAL. The timeout and stale-completion controls refuse.
These samples can miss files created and removed between reads. They supply
no bound on buffered work, index-split bursts, or WAL across a slow checkpoint.

The lock fixtures restore schema 44 with rows and indexes. The verifier uses
one complete restore transaction. The anchor migrates first and loads tenant
and canonical data serially. In separate stress controls each cluster serves
eight sessions and holds 5,248 synthetic tags. They observe a waiter and a
relation fast-path promotion, and the ninth session is refused. The stress
counts come after restore. Full-size simultaneous restore peaks, exact
application lock inventory, lock shared-memory sizing and permitted
schedule admission remain to be proven.

The stopped relation walk, source epoch and pruning proof, full capture
window and full-size commit sync need B-5b and L3 evidence. B-5b needs
genuine PREPARED and INVENTORY. The D4 archive owner still owes the
raw-header, component, directory, extension-body, parser and spool limits.
The D4 restore owner still owes a closed verifier table of contents, the
filenode proof and the residual WAL ledger before full-size qualification.
The source statement timeout is a per-statement fixture choice. The verifier's
352-second deadline uses an assumed 8 MiB/s for input and commit sync.
Both need full-bound evidence before installed reliance. Gate C owns actual
in-place, corrected-stage, exchange and retained-original fit before START.
No fixture result supplies that evidence.

## Variant accounting

The campaign traces the 26 prior H and MY controls and the 24 R controls
from the r5 review. It also includes the review's O1, O2 and O3
reconstructions. H11 follows the revised per-operation descriptor count.
MY10 removes both source settings observations at the dump entry because
both now check the same prior guard. The additional literal MY10 removes
only the old observation. The capacity check still refuses, and the
test detects the changed refusal reason. Changed text anchors preserve
each control's intended predicate. Every control uses its own source
copy. The criterion is an executed refusal test failing under the fault.

Development reruns after test failures are repairs on the working candidate.
They reuse the same fixtures. They supply no held-out evidence. The two
initializer routes were considered from the review. Only route (i) was
implemented and run. The separately isolated lock cases exercise different
cluster roles. Neither selected a production setting from observed outcomes.
Before R24 ran, the PID-file negative gained cleanup for a child started
under a fault. Its refusal assertion is the same. The final regression
and R24 include the cleanup. R05 also reran against all 126 tests after the
cleanup and was killed again. The frozen mutation source snapshot matches
all 145 source files and symlinks in the worktree.

## Owner questions

1. May the comparison database and unpacked archive share verification
   scratch? Recommend option (a) with the proposed capacity checks and
   a single owner record binding the R13 inventory rows.
2. How should the two empty databases be made? Recommend the helper
   initializer, with the shell and its runtime bound, `locale` hidden and
   native group containment qualified. Decide explicitly whether each
   descendant needs its own first-access witness. Keep the template choice
   if the first route cannot be qualified.
3. May the content checks run after controlled source startup? Recommend
   checking the stopped counters first, then checking content on the fixed
   cut before any image byte is sealed. Require the same fence after either
   refusal.
4. When may the capacity route proceed? Recommend the explicit
   98,304-page ceiling, reviewed hard block and inode quotas and full-bound
   evidence before positive installed READER. Require real Gate C fit
   before START. That work needs the separate B-0d and owner-tool changes.

## Test and mutation results

The run directory for this packet is `.dev/logs/s16cb3i` relative to the
repository root. The staging manifest binds the files and final test logs.

- `entry-recovery-final.log` records 72 passing entry and recovery tests
  on the canonical scratch path. The first combined run attempted 387
  tests and recorded 29 setup errors in the entry fixture. Its fake owner
  compared a short alias with a canonical path. The canonical run cleared
  those errors without changing the ownership checks.
- `postgres-final.log` records 315 passing tests across B-3 glue,
  B-3 capacity, B-0d, source cut, image, archive operations and backup.
  The two clean runs cover 387 distinct tests.
- The common per-mutant suite covers all B-3 glue, B-3 capacity and B-0d
  tests, all image-wire tests, the real PostgreSQL expansion and member
  limits test, and the real capture catalog-admission test. The unmodified
  baseline passed 126 tests. See `final-mutants/summary.tsv`.
- Separate PostgreSQL and canonical-path fixtures keep their normal path
  and process expectations. The sentinel reports zero real-host probes
  for the recorded suites.

### Stream deadline choices

| Operation | Fixture deadline and sizing input |
|---|---|
| Source data dump | 160 s. 120 s fixed allowance and 40 s for 320 MiB at the assumed floor. |
| Selection read | 108 s. 60 s fixed allowance and 48 s for 384 MiB. |
| Anchor data-only restore | 312 s. 120 s fixed, 72 s for the joint 576 MiB part ceiling, and 120 s for checkpoint work. Each checkpoint uses a 30 s bound. |
| Verifier full restore | 352 s. 120 s fixed, 40 s for input and 192 s for commit sync. |

### r5 review mutants

Every row ran 126 tests. A kill means an executed test failed on that
fault. The TSV carries the exact test names and any additional failures.

| Mutant | Outcome | Guard witness |
|---|---|---|
| R01 | Killed | The private-intake latch remains set in a fork. |
| R02 | Killed | A name removed from the current environment is still observed in the original environment. |
| R03 | Killed | An inherited descriptor above the soft limit is closed. |
| R04 | Killed | Supervisor admission requires its own pre-intake latch. |
| R05 | Killed | A recovery file or PID file refuses before socket creation. |
| R06 | Killed | A post-birth refusal stops the born child. |
| R07 | Killed | Early closure marks the stream even after its last read. |
| R08 | Killed | Verification refuses a zero-status child after early input closure. |
| R09 | Killed | The real archive opener refuses when expansion exceeds the decoded limit. |
| R10 | Killed | The real archive opener refuses when the member count exceeds the limit. |
| R11 | Killed | Both opener limits are required on the launcher route. |
| R12 | Killed | The anchor connection must match the prepared endpoint. |
| R13 | Killed | Capture refuses a selection made by a different launcher. |
| R14 | Killed | Helper health is read before a write phase opens. |
| R15 | Killed | A later socket observation rechecks the HBA bytes. |
| R16 | Killed | The option (a) directories need mode 0700. |
| R17 | Killed | The image opener enforces the plaintext ceiling. |
| R18 | Killed | Client cancel cannot stop a postmaster slot. |
| R19 | Killed | A foreign task entering service scope within one observation holds. |
| R20 | Killed | ESRCH in the second read is handled inside task observation. |
| R21 | Killed | The real Sort plan refuses. The suite also tests Hash and a hashed select-list subplan. |
| R22 | Killed | An ordered read refuses a real sequential plan. |
| R23 | Killed | A real keyless table refuses. The suite also tests unsupported keys and non-C collation. |
| R24 | Killed | `postmaster.pid` refuses while the cluster is supposed to be stopped. |

### Earlier, reconstructed and literal controls

All 53 named controls were killed. The additional literal MY10 control also failed its test. This gives 54 distinct faults. R05 was repeated after the PID-file fixture cleanup. The baseline and each of the 55 fault runs executed the same 126-test selection. All 56 runs ended with zero real-host probes. The test counts overlap the 387-case regression.

| Mutant | Outcome | Failing test |
|---|---|---|
| H01 | Killed | `test_channel_refuses_the_wrong_peer` |
| H02 | Killed | `test_liveness_is_rechecked_between_receive_and_dispatch` |
| H03 | Killed | `test_start_checks_environment_and_thread_before_fork` |
| H04 | Killed | `test_preintake_helper_does_not_retain_extra_descriptors_or_core_limit` |
| H05 | Killed | `test_preintake_helper_does_not_retain_extra_descriptors_or_core_limit` |
| H06 | Killed | `test_refused_operation_keeps_stop_and_drain_available` |
| H07 | Killed | `test_refused_operation_keeps_stop_and_drain_available` |
| H08 | Killed | `test_request_grammar_and_live_slot_drain` |
| H09 | Killed | `test_holder_checks_thread_and_helper_liveness_before_send` |
| H10 | Killed | `test_holder_refuses_wrong_reply_credentials_or_descriptor_type` |
| H11 | Killed | `test_channel_loss_stops_live_child_while_holder_lives` |
| H12 | Killed | `test_request_grammar_and_live_slot_drain` |
| H13 | Killed | `test_request_grammar_and_live_slot_drain` |
| H14 | Killed | `test_holder_checks_thread_and_helper_liveness_before_send` |
| H15 | Killed | `test_request_grammar_and_live_slot_drain` |
| H16 | Killed | `test_installed_reader_and_legacy_programs_hold_before_first_effect` |
| MY3 | Killed | `test_socket_sidecar_ports_links_types_and_modes` |
| MY4 | Killed | `test_socket_sidecar_ports_links_types_and_modes` |
| MY5 | Killed | `test_socket_sidecar_ports_links_types_and_modes` |
| MY7 | Killed | `test_foreign_task_gains_service_uid_or_disappears_during_one_observation` |
| MY9 | Killed | `test_capture_admits_catalog_before_reading_cut` |
| MY10 | Killed | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` |
| MY11 | Killed | `test_verification_name_and_socket_identity_are_bound` |
| MY12 | Killed | `test_verification_name_and_socket_identity_are_bound` |
| MY13 | Killed | `test_source_packets_admission_dump_and_no_spill` |
| MY15 | Killed | `test_source_packets_admission_dump_and_no_spill` |
| O1 | Killed | `test_start_checks_environment_and_thread_before_fork` |
| O2 | Killed | `test_socket_sidecar_ports_links_types_and_modes` |
| O3 | Killed | `test_holder_refuses_wrong_reply_credentials_or_descriptor_type` |
| MY10-literal | Killed | `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt` |

The raw logs bind every failing test and additional failure. `mutation-evidence.sha256` binds all 56 logs. Read the main campaign results in `final-mutants/summary.tsv`, the literal edit in `literal-rerun/summary.tsv` and the repeat in `cleanup-rerun/summary.tsv`.
