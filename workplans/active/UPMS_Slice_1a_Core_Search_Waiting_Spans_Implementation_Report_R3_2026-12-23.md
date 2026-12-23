# UPMS Slice 1a-core · search waiting spans · R3 implementation

23 December 2026 · SSDP 7.2.1 · Codex (GPT-6.2 Sol) · D4 implementation for the owner's independent recheck.

Base is the disposable Q1R3 export of R2 `968aa76` as identified by the recheck. The authority is D-209, D4 0.85 §§9.3–9.6, 10.3, 10.5 and 10.6 and Evidence 1.89 Q4-7, Q4-8 and X27. The D4 and evidence files match `6e3a640c…c8b` and `deaeb988…de8`. The R2 recheck matches `ffbfc3b3…d16`. No upstream Serious Challenge arose. No schema, limits or owner-tool pins changed.

| Finding | Repair and evidence |
| --- | --- |
| F-SWSR2-01 | Dropping a staged A prefix drops its dependent tails. Rebuild scheduling, selection and publication use only backed staging. `test_purge_{delete,correct,redact}_{1,2}` and `test_stage_body_{1,2}` leave the worker a genuine gap to fill. The R2 deletion cases lost two vectors in both configurations. |
| F-SWSR2-02 | Search reads every part that marks or continues an eligible owner and scores through the existing best-per-chunk reducer. `test_overlap_1` and `test_overlap_2` compare the actual scored chunk sets. R2 skipped chunks 0–2, with the vectors present and embedding waiting at zero. The earlier `test_R3_01_retry_crossing_cut_has_one_owner` still checks a single catalog owner. It now checks that A compares both physical copies and produces one ranked chunk. |
| F-SWSR2-03 | Bodies and live keys qualify the old pieces a rebuild may keep. `test_damage_{all,prefix,key}_{1,2}` exercise a lasting failure, exact waiting, continued search for the healthy note and eventual append repair. The R2 partial-loss cases still offered rebuild after publication. |
| F-SWSR2-04 | One settlement covers each assembly under the fresh cap, including a reassembly without a reservation and work after execution. A deterministic two-build clock charges exactly 1,000 ms over the prior 23,500 ms debit. The tests also check the fresh token and time limits, the content refusal and the unused reservation refund. |
| F-SWSR2-05 | Added named cases for k01, k06, k08, k11, k12, k13 and k15, with matching mutation entries. The random walks drain corrections, redactions and deletions. The seeded collision histories force the three rare transitions on R2 and replay them on R3. |
| F-SWSR2-06 | Removed the second persistent-hole check at publication. The tier worker lock plus barrier, published IDs, staged IDs and requests bind the outside proof. The commit records the same isolated retries before swapping. The remaining sweep for holes still identifies the old pieces to keep. |

## The rebuild rule

A terminal mark proves its span's stream only with the backed parts that supplied its prefix. A complete record has all its required chunks. The worker advances a continuation only after writing vectors and marks the owner when the stream ends. The same dependency rule runs forward on loss and backward on retention. Purge and staged damage invalidate dependent tails. At swap, retirement keeps a prefix if an old tail still serves a hole or crosses the rebuild cut. If a needed old part has lost its body or key, the swap drops that part and its dependent tails. The scheduler picks rebuild ahead of append and merge while a published body or key is missing. An ordinary append can start the missing stream again after the swap. Until the swap, the waiting count checks actual locators where a damaged prefix makes a surviving tail's mark ambiguous. The preserved parts and the replacement are published in one transaction.

The old first-owner rule conflated a coverage mark with the right to read a vector. Search now scores the union of eligible locators. Each added copy can only preserve or raise that chunk's best score. The top-k cutoff can move as additional chunks qualify. The version, snapshot, current ancestry, processor policy, key checks, cache barrier and release fence still apply to each candidate or answer. A missing part leaves an explicit partial route and healthy parts can still serve.

The catalog describes split owners and provides no exact parent-part identity. When linked parts cannot prove an intact old stream, this repair retires the affected whole parts. A co-resident record without a complete replacement can wait for append as well. A prior R2 catalog that already lost a prefix and retired its only pointer needs an explicit rebuild to recreate it.

## Evidence

PostgreSQL 16.15 over Unix sockets, at nice 19 with at most eight test launchers. **54 affected modules reported 1,665 tests, two skips and zero failures or errors.** The primary modules ran 26 rebuild tests and 46 waiting-span tests. The older increment-16c module ran 24 and restore assembly ran 44. The two skips were `test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status` for the compatibility syscall and `test_X31_d_second_kernel_uid_is_refused_before_authentication` for the unavailable second kernel UID. Gate B routing, the study process-boundary fixture and the mutant launcher passed when rerun on the physical scratch path. Per-module counts and statuses are in `r3-module-summary.log`, with details in `r3-module-<module>.log` and `r3-final-module-<module>.log` for reruns.

