# Review of P111: a hanging mirror or repository holds no lock · 28 December 2026

Reviewer: Claude. Author: Codex. **Verdict: NO-PASS**, for F-RP111-01 and -02. A hang does free the commit lock after 0.5 s. But healthy targets suffer.

## Findings

**F-RP111-01, must. A base backup of ordinary size never reaches the repository.** `_publish` writes the whole file and then calls one `fsync`. Real run on NVMe, 3,000 MB: the old code published in 7.4 s; P111 failed three times out of three. With a modelled disk of 150 MB/s, 120 MB already fails each time. Every tick starts from zero. The owner sees only `replica_backup_retry kind=Unavailable`. Broken: D4 §14.3, daily base backups copied to the secondary. Repair: sync every 8 MB (4 lines). With it 3,000 MB took 10.9 s.

**F-RP111-02, must. A busy target counts as a dead one.** `Mount.call` waits 0.5 s for the lane, even while its worker makes progress.
- *Captures.* Model with real stores, one shared lock and commits of 50 ms, with the effect of F-RP111-03 removed. Refused `replica_unavailable`: 4 clients 4 of 146, 8 clients 60 of 177; old code 0 of 184 and 0 of 232. A first look at 1,000 tombstones took 4.2 s and refused 7 of 8 commit checks; old code none. The answer is untrue (§§8.2, 14.3).
- *Attestation.* While a healthy copy runs in the repository, `_physical_residual_attestable` returns true for the current, reachable target. The old code refuses it. T177 allows it for an unreachable copy.

Repair: wait while the worker progresses; a separate `Busy` answer for the attestation. About 20 lines. With it no capture was refused, and the attestation is.

Both repairs, tried but not applied: `scratch/rp111-probes/repair.diff`.

**F-RP111-03, must, older than P111, not counted in the verdict.** `os.listdir(fd)` shares the directory offset between threads. `ObjectStore` lists `_staging` and `_objects` through one descriptor. Beside two readers in `find_staged`, `remove_staged` reported 959 clean removals; in 675 the file was still there. So a purge can record a false exit on the primary (§12.6). The lane hides this for the mirror only. Repair, in its own piece now: open the directory anew for each listing.

**F-RP111-04, limit.** `expire_staged` walks up to 1,024 shards without a checkpoint. At 1 ms per listing it always failed, so expired stages stay. Add one.

**F-RP111-05, limit.** If the thread cannot start, `_work` stays set and the lane is dead until restart (shown). Clear it on that error.

**F-RP111-06, limit.** A look may verify an object while its publisher is parked. If the publisher then times out, it removes that object (shown). The next look should repair it.

## The other questions

1. `instance_layout.py` has the required hash. No Gate B module imports `mount_io` or its users.
2. **SERIOUS CHALLENGE: holds as a limit, no text change needed.** §12.6 governs. During the hang purge and its proof were refused; after the late link the object was gone. By reading: late stages expire, late repository files keep `staged` rows, and a late rotation is repeated before it is recorded. Not covered: a kernel call that outlives its process.
4. I found no deadlock.
5. The lane works again after draining. One thread hangs per target.
6. Disable and shutdown, by reading only: disable stays local and claims no removal.
7. Standby: older, limit. TCP limits end a dead host after about 5 s; a frozen but connected server can hold the commit lock without limit.
8. The measurement is fair for one client and cannot show F-RP111-02. A hand-over costs 70 µs per call, not per block.
9. No older test was changed; all 5,114 anchors hold. I planted no faults: the P111 tests skip here (no Unix sockets).

## Closing statements

- **Material findings:** F-RP111-01, -02, -03.
- **Realized results:** the probes above, O11 and the anchor check. Not examined: whole modules, P111's database tests, live or network mounts, power loss. Loads and slow disks are models; the 3,000 MB and listing runs are real.
- **Variants:** one repair, amended once for the attestation. The disk model was corrected twice. Load runs varied clients, commit time and sync delay.
- **Recorded tensions:** no judgment rests on D1 or D2; none searched.
