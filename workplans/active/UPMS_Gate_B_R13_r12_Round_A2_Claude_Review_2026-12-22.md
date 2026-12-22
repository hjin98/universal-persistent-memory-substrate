# UPMS Gate B R13 r12 · Round A2 · Claude review of the implementation

**Date** 22 December 2026 · **Protocol** SSDP 7.2.1 · **Written by** Claude (Anthropic, Opus 5.6), a review subagent. Codex (GPT-6.2 Sol) wrote the code, so this review crosses model families. I did not write r12, r7 or any code under review.

**Subject.** Commit `4b9ca08` against `3f91e35`: scratch scope table, fresh generation S1 to S5, replay before S6 and S7, storage record version 2, the setup checker and the adoption walk.

## 1. Verdict

**Fixture binding: PASS with repairs.** I found no wrong verdict, no early readiness and no weakened installed hold in the product code. No SERIOUS CHALLENGE. No High finding. The repairs before binding change tests only:

- F-A2-01 (Medium): the tests change only one scope of one role, so the loops over the other six scopes are not witnessed.
- F-A2-02 (Low): 18 more required guards can be removed without a test noticing.
- The open finding F-A1R1-01 now also covers four of the new A2 tests (section 6).

**Installed use:** still held by the existing holds. Nothing here lifts one.

## 2. Inputs

| Input | SHA-256 |
|---|---|
| r12 amendment | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| r2 draft, for the text r12 carries (§§4.2 to 4.4, 5.2, 6, 9 to 13) | `4b239f12845b2647c6d51ac625e930dc3b78570c8cdeae185929e06c6f968ecc` |
| r12 owner ratification | `6bfa80dd8a43203e5cdfb2b788934d9cc1494acc495bb63a4783ab05f28881d6` |
| r12 Sol review | `755dca7c75ea3d45da5b98fbb262ad82c05fb6ae91b3da70837c5f5d6bd93fab` |
| Scratch use disposition r7 | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| r7 Erratum 1 | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| Owner endorsement of r7 | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |
| A2 implementation report | `f050d6e03fc8dbd8d23b042907b2df24f06c8145ea88df8959a5b26709f366c7` |
| A1 R1 Claude recheck | `45036eda3a087773668a67299113a2db341b4661a7c4e7a78a85fc1fc3d8cc7e` |
| `ops-draft/upms-luks.sh` | `d41b03233794380bfd2848493c58762b3c65acca5757354e54dea02a4556738a` |
| `src/upms/gateb_scratch.py` | `ac791a51425d65cf46662e27c447b6ad10a39da6e899b227fe8537eedf8220fa` |
| `src/upms/gateb_storage.py` | `a79337229a726f569946e66498330e52dc847430605d89c39283f877e1537d36` |
| `src/upms/gateb_project_quota.py` | `b6571324f1cad8a4a9f4d5e0f3a01119eba6f89f92001960923f4b96706cbab4` |
| `src/upms/gateb_host.py` | `aa49da9f2b4a77617edbfda3ede78324145a25e2d2ccd4fbcc7a5e4d71f8cee0` |
| `src/upms/gateb_lock.py` | `f0a88fb437734c700c6b04c7489ea87f984a3ebf10f378499d5cb97d29eae13e` |
| `src/upms/gateb_recovery.py` | `39a96316a1710d956010d7fc72f38865037c97f521933a3c396571257c358652` |
| `src/upms/gateb_entry.py` | `4295b0b441ad3c7d0c6a07f8f3ffc2ccef8d621d0c3126da0522eee50ab8c1b1` |
| `src/upms/gateb_b3_capacity.py` | `b9c68ce5034252bc1d4434f94ebbc3aab76ad54d5fd46f14cc4b68ec74d6695f` |
| `src/upms/archive.py` | `724f1349880c7692ff6214a82255f332e367f1ab422d5ec7e908abe39c61b3be` |
| `tests/test_gateb_scope_a2.py` | `f3d1c7e8aa8de5f0a124012cae9a69fcdac4812358609fd517f89b6ac34acf97` |
| `tests/gateb_owner_stub.py` | `77a32c463c1da9f06de63d499ef62a1b09ac03a1cd3eb3d6e852cc1b4afc8c4b` |
| `tests/gateb_quota_stub.py` | `ddbdef6d509bc30b205763d321935aee1cef1bd0dcf7a0d5c74aa8b989df9b1d` |
| `review-evidence/product.diff` | `c8cc002e9ea49e61879e81767d4f0c778a54e68317d4f0820873ac65a688b96d` |
| `review-evidence/tests.diff` | `56d4aa6dc4c8568335ec4f457d3cc539c2ef9693f66c08aee92775d08eb950b6` |

