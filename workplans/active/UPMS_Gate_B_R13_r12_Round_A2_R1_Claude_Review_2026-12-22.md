# UPMS Gate B R13 r12 · Round A2, repairs R1 · Claude review

22 December 2026 · SSDP 7.2.1 · D4 implementation review of commit `7a60231` against `cdfc118`

A Claude review agent (Opus 5.6, `claude-opus-5-6`) wrote this record. Codex (GPT-6.2 Sol) wrote the code, so the review crosses model families for the code. Claude agents wrote the findings that this round answers, and drafted r12. This is not an independent opinion of those.

## 1. Verdict

**Round A2 with these repairs, for fixture binding: PASS with repairs.** The product code is right in every case I ran. No High or Medium finding. No SERIOUS CHALLENGE.

- **Before binding, tests only:** F-A2R1-01, F-A2R1-02 and the byte-charge row of F-A2R1-03. They need a few added cases in tests that already exist. A short check of those cases is enough. I see no need for another full review.
- **Can wait:** the rest of F-A2R1-03 (until part B), F-A2R1-04 and F-A2R1-05.
- **Installed holds:** none is weakened.

## 2. Findings

### F-A2R1-01 · Low · No test covers the new teardown refusal on a retry

- **Place.** `ops-draft/upms-luks.sh` 2638 to 2647. The test is `test_teardown_holds_unrecorded_backing_before_any_effect`.
- **What was asked.** F-R2L2-01 asked for a test "on the first run and on a retry". The delivered test has a retry of `setup`, not of `teardown`.
- **Case, run.** I changed the check to skip when `teardown` is already latched. The new test, the two A8 tests and the 12 owner tests with "teardown" in their name all passed.
- **Delivered code, run.** For each of the four names I latched a teardown, killed it, and put an unrecorded file at the name. The retry refused, and every record and backing was unchanged. After I removed the file, teardown finished.
- **Why it matters.** Without the check, a latched retry reaches the deletion loop, which removes earlier backings before it meets the unproved one (by reading). With this code the state needs a file placed after the latch, or a latch written by an older copy of the tool.
- **Smallest repair.** Add that sequence to the test for one name.

### F-A2R1-02 · Low · Several repaired guards are tested for one role or scope only

This is the pattern of F-A2-01 in smaller places. Each edit below was run alone and survived the tests I selected for it.

| Edit | Place, and what the tests change |
|---|---|
| Adoption checks the mount root (names, `lost+found`, nonce) of `verify` only | `ops-draft/upms-luks.sh` 2290. The new test uses `verify` only. |
| Replay checks the mount root of `verify` only | 1728. A3 changes only the first role. |
| The walk applies the name rule to `scope-anchor` only | 2293. The new test renames an entry only there. |
| The S3 comparison with the S2 charge covers only the first scope of each role | 1640. Only `scope-anchor` is changed. |
| The host readiness check reads the `diag` scope only | `src/upms/gateb_host.py` 855. Only `diag` is changed. |

- **Delivered code, run.** An entry in `lost+found` and an extra root name held adoption in all three roles. In all seven scopes, 12 names and types passed or held exactly as the §4.2 table says.
- **Smallest repair.** Loop the root cases over the three roles for adoption and for one replay edge. Loop one wrong name over the seven scopes. For S3 and the host readiness check, add one case in another scope.

### F-A2R1-03 · Low, older than this round · More guards without a killing test

I found these while checking the 18 rows. The earlier review did not list them. Each edit survived.

| Edit | Rule | When |
|---|---|---|
| Adoption compares only the inode count, not the bytes | r12 §7.2 step 7; A10 "an unattributed charge holds" | Before binding |
| The walk never accepts a copy form, or accepts one of the wrong type | r12 §7.2 step 8 | With part B |
| The inventory accepts an option (a) directory, or a socket directory, in any scope (`src/upms/gateb_recovery.py` 275 and 277) | r2 §4.2 | With part B |

