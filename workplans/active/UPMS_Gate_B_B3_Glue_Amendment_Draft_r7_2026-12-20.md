# UPMS Gate B B-3 glue amendment draft r7

20 December 2026 · SSDP 7.2.1 · Codex · Fixture proposal

This draft revises B-3 r6 on base `b5842f80ae4ce511e3047d90da83d52d2e6d178b`.
The staging manifest binds the inputs and candidate. Carry r6 where this
draft makes no revision. The integrating session selected capacity r6 §§4–5
for B-3's fixture deadlines. The capacity amendment remains a proposal.
Installed E24 READER stays held.

| Binding | SHA-256 |
|---|---|
| `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| `UPMS_Gate_B_B3_Glue_R6_and_R13_Sidecar_R3_Claude_Review_2026-12-20.md` | `de46357da2b3bc052a4762e0018d0ac69bc6400a9f3806b1d8659b1d55a3414f` |

## Change map

| Finding | r7 change |
|---|---|
| F-R7-01 | Target each new guard and rerun the review and predecessor controls. The implementation report records the result and scope of each campaign. |
| F-R7-02 | Bind capacity r6. Hold opaque verifier restore, give CREATE DATABASE its own fixture deadline and check checkpoint privilege. |
| F-R7-03 | Bind the fixture shell ELF, host loader and host libc to a frozen fixture manifest. Keep the package-runtime option proposed. |
| F-R7-04 | Distinguish direct source statements from the dump child and carry the dump deadline through exit. |
| F-R7-05 | Wrap checkpoint and stopped-control errors, join the checkpoint worker before releasing the connection, and sample by input byte progress. |
| F-R7-06 | Compare reopened selected key, log and payload bytes to signed part digests before use. |
| F-R7-07 | Check the verifier's fresh-cluster inventory before any stage write. Carry the installed inventory and residual-WAL qualification. |
| F-R7-08 | Exclude the mutable README index from the staging manifest. |

## Rule 4 · Socket, cluster and archive sinks

Keep the R13 source and verifier sidecars. The installed inventory refuses
`anchor-data`, `archive-selection` and `anchor-socket`. A future reviewed
revision may set `_OPTION_A_OWNER_DECISION_SHA256` only to the exact product
owner record choosing SC-R4-1 option (a) and authorizing these rows. The
names still hold at every other inventory root. The fixture tests the enabled
classification with a synthetic binding.

The helper provisions the held fixture sinks. The key holder opens the
archive selection under the scratch use lock. The helper sends the directory
descriptor over its authenticated channel. The holder rechecks the directory
identity, owner, mode and mount against the scratch pin. Walk and open the
parts relative to that descriptor. Reject linked part files and linked
directories. Check the signed part hash on the input descriptor, including
the remainder when a selection reader closes early. Reopened key, log and
payload reads verify the same bytes presented to consumers against the
signed part digest. Restore loads require complete input. An archive test restore uses a peer-checked connection for
migration and a new peer-checked connection for cut inspection.

### SC-R5-INIT · Both empty clusters stay held

Route (i) is the fixture proposal. The helper names `anchor-init` and
`verify-init`. It exclusively creates the anchor directory. It requires the
held verifier destination to be empty. Birth occurs in the attempt group.
The PostgreSQL package supplies `initdb` and its backend. Bind the resolved
`/bin/sh` ELF and the host loader and libc fingerprints at launch. Require
the shell ELF's interpreter to name the pinned loader path. The fixture
reads expected hashes from `tests/gateb_b3_initializer_fingerprints.json`.
Set `PATH` to a checked empty directory in the package. The shell cannot find the host `locale` utility. The source
fixture uses C collation and checksums on. Both scratch initializers use C
collation and checksums off. Before the scratch postmaster starts, require
successful initialization and read back clean stopped control data. Compare
identifiers across all three clusters. Repeat stopped readback after shutdown
in the fixture.

Route (i′) would run the host shell ELF on the package's own loader and
libc. The owner would need an attested way to select that runtime for
PostgreSQL's shell invocation.

Route (ii) would initialize two templates independently. The anchor and
verifier templates need distinct system identifiers and neither may share the
source's identifier. The owner must name the trusted template producer, bind
the exact empty inventories and authorize a §B3.2 writer for the copy into
each held scratch sink. The fixture does not exercise template transfer.

Each route requires the owner. Routes (i) and (i′) also require a decision
on whether containment of bootstrap descendants suffices or whether each
descendant needs its own first-access witness. Route (i) uses fixed host
runtime locations in the disposable fixture. Installed loader resolution,
its configuration and per-descendant execution remain qualification duties.

## Rule 5 · Source bounds and effective settings

Retain the v5 logical oracle. Check verbose JSON plans for explicit
non-streaming nodes and hashed subplans, including expressions in `Output`.
The five-minute source statement timeout covers each direct supervisor
statement. A cursor can make multiple fetches. PostgreSQL 16.15
`pg_dump` resets its own statement and lock timeouts. The helper stream
budget covers the supervised dump from birth reply through exit, including
the 160-second data-dump budget and the 120-second catalog-dump budget.
The no-spill options and startup readback still apply. The complete source window,
one redo epoch, fixed pruning horizon, serialized relation reads including
client startup, and all planning cases still need proof at the admitted bound.

Use capacity r6 §§4–5 as the proposed fixture pins. All three postmasters use
`wal_log_hints=off`, no WAL senders or replication slots, 640 locks per
transaction, zero prepared transactions, one autovacuum worker slot and
eight connections. Pin the source to replica WAL with 4 GiB max WAL and a
one-day checkpoint timeout. Pin the anchor to replica WAL with 128 MiB max
WAL, five minutes and recycling on. Pin the verifier to minimal WAL with
`wal_skip_threshold=0`, 4 GiB max WAL, one day and recycling off. Read back
the effective pins, checksum state and block and WAL segment sizes on the
peer-checked sessions. Refuse applicable role, database and function
overrides. Keep the source checksum state on and the two scratch states off.

Carry the proposed stopped ceiling of 98,304 relation pages of 8 KiB each
alongside the 1 GiB source space ceiling. These are separate counts. Source
growth is proposed at 1,024 MiB and the instance budget at 7,624 MiB. B-5b
still owes the dense stopped relation walk, the consistency checks, and the
near-bound source and verifier proofs. The fixture hooks give no credit for
real volume fit or a deployed hard quota.

## Rules 7 and 8 · Helper health, stream timing and stop

Start the fork helper in an exec environment with a closed list of public
fixture assignments. Refuse names outside it in the initial and current
environments. Keep the inherited pre-intake latch and the public memory
precondition. The isolated tests exercise a fresh interpreter from a shell
with synthetic credential names.

An undeliverable launch reply loses the channel. When a holder is alive,
cancel live client slots and stop live postmasters. Reap what exits and
watch the attempt parent. A post-birth refusal stops that child and preserves
the control channel when the reply can be delivered. Holder death still
keeps exclusion and watches the parent. A signal, timeout or reply does
not grant drain, removal or publication.

The verifier restore needs an admitted table of contents and operation
boundaries through the completion of each SQL or COPY operation, including
the COMMIT and its pending relation-file sync. The current single-transaction
`pg_restore` stdin stream and exit status cannot observe those boundaries.
The verifier load and the helper's `verify-restore` request hold with
`b3_verifier_restore_operation_deadlines_unproved`. Verification refuses
before custody extraction, key import, payload publication or database
restore. Keep the one-hour outer window and capacity r6's maximum-cost WAL
ledger as obligations for a future verifier implementation.

A separate fixture probe runs fixed `CREATE DATABASE upms_verify_stage
TEMPLATE template0 STRATEGY WAL_LOG` on the peer-checked verifier under the
verification write phase. Bind the stock template identity and admit at most
32 MiB for its database, with a provisional 30-second operation deadline
through the command result. The fixture sizing is 4 seconds at an assumed
8 MiB/s plus 26 seconds for sync, catalog work and margin. The client deadline
and server statement timeout bound the probe. A deadline refusal retains the
stage residue and requires attempt drain before any release. The stage probe
gives no credit for the held restore, a full-bound sync margin or the
maximum-cost WAL ledger.

Before a verifier load or stage probe, require the fresh PostgreSQL 16
inventory, including the expected bootstrap role and databases, absence of
post-bootstrap roles, memberships, tablespaces, schemas, relations, functions,
types and dependencies, only the built-in extension, and no large objects or
role/database overrides. Check stock catalogs with OID-bearing rows for
objects added after bootstrap, including standalone objects with no user
dependencies. Check large objects explicitly because callers can request a
low OID. The inventory combines catalog checks with exclusive initialization,
stopped control and peer checks. The installed exact template
and full command ledger remain open.

For each anchor restore, use one peer-checked checkpoint session. Require
effective `pg_checkpoint` privilege or superuser status. Baseline before
the pipe opens and check the end of the restore. Sample at 1 MiB of input
progress and at boundaries. Pause at 8 MiB actually delivered or on a sample
at 64 MiB inserted from the older applicable redo point. Keep output
draining. Give each checkpoint 30 seconds and require confirmed completion,
an advanced checkpoint record and WAL segment readback before resuming.
Cancel and join a pending worker before releasing its session. Hold above
288 MiB sampled allocated WAL. The outer stream budget allows 120 seconds
of fixed work, 72 seconds for 576 MiB at 8 MiB/s, and up to 74 checkpoint
windows for the nominal slice schedule and endpoints. Triggering additional
pauses can exhaust this fixture budget. Timeout preserves the fence.

B-5b and L3 still owe transient peaks, the pipe pause acknowledgement and
unresolved bytes in flight as separate observations, index split and expansion
cases, checkpoint overlap and the measured hard-quota schedule through stop.
Gate C owes the fit of its actual writers, exchange and retained original.

## B-0d r4 carry

Keep the ratified B-0d r4 bindings and both caller-text repairs carried by
B-3 r5. This revision uses those existing mechanisms. A separate B-0d
amendment and owner-tool amendment are needed for installed control-group
provisioning and project quotas. They require their own review and
ratification.
