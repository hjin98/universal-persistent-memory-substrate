# Gate B L0 owner run sheet

Use SSDP 7.2.1. Run on the disposable Gate B host before creating any scratch key. Repeat for each setup, including W40 and L2. Run the commands below as the normal owner account. The sampler needs no root. It lowers the core limit and disables dumpability in its own process. It reads the kernel policy and writes one private evidence file in the current directory.

## 1. Set up the record directory

Set `R` to the repository root. Replace `SETUP-ID` with the ID for this setup. Use the project’s Python 3.12 interpreter. If the project interpreter is installed elsewhere, set `PYTHON` to that interpreter.

```sh
R='<repository root>'
WT="$R/.dev/wt16m"
PYTHON="$R/.dev/env/bin/python"
L0_DIR="$HOME/upms-gate-b-evidence/SETUP-ID"
umask 077
mkdir -p "$L0_DIR"
cd "$L0_DIR"
git -C "$WT" rev-parse --abbrev-ref HEAD
git -C "$WT" rev-parse HEAD
"$PYTHON" --version
```

Expect branch `upms-increment-16c-merged`, the commit for this run, and Python 3.12. If any command fails, stop and correct the path, checkout or interpreter. Keep records outside the repository and outside Gate B allocation and configuration paths.

## 2. Open the owner records

Read the [OD-2 decision](UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md) and its [applied check](UPMS_Owner_Decision_Gate_B_OD2_Applied_Check_2026-12-19.md). Copy the templates to this setup’s record directory. Link the setup from the running W25 log if the host already has one.

```sh
ACTIVE="$WT/workplans/active"
cp -n "$ACTIVE/UPMS_Gate_B_L0_Policy_Qualification_Record_Template_2026-12-19.md" l0-policy.md
cp -n "$ACTIVE/UPMS_Gate_B_W25_Continuity_Log_Template_2026-12-19.md" w25-continuity.md
```

Expect two files and no output on the first copy. On a repeat run retain the existing entries. Record the host, setup, owner, standing policy start time and boot ID before provisioning. Record how the owner will account for policy changes and reboots during all outstanding key lifetimes.

## 3. Sample and check the saved record

```sh
"$PYTHON" -IB "$WT/ops-draft/upms-l0-qualify.py"
printf 'Sample exit code %s\n' "$?"
```

Expect a `SHA256` header, the JSON sample, and `Saved upms-l0-…txt`. Check `source` is `live_host`. Expect both boot IDs to match and all seven policy fields to read `OK`. Expect `sample_result` `OK`, exit 0, and `w23a_live_refusal` `NOT_RUN`. The exit code applies to the sample only.

Use the exact filename from `Saved`. Verify the payload digest and the three source hashes.

```sh
L0_SAMPLE='<filename from Saved>'
head -n 1 "$L0_SAMPLE"
tail -n +2 "$L0_SAMPLE" | sha256sum
sha256sum "$WT/ops-draft/upms-l0-qualify.py" "$WT/src/upms/gateb_host.py" "$WT/src/upms/gateb_entry.py"
```

Expect the first two digests to match. Expect the three source digests to match `kit_sha256`, `sampler_sha256` and `entry_sha256` in that order. Keep the original file and log its name and payload hash.

If a digest differs, retain the record and hold. Resolve the file or checkout mismatch before taking another sample. Exit 1 means hold. Record every `VIOLATION` or `UNKNOWN`, any sampler-process error, and any missing or different boot ID. Exit 2 or a failed command leaves the sample incomplete. Preserve the error and resolve the cause before repeating. If a read is denied, ask the host owner to diagnose the access problem. The read-only kit itself has no privileged step.

If `hibernation` is `VIOLATION` with the OD-2 masks in place, hold. The sampler checks `/sys/power/state` and, when `disk` appears there, `/sys/power/disk`. It accepts a kernel without the `disk` state or a disk modes reading of `[disabled]`. The systemd masks alone leave that kernel check unchanged. Record the difference and obtain an owner decision on the kernel configuration and qualification procedure. If a reboot is authorized, record the old and new boot IDs and sample again. A new sample leaves any earlier continuity gap open.

## 4. Record W23a status