- **Delivered code, run.** One extra block held adoption in all seven scopes. A lawful copy form passed, and one of the wrong type or in the wrong scope held. In the inventory each fixed directory passed only in its own scope.
- **Smallest repair before binding.** Run the adoption case once with `used-block`. It exists in `change_scope`.

### F-A2R1-04 · Low · installed use only · The mount-ID reader can still end in a traceback

- **Place.** `ops-draft/upms-luks.sh` 1283 to 1286. By reading only.
- **Case.** On an installed host `mount_id` calls the host module, which raises `HostUnknown` for a malformed kernel reply. That is a `RuntimeError`. Replay, adoption and the last handler do not catch it. This is the case of F-A2-05 at a second reader, and the new shared root check adds two such calls to adoption. It still fails closed.
- **Smallest repair.** Turn `HostUnknown` into `ValueError` inside `mount_id`, as `scratch_uuid` does now.

### F-A2R1-05 · Low · report · Two limits of the backing repair are not stated

- The report does not say that a teardown retry has no test (F-A2R1-01).
- It says that after the file is removed "direct teardown and a separate setup retry" finish. That holds in the same boot. After a reboot only `setup` finishes, and `teardown` first refuses `held: teardown requires the setup boot`. I ran this for all four names. After that `setup`, `teardown` finishes too.
- **Repair.** Put both in the binding record and in the operator procedure.

## 3. Answers

**1. Does each repair do what was asked?**

| Finding | Result |
|---|---|
| F-A2-01 | Repaired. All seven scopes are changed at both replay edges, in adoption, in the teardown checker and in `status`. |
| F-A2-02 | 18 rows, below. Repaired, with the narrow coverage of F-A2R1-02. |
| F-A2-03 | Repaired. |
| F-A2-04 | Repaired. One duplicate check stays; see answer 7. |
| F-A2-05 | Repaired at the call it named. See F-A2R1-04. |
| F-R2L2-01 | Code repaired. The test lacks the retry. |

The 18 rows of F-A2-02. "Ran" means that I ran an edit for that row. The others I judged by reading the test and the report's own result.

| Row | Result |
|---|---|
| Sync before the walk | Covered for all three roles. Read. |
| Name rule at each scope root | Covered at one scope. Ran. F-A2R1-02 |
| Directory link count | Covered. Ran. |
| Root growth bound | Covered, upper side. The lower side cannot happen in practice, because the root does not shrink. Ran the lower side. |
| The scope's own charge after the sync | Covered at one scope. Ran. F-A2R1-02 |
| Inode bound against the physical total | Covered. Read. |
| Order of the counts | Covered. Ran the inode half. |
| Row owner and group | Covered. Ran. |
| `root_bytes` above zero | Covered. Read. |
| Inode and inode generation range | Covered at both ends. Read. |
| Mode | Covered. Read. |
| Same object as the held pin | Covered. The mount-ID half is redundant: `open_scope` already compares each pin with the same root. Ran. |
| Scope reads in host readiness | Covered for `diag`. Ran. F-A2R1-02 |
| Copy form at the mount root | Covered. Ran. |
| Copy form inside a scope | Covered. Read. |
| Content check of `anchor-data` and `archive-selection` | The mode half is covered (read). The device half is an exact repeat of a check in `instance_layout.lookup`, as the report says. Ran. |
| Expected copy on a scratch root | Covered by its exact reason. Read. |
| Status check before the last WAL boundary | Covered. Ran. |

**2. The shared mount-root check.** Right for replay and for adoption.

