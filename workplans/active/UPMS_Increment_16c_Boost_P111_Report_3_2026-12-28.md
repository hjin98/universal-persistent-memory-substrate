# P111 round 3 · Writes on a slow mirror · 28 December 2026

SSDP 7.2.1 · D4 0.86 and ratified amendments · schema 51

| Finding | Disposition |
|---|---|
| F-RP111-07 | Reproduced 0/10 stages at 0.3 s per sync on entry. A completed staging syscall, even after a refusal, can give the same mirror one longer, bounded attempt. That attempt rechecks the binding and stages fresh bytes. Checkpoint bytes use the position that actually commits. |
| F-RP111-08 | Reproduced a dropped publication during a sweep. Wait for the producer lease before taking the commit lock. Reuse the lease for primary spool custody and delete its one-caller wrapper. |
| F-RP111-09 | Reproduced a busy repository vetoing its predecessor's attestation. Pin the resolved locator. Its identity lets the owner attest a former target while a busy current target still refuses. A changed alias cannot redirect writes. |
| F-RP111-10 | Reproduced loss of both stage and final name. Undo a late link or replacement. A timely name stays if cleanup or later verification times out. A retry must still verify durability. |
| F-RP111-11 and the reviewer's three faults | Purge rejects a changed binding, epoch or unit set. A stopped naming call releases its guard near 0.5 s. Refused admission names nothing and refused staging cleans up. |
| Rotation and F-RP111-03 | Read known inventory names before scanning the repository so rotation cannot resurrect a withdrawn row. Imported the lead's independent directory listings, test and fault verbatim. |

Staging queue, naming and binding checks still get 0.5 s. A measured step of duration `t` gives
one admitted stage up to `min(8 s, 0.5 s + 4t)`, enough for two 3 s syncs plus lookup and verification.
A hung step earns no allowance. Further stages refuse promptly while that worker is hung.
The §13.2 two-second fence starts at barrier commit.
§16 permits a removal to wait for one writer already under way. The 60 s key deadline still applies.
**SERIOUS CHALLENGE (D4 §13.2).** Successful slow correction and redaction calls took
4.3–23.3 s against the 2 s acknowledgement target. Reported post-commit fences took at most 0.035 s.

| Transaction staging site and write | 0.3 s | 1 s | 3 s | Hung sync |
|---|---:|---:|---:|---|
| `capture.apply` · checkpoint save | 2 | 2 | 3 | Refused, then the same request finished after release |
| `lifecycle._stage_payload` · plain, checkpoint and rendering corrections plus immediate redaction | 2 each | 2 each | 3 each | Same, all four |
| `lifecycle._publish` · prepared redaction | 2 | 2 | 3 | Same |

The clock model and wall-clock doubles gave the same counts with 1 s listings. Both checkpoint
forms advanced the head after refusal and verified the committed watermark in mirror bytes.
[Wall-clock run](../../scratch/logs/r3-wall-stages.log)

**Verification.** `src` +92/−47 against round 2. All 14 runtime Gate B pins match F175, including
layout `b8e4026a…`. All 578 cases passed across 11 whole modules with Unix sockets.
Modules were `test_p106`, `test_p111`, `test_p111_round3`, `test_replica`, `test_restore_assembly`,
`test_logged`, `test_objectstore`, `test_deletion`, `test_backup`, `test_archive_custody` and
`test_gateb_layout`. No requested case was sandbox-blocked. The 18 new faults include the lead's
listing fault and an explicit 4 s naming limit. All 18 and nine carried faults were killed. The copied listing fault
tripped the store’s retained-stage guard. All 5,150 anchors hold. [Fault results](../../scratch/logs/r3-fault-index.log)
[Carried witness changes](../../scratch/logs/r3-carried-witnesses.log)

**Closing.** The entry probes confirmed the four reported defects. Checkpoint retries needed fresh
ciphertext after the position changed. A redirected repository alias required pinning the resolved locator.
No agents ran.
Three variants were assessed. The entry control ran, the review diff was inspected, and the
bounded retry with the lead's listing repair ran. The fault variants descend singly from the repair.
Searched D4 §§12.6, 13.2, 14, 15, 16, A7, core §§12.7/14.2 and the P106/P110 records. D1 and D2 were outside
scope. The issued-kernel-call and 60 s key-queue tensions remain, with F-P106-01/-02, F-RP106-05/-07
and F-RP110-03 still open. Live mounts, power loss, real owner actions, the full V-16 window and
the full suite were outside the run.
