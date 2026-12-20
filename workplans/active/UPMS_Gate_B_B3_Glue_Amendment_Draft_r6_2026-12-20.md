# UPMS Gate B B-3 glue amendment draft r6

## Change map

| Finding | r6 change |
|---|---|
| F-R6-01 | Add guard negatives and PostgreSQL plan, key and collation refusals. See the implementation report for mutation results. |
| F-R6-02 | Bind the three option (a) inventory names to a future owner decision. |
| F-R6-03 | Use an explicit fixture exec environment. Check a closed name list in the helper bootstrap. |
| F-R6-04 | Stop direct children on a lost channel while the holder lives. Preserve the holder-death watch. |
| F-R6-05 | Name both empty-cluster producers. Keep both routes held under SC-R5-INIT. |
| F-R6-06 | Use checked anchor sessions for schema migration and restored-cut inspection. |
| F-R6-07 | Use verbose cursor plans to see select-list subplans. |
| F-R6-08 | Give source statements a five-minute fixture limit. Carry the full capture time and plan proof. |
| F-R6-09 | Check fixture descriptor identities at birth. Carry the installed post-exec witness. |
| F-R6-10 | Hold legacy archive discovery before listing or fetching candidates. |
| F-R6-11 | Bind the selection directory by descriptor. Check the part hash during input and size deadlines by operation. |
| F-R6-12 | R13 r3 binds this amendment and makes the inventory and capacity duties explicit. |
| F-CAP3-02, F-CAP3-03 | Bind WAL, lock and connection settings and checksum state in the fixture launch. |
| F-CAP5-01, F-CAP5-02, F-CAP5-03 | Carry 98,304 stopped relation pages. Propose the paced anchor and its measured limit. Budget the verifier commit sync in its deadline. |

20 December 2026 · SSDP 7.2.1 · Codex · Fixture proposal

This draft revises B-3 r5 at base `a5f572a20995558915b3af80ce6941761a7eacd3`.
The staging manifest binds the exact inputs and candidate. Carry r5 except
where the rules below revise it. The installed E24 reader stays held.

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
the remainder when a selection reader closes early. Restore loads require
complete input. An archive test restore uses a peer-checked connection for
migration and a new peer-checked connection for cut inspection.

### SC-R5-INIT · Both empty clusters stay held

Route (i) is the fixture proposal. The helper names `anchor-init` and
`verify-init`. It exclusively creates the anchor directory. It requires the
held verifier destination to be empty. Birth occurs in the attempt group.
The PostgreSQL package supplies `initdb` and its backend. Bind the resolved
`/bin/sh` fingerprint at launch and set `PATH` to a checked empty directory
in the package. The shell cannot find the host `locale` utility. The source
fixture uses C collation and checksums on. Both scratch initializers use C
collation and checksums off. Before the scratch postmaster starts, require
successful initialization and read back clean stopped control data. Compare
identifiers across all three clusters. Repeat stopped readback after shutdown
in the fixture.

Route (ii) would initialize two templates independently. The anchor and
verifier templates need distinct system identifiers and neither may share the
source's identifier. The owner must name the trusted template producer, bind
the exact empty inventories and authorize a §B3.2 writer for the copy into
each held scratch sink. The fixture does not exercise template transfer.

Both choices require the owner. The choice of route (i) also needs a decision
on whether containment of bootstrap descendants suffices or whether each
descendant needs its own first-access witness.

## Rule 5 · Source bounds and effective settings

Retain the v5 logical oracle. Check verbose JSON plans for explicit
non-streaming nodes and hashed subplans, including expressions in `Output`.
The five-minute source statement timeout bounds an individual server
statement. A cursor can make multiple fetches. The complete source window,
one redo epoch, fixed pruning horizon, serialized relation reads including
client startup, and all planning cases still need proof at the admitted bound.

Use capacity r5 §§4–5 as the proposed fixture pins. All three postmasters use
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

Use operation-specific fixture stream deadlines. For verifier restore,
reserve 120 seconds for fixed work, 40 seconds for 320 MiB input at an
assumed 8 MiB/s, and 192 seconds for up to 1,536 MiB of final relation sync at
that same rate. Apply the 352-second budget through child exit. These rates
are proposed inputs. Qualify them on the slowest pinned generation.
The fresh-object restore shape and fixed metadata WAL budget still need
their full verification evidence.

For each anchor restore, use one peer-checked checkpoint session. Baseline
before the pipe opens and check the end of the restore. Pause new input at
8 MiB actually delivered or 64 MiB inserted from the observed redo position
baseline. Keep output draining. Require confirmed checkpoint completion,
an advanced checkpoint record and WAL segment readback before resuming.
Sample allocated WAL bytes and hold above 288 MiB. B-5b and L3 still owe
transient peaks, data queued past the pause, index split and expansion cases,
checkpoint overlap and the measured hard-quota schedule through stop. Gate C
owes the fit of its actual writers, exchange and retained original.

## B-0d r4 carry

Keep the ratified B-0d r4 bindings and both caller-text repairs carried by
B-3 r5. This revision uses those existing mechanisms. A separate B-0d
amendment and owner-tool amendment are needed for installed control-group
provisioning and project quotas. They require their own review and
ratification.
