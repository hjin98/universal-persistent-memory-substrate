# UPMS Gate B R13 r12 · PB1 implementation

22 December 2026 · SSDP 7.2.1 · D4 fixture candidate · GPT-6.2 Sol · export `2858618`

Authority is the owner's r12 ratification, Part A fixture binding at `28c078c`, and disposition r7 with Erratum 1. The r12 text verified at `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`.

## Serious Challenge · socket and lock length

R13 r12 §11.3 and T12 require a 107-byte full socket address to pass on the server and client routes. PB1 also caps the lock pathname at 107 bytes. The pinned PostgreSQL 16.15 source applies the socket limit in `pqcomm.c:353–362` and forms the lock name by appending five bytes in `miscinit.c:1520–1525`. Therefore a 107-byte socket has a 112-byte lock pathname. The candidate applies both stated caps before creation or connection and holds at 103–107 socket bytes. The owner must resolve the passing boundary or the lock bound. The same source inspection found the early `data_directory` parser exit before `ChangeToDataDir`, and the socket and lock replacement behavior used by §12. See [source observations](../../scratch/logs/pb1-postgresql-source.log).

## Changes and witnesses

| Requirement | Change and witness |
|---|---|
| §§9.5, 10.1 | `_Entry._bind` holds all seven current scopes in the role descriptor session. Inventory uses those holds. Launch checks the table-derived descendant, parent join, project and directory identity under the existing allocation locks. The T4 entry test checks all scopes. `test_child_readback_and_hba_bound_precede_first_use` exercises every helper-created child. |
| §§10.2, 11.1, 11.2a | PostgreSQL cluster-directory operations start in the data pin with `.`. For source this is `live/pg` under the bound L2 layout. Clients and selection streaming start in `scope-tmp`. File leaves are opened from their held parent after the no-follow stat, and the operand walk precedes birth. The final parser recheck is socket-free. The scoped launch table test and native source tests cover these placements. |
| §11.2 | Launch, connects, write phases, and the helper's drain check the empty temp sink by descriptor. The scoped launch table test checks the exact target, a dirty sink, a wrong target and a symlink component, with static and run-time tempfile checks. |
| §§10.3, 11.3 | Child clients check the socket chain and peer before birth. In-process clients also check the returned socket credentials. The birth reply carries the socket-directory descriptor for the holder join. The peer and socket length tests exercise all three cluster endpoints. |
| §§11.4, 12 | The helper exclusively creates the child within its scope, checks the inherited ID and flag, and writes one HBA stream of at most 4 KiB. The child readback test varies the ID, flag, and HBA bound at the first effect. Both scratch initializer requests refuse before birth. |
| §11.5 | The validation path must match the selection scope. The received descriptor is checked against the held scope and passed through validation, rereads and streaming. Restore uses the same selection for its input feed. The selection join, ordinary dump ceiling and streaming tests check different paths and descriptors. |
| §5 | The anchor sampler opens from the anchor scope and counts named WAL, the WAL directory, status and summary entries once per inode. The WAL inventory test exercises the scope and phase limits. Still-charged unlinked WAL and the transient observer remain open. |

## Acceptance

| Row | Result |
|---|---|
| T4 | **Partly met.** Current v2 reaches the actual entry and PREPARE. The live quota-backed launch-admission consumer remains held behind the READER handoff. |
| T5 | **Partly met.** The entry witness traces the held scope directory opens and unprivileged quota status. The complete supervisor syscall trace remains open. |
| T6 | **Met for the PB1 fixture cases.** Modeled open-deleted inode and delayed-allocation block charges exhaust the physical PREPARE bound for each scratch role and the modeled project fit for each scope. Failed PREPARE preserves the records. |
| T10 | **Partly met.** Selection and option (a) have fixture controls. A combined native attempt with both scratch postmasters and the connected restore remains held. |
| T11 | **Partly met.** Packet tests cover source, anchor and verifier placements and the connected and streaming clients. Native source cwd and stop tests and all three native configuration probes ran. Held scratch launches and full post-birth coverage for every row remain open. |
| T12 | **Partly met.** Controls exercise 102-byte sockets with 107-byte locks and refusals at 103, 107 and 108 socket bytes. See the Serious Challenge. |
| T13 | **Partly met.** A verifier operand has a control with exactly its intended child and refuses extra residue. Fresh verifier writer admission remains held. |
| T15 | **Not run.** Kernel project-quota and crash qualification require separate authority. |

## Handoff and evidence limits

The §10.4 bindings for `gateb_b0d_launch.py`, `gateb_b3_glue.py`, `gateb_b3_workload.py`, `gateb_b3_helper.py`, `gateb_b3_capacity.py` and `archive.py` are below with witnesses above. `gateb_entry.py` binds readiness pins in PB1 and leaves writer admission, nonce publisher binding and conflict reconstruction for PB2. `upms-luks.sh` updates the launch-module pin. PB2 retains the substantive §§8, 9 and 14 caller work in `gateb_recovery.py`, `gateb_host.py`, `gateb_storage.py` and the owner tool. It also retains §§13–16, A5, A6, A9, T9, T14 and F-A0-02, F-A0R1-02, F-A0R2-02 and F-SR-04. Installed setup, open, teardown and restore, the scratch initializers and verifier restore, spool and diag writers, and lines 112–113 stay held.

