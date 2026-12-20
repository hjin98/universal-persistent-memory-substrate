# UPMS owner binding · Gate B round A implementation

20 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.5)

## Decision

The product owner answered **"Yes, bind round A"** on 20 December 2026. The question was whether to bind round A's code at `f0361df` to the ratified Gate B package now, rather than together with round B.

This record binds the round A implementation at commit `f0361dfeed08bf725a0460ba958272b8f3ee0f56` as the implementation of the five round A items of the owner ratification `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` (SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`). It is **fixture-only**. It grants no installed permit and lifts no hold in that ratification.

Round A consists of `0faf18c` (implementation, GPT-6.2 Sol) and `f0361df` (test-only repair, GPT-6.2 Sol). The product source at `f0361df` equals `0faf18c`.

## What round A implements

1. The option (a) owner-decision constant is bound to the ratification record's hash. It is accepted only at `scratch:verify`.
2. Exact tests for F-R9-01.
3. The 192 MiB (201,326,592-byte) dump ceiling, enforced at Gate B selection admission. It applies before the crossing member is opened or created.
4. PREPARE reads physical availability on held, ioctl-capable mount-root descriptors for the four allocations and the ledger parent. It checks the project-inherit flag is clear and the geometry equals the bound geometry. It holds when the bound geometry is missing.
5. The installed `provision-b0d` command refuses before any effect.

## Evidence

| Item | Result |
|---|---|
| Claude cross-family review of `0faf18c` | NO-PASS as delivered: F-RA-01 High (11 broken tests in `tests.test_gateb_upgrade`). All five behaviours conform. F-RA-02..07 Low/Info. |
| Claude delta check of `f0361df` | PASS. F-RA-01 closed. Product source unchanged. 10 of 11 fresh mutants killed; the survivor predates the repair. F-RA2-01 Info, F-RA2-02 Low. |
| Codex mutants | 31 of 31 killed, plus the reviewer's R07. |
| Integrating 18-module suite on an export of `f0361df` | 663 tests, OK (4 skipped), exit 0, zero real-host probes. Log SHA-256 `973dfcbbfbf8b27f7b9f14e3ad9dbd2e61a10cbb0db7a6b994194f9c4c860e17`. |

## Bound records

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_A_2026-12-20.md` | `339342c964376a0be15f7ee133966b42aa8edc337b57f65f16eb2034f7912c07` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_A_r2_2026-12-20.md` | `61d55974e4b0087c52f21f7c9175661722c14a4196441b1e0f2c9a6445561308` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Round_A_Claude_Review_2026-12-20.md` | `37a8be4c8a886ffee57825bdcab1b72fc9d7dc8a6f3b03623a1a0bfcfe6fc914` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Round_A_Repair_Claude_Delta_Check_2026-12-20.md` | `ab17dae7170af203babbf9200a16b53fb5f0818cfd3f2c769d56a7c883f4036d` |

## Code bindings (ratification commit `96e6b26` → `f0361df`)

These rows replace the corresponding rows of the ratified package for round A's scope. No ratified rule changes; only bytes.

| Path | Before | Bound now |
|---|---|---|
| `ops-draft/upms-luks.sh` | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` | `7697bcc64fc5e8f5a1030ab58f9bb2d89b4b22cf0cf495356d53f2da7387c4b1` |
| `src/upms/archive.py` | `ebd83c02ab4edf3c6889dd857e3d837fae01278b6cc82e484abcdefff2fe69a8` | `4e9fc45b70dbb16c008d0b86a1575d344b4a1307880618428aa540eb1da98718` |
| `src/upms/gateb_b3_capacity.py` | `bf9ca0e5bfbfdab0258c290f99b4befd44b5452432e6699393eb493abc7651ee` | `71fa923c81be2438b1ab1085d9bc88efd9557201b2d34c05a39ba3e4b9127592` |
| `src/upms/gateb_b3_helper.py` | `758bdf4a83c4f3fa19edf030b9bbf765c73f8d3fd475b6de2c718891e6905400` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` | `591ca6cac46fd946c507d0bea7b818d0d2f0e69626938fcacaf706c91865a902` |
| `src/upms/gateb_host.py` | `df22e205f1cb53ecc8706951755ce431f9f4bc59cae844eb3a3eab2c5e116832` | `95da24d88832775caecc00b1127ae6192bfe5363ea74a1cee5feb02792f34394` |
| `src/upms/gateb_recovery.py` | `88b2b615aa64799496978106149d8f58ab77cab610a7d626761eb866e888d62d` | `42b42b43fcd39f3ae36991d5868c1dbe0c2ea86244fbd167f0142092a9a24e41` |
| `tests/test_gateb_b3_glue.py` | `a1abc66b0cec3c7355e19b0a17b3485e95db63e8cff9a0cb524e1e5156deae1b` | `a02bdb9bf6915d284e2f8b91bf4edb4a6a2fbb16e585e7fc91e5f597a98f720e` |
| `tests/test_gateb_host.py` | `d8d482078100565a99751e5a1c01dcf4462569004622ea33679608c0f8ed448c` | `be69b129e9792bfcd9eee86bece791790f9000974c38ec08bed4841246d76733` |
| `tests/test_gateb_integration.py` | `9347341b3a590ddee7bd8d8d19782abc24aee0c38bbfa739fc247b64d1728fff` | `baa806c6d52500f821e658cb0a90202440c18e5133ca4fe31f43f34c6127a215` |
| `tests/test_gateb_owner.py` | `9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc` | `bc3f7cc29a6e1a47aed3d11e21bf41702fd37070998e76d0cf0bd80b925eb76a` |
| `tests/test_gateb_upgrade.py` | `4cc8e45fa00f8acec5007ade7be6c60e2ea170e50a64bf9dec1bab4ca1613f5f` | `773e7d5d9eb6acbe9837e054a0f42b9be74ea3f1db4c69c7f768c36a7c5413ac` |

The helper's only round A change replaces a literal with the imported `ORDINARY_DUMP_CEILING`. The B-0d caller rows in B-0d r8 §1 are unchanged, so the rebind condition of B-0d r8 §1 holds.

## Conditions carried

- **PREPARE holds everywhere** until a reviewed geometry producer supplies bound mounted geometry. Round B1 (in review) owns that producer. `CurrentGeneration` and `ChainObservation` carry a `mounted_geometry` field that the producer must fill.
- **Instance capacity descriptor (F-RA2-02).** The instance mount-root descriptor is proved against readiness at each sample, not held as a session pin. B-0d r8 line 107 asks for a pin. This record accepts the per-sample proof as equivalent for round A, as both reviews did.
- **Open Low/Info items carried:** F-RA-02 (early-refusal test argument shape; addressed in round B1, not yet passed), F-RA-06 (dump-ceiling refusal detail), F-RA-07 (option (a) hash literal duplicated), F-RA2-01 (post-sample recheck has no distinct witness).
- **Erratum line 228:** round A does the physical reading only. Co-resident demand with untouched reserve, the hard-limit charge on writing trees and project headroom remain for round B2.
- All holds of the ratification stay: installed initializer, verifier restore, READER, the provisional 864 s / 30 s / 32 MiB values, and the installed setup/open route.
- SC-B1-1 (scratch per-writer quota scopes) is open and routed to an R13 successor. It does not affect round A's scope.

## Independence

The code is by GPT-6.2 Sol. The reviews are by Claude agents (cross-family). This record is written by Claude at the owner's instruction; it records the owner's decision and accepts nothing on Claude's own authority.
