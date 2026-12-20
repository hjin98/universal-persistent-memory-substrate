# UPMS Gate B B-3 glue amendment draft r2

19 December 2026 · SSDP 7.2.1 · Codex · Joint review draft · Closed

This draft extends [B-0d r3](UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md)
under the two hash-bound owner decisions below. The product owner reserved
ratification after one cross-family review. The [combined report](UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md)
records the fixture results, both earlier stops and the current blockers.
E24 remains held before READER and before a child or copy can be created
through the installed entry.

## Proposed D4 rules

1. Use the B-0d r3 pins and locks. Under the shared launch barrier, verify
   the pinned cgroup parent before creating an attempt group. A reused
   name outside the tracked attempt holds. The native backend checks the
   cgroup v2 filesystem and places the child with
   `clone3(CLONE_INTO_CGROUP)`. Report empty attempt cleanup or retention
   under the same exclusion.
2. Latch the hold before entering the creation callback. The group,
   authority and key-absence checks run inside the guarded callback.
   Keep the hold on any failure there. The child opens the named roles
   relative to its pinned working directory. It resets signals and
   keeps only pipes 0, 1 and 2 across exec. The receipt follows the
   first-directory checks. The supervisor reads back cwd, executable
   and the cgroup path. A missing or ambiguous observation holds.
3. Execute the exact absolute program from a custodian-owned,
   write-protected path chain. Check the package inventory and the
   interpreter named by each ELF program. The interpreter, libraries
   and share files are in the same checked package. The native library
   uses the same protected-path check. The fixture recipe uses the
   PostgreSQL 16.15 source release and binds its installer inputs,
   flags and resulting files. The fixture uses direct exec, without
   a wrapper around the relocated loader. `pg_ctl` is outside the
   proposed E24 workload. Legacy status retains its current behavior.
4. The only absolute allocation operand is the file-backed private Unix
   socket directory. Derive it under the held verification scratch pin.
   Check the visible directory and both pinned identities. Recheck
   device, inode and mount ID under exclusion immediately before
   creation. Bind the expected service account with `requirepeer` in
   every generated client connection. An explicit empty `hostaddr`
   and the fixed child environment exclude routing inherited from the
   caller. The postmaster has empty `listen_addresses`. The port value
   names the socket filename. No abstract socket or TCP endpoint is
   admitted by the generated packet.
   [Owner socket decision](UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md)
5. Start the source with `temp_file_limit=0` and empty
   `temp_tablespaces` on the command line. Keep its working directory
   at the pinned source and `TMPDIR` relative to it in
   `scratch:verify`. Fix the source client startup options at zero.
   The typed workload arguments expose no option that raises the
   limit. A source query that needs a temporary file refuses. A
   zero-length file created and removed by PostgreSQL is allowed by
   the decision. Verification keeps its own spill under
   `scratch:verify`. This adds no instance capacity term.
   [Owner source decision](UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md)
6. Once the exact legacy inode is sealed, the owner (O), host reader
   (H) and supervisor (S) select the B-0d lock namespace. The
   endpoint locks and ledger writer use its corresponding scope.
   The fixture owner command provisions fixed inodes under legacy
   exclusion. The installed boot handoff and deferred owner effects
   require a separate witness.
