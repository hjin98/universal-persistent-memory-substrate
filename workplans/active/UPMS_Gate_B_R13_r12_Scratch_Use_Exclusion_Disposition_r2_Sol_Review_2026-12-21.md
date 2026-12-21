# UPMS Gate B R13 r12 · Scratch use exclusion disposition r2 · Sol review

21 December 2026 · SSDP 7.2.1 · Codex cross-family disposition review

## SERIOUS CHALLENGE SC-R13A-1 remains open

**Verdict: NO-PASS.** R-1 correctly conditions the legacy owner's exclusion on complementary service admission. R-1a and the A0-to-A handoff omit two situations in which O still fails to exclude a legacy entrant. Both affect the normative exclusion in r12 §6.1 and I-1, and the premises used by R-2, R-3 and r12 §§7.2 and 8. The owner of that exclusion must resolve the handoff and no-lifecycle cases before part A can rely on it.

### F-R13AD2-01 · High · A candidate binding is insufficient evidence about live entry paths

Start with the r1 review's pre-seal, unenrolled fixture, with the scratch slot empty and a daemon using the predecessor entry code. Pause that process just after it closes its startup stack and before it attempts either endpoint acquisition. Only its configured pathname refers to scratch at this cut. It has no S and need have no descriptor, cwd, root, executable or file mapping on scratch. A0 can now pass U0 on fresh processes and be included in the candidate used for part A. The paused process retains its earlier execution state. [Predecessor startup](../../src/upms/daemon.py#L2628) · [Census operands](../../src/upms/gateb_b3_glue.py#L390)

The new owner can obtain O. An empty work parent and a stable census at this point can both pass, including on an adopted generation or before the enrollment checker. The paused daemon can subsequently create the endpoint parent and lock inode on scratch without S. It has reached a normal UPMS entry, and the configured pathname has stayed fixed. On a fresh generation the same process can survive formatting and mount, with the prior gap still available between the final scope check and marker publication. The owner's lifecycle recheck observes the same live O and cannot establish that the service effect was excluded. This is the r1 ordering failure across a live handoff, with the ordinary single-mount topology. [Legacy first effect](../../src/upms/gateb_lock.py#L115) · [Owner lock](../../ops-draft/upms-luks.sh#L396) · [Publication order](UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md#62-replay-predicate-and-readiness-prefixes)

Fresh A0 fixtures can establish exclusion for the processes they launch. Section 5's fixture-only binding limit does not itself require all relevant fixture processes to start under A0 or account for processes paused across the handoff. An independent ref or hash check establishes the new source identity. The handoff must also establish which code can still reach the next service effect.

### F-R13AD2-02 · High · The no-lifecycle path check can go stale on the same candidate

