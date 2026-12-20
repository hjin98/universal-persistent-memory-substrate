# UPMS Gate B: owner decision on the E24 key-free launch challenge

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## The challenge

GPT-6.2 Sol raised it in run `s16cb3f` while drafting the B-3 glue amendment r3. It is recorded in the r3 implementation report, uncommitted at the time of this decision:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r3_2026-12-19.md` (state at decision) | `7803deba062ce14f409f28234f18d68f90c54ecbd368ce66c0f5999c88b10a88` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (ratified 0.42) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

0.42 §B3.2, requirement 2: "From creation onward, no child holds the lifecycle lock, a use lock or the endpoint lease, or a copy of a live recovery key." §B3.1 also keeps the owner recovery key out of every child process input other than the bound unwrap call.

In the current prepared capture, the E24 caller holds the archive kit's recovery identity, the selected validated archive and a committer with the request key before it starts the source and verification postmasters. The native birth creates the child from that process's memory. Moving the later KMS reads, closing descriptors, or replacing memory at `exec` cannot make the child key-free at creation. So the requirement cannot be met by the current process structure.

## Decision

The owner's words, in reply to "Have PostgreSQL started from a separate key-free helper process?": **"Yes, helper process"**.

## What it means

1. **A launch helper.** A separate launch-producer process is created when the supervisor starts, before the supervisor accepts any key or private material. It never receives a recovery key, signing key, request key, KMS secret or decrypted archive content, then or later.
2. **What the helper owns.** It creates every allocation-using child through the B-0d birth mechanism: the source and verification postmasters and the client programs. It holds, or receives from the supervisor as exact held tokens, the endpoint, instance and lifecycle exclusions that a launch needs. It receives only public recipient and verification material, verified pins and the exact admission inputs.
3. **What stays with the key holder.** The qualified key-holding process keeps the private material. It asks the helper for launches over a bound channel and does its SQL, key and copy handoffs over pipes. The existing order of READER, identity, custody and stop does not change.
4. **What is not allowed.** An E24 session that already holds the old kit, a validated archive or a keyed reader is never the creator of a child.
5. **Witness.** A test shows the helper's memory and inputs contain no key material at each child creation, and that a launch requested by the key holder produces a child with no inherited key. The real-host check belongs to B-3.

The design details (how the helper is started and supervised, the channel, how held lock tokens pass, what happens if it dies) are B-3's D4 choices. They come to the owner in the B-3 glue amendment, after cross-family review.

## Effect

- The B-3 glue amendment's next revision designs and binds the helper and binds this record by hash.
- The installed E24 handoff stays held until that revision is ratified.
- The next revision of the 0.42 text, or of the D4 witness table and R13, should carry this rule. Until then this record governs.
