
# UPMS Gate B B-0d implementation report r3

19 December 2026 · SSDP 7.2.1 · Codex · Fixture evidence for a draft

The two reopening findings were reproduced in s16cb3b and confirmed by the
cross-family reviewer. The role path check now matches owner provisioning.
Ordinary path walks keep no-follow directory opens. The launch checks the
recorded and visible mount IDs, without adding a mount or alias. Close uses
the same role map. The namespace uses separate legacy and new ownership
rules. Tests cover the common lifecycle inode, shared and exclusive open
modes, a missing fixed inode, seal metadata, wrong role and changed mount ID.

The r2 tests for fence retirement, absolute executable, signal reset,
launch hold and the host-wide launch barrier still run. The late first
and second access witness now resolves the actual sibling path form. The
test passes pipe, signal and inode checks on private fixture roots.
Test selection, totals and mutation checks are in the [combined report](UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md).

Fixture ownership is a custodian model. It gives no cross-UID installed
access evidence. The realized evidence covers the fixture mechanisms,
including failure cuts. It does not cover a real dm/ext4 chain, cgroup
placement, privileged boot, physical close, actual READER or B-3. There
were no scientific results or delegated runs.

## Change map from r2

- Add the two reopening findings, role and mount checks, and a shared sealed lock namespace.
- Keep the existing close, handoff and failure tests. Shift fixture paths to the installed layout.
- Carry the proposed installed lock integration for review. The combined B-3 report records the socket and spill decisions and the current hold.

## Code and fixture bindings

| File | SHA-256 |
|---|---|
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b0d_birth.c` | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `tests/test_gateb_b0d.py` | `c5d4a49eb2b0d272fcbd614405ab241426a322851d390903d575169bf749d450` |
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
