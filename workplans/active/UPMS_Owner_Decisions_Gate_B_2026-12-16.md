# Owner decisions for Gate B, 16 December 2026

Recorded by Claude (Anthropic, AI, Opus 5.5) from the owner's messages in the integrating session. These are the owner's decisions; Claude's record of them is not itself a ratification of any proposal.

| Decision | Owner's words | Effect |
|---|---|---|
| Encrypted test storage | "LUKS files; I'll install" | Gate B uses LUKS container files provisioned by the owner's tool (`.dev/ops/upms-luks.sh`); the owner installed `cryptsetup`. |
| Swap | "Disable swap" | The Gate B host runs with swap disabled (0.19/0.20 §B3.3). Not yet in effect at the last host check. |
| Review convergence | "A: model, then code" | Option A of `UPMS_Migration_Contract_Gate_B_Allocations_Review_Convergence_2026-12-16.md`: executable protocol model with exhaustive crash-prefix tests, then implementation. |
| OD-4, container restore | "Yes, script only" | Setting `restore_via_tool` of proposal 0.20 §B0.5: containers are restored or replaced only through the owner's tool, which records a durable restore event that holds until the owner records positive independent provenance; any other restore is excluded from detection, like deliberate root fabrication. |

Still open: OD-2 (apport and hibernation off during Gate B), OD-5 (seal interpretation), OD-3 (ratification of the amendment after review).
