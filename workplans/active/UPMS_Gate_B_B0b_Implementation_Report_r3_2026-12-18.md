# Gate B B-0b implementation report, revision 3

18 December 2026 UTC. SSDP 7.2.1. Base `639d76f4b33674f1cdec5658a3d63520e14b0c7a`. R is the repository or isolated machine root, as indicated by the path. This is implementer evidence for Claude's focused delta review. [Revision 2 delta review, §4 and §§6–7](UPMS_Gate_B_B0b_R2_Claude_Delta_Review_2026-12-18.md)

## Subject

| Changed file relative to R | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `25215b32298ca3c65e66d063fdb27240ff8697a551812970a53fb7fe9eb0ad90` |
| `src/upms/gateb_lock.py` | `329beb486763a8ffb2531866edd5c35af95246a2ae3a43c8243fd7808ec8bb53` |
| `src/upms/gateb_host.py` | `9a29cc6b7f33efb33c83f012453a6230bd4cdcd83629aabe9ebff01cdebbe46b` |
| `src/upms/daemon.py` | `d8d89e0abea916ba7955173e8375a057f8ae8a89bc10e16ce33d179976f10773` |
| `tests/test_gateb_owner.py` | `c8e973a169dfd60032256028af3fdb0daf08e01e85cf03c6b80b96a271b394e9` |
| `tests/test_gateb_lock.py` | `2c545a39e4a18e5cdc895e8caa0e6307f1e67d57341b910fc6a3ae5a000b7f4e` |
| `tests/test_gateb_host.py` | `22dcd7ca19d83b46f51e05f4040b1409f27b30f44c26d5726cef0dce456686e9` |

The owner tool pins the lock helper's SHA-256 above. Round 11i binds `src/upms/gateb_protocol.py` at `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` and `tests/test_gateb_protocol.py` at `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d`.

## Repair dispositions

| Repair | Disposition | Evidence |
|---|---|---|
| R1 | Applied | An owner-private journal identifies the exact interrupted publication. Restrictive and bookkeeping facts can roll forward. An unpublished authority release restores its exact private predecessor. Tests cover initial serials, journal/state/manifest cuts, a second kill during recovery, stale private and reverted public stores, and malformed, mismatched or untrusted journals. The owner-UID negative injects the wrong UID at the fixture file's `fstat` observation. |
| R2 | Applied | An absent or unsafe configured ledger slot gives `held: configured external ledger slot unreadable` before setup creates work roots. |
| R3 | Applied | The CLI test waits for the kernel to report the actual owner PID as an exclusive flock waiter on the fixture lock inode and checks trace and commands before release. Both-store loss of a generation body with the serial intact reaches the per-role body-count guard. |
| R4 | Applied | An exact current-boot instance reopen intent with a usable verified mapping rolls forward. The existing mapper, source, slave, backing, filesystem UUID and ext4-feature checks are followed by key custody, mount-root ownership/mode and the exact persistent role inode set. The mount root is synced and reobserved before the current-row publication. A replaced role or incomplete mapping holds. |
| R5 | Applied | The operator-repair list includes the owner-first incident on never-enrolled setup. |
| R6 | Applied | The frozen D3 r4 change-map erratum is below. |

The shared revision 8 host readiness check holds when the private journal name exists, including if its contents are unreadable. The observer checks name absence through the lifecycle acquisition before and after topology observation. Daemon endpoint descriptor revalidation uses the existing `forbidden/runtime_directory` mapping if the lock changes before descriptor handoff.

## Journal and recovery

`R/etc/upms-luks.d/publication.json` is a root-owned, single-link regular file at mode 0600. Its parent allows the shared reader to check the name without accessing its contents. Format 1 is canonical ASCII JSON with one terminal LF, `operation`, `before_manifest`, `after_manifest`, `before_state`, `after_state` and `rollback_state`. Digests are lowercase SHA-256 of exact bytes. The two predecessor digests are null for initial setup. Authority releases carry the exact predecessor bytes as an ASCII string checked against `before_state`. Others carry null. Every new journaled private state includes a fresh publication ID so repeated publications with equal public projections have distinct private digests.

Under O-exclusive lifecycle exclusion, setup syncs the metadata directories' parent. O reads the exact predecessor and checks its manifest projection. Each replacement writes and syncs a temporary, renames it, syncs the parent and reads back the exact bytes. The sequence is journal, private state, manifest, then journal unlink and parent sync. Serial advancement still precedes its body. For boot, readiness is published after journal cleanup. Policy and restore withdrawal precede their safety records.

