# Owner decision for Gate B: the reading of 0.42 §B7.2, 18 December 2026

Recorded by Claude (Anthropic, AI, Opus 5.5) from the owner's message in the integrating session. This is the owner's decision. Claude's record of it is not itself a ratification of any proposal.

**Context.** SC-1 of `UPMS_Gate_B_B4_R4_and_B5a_Claude_Review_2026-12-18.md` describes a reboot cut that deadlocks:
1. The owner DISPOSEs the scratch roles.
2. The host reboots before the supervisor projects that disposition.
3. Readiness is absent and no scratch is mounted.
4. In round 11i, the supervisor's projection must come before any owner boot step.
5. The candidate D4 producer texts hold the projection while any allocation is missing.
6. Only the owner's boot mounts scratch.

**Text read.** Ratified 0.42, §B7.2 item 2, "Exclusion", in `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (SHA-256 `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86`, line 244):

> it refuses any other write or cleanup without a readiness marker for the current boot …, and when any allocation is missing, late, wrongly mounted or partial.

**The question put to the owner:** whether the missing-allocation refusal covers only "any other write or cleanup", or also the projection of an exact durable owner disposition without readiness.

| Decision | Owner's words | Effect |
|---|---|---|
| §B7.2 reading | "Yes, only those" | The missing-allocation clause governs only "any other write or cleanup". The once-only projection of an exact durable owner disposition without readiness is **not** refused because an allocation is missing, late, wrongly mounted or partial. All its other conditions still apply: the shared lifecycle lock, a clean policy sample, a verified matching active enrollment line, and the exact durable disposition. The append still supplies neither readiness nor allocation or phase authority. |

**Consequences.**
- **Model.** No change and no model round. Round 11i (`src/upms/gateb_protocol.py`, SHA-256 `7b1cad41…`) already orders the projection before the owner's boot, and observes scratch after a restart as unmapped.
- **Ratified 0.42.** No change.
- **D4 amendment (route of SC-1).** Producer contracts r5 §3 defines a restricted disposition observation for this projection only. It consists of:
  - a complete scan of the instance allocation's roots;
  - each scratch slot observed as positively unmapped by the host reader, in the model's post-restart shape. That is a measured absence of the mapping, not an unscanned directory.

  The matching B-2 namespace check and the `_bind(disposition_only=True)` path change under that amendment, with cross-family review. Deadline: before L1.

Still open: OD-2 (apport and hibernation off during Gate B, key-lifetime operating policy), OD-5 (seal interpretation), turning swap off and running the owner tool's setup, and B-0d ratification later.
