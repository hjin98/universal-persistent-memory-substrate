# UPMS owner binding · Gate B round B1-E implementation

21 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.5)

## Decision

The product owner answered **"Yes, bind B1-E"** on 21 December 2026. The question put to them was: bind round B1-E at `a25a228` for test fixtures only.

This record binds commit `a25a22883150fdb4159d193c280efab66fc86f4b` (code by GPT-6.2 Sol) as the repair of the E19 transfer entry that the round B1 binding left open (`workplans/active/UPMS_Owner_Binding_Gate_B_Round_B1_2026-12-21.md`, SHA-256 `d9493eaabda4b696b46d509f0e964769d403ffe7610fbce79d74dd7bba6f96fb`). It is **fixture-only**. It grants no installed permit and lifts no hold.

The binding is of the bytes at `a25a228`. Later commits on the branch changed four of these files (`archive_ops.py`, `restore_command.py`, `test_archive_ops.py`, `test_gateb_routing.py`) in R13 round A0. That round is **not** bound here.

## What it implements

1. **E19 classifies the production instance.** The backup worker's parent and its child each admit the instance data directory, the PostgreSQL directory derived from it, and the configuration directory, before their first effect. The child does not rely on the parent's verdict, and it refuses if its own reading of the data directory differs from the parent's.
2. **Lock order.** The restore reader's lock file is created after admission, not before.
3. **E19 witnesses use production operands**, with the live role as the data directory, a real `live/pg` and `OWNER_DIR/backup` off every allocation.
4. **Witnesses for F-RB1R5-02 to -04**: the data-directory operand, the pin-consistency check and the four path-only sites.

## Findings closed

- F-RB1R5-01 to -05 of the round B1 binding. The E19 rows are no longer "operand substituted".
- The E19 part of F-LAY5-05 (layout r5 ratification, SHA-256 `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8`). The staged-credential and archive-inventory witnesses of layout r5 §10.4 stay with the layout rounds.

## Evidence

| Item | Result |
|---|---|
| Claude cross-family review of `a25a228` | PASS with repairs for a fixture-only binding. No product change required. Nineteen mutants: 14 killed. The five survivors are recorded as information (F-RB1E-03, -04). |
| Snapshot suite on an export of `a25a228`, 23 modules | 892 tests, OK (6 skipped), exit 0, zero real-host probes, no leftover test clusters. Log SHA-256 `26f74d39383e29739fbe312b3dfe31408313db212b2f543de4e766fa7c4b08a7`. |

The log does not name the skipped tests. Four match the count of the round B1 run. The other two appear to be the tokenizer cases of `test_restore_assembly`, which Codex ran separately with the pinned tokenizer (2 of 2 passed).

## Bound records

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_B1E_2026-12-21.md` | `84cdc699468f539b1fdfedff4c65e43444c5b66f166ebd7fc019c68c91517024` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1E_Claude_Review_2026-12-21.md` | `d12a5f10539d6bab9ed5f0e96f5e5629616b5457bfc46c8c6153e6c37ca1691a` |

The report calls `40f2f82e…` the end-state README. That is the README at the base. The README at `a25a228` hashes to `ad3f8c1c1788c425427441b60a6c1abbeb3fb4be746f1355521cb6493064f940` (F-RB1E-05). The README is not a code binding.

## Code bindings (round B1 binding `2bc377a` → `a25a228`)

These rows replace the corresponding rows of the round B1 binding or, for files it did not list, of the earlier records it builds on. No ratified rule changes; only bytes.

| Path | Before | Bound now |
|---|---|---|
| `src/upms/archive_ops.py` | `52f0958b339234057f513035d2f3701f911a6e967ad70561e5e21d840a70c502` | `7c8e83676a2f9e33f9d4965ad486b1d7b2d2c70da3a730c613052e07f6e889c2` |
| `src/upms/backup_worker.py` | `fb00988d9025d7ecc6d72528276d79412aa1bc3fd4a0fe52a0bfafa429b373f9` | `3e0c58cf121519e878d33df7c0debe4c1fd510e948b5c399ee67459679ef5e6a` |
| `src/upms/restore_command.py` | `55cc2e000f6e8afd22e471afc6f1d352e3aeaaf8bfbdad2aa25fb3e8541b7dbd` | `6bbbcd2a70aa1178b1a54600fcf558a3622e93b93fce40d9f32ab471b208a12f` |
| `tests/test_archive_ops.py` | `114e3ffe78f727a13716bd6b5b1e9be94f7534bb295d0726d7212f0f504e8f64` | `e696be0ba5fc4fc0f74b81bb636fd672df28a2ad561057fbeff4e8847e298f16` |
| `tests/test_gateb_integration.py` | `b3b718d591e781c51607f652c1800c99cb91b7b859c9a6b721159250b79b2bfb` | `e205808e5decf0387ed4122e99719dc4194546e2301d075d7afdb6de299efa23` |
| `tests/test_gateb_routing.py` | `8665f0d47376b11b8a1c68652f2dfce873f72fcb07d2dd92781e866b421e5fc9` | `ccbf859246c629964a07c0cb0efdd68195326166b8e8fb2ef1cdc53a43015543` |
| `tests/test_restore_assembly.py` | `e2251b5cc412c2c32913b49ba5fa193de081c99082ba11646565b662a7e2c328` | `5452a1432b53422d6c8b0d66cff952de995bed6338e63c3bfd325d053bf89c60` |

## Conditions carried

- **F-RB1E-01 (Low, known limit).** On an enrolled host, E19 refuses a fresh data directory whose PostgreSQL directory does not exist yet, even off every allocation. A restore into such a directory that needs the transfer worker therefore refuses. This is lawful under layout r5 §4.6 and fails closed. Round A0 adds a witness; it is not bound here. A later D4 round may classify a wholly prospective directory by its existing ancestor if the owner wants such restores to run.
- **F-RB1E-02 (Low).** Three mutants in `tests/review_mutants.py` lost their anchors at `a25a228`. Round A0 repairs them. Until it is bound, those three discriminations are not part of the bound evidence.
- **F-RB1E-06 (information).** A queued restore reader holds the shared lifecycle acquisition while it waits, so an owner's exclusive acquisition may be busy or wait longer. There is no deadlock.
- The other conditions carried by the round B1 binding stay: SC-B1-1 (implementation pending), SC-RB1R34-1 (layout r5 pending), PREPARE, round B2, and the items carried from round A.
- All holds of the ratified package, the R13 r12 ratification and the layout r5 ratification stay, including installed `setup` and `open`, and installed restore.

## Independence

The code is by GPT-6.2 Sol. The review is by a Claude agent (cross-family). This record is written by Claude at the owner's instruction. It records the owner's decision and accepts nothing on Claude's own authority.