- **Replay** refuses both nonce names, as r12 §6.2 requires. No nonce can exist before readiness.
- **Adoption** passes each prefix that the publisher can leave: no nonce, an empty, partial or full temporary, and a full final file. The final name appears only by a rename of a full temporary, so exactly 32 bytes is right.
- **Lawful host refused:** I found none.
- **Unlawful host passed:** it does not check three nonce properties. I ran each, and adoption passed in all three roles: both names present at once, mode 0666, and a foreign project ID on the nonce. This is not a finding. F-A2-03 did not ask for it, and r12 §7.2 attributes only scope charges. A nonce charged to a scope's project would break that scope's charge comparison. The publisher and the model still refuse the first two before a nonce is used (by reading). I found no later check of the project ID.
- A mount on top of a nonce name is refused earlier, by the mount table check in `scratch_root` (by reading).

**3. Teardown with an unrecorded backing.** It refuses before any effect on the first run and on a retry. The way out works for each allocation:

| State, run for each of the four names | Before the file is removed | After it is removed |
|---|---|---|
| Killed `setup`, same boot | `teardown` refuses, nothing changes | `teardown` finishes; or `setup`, then `teardown` (the delivered test) |
| Killed `setup`, then a reboot | Both refuse | `setup` finishes, then `teardown`. `teardown` alone refuses. |
| Latched teardown, same boot | `teardown` refuses, nothing changes | `teardown` finishes |

- A directory, a FIFO and a foreign file at the name of a later allocation are refused in the same way. I ran this for `diag`.
- A recorded backing that was replaced or is missing also refuses before the latch. I ran this for the three scratch names.
- **Still not covered.** A teardown latched before a reboot stays held, as the earlier review recorded. The tool cannot tell a file it made from one placed there, so a person must check it before removal. That removal is not ratified as a procedure. The order of steps is right under 0.42 §B7.5, which asks for positive proof.

**4. The removals.** No change in behavior that I could find.

- The owner tool's copy-name pattern is the same string as before. I compared the two. It is now built when the modules are loaded, which is before any use.
- The other two patterns have the same matches. The number of groups that recovery reads is unchanged.
- Nothing in `src`, the owner tool, the tests, `tools` or `probes` still names the removed reader or the growth field. All 14 pins match their files. No pinned module imports the changed `gateb_recovery` or `gateb_b3_workload`.
- The untrusted-manifest test now goes through `check_readiness`, which is the reader in use. It proves more than before.
- The option (a) test now patches the shared constant. It still shows that a different digest refuses.

**5. Do the tests fail when the guard is removed?** For a whole guard, yes. Section 4 lists the partial edits that survive.

**6. The report's claims.** Right, with the gaps in F-A2R1-05. The module table has 87 rows and adds up to 2646 tests, 8 skips and 4 expected failures. The edits in its table add up to 48, plus the equivalent one. I ran that one, and it also survived here. The delivered and ratified file digests I checked are right. I did not repeat its full regression or all its edits.

**7. Needless code.** Two small things, and neither blocks.

- The device comparison in `_check_postgres_scratch` repeats `lookup` on the same result. The report says so and leaves it. Remove it when the file is next opened.
- The teardown checker keeps its own root-name and `lost+found` rules. It has more conditions and other reasons, so I accept the report's explanation.

## 4. Edits I ran

30 single edits, each alone in a small private copy, with the owner tool's pins updated. 18 are my own. 12 repeat edits from the report. "Survived" means that all selected tests passed, not the whole suite. In these copies I removed the socket case from the A10/T7 test, because my sandbox blocks it. That control passed (14 tests).

| Result | Edits |
|---|---|
| Caught, 12 | **Mine:** move the backing check behind the teardown latch. **Repeats:** drop the S3 charge comparison; drop the directory link count; drop the exit-status check; drop the account comparison; admit a copy at the mount root; drop the inode-counter order; drop the final nonce length; drop the UUID mapping; drop the nonce type; allow a nonce in replay; drop the socket-sidecar name check |
| Survived, gap, 11 | F-A2R1-01: 1. F-A2R1-02: 5. F-A2R1-03: 5 |
| Survived, redundant or equal, 7 | Lower growth bound; mount-ID half of the held-pin check; device half of the content check; scope owner against root owner in the host reader (the private rows and `open_scope` cover it); backing check only for the name in `allocating` (`setup` refuses the other case itself); only the first nonce name checked when both exist (the publisher cannot make both); the report's equivalent edit |

