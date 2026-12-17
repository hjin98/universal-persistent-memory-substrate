# Owner decisions for Gate B: OD-6 and OD-7, 17 December 2026

Recorded by Claude (Anthropic, AI, Opus 5.5) from the owner's message in the integrating session. These are the owner's decisions; Claude's record of them is not itself a ratification of any proposal. Continues `UPMS_Owner_Decisions_Gate_B_2026-12-16.md`.

The question put to the owner: whether to accept the risk that an accidentally restored folder is taken for the original — about one in four billion per such restore, given the folder's inode number is reused — for both OD-6 (an already registered folder) and OD-7 (a folder whose hold was lost before registration finished), or instead to rule out restoring folders from file copies and keep the hold.

| Decision | Owner's words | Effect |
|---|---|---|
| OD-6, identity residual | "Yes, accept both" | Accepted: an accidental file-level restore of a deleted registered directory that reproduces its inode number, inode generation and nonce bytes is a residual risk of the first Gate B profile, not detected. The estimate is conditional on inode reuse and an independent uniform 32-bit generation, neither measured. The generation check stays required. |
| OD-7, interrupted registration of a persistent role | "Yes, accept both" | Accepted: after any loss of a persistent role's descriptor session between the prepared capture and `registered`, the profile continues when the observed filesystem UUID, protection identity, inode, system identifier and generation equal the prepared capture, with a fresh preflight, a new or renewed intent and fresh syncs (the model's OD-7 flag enabled). The owner accepts that an unrelated equal-location, equal-generation replacement with empty nonce paths would receive the nonce. As product owner, the owner also gives the D3 assent this reading of D3 0.3 rows 72 and 76 needs. Scratch roles are outside OD-7. |

Still open: OD-2 (apport and hibernation off during Gate B, key-lifetime operating policy), OD-5 (seal interpretation), OD-3 (ratification of the amendment after review); turning swap off and running the owner tool's setup.
