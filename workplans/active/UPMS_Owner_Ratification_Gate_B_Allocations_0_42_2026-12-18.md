# Owner ratification of the Gate B allocations amendment 0.42 (OD-8)

18 December 2026 (UTC) · Recorded by Claude (Anthropic, AI, Opus 5.5) under SSDP 7.2.1. Claude authored 0.42 and its predecessors 0.29 to 0.41. This record transcribes the owner's decision; it is not Claude accepting its own text.

In the integrating session the product owner replied "Ratify 0.42". The request asked them to ratify exact proposal 0.42 under OD-8, as stated in its open-decisions section, following two checks by GPT-6.2 Sol, both cross-family:
- Sol's review of 0.41 found PASS with repairs.
- Sol's repair check of 0.42 found PASS for owner ratification, with all five repairs closed and no new finding.

| Bound artifact | SHA-256 |
|---|---|
| `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` at `4cd5cbe` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `UPMS_Migration_Contract_0_41_Gate_B_Sol_Review_2026-12-18.md` at `4cd5cbe` | `6d69bcf98d83bec8be756dceed8368c5c374883e2fca171458ba846d6bc16c52` |
| `UPMS_Migration_Contract_0_42_Gate_B_Sol_Repair_Check_2026-12-18.md` at `c4b9da2` | `ba77046de184d6d0b8b0d0c9a5621d53d9387b108879706e0adedd5f08c20baf` |
| Protocol model, round 11i: `src/upms/gateb_protocol.py` (normative for §B6.3) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| Model tests `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| Round 11 to 11i evidence `UPMS_Gate_B_Round_11_Evidence_2026-12-17.md` | `fe5b40a773a3a492a20e61a6bc6d76b181c1d53d4c1302d5a3582ce1af963e68` |
| Round 11i cross-family check `UPMS_Gate_B_Round_11i_Claude_Check_2026-12-17.md` | `8deb4a2f64e18044bfa5acb6b89313fcec4e6f880d0ff3db676ed151fe96e1db` |
| OD-10 ("Yes, split it"), recorded in `UPMS_Migration_Contract_0_37_Gate_B_Disposition_2026-12-18.md` | `204fdd791119e1e4159abf6237dc8b926877f13240e440699a4ea5a32bc22213` |
| Ratification of 0.28 (OD-3), whose round 9 binding for §B6.3 this decision supersedes | `c16eb4dcb3068302ddf0d37e93b38f7758ab67dc157dc316da60cd7af7a24dfd` |

The other inputs, including the earlier round checks and the host checks, are bound by hash inside 0.42. Before this record was written, the four files above that are byte-compared were rechecked at `c4b9da2`: 0.42, the model, the tests, and the round 11i check.

## What is ratified

The changes marked "(0.42)" in 0.42 are ratified as amendments to the ratified 0.28 basis. They cover:
- the one-document ledger and its lone-rollback classification (§B6.2);
- the write-ahead intents;
- the recorded-proof rule and the one-proof-per-scope rule (§B6.3);
- the recovery-copy inventory (§B3.5);
- §B7.3 and §B7.4, with §B7.4 split by boot first;
- §B4.4 (`restart` is accounting after verified absence) and §B4.7 (boot never closes an earlier-boot mapping);
- §B9.7.

Everything else in 0.28 stands as ratified under OD-3.

**§B3.2 under OD-10.** Two things are ratified here:
- **The six requirements:** placement under the authorizing exclusion; no child holds the locks, the lease or a live key; one exclusion protocol; last use before a protected effect, with protected effects defined once; owner close fails closed, and an interrupted close holds with precedence over retry; path continuity while a child can reach the directory.
- **The design choices §B3.2 lists, and no other mechanism:**
  - the fixed cgroup v2 parent `upms-alloc` with per-attempt-and-boot children;
  - the exact-parent `cgroup.events` observation, refusing on missing or ambiguous;
  - `fchdir` from held pins.

**Model binding.** The round 11i protocol model and its tests are bound above. They replace the round 9 binding of OD-3 as the normative transition system for §B6.3, in the owner-selected profile. With this, the possible serious challenge recorded in 0.42 is resolved by supersession. That challenge was that round 9's first-match lookup is order-dependent when one scope holds conflicting attestations.

**Fail-closed consequence, accepted by the owner.** If a recorded proof cannot be reproduced with the same identity, the attempt holds. Ordinary re-entry after a lawful settled release can then stay blocked until that proof is reproduced. No Gate B path rebinds a proof identity.

## What is not ratified or settled

- **B-0d is open.** It covers the rest of the child-containment and owner-close mechanism: the creation primitive, the lock kind, and the choice between drain, kill and refuse. It will be designed with owner tool revision 8 and the launch code, with fault-injection tests, and will return as its own amendment for cross-family review and owner ratification.
- **Until B-0d is ratified, the B-0d gate refuses every dependent effect.** It applies before the first effect, at every enrolled entry point, including the installed boot entry. The only exceptions are the three §B3.2 lists:
  - never-enrolled teardown under §B7.5 positive proof;
  - restart retirement on verified absence after a real reboot;
  - readiness withdrawal required by §B0.5.
- **Owner tool revision 7.** Its boot close and `test_boot_kill_and_resume_at_every_checkpoint` are legacy under §B4.7.
- **§B9** stays open item by item, as under OD-3.
- **Pending owner decisions:**
  - **OD-5**, the two-record seal reading. Until it is decided, no implementation removes recovery bytes after settled selection, and Gate C publishes no credential on the strength of that reading.
  - **OD-2**, apport and hibernation off during Gate B, and the key-lifetime policy.
- **Operational items.** Turning swap off, setting up the owner tool, and every live qualification item are still to do.
- **Nothing is accepted, qualified or admitted.** No implementation is accepted, no profile is qualified and no deployment is admitted. Increment acceptance, profile admission and Gate C each need their own evidence and owner approval.
- **Changes that need re-ratification.** A model change, a new state dimension, a new transition or a new authority rebinds the model. Each needs cross-family review and the owner's ratification again.
