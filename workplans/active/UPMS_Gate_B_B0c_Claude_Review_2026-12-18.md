# Cross-family review of Gate B stage B-0c

18 December 2026 (UTC). The reviewer is Claude (Anthropic, Opus 5.5): three subagents, cross-family to the author GPT-6.2 Sol (OpenAI). Claude integrated their findings. The review follows SSDP 7.2.1 and was static and read-only.

**Subject.** Sol's nine B-0c deliverables at commit `5fb34af`, written under workplan candidate 14 (`0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4`):

| File | SHA-256 |
|---|---|
| `UPMS_Gate_B_B0c_D1_Operation_Contracts_2026-12-18.md` | `146ef9ec3b59aec4886da61b707b347d586560efd69f3fe194b23d4f02104158` |
| `UPMS_Gate_B_B0c_D2_Owner_Producers_2026-12-18.md` | `5d85db3a8ff6fb6b3ea2745692995bc9c9e20b728882254544de31e70e68668e` |
| `UPMS_Gate_B_B0c_D3_Entry_Matrix_2026-12-18.md` | `853281a300332a5a7a752b91640961f66ae74c72d9a665da9bb4ff05dbaef00b` |
| `UPMS_Gate_B_B0c_D4_Witness_Table_2026-12-18.md` | `dca7de5c3a67258bf56097226f47b85e1888489d445236069f109d2624696b87` |
| `UPMS_Gate_B_B0c_D5_Reachability_2026-12-18.md` | `30a0f3418729f1025fda31f3a13e84b4065573ec9fc257673fdd5907df738079` |
| `UPMS_Gate_B_B0c_D6_Lock_Descriptor_Lifetimes_2026-12-18.md` | `f3c7e1790904c07395af7b8c1989f97bf8bed9072c395c180fc339dc2e2f595d` |
| `UPMS_Gate_B_B0c_R13_Interfaces_2026-12-18.md` | `e489698e2b915218eecc913f6a2aa9a9befe1fcd7e74b1301ac19af8625acb07` |
| `UPMS_Gate_B_B0c_Producer_Contracts_2026-12-18.md` | `7f34b2dc3275f0f4487f95afb3abb0b269394683126f4976cf6ea12a9918646b` |
| `UPMS_Gate_B_B0c_Exit_Trace_2026-12-18.md` | `7ed078e3074dbe44a1220cfa396c8f388c00442361a3ab22780cd0d2f23d9f78` |

**Detailed reports**, bound here:

| Part | File | SHA-256 |
|---|---|---|
| A: the nine possible SERIOUS CHALLENGES | `UPMS_Gate_B_B0c_Claude_Review_Part_A_Challenges_2026-12-18.md` | `6663888ca736cec2c2f22aff0ff7707b708f1c4ac2c965a33f663e98a7d32ad2` |
| B: D4 witness table, D5 reachability, exit trace | `UPMS_Gate_B_B0c_Claude_Review_Part_B_Witness_Allocation_2026-12-18.md` | `d139ef8f3fd7c9988274536ff3fa4c3691c8211daed6a0ada0a015557d61686e` |
| C: D1, D2, D3, D6, R13 interfaces, producer contracts | `UPMS_Gate_B_B0c_Claude_Review_Part_C_Contracts_Interfaces_2026-12-18.md` | `13e3e9aa96e78b535aef1f48192b3f53c7b759419de2be5d2d7210da4c621b83` |

## Verdict

**PASS with repairs.** The B-0c exit is pending until revision 2 applies the repairs below and a delta check confirms it.

**What holds:**
- **Hashes.** All bound hashes match.
- **D1 coverage.** D1 classifies all 29 Actions, all 21 Checks and all 54 reconciliation operations. Every gated step is refused until B-0d, and every allowed path is executable.
- **Boot close.** No boot-close alternative remains.
- **D4 completeness.** D4 carries every B-0 and candidate 14 witness ID, in 222 rows with all eight columns.
- **Stage order.** Enrolled witnesses are real only at M or later. M's real positives end at `INVENTORY`. Supplied-state cases earn classifier credit only.
- **Lawful trajectories.** E23 and the two-boot §B7.2 trajectory are lawful under round 11i.
- **Proof consumers.** The proof-consumer table matches the model, apart from F-C11 below.
- **B-0d.** No B-0d mechanism is chosen.

**The nine possible challenges:**
- **Real, but narrow: one.** SC-5 affects only the L6b re-registration positive. It waits for an owner decision on OD-7 scope, which is not needed now.
- **Resolvable within existing authority: the other eight.** Ratified 0.42, the round 11i model and candidate 14's R13/R14 already settle them. As Sol wrote them, SC-1, SC-2, SC-3 and SC-9 block near-term exits more broadly than needed. Once revision 2 binds the repairs, none blocks B-0b, B-1, B-2, B-4, B-5a, M or E.

## Repairs for revision 2

Revision 2 is due from Sol as new files. Each item names its sources in parts A, B and C.

1. **Readiness marker (SC-3, C-F1, B-F2).**
   - R13 freezes the revision 8 marker as 0.42 §B7.1–2 defines it: the boot ID plus the current generation set, a canonical readiness projection of the manifest, not a digest of the whole file.
   - SC-3 is withdrawn, and the enrollment, activation and L1 cells are released.
