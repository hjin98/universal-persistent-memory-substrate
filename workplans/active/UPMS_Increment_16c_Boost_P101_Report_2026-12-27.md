# P101 · Archive payload restore

27 December 2026 · SSDP 7.2.1 · Evidence for Claude review

A 2,000-payload scratch restore took **81.68–95.59 s**, down from **299.92–341.72 s** in two runs per version. Mean wall time fell 72%, a **3.62× speedup**. **F-REH-BK1-01** remains open at 100,000 records.

## Ordering and implementation

D-242 to D-248 bind D4 0.86 and evidence 1.90 with Amendments 1/2/3/4/6, core 6.35, annex 6.33 and profile 0.61. D1 1.22 and D2 1.18 were checked against their ratifications. [Hashes and sentence inventory](../../scratch/logs/p101-authority.log)

| Order binding | Required boundary |
| --- | --- |
| D4 §8.2 items 4–7, core §9.2 | Ordinary capture stages, syncs and verifies before canonical commit, then installs the durable name before acknowledgement. |
| D4 §§14.2–14.3 | Required log parts and copies precede decisions and acknowledgements. Recover the matching canonical cut, payloads and keys. |
| D4 §14.4 steps 1–2 and §14.7 | Verify the archive and take the applicable confirmation before private load. Replace credentials during load. Establish payload durability before advancing to the proof state. Restart an interrupted load in a fresh instance. |
| D4 §14.4 steps 3–5 and §14.6, core §§12.4/12.7/13 and annex R12 | Replay in order with uncertain-write reconciliation. Finish purge and barriers before the restore record and tiered serving. Unproven opening requires acknowledgement and containment. |
| D4 §14.5, “Targets” and “Test restore” | Verify and durably publish a local backup before rotation. Finish isolated scratch checks before reporting them. |
| D4 §§15–16, core §14.2 | Keep encryption, per-act authority and clock checks, disk reserve and backpressure. Failed writes earn no completion. |

Step 1 allows shared directory syncs inside the closed load. The loader streams references in shard order through a 128-row cursor. It checks sealed bytes against the reference, writes and syncs a fresh inode, reads it back, then renames it in the same shard. It syncs names in groups of at most 128 and verifies the final names before advancing. One payload and one shard descriptor are active at a time. Any I/O failure aborts the load. The format, configuration and ordinary-save path retain their existing rules.

Service and scratch archive restores share the loader, including replica-log selection and the private source-version archive helper. Replica builds, physical recovery and upgrade-image verification have separate writers. Source delta **+86/−22** (+64/−3 object store, +22/−19 restore).

## Measurements

Same ext4 device and signed archive per run. The BK-1 seeder supplied 1,997 large F-ENV records and three small notes. Timing covers validation, load, scratch verification and replay on a running disposable PostgreSQL cluster. Startup, cleanup and service cutover are outside the timer.

| Version | Wall time, s | Payload load, s | Payload and directory syncs per run |
| --- | ---: | ---: | ---: |
| Before | 299.92 / 341.72 | 291.79 / 333.71 | 20,000 |
| P101 | 81.68 / 95.59 | 73.99 / 88.64 | 3,754 |

A separate 2,000-payload baseline probe spent 0.30 s reading and hashing, 58.03 s staging, 164.25 s publishing and 75.25 s establishing final durability. Sync counts by those steps were 0, 4,000, 10,000 and 6,000. P101 used one sync per file plus 1,754 directory syncs across 877 shards. Starting host loads (1/5/15 min) were 10.10/8.55/7.74 and 11.73/10.47/8.80 before, and 10.12/10.88/9.56 and 10.00/10.66/9.59 after. Runs shared host load and caches. [Per-object traces and phase summary](../../scratch/logs/p101-profile-summary.log)

At 100,000 records each file still needs a sync. Directory syncs scale with touched shards and batches. A straight 50-fold illustration gives **4.05–4.64 h before and 1.03–1.23 h after** for payload loading alone. This is an extrapolation. The prior 15,912 s full rehearsal is F-REH-BK1-01’s historical result.

## Verification and limits

**535 tests passed** across nine whole modules. Object store 28, restore 66, restore assembly 72, contained restore DB 17, backup 148, replica 100, archive custody 15, archive operations 43 and upgrade image 46. Tools and models resolved one level above the listed paths. A private short-path bind enabled the Unix-socket tests. Runs used nice 19 with at most two test processes. `tests.test_archive_format` is absent. [Test summary](../../scratch/logs/p101-test-summary.log)

**All 12 new mutants failed at their intended assertions.** All 4,952 anchors checked cleanly. The moved T04 fault still removed the retained replacement. Its original content assertion received `None` and raised `TypeError`. The unmutated case passed. [New faults](../../scratch/logs/p101-mutant-kills.log) · [T04 witness](../../scratch/logs/p101-mutants-retry.log)

The traces locate redundant syncs. Tests injected EIO and ENOSPC, killed the writer at seven boundaries and completed two writes over crash residue. A private 64 KiB tmpfs also returned kernel ENOSPC, followed by a successful fresh load. The null envelope excludes power loss, production-volume exhaustion, full-size recovery, off-machine qualification and production cutover. The large fixture copies were deleted. [Disk probe](../../scratch/logs/p101-full-disk-retry.log)

Two implementation variants ran, the copied baseline and single-writer batch, with a read-back diagnostic refinement. Parallel writers were design-only. The probes used no held-out selection. Two fixture preparations ended before archive timing. No other agents contributed.

Tension search covered local recovery and scale records and ratified change maps. D-244 6(a) resolves F-SW26-03’s gap wording. F-CI-03 remains open for base-backup protection reporting. No ordering tension was found for private archive loading. Native issues and the full rehearsal trace were outside this search.
