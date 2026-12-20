# UPMS Gate B: owner ratification of the 20 December package

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## Decision

The owner was given the decision request `UPMS_Owner_Decision_Request_Gate_B_2026-12-20.md` (SHA-256 `e07c32645239bce6f7a4208d8901f9d29e6f12fa9f36e04756cd345948b639a1`). It listed every open Gate B question with a recommendation. The owner was asked: "Do you accept all the recommendations in the decision request?" The owner answered: **"Yes, as recommended"**.

So every recommendation in that request is now the owner's decision. This record states them and binds the ratified files by hash. Where this record and the request differ, the request's recommendation governs and this record is corrected.

## 1. Design decisions

**D1 · SC-R4-1: option (a).** The comparison (anchor) database, its socket directory and the unpacked archive selection may live on the verification scratch disk. The key-free helper creates and runs them there, under the verifier's locks. The space checks count all three. This record is the owner decision whose hash the installed inventory constant `_OPTION_A_OWNER_DECISION_SHA256` (`src/upms/gateb_recovery.py:140`) is to bind. Setting that constant is a code change for the next implementation round. Until it lands, the three option (a) names stay refused.

**D2 · SC-R5-INIT: initializer route (i′) where the package supplies its own loader and C library, otherwise route (i).** Empty comparison and verifier databases are created by PostgreSQL's setup program. The system shell is pinned by fingerprint. Under (i′) the shell runs on the package's own loader and C library. Under (i) the host loader and C library are also pinned by fingerprint. `locale` is hidden by an empty package search path. The setup program's descendants are contained in the job's group, and each one does not need its own first-access witness. This answers capacity r6 Q7. On this host the package loader and C library are byte-identical to the system ones (B-3 r7 review), so only the shell file comes from the host. Installed anchor and verifier initialization stay held until installed qualification of the chosen route.

## 2. Capacity amendment r6: ratified

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |

**Owner answers.** Yes to Q1 to Q8:
- Q1: stopped-source limits of 1 GiB, 80,000 inodes, 5,000 relations, 98,304 pages and 10,000 payloads.
- Q2: a separate 1 GiB control memory leaf.
- Q3: owner-tool fixed geometry with hard block and inode quotas.
- Q4: reserve at READER, and check the fit before START intent, with SC-8.
- Q5: content checks after read-only startup.
- Q6 = D1, and Q7 = D2.
- Q8: measured, quota-backed WAL limits.

**Errata adopted with it.** These replace capacity r6 §4 lines 228 and 232. The text is the "Capacity r6 errata" block of `workplans/active/findings-r8.md` (SHA-256 `392a56ae0498987b589c18c4fc5cf1e35bfe143bf104f89e09c0dd040549060c`). Capacity r6 §5 line 252 follows D-B0d-2 below: control `memory.oom.group=0`, while the attempt leaf keeps `1`.

**F-B0D9-02.** A later attempt may not start while an earlier attempt's retained original still exists, unless its reconciled use is shown to fit. Today's limit for that is at most 1,843.74 MiB. The drafts already refuse this case.

The code hashes that capacity r6 lists among its inputs describe the code it was written against (B-3 r5 era). They are historical inputs, not bindings of current code.

## 3. B-0d amendment r8 and owner-tool amendment r4: ratified

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md` | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| `workplans/active/UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md` | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |

Both are ratified whole, because the owner answered yes to capacity Q2 and Q3. The owner's choices:
- **D-B0d-1, control memory cap:** both. A root-created leaf (root writes `+memory` after self-migration, with UID 0 ownership readback) and a unit-level `MemoryMax=`.
- **D-B0d-2, control-leaf OOM policy:** `memory.oom.group=0`, with the single-death paths and the host-level both-dead witness.
- **D-B0d-3, quota observation (shared):** option (i), the unprivileged tripwire. Soft limits are zero, and privileged reads happen only at setup and open. If a project view is not discriminating, (ii) the restricted root observer applies instead, as the draft states.
- **D-OT-1, formatter:** yes. 4 KiB blocks, 256-byte inodes, a 16 KiB inode ratio and a 64 MiB journal, with the remaining defaults bound.
- **D-OT-2:** legacy generations that need a feature retrofit or unsupported retagging stay held for separate disposition.
- **D-OT-3:** one pinned parser, shared by the owner tool and the model-facing reader, with parity checks.

**F-B0D9-01, bound here.** The initial live tree takes the bound live-role limits. Its measured use is reconciled within them.

**Hash bindings.** The 35 owner-tool r4 rows all match the tree at `247cf53`, and so do 39 of the 40 B-0d r8 rows. The remaining row, `src/upms/gateb_b3_helper.py`, binds `c1715130…` (the helper at `b5842f8`). The helper has since changed in B-3 r7 and r8. The only change that touches a B-0d caller row adds a key-holder `write_phase("scratch:verify")` call for the stage database (`create_verifier_stage`). That call goes through the existing `write_phase` route, and the B-0d calls in the §1 rows are unchanged. Under the rebind condition stated in B-0d r8 §1, the row is rebound to the current helper:

| File | SHA-256 |
|---|---|
| `src/upms/gateb_b3_helper.py` | `758bdf4a83c4f3fa19edf030b9bbf765c73f8d3fd475b6de2c718891e6905400` |

**What this does not do.** These drafts are text. Ratifying them commissions the code and owner-tool changes they name (the §5 code bindings). Those changes come back for review and for a binding record. The between-attempts route stays held after the seal until separate authority binds. Reuse of a freed exchange ID stays held until the kernel-backed fixture witness passes. No owner-tool command is run by this record.

## 4. B-3 glue r8 and R13 r5: ratified with D1 = (a)

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r8_2026-12-20.md` | `fb6338c2f97c92e9c9497b53f45c6cc049e57ff5ed1fcec2ffd4013c2702a326` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r8_2026-12-20.md` | `79b83798b6e0a05f6167587d546f788de6097986026c5129b43d87776b99cbb0` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r5_2026-12-20.md` | `03a9a8ab608f5a32ddf814e6ebbef0a75fae0c6cf429f77f79820a46e0899c22` |

