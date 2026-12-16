# Gate B host checks and owner provisioning, round 2

16 December 2026 · SSDP 7.2.1 · Implementation evidence for the UPMS product owner. The implementation brief assigns GPT-6.2 Sol (OpenAI family) to this work and Claude Opus 5.5 (Anthropic) to integration and independent review. Scope is the host helper, its tests and an untracked revision 4 owner-tool draft. The Gate B proposal remains unratified. This record supplies neither host qualification nor authority to migrate.

## Findings

**Possible SERIOUS CHALLENGE · D4 0.20 §B1.4.** The same filesystem UUID, inode and reported directory-object witness can identify a replacement directory if the witness aliases. Round 2 measures availability and carries the witness in `aid-1`, but does not establish non-aliasing. The code exposes the ext4 32-bit inode generation, which is finite and can be zero. The available birth timestamp likewise supplies an observation without an established non-aliasing guarantee. An interrupted registration still needs a held descriptor or independently qualified continuity. With an unproved witness, hold for verified no-write abandonment. The coordinator and model must exercise an equal-witness replacement as well as an unequal-witness one.

**Host memory policy is not in effect.** The observed swapfile is active, hibernation remains available, and apport is the prevailing core handler. The owner’s swap decision has not taken effect in the sampled state. OD-2 and a positive lifetime continuity statement are open. The observed host cannot qualify privileged opening, key custody or restart retirement.

| Finding | Change and bounded closure | Qualification still owed |
|---|---|---|
| Claude M-H1, Sol H3, §B1.4 | Add a provider-tagged witness to the identity, read by `FS_IOC_GETVERSION` from the directory descriptor after observing the ext4 chain. Unavailable observation raises `HostUnknown`. Same inode, filesystem and nonce with a changed generation yield different identities in the counterfactual. | Non-aliasing, equal-witness hold in the coordinator, real enrolled-consumer remount and restart. |
| Claude L-H2 | Select the descriptor mount ID and rows at or below the expected target before strict parsing. An unrelated nsfs root and an unfamiliar escape are ignored. A malformed relevant row, duplicate relevant ID, stacked mount and submount refuse. | Real protected mount and ordinary entry under lifecycle exclusion. |
| Claude L-H3, §B3.3 | Admit the profile’s recognized plain-file patterns. A pipe, socket, empty pattern, unrecognized substitution or unrecognized spelling violates the policy. Missing input is unknown. The owner draft samples before opening and retirement and guards interrupted samples with durable taint. | Change and verify actual host settings, including the secret-bearing process and real children. Qualify continuity from before provisioning through the last disposition. |
| Revision 3, §§B4.7/B7.4 | Add a host-wide lock, per-role durable generation reservation, exact-request close intent and receipt, separate restart and rekey records, installed-unit ordering, restore hold and marker-to-manifest byte binding. Setup and boot recover open-but-unmounted and mounted-but-unpublished fixtures. | Exact-candidate review, live utilities and mapper qualification, interruption inside child commands, file/directory sync faults, real reboot, old custody where present. |
| G2, §B2 | Existing descriptor-based ext4 UUID observation still refuses stale metadata after minor reuse. The owner draft independently requires the mapper device, exact dm UUID, single full loop slave and backing, filesystem UUID, and visible expected mount root before readiness. Close revalidates generation and topology before effects. | Live mapper/slave/backing chain, cipher and key provenance. §B2.2 needs to admit the qualified ioctl route explicitly. |
| G5, §B5 | The draft journals allocation intent, invokes preallocation, verifies length/allocated-block accounting and publishes the owner's preallocation fact. The helper refuses incomplete preallocation or inadequate fixture block/inode headroom. Injected writer ENOSPC remains distinct. | Real backing/extent reservation, measured exclusive writer set, workload and failure-state peaks, ledger reserve and actual writer exhaustion. |
| `aid-1`, §§B1.6/B7 | Helper tests distinguish durable identities from changing device and mount numbers. The witness is now an additional field. | Wire registration and all identity consumers, including signed historical device observations and unchanged PostgreSQL system identity, then exercise a real surviving remount with a demonstrated device change. |
| G7 and §§B2.4/B7 | Owner operations hold the same lock through shell-command children, owner records and marker publication. Helpers remain point-in-time and unwired. The instance uses its existing LUKS2 header, filesystem and host-managed key where admitted. | Ordinary startup, writes and cleanup must hold the compatible supervisor-side lease from observation through actual use. Exercise late, wrong, absent and partial allocations and a real fenced restart with explicit disposition of each bound scratch generation. |

## Authority and input bindings

