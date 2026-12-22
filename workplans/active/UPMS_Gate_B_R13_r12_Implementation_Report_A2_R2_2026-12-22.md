# UPMS Gate B R13 r12 · A2 R2 implementation

22 December 2026 · SSDP 7.2.1 · D4 fixture candidate · Codex

This round starts from the A2 R1 export and answers the [Claude review](UPMS_Gate_B_R13_r12_Round_A2_R1_Claude_Review_2026-12-22.md) (`5654efb2a0ef15112c4ae0e49754025dee783185718ee9a8fe1ebb86d67610c6`). The [owner record](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) binds r12 `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. I checked r12 §§6.1–6.2 and 7.2, carried r2 §4.2 and allocations 0.42 §B7.5 against the code. I agree with all five findings and found no Serious Challenge.

| Finding | Repair and witness |
|---|---|
| F-A2R1-01 | `test_teardown_holds_unrecorded_backing_before_any_effect` now cuts at the durable teardown latch, places an unrecorded `diag.img`, and checks the exact refusal, identical owner records, backing identities, bytes and xattrs, and no effect commands. The same retry finishes after the fixture removes the file. I chose the last allocation so the test detects a retry that reaches the earlier backings first. |
| F-A2R1-02 | `test_adoption_checks_mount_root_nonce_and_lost_found` repeats the root cases for all three roles. `test_each_scope_is_checked_at_both_replay_edges` adds a nonempty `lost+found` at S6 for each role. `test_adoption_sync_name_rule_and_directory_links` uses the same wrong regular-file name with matching charge in all seven scopes. `test_provisioning_rechecks_growth_and_scope_charge_after_sync` adds `scope-verifier`, and `test_T4_prepare_requires_current_v2_on_the_actual_entry` adds `verify` beside `diag`. |
| F-A2R1-03 | `test_A10_T7_adoption_and_readiness_are_separate` adds `used-block` beside `used-inode`. Both Part B checks fit in existing tables. The adoption walk now accepts each of the three copy forms and refuses its wrong type with the charge matched. `test_scope_inventory_holds_unplaced_copies_and_checks_option_a_entries` places `anchor-data`, `anchor-socket` and `source-socket` in `scope-tmp` and checks the placement refusal. |
| F-A2R1-04 | `mount_id` converts `HostUnknown` to `ValueError("scratch_scope_unproved")`, as the UUID reader does. `test_malformed_installed_mount_id_reply_refuses` feeds real reader code valid and malformed fixture `fdinfo`. This is the sole product change. |
| F-A2R1-05 | The two limits are recorded below. |

## Limits

A2 R1 had no latched teardown retry test. A2 R2 covers one same-boot retry (`diag`), with the earlier first-run coverage for all four allocations. R1 exercised direct teardown and a separate setup retry in the setup boot. The reboot sequence is from Claude’s review. After interrupted `setup` and a reboot, once the unrecorded file is gone, direct `teardown` still refuses `held: teardown requires the setup boot`. A successful `setup` in the new boot must come first. A teardown already latched before a reboot stays held. The test's removal stands in for an owner decision. An operator needs separate authority to identify and remove an unrecorded backing under the positive-proof rule in 0.42 §B7.5.

## Tests

| Module | Ran | Skipped |
|---|---:|---:|
| `test_gateb_scope_a2` | 31 | 0 |
| `test_gateb_recovery` | 27 | 0 |
| `test_gateb_owner` | 110 | 0 |
| `test_gateb_integration` | 47 | 0 |
| `test_gateb_routing` | 67 | 0 |
| `test_gateb_storage` | 48 | 0 |
| `test_gateb_upgrade` | 55 | 0 |
| `test_gateb_enablement` | 14 | 0 |
| `test_gateb_l0_kit` | 11 | 0 |

**410 tests passed across nine complete module runs, with zero skips.** Every run reported zero real-host probes. Final logs are in `scratch/logs/`. The owner suite ran with TCP. The other modules ran with Unix sockets under a short private alias to scratch. All used the supplied environment and `nice -n 19`, at up to three concurrent test runners. The preliminary A2 run hit the Unix socket path limit during configuration. Both A10 cases passed in the complete run. Shell syntax, the embedded Python and both edited test modules parse.


## Single edits

Each edit ran alone on a small copy of final code. Each of the 12 unmodified controls passed its one test with zero skips. Every edit was caught at the expected witness. Logs are in `scratch/logs/` as `control-<id>.log` and `mutant-<id>.log`, with the exact changes and digests. The host-only edit also rebound `HOST_SHA256` in its copy. The walk tests in 04 and 08 showed follow-on errors after the first failed assertion left a fixture entry in place.

| Log ID | Single edit | First distinguishing result |
|---|---|---|
| `01-latched` | Skip the backing preflight on a latched retry | The exact early refusal becomes a later `untrusted backing: diag` refusal. |
| `02-adoption-root` | Check only the `verify` mount root during adoption | A nonempty `lost+found` passes on `decompress` and `diag`. |
| `03-replay-root` | Check only the `verify` mount root during replay | The same two dirty roots pass at S6. |
| `04-walk-name` | Apply the walk's name rule only to `scope-anchor` | Wrong names pass in the other six scopes. |
| `05-s3-scope` | Compare only the first S3 charge per role | The changed `scope-verifier` charge fails to produce the refusal. |
| `06-host-scope` | Read scope identity only for `diag` in host readiness | The changed `verify` inode generation passes. |
| `07-adoption-bytes` | Compare adoption inode count alone | `used-block` passes. |
| `08-copy-reject` | Refuse every copy form in the walk | The lawful `.verify` directory refuses. |
| `09-copy-type` | Accept either type for a copy form | A regular file with the `.verify` form passes. |
| `10-inventory-option` | Admit an option (a) data directory in any scope | `anchor-data` in `scope-tmp` passes. |
| `11-inventory-socket` | Admit a socket directory in any scope | `anchor-socket` and `source-socket` in `scope-tmp` pass. |
| `12-mount-id` | Propagate `HostUnknown` from the mount-ID reader | Malformed fixture `fdinfo` raises `HostUnknown` instead of the refusal. |

## Findings, evidence and variants

The material findings are the five rows above and the fixture path issue in the test record. No agents were launched. I produced and reviewed fixture results for Gate B. The evidence covers the refusal and retry sequence, scope and reader guards, and the owner-tool callers. Its boundary excludes installed boot and enrollment, real LUKS, kernel quota and device-mapper behavior, real crash and reboot durability, Part B writer admission and the merged regression. The ratified installed holds apply.

I exercised one product candidate and three versions of the tests. The first version shortened the two direct socket binds. The integration fixture still exceeded the configured socket limit, so I stopped the preliminary run, restored the original binds, and used a private short mount path to `scratch/r` for the final A2 and remaining module runs. That let both socket cases run. I then folded the three wrong-scope inventory rows into the existing table and reran recovery and its two mutation pairs. There were 12 distinct edits and 14 paired runs. I used the 11 edits Claude identified as test gaps and reversed the reader fix separately. I counted a mutant as caught when its unmodified control passed and the altered guard produced the expected wrong result.

## Changed files

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `7405abe1bc81cada467f4733c8490129367232c7e5d10e47d12224702479c37e` | `ab6a2255ae786b9dd0bbe4db4533733838b980479133096592a3273b655cd59b` |
| `tests/test_gateb_scope_a2.py` | `41acb2306a7411b1c55a7ccefd47882af0044de6180746395a666a11b2445236` | `0bba19f59e6aa0cf0cb0595a39bdaebf1b0756337e4690d1a8124039143dac66` |
| `tests/test_gateb_recovery.py` | `a6fcabe6ac4b856158ae1036327eb00b67db1bbada1c55a94af70cbc10e16dca` | `b0948f5f7508efb9d84451e8168546f057b5bc90132214fcc8f884129d37640c` |

This report is new. All 14 owner-tool module pins match the final files. No changed file is one of those pinned modules.
