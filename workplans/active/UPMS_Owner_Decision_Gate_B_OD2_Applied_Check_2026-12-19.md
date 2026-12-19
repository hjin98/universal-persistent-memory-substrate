# UPMS Gate B: OD-2 settings applied, read-only check

**Date** 19 December 2026, about 20:31 UTC · **Protocol** SSDP 7.2.1 · **Checked by** Claude (Anthropic, Opus 5.5, the integrating session), read-only · **Applied by** the product owner (human), with privileged commands

This record adds to the OD-2 decision and does not change it:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md` | `15dbb9f4cadb66a58fa925de81aa4f6f98d9749f187e8cc7eb37be3cc1580166` |

## Commands the owner ran

1. `sudo sed -i 's/^enabled=1/enabled=0/' /etc/default/apport`
2. `echo 'kernel.core_pattern = core' | sudo tee /etc/sysctl.d/60-upms-gate-b.conf`
3. `sudo sysctl --system`. It applied the new file. It also printed two "Invalid argument" lines for Ubuntu's default `accept_source_route` and `promote_secondaries` keys, which are unrelated and pre-existing.
4. `sudo systemctl mask hibernate.target hybrid-sleep.target suspend-then-hibernate.target`
5. `sudo apt-mark hold apport`
6. `sudo systemctl disable --now apport.service`, as the owner reported.

## What the agent observed

| Policy item | Source read | Observed | Meets OD-2 |
|---|---|---|---|
| Crash dumps name a regular file | `/proc/sys/kernel/core_pattern` | `core` | yes |
| The setting persists across boot | `/etc/sysctl.d/60-upms-gate-b.conf` | `kernel.core_pattern = core` | yes |
| apport off | `/etc/default/apport`; `*.wants` links; process list | `enabled=0`; no `apport.service` link; no apport process | yes |
| apport cannot be updated back on | `dpkg --get-selections apport` | `hold` | yes |
| Hibernation disabled | `/etc/systemd/system/{hibernate,hybrid-sleep,suspend-then-hibernate}.target` | each links to `/dev/null` (masked) | yes |
| No active swap | `/proc/swaps`; `/etc/fstab` | none; the swap line is commented out | yes |
| No resume device | `/sys/power/resume` | `0:0` | yes |
| No crash kernel loaded | `/sys/kernel/kexec_crash_loaded` | `0` | yes |
| Shell core limit | `ulimit -c` in the agent's shell | `0` | informational only |

## Limits

- **Hibernation is masked, not removed from the kernel.** `/sys/power/disk` still lists hibernation modes. A direct privileged write could still request hibernation, but without swap or a resume device there is nowhere to write the image. The owner's operating statement covers this route.
- **This check proves the state at one moment only.** Continuity until the W25 closeout rests on the owner's operating statement in the OD-2 decision.
- **The agent did not run `systemctl`.** apport's service state is inferred from the missing enable link, the missing process and the owner's report.

## Effect

The OD-2 host settings are in place. L0 may start when the owner chooses.