All 22 changed files in the copy equal `4b9ca08`. Every file digest and every linked input digest in the A2 report is right.

## 3. Clause by clause

Line numbers without a file name are in `ops-draft/upms-luks.sh`. "Holds" means that the code does what the text says.

| Clause | Result | Where and why |
|---|---|---|
| §4.1, O-11: one table | Holds | `gateb_scratch.SCOPES` equals the r12 table in every value. The owner tool loads it by digest. Small duplicates: F-A2-04. The part B consumers do not import it yet. |
| §4.2: names at each root | Holds for replay, checker and scope roots. Adoption checks only the names at the mount root: F-A2-03. | 1700, 2494, 2254 |
| §5: WAL limits | Holds in the phase functions: 288 MiB and 384 inodes when admitted, 384 MiB and 512 in the stop tail, the four verifier terms and the 512 MiB / 2,048 envelope. A stop-tail failure is added as a note, so the first error stays. | The sampler still counts only visible WAL files. The report says so, and r12 gives that to its own D4 successor. |
| §6.1 S1 to S3, O-10 | Holds, in the ratified order. Policy is read before each tag and each limit write. Sync order: scopes, root, project quota, file system, then a second readback. | 1584 to 1650 |
| §6.1 S4 | Holds. State is written to a temporary, synced, renamed, its parent synced, then read back. The rows carry boot, number, file system and device. | 743, 749, 1554 |
| §6.1 S5, O-9, I-5 | Holds. The journal recovery is unchanged. | 2089 on; `load` |
| §6.2, I-2, O-4: replay before S6 and S7 | Holds. Both edges check names, empty `lost+found`, identity, accounting, enforcement, all four limits and usage. S7 also needs equal version 2 bytes. | 1700, 2144 |
| I-3: old storage file | Holds. It is accepted only if private history gives exactly the same bytes, or it already equals the current record. | 1725 |
| §6.3: exits | Holds. Unproved rows hold in the same boot. A later boot retires the generation as `restart`. No path retags or resets. | My probe, section 5 |
| §7.1 | Holds. Any entry or extra charge before readiness holds. | 1659 |
| §7.2, I-6, O-14: adoption | Holds. Last use, sync, no-follow walk, type, identity, project, mount, links, names, charge. A failure leaves the marker and ordinary entry alone. | 2254, 2272 |
| §8, O-6, O-7: checker | Holds. It uses the project view and never the privileged quota read. Enrollment order is last use, record and join, checker, then `validate`. | 2308, 2494, 2591 |
| §9.1, §9.2: grammar and join | Holds. Exact keys, canonical bytes, exact private and public equality. | `gateb_storage.py`; 2240 |
| §9.3, §9.4, O-5: readers | Holds. Only version 2 is read. See the note on an absent record in section 5, question 3. | `gateb_host.py` 505 to 575, 882 to 902 |
| §9.5: identity | Holds. Inode, inode generation, project, flag, owner, mode, device and mount ID are compared on descriptors. | `gateb_project_quota.py` |
| r7 D-3 order, Erratum 1 | Holds. A2 does not change the shared-mount hold or the slot check. | 1393, 1829, 1866 |
| C1 to C4, C6, A1 to A4, A7, A8, T3a, T3b, T6 | Witnessed in the fixture, with the limits of F-A2-01 and F-A2-02. | Section 7 |
| C5 | Witnessed by `DispositionHost`. It ran in the integration module. | Section 7 |
| A10, T7 | Every kind except the socket passed here. The two tests that bind a socket cannot run in my sandbox. | Section 7 |
| T4, T5, T8 | Partly, as the report says: no full read trace through the supervisor, and scoped copies are part B. | |

## 4. Findings

### F-A2-01 · Medium · blocks fixture binding · The scope tests change only the first scope of the first role

- **Place.** `tests/test_gateb_scope_a2.py` 306 to 335: `change_scope` always takes the first role and its first scope. A3, A8 and the adoption test use it, or name the same scope.
- **Failing case, executed.** Each of these single edits leaves the selected tests passing:
  - the replay looks at `verify` only, or only at the first scope of each role;
  - the adoption walk looks at `verify` only, or only at the first scope of each role;
  - `status` reads the project view of the first scope only.
