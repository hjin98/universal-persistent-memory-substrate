# UPMS Gate B R13 r12 · Round A1 · Implementation review by Claude

21 December 2026 · SSDP 7.2.1 · D4 implementation review of commit `0e336929f8fd83c8e8d01979c0ee67344737b274` (parent `bd25158`)

A Claude agent (Opus 5.6) wrote this record. Codex wrote the code, so the review crosses model families for the code. Claude also wrote disposition r7 and Erratum 1, so nothing here is an independent opinion of those texts.

**Verdict: PASS with repairs.** No SERIOUS CHALLENGE. No High finding. The guards that exist hold before the effect they protect. Two routes reach their effects without the guard (F-A1-01, F-A1-02), one test module fails (F-A1-03), and several guards have no test that kills their removal (F-A1-04). These four block a fixture binding. None blocks the start of round A2. F-A1-05 and F-A1-06 block installed use, which stays held.

## 1. Inputs

| Input | SHA-256 |
|---|---|
| Disposition r7 | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| Erratum 1 | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| r12 amendment | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| Implementation report A1 r2 | `0f4799fd7eb0099bcd961b7fef32c3342680139e72fec73d50c6d7bee9a9f373` |
| `ops-draft/upms-luks.sh` | `2def9bd17ee92d461a29e71a004553548c58e2209c9a38e9cfdae892b8d430a1` |
| `src/upms/gateb_proc.py` | `d84cdf6cc4c3bfc6ad2ab84507510b3efbd4b0a8a736cafb9334c89d1271f046` |
| `src/upms/gateb_host.py` | `8384db541a3b53cea2ab415539eed7c8cfd02a91d7a7d7f9a68500180a7d712d` |
| `src/upms/gateb_b0d_close.py` | `c11aaecb43bb15363363f07104b306e441f350b990951728d2381c92a5da718d` |
| `src/upms/gateb_b3_glue.py` | `388bfe8d97b7f1b849f0b9426ebf21b6afc6ffba57fe862a366658dc48b6301b` |
| `tests/gateb_owner_stub.py` | `a57be98a27aaa01f94e9218aa15609a60743b1145a2af811dca8991208ee24f7` |
| `tests/test_gateb_owner.py` | `9e8fb5a6e8fb3de38e44b0a3153a7333cf8eafb739bfc70b54fcbe43daca10db` |
| `tests/test_gateb_integration.py` | `e9e2ceb80e03fac545b2dde796b77f27ce268d2f1e073f011b4cf859dbabb6f6` |

The eight source and test files were compared byte for byte with the commit.

## 2. Findings

Line numbers refer to the reviewed commit.

### F-A1-01 · Medium · Enrollment before the seal takes no last-use proof

`ops-draft/upms-luks.sh` 2018–2028 (`first_scope`) and 2030–2048 (`enroll`).

- **Rule.** r12 §8 binds `authorize` and `activate` to exclusive O, the scratch use exclusion, and "the last-use census showing no writer". R-2 calls the last-use proof "always required where r12 names it (§§7.2 and 8)". R-1 also needs the X-3 check wherever an operation relies on O.
- **Code.** Both functions guard only `if self.b0d is not None`. On an unsealed host the checker runs with no work-parent check, no census and no X-3 check. This route is live: U1 uses it to make its enrolled control.
- **Scenario, executed.** On an unsealed host with a modeled service descriptor into scratch, `authorize` publishes the enrollment as `pending`. The next `open` on the same state holds `scratch_last_use_unproved`. Separately, `authorize` also publishes with `populated 1` in the work parent and a service process in another root directory.
- **Reach.** Fixture only today. `enroll` refuses outside the STUB.
- **Repair.** In `first_scope`, call `legacy_last_use()` when `self.b0d is None`, and call `bind_scratch()` on that route. The alternative is to refuse unsealed enrollment, which needs another way to make U1's control. Add both actions to U3 and U4.

r7 §2 speaks of `authorize` and `activate` only under "After the seal". It does not say that they are refused before it. A one-line clarification there would help. I do not raise it as a challenge, because r12 §8 decides the case.

### F-A1-02 · Medium · A retried teardown closes and deletes without any proof

