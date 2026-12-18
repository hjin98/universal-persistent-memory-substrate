# Claude diff confirmation of B-0c revision 3: B-0c exit met

18 December 2026 (UTC). The reviewer is Claude (Anthropic, AI, Opus 5.5), integrating agent, cross-family to the author GPT-6.2 Sol (OpenAI). The confirmation follows SSDP 7.2.1. It is the diff confirmation that the revision 2 delta check (`UPMS_Gate_B_B0c_R2_Claude_Delta_Check_2026-12-18.md`, `1de8cee85f269eaa247c02889aace33a9016185e3cf0a0f3a324216378d8a0a3`) asked for: the check gave PASS with repairs N1–N3, and Sol applied them in revision 3.

| Revision 3 file | SHA-256 |
|---|---|
| `UPMS_Gate_B_B0c_R13_Interfaces_r3_2026-12-18.md` | `1439640f9b1801a4267aadb782f92f31f150f762a5df97ed936f95412d35030a` |
| `UPMS_Gate_B_B0c_D1_Operation_Contracts_r3_2026-12-18.md` | `9444d361ceb4ce799695aa8193d06856703358ac8668140e598998ecad053f3a` |
| `UPMS_Gate_B_B0c_D3_Entry_Matrix_r3_2026-12-18.md` | `8df45e8319cc04af75f54f39bf9f397860a6c9cf9344cb13964d90481f0b0d5a` |
| `UPMS_Gate_B_B0c_D4_Witness_Table_r3_2026-12-18.md` | `3c947cf66ac6414c5753ebecdda9a14f5613863e31959ab1cd2cf879a8a9d5ae` |
| `UPMS_Gate_B_B0c_Exit_Trace_r3_2026-12-18.md` | `677401a0a09eb7aa4bc5b1130d9e4d4c417b0f559ad83eb88c122ddd07795f10` |

The current B-0c package is these five files plus the unchanged revision 2 files of D2, D5, D6 and the producer contracts. The revision 3 exit trace binds all of them.

## What the diff shows (r2 → r3)

Besides the status line, the bindings to r2 and the delta check, and a change map, each file changes only as follows.

- **N1, applied.** The outer switch now gates only enrollment and the supervisor's admission of an enrolled instance (R13, D1, D3, G01). This matches candidate 14 R12.
  - These owner paths run under their own preconditions while the switch is closed: the §B3.3 policy path, §B0.5 OD-4 withdrawal, restart and same-boot `abandoned-open` accounting, and §B7.5 never-enrolled teardown.
  - An independently lawful installed boot opens and publishes readiness with the switch closed. Supervisor admission stays refused, and the inner gate is unchanged.
  - W12/E35, G02 and ACT are aligned.
- **N2, applied.** `observe_readiness` checks the instance row and the filesystem UUIDs, then drops them. It supplies the boot UUID and ordered (scratch role, generation) pairs, translating names to the model's `PROFILE_SCRATCH` (`src/upms/gateb_protocol.py:106`). Verified `absent` maps to `None`. `unproved` holds at the producer and is never passed as `None`.
- **N3, applied.** `descriptor_session` is a positive integer: 0 is never issued, and no value is reused across process lifetimes or boots. A session continues across a reacquisition only after a §B2.2 path-to-pin re-check. A failed check invalidates the receipts (R13, D1).
- **N5, applied.** D1's START row requires positive first-write absence.

**Mechanical checks.**
- All 190 SHA-256 bindings in the five revision 3 files match the working tree.
- The revision 1 and revision 2 files are unchanged.
- No absolute paths.

**Nothing else changed.** No other change appears in the diff. No ratified rule changed, no B-0d mechanism was chosen, and no owner-held item was altered.

## Determination

**The B-0c exit is met.** The cross-family review (`UPMS_Gate_B_B0c_Claude_Review_2026-12-18.md`) and the delta check are satisfied. Under candidate 14 §3, dependent coding may begin: B-0b, B-1, B-2, B-4 routing and B-5a, each with its own named prerequisites. B-0d's isolated design may proceed in parallel.

**Still routed to the owner, at the stated boundaries:**
- SC-5's OD-7 scope question, before L6b;
- the §B3.5 erratum, at the next amendment;
- W28's scope choice, at completion.

**Scope.** This confirmation is a static diff check plus hash and citation verification. It produced no realized results and no gate evidence, and it evaluated no variants. It accepts nothing on the owner's behalf.

**Asserter.** Claude (Anthropic, AI, Opus 5.5).
