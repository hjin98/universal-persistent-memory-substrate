# UPMS Gate B R13 r12 · Scratch use exclusion disposition r3 · Sol review

21 December 2026 · SSDP 7.2.1 · Codex cross-family disposition review

## SERIOUS CHALLENGE SC-R13A-1 remains open

**Verdict — NO-PASS.** X-1's admission decision and X-2's mount-table proof do not establish that a pathname admitted without S stays off scratch. X-3 requires the same mount namespace and current code. It leaves name lookup rules and process roots unbound. Two source-derived cases pass the proposed admission and one-mount checks with fresh processes, then reach the same scratch mount through an unchanged pathname. The required property belongs to the owner-endorsed reading of r12 §6.1, I-1 and §§7.2–8. Changing the list of audited operands cannot establish it.

### F-R13AD3-01 · High · A single mount can be reached through two spellings

1. Start with C1, no lifecycle inode, and the owner's mount-slot parent on a private ext4 mount with case-insensitive lookup in that directory. The lower-case `verify` slot and its differently cased spelling are both absent. Use a fresh daemon with a normalized endpoint under `mnt/upms/VERIFY/runtime`. All other targets are ordinary. The endpoint parent, endpoint and lock-file operands pass the given-name and symlink-resolved-name comparisons against `mnt/upms/verify`. Their existing ancestor is on the ordinary host filesystem and no scratch device is mounted. The missing suffix is a prospective creation of the kind E-1 expressly classifies, and the same observation can be obtained for every implicit endpoint operand. The proposed legacy return supplies no S. POSIX Python resolution preserves the spelling of non-link components. Linux ext4 can look up two such spellings as the same name. [Configuration grammar](../../src/upms/config.py#L151) · [Path and device helper](../../src/upms/gateb_entry.py#L217) · [CPython POSIX path resolution](https://github.com/python/cpython/blob/main/Lib/posixpath.py) · [Linux ext4 case-insensitive lookup](https://docs.kernel.org/admin-guide/ext4.html#case-insensitive-file-name-lookups)
2. Pause the daemon between the proposed admission and `.cutover`. The owner takes O, creates the empty lower-case slot and mounts the fresh scratch device there. X-2/D-0 sees a single private mounting path and no peer or slave. The existing post-mount check sees one row for the device. The kernel lookup of the upper-case component reaches the same mountpoint dentry and crosses the same mount. No propagation, alternate mount, symlink change or administrator mount is involved. The owner gives the mount root to the service account as part of S1. [Daemon order](../../src/upms/daemon.py#L2629) · [Single-row owner check](../../ops-draft/upms-luks.sh#L1255) · [Owner mount and ownership](../../ops-draft/upms-luks.sh#L1347) · [Linux VFS pathname lookup](https://docs.kernel.org/filesystems/path-lookup.html)
3. With the owner still holding O, the fresh daemon resumes and its first legacy endpoint acquisition creates the runtime parent on scratch before it opens or takes the endpoint lock. Even a subsequent refusal cannot undo that first effect. It had no scratch reference at the admission cut. A subsequent read of the first effect's device would reach a different result, which is exactly the gap in the claim that an off-scratch classification can be used without S. [First endpoint effect](../../src/upms/gateb_lock.py#L115)

This concerns the rule as specified. The POSIX path test and device observation are both negative at the required classification cut, and the only mount has one mount-table view. If “at or below” is instead meant to cover filesystem-equivalent prospective names, that meaning and the positive stability obligation must be explicit. An audited call site feeding all its operands to the classifier still gives the same result under the stated tests.

### F-R13AD3-02 · High · A shared mount namespace permits different lookup roots

Use the same C1 cut, now with case-sensitive directory names and private mounts. Start the current daemon with its lookup root at the owner's `/mnt`, with normal service paths and the read-only observations needed to establish initially absent scratch devices in that root. Keep that root and the mount namespace fixed. The service's configured `/upms/verify/runtime` is outside its `HostPaths.mounts` of `/mnt/upms`. It resolves with the same spelling and its existing ancestor is on the ordinary device. Its first effect is at the same paused daemon call site. The owner's later mount at `/mnt/upms/verify` is exactly the mount the daemon reaches at `/upms/verify`. Only one namespace and one mount are involved. The daemon satisfies X-3 as written, has no S and can create the parent after S1 makes the mount root writable. A root assigned at launch differs from a path re-pointed between check and use. Neither the mount-table peer test nor the namespace comparison identifies this difference. [Service path defaults](../../src/upms/gateb_host.py#L58) · [Legacy route](../../src/upms/gateb_entry.py#L717) · [Process root and absolute lookup](https://man7.org/linux/man-pages/man2/chroot.2.html)

The existing installed formatter hold prevents this from being a realized installed run. Both cases challenge the exclusion claimed for the successor when the owner route is permitted. A fixture proof that establishes the same root and rules out equivalent names can discharge those prerequisites for that specific fixture.

### Text I would accept

> A service operation may proceed without shared S only while every actual or prospective operand is positively disjoint from every scratch allocation and reserved slot through its final effect, including during the first owner mount. Prove the relation in a common verified pathname lookup root and mount namespace. Use filesystem lookup and object identity, including alternate spellings and symlink traversal, for existing components and any names the owner can subsequently create. A string comparison plus an existing-ancestor device observation is insufficient if the owner transition can change the operand's placement. Refuse an unproved relation before the first effect. An effect bound to an off-scratch object by a held descriptor may rely on that identity only through operations that actually use the bound descriptor and cannot traverse into scratch.
>
> Keep the pre-mount check for propagation views and retain the post-mount duplicate check. The owner may rely on O only with positive evidence that every relevant process uses the common lookup root, namespace, and corrected admission rule, or has ended. A fresh fixture can establish that boundary for its own processes. Until the owner-endorsed reading and handoff establish these facts, the affected owner operations hold. Keep R-2's independent last-use proof, R-3's replay obligations, R-4, and every installed hold.

Add distinct witnesses for a fixed alternate spelling of the slot and a different lookup root in the same namespace. Each should vary one condition from a passing off-scratch control and prove either pre-effect refusal or stable off-scratch effects through the modeled mount transition. Stub facts earn control-flow credit. Actual name lookup and propagation qualification require separate kernel-backed evidence.

## Other findings and clause checks

- **F-R13AD3-03 · Medium · The W12 lock-order withdrawal depends on the missing proof.** The original W12 off-scratch control observes O available at each endpoint acquisition and excluded during dispatch. The old r1 scratch counterexample is covered for literal and symlink-resolved canonical slot paths. Keep the legacy order and W12 once off-scratch disjointness through both endpoint effects is proved. Reacquiring or retaining a lifecycle lock only on hosts that already have one leaves the no-inode limb open. [W12 legacy daemon](../../tests/test_gateb_routing.py#L748)
- **F-R13AD3-04 · Low · U0 must distinguish proven scratch from unknown placement.** The outward-link decision answers F-R13AD2-03 for a given name inside a reserved slot. An owner mount can cover the given name even if its current symlink target is off scratch. Keep the explicit owner endorsement because I-1 preserves ordinary off-scratch admission. Use `schema_unsupported/scratch_target_unadmitted` for that positively reserved spelling and the other proven scratch cases. Use `schema_unsupported/target_allocation_unproved` for unresolved possible scratch. A no-inode control and its scratch negative must both use the no-inode branch. Assert all three names absent for a missing endpoint parent and preservation of the directory plus absence of the two lock files for a present parent. [Current target classifier](../../src/upms/gateb_entry.py#L290) · [Ratified I-1 and A5](UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md#64-invariants)
- **R-2 and U1–U5/U7.** Positive verified work-parent absence is coherent before any sealed workload launch. The B-3 helper's present-empty check and sealed `last_use` stay. The census proves current references and must preserve the exact pinned-descriptor exception. It cannot prove where the next path lookup will land. Run U1 on the pre-seal ready enrolled C6 required by F-SCR12-02, including its surviving-marker cut. In U2 observe the owner blocked with no effect before releasing S. Keep the five current-reference cases of U3 independent of S and check the drain retry. U4's population, readability and substitution cases are separate. U5 compares an extra owner FD against the same pin set. U7 reaches the checker before readiness withdrawal. [Census](../../src/upms/gateb_b3_glue.py#L383) · [Sealed last use](../../src/upms/gateb_b0d_close.py#L247) · [Teardown](../../ops-draft/upms-luks.sh#L2059)
- **R-3.** The fresh-generation no-census argument requires proven exclusion through S1–S7. A formatted filesystem starts empty of service references. The inspection at S6/S7 is a sampled namespace and charge predicate, so it cannot substitute for exclusion. Replay for S4–S6 remains distinct from adoption of a durable S7. Keep I-2 publication and I-3 provenance unchanged, including the markerless settled hold.
- **R-4 and U6/U8.** The sealed dispatch rejects `open` before use-lock acquisition or census. U6 should isolate the busy `use` token from lifecycle contention, keep the policy incident route, and bind each checker refusal before `validate` and before enrollment writes. U8 rejects the wrong protocol before acquiring its locks. `status` can finish or roll back a lawful journal in `load` under I-5 and starts no S6, `boot-settled` or S7. Keep I-4 restricted effects, I-6's adoption-only hold, the §6.3 exit priority and every §20 hold. [Sealed dispatch](../../ops-draft/upms-luks.sh#L396) · [Enrollment order](../../ops-draft/upms-luks.sh#L1874) · [Owner ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md)
- **A0/A/B and U9.** Service admission evidence comes first, then owner exclusion and last use, then the remaining entry and launch paths. Neither A0 nor A alone discharges the exclusion prerequisite. U9's peer, slave, non-covering peer and unreadable-table cases exercise propagation. Keep them and cover lookup aliases and lookup-root consistency separately. X-3/H-1 correctly requires the old process to end, closing F-R13AD2-01 for the processes it covers. X-2 addresses F-R13AD2-02's propagation schedule. Those changes leave the two independent cases above. Part B retains the bounded nonce exception and its existing gates.
- **E-2 audit items.** The restore sweep and job lock, restore socket and temporary parents, continuity refresh, and ledger serialization and publication remain operand-coverage obligations. An omitted operand already forbidden by X-1 is an audit item and does not contribute to this verdict. [Restore routes](../../src/upms/restore_command.py) · [Physical restore](../../src/upms/physical_restore.py) · [External ledger](../../src/upms/gateb_ledger.py)

## Input binding

Branch `upms-increment-16c-merged`, HEAD `7f683953668349cd4c48c1e4d874f0b5a38f9c5f`. `git diff --exit-code a25a228 HEAD -- src tests ops-draft` confirmed equality with `a25a22883150fdb4159d193c280efab66fc86f4b` in all three trees. Recomputed with `sha256sum` before editing the review and index.

| Input | SHA-256 |
|---|---|
| Disposition r1 | `8543e7dfbe485b6f3f2b743e42a6e6a41689c2786b133b40d3e5494cdf81de76` |
| Disposition r1 Sol review | `4002a40fa430154653985b72a9a12aa6269ef693c94aa1c0cfb03975c192a5d5` |
| Disposition r2 | `43f51e4d8079f571856f4445a7a74602614e05c2b7302b8b6798588df3c19341` |
| Disposition r2 Sol review | `781b3363eb859537cf32b1a23c342ad6c4f17853a867ca5b82ddcc0119f5c2d2` |
| Disposition r3 | `09c7c348340b8fa9f75e9cc865ecf9f684b4744091d803abe218b8734e591cbd` |
| Ratified scratch scope r12 | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| Owner scratch r12 ratification | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| Scratch r12 Sol review | `755dca7c75ea3d45da5b98fbb262ad82c05fb6ae91b3da70837c5f5d6bd93fab` |
| Entry matrix r4 | `ae80e738a2018afb5e4fe2420094e1eb86c47673cbf8862587170afc842c040e` |
| Witness table r4 | `52e0cec490694678fd1b103966d7411188d7cf001c98905c5e5b9c9f83a19e1e` |
| B-0d r8 | `2f904b80c6629d5486c8891db1ed442eaebfeafbf5b34e34804f4ddaa7c265eb` |
| Owner-tool amendment r4 | `737f851863eeac298e190ea3cf6efbc6f34b11e6927e58dfb2d2dea3bd96e5b5` |
| Installed data layout r5 | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |
| Owner package ratification | `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51` |
| Prior A0 stop report | `bc1ebde59bd9e1b43367d813005a166a61a019f6428f54c9af328722ec0389da` |
| B1-E Claude review | `d12a5f10539d6bab9ed5f0e96f5e5629616b5457bfc46c8c6153e6c37ca1691a` |
| `src/upms/config.py` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| `src/upms/daemon.py` | `e02b60fca910e34520d06b67f18ea60d53d95cdd46706b43557021eb529c87f2` |
| `src/upms/gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_host.py` | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` |
| `src/upms/gateb_b3_glue.py` | `dd3a417aa000cfb27f5bfa829954e550cbfcbc05d0d80f88ce71c9e59f29a705` |
| `src/upms/gateb_b3_helper.py` | `9134ecd8f1aa5534e1773085846c82c9097993198f3825a65fb54839fc8b09f6` |
| `src/upms/gateb_ledger.py` | `bf30b3b4610860ac0f620cbad2a344847cc71cd6f60aae0ba9bfd4c2a0827792` |
| `src/upms/gateb_nonce.py` | `ce92b7f879ba42af7d0a9cc65a18412aef8965c99d862a93c43704ac1cd473e8` |
| `src/upms/physical_restore.py` | `e75af92d8b5fe47478e2b8fcd539519c3a70b8e1977fae7ddc02d533270b102c` |
| `src/upms/restore_command.py` | `6bbbcd2a70aa1178b1a54600fcf558a3622e93b93fce40d9f32ab471b208a12f` |
| `ops-draft/upms-luks.sh` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |
| `tests/test_gateb_routing.py` | `ccbf859246c629964a07c0cb0efdd68195326166b8e8fb2ef1cdc53a43015543` |
| `workplans/README.md` before this turn | `c0280573c3aeaddc6c676283fce153431326e77fd4e956f2b6f3afaa917da4ff` |

## Evidence boundary

Static D4 review of r3 against the bound r12 rules and the unchanged product, informed by r1/r2 findings and primary documentation on pathname lookup. One product baseline and one candidate disposition were examined. The casefold and root cases are source-derived witness conditions. No candidate implementation, mutant, tests, fixture processes, real mount, owner command or agent ran. No installed behavior, scope/quotas, storage v2, census accuracy or crash durability receives credit. The Step 0 stop applies before A0.