The two placement edits of F-A2R1-03 ran against `test_gateb_recovery` and selected A2 tests. By searching, I found no other test that puts one of these directories in a wrong scope.

## 5. Tests run

All runs used TCP and the delivered source, with at most two test processes at a time.

| Module | Ran | Result |
|---|---:|---|
| `test_gateb_scope_a2` | 30 | 28 passed. 2 tests failed (9 errors): both A10 tests open a Unix socket, which my sandbox blocks. |
| `test_gateb_owner` | 110 | Passed |
| `test_gateb_integration` | 47 | Passed |
| `test_gateb_upgrade` | 55 | Passed |
| `test_gateb_host` | 56 | Passed |
| `test_gateb_recovery` | 27 | Passed |
| `test_gateb_storage` | 48 | Passed |
| `test_gateb_routing` | 67 | Passed |
| `test_gateb_b3_glue` | 109 | 103 passed, 6 skipped |
| `test_gateb_enablement` | 14 | Passed |
| `test_gateb_adapter` | 44 | Passed |
| `test_gateb_nonce` | 24 | Passed |
| `test_gateb_ledger` | 19 | Passed |
| `test_gateb_l0_kit` | 11 | Passed |
| `test_gateb_lock` | 8 | Passed |
| `test_gateb_layout` | 7 | Passed |
| `test_archive_ops` | 32 | Passed |
| **Total** | **708** | **700 passed, 6 skipped, 2 failed because of the blocked socket** |

- My own probes: 6 tests, all finished. They cover the teardown states, the adoption roots, and 12 names in each scope for the walk and, on `verify`, for the inventory.
- By mistake my first probe module also loaded the whole A2 module. I stopped that run after the four probes had finished. I also ran 24 integration tests a second time in a separate run while the whole module was slow. They passed and are not counted.
- My first queue of edits had a faulty setup step and ran no tests. I fixed it and started again. A first run of one placement edit met the blocked socket. I ran it again without the socket, and the table has that result.

## 6. Inputs

