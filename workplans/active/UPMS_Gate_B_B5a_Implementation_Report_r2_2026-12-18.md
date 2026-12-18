# UPMS Gate B B-5a implementation report, revision 2

18 December 2026 · SSDP 7.2.1 · D4 repair evidence · base `aeed3281bd8fc4ee61abdd996ea3d28755d88425` on `upms-increment-16c-merged`. Paths in tables are relative to `R/.dev/wt16m`.

## Repair evidence

| Finding | Change and verification |
|---|---|
| F-1 | PREPARE requires a nonempty system identifier from the current stopped-source measurement before planning. The adapter's plan and execute observations compare the fresh identifier with the target's captured identifier. Missing control, a PID already present, a running control record, a PID appearing after the control read, and a changed identifier after planning all hold `stopped_source_unproved`. The tests supply an otherwise usable PREPARE proof and compare the external ledger, manifest, readiness and local projections before and after. |
| F-2 | The mutant table names the exercised cuts. The second-attempt test reaches a released first attempt with no STARTED or WRITE and then a second settled PREPARED attempt. |
| F-3 | Subprocess/exec audit and launch-helper traps record attempts before raising. Cleanup reads the shared attempt file, including attempts from forked children. The positive control catches and swallows a launch exception, then asserts a failed test result from cleanup. |
| F-4 | The E23 live observation carries a measured identifier only when the current stopped-source observation succeeds. With the F-1 repair the PREPARE effect also requires the same identifier during execution. The original B-5a E23 test supplies the preflight proof. The original 142/142 regression comparison is prior implementer evidence. |
| P-1 | The test package normalizes inherited PYTHONPATH entries at binding time. Child startup installs the guards before resolving or importing UPMS. A child without UPMS remains guarded and can run. An importable UPMS whose fixture binding fails forces status 125. The child test starts with `PYTHONPATH=src`, then runs its supervisor child from a foreign working directory. |
| P-2 | Guard wrappers preserve membership in `os.supports_dir_fd`, `os.supports_fd`, `os.supports_follow_symlinks` and `os.supports_effective_ids`. The foreign-working-directory child checks that the symlink-safe `shutil.rmtree` path remains active. |
| P-3 | Guards cover `statvfs` and audited directory/metadata events, including both paths of two-path calls. The stripped-environment child records 63 intercepted attempts across the three protected prefixes in its separate negative-control log. |
| P-4 | Importing `tests` installs the fixture binding before loading test modules. The launcher and cooperating children reuse the same binding. The launcher still checks its persistent sentinel on exit. |
| SC-1 | Reserved for the owner's §B7.2 reading and the D4 producer-contract amendment before L1/L4. The existing missing-current-mount control is a refusal witness. No unmounted §B7.2 projection credit. |

## Mutants

One guard change per disposable copy. A kill requires the targeted oracle to fail, including the exact refusal and pre-effect ordering where noted.

| ID | Cut | Result |
|---|---|---|
| N01 | PID appears during the control-file read. Assert the first measurement independently of later observations | Killed |
| N02 | Attempt 2 after a released, never-started first attempt | Killed |
| N03 | Same trajectory, removing only historical STARTED/WRITE exclusion | Survived as expected. This lawful trajectory has no such rows. With N02's gates intact, attempt 1 and singleton phase history are required. A STARTED row would remain in phase history, and every lawful WRITE row has a preceding STARTED row. RESCIND removes only PREPARED. The separate check remains defensive for out-of-contract histories. |
| N04 | A, J and stage marker present before SETTLE_PREPARED | Killed |
| N06 | Namespace exclusion lost after the stopped-source recheck | Killed |
| N13 | Readiness reappears after absent-route acquisition, before pin measurement | Killed |
| N14 | Owner line changes after acquisition, before pin measurement | Killed |
| N15a/b | Remove preallocation and metadata-checksum checks separately. Each is absent on a current allocation | Both killed |
| N17 | Pending instead of active line at disposition binding | Killed by changed refusal |
| N18 | Missing current allocation at disposition binding | Killed by an unmapped KeyError instead of the specified refusal |
| N19 | Stage chain differs from live and custody. Assert refusal before descriptor session construction | Killed on rerun. The first end-state-only oracle also matched the independent session revalidation. The strengthened test observes the earlier boundary. |
| N20 | Chain identity changes after bind, before append, with inode/device/mount-id unchanged | Killed |
| N21 | Enrolled abandon request at raw PREPARED must classify RESCIND | Killed by changed refusal |
| N25 | Ready reconciliation receives a non-projection plan | Killed |
| N27 | Held capture retry reaches upgrade. Assert the original reason before action selection or write | Killed by changed refusal |
| N29 | Attempt an exec and swallow its exception | Killed in cleanup |
| F1-plan | Remove the nonempty identifier check with missing control and supplied proof | Killed by unexpected PREPARE success |
| F1-execute | Bypass the stopped-source guard at apply after a valid plan | Killed by changed refusal |

## Bound files

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md` | `d57ad31cd03c6e373cdb90fb166d40d3d5eca8a95c0644f2f221968bf4ed1680` |
| `workplans/active/UPMS_Gate_B_B5a_Implementation_Report_2026-12-18.md` | `d60c5ac906e72d154a23c2f8cdc6991aa2f1f99d3f11b47d852153e23c2a62c1` |
| `src/upms/upgrade.py` | `2187bf2fb8a471467b2ef203c3e0c600a27fc5534e7e8da8b77579eadac30a3d` |
| `tests/__init__.py` | `cab6c3bcd929d318a6f98c1bd427f05d0f55bbbe104b989b447dc1e5849d5c79` |
| `tests/__main__.py` | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |
| `tests/test_fixture_host.py` | `52490011fa44ea5f75bfe5e9c05c5e357b3407b6035f0709dc70603855c11509` |
| `tests/test_gateb_upgrade.py` | `d01d936b153631be8cba889776622bb88e8fc3415d62515beb187bdf41f8b4a0` |

## Tests and null envelope

All test selections ran with `nice -n 19 python -m tests`. The HEAD copy and candidate ran the same four selectors: `tests.test_gateb_upgrade tests.test_gateb_routing tests.test_fixture_host tests.test_daemon.FailedStart`. HEAD passed 59 in 139.182 s. The candidate passed 77 in 190.325 s. After including readiness bytes in the F-1 snapshot, the fixture module and five F-1 cases passed 8 in 15.641 s. The launcher recorded zero real-host probes on each successful run. Negative sentinel controls wrote only to their own disposable logs.

Test and mutant evidence covers the reviewed pre-launch and mounted disposition paths at fixture scope. No real-host mount, allocation-using launch, unmounted §B7.2 positive, full suite, model suite, new PostgreSQL-backed regression matrix, or independent review was exercised. No sub-agents ran. Nineteen distinct single-guard variants were evaluated, with 18 kills and one expected equivalent survivor. The N19 oracle was refined and rerun once. The fixture self-tests were corrected during development after the equality check and source-path errors surfaced.
