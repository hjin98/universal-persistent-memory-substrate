# UPMS Gate B installed data-directory layout r5 · Round L1 R1

21 December 2026 · SSDP 7.2.1 · D4 fixture repair candidate

## Binding

The worktree base is `a7b1a306016cd8e11882c1702d5457b6fc173fd0` on `upms-increment-16c-merged`. The findings record binds the candidate by the old and new SHA-256 of every changed file. The original L1 candidate is `ccbd00e`, built on the unbound A0 candidate ending at `1c382bd`.

| Input under `workplans/active/` | SHA-256 |
|---|---|
| `UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md` | `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8` |
| `UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md` | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |
| `UPMS_Gate_B_Installed_Data_Dir_Layout_Implementation_Report_L1_2026-12-21.md` | `348815a7eb344117e5422094ba4b4f3a700cdf422f3908b5791f6ad4c773e68b` |
| `UPMS_Gate_B_Installed_Data_Dir_Layout_L1_Claude_Review_2026-12-21.md` | `e00f2c00f2fb7b34a154a78b42419c8fb8773b820fe1d5bb538bad558e9109c2` |
| `UPMS_Owner_Binding_Gate_B_Round_B1_2026-12-21.md` | `d9493eaabda4b696b46d509f0e964769d403ffe7610fbce79d74dd7bba6f96fb` |
| `UPMS_Owner_Binding_Gate_B_Round_B1E_2026-12-21.md` | `0d9ed17e19d11a5edd222fad701ff3e394f941ff23bf7c22ef02a635fab9dd85` |

Claude's verdict covered the original L1 bytes with repairs. R1 is implementation evidence for the owner and independent review. The original report contains the full L1 gap table. The changes here are the review delta.

## Repairs and witnesses

| Finding | R1 behavior and scope | Discriminating evidence |
|---|---|---|
| F-L1-02 | The restricted policy and disposition observations validate their own anchor under §4.4, §10.1 row 17 and NI-8. Direct admission and configured full-identity entries, including the full reconciliation fallback, classify external endpoints before acquiring their locks under §4.6. | Supervisor-first and owner-first policy each record a witness with `OWNER_DIR/backup` aliased to `stage`. The boot-3 disposition projects the same exact record when replayed at that one changed cut. Each starts with its own passing control. The direct admission and full reconciliation witnesses refuse the alias before endpoint acquisition. |
| F-L1-03 | FIRST loads the exact bytes of `instance_layout.py` in the STUB through the existing SHA-256 loader. FIRST, PREPARE, first-write, READER and source launch use the same stopped name and type grammar. The enrolled caller maintains nonce authority and FIRST continues to refuse nonce residue at its own entry. The object store, service credential producer and embedding module import the corresponding grammar or pin from the same module. | FIRST checks an installed-shaped stopped cluster with object-store residents, an empty archive staging directory, an empty credentials directory and a stopped log. Individual negatives cover additional live or PostgreSQL names, objects, keys, logs and a missing `pg_hba.conf`. |
| F-L1-04 | Preparing and consuming a capture record call the same role-identity function. It checks the association of the open role and PostgreSQL child and takes the inode from `live`. Legacy version-1 maintenance continues to use its PostgreSQL pin. | A real version-3 prepared pair from `_prepare_image_attempt` reaches the anchor check through the helper-source adapter. Changing only the recorded inode to the child gives `image_binding` before that check. Both prepared files survive. This fixture stops before source launch. |
| F-L1-05 | Add single-change negatives at the policy, admission, PREPARE, READER, FIRST, capture and source boundaries. | See the serial mutation evidence below and `R/.dev/runs/s16clayL1b/findings.md`. |
| F-L1-06 | The common inventory requires `archive-staging` to be empty through L1. | FIRST and PREPARE each refuse one partial resident, preserve it, and accept the tree with the empty directory. |
| F-L1-07 | Owner-first reconciliation observes the instance anchor, policy incident and affected generations. Under §4.4 and NI-8, the stage copy-name inventory is outside that incident's predicates. This records the owner-first behavior introduced in L1. | An unknown stage resident is the only perturbation from a passing owner-first cut. The exact same policy witness is written, and the preparation ledger, owner records and resident survive. |

## Gate boundary

