# Owner ratification of the Gate B allocations amendment 0.28 (OD-3)

17 December 2026 · Recorded by Claude (Anthropic, AI, Opus 5.5) under SSDP 7.2.1. Claude authored 0.28; this record transcribes the owner's decision and is not Claude's acceptance of its own text.

In the integrating session the product owner replied "Ratify 0.28". The request was to ratify exact proposal 0.28 as the basis for Gate B implementation (OD-3), after GPT-6.2 Sol's cross-family review of 0.27 (PASS with repairs) and its repair check of 0.28 (PASS as the Gate B implementation basis, pending OD-3).

| Bound artifact | SHA-256 |
|---|---|
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_28_Gate_B_Allocations.md` at `12799dc` | `25520f52d27ec4102cc6c38f3824d9b08982664c974f8b523248c6da8a7573f8` |
| `UPMS_Migration_Contract_0_27_Gate_B_Sol_Review_2026-12-17.md` at `12799dc` | `c216ca38b8137bfad9dee7b6d4512bd93e48ca70a913b3c3f4cc288b4fc5feba` |
| `UPMS_Migration_Contract_0_28_Gate_B_Sol_Repair_Check_2026-12-17.md` at `d2c95c2` | `8068b9bfff6ead8dfc61ef23b31feda9ee3e542455de3fc78f779e75c0e9d450` |
| `UPMS_Gate_B_Rounds_8_9_Claude_Review_2026-12-17.md` (cross-family review of the model) | `0476cddcb3b55eaf9a09006370fa119c5e5cb5929941c6432c45aaecdc0b046b` |
| Protocol model `src/upms/gateb_protocol.py` (normative for §B6.3) | `73ba11a525b5b5f98de386652bbc63cfea3222017ef2ab594670812baf52af22` |
| Model tests `tests/test_gateb_protocol.py` | `1b9a0cc0032f9ab56708c3a4d6f1dc78b18e8bc358deb3d1423b79d3cf16efc3` |
| Round 9 reachable-state table | `f7d17935544ccca45273afb7bba1f577253f3276a686da74a198a3058569d396` |
| Round 9 evidence | `30522cec17741c85cced6604b102ed536029f6055340b1f74431bf7d8ed9b444` |
| Owner decisions (LUKS files, swap, model first, OD-4; OD-6 and OD-7; OD-7 re-registration) | `f1e53d15027366d957a38f2d71877eb85c93348d61766c42884efaf64fb70211`; `67046a7d193387b5719934b9e91a64ab1cd9f231ac6aa83ec943cfd371fbf19d`; `4e605c4f85740c0115d5e5160190103906a30c5ae0cda388631605dc12cc2766` |

The remaining inputs are bound by hash inside 0.28; all 46 matched at the repair check, and the artifacts above were rechecked at `d2c95c2`.

**What is ratified.** 0.28 as the D4 basis for Gate B implementation under D4 0.77 and the ratified D3 0.3 supplement, including §B0 (scope, trust and fault model of the first Gate B profile), the owner's roles in §B3.3, §B4 and §B6.1, and the bound round 9 protocol model as the normative transition system for §B6.3, in the owner-selected profile (`restore_via_tool` with OD-7 continuation, constructed through `initial_owner_selected_state`).

**What is not ratified or settled.**
- §B9 stays open: each item keeps the fence until resolved, except item 6, decided for the selected profile.
- OD-5 is pending. Until the owner decides it, no implementation removes recovery bytes after settled selection, and Gate C publishes no credential, on the strength of the two-record seal reading.
- OD-2 (apport and hibernation off during Gate B; key-lifetime operating policy) is pending.
- The owner provisioning tool (revision 7) is operational, not authority. Its setup, turning swap off and every live qualification item are still to do.
- No implementation is accepted, no profile is qualified and no deployment is admitted. Increment acceptance, profile admission and Gate C each need their own evidence and owner approval.
- A model change, a new state dimension, a new transition or a new authority rebinds the model and needs cross-family review and the owner's ratification again.