- **What it means.** If a later change drops six of the seven scopes from the replay or the walk, readiness could be published or adopted over a dirty scope, and the suite would stay green. r12 §17 asks for a killing test for each guard. The report's mutant table does not contain these edits.
- **The delivered code is right, executed.** I put an entry, one extra block and one extra inode into each of the seven scopes. Teardown and same-boot `open` held each time, and `status` said `unproved` for a changed inode generation in each. I also put an entry and an extra inode into each scope at both replay edges in `setup`: 28 cases, all held, with no marker written.
- **Smallest repair.** Give `change_scope` a role and scope, and run one cheap condition over all seven scopes for the replay (both edges), the adoption walk and `status`.

### F-A2-02 · Low · blocks fixture binding under r12 §17 · 18 more required guards have no killing test

Each edit was executed alone and survived. By reading, the guard is right in the delivered code.

| Guard removed | Rule |
|---|---|
| Sync before the adoption walk | §7.2 step 2 |
| Name rule at each scope root in the walk. Delivered code holds a wrong name, wrong type and wrong scope (executed). | §7.2 step 8 |
| Directory link count in the walk | §7.2 step 4 |
| Root growth bound; the scope's own charge after the sync | §6.1 S2, S3 |
| Inode bound against the physical total; the order of free, available and total counts | §9.4 |
| Row owner and group; `root_bytes` above zero; inode and inode generation range; mode | §9.1 |
| Same object as the held pin in the checker, for enrollment | §8 |
| Scope reads in the host's readiness check | §9.3 |
| In the scope inventory: a copy form at the mount root; a copy form inside a scope (executed: delivered code holds); the content check of `anchor-data` and `archive-selection`; an expected copy on a scratch root | §14, O-3 |
| The status check before the last WAL boundary in `archive.py` 1250 | §5 |

**Smallest repair.** One negative for each row, or a stated reason why a second guard makes it redundant, as §17 allows. The syncing call can be checked by a trace, as the S3 test already does.

### F-A2-03 · Low · does not block fixture binding · Adoption accepts a mount root that the other checks refuse

- **Place.** `adopt_scratch`, 2254 to 2269. It compares only the names at the mount root.
- **Case, executed.** After a valid `setup`, each of these let `open` succeed: a file inside `lost+found`; `lost+found` replaced by a symbolic link; `.upms-nonce` as a symbolic link, a non-empty directory or a 1 MB file. `status` said `current` in the case I read it (the file inside `lost+found`).
- **Rule.** The carried r2 §4.2 says `lost+found` is empty. §4.3 says the nonce is 32 bytes. §7.2 itself walks only the scopes, so the walk obeys its own text, and no scope charge is missed. The replay, the checker and the ordinary inventory do look inside `lost+found`.
- **Smallest repair.** Move the replay's `lost+found` check into a helper and call it here. Require a nonce name to be a regular file with one link and at most 32 bytes.

### F-A2-04 · Low · does not block · Duplicate rules and dead lines

By reading:
- `gateb_recovery.py` 146: a comment is cut in half, directly above `def _classify`.
- The option (a) decision digest is a constant in `gateb_scratch.py`, and is then compared with its own literal copy in `gateb_recovery.py` 152 and in the owner tool 2283. One comparison with the bound value is enough.
- The copy-name pattern now has four copies: `gateb_scratch.py` 7, `gateb_recovery.py` 37, `gateb_b3_workload.py` 241, owner tool 44.
- `scope_root_growth` (1655) is stored and never read.
- `gateb_host.read_manifest` and the size-limited branch of `_owner_file` have no caller in `src`. They repeat `gateb_lock.read_owner_file`.

**Smallest repair.** Restore or delete the comment, use the shared stem, and drop the unread field and the unused reader when these files are next opened.

### F-A2-05 · Low · installed use only · A malformed file system ID reply ends in a traceback

`HostUnknown` is a `RuntimeError`. `_ext4_uuid` raises it for a malformed reply. `scratch_root` (1671) calls it on an installed host. `replay_scratch`, `adopt_scratch` and the last handler of the tool do not catch `RuntimeError`. The tool stops before the effect, so it fails closed, but the operator sees a traceback instead of `scratch_scope_unproved`. By reading only; the fixture does not take this branch. **Repair:** turn it into the stated hold at that call.

## 5. Answers