The final walks ran seeds 1–20 in each configuration, 960 operation steps and 200 reference comparisons. They drained 98 purges in configuration 1 and 88 in configuration 2. Every history finished with zero waiting. The steered seeds 72–74 and 82–84 inserted random peer appends and cache-clearing worker restarts around the collision cases. On R2, those runs lost the physical prefix, hid present chunks from comparison, and offered another rebuild after damaged-part publication, respectively. All six paired R3 runs passed on the same seeds. Logs are named `r3-final-walk-config-{1,2}.log` and `r3-steered-{old,final}-<configuration>-<finding>.log`.

All **19 mutations** failed their intended assertions across 26 test executions. The common unmutated control passed 17 tests. Four focused unmutated controls passed 6 more test executions after the fixture refinements. The register covers the seven requested k-numbers, a separate unused-reservation check, four vector-path edits and seven earlier guards. Logs are named `r3-mutant-summary.log`, `r3-mut-<name>.log` and `r3-mut-control*.log`.

The adapted reviewer ledger probe ran 2 tests. The two-build stored and fresh paths charged 1,324 ms and 1,337 ms. The three concurrent uses of one offer produced one answer and two refusals. See `r3-review-ledger.log`.

The R2 review measured 3.3–3.5 s for its 120,000-span proof and about 3 ms for the seek. R3 has one fewer sweep at commit and retains the full proof. The large timing remains open. Merge still carries duplicate vectors. Deduplication at this point would need a distinct merge input path or a new pass over sealed vectors. The current scorer groups copies by chunk. The recovery checks cover missing bodies and inventory keys. Authentication errors from existing bodies still surface as unevaluated work.

## Findings, limits and variants

Material findings are the six rows above and the crossing-cut dependency: the incumbent prefix has to stay with its surviving tail even after a replacement proves the same record. No subagents ran. The checks realized synthetic vector and ledger results on PostgreSQL 16. They exercised the real worker, persistence, scheduler, purge and search/release paths. The random walks used the pinned chunking with fixed passage vectors and checked scored locators, stored vectors and exact totals. The directed cases used the pinned model. Outside this evidence are production data, live custody, real restore and restart under load, ranking quality, the large-scope timing and a bound estimator. This is implementation evidence for review, with no gate qualification.

Four implementation states ran. They were R2, the first R3 with dependency closure, R3 with the existing locator-call signature restored, and final R3 with filtered-sibling coverage and less repeated dependency traversal. The selection criterion was exact chunk coverage and counts, progress after a drained purge or loss, and the smallest implementation that preserved those properties. The reviewer trial diff was read. It supplied hints for the loss and search paths. The baseline fixtures were corrected for isolation and for the incumbent's ordering. The mutant fixtures were tightened after initial survivors to test the cleared seek prefix, the post-consumption content guard and the number of compared copies. Mutants were discrimination checks, separate from the implementation states.

## SHA-256

| File | R2 export | R3 |
| --- | --- | --- |
| `src/upms/index.py` | `0f8fda99874041797b2072c1da7184973b0c8861e9a55fe68a583f2e9e263e9a` | `561cb0a19d392692fc3d97066221e84dd04199c03dfeab68078a29070d714ed1` |
| `src/upms/index_jobs.py` | `4e320721bfda8e4c4f69ceef0dba79f0fbd8f3df1cdbaa01df51b5c3e8780b21` | `c35a6f0d7e3efce682b9e0996d1db98d5f9ffe5a60ec52070b78ca8907b8892b` |
| `src/upms/purge.py` | `fcfa6d3003d1cc52c55b5642cf2558156ea89a9a089915a1c0503432c43a8ae7` | `070ae3d9df55194abe1cf19efb7d48ff9c3a3e465fb36f0a1b5ce1ed71620cdd` |
| `src/upms/search.py` | `fdcb805d1870e2b887ab1b60a46902ae2a05ee0f725b77061ae1895c0e3e49f0` | `e7ecdf81067b7e9d8979879840f2ca4b882f3176102651dc85999e6b35f100d9` |
| `src/upms/similarity.py` | `07318590d750139560bcc9925e3fe7130843c7dbff01594674878965aff89feb` | `326fcb0175a006b09c915a901dbcea18726930f3eaf19ec5386eb90f8f24f983` |
| `tests/test_index_rebuild_db.py` | `f04b15b7294759b2d7d08ce1ffcad9199a897ac4b06a62920a8ecf7418657cc1` | `fda2fd35f0d98a01cbcbfb93032aa04dfc5f4a47c0f9a9a16a52e97803af6f86` |
| `tests/test_search_waiting_db.py` | `eadb0c40d204d931c78cd7d4356c9d07ca0a79c4885ba7f5fa94a4c3b31843f8` | `45edee6093cc274bdd075afd8c1736816b82dd9ece163fe22a130f9e3c18463d` |
| `tests/review_mutants.py` | `9fb33c8a1c74680dad4ee309f80209bc81366dd270578abaef70a7d2447090a4` | `ec5f9947cd76bcc7f6511949295d8a0e74131434e46af9a2ece32e2fe0912035` |
| `tests/test_increment16c_db.py` | `10e8417d731b8f43730e0e24dc037cf9c3371ac8ec4d50a8ab0e3f5a6e1e0add` | `5750cc9a3c214f4c1c27fa74da77deb3215737b97230cc509dfa69d33acd643a` |
