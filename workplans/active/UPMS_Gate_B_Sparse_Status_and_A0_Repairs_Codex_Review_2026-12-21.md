<!-- Codex (GPT-6.2 Sol) review of aef1190, run read-only on an export by Claude's brief, 21 December 2026. Recorded unchanged below. -->

# Gate B independent code review

| Part | Verdict | Fixture binding |
|---|---|---|
| **S · Sparse status files** | **NO-PASS** | Repair the stopped observation and close the witness gaps before binding. |
| **B-2 · Ledger placement** | **PASS** | The three named methods check placement before opening the ledger. |
| **B-5 · Dangling mapper link** | **PASS** | A dangling mapper name now holds as unresolved. A missing name still counts as absent. |

I reviewed Claude’s applied `review-evidence/change.diff` under SSDP 7.2.1. Its SHA-256 is `92cb4c35ef7a4b810eecd85da6cfb4897949edac32b2e49c3e3c6ec2ee5dedc1`. All eleven final file hashes match the implementation report, and the reverse patch dry run succeeded. Sparse r5 and disposition r7 match their owner records. The B-2 and B-5 decisions are in **r7 §8**, at lines 164–165. Section 7 is the revision history.

## Before fixture binding

### S-01 · High · SERIOUS CHALLENGE to the implementation report’s claim that the walk enforces SP-3

**Where.** Implementation report §§1–2, lines 13 and 23–25. `src/upms/instance_layout.py:143–156`, `src/upms/gateb_recovery.py:46–51`, and `ops-draft/upms-luks.sh:1994–2007`. Sparse r5 §10:136 requires the stopped proof, the empty `pg_twophase`, and the segment entries to be checked under held descriptors in one observation.

**Case and evidence.** I reproduced a false pass in `resident_use`. The walk saw an empty `pg_twophase` while `pg_subtrans/ABCD` was dense. A prepared-state entry then appeared, and only after that did `ABCD` become sparse. The walk accepted it and charged zero bytes. A fresh walk of the final tree held. There was no point when the file was sparse and `pg_twophase` was empty. I reproduced the walker result on temporary files and traced the three callers by reading.

The same gap applies to a segment replaced or linked after its single `stat`, or to an entry whose project tag changes between the quota walk and the resident walk. FIRST closes its PGDATA descriptor before both of those walks. PREPARE and source launch retain theirs, but `resident_use` walks from `live` and does not bind the visited `pg` to that descriptor.

**Smallest repair.** Keep the PGDATA descriptor through the observation and use it to reach `pg_twophase` and `pg_subtrans`. Check segment identity, type, owner, project, links, size and allocation against the same opened object. Verify that the checked names still reach those objects, recheck `pg_twophase` and the observed entries before accepting the result, and hold on a traversal error or a change. Use the existing writer exclusion through the decision.

### S-02 · High · The final FIRST and PREPARE walks lack a closing stop check

**Where.** `ops-draft/upms-luks.sh:1895–1915,1997–2009`, `src/upms/gateb_entry.py:561–572,698–705`, `src/upms/gateb_adapter.py:417–433`, and `src/upms/gateb_b3_helper.py:238–256`.

**Case and evidence.** By reading, if `pg_control` changes to a valid non-shutdown state during the **last** FIRST or PREPARE walk, both can finish that walk and use its result. Neither rereads the stopped state in that observation. Earlier walks can catch a change that persists into a later check. They leave the final walk exposed. PREPARE’s lifecycle acquisition is shared. The lifecycle and endpoint locks govern cooperating writers, and the lock itself supplies no evidence about a detached or manually started server.

The source launch’s second stop read is needed. It catches a lasting control-state change during the walk even when the PID file is absent. The later recovery-file check covers PID and signal-file names and does not read the control state. The second stop read is insufficient on its own. The same system identifier and a clean state can be seen twice while the status entries change between them. S-01 also passes with the stop state unchanged throughout.

**Smallest repair.** Bracket each sparse-capable walk whose result can authorize an effect with the existing positive stop proof on the same PGDATA pin. Validate the observations from S-01 within that bracket. Test a change during the final FIRST and PREPARE walks and assert that no enrollment or PREPARE effect occurs. The existing tests inject a change on earlier walks too, so a subsequent check can catch it.