1. **Does the code do what the text says?** Yes for each clause in scope, with F-A2-03 as the one place where the carried text is stricter than the code.
2. **Kill points.** I found no prefix with a wrong verdict, reuse of an unproved generation, early readiness or an end that can never be reached.
   - Up to S3, private rows are absent, so the same boot holds and a later boot retires the generation.
   - S4 to S7 each sync the file and then its parent before the next step. The private rows on the root file system come after the scratch syncs.
   - After a power loss the boot ID changes, so no scratch generation is reused. Order between the scratch disk and the root disk then matters only for the storage file, which must equal private history byte for byte.
   - I ran my own chain: kill at five points from reservation to mount, reboot, `open`, reboot, `open`. Each reached `current`, and the old generation was retired as `restart`.
   - Real durability on a kernel stays T15.
3. **Storage record.** Grammar, join and identity hold. No version 1 reader is left in `src` or the owner tool. One thing to know: when the version 2 file is absent and the marker is present, the host reader treats the host as legacy, by reading. Ordinary entry still stops, with `recovery_copy_scope_unbound` (executed), and owner `status` says `unproved`. §9.3 allows this, but the reason does not name the missing file. Part B should bind the two together (I-1).
4. **Checker and walk.**
   - Passed when it should hold: only the root cases in F-A2-03.
   - Held although lawful: none found. The three copy forms and an allowed socket directory pass the walk when they are charged (executed).
   - An uncharged file, a wrong type, a wrong scope and an entry in `scope-tmp` hold (executed).
   - A sparse file passes if its blocks match the charge. That is the ratified rule (by reading).
5. **Last use.** It comes before the walk, before the checker, and at the start of every teardown and every enrollment step, first run or retry. The marker is looked at before the proof, and the acquisition is checked again after the walk.
6. **Behavior outside scratch.** No installed hold is weakened. Two bound behaviors change:
   - With scratch mounted and the marker absent, an exact owner disposition now holds `recovery_copy_scope_unbound`. Before, it was projected. r12 I-4 and O-3 require this. The way out is a reboot with the mappings absent, and `DispositionHost` covers it.
   - `status` with a present but bad marker now prints `unproved` and exits with 1. Before, it stopped at the owner history check.
   **The part B bridge is needed.** Without it every enrolled host with scopes refuses ordinary entry. It is read-only, admits no scoped copy, and holds when scopes exist without verified rows. It opens nothing that should be held.
7. **Tests and doubles.** The report's claims match the tests, and it states most limits. The gaps are F-A2-01 and F-A2-02. The doubles hide three things and no product failure that I found: `fchown` has no effect because the fixture user already owns the files; the file system sync is a plain `fsync`; the quota double does not charge new files by itself.
8. **Needless code.** F-A2-04. There is no second scope table.

## 6. Effect of A2 on the open A1 R1 findings

These are not counted again.

- **F-A1R1-01: wider.** Four new tests also need a hard core-file limit of zero: O10, A1 "other roles", T3b and A3. With a soft limit of 0 and a hard limit of unlimited, I ran the first three and they failed with `fallocate failed (1)` or `cryptsetup failed (1)`. A3 uses the same helper; I did not run it that way. The report does state that its launcher set both limits. The repair should cover `run_at` in the new module.
- **F-A1R1-02, F-A1R1-04: unchanged.** The slot order and the installed hold in the last-use proof are as before.
- **F-A1R1-03: unchanged.** A2 adds no test for those five guards.

## 7. Tests run

Every run in the table had both core-file limits set to zero. Three processes at most were intended. For about three minutes I ran a fourth by mistake. It was stopped by its time limit, and I ran it again alone in its slot.

| Module, delivered source | Ran | Passed | Skipped | Failed or error |
|---|---:|---:|---:|---|
| `test_gateb_scope_a2` | 21 | 19 | 0 | 2 tests (9 errors). Both bind a Unix socket, which my sandbox blocks. |
| `test_gateb_owner`, hard core limit 0 | 107 | 107 | 0 | 0 |
| `test_gateb_storage` | 48 | 48 | 0 | 0 |
| `test_gateb_recovery` | 26 | 26 | 0 | 0 |
| `test_gateb_host` | 56 | 56 | 0 | 0 |
| `test_gateb_lock` | 8 | 8 | 0 | 0 |
| `test_gateb_layout` | 4 | 4 | 0 | 0 |
| `test_gateb_nonce` | 24 | 24 | 0 | 0 |
| `test_gateb_enablement` | 14 | 14 | 0 | 0 |
| `test_gateb_b0d` | 48 | 48 | 0 | 0 |
| `test_gateb_routing` | 66 | 66 | 0 | 0 |
| `test_gateb_b3_glue` | 108 | 102 | 6 | 0 |
| `test_gateb_b3_capacity` | 4 | 0 | 0 | 4. The PostgreSQL server did not start. By reading, these tests listen only on a Unix socket, which is blocked here. |
| `test_gateb_integration` | 46 | 46 | 0 | 0 |
| `test_gateb_adapter` | 44 | 44 | 0 | 0 |
| `test_gateb_ledger` | 19 | 19 | 0 | 0 |
| `test_gateb_upgrade` | 55 | 55 | 0 | 0 |
| `test_gateb_l0_kit` | 11 | 11 | 0 | 0 |
| `test_archive_ops` | 32 | 32 | 0 | 0 |
| **Total** | **741** | **729** | **6** | **6 tests. Cause: blocked Unix sockets (seen for 2, inferred for 4)** |