W23a requires actual pre-provisioning policy at L0. It assigns injected observations to fixture seams and gives no express live injection procedure. The kit has no live injection or setting change command. The existing owner setup takes a lock and can touch protected setup paths before it calls its policy check. A clean or misdirected fault at that entry could reach provisioning. Keep the live W23a row open pending an approved no-provisioning witness procedure. The table below defines the independent fault and restoration for the owner’s review.

Fixture evidence is available through this command, which uses disposable roots and the owner tool’s stub only. It is optional on the Gate B host if the exact fixture results already accompany the kit.

```sh
cd "$WT"
PYTHONPATH=src "$PYTHON" -B -m tests -v tests.test_gateb_l0_kit \
  tests.test_gateb_owner.Owner.test_W23a_policy_independent_refusals_before_fixture_device_effect
cd "$L0_DIR"
```

Expect `OK` and `Fixture sentinel: zero real-host probes`. The kit tests feed the supervisor’s actual sampler outputs to the shipped supervisor PREPARE guard in an enrolled fixture. Each isolated fault holds with `current_clean_policy_sample_required`. The owner stub test exercises the independent owner setup path with seven host input cases and checks no fixture device command or ready marker. If any test fails or skips, record that result and keep the affected evidence open.

### Owner planning for physical faults

No change below is part of the sampling commands. Each fault needs separate owner authorization, a key-free disposable scope outside the standing policy period, and a reviewed way to stop before provisioning. Keep the Gate B host under OD-2. Confirm the clean baseline first, introduce only the named fault, verify the exact reading, collect the named refusal, then restore and verify a clean sample. Stop if an earlier gate refuses or the exact reading cannot be produced. Root is needed for the named system-wide changes because they alter kernel or boot state. Use the host’s reviewed commands for the isolated hardware and boot profile.

| W23a case | Change to opt into | Restoration and check |
|---|---|---|
| Swap | Root activates one designated disposable swap area. Verify exactly that active row in `/proc/swaps`. | Root deactivates that same area. Verify an empty swap table and remove any fault-only activation configuration. |
| Resume device | Root boots a reviewed fault profile that selects a designated empty disposable resume device. Verify its nonzero major/minor in `/sys/power/resume`. | Root switches back to the saved no-resume boot profile and reboots. Verify `0:0`. A direct write to the resume control may initiate resume. |
| Hibernation | Root boots a fault configuration that exposes `disk` in `/sys/power/state` and a supported enabled disk mode. The refusal only needs the reading. | Root restores the saved kernel configuration and masking policy. Reboot if needed and verify the sampler reports `OK`. |
| Crash kernel | Root loads the fault host’s reviewed crash kernel. Verify `1` in `/sys/kernel/kexec_crash_loaded`. | Root unloads that crash kernel using the same host mechanism and reverts any fault-only boot configuration. Verify `0`. |
| Core pipe | Root captures the exact original `kernel.core_pattern`, then sets a pipe value such as `|/bin/false` on the fault host. Verify the exact value was applied. | Root restores the captured value, `core` for OD-2. Read it back and sample again. |
| Core socket | Root captures the original pattern and sets an `@`-prefixed value on the fault host. Verify the exact value. No socket listener is needed for a sampler refusal. | Root restores and verifies the captured regular-file value. |
| Unreadable core pattern | The sampling process must receive a read failure for the core pattern. There is no ordinary `core_pattern` value for this case. The fixture makes the observation unavailable. A live case needs a reviewed denied-read boundary for the actual caller. | End the isolated denied-read context and verify the normal read succeeds. Leave the live case open until a caller and procedure are approved. |
| Dumpability | The sampling process must report a nonzero dumpable flag. The shipped owner entry disables dumpability before setup. There is no host setting flip that isolates this process check at that entry. The fixture changes only the process observation. | End the fault process. Verify the next protected process reports `OK`. The actual launcher check belongs at its assigned boundary. |
| Core limits | The sampling process must report a nonzero hard limit or nonzero soft and hard limits. The shipped owner entry clears both. Changing a parent shell limit alone leaves that behavior intact. The fixture changes only the process observation. | End the fault process. Verify the next protected process has both limits zero. The actual post-exec check belongs at its assigned boundary. |

## 5. Record the disposition

Complete `l0-policy.md` and the W25 start entry. Record the sample, OD-2 statement, W23a evidence with its scope, open items and owner decision. Keep the setup held when a required item is open. L1, W40 and L2 each require their own applicable entry conditions and authorization. This run sheet ends before any provisioning command.
