# UPMS Gate B B-3 glue amendment draft r3

19 December 2026 · SSDP 7.2.1 · Codex · Unratified · Held

This revision carries B-3 r2 rules 1, 2 and 6, with B-0d r4 as the lock
and pin basis. The amended rules below form one B-3 proposal. The installed
READER refuses before launch. The implementation report records the open
E24 caller and creation proof under C2.
[B-3 r2](UPMS_Gate_B_B3_Glue_Amendment_Draft_r2_2026-12-19.md)
[B-0d r4](UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md)

## Rule 3 · Workload package

Check the exact executable, its ELF interpreter, the inventoried static
dependency closure used by the fixture loader, and the packaged share
files. Check the native library on the protected path. Host NSS, dynamic
modules loaded outside that closure and loader policy are part of the
custodian's host trust boundary. The static fixture witness grants no
production attestation for them.

## Rule 4 · Sockets, caller and peer

The owner exception permits the file-backed private Unix socket as the
sole absolute allocation operand. E24 uses the exact `source-socket`
and `verify-socket` children of the pinned verification scratch root.
Each is service-owned mode 0700. Its inode and mount ID must be stable.
Recheck pins and socket directory identity under the launch exclusion
before each applicable child. Source starts from the live pin.
Verification starts from the scratch pin and uses the exact held R13
verification destination below it. Verify the resulting PostgreSQL cwd
against that destination. The observed parent must contain both
postmasters and all their clients.

`E24Launch` binds both postmaster starts, the direct sessions, snapshot
dumps and verification restore to a single `DraftSupervisor` and attempt.
Retain its lifecycle exclusion through capture and drain. Compare
`SO_PEERCRED` on direct libpq sessions with the recorded postmaster PID
and service UID. For generated programs check the pathname listener
PID, service UID and socket inode immediately before launch. The same
checked private directory and held exclusion cover the subsequent
libpq connect. `requirepeer` binds the service account on every connection.
No generated packet selects TCP, an abstract socket, or inherited
libpq options. A PID or identity mismatch refuses before launching the
client. Carry the legacy archive, recovery command and preload overrides
on both postmasters. [Socket exception](UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md)

### Proposed exact R13 T-5 change

Replace the Scratch verification table row with this line.

```markdown
| Scratch verification | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `source-socket`, `verify-socket` |
```

Append this paragraph after the paragraph on `lost+found`.

```markdown
The two socket directories are non-copy sidecars at the verification
root. Each has the service UID and mode 0700. Its only allowed children
are the service-owned regular `pg_hba.conf` with mode 0600, a pathname
socket `.s.PGSQL.<port>` with mode 0700, and its regular `.lock` sibling
with mode 0600. The port is a single canonical decimal value from 1 to
65535 within each directory. The children stay on the directory's device
and have one link. Check type, mode, owner, identity and stable enumeration
under the inventory exclusion. A recognized socket directory at another
inventory root holds. The directories confer no copy or attempt identity.
A partial directory still has to pass the same checks. Its presence
grants no reuse or cleanup. Create a fresh directory under the admitted
attempt and keep it through client and postmaster drain. Only the
separately authorized scratch removal under §B3.2.4 can retire it.
```

This is a proposal to the R13 owner. Existing R13 copy destinations,
formats and model fields continue to govern. The socket decision supplies
the path exception. R13 must carry its lifecycle and type rules before
staging an enabled caller.
[R13 r7](UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md)

## Rule 5 · Source sessions and settings

Fix `temp_file_limit=0`, empty `temp_tablespaces`, `work_mem=4MB`,
`hash_mem_multiplier=1`, and all three parallel worker settings
`max_parallel_workers`, `max_parallel_workers_per_gather` and
`max_parallel_maintenance_workers` to zero. Put these settings on the
source command line and in source client startup options. Source runs
read-only by default. It starts in its pinned data directory with
`TMPDIR` pointing into verification scratch. Pass configuration and
other allocation paths relative to verified directories.

The proposed default sets a nominal 4 MiB threshold per active sort
or other work-mem node. The hash work area uses the same multiplier
of one. Concurrent plan nodes and sessions have separate work areas.
Shared buffers, backend memory and executor overhead add to the
nominal cost. The pilot profile owner binds the final
value with the §B5.3 byte, object-count and failure-amplification bounds.
Verification can spill under its own verification data directory.