- **Adoption test without the socket kind.** I removed that one kind in my scratch copy. The other seven kinds, the hidden link, the device and the marker cases passed.
- **My probes on delivered code.** Every scope in the checker, the walk and `status`: 1 test, passed. Every scope at both replay edges: 28 cases, passed. Reservation and reboot chain: 1 test, passed. Odd entries in adoption: 2 tests, results in F-A2-03. Ordinary entry with an absent record, junk and copy forms: 1 test, 11 refusals and 3 passes, all as expected.

## 8. Mutants

48 different single edits, each alone, with the owner tool's pins updated. **9 were caught, 39 survived.** Each survivor ran only against the tests that I judged able to catch it, and not against the whole suite. Nine survivors were run a second time against a wider selection and still survived. For the walk I also searched the suite: no other test asserts its reason.

| Group | Count | Edits |
|---|---:|---|
| Caught | 9 | Checker stops at the first scope (two forms) or at the first role; drop the acquisition check after the walk; drop byte equality with history; drop the file link count; drop the scope inventory; drop the stop-tail start; drop the stop-tail sample |
| Real gaps | 23 | The 5 in F-A2-01 and the 18 in F-A2-02 |
| No proof either way here | 2 | `fchown` removed (no effect for the fixture user); socket directory content check (its test needs a socket) |
| Redundant or equal | 14 | First name check before S2 (the replay repeats it); root inode and geometry in `scratch_root` (checked beside it); mount-root names and second listing in the walk (more than §7.2 asks); marker seen before the proof (nobody else can write it under the lock); two private row checks that a later check repeats; scope device ID (the mount ID covers it); three checks in the old-file classification that byte equality covers; two in the unused host reader |

One early "caught" result was false, because its test needs a socket. I ran that edit again without the test, and it survived. Two of the caught edits have the same bytes as two edits in the report. The 39 survivors do not contradict the report's table, which lists other edits.

## 9. Required statements

- **Material findings.** F-A2-01 to F-A2-05 and the wider reach of F-A1R1-01. I launched no other agent.
- **Realized results and null envelope.** I ran and reviewed fixture results, and this review is evidence for a gate decision. I examined the owner tool's scratch path, the reader, the checker, the walk, the doubles and the tests named above. Not examined: a real kernel quota, ext4 or device mapper; a real power loss; a real reboot; installed use; part B; `test_gateb_b2_classifiers` and `test_gateb_classifiers`; the caller suites in the report's second table, except `test_archive_ops`. A finding counted as material if it could change a verdict, a hold, a publication or what a test proves.
- **Variants.** One delivered candidate, reviewed once. The 48 mutants and the probes are test edits and never candidates. I chose them for guards that the report does not list. No held-out data applies.
- **Recorded tensions.** I searched the Gate B records in the copy's `workplans/active/` by the names of r12, r7 and Erratum 1, and by "SERIOUS CHALLENGE" and challenge ID. I found SC-B1-1 (Sol's r12 review states that r12 resolves its text issue), SC-R13A-1 (answered by r7) and SC-R13A1-1 (upheld, answered by Erratum 1). I found no other recorded tension against the three texts. I report these entries and do not close them. I could not reach the Git host's issues or other agents' private notes.

## 10. Limits

- The fixture models quotas, mounts and devices with file attributes. It shows control flow only.
- Unix sockets are blocked here, so I have no run of the socket residue case, of the surviving postmaster case or of `test_gateb_b3_capacity`.
- Some findings are by reading, and each one says so.
- I wrote only in the review copy and in this file. My added tests and mutant trees are deleted.
