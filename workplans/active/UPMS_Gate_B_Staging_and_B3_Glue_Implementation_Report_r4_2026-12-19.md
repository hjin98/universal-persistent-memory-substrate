# UPMS Gate B staging and B-3 glue implementation report r4

19 December 2026 · SSDP 7.2.1 · Codex · Base `e13f8ff7c6efb29a73b04c699816cff94dd9c335`.
Working draft on `upms-increment-16c-merged`. Owner ratification and
independent review are pending. The installed E24 path holds before
private intake, READER, child creation and copy writing.

## 1. Material findings

- The old capture session receives private objects before starting
  PostgreSQL. Moving the log and signing secret reads would still
  leave the kit, selected archive and committer in the creating
  process. The helper fixture now starts before its intake callback.
  The callback constructs these objects after the helper replies.
- Moving a B-0d POSIX lock descriptor across processes would not move
  lock ownership. The helper takes the exclusions itself. The holder
  sends commands and gets pipe endpoints. It cannot issue a launch
  through an inherited lock descriptor.
- The installed `upgrade.py` E24 branch calls
  `upgrade_capture.installed_reader`. It retains the selector,
  exact INVENTORY destinations and missing full-demand refusal.
  Even a returning handoff cannot fall through to the legacy
  capture. The sealed side refuses legacy status, control-data,
  configuration, server, dump and restore programs before effect.
  The positive fixture calls `upgrade.run_e24_fixture` and the
  capture module's catalog, data and restore dispatch. This is
  executable launcher evidence. A positive installed PREPARED to
  READER to verified image run still needs B-5b.
- The legacy reference anchor has its own DSN and can invoke
  `pg_dump` or the startup configuration parser. It has no bound
  E24 endpoint in this revision. The installed boundary refuses
  those legacy packet paths. Reuse of the predecessor anchor
  as an enrolled launch target requires a reviewed admission
  binding. The recorded model, READER order and custody rules
  grant no extra socket, cleanup or launch authority here.
- The pinned fixture Python lacks the pidfd wrappers. The fixture
  uses the Linux x86-64 `pidfd_open` system call on that interpreter.
  Child commands use unique operation slots. A reaped PID cannot
  turn a stale child handle into a command for a later child.
- The persistent fixture directory exceeds the Unix socket address
  length limit. Fixture endpoints use a short procfs path through
  the test process's held scratch fd when needed. They check that
  it resolves to the same sidecar inode. The actual files and
  package copies live in the persistent run directory. The default
  workload address remains the verified absolute sidecar path.
- The R13 draft carries the two named verification-root sidecars
  and their closed child list. The fixture checked pathname socket
  entries and refused unknown children and a sidecar at another
  root. T-5 still needs owner ratification.
- B-0d code and rules did not change. The owner tool and its
  allocation layout, the model and its tests, 0.42, ratified
  records, L0 kit and existing review files stayed at the base.
  No new Serious Challenge to those authorities arose.
  The r3 review was outside this run and was pending.

### Key material and its boundary

| Object with private material | Existing E24 path | r4 fixture boundary |
|---|---|---|
| `archive.Kit.recovery_identity` and its parsed identity | The selected kit is already in `capture_prepared` and later unwraps the image in `open_verified`. | The intake callback runs after the helper startup receipt. No kit object or recovery identity is an input to the producer. |
| `archive.Validated._identity`, validated archive and extracted contents | Archive validation binds the kit identity into the archive object. The object can open its key part or name plaintext-bearing files. | The intake callback retains this object and all contents. Pins identify allocation directories. The launch protocol has no archive input or archive-file descriptor. |
| `Committer.request_key`, cache and reader | The committer is passed into capture. Its request key derives from the log key. Its KMS and cache may supply scope or unit keys. | The callback creates the committer and leaves it with the holder. No service object or private connection state goes to the producer. |
| Recovery-log and signing secrets | `reader.kms.get_secret` supplies the log key and private signer. The local key exporter supplies scope keys. The encoded keys component contains the log and scope secrets. | These objects stay with the holder. A restore process receives the database stream directly on its own pipe. The helper closes its copies of all data-pipe ends before another launch. |
| Verification unwrap, restored keys and keyed reader | `open_verified` uses the recovery identity. The holder parses the key component, populates the protected store and creates a second committer. | No decrypted content, KMS capability, request key or keyed reader is a control-channel value. |
| Owner recovery media and mapping keys | The owner supplies those keys through its own separate custody path. | The helper receives no key for an allocation, mapping, KMS, signer or recovery archive. |