I produced and reviewed fixture gate evidence. I examined scope and operand identity, selection and connection routing, refusal order, prepared records and model fit. The owner tool ran as STUB in a private short scratch mount. Native PostgreSQL source fixtures exercised Unix sockets. Fixture doubles show control flow. The evidence excludes installed admission, physical project-quota behavior, real crash and reboot durability, and full WAL and verifier qualification. No agents ran.

PREPARE refusals preserve the ledger, custody, stage, nonce and v2 bytes. The packet and connection tests identify the call stopped before birth or connect. Child readback failures preserve the new empty directory before an HBA write, and wrong selection descriptors refuse before a reader starts. The direct endpoint tests cover those effects in isolation. The integration witnesses cover the durable fence.

## Tests and single edits

The log contains 48 complete module runs out of 48 scheduled. They record 1,790 passes, 3 skips, 1 expected failure and 0 failures. Each test process used `nice -n 19`. See [module counts](../../scratch/logs/pb1-module-counts.log) and [test logs](../../scratch/logs/).

The final rerun covers the B-3 launch, capacity, recovery, upgrade and archive modules. The listed counts use those reruns for the affected modules. The actual-entry T4 witness also passed again. The three skips were the combined B-3 workload needing held initializers, the `compat` ABI guard on this host, and `test_X31_d_second_kernel_uid_is_refused_before_authentication` in the single-UID namespace. The one expected failure is the existing SC-16C8C-01 witness.

Passing controls caught 19 distinct edits in the retained final pairs. There were 23 paired runs, including four repeated pairs that now reach each relevant producer role. The scope-session edit reaches the first consumer with its scope pin absent. The child tag edit reaches both ID and flag failures for all five helper children. The individual logs hold the exact substitution, hash, control and first difference. Removing only the socket-length check is equivalent while the stricter lock limit remains, since the lock's name always includes the entire socket name. Fixture coverage leaves some guard partitions open. See [mutation outcomes](../../scratch/logs/pb1-mutant-counts.log).

Four product snapshots and five test snapshots were exercised. The preliminary B-3 run exposed a missing HBA recheck and tests still using the old mount-root layout. The focused revision repaired those findings. The broad revision normalized operand-walk errors. The final revision corrected the directory-open flags and added native parser checks. The last test-only revision isolated per-role mutant cases after the first failures. The isolated edits derive from the final product snapshot. I selected changes against the ratified placements and exact refusal boundaries.

## Manifest and rebindings

| File | Export SHA-256 | Candidate SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `ab6a2255ae786b9dd0bbe4db4533733838b980479133096592a3273b655cd59b` | `1e90937b2eb017e5653e35cf864211edc739422d8f93776c94fbf140949a0a50` |
| `src/upms/archive.py` | `724f1349880c7692ff6214a82255f332e367f1ab422d5ec7e908abe39c61b3be` | `717e699df433d4a8687db6f4d72868e83e74b61b09cf04173653d185d8be170d` |
| `src/upms/gateb_b0d_launch.py` | `c5d7ca3dbbd6d793c07a983707999c2a04cd73e430f92957b717d65af624dc1f` | `e3203f1f6372b867b9dc3196c57ac36f2354a6ba77d3d33fe72db0059bdfd36d` |
| `src/upms/gateb_b3_capacity.py` | `b9c68ce5034252bc1d4434f94ebbc3aab76ad54d5fd46f14cc4b68ec74d6695f` | `955a94d827c8f04f2e805ef200556235db987fde613dee346c13eae8649da98a` |
| `src/upms/gateb_b3_glue.py` | `388bfe8d97b7f1b849f0b9426ebf21b6afc6ffba57fe862a366658dc48b6301b` | `3acaf84e54fcb44957b17c3f35c30e72b8ffc3900c429541b5c18f75fa33c5e5` |
| `src/upms/gateb_b3_helper.py` | `8af0cfa5ffae01d78d5d2a6da1187dbad447a90b7e51b315305901ddbac67e53` | `4ffc50214bd198c580dd75ebf6a43ba3f555f86bf2858eba5c10b3e9aae93f2a` |
| `src/upms/gateb_b3_workload.py` | `8e028ea74979f7d009d8406931bc5dd0852d5debb061f5eac04c70420c13b4d4` | `a8e25ba7e19bee575f38a62790bb13ccb72e1401f96a71dbd77525c94b994718` |
| `src/upms/gateb_entry.py` | `9f094c3e409fc45f8016fbed267f84d2feb13617aaffbed0ade6ce2d676cae07` | `98c25f1aaa1512555eab840805a779eb41ed54de6226ae51b431264d0dff3401` |
| `tests/test_gateb_b3_glue.py` | `2c50ff51cfdfa95cc310ff3b3a190bd7fa956ec14e573aaab39d3a16ad892d51` | `37d05b99b0260b2ac04f0840e6f46d88ed5549c2b2641fe60c05b740feaf574b` |
| `tests/test_gateb_scope_a2.py` | `0bba19f59e6aa0cf0cb0595a39bdaebf1b0756337e4690d1a8124039143dac66` | `c8bc47242aa1b5d464f558c1465cbd152bd1d3b57e56c00c6707be7e6d3dd5c7` |

All 14 owner-module pins match the candidate. This report is a new record.