| Input | SHA-256 |
|---|---|
| D3 recovery-image architecture 0.3 | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| D3 0.3 owner ratification | `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| Gate B migration and serving proposal 0.20 | `35740762bfcdb05a79e783aa5e11dfc23889841ce380a809e15f8eb9d42e51fc` |
| Option A round-one disposition | `d2905cbb1501466c323f8d903dddc54a28f30887270ff379b0307eb778eb148e` |
| Claude round-one protocol and host review | `ace154c8c0fba83332b6e8baef1e7f1d4df7e763791c429587930e16c2246b86` |
| Sol review of 0.20 | `bd6413815162137b00a673c6345831923a8a83d2af085760b88089984265f440` |
| Sol review of 0.19 | `31c09e9beda781f7b7519fa8ce741d6f9de3c27b6e8469aa28e890affb39a59d` |
| Owner decisions, swap and OD-4 | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211` |
| `R/.dev/ops/upms-luks.sh`, revision 3, read only | `c9d73b46ffc45b43bd10baa0b856c6e53ef381363bea5c4dd6267f3c32391a76` |

## Owner lock, records and recovery sequence

- **Process entry.** Set both core limits to zero in Bash, then execute the isolated Python driver. The driver sets and verifies `PR_SET_DUMPABLE(0)` before any key creation or mapper operation. Each child inherits the limits and lifecycle lock descriptor. Qualification still needs to verify lock retention by each real mutating command if the driver dies in flight. A supervised caller will need a compatible shared lock on `/run/upms-luks/lifecycle.lock`. The kernel’s reset of dumpability across exec makes the zero limits and a file-only core policy necessary at the executed `cryptsetup` boundary. A pending policy sample is durable and prevents clean re-admission until the affected generations are accounted for.
- **Authoritative owner state.** The root-only state under `/etc/upms-luks/` syncs the replacement file and parent directory. The public TSV under `/etc/upms-luks.d/` projects current and retired generations, exact completions and restore events. Revision 4 adds preallocation and taint status, specific retirement reason and request binding, and an ordered restore serial. A revision 3 manifest remains readable for diagnosis. Readiness requires revision 4, complete current allocations, positive preallocation, a clear restore latch, no active taint, and a digest of the exact manifest bytes. The marker is synced after publication of the manifest. The ready record alone is insufficient for the helper’s independent topology check.
- **Setup.** Record the absence check before creating each new backing file, sync the allocation and backing directory, and save preallocation. A new LUKS2 instance in a wholly empty slot is a disposable fixture with a new key created in its final root-only file. An admitted, single-instance revision 3 row can be imported with its same LUKS and filesystem UUIDs and root-only key inode. A legacy scratch-bearing manifest or unexpected key-custody file holds for explicit owner disposition. Partial instance key creation that cannot be established safe leaves a held disposable fixture. The driver supplies the admitted key path to `cryptsetup` and never reads, copies, replaces or prints that key. Complete file/key/header, mapper, format and mount publication steps in order. Install the tool and enable the existing host-managed unit before readiness.
- **Boot.** Withdraw old readiness, then durably bind the new boot ID and retirement phase. Check and close any remaining known mappings. Record scratch retirement as `restart` for both published generations and abandoned prior-boot reservations. Reserve every missing identity before opening the next set. A same-boot retry can validate a reservation’s opened, unmounted mapper, check or format the reserved UUID, and mount it. A mount that exists before generation publication is validated and completed. A same-boot missing, unpublished scratch mapper can be replaced under a new reservation with the older reservation reported as `abandoned-open`. An already current scratch mapper missing in the same boot holds. After all four allocations and filesystem UUIDs agree, publish the manifest and then readiness. A second reboot re-enters retirement before reserving a further set.
- **Retirement.** The supervisor-owned `REQUEST.tsv` has tab-separated request ID, enrollment, attempt, allocation name, generation number, filesystem UUID and authorizing ledger digest. The draft validates the request against the live generation under the lock. It binds and syncs an intent to the exact row and boot before unmount/close. It records a fresh closure receipt only after a successful close and observed absence. An interruption after close but before the receipt leaves an unattributed same-boot absence and holds. Reboot accounting of that absence supplies a restart retirement and no request completion. With a receipt, record and publish `rekey` completion before creating the successor. The same request can resume an incomplete successor. A reportable request only re-reports the saved completion, including after supervisor-owned request deletion. If interrupted after the reportable record but before readiness, `open` can verify the settled set and publish readiness. The draft does not delete the request file. `close` and `destroy` refuse and leave custody held.
- **Restore.** `restore NAME` withdraws readiness and durably records the next store-external event before reporting a hold. A kill after the owner record and before manifest publication is recovered by repeating the same command. `open`, `setup` and `rekey` refuse while the event lacks owner disposition. The command records the hold. The backing replacement procedure and provenance clearance are outside Gate B under the round-one disposition.

## Proposed readings for 0.21