`run_e24_fixture` calls `start_public_helper` before `accept_private`.
The fork, isolated peer setup, cutover verification and lock
acquisitions happen before the ready receipt. The child creation
callback belongs to that helper. Command frames contain operations
and an exact snapshot where applicable. The program derives arguments,
environment and pipe mappings from the public scope. The fixture
operator supplies the authorizer and placement/readback seams. The
qualified installed intake and public model admission remain open.

### Lock and death witnesses

The helper owns the B-0d tokens. The key holder borrows launch
service through its authenticated channel. Shared lifecycle, shared
launch barrier and shared reachable-use locks cover each birth.
The helper acquired endpoint and instance locks on the exact tested
inodes. The opposing owner could not take lifecycle while the helper
held it. On helper death the owner's last-use function reached
`populated 1` and held before its reference census. The holder also
refused a further launch and a new helper in the same process.
On key-holder death the helper retained lifecycle with a live child.
A fresh launcher refused before fork while the parent was populated.
After drain a fresh key-free process took a fresh scope. The old
attempt directory stayed present on both failure legs.

## 2. Realized results and null envelope

The run produced fixture results and gate evidence. It used the
relocated PostgreSQL 16.15 build, real Unix peer credentials, real
PIDs, real POSIX lock conflicts, PostgreSQL reads, dumps and a restore.
It instrumented six births, covering both postmasters, both source
dumps, verification restore and verification catalog. The observer
read private writable mappings, environ and cmdline for the helper
and each paused child before exec. It found all eight random
canaries in the holder and zero in the helper and children. It
scanned without exporting memory or secret values. The structural
test independently checked intake order. Invalid key bytes refused
before send. Wrong credentials and request descriptors refused.

Coverage ends at this fixture. The composed PostgreSQL witness
supplies atomic placement and cgroup population/readback seams.
The separate native fixture covers first access, descriptor closure
and the signal envelope. This run did not qualify kernel delegated
cgroup placement, production procfs census, cross-UID owner access,
effective NSS and loader policy, real host memory policy, a live
close or restart, production provisioning, or B-5b full-demand
capture and custody. The legacy image regression can exercise
real synthetic image data without supplying any of those claims.
Materiality here is a change to launch authority, secret inheritance,
exclusion, descendant accounting, input binding, or a protected
sink. No D1 or D2 outcome was assessed.

## 3. Evidence, variants and lineage

Evidence is under `R/.dev/logs/s16cb3g`. The runs used
`nice -n 19 python -m tests`. The fixture sentinel checks the
real Gate B host roots. Native artifacts use the supplied package
and patchelf. See the [staging manifest](UPMS_Gate_B_Staging_Manifest_r4_2026-12-19.md)
for exact bindings and artifact scope.

| Run | Result |
|---|---|
| Initial B-3 iteration | 29 tests. One error exposed the missing pidfd wrapper. |
| Earlier B-3, B-0d and Gate B upgrade aggregate | 133 passed. This predates the final child-slot and legacy-probe bindings. |
| B-3 r4 and installed E24 refusal | 37 passed. `b3-r4-final.log`. |
| Legacy image regression | 42 passed. `legacy-image-r4.log`. |
| Nine single-edit guard variants | Nine caught. The legacy-probe oracle used valid inputs and explicit first-effect sentinels on rerun. |

The variants delayed private intake, sent private bytes, ignored
packet credentials, accepted request descriptors, changed the
endpoint lock key, allowed same-holder restart, dropped the orphan
hold, skipped the populated pre-fork check, and bypassed the legacy
probe fence. A kill required the relevant assertion or first-effect
sentinel to fire. In the late-intake case both the source-order
test and memory witness failed. The initial legacy-probe mutant
hit incomplete test inputs. The repaired oracle reached both the
program invocation and prelaunch directory sentinels.
All mutations ran in a disposable source copy. The repaired
baseline keeps the same fork-and-channel design. The initial run,
aggregate, and exact reruns track development revisions and share
fixture data. No held-out data were used. The mutation results did
not select a production setting.

The sentinel reported zero real-host Gate B probes for both final suites.

No sub-agents ran on this task. Commands and local fixture tools
supplied the observations above. No privileged host action or
real-host Gate B probe was authorized. No Git write was performed.
