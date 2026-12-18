# UPMS Gate B B-2 implementation report, revision 2

SSDP 7.2.1. Isolated fixture evidence against HEAD `9d7729f`, candidate 14 and the Claude B-2 review. Claude retains integration and cross-family review. R is the repository root for source references and the machine or fixture root for installed paths.

## Repair dispositions

| Item | Disposition and evidence |
|---|---|
| MJ-1 / T-5 | R13 r6 fixes the two nonce basenames and the exact non-copy list for each allocation. Projection names come from the B-1 adapter fixture, stage names from fixture PostgreSQL 16 initialization and the existing stopped-system `postmaster.opts` reader, and `lost+found` from the owner tool’s ext4 format. `test_W44a_populated_root_exact_non_copy_entries_and_unknown_hold` checks each listed inventory exclusion and wrong-root/lookalike controls. `test_W44a_actual_registration_and_projection_files_leave_inventory_absent` uses real nonce/ledger/projection I/O under supplied attempt history. |
| MN-1 | Validate the fixed nonce names against both reserved grammars. Remove caller-chosen destination basenames entirely and validate supplied prospective obligations against the enrolled role, ordinal, grammar and generation. |
| MN-2 | Require observed stage and custody inodes to match held pins, in addition to each scratch check. Missing and crossed observations hold. |
| MN-3 | Ten valid scratch mutants killed, including all nine review survivors. C18's removed caller-name API is represented by bypassing the successor obligation-name validation. See below. |
| MN-4 | W17c is weak (plan-time omission proxies, no withdrawal after lawful plan). W46b's uncertain publication cut is weak (only a missing durability descriptor). W47c is weak (producer generation refusal, with no REMOVE_PATHS classifier check). W19c is weak (locator and enrollment controls, device-change half unexercised). Other original evidence limits carry forward. |
| MN-5 | Read the bytes from the planned after-directory. Compare with the latest role intent under the same acquisition and writer lease before any physical effect. The intent digest still binds the receipt. |
| SC-1 | Review rebuttal. Candidate 14 B-2 row erratum: “A sync or write failure that leaves a recognized partial temporary holds (cleanup gated). A failure that leaves the complete temporary loses only the receipt and is re-synced under 11i.” Successor R4 / §B6.2 qualification: same-boot re-sync on a fresh descriptor after EIO does not by itself establish durability. Later power loss can lead to a registered nonce hold and L6b recovery. |
| SC-2 | Review rebuttal. R14 and D4 r3 allocate prepared-route enrolled W14/W16/W18 to M. Supplied histories remain classifier credit here. |
| SC-3 | Repaired by R13 r6 and producer contracts r3. INVENTORY’s prepared digest and generation tuple plus the owner line derive all role-scoped names. Discovery recognizes them even without supplied obligations. B-5b owns the actual writers and M owns the composed pre-reader witness. No record field or model round was needed. |

An empty ext4 `lost+found` is excluded only if the producer can verify it. On an owner-formatted scratch root, `make_mapping` chowns the mount root and leaves ext4's inner directory ownership unchanged. If the supervisor cannot inspect that directory, the composed path holds. Resolve the positive observation at the owner/producer boundary before claiming the real composed W44a positive. The fixture tests supply readable empty directories.

## Mutant results

| Scratch variant | Discriminating assertion |
|---|---|
| C03 | Descriptor session changes after adapter validation, publisher refuses before write. |
| C04 | Writer lease lost before write, no temporary appears and retry completes. |
| C05 | Shared endpoint lock refuses. |
| C06 | A leading-zero ordinal holds and canonical rename allows rediscovery. |
| C18 equivalent | A supplied obligation cannot introduce another grammar, role or reserved basename. |
| C19 | A scratch inode crossed to a different observation holds. |
| C20 | A foreign final remains outside the alias proof even with an exact hard link. |
| C21 | Equal bytes on a replaced temporary inode require another sync before rename. |
| C22 | Replacing the path during read holds before resume. |
| C23 | Released endpoint locks hold even with live lifecycle and pins. Reacquisition restores observation. |

`nice -n 19 python -m tests` with `tests.test_gateb_nonce tests.test_gateb_recovery tests.test_gateb_b2_classifiers tests.test_gateb_adapter tests.test_gateb_ledger tests.test_gateb_classifiers` returned **118 passed**. The 10 one-guard variants ran on disposable source copies. All failed assertions in the targeted tests. The control selection passed. No model suite was run.

## SHA-256

| Path relative to R | SHA-256 |
|---|---|
| `src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |
| `src/upms/gateb_recovery.py` | `8d02bb6469fbe2c9c599e52267079d80d9cdd9059c1eb00c500f7406f73b13d5` |
| `tests/test_gateb_nonce.py` | `0ef2a7cc18456e6b9b5761a15c56afa1d69b025e6bb0911d2a616a76b64afc58` |
| `tests/test_gateb_recovery.py` | `e3d4eb2abda31b1f977caf8d8558c9d9949babf2e83cd3f165271c810e11efe7` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r6_2026-12-18.md` | `0ded9d56ca201496ffd905a4f3bcaede6dfb5d1f7eb8818f69e76b539739e933` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r3_2026-12-18.md` | `bc336abbe9476270a8791cf525078041d8cb339a466ab67a1077a161b35cfc1c` |
| `workplans/active/UPMS_Gate_B_B2_Claude_Review_2026-12-18.md` | `d38a0152e45667572f96971f3e983eae74128acbbfc1ab221ca0b14fbd90fd10` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md` | `0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4` |
