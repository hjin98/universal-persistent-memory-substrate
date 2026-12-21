# UPMS owner ratification · Gate B installed data-directory layout r5

21 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.5)

## Decision

The product owner answered **"Yes to both"** on 21 December 2026. The question put to them was: ratify layout r5, and bind round B1 for test fixtures only. This record covers the first half. The round B1 binding is recorded separately (`UPMS_Owner_Binding_Gate_B_Round_B1_2026-12-21.md`).

This record ratifies, by hash:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md` | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |

It realizes the owner's direction decision `UPMS_Owner_Decision_Installed_Data_Dir_Layout_A_2026-12-20.md` (SHA-256 `dc681228c14f0d0e18f13f9c422c74a3c80ef82225994ddeb6ff1c2daa129f87`). It answers the D3 part of the conditional Serious Challenge SC-RB1R34-1 (where the configured data directory belongs relative to the live PostgreSQL role) for the stopped-source and qualification design. The D4 part was answered by round B1 r5.

## What is ratified

The normative core of r5 §4, in the bounded scope of r5 §2:

- layout A (§4.1): the configured instance `data_dir` is the whole `live` role directory; PostgreSQL's data directory is the real child `live/pg`; the key store is `live/keys`; `OWNER_DIR/backup` stays off every managed allocation;
- the clause amendments M1–M6 (§4.2);
- the namespace invariants NI-1 to NI-8 (§4.3);
- the (`live`, `pg`) pin and identity reads, M4a and M4b (§4.4);
- the per-consumer stopped and running rules (§4.5), the paths (§4.6), and the clean source, clean forward target and fenced failure residue (§4.7);
- the held inputs and the no-move release under its existing prerequisites (§5);
- the capacity readings (§6) and the adoption, credential, E19, key-store, WAL and diagnostic rules (§7), for qualification.

The witness list of r5 §10 is non-exhaustive D4 specification. A missing cut, call path or code site is a D4 obligation, unless an invariant is wrong, unrealizable, contradicts ratified authority or the model, or fails to cover a class of path.

## Owner answers

The answers are the four recommended in r5 §9 and in the Sol review's owner-readiness section.

| Question | Answer |
|---|---|
| 1 · Layout A | Yes. M1–M6, NI-1 to NI-8 and the per-consumer identity and stop rules, for the stopped-source and qualification design. Role-root allocation identity, whole-tree accounting and the bounded source sink stay. F-LAYOUT-02 is answered in design by the real child and its independent charge; measured capacity qualification is still due. |
| 2 · Credentials and E19 | Yes. Off-allocation `OWNER_DIR/backup`; production-derived E19 operands, bound independently by parent and child before any effect; Q2(a) `live/credentials` as the intended location. HP-5 gates activation. Q2(b) stays unavailable. |
| 3 · Key store | Yes. `live/keys` for qualification. The production key-store wording (F-LAYOUT-03: profile 0.60 line 96 says a wrapped store, the code stores unwrapped `data_dir/keys/kms.json`) and the host-wrapper question stay with OI-4. Per-unit erasure stays unclaimed. |
| 4 · Qualification only | Yes. A scope of design and future evidence. No installed effect follows. |

## Repairs carried in this record

- **F-LAY5-01 (Low, D3 scope wording).** Read r5 §5.2 and the §10.1 row "ABANDON (realized) or FORWARD (model evidence) through ACCOUNT" as follows. No-write selection with its actual proof is distinct from terminal qualification, which needs separate authority. **The OD-5 terminal hold stays in force:** HP-3 holds the OD-5 disposition, and this record decides nothing about it. A positive release witness is conditional on an approved disposition, including the existing IMAGE_GONE gate for an image never produced. D4 adds a negative in which every copy name is absent and disposition authority is absent: the fences stay and no terminal record is appended.
- **F-LAY5-02 (Low, locator).** M4b names "layout r4 §4.4". Read it as r5 §4.4. The next text revision fixes the locator. The operative rule is already in r5.

## Carried into implementation (D4)

- **F-LAY5-03.** Temporary identity, proofs and charge for publisher temporaries on replaced and rebound roots, as the Sol review states. Survivor cleanup stays with OI-9.
- **F-LAY5-04.** HP-7 at the first effect: an installed-shaped negative with IMAGE evidence available and the writer unbound, through the real entry and the automatic or resumed path. No START intent, writer launch, WRITE append or forward ACCOUNT effect. A preserved START intent cannot be recast as no-write on restart.
- **F-LAY5-05.** E19 operand coverage with production-derived data-directory and PGDATA operands and an off-allocation backup directory. This is the same gap as F-RB1R5-01 in the round B1 binding.
- The D4 obligations of r5 §10 and the remaining open items OI-1 to OI-10 with their named owners. F-LAYOUT-04 (W's `AGENTS.md` names superseded authority) stays under OI-8.
- Every changed producer, caller, witness and manifest row is rebound when the implementation returns.

## Review evidence

| Item | Result |
|---|---|
| Proposals r1–r5 | Claude (Opus 5.5) design subagent, in `workplans/active/` |
| GPT-6.2 Sol reviews r1–r4 | NO-PASS each; findings repaired in the next proposal. r4 accepted the invariant-core structure. |
| GPT-6.2 Sol review of r5 (`UPMS_Gate_B_Installed_Data_Dir_Layout_r5_Sol_Review_2026-12-20.md`, SHA-256 `f8c9c1d4deeb7710576657ebb6c6f3919abeeb220a50b6c9aced0bfbe4edb806`) | PASS with repairs for exact r5, in the bounded D3 scope. Owner readiness: yes, with four affirmative answers and the two Low repairs carried here. |

## Holds that stay

- HP-1 to HP-7 (r5 §2) stay held, with their named owners. In particular HP-7 holds the in-place writer and the forward terminal mirror on `live/pg`; the written route is model evidence only, and START is not taken outside model evidence.
- Installed enrollment, `setup`, `open` and adoption, positive READER, ordinary serving, release effects, corrected publication, scratch writers, later project reuse, and fault and reboot handling each need their own proof and authority. This ratification supplies none.
- All holds of `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` (SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`), `UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` (SHA-256 `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6`) and `UPMS_Owner_Ratification_Gate_B_Allocations_0_42_2026-12-18.md` (SHA-256 `cb24d4f9360701151409d53a5530a97a5e45c9dbf2091485d1552255efba7fdc`) stay. This record grants no installed authority.

**Reopen** if an invariant of r5 §4 is shown wrong or unrealizable, contradicts ratified authority or the 0.42 model, or fails to cover a class of path; or if Gate C binds HP-7 or the corrected-publication contract (HP-4) in a way that changes the namespace.

## Independence

The text was drafted by a Claude agent and reviewed by GPT-6.2 Sol (cross-family). This record is written by Claude at the owner's instruction. It records the owner's decision and accepts nothing on Claude's own authority.
