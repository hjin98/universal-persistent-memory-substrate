# Owner action for Gate B: swap turned off, 18 December 2026

Recorded by Claude (Anthropic, AI, Opus 5.5) from the owner's terminal commands in the integrating session, with Claude's read-only checks. This is a record of an action the owner carried out. It is not a ratification of any proposal.

**Decision carried out.** "Disable swap", from `UPMS_Owner_Decisions_Gate_B_2026-12-16.md`.

**What the owner ran, in order:**
1. `sudo swapoff /swapfile`
2. `sudo sed -i 's|^/swapfile|#/swapfile|' /etc/fstab`
3. `sudo rm /swapfile`

**Checks by Claude, all read-only:**

| Check | Result |
|---|---|
| `/proc/swaps` after step 1 | Header only: no active swap |
| `free -h` after step 1 | Swap 0B |
| `/etc/fstab` after step 2 | The swapfile line is commented out, so no swap is enabled at boot |
| `/swapfile` after step 3 | The file is absent |
| Kernel command line | No `resume=` parameter, so hibernation did not use the swapfile |

**Effect.** The host has no swap now, and none comes back at boot. The open OD-2 item is unchanged: turning off apport and hibernation during Gate B, and the key-lifetime operating policy.