### S-03 · Medium · The seven required witnesses are incomplete

**Where.** Sparse r5 §10:136–143, the owner ratification at line 34, and implementation report §§3–4. This finding is based on reading the test source and the report.

| Witness | What the tests show by inspection |
|---|---|
| **1 · Recovered cluster** | FIRST, PREPARE and source launch each have a real crash, recovery and clean-stop test in a fixture. The tests use separate recovered clusters. `tests/test_gateb_owner.py:1015`, `tests/test_gateb_integration.py:1092`, `tests/test_gateb_b3_glue.py:2476`. |
| **2–3 · Wrong locations and shapes** | FIRST and PREPARE share the requested location, name, size, link and prepared-entry negatives. `tests/gateb_sparse.py:79–110`. |
| **4 · Source write demand** | The launch test checks the old extent prefix and at most one page of **net allocated growth in one segment**. It does not identify the hole ranges behind the transaction counter or compare the source run’s write demand with its allowance. A separate dense status segment could grow without failing those assertions. `tests/test_gateb_b3_glue.py:2488–2492,2557–2562`. The report already says demand was not computed. |
| **5 · Unproved stop** | FIRST and PREPARE cover PID and control-state negatives with a sparse segment. Their late cases can be caught by a subsequent walk. The source’s late control-state case uses a dense tree. `tests/test_gateb_owner.py:997–1013`, `tests/test_gateb_integration.py:1099–1128`, `tests/test_gateb_b3_glue.py:1840–1908`. |
| **6 · All-hole and half-page files** | Both shapes are present and asserted sparse before FIRST and PREPARE. `tests/gateb_sparse.py:65–76`. |
| **7 · FIRST and service agreement** | The shared case list gives good evidence for the stable sparse-file rules. It does not give case-for-case agreement on the changing-tree and stop cases. The common walker also does not establish equivalence of the outer checks. For example, a group-writable `pg_control` is refused by FIRST’s file-mode check, while the service’s control reader has no equivalent mode check. `ops-draft/upms-luks.sh:240–255`, `src/upms/gateb_first_write.py:40–51`. |

**Smallest repair.** Keep the shared cases. Add the S-01 mixed-observation case and the S-02 final-walk cases, including a sparse source-launch refusal. Run FIRST and the service check on equivalent starting trees for those cases. For witness 4, identify the old hole ranges and compare the measured source run with its write allowance across the source allocation. Include the bound test and mutant evidence in the binding package. The report’s total of 18 caught mutants has no per-mutant record in `review-evidence/`, and the report correctly says the earlier regression runs were on changing files and the final full suite is owed.

## Stable trees, accounting, and cleanup

On a stable tree the SP-3 predicate matches the text. The file must be a direct regular child of `pg_subtrans`, have exactly four ASCII uppercase hexadecimal characters in its name, have one link, and have a sparse length of one through 32 whole 8 KiB pages. Zero length is dense under the specified inequality. The prior project walk rejects symlinks and unsupported types. The final emptiness check works whether the walk visits `pg_twophase` before or after `pg_subtrans`, and an unvisited `pg_twophase` cannot authorize a sparse segment. A stably missing directory also fails inventory. I found no stable sparse file that SP-3 admits and this code refuses.

**S-04 · Low · Narrow the report’s accounting and dense-file claims.** Implementation report §1, lines 13–14. FIRST sums `st_blocks × 512` once per inode, including the role root. The service discards the walker’s totals. PREPARE measures available space for incremental pre-launch writes, and the full READER measurement remains held at `src/upms/gateb_entry.py:468–472`. There **is** another live-directory sum. Ordinary archive and resource admission use apparent size at `src/upms/archive.py:269–281,311–322` and `src/upms/resources.py:29–41`. An all-hole 8 KiB segment contributes zero resident bytes at FIRST and 8 KiB to that ordinary size estimate. Those estimates have a separate contract.

The sparse filename, size and emptiness restrictions leave stable dense descendants under their old rules. Two observation changes also affect dense trees. The shared service walk now checks the live root’s owner, which the old service walk skipped, and source launch now holds on a late stop-state change even on a dense tree. For example, a live root changed to another owner with all children untouched now fails the service walk itself. These differences are from reading the diff. The smallest repair is to state the scope accurately in the binding report. Leave ordinary archive accounting under its existing contract and carry the full READER and installed write-demand qualification forward.