Consider a never-enrolled host before its first owner acquisition. The filesystem containing the fixed scratch slots has an alternate, shared mount view. An endpoint parent below that alternate view is outside the canonical slot names by both the given and symlink-resolved paths. With no scratch filesystem mounted yet, its deepest existing ancestor is on an ordinary device. This is a negative observation for every predicate in E-1, and R-1a.4 gives this entry no S. Reading and pinning the existing ancestor leaves the later endpoint acquisition using the configured pathname. [Existing pin helper](../../src/upms/gateb_entry.py#L217) · [No-lifecycle route](../../src/upms/gateb_entry.py#L723) · [Endpoint acquisition](../../src/upms/daemon.py#L2489)

The first owner creates and takes O after that observation, then mounts scratch under the fixed slot. Linux propagates a mount below a shared parent to the corresponding location under its peer. Once the mount root becomes writable by the service account, the daemon's next pathname-based creation can affect the new scratch device while O is still held. Neither process had to change a configuration path. The owner's `mount_state` rejects a second view of the allocation once it observes the new rows. That observation follows `make_mapping`, which already makes the mounted root writable. It cannot supply exclusion during S1 or undo an intervening file creation. This is a source-derived schedule using the kernel's propagation rule. It has no kernel or mount execution credit from this review. [Owner mount and ownership change](../../ops-draft/upms-luks.sh#L1348) · [Subsequent mapping observation](../../ops-draft/upms-luks.sh#L1812) · [Linux shared-subtree semantics](https://docs.kernel.org/filesystems/sharedsubtree.html)

E-1 observes devices that are mounted now. It supplies no proof that a pathname admitted without S stays outside an owner mount through its first effect. Treating a known prospective alias as scratch can address that alias. The no-lifecycle limb still needs a positive stability condition or exclusion against the first owner transition. This requires a change to R-1a.4 and the condition under which R-1 and R-3 can be used.

### Text I would accept

> Before the seal, exclusive O supplies scratch use exclusion only when every service entrant that can still make a scratch effect is governed by R-1a or has positively drained. Before the first owner operation that relies on this exclusion, prove a fresh fixture launch boundary or a quiescent handoff that accounts for in-flight entrants, including one with a pathname and no current scratch reference. Keep the handoff effective through the protected operation. A source binding and a last-use census do not discharge that prerequisite.
>
> With no lifecycle inode, admit without S only when every actual or prospective target is proved disjoint from scratch through the applicable effect, including the first owner mount and any path aliases it can expose. If that relation is unproved, hold before any effect. An owner may otherwise rely on legacy O only after a handoff that excludes in-flight no-S entrants. Fresh provisioning may omit the census only after this prerequisite is proved. Preserve the separate last-use obligations, replay and adoption decisions, and the installed holds.

Add a handoff witness that distinguishes a paused entrant with no current scratch references from the existing U3 orphan with a current reference. Add a no-lifecycle control with a stable unmanaged path and a one-condition negative in which an owner mount would change the target's allocation. Fixture-supplied mount facts earn routing credit. Actual mount behavior belongs to kernel qualification.

## Other findings and clause checks

- **F-R13AD2-03 · Medium · E-1 can newly refuse a positively off-scratch startup.** Take a passing unenrolled daemon whose owner credentials are in an ordinary directory. On a host without scratch mounted, change only the configured `owner_dir` spelling to a symlink below an unmounted scratch slot that already resolves to that same ordinary directory. Config accepts the normalized spelling, the daemon's configured owner credential operations follow the directory path, and the endpoint and data placements are unchanged. E-1's unconditional given-path rule refuses this control even when the actual credential operands are proved off scratch. r12 I-1 uses the resolved path or device and preserves off-scratch admission. Distinguish a proved outward alias from a prospective name that would be covered by a scratch mount or an unresolved possible scratch path. If an absolute lexical reservation is intended even for stable outward aliases on legacy hosts, it needs an explicit compatibility decision. [Configuration](../../src/upms/config.py#L151) · [Credential paths](../../src/upms/credentials.py#L53) · [Targets](../../src/upms/gateb_entry.py#L306) · [I-1](UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md#64-invariants)
- **F-R13AD2-04 · Medium · E-3 needs actual operands as well as an ordering audit.** The normal upgrade and abandon callers enter `_gate_b_upgrade` before the two legacy lease calls. `admit_direct` puts `route` before its endpoint acquisitions, and init puts it before `_initialize`. The archive restore retry's blocking lease occurs within the outer restore route. The CLI restore parent classifies before spawn and the child classifies before its work root. Bare `restore_lease`, `runtime_lock` and `runtime_acquisition` have no admission of their own, so the call sites supply the boundary. Worker construction is lazy before admission. The E19 subject calculation is read-only and its lock and child effects follow admission. The pre-enrollment ledger read from `route` is read-only. The writer's serialization and document publication are separate effects that require the external ledger's actual device and parent to be checked under the governing acquisition. The lexical external-ledger check alone cannot establish that an alternate mount is off scratch. [Upgrade](../../src/upms/upgrade.py#L466) · [Init](../../src/upms/cli.py#L64) · [Restore](../../src/upms/restore_command.py#L871) · [Worker](../../src/upms/worker.py#L487) · [E19](../../src/upms/backup_worker.py#L129) · [Ledger](../../src/upms/gateb_ledger.py#L246)
- **F-R13AD2-05 · Medium · Restore exposes additional writers after the outer route.** The startup test-job sweep derives a sibling of `cfg.data_dir` and can create its job lock before `_remove_stage` reaches a nested route. The archive and physical restore branches also choose a temporary socket directory outside the configured operand list. `refresh_continuity` creates its temporary tree before the E19 transfer route. A fixed off-scratch `cfg.data_dir` does not classify a sibling on an alternate mount, and a passing outer admission supplies no target classification for the implicit temp parent. Cover the actual first creation and the pre-effect selection of its parent. The audited shipped upgrade, init, restore, worker, transfer and ledger paths disclosed no further explicit creation before their first outer route. [Sweep](../../src/upms/restore_command.py#L804) · [Archive socket](../../src/upms/restore_command.py#L743) · [Physical socket](../../src/upms/physical_restore.py#L286) · [Marker intake](../../src/upms/restore_command.py#L272)
- **E-2 and W12.** The two daemon startup endpoint flocks are nonblocking and use cutover before lease. The existing owner dispatch adds no endpoint wait. That order introduces no lock cycle with a contended endpoint flock. Nonblocking flock gives no bound on parent creation, pathname opens or storage stalls during the added S interval. A liveness witness should exercise failure on the second endpoint with the first acquired and show that O can enter on unwind. Keep the existing legacy idle, dispatch, cutover and lease assertions and all enrolled W12 first-effect, projection and binding oracles. Only the old expected O entry between classification and the second endpoint acquisition changes. [Acquisitions](../../src/upms/daemon.py#L2489) · [W12 fixture](../../tests/test_gateb_routing.py#L748) · [Ratified witness rows](UPMS_Gate_B_B0c_D4_Witness_Table_r4_2026-12-18.md#L138)
- **E-4 and U0.** Keep `schema_unsupported` with `scratch_target_unadmitted` for a positively scratch, unadmitted target and `target_allocation_unproved` for unresolved placement. The present-parent U0 row must preserve the existing parent and check that neither lock file was created. The missing-parent row checks all three names are absent. Neither row should depend on a later admission to stop a first effect.
- **R-2, U1–U5 and U7.** With the correct entry prerequisite, verify fixed-parent absence positively. An unreadable or replaced parent holds. The helper bootstrap's present-empty check stays. Verify current-reference kinds, exact owner pin exceptions and stable samples independently of S contention. U2 must positively observe the owner waiting without an effect before S is released. U3 must exercise each current-reference kind without S. These obligations cannot substitute for the entrant with only a future pathname. U7 keeps the check before withdrawal. [Census](../../src/upms/gateb_b3_glue.py#L269) · [Sealed last use](../../src/upms/gateb_b0d_close.py#L247) · [Teardown](../../ops-draft/upms-luks.sh#L2059)
- **R-3, R-4, U6 and U8.** Fresh scope creation and the §7.1 root-charge proof remain coherent after exclusion is established. Resumed S4–S6 prefixes keep replay, and durable S7 takes adoption. No authorized same-boot unseal was found. Sealed `open` holds at dispatch. A separate-process busy-use control can reach U6 without first blocking lifecycle, and must preserve the existing nonblocking refusal and precede `validate` and enrollment publication. U8 must reject a cross-protocol call before touching the other lock family. I-2 and I-3 keep their publication and current-boot rules. I-4 and I-5 keep the restricted-effect and journal-recovery routes. I-6 keeps the adoption-only reach and separate successful drain and persistent-residue cases. All installed and writer holds carry. [Sealed acquisition](../../src/upms/gateb_b0d_lock.py#L243) · [Owner dispatch](../../ops-draft/upms-luks.sh#L396) · [Enrollment order](../../ops-draft/upms-luks.sh#L1874)

## Input binding

Branch `upms-increment-16c-merged`, HEAD `e0db700b19ea8da7165c33a951b6d87b7d25ffd8`. `git diff --exit-code a25a228 HEAD -- src tests ops-draft` confirmed the product, tests and owner-tool tree match `a25a22883150fdb4159d193c280efab66fc86f4b`. Recomputed with `sha256sum` before editing the review and index.

| Input | SHA-256 |
|---|---|
| Disposition r2 | `43f51e4d8079f571856f4445a7a74602614e05c2b7302b8b6798588df3c19341` |
| Disposition r1 | `8543e7dfbe485b6f3f2b743e42a6e6a41689c2786b133b40d3e5494cdf81de76` |
| Disposition r1 Sol review | `4002a40fa430154653985b72a9a12aa6269ef693c94aa1c0cfb03975c192a5d5` |
| Blocked part A report | `317f0f01b63e652b7df83541e9c207d11caf5022769ac99654f7547d3cadb71b` |
| Ratified scratch scope r12 | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| Owner scratch r12 ratification | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| Scratch r12 Sol review | `755dca7c75ea3d45da5b98fbb262ad82c05fb6ae91b3da70837c5f5d6bd93fab` |
| Owner package ratification | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| Entry matrix r4 | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| Witness table r4 | `52e0cec490694678fd1b103966d7411188d7cf001c98905c5e5b9c9f83a19e1e` |
| Installed data layout r5 | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |
| B-0d r8 | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| Owner-tool amendment r4 | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| B1-E Claude review | `d12a5f10539d6bab9ed5f0e96f5e5629616b5457bfc46c8c6153e6c37ca1691a` |
| `daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `config.py` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| `credentials.py` | `0814d46a4570ef640cf7769a7e02503f92d67860c8fe7a37ea623c2abd980f53` |
| `gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| `gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `gateb_host.py` | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` |
| `gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `gateb_b3_helper.py` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| `upgrade.py` | `1a9620a6dea4e97511e2b61162e3cc08dcd796861609f851ccdb8e0b2cba3d0a` |
| `restore_command.py` | `6bbbcd2a70aa1178b1a54600fcf558a3622e93b93fce40d9f32ab471b208a12f` |
| `physical_restore.py` | `e75af92d8b5fe47478e2b8fcd539519c3a70b8e1977fae7ddc02d533270b102c` |
| `cli.py` | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| `worker.py` | `d37bf10d18ab8512c11c7caa4a8be8ae634be26d7a948cc880f18d75c3e756e6` |
| `backup_worker.py` | `3e0c58cf121519e878d33df7c0debe4c1fd510e948b5c399ee67459679ef5e6a` |
| `gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `ops-draft/upms-luks.sh` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |
| `tests/test_gateb_routing.py` | `ccbf859246c629964a07c0cb0efdd68195326166b8e8fb2ef1cdc53a43015543` |
| `workplans/README.md` before this turn | `5861908c1c3a63b319877bb06b2c38d1ae263ef4f51ee338a8988a40da868b93` |

## Evidence and stop boundary

One unchanged W12 legacy daemon test ran and passed, including the zero-real-host-probes sentinel. It demonstrates the predecessor lock oracle using an off-scratch endpoint. Both new exclusion counterexamples are source-derived. This review examined the bound text, entry ordering, lock families, first owner mount, process census and relevant witnesses. The review did not execute a mixed-generation handoff, mount propagation, an owner invocation, U0–U8, A5, storage replay, quota accounting or installed behavior. No agents were launched. The tested source and configuration form one baseline variant. The r1 review and r2 are successive disposition texts. Neither a product variant nor a mutant was built or selected in this turn.

Step 0 stops before A0. The prerequisite to part A remains open. There are no product, test or Git writes.
