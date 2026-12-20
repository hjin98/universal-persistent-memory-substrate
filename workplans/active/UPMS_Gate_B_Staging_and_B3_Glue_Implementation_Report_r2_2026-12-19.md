# UPMS Gate B staging and B-3 glue implementation report r2

19 December 2026 · SSDP 7.2.1 · Codex · `s16cb3e` · Closed review draft

The worktree branch is `upms-increment-16c-merged` at
`ac2bc3c4dc4d3ff05871ac05ff987cc90a4b048e`. This report covers the
uncommitted B-0d r3 and B-3 r2 bytes listed below. Both historical
0.42 stops have owner decisions. The current fixture witnesses cover
the socket exception, zero source spill and relocated PostgreSQL
runtime. Installed E24 launch and positive READER remain held.
The owner reserved one joint cross-family review and ratification.

## Current material findings

1. **SERIOUS CHALLENGE — scope of no-spill enforcement.** Option A point 1
   says “Neither the supervisor nor any workload it starts may raise
   it.” On PostgreSQL 16.15 the fixture's source bootstrap session
   reports true for `has_parameter_privilege(current_user,
   'temp_file_limit', 'SET')`. Contract 0.4 M1 gives that account
   exclusive bootstrap access and identifies it as a superuser.
   The command-line default survives conflicting configuration. It
   does not remove the SQL privilege of that account. The fixed
   child command and environment do not let the caller pass a
   higher value. The workload can correct its claim by binding every
   actual source SQL and code path under this trusted-workload
   reading. If the rule requires an engine-level prohibition, the
   owner must resolve the conflict with bootstrap authority. Keep
   installed E24 held while that boundary is unresolved. The test
   observes the privilege without raising the limit.
   [Owner source decision](UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md)
   [0.4 M1](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md)
   [PostgreSQL 16 resource limits](https://www.postgresql.org/docs/16/runtime-config-resource.html#GUC-TEMP-FILE-LIMIT)
2. **Point 3 and full-demand READER are blocked.** No admitted numeric
   payload-file and relation bound, byte bound, or full per-allocation
   demand was found in the supplied §B5.3 profile and producer
   authorities. Pilot profile 0.60 §3.4 supplies a 64 GiB serving
   data-directory allocation. It leaves the Gate B capture-count
   envelope open. The pre-launch reservation in `_prepare_file_sizes`
   covers only through INVENTORY. Producer contracts r8 §1.1 reserve
   the full bound for B-5b and L3. E24's guarded capture route also
   remains closed and still has its legacy subprocess internals.
   There is no genuine full capture at the admitted bound in this run.
   The handoff fails before appending READER.
   [Pilot profile 0.60 §3.4](UPMS_Pilot_Profile_Binding_Candidate_0_60.md#34-capacity)
   [0.42 §B5](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#b5-capacity)
   [Producer contracts r8](UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md)
3. At 64 KiB `work_mem`, the mandatory forced sort refused
   with SQLSTATE 53400 and one logged zero-byte file. No temporary
   files remained. Verification scratch file bytes, sizes and
   modification times matched before and after the sort. At the same startup
   setting, pinned `pg_dump` also refused on the fresh cluster with
   zero public relations. Its `pg_settings` startup query needed a
   temporary file. This is a bounded workload refusal, with zero
   temporary bytes, before a dump stream. It would be a qualification
   failure at an admitted bound, distinct from an I/O fault. A paired
   clean fixture using the upstream 4 MiB `work_mem` default completed
   the dump without a logged temporary file. It still refused the
   explicit 64 KiB forced-sort session. Neither fixture realizes the
   full UPMS capture with payloads or an authenticated image.
4. Exact package testing exposed two independent runtime issues. The
   existing environment's prebuilt executable reported its build
   prefix after copying. During the replacement fixture's first
   loader test, direct RPATH covered `libpq.so.5` but its transitive
   `libm.so.6` still came from the host. The final fixture uses a
   relocatable 16.15 build and binds the patched interpreter and
   transitive library paths, with a per-file inventory. The fixture
   passed `pg_config --sharedir` and a real text-search query whose
   result depends on a stop word added only to the fixture's
   verified share tree. Runtime byte mutations of the loader,
   `libpq` and a share file refused.
5. The actual socket packet binds a fixed file-backed host and peer
   and rejects ambient `PGHOSTADDR` and `PGOPTIONS`. The end-to-end
   libpq negative used the fixture service user's listener with a
   different expected account. The peer check refused. The
   unprivileged fixture used that direction of mismatch to exercise
   the kernel credentials without starting a second-account server.
   Both a directory replacement and a mount-ID change after packet
   assembly refused in the `start_postgres` callback before birth.
6. A fixture selector now reaches the same parser as the installed
   READER handoff. The parser rejects a writable, malformed or
   unknown selection. Closed and absent inputs hold. An enabled
   selection cannot authorize the still-missing full-demand proof.
   The historical 178-entry closed tree reproduced exactly. The
   owner control and the fixture suite sentinel found zero real-host
   probes.
7. **Remaining installed glue.** The packet and mechanism are
   reviewable. The exact enrolled caller has yet to acquire and retain
   the launch supervisor through capture under its current endpoint
   and lifecycle acquisitions. The fixture socket sidecar names
   `source-socket` and `verify-socket` are outside the recognized
   R13 inventory forms. `gateb_recovery._classify` would hold on them.
   Bind an installed socket lifecycle in the R13 sink plan before an
   enrolled launch. The current adapter retains its protected gates.
   The full decompression, stage, diagnostic and custody writers,
   separate key-free execution domain, postmaster PID check at the
   installed client boundary, and genuine READER/IMAGE/START remain
   open. These are D4 implementation and qualification gaps.
   No protected writer, model change or allocation-layout change
   was used to make the fixture pass.

## Exact decisions and build inputs

| Input | Identity |
|---|---|
| Socket decision | `723b099275de8b5322f0c63b4c9e676a536daea2`, SHA-256 `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| Source decision | `ac2bc3c4dc4d3ff05871ac05ff987cc90a4b048e`, SHA-256 `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| Claude probe `R/.dev/wip/i16c/spill0/b3_spill_zero_probe.py` | `e06e6feaad6d6b2dc42f38a61970feebb11a085f9d7f819c169d8a3c460fc0da` |
| Claude log `R/.dev/logs/spill0.log` | `cc9d431ad7e4e8bd000a1619bd28b863986b312c9a8e259ae9a4d97aac2b0748` |
| PostgreSQL source archive `postgresql-16.15.tar.bz2` | `c1575341fa7bd40f5274ea465b34390f4dc64cdd0770af327005caaeb9f6b7ed`, matches the [release checksum](https://ftp.postgresql.org/pub/source/v16.15/postgresql-16.15.tar.bz2.sha256) |
| Fixture `patchelf` 0.19.3 executable | `bc38d10bf747fb2e14c48e1d28e789035cd5b44f4eb04706b8c2078e54522c6d` |
| Fixture install inventory `e24-fixture-inventory.json` in the run directory | 699 file hashes, SHA-256 `0e075dc38d7653218701d034537ee75769c77ad91b628b110550fd04ef0da30c` |
| Fixture mutation driver `mutation_driver.py` in the run directory | SHA-256 `260f911a49bcfeb1ce74e19f025e8a46bc4d906b1833bd31ef430069d79f72b5` |
| Fixture mutation results `mutation-results.json` in the run directory | SHA-256 `6329ab1591fd2301141e6619ef3e34a76f8a19ee501689c55c79f7a37bd75251` |

The fixture build used Ubuntu GCC 11.4.0, GNU binutils 2.38, and
`./configure --prefix=BUILD_PREFIX --without-icu --without-readline
--without-zlib --without-openssl`, followed by `make` and
`make install` in a disposable tree. This is the official 16.15
source release built for the fixture. The earlier environment had a
different binary build. The fixture copies the library closure and
share tree. It sets each program's ELF interpreter to the fixture's
private loader and sets RPATH to `$ORIGIN/../lib`. It sets library
RPATH to `$ORIGIN`, or `$ORIGIN/..` for PostgreSQL modules, and
disables default library search for the patched files. It leaves
the copied loader and libc untouched. The exact builder and oracle
are in `WorkloadFixture.install_postgres`. The fixture intentionally
adds one word to its private share tree. Executable hashes include
the stage-specific interpreter pathname and must be bound anew if
the stage prefix changes. The stock library closure in this build
includes the loader, libc, libm, libpq and the staged PostgreSQL
modules. The fixture is distinct from a production package
qualification or an attested source build for a real instance.

Reproduce with the pinned suite interpreter, `PYTHONPATH=src:.`,
`UPMS_B3_RELOCATABLE_PG=BUILD_PREFIX`, and
`UPMS_B3_PATCHELF=PATCHELF_BINARY`. Run
`nice -n 19 python -m tests tests.test_gateb_b3_glue tests.test_gateb_b0d`.
The closed staging reproduction is in the [manifest](UPMS_Gate_B_Staging_Manifest_r2_2026-12-19.md).

## Current test and mutation evidence

The corrected broad suite passed 269 tests in 531.484 s. Its
modules were B-3 glue, B-0d, lock, host, enablement, ledger,
recovery, routing and upgrade. The fixture sentinel stayed clear.
The current B-0d, B-3, lock, host, ledger and recovery selection
passed 170 tests in 36.906 s. The installed E24 INVENTORY-to-READER
negative passed separately in 26.946 s. The isolated mutation baseline
passed 69 tests in 20.148 s. Earlier in this run the 269-test broad
selection failed at the 64 KiB `pg_dump` expectation. That failure
exposed the startup-query refusal reported above. The fixture
PostgreSQL cases ran on disposable roots. The B-0d and B-3 launch
witnesses model placement and procfs and run the native setup harness
without a real delegated cgroup. The isolated campaign ran each edit
on a fresh scratch copy. Compilation errors and sentinel exceptions
were excluded as kills. The package integrity mutant alone used the
single package fixture case. Other negative copies omitted the
independent PostgreSQL package tests.

| Mutant | Outcome | Guard |
|---|---|---|
| M1 | Killed | Birth hold |
| M2 | Killed | Latch before callback failure |
| M3 | Killed | Sibling first access |
| M4 | Obsolete | Removed descriptor duplication branch |
| M5 | Killed | Close child descriptors above 2 |
| M6 | Killed | Restore default signal dispositions |
| M7 | Killed | Clear the signal mask |
| M8 | Killed | Receipt follows the first-access checks |
| M9 | Killed | Refuse a non-cgroup2 descriptor |
| M10 | Obsolete | Removed memfd and seals |
| M11 | Killed | Executable digest |
| M12 | Killed | Authority recheck |
| M13 | Killed | Post-launch readback |
| M14 | Killed | Agreement of repeated process samples |
| M15 | Killed | Descriptor relist |
| M16 | Killed | Mount namespace identity |
| M17 | Killed | Task start-time recheck |
| M18 | Killed | Parent pin before group creation |
| M19 | Killed | Owner use exclusion |
| M20 | Killed | Executable identity readback |
| M21 | Killed | Service-account scope |
| M22 | Killed | ELF format |
| M23 | Killed | Exact cgroup readback |
| M24 | Killed | Executable mode |
| M25 | Killed | Recheck the socket pin after packet assembly |
| M26 | Killed | Require the libpq peer account |
| M27 | Killed | Empty TCP listen address in the packet |
| M28 | Killed | Zero source temporary-file limit in the packet |
| M29 | Killed | Explicitly empty libpq host address |
| M30 | Killed | Verify the loader, library and share-file digests |

## Realized results and null envelope

This run produced and reviewed engineering fixture results that bear
on Gate B admission. The materiality boundary was whether a result
can change launch before first access, source spill, the runtime
selected by PostgreSQL, cleanup, or READER authority. The executed
paths include configuration precedence, zero-byte spill refusal,
fixture peer mismatch, Unix-only packets, mount and path drift,
loader, dependency and share resolution, protected child setup,
selector, and staged closed controls. The fixture integrated the
PostgreSQL client and server on generated data and inspected its
bound sinks.

Materially unexamined areas include the numeric profile bound and
full UPMS data capture or image verification, the real owner and
service credential domains, actual delegated cgroup placement,
installed keys and ciphertext custody, the physical encrypted
allocation and real mount topology, reboot and last-use during
real races, restored verification spill, and the staged open
configuration. No B-3 or live Gate B run supplied evidence. No
scientific conclusion or acceptance resulted. No agents were
launched.

## Variant count and lineage

The current isolated mutation campaign evaluated 28 single-edit
variants and one positive baseline. Twenty-two edits rerun
s16cb3c's applicable M1–M24 set, including its stronger M14 and
M19 cuts. Six new edits cover the socket, zero-spill and runtime
inventory guards. M4 and M10 had no remaining branch. The criterion
for a kill was a behavior failure in the applicable fixture oracle.
None of the negative variants was a candidate for selection.

The runtime lineage used three forms across the reviewed work.
R1 used descriptor execution. S16cb3c copied the exact existing
binary and observed the build-prefix fallback. S16cb3e used the
relocatable source release with private loader and transitive
library binding. Copies that missed module files or resolved
a transitive library on the host were diagnostic attempts to
realize the third form. The selected fixture form had to run all
five E24 binaries, show the installed share pathname and prove
the server's share lookup. The fixture build options came from
this run and do not select a qualified production build.

The spill lineage has four cases. S16cb3d observed a default
external spill with `TMPDIR` aimed at verification scratch.
Claude set zero in its disposable session and observed the forced
sort refusal. S16cb3e put zero on the server command line and
exercised paired startup settings of 64 KiB and the upstream 4 MiB
default. The 4 MiB leg was added after the 64 KiB dump refusal.
Both forced-sort sessions used 64 KiB. The 4 MiB case gives a
positive small dump control. It does not recommend a profile
memory setting or replace the empty-schema refusal. There was
no held-out data or workload search. No full-demand input was
selected from these cases.

## Stop history and earlier evidence
### Historical stop in s16cb3d

The report at the time of the decision had SHA-256
`4e7e6b9940ddabdf6622429f47fa49209d28b3dc5e34d17b564b464bf14eb8f5`.

**SERIOUS CHALLENGE — route to the owner of 0.42 §B3.2 and §B3.4.**
The source postmaster rule says: “The source postmaster's working
directory is the pinned source directory. Its `TMPDIR` and sort-spill
locations point into `scratch:verify`.” The witness says: “Forced sort
spill lands only in `scratch:verify`.” The pinned source is separate from
verification scratch. §B2.2 requires no mount below the allocation.
[0.42](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#b3-encrypted-scratch-plaintext-sinks-and-the-recovery-key)

The pinned PostgreSQL 16.15 writes default sort files under
`base/pgsql_tmp` in its data directory. An ordinary external tablespace
requires an absolute location. The current source admission refuses a
nonempty `pg_tblspc`. A nested mount would conflict with §B2.2. The current
approved workload and layout provide no bound route to the required
sink. This run stopped before changing the E24 caller or its authority.
The owner needs to resolve the source spill requirement for this profile.
[PostgreSQL 16.15 spill path](https://raw.githubusercontent.com/postgres/postgres/REL_16_15/src/backend/storage/file/fd.c#L1582-L1695)
[PostgreSQL 16.15 tablespace location](https://raw.githubusercontent.com/postgres/postgres/REL_16_15/src/backend/commands/tablespace.c#L227-L247)

### Evidence and limits

One disposable test used the pinned PostgreSQL server
`beb140ed6132ef48bbba880efab3532692ed65f844fd674e009aa44b3dfe6e85`.
It set the source postmaster's `TMPDIR` to verification scratch, used a
private Unix socket and left `temp_tablespaces` empty. A read-only
statement sorted 60,000 generated rows at 64 KiB `work_mem`. The sort
reported external merge and 2,424 KiB of disk use. PostgreSQL logged
temporary files of 2,482,176 and 840,000 bytes under the live cluster's
`base/pgsql_tmp`. Verification scratch had zero entries. The expected
counterexample test passed with zero real-host probes. It used
`nice -n 19 python -m tests b3_spill_probe`. The diagnostic fixture was
unenrolled. It exercised the real PostgreSQL spill path on synthetic
data. It did not exercise E24, full-demand READER, allocation mounts,
real cgroup placement, or secret handling. No agent was launched.

The socket decision authorized the narrow exception for the draft.
Its five implementation tests and the wrong-account negative are open.
The installed loader and share binding, E24 launcher, selector,
sink and key-free binding, and READER handoff remain open. F-1, F-2
and the F-10 consumer remain incomplete. The mutation results below
belong to s16cb3c. No mutants were rerun in s16cb3d. The closed fixture
staging state still applies. No source or test files changed in this run.
All 25 B-0d r3 hash rows matched. The owner tool's allocation layout,
the frozen model and tests, and the committed authority and L0/W25
files were outside the changes.

This run tested one source storage variant, the stock no-tablespace
source with `TMPDIR` in verification scratch. The exception does not
decide source spill placement. No alternate sink was selected. The
earlier executable variants and mutant lineage are recorded below.

## Historical stop in s16cb3c

The owner approved the socket exception after this stop. The stop
report then hashed to `b9703c0d2b7c9186bb3e051a39dce0551bff302cd767cbee7cd6d8953671e372`.
[Owner socket decision](UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md).

**SERIOUS CHALLENGE — route to the owner of 0.42 §B3.2.** Its
“Continuity before first access” rule says:

> Each child starts with its working directory set from the supervisor's held pin (`fchdir` before `exec`) and receives only paths relative to pinned directories.

The preceding rule names socket directories among the allocations to
verify. The existing E24 contract gives upgrade sessions an explicit
private socket directory and port. `upgrade_capture.py` passes the
session DSN to the pinned `pg_dump` and `pg_restore`. In PostgreSQL 16.15,
`is_unixsock_path` accepts an absolute path or an address starting with
`@`. `fe-connect.c` selects a hostname for a nonempty relative `host`.
A role-relative directory therefore fails to name the protected
file-backed Unix socket. An absolute directory passed to the workload
would conflict with the quoted sentence. An abstract address has no
directory on the pinned allocation. The owner must decide whether a
socket locator derived from the same pins under retained exclusion
is admissible, or revise the binding. This run stopped at that boundary.
The model, 0.42 and E24's launch and READER gates retain their existing bytes
or behavior. [0.42 §B3.2](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#b3-encrypted-scratch-plaintext-sinks-and-the-recovery-key)
[Migration contract 0.4](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md)
[PostgreSQL 16.15 socket-path predicate](https://raw.githubusercontent.com/postgres/postgres/REL_16_15/src/include/libpq/pqcomm.h#L51)
[PostgreSQL 16.15 host classification](https://raw.githubusercontent.com/postgres/postgres/REL_16_15/src/interfaces/libpq/fe-connect.c#L1080)


## Historical material findings from s16cb3c

1. The original B-0d stop findings are repaired in the proposed mechanism.
   The installed pin paths and the child-relative operands come from the
   same role map. Mount-ID changes and role mismatches refuse before
   creation. The sealed old inode and shared new lock inodes now have
   separate checks. The owner, reader and supervisor caller bytes cover
   selection of the common lock protocol and the readiness read. The
   installed cutover and credential separation remain unqualified.
2. The write-protected path fixture ran the exact six PostgreSQL 16.15
   programs at their copied paths and ran `postgres -D . -C port` against
   fixture config. `pg_config --sharedir` still returned the build prefix.
   The fixture inventoried runtime file bytes and a loader copy. Its direct
   exec used the host ELF interpreter. It did not prove that the installed
   loader, filesystem share lookups or production permissions match that
   inventory. The complete F-1 claim stays open.
3. The proc reader now follows kernel object references instead of
   interpreting the link text as a pathname. The self-FD census excludes
   only its own enumeration descriptor. The test models a pipe magic link
   with different readlink and following-stat results. The cgroup readback
   compares the name relative to the configured cgroup mount root.
   Service-account census, changed descriptors, changed task start time
   and replaced parent paths have fixture witnesses. A real census and
   delegated cgroup placement remain open.
4. Staging reproduced the closed r1 inventory byte for byte. Its selector
   still declares an empty enabled set. The installed selector consumer and F-launch caller remain held. The 0.42
   socket finding blocks the installed E24 spawn, workload and sink binding,
   and the full-demand READER handoff.
5. No agents were launched. The pinned program fixture, mutation driver,
   closed staging reproduction and primary upstream source check supplied
   the findings above.

## Historical stop in s16cb3b

The previous run found that B-0d r2 required every pin to spell
`alloc/<role>` even though the owner and installed entry used the
`mnt/upms` layout. Both live and verification paths refused before the
callback. The fixture spelling reached a synthetic callback, and a
symbolic alias refused on the no-follow walk. An extra allocation mount
would have conflicted with §B2.2. The run also found that the helper
checked the mode-000 legacy seal and new mode-0600 files against one UID.
With the root UID an unprivileged service could not open the new files
read/write. With the service UID the helper rejected the root-owned seal.

That run stopped before changing B-0d. Two scratch-only tests passed with
zero real-host probes. The first probe revision inherited intermediate
directory modes and failed before the intended check. The corrected
probe used 0700. Its SHA-256 was
`48d3b9c9d5f9e0176b800ad07f376b5b6023b0253b7736086f1bb6ae8d55f02d`.
The stop report before replacement hashed to
`d7901234af7c03c22a7a83699e9e6fe1d8e9bb9d9bc93c1cc59e488718ee0b20`.
The source head then was `01844f05d8c9e9f51e86746cf900f5d883fd75fb`.
D-147 then reopened the two findings for r3. The final checked branch was
`upms-increment-16c-merged` at
`f7007c03a501922f70a2da059afaad30c9e9ef94`. The intervening L0 commits
were made outside this run.

## Historical realized results and null envelope from s16cb3c

The run produced fixture evidence. No scientific result or Gate B exit was recorded.
Materiality means a check that can change creation, exclusion, last use,
READER, or staging admission. The pre-stop combined mechanism, host,
routing and lock run passed 156 tests. The PostgreSQL probe passed its
binary version and `-C` checks and exposed the share-prefix issue. The
independent staging fixture reproduced the 178-entry inventory.
The combined regression passed 175 tests through `python -m tests`
at nice 19. The command selected B-0d, B-3 glue, legacy locks, host
observations, enablement, ledger and recovery tests with the pinned
PostgreSQL probe enabled. After removing disconnected draft helpers,
the final focused suite passed 70 tests with the PostgreSQL probe enabled.
The final mutation baseline and the M14 and M19 rechecks ran separately.

The allocation topology, actual cgroup placement and kernel proc census,
separate installed credential domains, boot handoff, actual socket
session, real READER, live-key separation, full demand, physical close
and B-3 remain unverified. The source-level socket conflict does not
use an executed enrolled E24 trajectory. No software was installed or
enabled. The fixture runs reported zero real-host probes. There were no
commits or changes to frozen model, authority records, or L0/W25 files
by this run.

## Historical variants and mutation lineage

The earlier reviewer exercised the memfd form. This run selected the
write-protected path form by D-147 instruction. It checked the copied
binary and file tree by mode, custodian, identity and digest. A first
fixture probe failed on the intermediate directory mode. A later probe
showed the original share prefix. The final positive result keeps only
the executable and config-read credit. The launch witnesses also
corrected a fixture payload label and narrowed the synthetic mount
change to the intended allocation. No held-out observations were used.

The inherited review listed 24 mutant identities. This run exercised
22 behavior edits on separate scratch copies. It reran two edits, M14
with well-formed unequal samples and M19 with actual removal of the use
acquisitions. Every applicable mutant was killed. Two became obsolete
when the memfd implementation was removed. The baseline passed, and
compilation failures did not count as kills.

| Mutant | Result | Guard exercised |
|---|---|---|
| M1 | Killed | Hold on uncertain creation |
| M2 | Killed | Latch before a callback can raise |
| M3 | Killed | Sibling first access |
| M4 | Obsolete | The executable descriptor duplication branch was removed |
| M5 | Killed | Close all descriptors above 2 |
| M6 | Killed | Reset default signal dispositions |
| M7 | Killed | Clear the signal mask |
| M8 | Killed | Receipt follows the first-access checks |
| M9 | Killed | Refuse a non-cgroup2 file descriptor |
| M10 | Obsolete | Workload memfd and seals were removed |
| M11 | Killed | Executable digest |
| M12 | Killed | Authority recheck at creation |
| M13 | Killed | Post-launch readback |
| M14 | Killed | Exact repeated process sample |
| M15 | Killed | Descriptor relist |
| M16 | Killed | Mount namespace identity |
| M17 | Killed | Task start-time recheck |
| M18 | Killed | Parent check before creation |
| M19 | Killed | Owner use exclusions |
| M20 | Killed | Executable identity readback |
| M21 | Killed | Service-account scope |
| M22 | Killed | ELF check |
| M23 | Killed | Exact cgroup readback |
| M24 | Killed | Executable mode |


## Current change map and exact artifact bindings

Retain both earlier stops and the B-0d reopening. Replace the fixture
runtime and implement the two owner deltas at the launch-packet
boundary. Retain the closed installed gates. The amendment binds
this report and the staging manifest. The B-0d r3 amendment owns the
B-0d mechanism and test hashes.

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
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_4.md` | `2bd7b1ef57612312f5cd24dc8e953d19450e8b99661335fcc3ae9b775da36793` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_R1_Claude_Review_2026-12-19.md` | `c28156c343815df0a6966d9a20807bf3e87a02e9a66133aa05b37644b419bb83` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
