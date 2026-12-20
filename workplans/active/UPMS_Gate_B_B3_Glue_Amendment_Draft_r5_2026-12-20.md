# UPMS Gate B B-3 glue amendment draft r5

## Change map

| Finding | r5 change |
|---|---|
| SC-R4-1 | Propose option (a). Bind the independent anchor and ordinary archive selection to verification scratch. Hold the proposal for the owner. |
| F-R4-01 | Walk each table in unique non-null key order. Check the cursor plan. Use oracle `schema-44-logical-cut/v5`. |
| F-R4-02 | Limit UID drift checks to the observed process and service tasks. Treat an unrelated exit race as disappearance. |
| F-R4-03 | Add guard checks and exercise the source capture admission and dump readback with PostgreSQL. |
| F-R4-04 | Walk capture, verification and selection calls to find unfenced child creation. Check the direct source session and dump callers. |
| F-R4-05 | Carry the two deferred B-0d text repairs below. |
| F-R4-06 | Clear `primary_conninfo` and `primary_slot_name`. Refuse recovery signals and labels through the data pin. |
| F-R5-01 | Add control-data, configuration parser, socket and proposed anchor operations to the closed scope. |
| F-R5-02 | Reply to ordinary operation refusals. Keep poll, stop, cancel and drain available. |
| F-R5-03 | Latch private intake across forks. Check the public bootstrap environment and list descriptors in the birth witness. |
| F-R5-04 | Exercise helper and caller guards against single-guard changes. |
| F-R5-05 | Restate rules 4, 5 and 7. Name the helper's status, the last-use sampler and the exit order. |
| F-R5-06 | Take shared lifecycle and use locks in the key holder for each write phase. Check helper health at phase boundaries. |
| F-R5-07 | Drain child stderr and restore stdout. Retain a bounded private stderr tail. |
| F-R5-08 | Close unlisted descriptors through the hard descriptor limit. |
| F-R5-09 | Give startup, birth, status and streaming work separate deadlines. |
| F-R5-10 | Carry the helper in the B-0d caller rows. |
| F-R5-11 | Use uncompressed custom-format data dumps on both capture paths. |
| F-R5-12 | Bind creation here. Carry the observing UID and exclusive creation into R13 r2. |
| F-CAP2-01 | Check the payload revision ID and key ID when read. Route the remaining content limits to profile admission. |
| F-CAP2-02 | Bound ordinary archive expansion and members. Bind a separate image plaintext ceiling. |
| F-CAP2-05 | Check cut-sized source query plans and route remaining catalog bounds to full-demand evidence. |

20 December 2026 · SSDP 7.2.1 · Codex · Proposal · Installed E24 held.

Apply this draft after B-3 r4. Carry r3 rules 1, 2, 3 and 6. Replace
rules 4, 5, 7 and 8 with this draft. The integrating Claude session chose
index-order comparison under delegated D4 authority. The owner ratifies
that choice with r5. SC-R4-1 option (a) is a separate owner decision. The
anchor and selection text and code below remain held proposals. See the
[staging manifest](UPMS_Gate_B_Staging_Manifest_r5_2026-12-20.md) for exact inputs.

## Rule 4 · Socket identity, peer and allocation

The B-3 helper creates `source-socket` and `verify-socket` directly under
its held `scratch:verify` pin, with mode 0700. It uses exclusive `mkdir`
under shared lifecycle, launch barrier and scratch use. It creates
`pg_hba.conf` exclusively with mode 0600. The line is `local all
"<service-account>" peer`, with a final newline and a checked account name.
An existing directory holds until the separately authorized removal.
Recheck the scratch pin, directory identity, mount, owner and mode.