2. **First-write observation (SC-1, C-F2, C-F10, B-F1).** The producer contract follows 0.42 §B6.3, lines 219–223.
   - *Before START,* positive absence comes from the durable START intent and projection. This is the "independent durable witness with reviewed ordering": WRITE cannot be planned before STARTED is projected. Every other cut returns `None`.
   - *Who builds what.* B-5a builds the producer, and its exit names the acceptance criteria. The post-START physical trace is held for the successor (B-5b, with Gate A for ABANDON and Gate C for the real writer).
   - *What an unknown observation holds.* State all of it: nonce registration after `settle_prepared`, `INVENTORY`, `READER`, `IMAGE` and ordinary admission. D5's M trajectory gains the registration steps between `settle_prepared` and `INVENTORY`. D1's RESCIND row adds positive write absence.
3. **W44a oracle (SC-2).**
   - The W44a oracle is the model's `capture_residue_without_authorization`.
   - The §B3.5 label in 0.42 is recorded as an erratum for the next amendment, which the owner routes. No change is made now.
4. **Earlier-boot mappings (SC-4).** One adapter rule: an earlier-boot generation reaches the model only with verified absence. Presence or ambiguity holds first, under a named producer reason. No model round is needed.
5. **Re-registration identity (SC-5).**
   - R13 defines `Directory.object_id` as the measured object witness, not a token issued per acquisition. D1 line 52's "fresh session token for every acquisition" is reconciled with this.
   - The genuine L6b positive is held pending the owner's decision: does OD-7's residual cover the AUTHORIZE_REREGISTER → REREGISTER handoff?
6. **Displaced copies (SC-6).** This is no longer a new challenge. Cite open §B9.1 (persistent roles) and §B4.4 (scratch), and keep the conditional hold.
7. **W47b placement (SC-7).** W47b goes at the first lawful settled-SELECTED boundary in the successor: L5b, or the §7 item 3 selected fixture. L3 earns no W47b credit.
8. **W28 stage-build writer (SC-8).** The W28 stage-build sub-rows are held for the Gate C corrected writer. The owner's scope choice is flagged for completion.
9. **Same-boot `abandoned-open` (SC-9, B-F3, C-F12).** E.b keeps a supplied-state control only. The genuine positive goes to the successor: L4 after a reboot, or E2. D5's E.b row, D4's W32b and D3 line 110 are corrected to match.
10. **Outer switch (C-F3).** R13 defines the installed switch's location, format and fail-closed reading, with one reader shared by B-0b and B-1.
11. **Recovery-copy names (C-F4).** R13 freezes the name grammar and an attempt identifier that survives ledger loss, reconciling the legacy UUID with the model's integer attempt.
12. **Launch entries (C-F5).** D3 classifies the existing launch entries (daemon PostgreSQL start, worker, transfer or restore-reader, `--restore-job`) as allocation-using launches that the gate refuses. This gives oracles for B-4, M and the E.b fresh entries.
13. **D1 rows.**
    - Split the owner-disposition observation row at D1:54 (C-F6).
    - Remove the close-hold precondition on restart retirement at D1:168 unless the model has it (C-F7).
    - State START's prerequisite once (C-F13).
14. **D3 additions.**
    - Resumed rows for a ledger-only retirement request, and for request removal and adoption after completion (C-F8).
    - Classify revision 7 `open`'s cancellation of a pending teardown challenge (C-F9).
15. **RELEASE consumers (C-F11).** Add the next attempt's PREPARE and DEENROLL to the list.
16. **Revision 7 leftovers (C-F14).** R13 defines or retires revision 7's `bound` manifest tag, and states how the root owner tool loads the lock helper.
17. **D4 and exit-trace corrections.**
    - W03b's live-row column (B-F4).
    - Report or remove the L1, L2 and fixture placements that go beyond candidate 14 §3a (B-F5).
    - Gate-refusal credit under the right rows for W41b and W12 (B-F6).
    - W04i excludes the genuine resumed open (B-F7).
    - The candidate 9 carry list gains B-3 for W23, W24 and C37; B-4 retirement fixtures for W34; L6 for W46; and the L-act cutover-script review (B-F8).
    - D4 cells for M, B-0b and B-1 exit items: mixed-protocol refusal, actor orders, isolated gate controls (B-F10).
    - W09's OD-4 event on the M fixture is sequenced after E (B-F11).
    - The dropped discriminators for W44, W31, W45 and W14 are restored (B-F12).
18. **Citations.** Fix the anchors (C-F15) and the candidate 9 range, 75–284 (B-F9).

**Routed to the owner, not needed now:**
- SC-5's OD-7 scope question, before L6b;
- the §B3.5 erratum, at the next amendment;
- SC-8's scope choice, at completion.

## Scope and limits

The review was static and read-only. No model, test, owner-tool or host run took place, and no gate evidence was prepared. Each part states what it examined and what it did not.

Part A compared design options analytically: two marker bindings, two `object_id` mappings plus a model change, and two first-write sources. None was executed. Parts B and C evaluated no variants.

No judgment relied on the accepted D1 theory–evidence formulation or the D2 retrieval method.

**Asserter.** Claude (Anthropic, AI, Opus 5.5), cross-family reviewer and integrating agent. This review accepts nothing on the owner's behalf.