`ops-draft/upms-luks.sh` 2293–2325.

- **Rule.** R-1: an owner operation that relies on exclusive O and cannot establish the exclusion holds. A killed teardown releases O. The retry is a new acquisition and starts from no proof.
- **Code.** The guard is inside `if not self.state.get("teardown")`. After the `teardown-intent` record, a retry skips it and goes straight to unmount, close and deletion of the backing files.
- **Scenario, executed.** Kill teardown at `teardown-intent`. Add one service descriptor into scratch, or separately a service process in another mount namespace. The retry unmounts, closes, deletes all four backings and reports success. The control is a kill one step earlier, at `teardown-withdraw`: its retry holds `scratch_last_use_unproved` and passes after the drain.
- **Consequence.** On a real host the kernel would probably stop this: `umount` or `cryptsetup close` fails on a busy device. That is reasoned, not tested. The tool would then rely on a failed command in place of the proof, after a partial close.
- **Repair.** Run `bind_scratch()` and `legacy_last_use()` on every teardown entry before the first close, and release the pins as now. `scratch_devices` must skip an allocation whose backing the earlier attempt already removed. Otherwise `backing_stat` fails and a lawful retry never finishes (`test_W40a_never_enrolled_teardown_resumes_only_in_setup_boot` covers that case).

### F-A1-03 · Medium · The commit breaks a test module that the report does not list

`tests/test_gateb_enablement.py` 337.

- **Scenario, executed.** `test_W24a_automatic_policy_before_readiness_and_ordinary` fails with `target_allocation_unproved` where it expects `host_memory_policy_violated`. The test keeps row 0 of the modeled mount table as the instance row. The commit put the new containing row first, so the test now drops the instance row. The same edit was made for W24 in the integration module and was missed here.
- **Cause.** Test fixture only. With `[:2]` in place of `[0]`, the method passed. I restored the file afterwards. I did not run the parent commit.
- **Repair.** Make that edit, and run every module that uses the owner or integration fixture: `enablement`, `integration`, `owner`, `storage` and `routing`.

### F-A1-04 · Medium · Guards that no R13 acceptance test protects

r12 §17: "Each guard has a reachable single-edit mutant that a test kills." The mutants in §4 leave all 13 acceptance methods passing when the following is removed:

| Guard removed | Mutant |
|---|---|
| The `decompress` and `diag` use tokens | X1 |
| The adoption guard on the `setup` route | X2 |
| The X-3 check for `open` at a later boot | X3 |
| Reading the mount ID from the slot itself | X4 |
| Closing the scratch pins before the unmount | X5 |
| The owner check on directories above the slot | X6 |
| The digest check of the newly loaded modules | X7 |
| The root reference in the census, and the mount ID in the root comparison | X10, X13 |

The delivered code is correct in each of these cases; my own tests confirm X1 to X5 and X7. X5 matters most in practice, because an open pin would make every real unmount fail as busy. X8 and X9 (the rechecks of the acquisition and the use tokens) and X11 (the ext4 condition) also survive. The first two need a lock lost during the operation. The third is unreachable under the STUB.

**Repair.** Add a test for each row of the table. `tests/test_review_a1.py` in the review copy has usable ones for X1 to X5 and X7. For X4 and X13, let the STUB's `mount_id` depend on the directory. Explain X8, X9 and X11, or test them.

### F-A1-05 · Medium, installed use only · The work parent is looked for where it can never be

`ops-draft/upms-luks.sh` 1631–1639.

- **Rule.** R-2 accepts absence only as "positively absent under a verified parent directory". The B-0d contract places `upms-alloc` in the service account's delegated cgroup v2 subtree.
- **Code.** The guard looks for `upms-alloc` directly under the root directory. On an installed host that is `/upms-alloc`, which nothing creates. The check then passes always, also when the real parent is populated. After the seal the same wrong path is harmless, because there absence holds.
- **Scenario, executed on the fixture.** With `populated 1` in an `upms-alloc` below `sys/fs/cgroup`, adoption passes.
- **Reach.** Installed `setup` and `open` stop earlier, at the formatter binding (line 1027). The report names the cgroup anchor as not covered, but not that the check then passes.
- **Repair.** Outside the STUB, hold unless a cgroup anchor is bound. Name this with H-1 as a condition of any installed permit.