On re-entry O checks the independent serials and generation bodies. With the exact predecessor pair, discard the unapplied journal, including after a prior rollback rename. With the journaled successor private bytes and projection, a matching predecessor manifest permits completing a restrictive publication or restoring the journaled predecessor of an authority release. An exact, distinct successor manifest establishes that its rename occurred. O resyncs and checks the exact pair before clearing the journal. When an authority release leaves the public projection identical, journal unlink is its observable commit point. Normal acknowledgement requires the parent sync. A surviving journal rolls back that private release. All other combinations hold. Later owner work uses the new acquisition and normal proof checks. [R13 r3 owner wire formats and lifecycle exclusion](UPMS_Gate_B_B0c_R13_Interfaces_r3_2026-12-18.md) [D1 r3 owner operations](UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md)

| Publication | Treatment |
|---|---|
| `setup-state`, `boot-intent`, `instance-current` | Roll forward exact boot and instance bookkeeping. |
| `reserve_generation`, `record_open_intent`, `publish_generation`, `record_restart_retirement`, `retire_interrupted_open` for each scratch role | Roll forward the exact independently observed bookkeeping. |
| `policy-sampling`, `policy-incident`, `policy-project`, `persist_generation_taint`, `restore-event` | Roll forward restrictive latch, incident, witness receipt, taint or restore provenance. |
| `authorize_first_enrollment`, `activate_enrollment`, `clear_policy_guard`, `finish_policy_invalidation`, `owner_disposes_unavailable_scratch`, `owner_resolves_unbound_scratch`, `boot-settled` | Roll back a private-ahead authority release. Fresh planning is needed before the owner publishes it. |
| `policy-sampled` | Roll back the private sampling-latch clear if its journal survives. |
| `initial-serials`, per-role serial and restore serial | Separate durable serial records. Setup can reuse the exact initial serials only with absent manifest, private state and readiness and with empty key/backing custody. An exact unapplied setup journal may identify a disposable private-state temporary. Later serial-ahead prefixes hold independently. |
| `reserve-instance`, allocation/backing/preallocation checkpoints, instance key/header and open/reopen/mount intents, `unit-installed`, `teardown-intent` | Private checkpoints. The setup path publishes its initial instance row only after preallocation. A same-boot disposable teardown retains its existing latch and positive proof. |
| Readiness and its withdrawals, install script/unit, key creation | Existing single-file or physical effects outside the private-state/manifest pair. The boot marker remains the final publication. |

## Verification

`nice -n 19 python -m tests tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_host` passed **122 tests in 1438.290 s** with a nested fixture TMPDIR. The final scratch matrix killed all **19 required mutants**, plus M16 and the N4 contention bypass (**21 of 21**). Both never-enrolled incident probes, with and without a configured slot, reproduced the three named holds in the operator list.

| Process-kill probe | Distinct labels | Completed | Named holds | Raw errors | Manifest mismatch or loss holds |
|---|---:|---:|---:|---:|---:|
| P1 clean setup | 383 | 304 | 79 | 0 | 0 |
| P4 installed open after simulated reboot | 316 | 256 | 60 | 0 | 0 |

P1 held on 12 unadmitted backing cuts, 30 serial-ahead cuts, 32 unverified mappings and 5 settled prefixes without readiness. P4 held on 30 serial-ahead cuts, 25 unverified mappings and 5 settled prefixes without readiness. All five initial-serial cuts completed on retry. There was no key change, repeat LUKS format, close/unmount effect or successful re-entry without current readiness. E2 kept the policy incident and guard across the refused stale-private retry after simulated reboot.

The process-kill probes replay the first occurrence of each distinct label from a clean trace. P1 uses a fresh setup fixture per label. P4 uses a settled active-enrollment fixture with a supplied ledger enrollment row, resets to the same independently verified simulated-reboot checkpoint between labels and preserves key, backing and persistent role inodes. Each probe checks the key inode and bytes once present, the single LUKS format bound, absence of close/unmount effects and independent current status on each successful re-entry. The test suites also check exact UUIDs and ordinals, returned sync failures, and re-entry through journal recovery itself.

### Mutant matrix

Each mutation ran in a separate scratch copy. K_i and K_k target the fault cases that still require a hold now that exact interruptions can recover. A kill required the expected test assertion to fail. All 21 were killed. K_i let installed open succeed after the stale-private rollback. J_match let status report current with an incorrect successor digest. M16 still met the model's generic `generation_history_missing` hold, so the dedicated owner guard has its own reason oracle.

