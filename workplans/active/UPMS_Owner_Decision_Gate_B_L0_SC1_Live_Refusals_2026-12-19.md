# UPMS Gate B: owner decision on SC-1, which W23 refusals L0 shows live

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## The challenge

SC-1 was raised in the L0 kit review:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_L0_Kit_R1_Claude_Review_2026-12-19.md` | `74af3b4c3f689083fa88e6e13b6158f89b83fb7a5bce3ba71c3ec219a0404f43` |

The W23a "L0 pre-provisioning subset" cell and the candidate 14 L0 row do not say which policy faults L0 must show live, or which caller must refuse them. Before provisioning, no live entry can show a refusal safely:
- The supervisor's guard sits at PREPARE, which comes after provisioning.
- The owner tool's `setup` writes owner state before its policy check.
- Dumpability, the core limits and an unreadable core pattern cannot be isolated live at the owner entry.

## Decision

The owner's words, in reply to "For SC-1, which W23 refusals must L0 show live?": **"(i) Clean live sample"**.

Option (i):
- **L0 takes the clean live policy sample** through the shipped supervisor sampler. It records the owner's pre-provisioning policy qualification and starts the W25 continuity record.
- **The W23 refusals earn credit at L0 from the fixture refusal tests only.**
- **Live W23 refusals move to B-3 and L3,** where the real callers run: the supervisor's own samples before unlock, after each child exits, at cleanup and at each retirement. Each live fault needs its own owner authorization, as before.

Option (ii), rejected: a live no-provisioning refusal at L0, which would first need an owner-tool change.

## Effect

- L0 closes on:
  - the clean live sample, taken after the host boots with `nohibernate`;
  - the owner's qualification record;
  - the start of the W25 record;
  - fixture credit for the W23 pre-provisioning refusals.
- The D4 witness table and the successor workplan should state this allocation in their next revisions. Until then, this record governs the W23a L0 subset.
- The owner tool's pre-setup write-before-check finding stays open for a later owner-tool amendment. It does not block L0.