### F-A1-06 · Medium, installed use only · After a slot refusal, fixing the cause is not enough

`ops-draft/upms-luks.sh` 1381–1411.

- **Code.** The slot checks run after the mapping is open and formatted. A refusal leaves a mapping without a mount.
- **Scenario, executed.** `setup`, and separately `open` after a reboot, refuse with `scratch_slot_second_view` or with the nonempty-slot message. The operator does what the message says and runs the command again. It holds `unpublished_mapping_unverified`. The exits are teardown on a host that was never enrolled, or another reboot. By contrast, an X-3 refusal can be retried after its repair.
- **Consequence.** No data is at risk and the order that r7 requires is kept. The nonempty-slot case is older than this commit. Erratum 1 makes the refusal the normal result on any unprepared host, so an enrolled host would need a second reboot.
- **Repair.** Run the same slot checks once before `cryptsetup open`, and keep the present ones.

### F-A1-07 · Low · The staging instruction in the owner tool is out of date

`ops-draft/upms-luks.sh` 3–5 lists the protocol, lock, policy, storage and quota modules. `setup`, `open` and `teardown` now also need `gateb_b0d_lock`, `gateb_b0d_launch`, `gateb_b0d_close`, `gateb_proc` and `gateb_host`. A missing one refuses before any effect. **Repair:** update the comment.

### Note · Census on a busy account

The census requires two identical samples of every process of the service account. If that is a login account, ordinary process starts and ends, or a sandboxed desktop program, will hold the owner. This is the ratified census and fails closed. H-1 should mention it.

## 3. Routes

| Route | What must be proved, and before what | Result |
|---|---|---|
| Legacy `setup`, fresh | X-3 before the first backing or mapping. X-2a to X-2d before `mount_intent`, X-2d again after the mount. | Holds. Early exits (policy, configuration, history) come before any scratch effect. |
| Legacy `open`, later boot | The same. | Holds. No delivered test (X3). |
| `setup` or `open`, interrupted before readiness | X-3 on every run. X-2 before any new mount. The rest is r12 §6.2, round A2. | Holds. A second view of a mounted prefix holds. A live reference on a mounted prefix does not hold; R-3 leaves that to A2. |
| Adoption by `setup` or `open` | O, work parent, census, then the checks, then O again. | Holds. If the marker is missing the guard is skipped, and the route ends in `readiness is unavailable`. |
| Teardown, first run | The same, before withdrawal. Pins closed before the unmount. | Holds. |
| Teardown, retried after its intent | R-1 again. | **Missing**, F-A1-02. |
| `authorize`, `activate` before the seal | r12 §8. | **Missing**, F-A1-01. |
| `authorize`, `activate` after the seal | O and three use tokens before the first scratch observation, then parent, census, checker, token recheck. | Holds. The proof is repeated in `validate`. |
| `open`, `setup`, `teardown` after the seal | Refused before any use token or census. | Holds. |
| `status`, both routes | Unchanged, no adoption. | Holds. |

**How long the exclusion lasts.** O is held from acquisition to the end of the action. Child commands inherit the legacy lock, so a killed owner does not release it while a command runs. The use tokens are released after publication, after the pins and before O. The X-3 check of a fresh boot is one reading at the start, as r7 says.

**Erratum 1.** The code matches it: the row is found by the mount ID of the held slot, any `shared` tag holds, and nothing else is followed. The preparation is named in the message.

**ProcView move.** Compared by syntax tree with the parent commit. Ten of the twelve old methods are identical. `__init__` and `_observe_refs` differ only by the `match_root` option, which is off for the B-0d and B-3 users. `_root_identity` is new. The old import names still work.

**Module loading.** Bytes are hashed before they are executed. The synthetic `upms` package has an empty search path, so an unlisted import fails and does not load a file. A changed copy of each of the four new modules and of the STUB producer was refused before it ran.

## 4. Rows U1 to U13

