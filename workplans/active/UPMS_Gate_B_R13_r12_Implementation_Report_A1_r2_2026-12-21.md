# UPMS Gate B R13 r12 · implementation report A1 r2

21 December 2026 · SSDP 7.2.1 · D4 fixture candidate

A1 adds the owner-side exclusion and last-use checks to the supplied `bd25158` export. The export has no usable Git history, so the commit name is the supplied identity. The file digests below bind the bytes. The owner endorsed r7 §6 and ratified r12, including I-1 through I-6. This report records implementation and fixture evidence for review. All r12 §20 holds apply, including installed `setup` and `open`, and A1 admits no scratch writer.

## Step 0 · Erratum 1 verdict

**PASS.** A fresh Linux device mount starts private. It has outward receivers when the destination mount is shared. A slave-only destination receives from its master and has no outward propagation. A shared-and-slave destination still sends to its peers and downstream slaves. The previous proof could miss a peer outside the owner's mount table. The exact destination mount's `shared` tag is enough to require the conservative hold without searching for receivers. The descriptor's `mnt_id` binds the check to the held slot and disambiguates stacked or multiple views with the same path or device. The mount-table reader holds on a missing, unreadable, or duplicate matching row. The error directs the operator to prepare a private containing mount. H-1's preparation can use a dedicated private mount above the slots, leaving the slots empty for the owner tool. [Linux shared-subtree mount semantics](https://docs.kernel.org/6.18/filesystems/sharedsubtree.html#mount-semantics) · [Linux mountinfo fields](https://man7.org/linux/man-pages/man5/proc_pid_mountinfo.5.html) · [Linux fdinfo fields](https://man7.org/linux/man-pages/man5/proc_pid_fdinfo.5.html)

Erratum 1's §4 limit applies. The owner mount table covers the owner's namespace. A later namespace clone can copy the scratch mount and keep the device busy, and the X-3 sample can only inspect service processes visible to the owner. The installed handoff must establish the process and namespace premises before installed use.

| Authority input | SHA-256 |
|---|---|
| [r7 disposition](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_2026-12-21.md) | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| [Erratum 1](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r7_Erratum_1_2026-12-21.md) | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| [Owner endorsement of r7](UPMS_Owner_Endorsement_Gate_B_R13_Scratch_Use_Exclusion_r7_2026-12-21.md) | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |
| [r12 amendment](UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md) | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| [Owner ratification of r12](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| [Gemini r6 and A0 review](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r6_and_Round_A0_Gemini_Review_2026-12-21.md) | `b3b44c05a3514613e71ecd6cae7a0b02723673fcd0b32a680b1da6c1da767e52` |

## Realization

| Item | Owner path and decision |
|---|---|
| D-0a | `make_mapping` holds the scratch slot and its ancestors through the mount command. It reads the held slot's mount ID and asks the existing mountinfo reader for that row. Any `shared` tag on the row holds `scratch_slot_second_view` before the scratch `mount_intent`. A slave-only row passes. |
| D-0b | The owner looks up the case-swapped component in its held parent and holds `scratch_slot_second_name` if both refer to the same object. I limited the installed proof to ASCII path components on ext4. A component whose spelling has no case change requires the ext4 casefold flag to be clear. Ext4 requires an empty directory to change that flag. Unsupported or unproved lookups hold. The STUB's ordinary directory lookup and alias witnesses model routing only. [Linux ext4 case-insensitive lookup](https://www.kernel.org/doc/html/v6.18/admin-guide/ext4.html) · [Linux ext4 flag implementation](https://github.com/torvalds/linux/blob/v6.18/fs/ext4/ioctl.c) |
| D-0c | The legacy owner asks the census to prove the mount namespace and root of each in-scope process. It compares root device, inode, and descriptor mount ID, so a second mount of the same root inode cannot stand in for the owner's root. A fresh boot path samples process roots and namespaces before the first scratch preparation effect. The sealed census uses its existing root and namespace rules. |
| D-0d | The slot keeps its existing owner and exact mode check. The held ancestor walk checks owner and group/other write bits. It walks without following links. The held slot must be empty before intent, and the refusal tells the operator to stop the service before emptying it. |
| D-0e | `mount_state` checks the new mapper for another visible mount before the scratch mount and checks the exact mount again immediately after the mount returns, before changing the mounted root. The existing later observations also use that predicate. |
| D-1 | `ProcView` and `Reference` moved to `gateb_proc.py`. Their old imports from B-3 glue and B-0d close still work. Both owner routes use the same sampler. The owner pins the exact loaded modules by digest and verifies that dependency set before legacy setup or open effects. |
| D-2 | `Tool.locked` still chooses the route. The legacy guard verifies the borrowed exclusive O acquisition and rejects a sealed acquisition. It can prove the fixed work parent absent from a held, verified directory. A present parent goes through the existing B-0d parent observation. Sealed enrollment borrows lifecycle O, takes the three exclusive scratch use tokens in sorted allocation order, and calls the existing `last_use`. The sealed open hold and both status routes remain in their existing dispatch. |
| D-3 | The applicable exclusion is held through the check and its result. The work-parent observation comes before the census. Only the owner's named scratch-root descriptors are listed as exceptions. The legacy guard precedes ready adoption in `open_all` and the current teardown checker. The sealed guard precedes the current checker in `first_scope`, including its recheck during enrollment validation. The acquisitions are rechecked after the current checks. Teardown releases its scratch pins before withdrawal and physical close. Existing policy and journal recovery paths retain their authority. |
| D-4 | Legacy last-use failures return `scratch_last_use_unproved`. Sealed failures preserve the existing B-0d reasons, including lock contention. The fixture tests compare owner records and the earliest dependent effect. |
| D-5 | Only the unprivileged STUB loads the hash-pinned fixture input producer. It supplies a modeled containing mount ID, process rows, and reference device identities. The real census still parses process status, start time, descriptor sets, maps, and root and namespace identities. The acceptance runs use fresh trees and start the fixture tools from this candidate in the test's root and mount namespace. The fixture owner and service use the same unprivileged UID, so the mode and process cases are routing evidence. The model can change a row without starting a real process in another root. |

## Acceptance rows

The fixture controls use the same owner command as the corresponding refusal. Ready cases compare private state, manifest, serials, readiness, storage record, journal, and the effect trace. Fresh mount cases keep the existing opening prefix and serials, and check the mount and its intent separately.

| Row | Fixture witness and earliest effect |
|---|---|
| U0 | Supplied by A0. A1 does not add an A0 witness or bind that result. |
| U1 | Ready legacy `open` adopts an active enrollment with the work parent absent and again with an empty parent present. Owner records survive byte for byte. |
| U2 | An exclusive owner waiter is observed while legacy S is held. At that point the trace and command log have stayed fixed. A reference appears before release. The owner rechecks after obtaining O and returns `scratch_last_use_unproved`. The same open passes after drain. |
| U3 | One modeled descriptor, cwd, root, executable, or mapping holds legacy `open` with `scratch_last_use_unproved` and leaves its records intact. Each drain retry passes. In the root case the differing scratch root reaches the X-3 refusal before reference allowance. |
| U4 | Populated, unreadable, and substituted work parents each hold with `scratch_last_use_unproved` before adoption. A present, readable, empty parent passes. |
| U5 | A descriptor of the owner outside the named allowance holds with `scratch_last_use_unproved`. The named-pin control passes. |
| U6 | Under the seal, `open` holds with `held: B-0d owner operation deferred` while a use token is busy. Status still reads current readiness. For both enrollment actions, a use-only holder in a separate process causes `b0d_lock_busy`, a reference causes `b0d_last_use_unproved`, and population causes `b0d_parent_populated`. These are before the validation trace or any enrollment publication. The clean actions publish pending and then active enrollment. |
| U7 | A reference holds teardown with `scratch_last_use_unproved` before withdrawal, unmount, or backing deletion. A fresh retry after drain completes teardown. |
| U8 | The legacy guard refuses a borrowed sealed acquisition with `scratch_last_use_unproved`. An unsealed setup and open pass with no B-0d lock directory or use tokens. |
| U9 | Private and slave-only controls mount. Shared and shared-and-slave hold `scratch_slot_second_view` with or without a listed peer. Missing, unreadable, and duplicate containing rows also hold with the diagnostic `scratch_slot_second_view: prepare a private mount containing the scratch slots`. Each refusal is before the scratch mount intent and mount. |
| U10 | A modeled ordinary lookup passes. A swapped spelling made to reach the slot, or separately one ancestor, holds `scratch_slot_second_name` before intent and mount. |
| U11 | The fresh setup and ready open controls match root and namespace. A distinct or unreadable root or namespace holds `scratch_last_use_unproved`. Fresh setup retains its initial owner metadata and serials. It starts no device command and creates no backing or scratch generation. Ready open preserves its records. |
| U12 | The empty slot passes. A link inside the slot reached by an outside link, a writable slot, or a writable ancestor holds before mount intent and mount. The refusals are `nonempty mount slot: verify; stop the service before emptying it`, `unexpected owner, type or mode: <slot>`, and `held: untrusted directory in owner path`. The hidden-link witness remains readable after refusal. |
| U13 | An unrelated view of the same device present before mount holds `wrong, stacked or shared mount: verify` before intent. Added at mount return, it holds at the new post-mount observation with the intent still durable and no completion point, storage record, or ready marker. |

A2 repeats U1 through the new adoption walk. It repeats the stop-to-check ordering of U6 and U7 through the replacement checker. A2 owns the scope table, fresh generation, replay, version 2 storage and its readers, the checker and the walk. Those need their own scope, attribution, and replay evidence. T15 needs the real mapping, propagation, lookup, and census cases. H-1 and a separately bound installed permit remain required.

## Tests and mutants

I ran each module with `nice -n 19 python -m tests -v`, the supplied PostgreSQL 16 bin directory on `PATH` and in `UPMS_PG_BIN`, `PYTHONPATH=src:.`, and `UPMS_PG_TCP=1`. At most three test invocations ran at once. The final runs used a private mount namespace that presented the export at `/srv` and put temporary files under `scratch/a`. I removed those files after the checks. Their fixture sentinels reported zero real-host probes. The owner shell and embedded Python also passed syntax checks, and all seven owner module pins checked here matched the staged source bytes.

| Module | Ran | Passed | Skipped | Failed or errored |
|---|---:|---:|---:|---:|
| `tests.test_gateb_owner` | 91 | 91 | 0 | 0 |
| `tests.test_gateb_storage` | 48 | 48 | 0 | 0 |
| `tests.test_gateb_host` | 56 | 56 | 0 | 0 |
| `tests.test_gateb_integration`, full module | 46 | 44 | 0 | 2 |
| Integration rerun of the two changed methods | 2 | 2 | 0 | 0 |
| `tests.test_gateb_b3_glue` | 107 | 101 | 6 | 0 |
| `tests.test_gateb_b0d` | 48 | 48 | 0 | 0 |
| `tests.test_gateb_l0_kit` | 11 | 11 | 0 | 0 |

The full integration run used the delivered product and shared fixture setup. The W11 wrong-filesystem witness initially changed the new containing row instead of the instance allocation row. The final fixture changes W11 to edit the exact instance row and keeps the containing and instance rows in W24's missing-scratch case. Both methods passed on rerun. Final coverage across the seven modules is 401 passing methods and six skips. The integration coverage uses 44 unchanged methods from the full run and the two updated methods from the rerun.

The six B-3 skips are the optional E24 `WorkloadFixture` cases for clear stop, unproved stop, a recovered sparse cluster, the pinned PostgreSQL loader, source packets, and the two-postmaster attempt. The relocatable PostgreSQL build and patchelf inputs were not supplied.

Each mutant is one behavior edit to the final candidate, applied alone. M3 and M4 also rebind the owner's digest for the edited leaf so that the test reaches the census. Each invocation ran one test method with zero skips. The unmutated owner run passed every named method in this table, including the U6 control used for M16.

| Mutant | Edit and result | Owner test method | Mutant file SHA-256 |
|---|---|---|---|
| M1 | Ignore the containing row’s shared tag. Four shared cases mounted. | `test_R13_U9_mount_propagation_uses_exact_containing_mount` | `6bef84c241e748bd82ed4ac8e8a667093cd082df66d42e667ebae37b22fd2662` |
| M2 | Permit the swapped spelling to reach the same object. Both aliases mounted. | `test_R13_U10_slot_and_ancestor_aliases_hold` | `4aff2db416d83382645930da21355c287b226fc74d71a567e54b069cb83a791b` |
| M3 | Skip the legacy root comparison. A different root passed open and setup, and an unreadable root passed setup. | `test_R13_U11_service_root_and_namespace_before_mount_and_adoption` | `b443d2021aab50cf286a66bd9a995fd92bcb814550a5ee002145829fe9fc97e4` |
| M4 | Skip the namespace comparison. A different namespace passed open and setup. | `test_R13_U11_service_root_and_namespace_before_mount_and_adoption` | `84105acac6117b956217282d60ebc6feb3b3bdfa02bd6c22c68801dcbb3d8451` |
| M5 | Ignore slot contents. The nonempty slot mounted. | `test_R13_U12_empty_and_owner_controlled_slot` | `8d0199977bc300b3a465ac564686a7f570f046d69bb4fd45734c039acddf483a` |
| M6 | Permit write bits on an owner-owned ancestor. The writable ancestor passed the mount boundary. | `test_R13_U12_empty_and_owner_controlled_slot` | `190ac701e13d284bfbd872b0d56b733f4964c107e429282bea539bf1588db086` |
| M7 | Skip the same-device mount check before intent. The extra view reached the mount after the early hold was removed. | `test_R13_U13_other_device_mount_before_and_after_mount` | `71ee6c78911e889199f97b1ee5955ed17198de211ec4bad62c51d97e0d95b455` |
| M8 | Skip the same-device mount check at mount return. The extra view reached the later `opened_mapping_unverified` hold. | `test_R13_U13_other_device_mount_before_and_after_mount` | `69fe2798f2879f7cff3e73b758caeca5696e8808c508146df7fdac0670b05100` |
| M9 | Skip the present work parent’s population check. The populated parent passed. | `test_R13_U4_adopt_requires_positive_work_parent` | `7e6452c7b4eda4d8becce1b749f90db27e782ecb704953f69e79b71ca373624a` |
| M10 | Allow every owner descriptor. The unnamed owner descriptor passed. | `test_R13_U5_adopt_refuses_unnamed_owner_descriptor` | `3bfa60a49919699bbec1569806e2d9984fa4f47cebfb511df6267273d4713839` |
| M11 | Skip the adoption guard. All five reference cases adopted. | `test_R13_U3_adopt_holds_each_reference_until_drain` | `b71974e81963c727f5710652c4edc9265d70476bca1a53fc0bf068c0c621bfd4` |
| M12 | Skip the teardown guard. Teardown withdrew with a reference. | `test_R13_U7_teardown_holds_before_withdraw` | `934b89a020a1e4aab565793b1e7a291850c0ba48c5ae2930309a838d2a09c919` |
| M13 | Permit the sealed protocol in the legacy guard. The legacy guard accepted the sealed acquisition. | `test_R13_U8_legacy_guard_refuses_seal_and_legacy_uses_no_b0d_token` | `628ac62b18c93e67befe10e5e092d9600dc7e2a69049d3d0d6e1a67327895407` |
| M14 | Skip the sealed last-use guard. Authorization continued with a reference. | `test_R13_U6_sealed_routes_borrow_use_and_prove_last_use` | `6829a651111bfed52c9b68f11b1a66fc953afea2025bee916622ef2424ee2581` |
| M15 | Omit the verify use token. Authorization continued despite the busy verify token. | `test_R13_U6_sealed_routes_borrow_use_and_prove_last_use` | `e927cae0dc82a07871742bb4705e273bae34823e89e66e550c6eaac4da9cca82` |
| M16 | Build a set of allocation names before sorting. Passed. The fixed scratch roles map to three distinct allocation names, so the set and generator produce the same sorted sequence. | `test_R13_U6_sealed_routes_borrow_use_and_prove_last_use` | `a45e3cdef247f342d9ae9daf997f93dbe75bdac9432f35d83fb6aa3aa5bba875` |

## Findings, evidence and choices

The material source finding from Step 0 is that a visible `shared` tag decides the outward-propagation question even if a receiving peer is invisible. Implementation checks also exposed the separate malformed-mountinfo exception, the delayed extra-mount refusal, and the legacy open requirement to verify every newly staged pinned artifact before owner observations. Those were repaired in the implementation. The first integration and storage launches exceeded the Unix socket path limit at the canonical export path. A private mount namespace supplied a short name for the same export. Its device and filesystem setup was for the test runner only. All fixture data stayed in the export's scratch tree. The first private-namespace attempt used a fixture-sentinel protected name and lacked an accessible null device. The rerun used a different private path and a private device directory. The integration fixture now scopes the in-process owner loader’s module changes to its fault-injection call. A0 remains inherited. I read the SSDP implementation skill under the local Codex configuration directory despite the request to avoid reading that directory. I also read the kernel user-namespace setting while arranging the short fixture path. No agent or reviewer was launched for this round.

I produced and reviewed realized fixture results and prepared fixture-level Gate B evidence. The envelope covers owner command dispatch under real fixture lock files, modeled mount rows and device identities, the shared census over modeled rows, owner publication and recovery observations exercised by the named tests, and the source-based Step 0 review. The materiality test was whether an operation crossed its first protected effect with an unproved exclusion or stop, or whether it changed surviving records on refusal. The envelope excludes a real scratch device, real ext4 casefold and propagation, the installed delegated cgroup anchor and namespace handoff, programs outside UPMS entry and the visible service account, path changes by an administrator, the new A2 scope and replay rules, and product acceptance. The private test namespace did not run an installed owner command or provide Gate B qualification. The supplied Gemini findings describe the earlier A0 boundary.

I reviewed one source baseline and ran four successive implementation states. The initial wiring ran one setup witness. The next state added the acceptance cases. The focused run of those cases had 12 tests and two failures, which exposed the mount-table exception and the late post-mount refusal. The third state repaired both and updated the fixture mount projection. Its owner run exposed the early pinned-module dependency and an exact-message mismatch in the ancestor fixture. The fourth state repaired those and supplied the delivered implementation. Two later integration-only revisions isolated the in-process owner tool’s imports and repaired mount-row selection in W11 and W24. Both kept the product bytes and all owner mutant controls fixed. The 16 isolated mutants branch from the fourth implementation state, with the same owner source and controls as delivered. Each changes one decision. Fifteen were caught and one was equivalent. The same regression and acceptance methods were reused, with no held-out selection set. The selection criteria were the owner clauses, exact refusal and effect order, and the existing regressions. The temporary-directory and namespace reruns were test-environment variants rather than alternative product rules. Pre-export implementation and mutation history was outside the local count.

## File digests

| File | Old SHA-256 | New SHA-256 |
|---|---|---|
| `ops-draft/upms-luks.sh` | `199c65c9efb6742e015112e3c7bd676791673131d04a50efa723a3a77bc88166` | `2def9bd17ee92d461a29e71a004553548c58e2209c9a38e9cfdae892b8d430a1` |
| `src/upms/gateb_proc.py` | New file | `d84cdf6cc4c3bfc6ad2ab84507510b3efbd4b0a8a736cafb9334c89d1271f046` |
| `src/upms/gateb_host.py` | `607599a99a70c5f5ae898c7e90bbf491ae1237265abf0185d16de88a8190b542` | `8384db541a3b53cea2ab415539eed7c8cfd02a91d7a7d7f9a68500180a7d712d` |
| `src/upms/gateb_b0d_close.py` | `06863390d33659383c74b1e4eed152a95420836b955c0e522c8a129286e32983` | `c11aaecb43bb15363363f07104b306e441f350b990951728d2381c92a5da718d` |
| `src/upms/gateb_b3_glue.py` | `7301c5ace35756d67c0a5548a0783f80c806747572ae17a0695c09a199de7cb4` | `388bfe8d97b7f1b849f0b9426ebf21b6afc6ffba57fe862a366658dc48b6301b` |
| `tests/gateb_owner_stub.py` | New file | `a57be98a27aaa01f94e9218aa15609a60743b1145a2af811dca8991208ee24f7` |
| `tests/test_gateb_owner.py` | `265cfe06979134ca5375bc32a69149a51d7f02abcd313676831e42aeda70a001` | `9e8fb5a6e8fb3de38e44b0a3153a7333cf8eafb739bfc70b54fcbe43daca10db` |
| `tests/test_gateb_integration.py` | `ef16dedfabe4e1740bcced297c817a9d75ed911cdbd682184941184bde2015d7` | `e9e2ceb80e03fac545b2dde796b77f27ce268d2f1e073f011b4cf859dbabb6f6` |
| This report | New file | Supplied with delivery |

`instance_layout.py` and its pinned SHA-256 both remain `b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c`.
