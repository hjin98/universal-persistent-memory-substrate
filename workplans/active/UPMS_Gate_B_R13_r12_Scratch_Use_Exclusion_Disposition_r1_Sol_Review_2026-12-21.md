# UPMS Gate B R13 r12 · Scratch use exclusion disposition r1 · Sol review

21 December 2026 · SSDP 7.2.1 · Codex, cross-family disposition review

## SERIOUS CHALLENGE SC-R13A-1 · R-1 does not exclude every legacy scratch effect

**Verdict: NO-PASS.** R-1 treats exclusive legacy lifecycle O as an existing complete scratch exclusion. The current daemon can create a directory and endpoint lock files on scratch while exclusive O is held. This triggers disposition r1 §6's explicit reopen condition. The affected authority is the interpretation of r12 §6.1's existing scratch use exclusion, with consequences for I-1, I-2 and I-6 and §§7.2–8. The daemon's effect order is a D4 defect. The claim that the existing acquisition suffices needs a revised disposition and owner endorsement before part A can rely on it.

### Source-derived counterexample at `a25a228`

1. Start from a pre-seal fixture with a `0644` lifecycle inode, a mounted scratch allocation, no enrollment and an empty ledger. Configure the daemon's normalized socket path below that allocation, with a missing endpoint parent writable by the service account. `config.parse` accepts paths by syntax and socket length (lines 151–173). `route` takes shared lifecycle S, reads the owner records, skips target classification when enrollment is absent and yields `entry=None` (lines 724–754, 771). [Configuration](../../src/upms/config.py#L151) · [Entry](../../src/upms/gateb_entry.py#L717)
2. `daemon.main` closes the startup stack when `entry is None`, releasing S. It then enters `.cutover` and `.lease` via `runtime_acquisition`, before the next `admit`. Between release and `.cutover`, another process can take exclusive lifecycle O. The subsequent runtime acquisition selects the legacy endpoint inode while the lifecycle file is still `0644`. The endpoint acquisition neither takes lifecycle S nor tests whether O is held. [Startup](../../src/upms/daemon.py#L2629) · [Runtime acquisition](../../src/upms/daemon.py#L2488)
3. The `.cutover` acquisition first creates the configured parent at mode `0700`. It opens a sibling lock file with `O_CREAT` before taking the endpoint flock. Both effects can occur while O remains held. The `.lease` has the same ordering. The next lifecycle admission can wait behind O, after the first scratch effect. Even with the parent already present, creation of the endpoint inode is a scratch write. [Legacy acquire](../../src/upms/gateb_lock.py#L94)
4. The owner can sample an empty scratch namespace and an empty work parent before these effects, then recheck an intact lifecycle acquisition afterwards. Neither read establishes that the intervening write was excluded. The writer may have no scratch descriptor by the time the census samples it, and an endpoint flock is on a different inode. This leaves the §8 checker vulnerable to a post-check effect and makes R-3's no-admitted-writer premise unsafe on the current call graph. The existing W12 daemon test uses an endpoint outside scratch, and its hook releases O before it enters the endpoint acquisition. It covers loss of shared S, but does not cover the overlap with a scratch write. [W12](../../tests/test_gateb_routing.py#L748)

§5 of the disposition carries part B's direct-admission work as a future limit. The counterexample is already on the legacy path on which §§6.1 and 8 would rely in part A. A new owner-side walk or an acquisition recheck cannot close it. The acceptance condition has to include exclusion or refusal at the first service effect.

### Replacement text I would accept for the pre-seal limb of R-1

> Before the seal, exclusive O on the legacy lifecycle inode provides scratch use exclusion only for a candidate that establishes the complementary service-side rule. Classify each existing or prospective scratch operand before the first effect, including the daemon's endpoint parent and its `.cutover` and `.lease` files. Hold a pre-enrollment scratch target, an unresolved possible scratch target, and any unplaced writer before creation or mutation. Any lawful pre-seal scratch effect must retain shared lifecycle S, together with its required pins and applicable gates, from classification through the last effect. The owner may rely on legacy O for §§6.1, 7.2 and 8 only after that boundary is implemented and witnessed on the actual entry paths. When the boundary has not been proved, hold the affected owner operation. Preserve the separate R-2 last-use check for adoption and the checker, and preserve the sealed route and all installed and writer holds.

For the next candidate, put the daemon's former first effect under a fixture witness. Use a passing off-scratch control, change only the endpoint placement to a scratch allocation and assert the exact refusal and absence of endpoint parent and lock-file creation before any later admission. Separately witness that a lawful legacy S holder blocks O and that an unlocked orphan requires the census. The owner decision should explicitly order the prerequisite entry-side work before any reliance on the revised pre-seal exclusion.

## Other findings and clause checks

- **F-R13AD1-02 · Low · R-1 status wording.** The sealed status row says status “adopts and changes nothing.” `Tool.load` can complete or roll back a surviving journal and remove it before status observes readiness. State that status initiates no S6, `boot-settled` or S7 and performs no adoption. Preserve lawful journal recovery and the separate `current`, `absent` and `unproved` verdicts required by F-SCR12-01. [Owner load and recovery](../../ops-draft/upms-luks.sh#L579)
- **F-R13AD1-03 · Low · R-2 parent rationale.** The work parent already has a pre-seal reader. `start_public_helper` checks `parent.pin` and calls `empty_parent` before the forked helper stages cutover. B-0d r8 §1 expressly calls for this pre-fork check. The source review found no pre-seal **workload placement** into that parent. Base the absence inference on verified absence at the fixed work-parent location and the sealed prerequisite for population, while preserving the bootstrap's own requirement for a present empty parent. [Helper bootstrap](../../src/upms/gateb_b3_helper.py#L740) · [B-0d r8](UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md)
- **R-2, D-1 and D-5.** `ProcView` distinguishes descriptor, cwd, root, executable and file mapping references, checks task and namespace identity and requires two equal in-scope samples. `last_use` accepts only exact current-owner descriptor exceptions. Sharing the census and its reference type is feasible if a pinned leaf preserves the existing verdicts, including unknown and changing samples. Synthetic device identity and proc rows can reach the real judgment logic while leaving T15 to qualify the real observations. [ProcView](../../src/upms/gateb_b3_glue.py#L269) · [Last use](../../src/upms/gateb_b0d_close.py#L247)
- **R-3 and R-4.** The fresh no-census argument depends on I-1 being enforced through the publication edges. A resumed S4–S6 prefix already has a filesystem and must use the ratified replay and prefix rules. A surviving verified S7 takes adoption. No authorized same-boot unseal was found. The cutover changes the same inode to mode `000`, fixed-inode provisioning does not restore mode `0644`, and the `Fixture` constructor creates a different namespace. Sealed dispatch retains only `status`, `authorize` and `activate`; installed holds and I-5 recovery are carried. [Cutover](../../src/upms/gateb_b0d_cutover.py#L75) · [Namespace](../../src/upms/gateb_b0d_lock.py#L99) · [Owner dispatch](../../ops-draft/upms-luks.sh#L396)
- **D-2 through D-4.** On the sealed branch, retain the borrowed lifecycle token and exact exclusive use tokens for the pinned allocations. `last_use` checks the protocol, fixture, modes, parent and named pins. Keep the B-0d order, pin and token rechecks, and the existing nonblocking refusal. For enrollment, preserve the existing policy and incident effects and take exclusion before the first scratch scope observation that is used by the checker. The v2 join and checker still precede `validate` and enrollment writes. Keep teardown's check before `withdraw`. These constraints are implementable in isolation from the R-1 defect. [Use acquisition](../../src/upms/gateb_b0d_lock.py#L243) · [Enrollment](../../ops-draft/upms-luks.sh#L1874) · [Teardown](../../ops-draft/upms-luks.sh#L2059)
- **U1–U8 reachability.** U1–U5 and U7–U8 have plausible fixture paths after the prerequisite is closed. U2 must witness waiting, while U3 and U5 exercise references without a lifecycle holder. U6's busy-use subcase needs a separate fixture process holding the exact use token without lifecycle S. With lifecycle S held by a normal launch, the owner encounters lifecycle contention first. A same-process reacquisition would report the nested-acquisition refusal. Seed a present, empty work parent for the sealed positive and change one condition at a time. Verify that sealed `open` exits on the dispatch hold before any use token or census. No U row earned execution credit in this review. [Lock implementation](../../src/upms/gateb_b0d_lock.py#L243)

## Inputs

Worktree `upms-increment-16c-merged`, HEAD `591c0bfa4251b3f89eea05a7efa7a99f17320261`. Product and test tree matches `a25a22883150fdb4159d193c280efab66fc86f4b`. B1 is bound at `2bc377a` for fixtures. The B1-E review recommends fixture binding subject to its repairs. A separate owner binding for B1-E was not present in the examined records.

| Input | SHA-256 recomputed |
|---|---|
| Disposition r1 | `8543e7dfbe485b6f3f2b743e42a6e6a41689c2786b133b40d3e5494cdf81de76` |
| Prior part A report, SC-R13A-1 | `317f0f01b63e652b7df83541e9c207d11caf5022769ac99654f7547d3cadb71b` |
| Owner scratch r12 ratification | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| Scratch scope r12, including §5 | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| Scratch r12 Sol review | `755dca7c75ea3d45da5b98fbb262ad82c05fb6ae91b3da70837c5f5d6bd93fab` |
| Owner package ratification | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| Owner B1 binding | `d9493eaabda4b696b46d509f0e964769d403ffe7610fbce79d74dd7bba6f96fb` |
| B1-E implementation report | `84cdc699468f539b1fdfedff4c65e43444c5b66f166ebd7fc019c68c91517024` |
| B1-E Claude review | `d12a5f10539d6bab9ed5f0e96f5e5629616b5457bfc46c8c6153e6c37ca1691a` |
| B-0d amendment r8 | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| Owner-tool amendment r4 | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/config.py` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| `src/upms/gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_host.py` | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b0d_cutover.py` | `bc74c222c2bd6b98f324d614621a1c011b0194e16b54ba92a39e97f8f1ef2373` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/gateb_b3_helper.py` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| `ops-draft/upms-luks.sh` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |
| `tests/test_gateb_routing.py` | `ccbf859246c629964a07c0cb0efdd68195326166b8e8fb2ef1cdc53a43015543` |

## Review envelope and stop

This record is Step 0 gate evidence. It uses a source-derived execution order, the ratified and proposed text, a read-only Git comparison and byte hashes. It examines the normal daemon and owner entries, both lock families, the seal transition, cgroup-parent consumers and the process-reference census contract. It does not claim an executed fixture counterexample, exhaustive writer inventory, real-host behavior, crash durability, quota correctness, storage replay, owner adoption or part A acceptance. The recorded 273-test baseline was not repeated. No tools invoked the owner tool, and no agents were launched.

The review evaluated one disposition revision against one unchanged product lineage. The unsealed and sealed configurations are two paths of that subject. No implementation or mutant variant was run or selected. The revised R-1 above is proposed text, pending review and owner disposition.

Part A stopped at Step 0. There are no implementation changes, acceptance results or Git writes. The owner, installed and writer holds carry.