F-L1-01 remains a **SERIOUS CHALLENGE** with the D3 and capacity owners. The dense-file predicates and the unratified amendment draft retain their original status. HP-1 through HP-7 and the installed enrollment, setup, open, adoption, positive READER and writer holds continue to govern. L2 owns publisher temporaries and rescission, release and post-settlement cuts, the HP-7 first-effect witness, sealed archive inventory and the independent capacity readings. R13 scratch-scope candidates and their disposition remain outside this round.

Reconciliation retains its existing acquisition requirements, including endpoint exclusion for the disposition inventory. The placement witnesses vary the backup path while those acquisitions are valid. A version-3 capture record carrying the old PGDATA inode fails the new binding check. Such a record remains fenced under the existing prepared-pair rules.

## Verification

Runs used `nice -n 19 python -m tests` one process at a time, with `UPMS_PG_BIN` set to the PostgreSQL 16.15 fixture. The native source witnesses also used the pinned relocatable PostgreSQL 16.15 build. The service test interpreter was Python 3.12.16 and the isolated owner STUB interpreter was Python 3.10.12. Each run used a short private runtime root and private fixture devices.

All 20 review mutations were executed individually. Each failed the corresponding control test's assertion and emitted the fixture sentinel. Edits 10, 14 and 15 follow the PostgreSQL, live-name, and keys/log rules into the common checker. Their service-side discriminator runs the edited bytes without changing the owner loader's digest. Edit 8 was repeated after the fixture-isolation correction and still failed the acquisition assertion.

The unmutated protocol, host and recovery run passed 131 tests. The protocol suite caught 112 inherited model counterfactuals within that run. The focused layout run passed 26 tests, including the two real PostgreSQL source-stop witnesses. In the first READER replay, an unknown live filename exercised the earlier first-write guard. The corrected integration witness changed one descendant project tag and reached READER, which refused with `live_instance_inventory_unproved` and preserved the stores. Its passing inventory control reached the independent `reader_full_demand_unproved` hold.

The full integration run passed 40 of 43 cases. Three alias cases encountered a backup directory left by the earlier routing fixture. The revised test setup preserves and restores the preexisting directory. The affected replay passed all five witnesses, including the same routing predecessor, all three alias cases, and the boot-3 disposition with supplied owner proof. The call to the supervisor projector was through the public command.

| Module | Passing tests |
|---|---:|
| `tests.test_gateb_owner` | 77 |
| `tests.test_gateb_recovery` | 20 |
| `tests.test_gateb_protocol` | 55 |
| `tests.test_gateb_host` | 56 |
| `tests.test_gateb_integration` | 43 across the full run and affected replay |
| `tests.test_gateb_routing` | 66 |
| `tests.test_gateb_enablement` | 13 |
| `tests.test_gateb_upgrade` | 54 |
| `tests.test_gateb_b3_glue` | 106 |
| `tests.test_gateb_nonce` | 24 |
| `tests.test_gateb_b0d` | 48 |
| `tests.test_gateb_storage` | 48 |
| `tests.test_upgrade_source` | 17 |
| `tests.test_upgrade_image` | 45 |
| `tests.test_upgrade_matrix_db` | 5 |
| `tests.test_objectstore` | 15 |
| `tests.test_credentials` | 9 |
| `tests.test_increment16c8d` | 7 |

The final coverage comprises 708 module test executions with zero skips. The B-3 rerun retained the original dump-deadline assertion and updated its fixture double to the capture-specific identity method. The upgrade matrix rerun used the pinned E5 files and reference tokenizer. The raw logs preserve the earlier setup errors, skip events and assertion failures.

## Variants and evidence scope

Three executable configurations reached tests. The initial core run preceded the endpoint-acquisition ordering correction. The first focused configuration included that correction and exposed Python 3.10's missing hashing convenience API in the owner STUB. The final configuration used a streaming SHA-256 loop and a refreshed module pin. Three subsequent test-only revisions isolated the READER predicate, updated the capture test double and routing sentinel, and preserved the preexisting backup fixture directory. The matrix also used two asset configurations. The 20 review edits were separate counterfactuals derived from the final product bytes. The acceptance criteria were exact authority and effect order, exact refusal, and preserved records.

Evidence is limited to fixture processes, the modeled transitions they exercise, and the stopped-source and launch interfaces described above. The version-3 helper witness checks the prepared pair and identity decision. Full enrolled capture, corrected publication, installed READER, real host topology, LUKS, kernel-backed project charging, production crash and reboot, and the amendment for sparse PostgreSQL files have no R1 qualification evidence.