1. **§B1.4.** Distinguish an observable object witness from qualified non-aliasing. Hold interrupted registration pending verified no-write abandonment if the admitted filesystem and fault model lack non-aliasing evidence. Keep the provider tag in `aid-1`; bind and qualify every consumer before use.
2. **§B2.2.** Explicitly admit the descriptor-bound ext4 UUID ioctl when qualified on the real protected topology. An observed ext4 filesystem and ordinary host probe give no proof that udev cache or a by-UUID link is current after reuse.
3. **§§B2.4 and B7.** The live profile uses an already admitted LUKS2 instance and its existing host-managed unlock. Fresh disposable setup is a witness fixture. Moving a live instance into a new protection or boot authority remains a D3 decision. An earlier scratch-bearing deployment or additional historical key file needs an explicit custody handoff before conversion.
4. **§B3.3.** The profile permits recognized file paths, with both zero core limits and self non-dumpability in the owner driver. Continuity is a separate qualified host statement. Taint is retained for a violated or interrupted sample. A later clean sample cannot restore the earlier lifetime’s proof.
5. **§§B4.7/B7.4.** Authoritative removal still comes from the supervisor ledger. The owner’s row binds the exact authorizing digest supplied by that supervisor. A close intent plus an absent mapper cannot replace the request-specific receipt. Restart and abandoned-opening facts cannot replace path or copy disposition. A completion without readiness awaits a separately verified successor. Ordinary entry and cleanup must hold lifecycle exclusion continuously.
6. **§B0.5 and OD-4.** Define the operator-visible boundary of the script-only restore procedure. Gate B can persist and expose the hold with no clearance. The later provenance-controlled backing replacement and disposition need their own accepted procedure before any restore is performed.

## Read-only host observations

At 17:34:33 UTC the probe ran as UID 1000 on x86-64 Linux `6.8.0-149-generic`. Both object witness providers responded on ordinary ext4 with the already-open directory descriptor. The UAPI header `/usr/include/linux/fs.h` supplies the ioctl encoding and `/usr/include/linux/stat.h` supplies the `statx` request and result mask. These headers and probes establish the observed ABI. Non-aliasing is unproved for both providers in this record.

| Descriptor | Device / mount ID | Inode / generation | `STATX_BTIME` seconds, nanoseconds |
|---|---|---|---|
| `/` | `259:5 / 13767` | `2 / 0` | `1658561848, 0` |
| `/mnt/data` | `8:3 / 13862` | `2 / 0` | `1683599373, 0` |
| Worktree | `259:5 / 13900` | `36741703 / 157378564` | `1796401539, 107193014` |

Both distinct filesystem UUIDs were readable through their ext4 descriptor ioctl. The fragment size was 4,096 bytes. At the sample the root/worktree filesystem reported 35,211,543 available fragments and 58,547,405 available inodes. The backing filesystem reported 206,049,945 fragments and 121,904,463 inodes. No protected allocation, revision 4 manifest or readiness marker was present. Readiness returned `UNKNOWN` because the owner manifest was unavailable.

The sample classified swap, hibernation, core handler, dumpability and hard/soft core-limit policy as `VIOLATION`. The approximately 64 GiB `/swapfile` was active, `disk` was a sleep state with `[platform]` selected, the handler started with the apport pipe, and the read-only probe process limits were `(0, -1)`. Resume was `0:0` and the crash kernel was unloaded. The stub path separately verifies inherited `(0,0)` at every simulated external command.

## Evidence envelope

The target is drift that could permit a wrong mapping, object, secret lifetime or retirement to pass a Gate B guard, or publication of readiness before physical and durable prerequisites. Examined host descriptors, Linux control files, witness ABI availability, strict parser counterfactuals, and process-kill recovery around ordered owner records and fake device operations. No agents were launched. No actual key, LUKS provisioning, loop or mount changes, PostgreSQL, migration, real reboot, privileged command, device-number-change migration, power loss, operator continuity, production capacity or Gate C exchange was exercised. Stub shims replace the device behavior and the unit manager. A successful stub process kill does not establish kernel, systemd or storage behavior under host failure.

No consequential judgment here relies on accepted D1 or D2 authority. No recorded-tension search under those domains was required. Integration, cross-family review, OD-2 and OD-3, the remaining coordinator decisions and real qualification remain open. The public upgrade guard and concurrent protocol paths were outside the implementation and were not edited.

## Counterfactuals and execution lineage

The mutation driver used temporary source copies and invoked only named tests in `tests.test_gateb_host`. It selected mutations to falsify individual guards or scope rules and accepted detection only when the corresponding test failed with the expected diagnostic. There was no held-out dataset. The final matrix evaluated 11 distinct single-change mutants, nine in the host helper and two in the owner draft. Three complete matrices and one preliminary execution gave 34 launches. The two unchanged owner mutants and the repeated previous fixture reduce the union to 20 distinct mutated source digests. The first launch reached the constant-witness assertion but its matcher expected different unittest wording. That preliminary execution did not advance to subsequent mutants.