| Mutant | Removed or altered condition | Expected failing oracle | Result |
|---|---|---|---|
| M1 | Teardown restore history | Restore-history refusal | Killed |
| M2 | Teardown request files | Request-file refusal | Killed |
| M3 | Setup-root content equality | Unaccounted root content refusal | Killed |
| M4 | Earlier key, backing or noninitial serial custody | Refusal before owner history or device work | Killed |
| M5 | Backing absence before allocation intent | Dedicated unadmitted-backing refusal | Killed |
| M6 | ext4 `metadata_csum` | Feature refusal | Killed |
| M7 | Feature measurement UUID | Wrong-UUID refusal | Killed |
| M8 | Same-boot teardown | Later-boot refusal | Killed |
| M9 | Backing-store identity | Replaced store refusal | Killed |
| M10 | Backing inode identity | Replaced inode refusal | Killed |
| M11 | Later or retired setup generation | Dedicated later-generation refusal | Killed |
| M12 | Teardown taint | Tainted history refusal | Killed |
| M13 | Boot-unit identity | Changed unit refusal | Killed |
| M14 | Install from verified bytes | Installed image equals the pre-change verified buffer | Killed |
| M15 | Existing key custody | Changed key mode refusal | Killed |
| K_h | Interrupted sample latch | Named interrupted-sample hold after the relevant cuts | Killed |
| K_i | Replace mismatch hold with blind republish | E2 stale private and reverted manifest hold without republish | Killed |
| K_k | Ignore a public/private mismatch | E2 stale private and reverted manifest hold | Killed |
| J_match | Exact successor private/projection and manifest match | Mismatched journal holds without mutation | Killed |
| M16 | Per-role generation body count | Both-store body loss with the independent serial intact | Killed |
| N4 | Bypass busy flock on CLI entry | Kernel waiter and pre-release effect assertions | Killed |

## Operator-repair holds

- Missing owner evidence, a public/private mismatch without the exact trusted journal, and a malformed, mismatched or untrusted journal require recovery of the exact owner evidence. Do not reconstruct history from the surviving projection alone.
- A later generation or restore serial that survives ahead of its body still requires the corresponding independent history. The initial constant serial exception applies only to empty setup custody.
- An interrupted policy sample, an unresolved incident or a lost policy witness/receipt holds. An owner-first incident on never-enrolled setup has no lawful supervisor witness. `project-policy` returns `host_policy_continuity_unknown`. Setup requires exact projection and §B7.5 teardown reports an outstanding policy hold. This class requires owner-directed repair of the disposable setup outside B-0b.
- A settled same-boot prefix with missing or unproved readiness holds. This also covers the marker withdrawn by a clean explicit policy check. A later independently lawful boot can establish readiness. A recorded restore requires positive independent owner provenance.
- Unadmitted backing residue, an incomplete or ambiguous current-boot mapping, replaced role identity, and an earlier-boot mapping that survives or is ambiguous hold. A usable matched same-boot instance reopen now has the roll-forward path above. Closing a held mapping remains subject to B-0d. [Ratified 0.42 Gate B allocations](UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md)

**D3 r4 erratum.** The Resumed teardown row's evidence column also adds B-0b fixture continuation with a later-boot refusal and limits the E.b supplied-record evidence to enrolled teardown. [Frozen D3 r4](UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md)

## Evidence envelope

Five implementation source states were exercised across preliminary smoke checks, the initial probes, targeted checks and the final run. The final gate evidence uses the hashes above. Twenty-one distinct single-fault variants were tested. No agents were launched.

Examined the O publisher and entry paths, the bound D1/R13 and §B7 rules, the shared revision 8 readiness reader and the endpoint descriptor handoff. Active enrollment, supervisor policy projection and dispositions retain their classifier limits where the fixture supplies S history or positive provenance. The suite and probes use an unprivileged isolated root, command shims, real file and directory sync calls and real process kills. They establish fixture observations with surviving page cache. Genuine power-loss durability, real devices and systemd ordering, live S composition, PostgreSQL-backed daemon operation, B-0d and later gates, and the unchanged model suite are outside this evidence. Privileged fabrication of an entirely consistent set of trusted owner records is outside the fault model. No possible SERIOUS CHALLENGE to R13 r3 or D1 r3 was found in this repair scope.