"Real" means that the product code acted on real files, locks or parsers. "Model" means that the test stub supplied the fact. Every process census in these tests is a model: the stub writes the process rows, and it writes the owner's descriptors from the list of pins it is given. So no row shows that the pin list matches the owner's real descriptors.

| Row | Proved | Only modeled or not covered |
|---|---|---|
| U1 | Adoption with an absent and an empty parent; records unchanged. | The empty census. |
| U2 | Real wait on a real lock, no effect while waiting, recheck afterwards. | The reference. |
| U3 | The hold and the drain for descriptor, cwd, executable and mapping, through the real parser. | Device identity. The root case stops at X-3, so the root reference is not proved here (X10). |
| U4 | Populated, unreadable and substituted parent. | The parent's place on an installed host (F-A1-05). Substitution is tried only with a link. |
| U5 | An unlisted entry is refused. | The entry itself. See the note above. |
| U6 | Order, the busy `verify` token held by another process, and refusal before publication. | The other two tokens (X1). |
| U7 | First teardown holds before withdrawal. | The retry (F-A1-02), and the closing of the pins (X5). |
| U8 | The guard refuses a sealed acquisition; no B-0d directory appears before the seal. | The test calls the guard directly, since no command reaches it under the seal. |
| U9 | The rule on the `shared` tag, with the real table parser. | The choice of row. The stub gives every directory mount ID 1 (X4). |
| U10 | Real lookup of a swapped name that is a link to the slot or its parent. | Case-insensitive directories, names without letters, and the ext4 condition. |
| U11 | First `setup` and ready `open`. | The process rows, `open` at a later boot (X3), teardown, and the mount ID of the root (X13). |
| U12 | A nonempty slot, a writable slot and a writable ancestor on real directories. | An ancestor with another owner (X6). |
| U13 | The refusal before the intent and after the mount. | The mount table. |

U0 belongs to round A0 and was not reviewed.

My own tests ran the installed branches of the slot check on real directories. Ancestor ownership was substituted, because the directories above the copy belong to root. A real private ext4 slot passes, also with a name without letters. A swapped alias, a nonempty slot, a `shared` row and a slot on tmpfs each hold. The real census read the test process itself, with the root comparison on, and left no descriptor open.

## 5. Mutants

One edit each, applied to an overlay in which every other source file is the reviewed one. A changed `gateb_proc.py` had its pinned digest updated. "Delivered" is the 12 `test_R13_U*` methods plus the U2 method, 13 in all. I did not run the mutants against the rest of the owner module.

**Controls, unmutated through the same overlay:** delivered 13 of 13 passed; reviewer tests 17 of 17 passed (the eighteenth, for F-A1-05, was added later).

| Mutant | Edit | Delivered | Reviewer test | SHA-256 of the mutated file |
|---|---|---|---|---|
| X1 | Take only the `verify` use token | Survived | Killed | `eca411704decd2c7dccab1b25624ebf940d2a8b264921bb57b7f68d6791cea4b` |
| X2 | Guard adoption for `open` only | Survived | Killed | `6a59ce3d0548f811420701c7bdeb99110b3521792c7f92d62fbaf3556e44ef71` |
| X3 | X-3 check for `setup` only | Survived | Killed | `53a1003be7350e2a33d9281cc4fd3dfa174d3954bf41319b82b32a215d13ed8e` |
| X4 | Mount ID of the root directory, not the slot | Survived | Killed | `f490ed83ea1343086220de18ba5e960f7793a4061ba83345c7175356fbe2c9f3` |
| X5 | Keep the scratch pins open through the unmount | Survived | Killed | `7b9fc3fe226bf350acc42b71241cf443dbefb5c7c8794c6b573b7f64930296ac` |
| X6 | Ignore the owner of directories above the slot | Survived | None written | `97420bdb4b990d7457ba58106e1f72dce090c4eeba8843448427b3386acab8bc` |
| X7 | Skip the digest check of the new modules | Survived | Killed | `d57fe7b1047fba0c6c701c3aaea2313c48a21178109269aff2308382ca7ba9e3` |
| X8 | No recheck of O after adoption | Survived | None written | `78686c4803390fd1d96aa2eb14327b8ca68daf5a60c105e787d68cdc0ef28654` |
| X9 | No recheck of the use tokens | Survived | None written | `f5d4e3d02468ef05132986bb30955cb7d290ffdb14da5c44b85baaca22bc04d3` |
| X10 | No root reference in the census | Survived | None written | `06546f5db6d27cbcff0c94486131aa4dab8f3eae9d4d1a253a7609f6b4737b33` |
| X11 | No ext4 and ASCII condition | Survived | Killed | `78070ab79ab5b6a0247bb1ccf899476e514749eabf09d84156bd96b8425f802c` |
| X12 | Write `mount_intent` before the slot checks | Killed (U9, U10, U12) | Not needed | `9b159c45eb160afa26439b7a5ff7541e3cb00cf20d734561b1a93193e3e90b5f` |
| X13 | Compare roots without the mount ID | Survived | None written | `ea2df8cb2e220a500ffe814c8b314598f7bb19a363a15a15a6c45caafabc7ea0` |
| X14 | Teardown guard after the withdrawal | Killed (U7) | Not needed | `0819f6d2218dd6b5cab7c022ec698b99e4783910b7cb5b63eb6a45bd6c5842df` |

