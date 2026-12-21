# UPMS owner binding · Gate B round B1 implementation

21 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.5)

## Decision

The product owner answered **"Yes to both"** on 21 December 2026. The question put to them was: ratify layout r5, and bind round B1 for test fixtures only. This record covers the second half. The layout ratification is recorded separately (`UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md`).

This record binds the round B1 implementation at commit `2bc377a49efae95e3778e0bbfd7a648b67aa4af2` as the implementation of the round B1 items of the owner ratification `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md` (SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`). It is **fixture-only**. It grants no installed permit and lifts no hold in that ratification or any later one.

Round B1 consists of five code commits by GPT-6.2 Sol: `7223cac` (implementation), `66012cd` (repair), `5020009` (guard negatives and the held symlink refusal), `b466edb` (fixture aliases) and `2bc377a` (classification by the resolved configured PGDATA). The binding is of the whole lineage at `2bc377a`. **`5020009` must never be bound alone:** its fixture aliases masked a product gap that `b466edb` exposed and `2bc377a` closed.

## What round B1 implements

1. **Formatter and geometry record.** `gateb_storage` owns the exact formatter arguments, including the `64bit` feature, and the canonical `generation-storage-v1.json` geometry record. The owner checks mapper geometry before formatting and the ext4 features and superblock after it. The model reader binds the record into `CurrentGeneration` and `ChainObservation`. This is the geometry producer that the round A binding named.
2. **Project quota program.** `gateb_project_quota.py` implements `upms-project-quota`: descriptor-bound tagging and limits for the instance live and custody roots and the fresh stage, verification of adopted roots without mutation, and a refusal (`held:`) for symbolic links among quota-scope descendants. Scratch writer roots stay held, with no scratch project rows.
3. **Pre-write order.** Pure setup and open policy and formatter preflight run before the lifecycle acquisition. A fresh refusal leaves no durable record. An exposed prefix keeps the incident route, including after a reboot for an earlier boot's scratch generations (F-RB1-01, repaired at `66012cd`).
4. **Shared policy parser.** The owner and the host reader load the same `gateb_policy.py` predicates.
5. **Crash and reboot accounting**, with fault witnesses for the fresh, locked and exposed cases.
6. **Entry classification.** Path-only guarded entries classify the resolved configured PGDATA, `config.pg_data_path(data_dir)`, next to the data directory itself. The six rows E21a, E21b, E22a–c and E33 refuse before their first effect with production operands. The decorators in `backup.py`, `deletion.py`, `keys.py` and `purge.py` pass `data_dir=`.
7. **F-RA-02** (carried from round A) is closed: the early-dispatch witness runs the embedded dispatch.

## Evidence

| Item | Result |
|---|---|
| Claude cross-family review of `7223cac` | NO-PASS: F-RB1-01 High (post-reboot incident route lost), F-RB1-03 (24 of 29 guard mutants survived). F-RA-02 closed. |
| Claude delta check of `66012cd` | PASS with repairs. F-RB1-01 closed. F-RB1R2-01 Medium (11 surviving guard edits), -02 Low, -03/-04 Info. SC-B1-1 excluded. |
| Claude delta check of `5020009` and `b466edb` | NO-PASS for binding: F-RB1R34-01 High (six path-only rows were fed the live path by hand, masking the product gap). Conditional Serious Challenge SC-RB1R34-1 raised. |
| Claude delta check of `2bc377a` | PASS with repairs for a fixture-only binding. F-RB1R34-01 closed; ten fail-closed probes. F-RB1R5-01 Medium, -02 to -05 Low, -06 Info. SC-RB1R34-1 narrowed to D3. |
| Codex results at `2bc377a` | Integration 33, enablement 13, routing 37, storage 48, owner 72 and 236 service-module tests OK; 7 of 7 mutants killed. |
| Integrating 18-module suite on an export of `2bc377a` | 780 tests, OK (4 skipped), exit 0, zero real-host probes, no leftover test clusters. Log SHA-256 `8adea57fbe5ed61a1667cf41fd0199927b16d8a8eff75a75a894c88b5ca7b05c`. |

## Bound records

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_2026-12-20.md` | `9d15b06a9709b4471b95a2f9c34e668af06c5905c472d084bdbf63b8c00213d3` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_r2_2026-12-20.md` | `1c064b4f0e11d4de767f878b6070440c83753672b3589811b0c443b39c382b65` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_r3_2026-12-20.md` | `d3585d7846f384593e3d8b0500e9b20c976f5a040325366217c54f68a54ac375` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_r4_2026-12-20.md` | `b464c6f7d9167f6500008d0787b1307ac5c5ef27d8fefe8a427dc76d0f391f61` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Implementation_Report_B1_r5_2026-12-20.md` | `f7a53e7a1b3319e73f45c4736ae35238c555b146146c0f4a95758fbd0b801588` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_Claude_Review_2026-12-20.md` | `6f779bcb27b801e1a9635ef2d92dd435ca64655784095e516bfab0f7c194d630` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_Repair_Claude_Delta_Check_2026-12-20.md` | `cdead9d92df2cba79242eac7813ea0ecf1cc13f2ab90c25eab06020026f72c50` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_r3_r4_Claude_Delta_Check_2026-12-20.md` | `f72abea96cdd753036b1e800c3e2e2467e424ad9f06c6fa6d379176b2b3a5a3a` |
| `workplans/active/UPMS_Gate_B_Ratified_Package_Round_B1_r5_Claude_Delta_Check_2026-12-20.md` | `40113b099ccfd68cc8cf7f47be9e421cbfb5dcbdaa6585e196f8043e59919be3` |

The r5 report's README hash is stale (F-RB1R5-05). The committed `workplans/README.md` at `2bc377a` hashes to `c415ee3486eaedbb1ce564be22ea549964022f7309bb3cb628b24e26d64baed2`. The README is not a code binding.

## Code bindings (round A binding `f0361df` → `2bc377a`)

These rows replace the corresponding rows bound by the round A binding (`UPMS_Owner_Binding_Gate_B_Round_A_2026-12-20.md`, SHA-256 `77b5c7e794d0eb8984f0b55c6c9c974bb99d8edcdf888c82c7290e94744c0fa8`) or, for files round A did not touch, by the ratified package. No ratified rule changes; only bytes. "(new)" marks a file added in round B1.

| Path | Before | Bound now |
|---|---|---|
| `ops-draft/upms-luks.sh` | `7697bcc64fc5e8f5a1030ab58f9bb2d89b4b22cf0cf495356d53f2da7387c4b1` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |
| `src/upms/backup.py` | `732b72bd27c83e324a8eaef3d5c3319e7dfdb077ff2630d3e0db3621b4e95831` | `006ac51a39e2df3feceb342070998c7ab5c80fcfc95862d34ac4a6aa4473b1a4` |
| `src/upms/config.py` | `cb45d15e721c1c8f8c79b4c7b0706fadb1353567b305827df6800cdcbc467fb0` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| `src/upms/deletion.py` | `a244bc554c65ad7901ac2db2af666fd3c9fa2e3fd96c31fae66d78e6e5033c03` | `ea268b98bd187964921a8e93fac589d4c2e5baddb79a7b51407292363955fcbb` |
| `src/upms/gateb_entry.py` | `591ca6cac46fd946c507d0bea7b818d0d2f0e69626938fcacaf706c91865a902` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| `src/upms/gateb_host.py` | `95da24d88832775caecc00b1127ae6192bfe5363ea74a1cee5feb02792f34394` | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` |
| `src/upms/gateb_policy.py` | (new) | `421375281302b221d0980125a5d3af46b9255259f3a55589d61cdd75e1327706` |
| `src/upms/gateb_project_quota.py` | (new) | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` |
| `src/upms/gateb_storage.py` | (new) | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` |
| `src/upms/keys.py` | `086289ea372c4a6aadafeb03785ee1596047030213eed7dbcb67f50451842a62` | `c340865561b4c6d6fdbdcc075643da89fbf64960e775cd3913cc2a91ebb8f87e` |
| `src/upms/purge.py` | `e7e5fe892a38aeea81e1c409634a2f155fc38cf808a7056cf70088b96821da13` | `fcfa6d3003d1cc52c55b5642cf2558156ea89a9a089915a1c0503432c43a8ae7` |
| `tests/gateb_quota_stub.py` | (new) | `cdf4d7ecee452f35089ead5e7b1b3e9f1ded30cae7264838b836063b7b2db56c` |
| `tests/test_gateb_enablement.py` | `b948b72a0a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48` | `1986d504c1aa2dd9937527dc8d065d40ed70b6aba9da78fa073f2f7e318efa9d` |
| `tests/test_gateb_integration.py` | `baa806c6d52500f821e658cb0a90202440c18e5133ca4fe31f43f34c6127a215` | `b3b718d591e781c51607f652c1800c99cb91b7b859c9a6b721159250b79b2bfb` |
| `tests/test_gateb_l0_kit.py` | `da536d4847ebd4e2113edc15067e0d3a5de107c60fda1f140d8fefa045b1f0b5` | `790a3b8ad9d97a923457efe49c4e4ae823b2d73dc7eb534256f3674db5e6d592` |
| `tests/test_gateb_owner.py` | `bc3f7cc29a6e1a47aed3d11e21bf41702fd37070998e76d0cf0bd80b925eb76a` | `d4e40d8682d8c511ff95549705e8d12095ef5ef342d578f101a7a53423341266` |
| `tests/test_gateb_routing.py` | `a553dd03e4a2e7b5b6ea0ab4b051221cea8d5577a949e7ced380ffddbb9cb58c` | `8665f0d47376b11b8a1c68652f2dfce873f72fcb07d2dd92781e866b421e5fc9` |
| `tests/test_gateb_storage.py` | (new) | `945b785358eaddfe95a02800d285eb4799c14e237cfb9debb1897329dd741a7d` |

## Conditions carried

- **F-RB1R5-01 (Medium, open).** The E19 transfer rows in `tests/test_gateb_integration.py` (the E19 transfer row and the `backup_worker.main --config` row) and the routing W12 "E19 transfer parent" row are marked **operand substituted**. They pass a live path by hand, while production derives `OWNER_DIR/backup/rclone.conf`. They are not evidence for that entry's own gate. With the production operand, `backup_worker.start` reaches its first effect; the outer guards (E17 archive run, admitted restore work) still refuse. The product repair is owed together with layout F-LAY5-05.
- **F-RB1R5-02 to -05 (Low)** go to the next `gateb_entry` round: the data-directory operand witness (the P4 case, direct and aliased), the pin-consistency witness, witnesses for the four sites (`keys.complete_destructions`, `keys.destroy_retired`, `backup.Writer._remove_claimed`, `backup.Writer.run`), and the stale README hash noted above. F-RB1R5-06 is information only.
- **SC-B1-1.** Answered at the normative level by the ratified R13 scratch scope amendment r12. Its implementation is pending. Scratch quota rows stay empty and scratch writers stay held.
- **SC-RB1R34-1.** The D4 part is answered by `2bc377a`. The D3 part is answered by the layout r5 ratification of the same date. Layout r5 is not yet implemented; its D4 obligations (F-LAY5-03 to -05, F-LAYOUT-02) are a later round.
- **PREPARE.** Round B1 supplies the geometry producer that the round A binding was waiting for, in fixtures only. The mke2fs and mapping commands, device and mount observations, ext4 counters and quota ioctls are simulated. Installed PREPARE stays held until the installed formatter, its dependency pins and the kernel-backed geometry and quota are qualified.
- **Round B2** owns the control cgroup leaf and unit `MemoryMax=`, the quota tripwire, the Q1 stopped-source counters, the rest of erratum line 228, F-RA-06 and F-RA-07.
- **Carried from round A:** F-RA2-01, and the per-sample proof for the instance capacity descriptor (F-RA2-02).
- All holds of the ratified package, the R13 r12 ratification and the layout r5 ratification stay, including installed `setup` and `open`, the installed initializer, verifier restore, READER, and the provisional 864 s / 30 s / 32 MiB values.

## Independence

The code is by GPT-6.2 Sol. The reviews are by Claude agents (cross-family). This record is written by Claude at the owner's instruction; it records the owner's decision and accepts nothing on Claude's own authority.