| Source path | Binding |
|---|---|
| Admission in the direct source session | `E24Launch.connect` calls `PostgresEndpoint.connect`. Check the peer and read back the settings. Then read `pg_db_role_setting` and the connected database's `pg_proc.proconfig` before capture SQL. |
| Snapshot, digest and cut SQL | Use the same admitted session and exported snapshot. The prepared predecessor reads the registry, recipient, roles, log and key references and logical digest through its packet-backed `Server.connect`. |
| Catalog `pg_dump` | Use the same authenticated pathname, fixed packet options, exported snapshot and deterministic schema-only flags. |
| Data `pg_dump` | Use the same authenticated pathname, fixed packet options and exported snapshot with a custom-format archive. |

Only the direct client can issue the startup readback SQL on its own
connection. Recheck it before the dump phase. The two pinned native
program invocations carry the same settings as libpq startup options.
The package fixture exercises both invocations. UPMS issues no
statement that changes the source spill settings. Refuse a catalog
assignment of either spill setting, work memory, the hash multiplier
or the three parallel worker settings. Scan all role/database setting
rows and all routines in the connected database. Preserve the catalog.
A source query that needs a temporary file refuses capture. PostgreSQL
can create and remove a zero-length name. The forced-sort test must
show no temporary-file bytes and unchanged verification scratch.

The owner clarification resolves SC-R-1. B-3 owes fixture checks for
points 1, 2 and 4. B-5b runs the full admitted-bound fixture capture.
L3 repeats the qualification live. The profile bounds also gate the
W26 B-3 exit and B-5b's READER full-demand proof.
[No-spill decision](UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md)
[Owner clarifications](UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md)

## Rule 7 · Last-use producer

Under the required exclusion, sample the service UID in all four
UID fields and every task of the observing process. Compare the scoped
task identities and references between samples. Read start time and
UIDs again within each observation. A change of UIDs on a stable task
holds. Unrelated process churn can pass. Unreadable scoped state holds.

O reads procfs for O effects. The S supervisor reads procfs for S
effects while it holds the exclusive launch barrier and exact use locks.
When S samples, only the supervisor process may run as the service
account. That includes stopping the daemon and workers and draining
the parent cgroup first. B-3 measures both actors on real procfs.
If S must remove scratch while the daemon or workers are alive, raise
a SERIOUS CHALLENGE to the 0.42 §B3.2.4 owner. The 10-second close
cutoff remains the ratified default.

## Rule 8 · Installed handoff and key-free creation

Carry the selector, exact INVENTORY destination plan and independent
inner refusal. The installed handoff needs a key-free process owning the
launch scope from creation through drain. Its initial inputs, process
memory and child birth envelope must contain no owner recovery private
identity, recovery-log key, archive signing private key, plaintext
scope or unit data keys, or request-authentication key derived from
the log key. The owner-managed LUKS key and scratch mapping keys stay
outside the service launch process. Public verification and recipient
material can be passed. The producer and its independent witness remain
open at F-R-01. See the Serious Challenge in the implementation report.
The selected archive and kit in the predecessor contain the private
identity before entry and cannot be passed as launch inputs.

## Change map from r2

| Review | Delta |
|---|---|
| F-R-01 | Bind both E24 postmaster packets and program dispatch to the same fixture launch scope. Add the proposed R13 socket names, inventory checks and PID peer boundary. The installed orchestrator and key-free producer remain open. |
| F-R-02, F-R-03 | Bind source SQL and dump options, readbacks, catalog refusal and a fixed 4 MiB proposed default. |
| F-R-04 | Scope procfs comparison, detect UID changes and name the S actor and reopen trigger. |
| F-R-07 | Exercise cwd, setting selector, snapshot format, live-role restore, peer and client paths. Carry cross-UID evidence to B-3. |
| F-R-08, F-R-09 | Carry the maintenance overrides and narrow the runtime package claim. |
| SC-R-1 | Bind the clarification and retain full-bound capture at B-5b and L3. |

## Exact bindings

W is the candidate worktree at `R/.dev/wt16m`.