Fourteen mutants: two killed and twelve surviving the delivered acceptance methods. I chose them to look for gaps, so this ratio does not measure the suite. I did not repeat the report's 16. The B-3 module has its own test of the root reference, but X10 was not run against it.

## 6. Tests run

| Module | Ran | Passed | Skipped | Failed |
|---|---:|---:|---:|---:|
| `test_gateb_owner` | 91 | 91 | 0 | 0 |
| `test_gateb_storage` | 48 | 48 | 0 | 0 |
| `test_gateb_host` | 56 | 56 | 0 | 0 |
| `test_gateb_b0d` | 48 | 48 | 0 | 0 |
| `test_gateb_l0_kit` | 11 | 11 | 0 | 0 |
| `test_gateb_routing` | 66 | 66 | 0 | 0 |
| `test_gateb_b3_glue` | 107 | 101 | 6 | 0 |
| `test_gateb_enablement` | 14 | 13 | 0 | 1 (F-A1-03) |
| `test_gateb_b3_capacity` | 4 | 0 | 0 | 4 errors, see below |
| `test_gateb_integration` | 46 | 46 | 0 | 0 |
| Reviewer tests, `tests/test_review_a1.py` | 18 | 18 | 0 | 0 |

- The six skips are the optional workload cases that need a relocatable PostgreSQL build, as the report says.
- The four `b3_capacity` errors are failed PostgreSQL starts in the test setup. The module needs Unix sockets and this sandbox forbids them; a plain start failed with "could not create any Unix-domain sockets". This is a coverage limit, not a finding.
- Reviewer tests F-A1-01, -02, -05 and -06 pass when the defect is present. They need inverting after the repairs. `test_review_a1.py`: SHA-256 `5deab095ba724cc48f297f7c20dd2a24f3fb84dc67d8e76f122e9fe2c1814c97`.
- Two reviewer tests failed at first because of my own mistakes (a core limit, and an assumption about the sandbox's mounts), and one because it repeated `setup` on fixture remains. I corrected the tests, not the product.

## 7. Not examined

- Any real scratch device, mount, propagation, case-insensitive directory, or second mount namespace or root. These belong with T15.
- Installed use: the cgroup anchor, the handoff H-1, and the unit.
- r12 §§4 to 9 (round A2), and round A0 with row U0.
- The full suite, the parent commit's test results, and `tests/gateb_staging.py`, which needs Git.
- The report's 16 mutants and its earlier implementation states.
- Whether Erratum 1 and r7 are right, as an independent question.

## 8. What the repairs must show

1. F-A1-01 and F-A1-02: each new guard with its control, its hold and its drain, and the W40a retry after a removed backing still passing.
2. F-A1-03: `test_gateb_enablement` complete and passing.
3. F-A1-04: X1 to X7, X10 and X13 killed.
4. New digests for every changed pinned file.

F-A1-01 and F-A1-02 lie in functions that A2 changes. They can be repaired first or as the opening step of A2, but not left until after it.
