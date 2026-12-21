# UPMS Gate B R13 r12 · Round A0 stop report

21 December 2026 · SSDP 7.2.1 · Codex

## Decision and findings

Round A0 stopped before implementation. The r2 disposition received **NO-PASS** at `e0db700b19ea8da7165c33a951b6d87b7d25ffd8` with product, tests and owner tool at `a25a22883150fdb4159d193c280efab66fc86f4b`. SC-R13A-1 stays open at the owner exclusion and service handoff boundary. [Disposition review and replacement text](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r2_Sol_Review_2026-12-21.md)

| Finding | Severity | Result |
|---|---|---|
| F-R13AD2-01 | High | A predecessor daemon paused after dropping lifecycle S can still create a scratch endpoint while the owner holds O on the new candidate. Neither source binding nor an empty census observes that entrant. |
| F-R13AD2-02 | High | The no-lifecycle path observation can become stale when the first owner scratch mount propagates into an alternate view. O cannot exclude the already-admitted entrant. The owner's duplicate-mount check comes after the mount-root ownership change. |
| F-R13AD2-03 | Medium | E-1's given-path predicate can refuse an otherwise unchanged off-scratch credential path through an outward symlink on an unmounted host. The compatibility and prospective-path rules need to agree. |
| F-R13AD2-04 | Medium | Endpoint ordering alone leaves actual ledger and endpoint operands to prove. |
| F-R13AD2-05 | Medium | Restore sweeps and implicit temporary directories introduce actual writer operands beyond the outer configured paths. |

E-2's two nonblocking daemon endpoint flocks introduce no lock cycle in the inspected flock call graph. Filesystem metadata stalls and repeated arrivals have no demonstrated owner wait bound. U0 should preserve the existing parent in the present-parent case and retain the unrelated W12 oracles. The review carries R-2's last-use and owner-pin checks and R-4's holds. Part A, Part B, E-1 through E-4, U0, the C1 A5 rows, and B1-E repairs F-RB1E-01 and F-RB1E-02 remain pending.

## Evidence and mutant replay

Executed one baseline case with the fixture PostgreSQL bin set through `UPMS_PG_BIN`. The test used a private temporary root inside the worktree and the harness's private fixture device tree. The requested sibling scratch and findings directories were read-only in the sandbox. The temporary root was removed. This report carries the requested findings record.

```text
nice -n 19 python -m tests tests.test_gateb_routing.ProductionRouting.test_W12_legacy_daemon_lifecycle_is_held_only_during_use
Ran 1 test in 0.204s
OK
Fixture sentinel: zero real-host probes
```

| Module | Tests executed this turn |
|---|---:|
| `tests.test_gateb_routing` | 1 passed, focused baseline |
| `tests.test_gateb_integration` | 0 |
| `tests.test_gateb_enablement` | 0 |
| `tests.test_gateb_host` | 0 |
| `tests.test_gateb_storage` | 0 |
| `tests.test_gateb_owner` | 0 |
| `tests.test_backup` | 0 |
| `tests.test_archive_ops` | 0 |
| `tests.test_restore` | 0 |
| `tests.test_restore_assembly` | 0 |

Zero mutants applied or replayed. Zero test modules edited. The three stale anchors and the additional E19 witness belong to the implementation round that was stopped at Step 0. PostgreSQL and the owner tool were never started. There were no Git writes.

## Old and new SHA-256

| File | Before | After |
|---|---|---|
| `workplans/README.md` | `5861908c1c3a63b319877bb06b2c38d1ae263ef4f51ee338a8988a40da868b93` | `2528b3ed72ff2ec65161c61daa42afbe1583ec7563759359494bbd844c16a433` |
| Disposition r2 Sol review | Absent | `781b3363eb859537cf32b1a23c342ad6c4f17853a867ca5b82ddcc0119f5c2d2` |
| This stop report | Absent | Detached end-state digest in the delivery message |

## Envelope and lineage

Step 0 produced gate evidence from the named r12 authorities, both disposition revisions, the live checkout, a focused W12 fixture, and the kernel documentation for the mount rule. The evidence distinguishes an entrant that can still open a path from a live process with a currently observed scratch reference. Its material limits are the unexecuted handoff and mount schedules, the rest of W12, U0–U8 and A5, installed behavior, crash durability, quota accounting and storage replay. No agents were launched.

One unchanged product and test variant ran. The earlier r1 NO-PASS is the predecessor review record. The r2 disposition was tested by source reasoning against that baseline and judged against r12's exclusion, off-scratch compatibility and unchanged witness obligations. The two counterexample schedules are different paths in that review. No code or data variant was selected and no held-out data was used.