| Mutated rule | Counterfactual result |
|---|---|
| Replace the witness with a constant or synthesize zero when the ioctl is unavailable | Same-inode witness change collapses distinct observations, or the expected unknown disappears. Both tests detect the mutation. |
| Validate unrelated rows, or ignore all non-descriptor IDs | The real-shaped nsfs row is rejected, or a relevant stacked mount/submount is missed. Both tests detect the mutation. |
| Refuse only pipes | Socket and other unrecognized core-pattern counterfactuals cease to violate policy. The file-pattern test detects the mutation. |
| Skip exact marker digest, restore hold, preallocation flag or current taint | A stale manifest digest or matched-marker unsafe state advances. Each test detects its corresponding mutation. |
| Omit exclusive owner lock | An owner operation completes while the test holds a shared lease. The overlap test detects the mutation. |
| Ignore the actual filesystem after durable close intent | The fake wrong-generation mapper is closed and receives a completion. The exact-request refusal test detects the mutation. |

Source selection was by preserving the named refusal, allowing the documented restart prefixes, and passing the same module. The draft lineage is revision 3 as read-only baseline, revision 4 with reserved generations and exact-request receipts, revision 4 with public taint and legacy-key guards, then the final draft. The last host-helper change treats a complete, non-ASCII core pattern as an unrecognized pattern and a violation. Intake fixture corrections added the missing test import, set the supervisor request file mode and corrected the fixture’s legacy manifest directory and file modes. One early executing suite spanned a revision 4 TSV field change while in progress and is inapplicable to final claims. Two unprivileged provider routes and three ordinary ext4 descriptors were probed. The inode generation was selected because the ext4 ioctl worked directly on that descriptor type. Non-aliasing remains unproved.

## Delivered artifact bindings and logs

Worktree base `e7078afdfe4b0009db6f4c37bee69e6fac816e26`. No Git writes were made. Dirty-path counts in the logs include the concurrent protocol work and its evidence files.

| File | SHA-256 |
|---|---|
| `src/upms/gateb_host.py` | `00f160aeb8a030d325f6e3d9bd1426b19d68a6bfa4d383e38204e29723c76903` |
| `tests/test_gateb_host.py` | `198f27729943021e04731f6ec17edf96017eb2b5be6c788318de5949a99937fc` |
| `ops-draft/upms-luks.sh` | `2da53a95908186f73bd3549b3a0723c66ee9f8fdb5e4c491fa801bce870db915` |

The suite command was `PYTHONPATH=src:. nice -n 19 "$R/.dev/env/bin/python" -m tests tests.test_gateb_host`. Syntax was checked with `bash -n ops-draft/upms-luks.sh`, exit 0. ShellCheck was unavailable. Successful and intermediate commands wrote logs with the short HEAD, dirty-path count and source digests first. Logs are in `R/.dev/wip/i16c/r24/`.

| Log | Result | SHA-256 |
|---|---|---|
| `gateb_host_r4_tests.log` | 51 passed in 368.358 s, exit 0. The stub matrices covered 72 setup, 58 boot and 26 retirement kill placements, plus separate repeated-recovery, overlapping-lock, existing-instance and restore/taint tests. Bash syntax exit 0. | `116f9b94af82ee617b4fc7560b084ebcf4d572f353186088f61a854f17438719` |
| `gateb_host_r4_probe_final.log` | Two witness ABIs observed on three ext4 descriptors. Readiness unknown and five memory-policy violations. Exit 0. | `8bb472e1d8bb81e7efe1e9e434331e42eba5045663f1bae5c2462028157c4f53` |
| `gateb_host_r4_counterfactuals_final.log` | 11 of 11 expected failures detected, harness exit 0. | `db253d7901955874c2bbdc29e35733914c468f9684419ca8f68d06bf0b2bae98` |
| `gateb_host_r4_tests_before_core_bytes.log` | Predecessor reader with the corrected legacy fixture, 51 passed in 384.996 s, exit 0. | `2bd44513def3df3ca5bcb305e76e5edab8a174f70e54abbaebe2ff2626ef2f35` |

Earlier runs are retained as `gateb_host_r4_*_intake.log`, `gateb_host_r4_intake_*.log`, `gateb_host_r4_legacy_fixture.log`, `gateb_host_r4_full_legacy_fixture.log`, and the nonfinal probe and counterfactual logs. The first runner invocation lacked the `tests.` module prefix. The executing intake module found test fixture import and permissions errors. The mixed-intake result supplies no compatibility evidence because the manifest schema changed mid-run. A 51-test execution had one failure caused by the legacy fixture inheriting group-write on its manifest. The fixture was corrected to revision 3's actual 0644 publication mode and re-exercised.