**S-05 · Low · Remove duplicate work when repairing the walk.** `src/upms/instance_layout.py:144–155`, `src/upms/gateb_recovery.py:46–51`, `tests/gateb_sparse.py:44–46,65–76`, and `tests/test_gateb_routing.py:2064–2088`. By reading, the accounting walk stats a directory from its parent and again on entry. The service builds a per-inode totals map it discards. In the tests each synthetic positive scans the whole tree merely to show the one edited file is sparse. Use the descriptor-backed entry checks for accounting where FIRST needs it, and stat the edited segment directly in the shape cases. The B-2 test can spy on the document-opening boundary and keep one assertion for the initial check and one for the pre-publication check. These simplifications can wait.

## B-2 and B-5

- **B-2 · PASS.** `src/upms/gateb_ledger.py:242–292` checks placement before `_document()` in `confirm_durable`, `serialize`, and `compare_and_append`. Append keeps its second check before publication. Plain `read()` at line 236 still works as before, including the adapter’s preliminary snapshot read at `src/upms/gateb_adapter.py:209–219`. This repair guards the three methods named in r7 §8. A ledger on ordinary storage can newly hold at durability confirmation if the scratch relation cannot be established, for example when the mapper directory cannot be searched. That follows the accepted unresolved-placement rule. I found no new refusal for a ledger whose off-scratch placement is proved.
- **B-5 · PASS.** `src/upms/gateb_entry.py:205–210,306–321,342–353` uses `lstat` to distinguish a missing mapper name from a present link, then resolves a present name strictly. A stale scratch mapper link can therefore hold an otherwise ordinary operation even with no slot mounted. This is the accepted change. An unsearchable mapper directory was already a hold in the pre-repair classifier and is recorded as N-3. The routing test at `tests/test_gateb_routing.py:1822–1832` has a missing-name control, a loop and a dangling link. Both A0 verdicts are from source inspection.

## Closing record

1. **Material findings.** S-01 reproduced a false pass in the resident walker. S-02 identifies the unbracketed final stop observations. S-03 identifies the incomplete binding witnesses. S-04 and S-05 cover report scope and unnecessary work. I found no binding defect in either named A0 repair. No agents were launched.
2. **Realized results and null envelope.** I produced one temporary-filesystem probe and reviewed source-level fixture evidence. I used `rg`, `nl`, `sed`, `sha256sum`, a reverse `patch --dry-run`, and one short Python probe of `resident_use`. I read the diff, implementation report, both governing amendments and owner records, the relevant layout and capacity provisions and prior reviews, all changed code and test sections, and supporting sections of `gateb_first_write.py`, `gateb_project_quota.py`, `gateb_adapter.py`, `gateb_host.py`, `gateb_storage.py`, `gateb_b0d_launch.py`, `gateb_b3_workload.py`, `upgrade.py`, `archive.py`, and `resources.py`. I did not run the owner tool, PostgreSQL, a test module or suite, or a real quota, mapper, mount, launch or recovery operation. The probe is walker evidence only. I produced no Gate B result.
3. **Variants.** I judged one code candidate and made no code changes. The probe used four observations in order on one temporary tree: a stable all-hole segment with an empty `pg_twophase`, the same segment with that directory missing, the scheduled change from dense to sparse after a prepared-state entry appeared, and a fresh walk of the final tree. The criterion was SP-3’s requirement that the conditions coexist. I retained all four outcomes.
4. **Recorded tensions against accepted authority.** I searched the ratifications, amended clauses, earlier sparse and layout reviews, A0 disposition and reviews, `workplans/README.md`, and `history/SEMANTIC_EVOLUTION.md` for the density rule, the pinned observation, resident accounting, ledger placement and mapper absence. F-L1-01 challenged the old blanket sparse ban and is answered by ratified r5. F-SP4-06 already identified the one-observation obligation and remains open in this code. For A0, the record preserves N-3 and settles the two repairs in r7 §8. I found no new contradiction in the ratified SP-1 to SP-4 text. Git history, the external run records, and the raw PostgreSQL and mutation evidence were unavailable within this review’s bounds.