| File | SHA-256 |
|---|---|
| `review-evidence/product.diff` | `8db1ba3beb8fa45727ed82b783533497c548e1f4517dff5f96921278e49de8b6` |
| `review-evidence/tests.diff` | `70bd470583fde9e0f23a76135dca32b1f22454d3975007ea7db9af59e2838bf4` |
| `ops-draft/upms-luks.sh` | `7405abe1bc81cada467f4733c8490129367232c7e5d10e47d12224702479c37e` |
| `src/upms/gateb_b3_workload.py` | `8e028ea74979f7d009d8406931bc5dd0852d5debb061f5eac04c70420c13b4d4` |
| `src/upms/gateb_host.py` | `93509f94778c353b38fd6f602b9f707aa66324e9d0fd4cfb2cff026d18da5673` |
| `src/upms/gateb_recovery.py` | `af9a9538631d432f6470c6198f71cd1eaa4381f5a6b11528a3f45725b5abfb81` |
| `src/upms/gateb_scratch.py` | `5e61c1e5d202b27f3df7fb724a188fe49a12f1b62ebbb733721f2c758f9ae62f` |
| `src/upms/gateb_storage.py` | `a79337229a726f569946e66498330e52dc847430605d89c39283f877e1537d36` |
| `src/upms/gateb_project_quota.py` | `b6571324f1cad8a4a9f4d5e0f3a01119eba6f89f92001960923f4b96706cbab4` |
| `src/upms/gateb_nonce.py` | `d5dc0bca8dada980883168c75e76339c8b1092e7303f59c6c79123e61ab17b26` |
| `src/upms/instance_layout.py` | `b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c` |
| `src/upms/archive.py` | `724f1349880c7692ff6214a82255f332e367f1ab422d5ec7e908abe39c61b3be` |
| `tests/test_gateb_b3_glue.py` | `2c50ff51cfdfa95cc310ff3b3a190bd7fa956ec14e573aaab39d3a16ad892d51` |
| `tests/test_gateb_host.py` | `21b890896f9b3152e729068ab2c8b72465079da3daaf541f5c9489d4fcddcfca` |
| `tests/test_gateb_recovery.py` | `a6fcabe6ac4b856158ae1036327eb00b67db1bbada1c55a94af70cbc10e16dca` |
| `tests/test_gateb_routing.py` | `720188812d5c4401e2c7425c9bacaba6237e081c0d03b7cc4eb766f38800f8b1` |
| `tests/test_gateb_scope_a2.py` | `41acb2306a7411b1c55a7ccefd47882af0044de6180746395a666a11b2445236` |
| `tests/gateb_owner_stub.py` | `77a32c463c1da9f06de63d499ef62a1b09ac03a1cd3eb3d6e852cc1b4afc8c4b` |
| `tests/gateb_quota_stub.py` | `ddbdef6d509bc30b205763d321935aee1cef1bd0dcf7a0d5c74aa8b989df9b1d` |
| Implementation report A2 R1 | `b92345c0cc085a1986d1a0af93adeefd4ae33dc787b9a588c7c9120470d93013` |
| A2 review | `990b739c334c524860494b6c4e41ca41a98e88ad3f02dddbf70f244af37e5a52` |
| A1 R2 and L2 review | `6863e7c480144ca8e5b15c3a0d08f9e15e6e070461feb7961464a157a97c533c` |
| R13 amendment r12 | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| r2 draft, for the text r12 carries | `4b239f12845b2647c6d51ac625e930dc3b78570c8cdeae185929e06c6f968ecc` |
| r12 owner ratification | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| 0.42 allocations contract | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

## 7. Not examined

- A real kernel quota, ext4, device mapper, mount, reboot, power loss or installed use. The fixture shows control flow only. The installed branch that calls the UUID reader does not run in the fixture. The new test calls the reader directly.
- The two socket tests on delivered source, except the other kinds of the A10/T7 test in an edited copy.
- `test_gateb_b3_capacity`, `test_gateb_b0d`, `test_gateb_protocol`, the two classifier modules, and the report's modules outside Gate B, except `test_archive_ops`.
- Codex's logs, which were not in the folder. Part B.

## 8. Closing questions

- **Material findings.** F-A2R1-01 to F-A2R1-05, all Low. I launched no agents and no other models.
- **Realized results and null envelope.** Yes. I produced and reviewed fixture results, and this review is evidence for a gate decision. I examined the diff, its callers, the root check, the walk, the teardown path, the inventory, the pins, the changed tests and the clauses named above. Section 7 lists the material areas I did not examine. No scientific results were involved.
- **Variants.** Yes. One product candidate was reviewed. The 30 single edits and the probes are test edits and never candidates. I chose them for guards that the round repairs, mainly where a test changes only one role or scope. I added the second group of probes after I saw survivors, to check the delivered code. Nothing was tuned to a result.
- **Recorded tensions.** I searched the Gate B records in the active workplans for "SERIOUS CHALLENGE", the challenge IDs, the backing refusals and the allocation intent. Found: SC-R13A-1 (answered by r7), SC-R13A1-1 (answered by Erratum 1), and the backing challenge in the A1 R2 report, which the last review classed as a code defect and this round repairs. The B0b reviews already record the `setup` side of the same cut as a tested hold. The B-3 glue reviews carry SC-R4-1 and SC-R5-INIT, which this round does not touch. I found no recorded tension that contradicts the clauses I relied on. I did not reach archived workplans, the Git host's issues, owner conversations or other agents' private notes.
