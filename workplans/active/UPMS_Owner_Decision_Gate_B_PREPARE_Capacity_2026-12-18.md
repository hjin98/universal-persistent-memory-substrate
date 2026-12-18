# Owner decision for Gate B: the capacity scope of PREPARE (Q-1), 18 December 2026

Recorded by Claude (Anthropic, AI, Opus 5.5) from the owner's message in the integrating session. This is the owner's decision. Claude's record of it is not itself a ratification of any proposal.

**Context.** Challenge 1a of `UPMS_Gate_B_B5a_R2_and_M_Claude_Review_2026-12-18.md` found a real conflict between the bound texts:
- The round 11i PREPARE check and D1 r3 require S to verify capacity.
- Ratified 0.42 §B5.2–§B5.4 defines capacity as the remaining worst-case demand, built from a qualified profile's bounds. It is checked "before each allocation and each write phase".
- 0.15 has no qualified profile yet.
- No B-0c text defines PREPARE's demand.
- D4 r3 W26 places the full capacity guard at the real allocations and writers, at B-3/B-5b and L3.

**The question put to the owner (Q-1):** for the pre-launch Gate B route (M, L1, L2), should PREPARE's capacity preflight check:
- **(a)** only the demand of the writes that PREPARE through INVENTORY can make (ledger records and reserve, nonce files, projection files), with the full profile-scaled worst-case demand checked at READER, before any allocation-using write; or
- **(b)** the full profile-scaled demand, which moves the genuine E23, W12 and W14–W18 positives, and L1 and L2's prepared route, until a qualified capacity profile exists?

| Decision | Owner's words | Effect |
|---|---|---|
| Q-1, PREPARE capacity scope | "Yes, (a)" | **(a) adopted.** PREPARE checks the demand of the pre-launch writes only: ledger records and reserve, nonce files and projection files. The checks are per allocation and for the external ledger parent, through `host.require_capacity`, at plan and at apply. The full profile-scaled worst-case demand of 0.42 §B5 is checked at READER authorization, before any allocation-using write. The owner accepts the stated cost: an attempt that passes PREPARE but later fails the READER check stays fenced, with ordinary service held, until Gate A's lawful ABANDON exists. |

**Consequences.**
- **Model.** No change.
- **Ratified 0.42.** No change. §B5's check "before each allocation and each write phase" is read as applying to each phase's own writes. The pre-launch phase's writes are the ones listed above.
- **D4 amendment A-1** (producer contracts §1.1 and the D1 PREPARE row) defines:
  - the pre-launch demand formula and its source;
  - the per-allocation and ledger-parent checks;
  - the capacity part of the PREPARE attestation's §4 content;
  - the READER-time full-demand check, as an obligation on B-5b and L3.
- **M.** The genuine E23, W12 and W14–W18 positives can then be produced at M without a supplied capacity input.

Still open: OD-2 (apport and hibernation off during Gate B, key-lifetime operating policy), OD-5 (seal interpretation), turning swap off and running the owner tool's setup, and B-0d ratification later.