`LaunchHelper` binds the direct sessions and requests to one `_Producer`.
The producer owns the B-0d exclusions, the exact attempt and the child
slots. Compare `SO_PEERCRED` on the actual libpq session with the recorded
postmaster PID and service UID. Check the pathname socket inode, listener
PID and UID before generated database clients start. The pathname socket
is the absolute allocation operand permitted by the owner's exception.
`requirepeer` binds the service account. Empty `listen_addresses` and
explicit libpq options keep admission on the pathname socket. The source
postmaster starts from its live pin. The verifier starts from the scratch
pin and uses the exact held verification destination. Read back the
postmaster's actual data cwd. Use the fixed parent to account for all
postmasters, clients and descendants. Carry the archive, recovery command
and preload overrides. Also clear `primary_conninfo` and
`primary_slot_name`. Refuse `standby.signal`, `recovery.signal`,
`backup_label`, `tablespace_map` and an unexpected `postmaster.pid` through
the held pin before a postmaster starts.

### Held proposal for SC-R4-1

For option (a), the helper also exclusively creates `anchor-data`,
`anchor-socket` and `archive-selection` under the same verification
scratch pin and exclusion. The anchor's heap, indexes, WAL, temporary
files and socket stay in that class. The helper starts the independent
anchor postmaster and both data-only restore slots. It starts the anchor
catalog dump and its startup parser. The helper starts the two selection
`pg_restore -f -` slots for `canonical.event` and `canonical.tombstone`.
The key holder decrypts into `archive-selection`, feeds children through
pipes, and keeps the unwrapped kit and keys in protected memory. The
source, anchor and verifier use distinct checked system identifiers.
The legacy archive validation, column-read and data-load programs refuse
on the sealed side before their effects.

The fixture exercises `initdb` as an added anchor slot. The installed
initializer has an open workload binding. The pinned PostgreSQL 16.15
`src/bin/initdb/initdb.c` invokes the system shell through `popen` during
bootstrap. Starting `initdb` in the attempt group contains its descendants,
while the present package inventory only attests the PostgreSQL programs,
loader and files. **SERIOUS CHALLENGE SC-R5-INIT.** Resolve this at the
§B3.2 and workload-package boundary before an installed anchor start.
Bind and review the initializer's descendant executable and environment
closure, or provide an independently initialized empty cluster with a
checked provenance, distinct identity and approved transfer into the
held sink. Either route needs an exact first-access witness. The fixture
exercises the narrower top-level launch boundary.

Charge verification scratch for the concurrent high-water terms of the
verifier, anchor and selection. For each cluster include data, indexes,
WAL, temporary build files and metadata. For selection include the
compressed plaintext spool and extracted parts at the same time, tar and
file metadata, directory entries and per-file block rounding. Count all
three socket directories and any held partials. Account for file and
inode limits independently. `archive.validate` needs explicit expanded
byte and member ceilings on the proposed route. The image opener bounds
its own plaintext writes. The profile owner binds production values and
any compressed archive admission limit. The capture dump uses
`--format=custom --compress=none` for the database part. Count its full
size in the sealed image and spool terms. The capacity amendment is
separate and remains under its own owner.

If the owner chooses option (b), redesign both capture and verification
around independent evidence for the same cut, its catalog, role state,
recipient and archive-publication suffix. It needs a new oracle identity
and cross-family review. The present oracle's row comparison requires
an anchor or an independently reviewed replacement.

## Rule 5 · Source sessions and no spill

Put `temp_file_limit=0`, empty `temp_tablespaces`, `work_mem=4MB`,
`hash_mem_multiplier=1` and the three zero parallel-worker settings on
the source command line and libpq startup options. Default to read-only.
`LaunchHelper.connect` checks peer and the admitted session settings.
Read all role/database settings and routine `proconfig` in the source
catalog. Refuse a spill, memory or parallel override. Recheck the direct
session before each source dump. `_Producer` binds catalog and data dump
to the exact snapshot and source pathname. The source has one direct
session plus those two dump sessions. Listener identity probes carry no
SQL or private data. Application code does not change the source spill
settings.

The source and anchor require the C database collation. Compare full
canonical row encodings in primary-key or complete unique non-null
B-tree key order. Refuse an unorderable table. Check the cursor's JSON
plan before fetching. Reject Sort, Hash, Materialize and other unproved
nodes for these reads. Sequence state is a one-row read. The digest
identifier is `schema-44-logical-cut/v5`.