The staging manifest's code and test bindings are ratified with it: commit `4889425`, 54 rows. I checked them against the tree at `247cf53`. All match except two log-index rows. Those name files under `R/.dev/logs/s16cb3k/final/`, outside the repository, and they match their hashes there.

**Conditions:**
- D2's installed initializer path stays held until installed qualification.
- The full verifier restore stays held. No verified-image path exists until per-operation restore boundaries through COMMIT and its sync, the residual-WAL ledger, and the fuller inventory check (ACLs, comments, template contents, `postgresql.auto.conf`) are bound.
- These sizes are provisional: the 864-second anchor stream window, the 30-second stage deadline and the 32 MiB template ceiling.
- Enforcing the dump-size ceiling at intake is a condition for lifting the D2 hold or opening READER.
- F-R9-01 (Low) is carried: two error labels need exact-reason tests.
- Installed READER stays held.

## Evidence considered

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R5_Claude_Delta_Check_2026-12-20.md` | `90ae3a473ebd7a21aaf7c9942bbd499eb53ced39f6c5361ede48fcf8545fc214` |
| `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R6_Claude_Mechanical_Recheck_2026-12-20.md` | `871d08d26362d8bc1a16dd20124abbaab9485c4e7110d1646bd56d64a98177d0` |
| `workplans/active/UPMS_Gate_B_B0d_R8_and_Owner_Tool_R4_Claude_Mechanical_Recheck_2026-12-20.md` | `8fec6c80e3e712508c806e74990d93e6513a54086ccd820ab5a573d2c07aeb82` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R7_and_R13_Sidecar_R4_Claude_Review_2026-12-20.md` | `4c8faa1726143b004d29808e070cddd3c5529d538db0c47ead8db3e082af3e59` |
| `workplans/active/UPMS_Gate_B_B3_Glue_R8_and_R13_Sidecar_R5_Claude_Delta_Review_2026-12-20.md` | `1d065cc07c670034fd7bda8d2f7bfa9199c7b3390288c1bc3418b6de6eb8d8a1` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r8_2026-12-20.md` | `692d5e588514b6cb6ba47443c15835f2d55eb6818c3ec3312552a63add4524e2` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (governing contract, unchanged) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

**Authorship and review.** GPT-6.2 Sol (Codex) wrote every ratified draft except capacity r1, which Claude wrote and which Sol reviewed. Claude reviewed every Codex revision, so all reviews were cross-family. The final verdicts:
- capacity r6: PASS on mechanical recheck;
- B-0d r8 and owner-tool r4: PASS, with two Low findings, both disposed above;
- B-3 r8 and R13 r5: PASS, with one Low finding, carried.

The 15-module fixture suite on `4889425` ran 553 tests: OK, 4 skipped, and zero real-host probes.

## Carried unchanged

- the conditions of the B-0d r2 and r4 ratification records;
- OD-5, SC-5's OD-7 scope question before L6b, the 0.42 §B3.5 reason-label erratum and SC-8 at Gate C;
- every live fault and reboot authorization;
- OD-2: the `nohibernate` reboot and its addendum record are still pending before L0.

## Effect

The four packages above are accepted-current Gate B authority within their stated scope. Their code still runs only in isolated fixtures. This record grants no installed permit, no live use and no owner-tool run. The next implementation round sets the option (a) constant to this record's hash. It also implements the commissioned B-0d r8 and owner-tool r4 code bindings and the capacity r6 checks. Each comes back for cross-family review and its own binding record.
