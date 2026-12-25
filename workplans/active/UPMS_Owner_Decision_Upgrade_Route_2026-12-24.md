# UPMS owner decision · the route for schema upgrades in this slice (D-218)

24 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (AI, Opus 5.6)

## Decision

The product owner answered **"Yes, draft it"** on 24 December 2026. The question was: "Should I draft the one-transaction upgrade and pause Gate B (**yes**), or keep to the recovery-copy design (**no**)?"

**This is a direction for the work. It ratifies no text and accepts no code.** The final text needs an outside review and the owner's ratification.

## What changes

1. **A new text is drafted** for an upgrade in place: all pending steps run in one database transaction, offline and supervised. An interruption leaves the old state or the complete new one. Databases older than schema 40 use archive and restore.
2. **Gate B is paused.** Its code stays and keeps refusing. Closing increment 16c no longer depends on it.
3. **The draft also settles** what happens to a pending correction when a start is refused for its schema, and lists the 11 existing commands that D4 §20 omits. The owner was told of both as part of the draft; the answers come to the owner with the text.

## What stays until a text is ratified

- `upms upgrade` refuses every pending migration.
- The recovery image (D3 0.3), the allocations 0.28 and 0.42, and the directions of 11 and 14 December stay as recorded. The draft must say openly where it limits them.

## What the owner was told before deciding

- After the upgrade is committed there is no exact way back. A fault found later needs a corrected version or an archive.
- Running all steps together had not been tested.
- Claude knows of no deployed UPMS instance. The owner named none.

## Basis

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Migration_Contract_State_2026-12-24.md` (not reviewed) | `c40749f65e24f61f1ec0643d6fb3a8dba022ff660b0b9f14db53d73137ea31a9` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| `workplans/active/UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` | `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |

Claude recommended this route and wrote this record. It states the owner's decision and accepts nothing on Claude's own authority.