| File relative to W | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/committer.py` | `9e6adfd246a4da7463881f76b4d5e29fcbe5d187251c2d26432a9ff062b92767` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/gateb_adapter.py` | `836e3706a72e656974edc0727253d818e35524b09312c7aa058c581eb383a9b4` |
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b3_birth.c` | `d590d518af68cc903199b50f4b48367513178dc36b92da5e32e22cadc7866600` |
| `src/upms/gateb_b3_glue.py` | `f0803fd08a3169eccf46ea3c9e759b32ee36cdb6e0a31ba8b7482f326592830d` |
| `src/upms/gateb_b3_workload.py` | `fabc9933fb6d8d214ca8d832d564c79e9f83ffe3725ca85ddb56bfa6e7afa1da` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_recovery.py` | `0720c13f5da5b47ad4b0a5ccaa549799ff5be5cfe9a96725dd0e03a45c79f1e0` |
| `src/upms/process.py` | `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0` |
| `src/upms/upgrade.py` | `42c9dbd07654648e69ee88d250463592db217ed224ea8bd12a0caa98972a4b36` |
| `src/upms/upgrade_capture.py` | `d55413018c5c59bc2f3971c2059578d4b0347dd095e0a8763bceb0140a6c2f74` |
| `src/upms/upgrade_roles.py` | `e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `tests/gateb_staging.py` | `6ff1363b9a83b20ac8d2537169b0f5d838c69812a3bb6197b424d761b487709e` |
| `tests/test_gateb_b0d.py` | `847eb749e6eacb8fa3186f134e94db130d790b97eeb9d5b2143b693fd7812648` |
| `tests/test_gateb_b3_glue.py` | `cfe017176a8f391794277fdabe8302c106780faf1b25c58b0ba6ea2b3f5f32cd` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `tests/test_upgrade_image.py` | `d0f7b1de1681401949bbaecac9e9141e5cc393ac77aa5edfd5f7833108915cc2` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r2_2026-12-19.md` | `ab734c5d047e078bb34acaec31db5ed356e271e752a8c5f5aaa163fc05d842a7` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r3_2026-12-19.md` | `f093195651e521d03864d5523c2064d4ec83726aa6015899409d1eac60b9314c` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r2_2026-12-19.md` | `2ec0cb5298047c87d38a28612a8f45a53f2b3002531a58ef2dc91dddd9881800` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r3_2026-12-19.md` | `ba57ec4dbfc01b6d4401639fa28adb6855e85f8e4c5535d63daa58b59cfc8215` |
| `workplans/active/UPMS_Gate_B_B0d_Implementation_Report_r4_2026-12-19.md` | `ea92887d16fe529bba2bb3408f66b124334daca152c8a24aed3a8363e99a3b4b` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r2_2026-12-19.md` | `e495ce3ccf5535c3530b538aa1d051147701838f59d643e17f1197b8479aea44` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r3_2026-12-19.md` | `e18bade9c676d412b8ca2a0ff1ba13d9e548a2ed88fccb9d1df8995aabcd82ef` |
| `workplans/active/UPMS_Gate_B_B0d_Mechanism_Design_r4_2026-12-19.md` | `f017324436f486ed45e9eb9082e8412eff811bc98c6641f354f20596fe6384bc` |
| `workplans/active/UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` | `f96ede015eeba606055d43dd0996f5ef8a37f659b846502b28488366123b4b2d` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r2_2026-12-19.md` | `ae3dabe688a0ec8ff5c23e92389e88dc72a8cd5771c1648b243e028b90f46687` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r2_2026-12-19.md` | `013504cd5ddc70f0cdebfde6ced69741003055d40ed8452a52c6e479c7872ec2` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r3_2026-12-19.md` | `bfdf1e69153b3b570de4722e6f586e07d5f3ff822bf9e4bf55ab29a9b0dc9c29` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md` | `f651a80a6abf48b2439cbb4647f9ad8eb52108edb5951dd244b31c9a355ae2ba` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r3_2026-12-19.md` | `7803deba062ce14f409f28234f18d68f90c54ecbd368ce66c0f5999c88b10a88` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` | `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md` | `2bd7b1ef57612312f5cd24dc8e953d19450e8b99661335fcc3ae9b775da36793` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