7. For last use, sample the service account's tasks and the observing
   process within the shared mount namespace. Use procfs object
   identities for cwd, root, executable, descriptors and mappings.
   Repeat task, descriptor and start-time observations. Read back
   the actual cgroup path relative to its mount root. Only the
   existing exact cleanup descriptor exceptions apply.
   [0.42 §B3.2.4](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#b3-encrypted-scratch-plaintext-sinks-and-the-recovery-key)
8. The installed READER entry consumes the canonical successor selector,
   then requires B-0d handoff and the current INVENTORY before deriving
   the R13 copy names from enrollment, attempt and generations. The
   draft keeps the inner gate closed. Issuing a READER attestation
   needs the full profile demand, verified sink lifecycle, and the
   actual installed capture caller tied to the launch producer.
   [Producer contracts r8](UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md)

## Change map from r1

| Finding | r2 work and status |
|---|---|
| F-1 | Use protected paths and a relocated 16.15 fixture with exact interpreter, transitive library and share witnesses. The production package and installation identity need staging and review. |
| F-2 | Propose the O/H/S locks, procfs and cgroup producer, and the typed E24 launch packet. Connect the installed READER entry to the selector and derive the copy plan. The enrolled spawn, complete sink and key-free bindings, and the positive READER handoff remain open. |
| F-3 | Test `DraftSupervisor.start` through authority, native receipt and readback cuts with synthetic placement. |
| F-4 | Exercise the native descriptor, disposition and signal-mask setup. The descriptor-exec branch was removed. |
| F-5 | State the hold boundary at entry to the creation callback. |
| F-6 | Bind the service-account scope and test changes inside one sample. |
| F-7 | Check the parent under exclusion, refuse reuse and remove an exact empty failed group under exclusion. |
| F-8 | Check the native library's custodian, mode, hash and path before loading. |
| F-9 | Remove memfd and the associated sysctl dependency. |
| F-10 | Consume the selector on the installed READER route and retain the independent inner gate. Run closed and open legs on any approved re-stage. |
| F-11 | Reproduce the reviewed r1 inventory from the ratified baseline. |
| F-12 | Bind both companion records below. |

### Per-file caller changes

| File | Change |
|---|---|
| `ops-draft/upms-luks.sh` | Provision the fixture namespace and use the bound B-0d helper after sealing. Keep allocation provisioning paths and hold deferred owner effects. |
| `src/upms/gateb_host.py` | Select H's lifecycle acquisition and read readiness under it. |
| `src/upms/gateb_entry.py` | Select the S acquisition. Read the successor selector and bind the current INVENTORY to its prospective R13 destinations at READER. |
| `src/upms/upgrade.py` | Enforce the new READER handoff at the installed enrolled upgrade entry. |
| `src/upms/daemon.py` | Select the successor endpoint locks and refuse legacy inherited-lock use after sealing. |
| `src/upms/gateb_adapter.py` | Use the protocol-aware readiness producer and retain the independent action gates. |
| `src/upms/gateb_ledger.py` | Validate the scope and serialize on the successor writer inode. |
| `src/upms/gateb_recovery.py` | Match endpoint acquisitions to the current lifecycle protocol. |
| `src/upms/gateb_b3_birth.c` | Execute the checked path and retain first-access, signal and receipt handling. |
| `src/upms/gateb_b3_glue.py` | Verify and recheck workload inputs inside the native birth callback. Hold failed attempts and use the process view for readback and last use. |
| `src/upms/gateb_b3_workload.py` | Bind the runtime file tree and generate the socket, peer, cwd and no-spill inputs. |
| `tests/gateb_staging.py` | Reproduce the closed staging tree from pinned blobs. |
| `tests/test_gateb_b3_glue.py` | Exercise the guards, fixture package, forced sort, paired dump results and selector. |

## Exact bindings

| File | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| `src/upms/gateb_b3_birth.c` | `d590d518af68cc903199b50f4b48367513178dc36b92da5e32e22cadc7866600` |
| `src/upms/gateb_b3_glue.py` | `3e2f2b1a1a56037657376af10ef34b73b26a096232a10de342c849687fd30194` |
| `src/upms/gateb_b3_workload.py` | `e390a4921d3c0a9d0c229c5c80c13e486c68a7be7ef14c518ad233f555a4ce5e` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_recovery.py` | `9ebf0f96670c83245e870b0e17492bdc393cd3f5e228086533ff8efe2982e50c` |
| `src/upms/upgrade.py` | `e4a8fc327959d2be3774aa42db1b24ebd622d137609060c3e74e91bac723b514` |
| `src/upms/upgrade_capture.py` | `2bbd9dadb3ca74f121a333e23770671798ac4079e55e05857704b1c37ac79b0c` |
| `tests/gateb_staging.py` | `6ff1363b9a83b20ac8d2537169b0f5d838c69812a3bb6197b424d761b487709e` |
| `tests/test_gateb_b3_glue.py` | `bf368d89a0c5ec6defa59be36ddef0971cac45e6e813205502bf40c996b4c9a5` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r2_2026-12-19.md` | `013504cd5ddc70f0cdebfde6ced69741003055d40ed8452a52c6e479c7872ec2` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md` | `f651a80a6abf48b2439cbb4647f9ad8eb52108edb5951dd244b31c9a355ae2ba` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md` | `2bd7b1ef57612312f5cd24dc8e953d19450e8b99661335fcc3ae9b775da36793` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_R1_Claude_Review_2026-12-19.md` | `c28156c343815df0a6966d9a20807bf3e87a02e9a66133aa05b37644b419bb83` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
