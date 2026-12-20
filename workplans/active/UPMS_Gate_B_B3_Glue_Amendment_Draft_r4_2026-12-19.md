# UPMS Gate B B-3 glue amendment draft r4

19 December 2026 · SSDP 7.2.1 · Codex · Proposed · Installed E24 held.

Apply this delta to [B-3 r3](UPMS_Gate_B_B3_Glue_Amendment_Draft_r3_2026-12-19.md).
Carry its rules 1 through 7. Move the proposed T-5 change in rule 4
to the [separate R13 amendment](UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r1_2026-12-19.md).
Replace rule 8 with the text below. The file and evidence hashes are
in [staging manifest r4](UPMS_Gate_B_Staging_Manifest_r4_2026-12-19.md).

| Authority | SHA-256 |
|---|---|
| Key-free launch decision at `155f8de` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| 0.42 allocation contract | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| B-0d r4 amendment draft | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |

[Key-free launch decision](UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md)

## Rule 8 · E24 start and launch authority

Start the producer when the fresh supervisor starts, before any
private intake or worker thread. Pass only the public launch scope.
The scope names the exact boot and attempt, enrolled instance and
configured endpoint, verified live and verification pins, exact
verification destination, and checked program and native inventories.
Keep the READER selection, exact INVENTORY copy plan, profile demand
and independent inner gate. A public handoff must be bound to the
current held admission. The fixture takes a declared scope and an
authorization callback. The installed scope still needs the B-5b
admission producer.

The producer owns the process-local cutover verifier. It acquires
the exact B-0d endpoint cutover and endpoint lease, instance exclusion
and shared lifecycle lock. It takes the shared launch barrier and
the shared use locks for the reachable allocations at each birth.
Nested B-3 checks use the same acquisition objects. The key holder
uses the held scope through the channel. It holds no copy of a POSIX
record lock. No lock descriptor is transferred or reopened. The
installed positive must put public model admission in the process
that owns its tokens and give the key holder only the exact admitted
work. Acquiring the locks in the old key holder and sending descriptors
to the helper would leave the helper without the exclusions.

A private Unix sequenced-packet socket pair binds the two processes.
Check kernel credentials on every packet and use pidfds to detect
death. The producer accepts one command at a time. It accepts a
closed list of operations for the two postmasters, source catalog and
data dumps, verification catalog dump, and verification restore.
A dump names the exact exported snapshot. No launch packet accepts
an argument vector, environment, DSN, filesystem descriptor or
arbitrary content. Recipient and verification public material stays
with public admission where needed. PostgreSQL launch packets need
none of it. Each reply binds a one-use launch slot to the child PID
and three pipe ends. The producer owns wait and signal for that slot.
The key holder handles SQL and streams. A restore stream goes directly
from the key holder to the authorized child's pipe.

Wait for the authenticated startup receipt before accepting private
material. The helper rechecks pins, socket identity, the named
workload and authority at birth under exclusion. It creates the child
through the B-0d placement and first-access path. Keep the existing
identity, custody, and stop sequence. A process that holds an archive
kit, validated archive, KMS secret, decrypted archive content or
keyed reader cannot create the helper or an allocation-using child.

Legacy status, configuration and control probes refuse on the sealed
B-0d side. The old prepared-image code remains behind its ordinary
LAUNCH guard. The installed E24 reader stops at its current prelaunch
gate. An unexpected return from that gate still refuses. The fixture
startup entry can exercise the helper while that gate remains held.

## Death and restart

Loss of the helper ends the key holder's launch scope. It never
restarts the helper from the keyed process. Its lock ownership ends
on death. The fixed parent still accounts for children, including a
child whose reply was lost. A populated or unreadable parent holds
entry and §B3.2.4 effects. A clean restart needs a new process before
private intake, fresh locks and admission, and a checked empty parent.

Loss of the key holder ends dispatch. A birth already inside the
protected launch call may complete under the retained exclusion.
The helper leaves live children in the fixed parent and retains
its locks until it can read the parent empty. It may collect exit
statuses. It grants no cleanup, transfer, or automatic retry.
A deliberate drain with a live child holds. Explicit shutdown
targets only the exact postmaster the helper started. Normal drain
requires completed children and the empty parent.

Scratch removal is a separate protected effect. S must establish
last use under the existing exclusive use and launch-barrier checks.
A retained allocation reference from either E24 process keeps it held.

## Change map

| Subject | r4 change |
|---|---|
| Key-free launch decision | Add producer startup before private intake, fixed operations, peer checks, pipe returns, exact lock ownership and death holds. |
| Installed E24 | Keep prelaunch refusal. Fence legacy program entry points on the B-0d side. Exercise the candidate producer with the capture and verification command consumers in an isolated fixture. |
| R13 T-5 | Move the socket sidecar row and paragraph to their own proposed amendment. |
| B-0d | Use the existing lock, parent and birth rules. No r5 change. |