Use streaming cursor plans for the event-to-record and tombstone
lookups, idempotency-to-result lookups, and scope-key reference walks.
These use correlated index or scan work and no whole-data joins that
materialize either side. The remaining read authority and limits are in
the implementation report. Fail closed on any plan requiring source
temporary files. B-5b and L3 still owe full admitted-bound evidence.

## Rule 7 · Last use and exit order

O samples for owner effects. For S removal, first stop all workloads,
read the fixed parent empty, drain and reap the helper, and stop the
daemon, workers and other service-account processes. The key-holder
supervisor is the sole S sampler. It holds the exact exclusive use
locks and the exclusive launch barrier from empty-parent observation
through removal, sync and readback. Release its ordinary write-phase
pins before the census, subject to the enumerated cleanup exceptions.

The sampler reads all four UID fields and the observer's own tasks.
Compare scoped task identity and references twice. Re-read start time
and UIDs inside each observation. A change involving the service UID or
an observer task holds. An unrelated disappearance, including ESRCH,
can pass. Unreadable scoped state holds. The ten-second owner close
cutoff and cross-UID qualification remain B-0d conditions.

## Rule 8 · Helper, death and write phases

The helper is the key-free launch part of the supervisor under §B3.2.
It runs outside `upms-alloc` and owns the endpoint cutover, endpoint
lease, instance exclusion and shared lifecycle. Its open descriptors
and mappings count in the last-use census. Allocation-using workloads
are its children and run inside the one attempt group. They hold no
B-0d lock tokens. The key holder never receives a lock descriptor.

Start the fixture helper before threads and private intake. The fork
requires a fresh public pre-intake memory image and a credential-free
exec environment. Check named credential variables in both the current
and original environment. There is no production admission attestation
for the fork precondition. The key holder disables core dumps, latches
private intake immediately before the callback and never resets that
latch. Forked descendants inherit it. The latch gates helper bootstrap
and the draft supervisor's child launch.

Authenticate sequenced packets in both directions with kernel PID, UID
and GID. Check holder liveness again after parsing. Reject unknown
operations, fields, descriptors, malformed replies and truncation.
A launch reply binds the one-use slot to a PID and three pipes. Ordinary
refusals send a closed reason and leave control available. Counters,
status and signals use the exact child slot. Dispatch no new birth on a
post-launch hold. Stop and drain remain available. A stop is for a
postmaster. A cancel is for a client. The helper releases locks only on
normal empty-parent drain or process exit. On holder death it keeps
watch and exclusion until the parent empties. On helper death the
populated or unreadable fixed parent still holds new entry and last use.

The key holder checks health before each write phase. It holds its own
shared lifecycle and exact use locks through opening the archive or
image, sealing, and writing verification keys, payloads and the
restore stream. Recheck before a new restore or image publication
phase. A failed health check stops the next phase. If loss follows a
successful check, the holder's locks protect the current phase until
it ends. Keep the prepared fence and any residue for the governed exit.
Never restart the helper after private intake.

Use a 30-second startup receipt, a 120-second birth reply deadline,
and a five-second control reply deadline. Birth includes two package
inventory passes and first-access observation. Restore and dump streams
have a 120-second work deadline. Control-data and parser output are
bounded. Drain stdout and stderr concurrently where needed. Keep the
most recent 16 KiB of stderr in private memory. A refusal can use that
private diagnostic. Bound the core limit to zero and close unlisted
inherited descriptors through the hard limit.

Keep the installed READER hold and its independent inner refusal. An
unexpected reader handoff still refuses. Before enablement, bind the
exact public authority and paired child/sink proof in the B-5b producer.

## B-0d r4 carried text

Bind the [B-0d r4 owner ratification](UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md)
by SHA-256 `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669`.

- The owner tool calls `acquire(verifier=…)` and `observe_readiness`.
- `provision-b0d` exists only in the fixture build and refuses in the
  installed tool.
- The B-3 helper is also a caller of `Cutover`, `empty_parent`,
  `endpoint_key` and `Supervisor` through `DraftSupervisor`.
