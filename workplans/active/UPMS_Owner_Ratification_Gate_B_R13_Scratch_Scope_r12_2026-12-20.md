# UPMS owner ratification · Gate B R13 scratch scope amendment r12 and the §5 capacity erratum

20 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.5)

## Decision

The product owner answered **"Yes, ratify r12"** on 20 December 2026. The question put to them was: ratify the scratch scope amendment r12 together with its §5 capacity erratum, answering yes to Q3 and Q4 and accepting the §18 consequences.

This record ratifies, by hash:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md` | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |

It answers SC-B1-1 (scratch per-writer quota scopes conflict with direct-root writer placement) at the normative level. SC-B1-1 closes for implementation when a reviewed implementation of this text is bound.

## What is ratified

Exactly the content r12 §2 names as normative:

- the scope layout and limits (§4), including the line 114 split;
- the single authoritative scope mapping (the §4.1 table) and the nonce exception at the mount root (§4.3, I-1);
- who creates and tags the scopes, and in what order, under the owner provisioning authority (§6.1);
- the stable pins, lock lifetimes, exact placements and operand identities (§§10.1–10.3 and 11);
- the §5 capacity erratum, which replaces capacity r6 lines 107, 110 and 193 and reads line 189 as §5 states;
- the replay predicate at S6 and S7 (§6.2);
- the exits under D2 r2 §B7.4 (§6.3);
- the hold on unplaced scratch writers (§13);
- invariants I-1 to I-6 (§6.4), including the adoption condition I-6.

Ratification incorporates R13 r7 line 136 and lines 138–152 and 154–165 as amended by r12. The remaining r12 content (prefix rows, adoption walk, checker, v2 grammar and reads, producers, inventory, faults, migration, known-path list, acceptance obligations) is D4 specification. It binds the implementation and changes by D4 review while the normative content holds.

## Owner answers

| Question | Answer |
|---|---|
| Q1 | (a), one hard cap per PostgreSQL cluster, with WAL as a measured sub-budget. Decided earlier (`UPMS_Owner_Decision_Scratch_Scope_Q1_2026-12-20.md`, SHA-256 `7de32e497a8a9ea3dc570b5b251bf07fed61b6017266af79ae613669c80fa0f3`). This record adopts its text, the §5 erratum. |
| Q2 | Closed: no residue co-residence path (§13). |
| Q3 | Yes. Every scratch writer that no §4.1 scope admits is held. The scratch-root nonce publisher stays the one bounded runtime project-0 case. |
| Q4 | Yes. `scope-sockets` 60 MiB / 1,000 inodes and `scope-tmp` 4 MiB / 24 inodes, keeping line 114's total. The temp sink admits no writer. |

## Consequences accepted

The owner accepts the r12 §18 consequences as written. In short:

- A surviving socket or other unattributed special inode holds **owner adoption** of a ready scratch generation until a lawful exit. A live writer or an unproved stop holds it only until a lawful drain and a fresh check. The hold reaches owner adoption only; ordinary admission and the routine sidecar checks stay under their existing gates.
- A current-boot generation without verified durable S4 rows holds until a lawful exit, with the exit accounting r12 §18 states.
- Before enrollment, a legacy direct operation on a scratch target refuses.
- A same-boot `boot-settled` prefix with the marker missing holds readiness resumption until a real reboot.
- An earlier-boot v2 storage record confers no scope evidence and authorizes nothing.
- Under Q1 (a), a fast WAL burst between samples can consume anchor data or temporary headroom. The enclosing hard cap and the separate physical-fit proof bound the damage.

## Review evidence

| Item | Result |
|---|---|
| Drafts r1–r12 | Claude (Opus 5.5) subagent, in `workplans/active/` |
| GPT-6.2 Sol cross-family reviews r1–r11 | NO-PASS each; findings repaired in the next draft |
| GPT-6.2 Sol review of r12 (`UPMS_Gate_B_R13_Scratch_Scope_Amendment_r12_Sol_Review_2026-12-20.md`, SHA-256 `755dca7c75ea3d45da5b98fbb262ad82c05fb6ae91b3da70837c5f5d6bd93fab`) | PASS with repairs. Ready for joint owner ratification with Q3, Q4 and the §18 consequences. |

## Carried into implementation

- **F-SCR12-01 (Low, D4).** A1 asserts `current`, `absent` or `unproved` from the actual observation, with a present-marker verification negative. A2 keeps positively absent markers for S5 cuts. §§6.2 and 9.4 and T5 align with A1: `status` starts no S6, `boot-settled` or S7, and may finish or roll back a surviving journal exactly as `load` authorizes.
- **F-SCR12-02 (Low, D4).** A10 runs through an authorized pre-seal fixture `open` on a ready enrolled generation, with the post-seal refusal asserted separately. It includes the A1 process cut after the marker rename and before its parent sync, and observes shared-lock contention and the unlocked orphan census as separate branches.
- The D4 obligations carried in the r12 Sol review.
- Every changed producer, caller, witness and manifest row is rebound when the implementation returns (O-12).

## Holds that stay

Everything r12 §20 holds by name: `anchor-init` and `verify-init` (SC-R5-INIT); `verify-restore`; line 112–113 scratch writers and the scratch control and registration writers; spool and diag writers; line 115 co-residence; any view that cannot discriminate; readiness resumption at a same-boot markerless settled prefix; installed `setup` and `open`. All holds of `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` (SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`) stay. This record grants no installed authority and changes no instance layout or A/B exchange.

**Not covered.** The conditional Serious Challenge SC-RB1R34-1 (where the configured data directory belongs relative to the live PostgreSQL role) raised in the Claude delta check of B1 r3/r4 concerns the instance layout and entry classification. It is not answered by this record.

**Reopen** on any r12 §20 trigger: a successor placing a new writer on scratch; a kernel fixture showing a non-discriminating view, an `EXDEV` in a B-3 flow or an exceeded §12 bound; or a PostgreSQL program shown to change its cwd other than to its data directory.

## Independence

The text was drafted by a Claude agent and reviewed by GPT-6.2 Sol (cross-family). This record is written by Claude at the owner's instruction. It records the owner's decision and accepts nothing on Claude's own authority.
