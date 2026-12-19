# UPMS Gate B: owner decision OD-2, host memory policy for the key lifetimes

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## Decision

The owner's words, in reply to "Decide OD-2 as recommended?": **"Yes, as recommended"**.

OD-2 asks two things: that the apport crash handler and hibernation are off on the Gate B host while Gate B runs, and that the owner states the host's operating policy for the key lifetimes (0.42 §B3.3 and §B9 item 2).

## The owner's operating statement

The host memory policy of 0.42 §B3.3 holds as **one standing policy** on the Gate B host. It runs from before L0 until the last scratch key is retired or explicitly disposed of and the owner recovery key is scrubbed (the W25 closeout). It is not switched on and off per key. Every key lifetime therefore lies inside one continuous policy period. The policy is:

- No active swap and no resume device. This is the owner decision of 16 December 2026; swap was turned off and the swap file removed.
- Hibernation disabled. `hibernate.target`, `hybrid-sleep.target` and `suspend-then-hibernate.target` are masked. Suspend to RAM is not covered and stays allowed.
- No crash kernel loaded.
- `kernel.core_pattern` names a regular file: `core`, set persistently in `/etc/sysctl.d/60-upms-gate-b.conf`. The apport service is disabled, apport is off in `/etc/default/apport`, and the apport package is held so an update cannot re-enable it.
- No change to any of these during the policy period. Any change, and any boot into a different configuration, is recorded by the owner as an incident under §B3.3 and handled owner-first.

After Gate B, the owner may undo these settings by unmasking the targets, re-enabling apport, unholding the package and removing the sysctl file.

## Host state

Agent read-only observation before the owner applied the settings, 19 December 2026:

| Setting | Observed | Meets the policy |
|---|---|---|
| Swap (`/proc/swaps`) | none | yes |
| Resume device (`/sys/power/resume`) | `0:0` (none) | yes |
| Crash kernel (`/sys/kernel/kexec_crash_loaded`) | `0` | yes |
| `kernel.core_pattern` | pipe to apport | no, until applied |
| Hibernation (`/sys/power/disk`) | listed; no swap or resume device | not formally |

The owner applies the settings with privileged commands, which agents do not run. The agent's read-only check after they are applied is appended below by a new record or an addendum file, not by editing this one.

## Effect

- OD-2 is decided. L0 may start once the applied settings are confirmed by the read-only check.
- Continuity between policy samples rests on this statement, which is qualified separately in the L0 to W25 evidence, as §B9 item 2 requires.
