# UPMS increment 16c · What still blocks closure at `940e88f`

24 December 2026 · SSDP 7.2.1 · Written by a Claude subagent (AI, Opus 5.6). An agent's status report, not an acceptance.

## Summary

- **Increment 16c is not ready for acceptance.** The closure rule needs every case of evidence sections 3 and 4 closed at increment 16, apart from the branches it moves to 18 or 20.
- The newest ledger (r11 draft, 16 December) left 34 of 259 cases open: 32 partial, 1 later, 1 blocked. **At HEAD, 2 of the 34 are closed (CH-1, CH-2) and 32 are open.**
- The 32 open cases, each counted once: **(a) 17** buildable now, **(b) 10** need a decision, **(c) 4** need the host or an installation, **(d) 1** belongs to increment 20 (W-27).
- Evidence 1.80 to 1.89 with its three amendments added 3 cases: Q4-7, Q4-8 and X32. A test at HEAD stages every listed part of each. BK-10 (i) is new too: built and mostly tested.
- Outside the 32, 17 cases count as realized only under readings the owner has not settled, except perhaps part of CM-6. Five more (T16(a), V-54, X10, X23, W-21) rest on migration rules that are not ratified as a whole; all but X10 also wait for the production upgrade path.
- That path still refuses every pending migration. No recovery profile is qualified.
- Of the ten F-S16CM3 findings, -02, -08 and -09 are open, -04 and -05 live on in S-9, and -06 is partly open. -07 looks closed in the test, without a review that says so.
- Most of group (a) is test work. Its long part is six full-size or sustained runs.
- The last step is one package on a frozen commit: a reviewed ledger, a mutant campaign, a whole suite and the Appendix B reconciliation. None of these exists for HEAD.
- **Biggest open decision:** SC-16C7-01, whether a barrier must remove a key that a worker already holds. It blocks S-7 and ENC-1.

## 1. How to read this

- "Read" means I read the test or code at HEAD. "Named" means I confirmed that the test exists, and the stated limit comes from the ledgers or audits.
- I ran no test. Pass results come from the suite record of `f4f4870`: 3,114 tests, 1 failure (a test's own size limit, repaired in `5bcadc6`) and 1 skip (X31(d)). There is no whole run at HEAD.
- Test files are in `tests/`. `16c8b_db` stands for `test_increment16c8b_db.py`, and so on.
- The ledgers are change lists. 166 rows rest on the first audit at `d623bf4` and were not checked again, by the ledgers or by me.

## 2. The 34 cases that the ledger left open

### Closed since the ledger

| Case | State at HEAD | Basis |
|---|---|---|
| CH-1 | Closed in fixtures | D-209 settled owner questions 29. The comparisons with the reference chunker are ordinary tests now (named: `test_CH_1_seeded_environment_agrees_with_the_reference` in `16c8b`, and the classes in `test_reference_chunker.py`). No expected-failure marker is left outside the Gate B tests. Code accepted by D-213 |
| CH-2 | Closed in fixtures | Read: `test_CH_2_every_fixture_stores_...` in `16c8d_db` covers every F-STRUCT text under both versions, with no frozen chain. Read: `test_CH2_original_and_rendered_postings_equal_...` in `16c8b_db` |

### Still open

| Case | Group | What is missing at HEAD | Basis |
|---|---|---|---|
| T148/T167 | a | Case B does not compare counts, estimates and offers with the clean world. Case A is mostly covered by two tests together (`16c6a_db`, `16c8a_db`) | Read |
| BULK-1 | a | The due date is set by rewriting `execute_at` and calling `_execute`. The +1 h deadline and the 30-minute cancel are not driven by clock and scheduler | Read |
| X3 | a | The restart is in process. No `upmsd` process is killed | Read |
| X25 | a | The test calls `processing.capture()` itself. No real capture competes with the queues | Read |
| V-16 | a | Only `archive_timeout = 1min` is read. No gap between archived WAL segments is measured | Read |
| BK-4 | a | Witnesses 7 and 8: containment is set by SQL; only the payload and the count of processing rows are checked. Witness 10: only a refused write is checked | Read |
| BK-11 | a | The environments of child processes were checked by reading code only. One scan label is misleading | Named |
| W-4 | a | No scan of all daemon, worker and MCP logs after the full suite | Named |
| W-22, W-26 | a | Documentary. No tracked inventory and no recorded review. W-26 has a small probe of string literals (read) | Part read |
| Q4-6 | a | Two embedded key copies after a search and one standalone native hit are unexplained. Needs a probe that knows the allocator | Named |
| T145 | a | Runs on 12 F-ENV records, not the corpus | Read |
| T159 | a | The page-size question is settled by D-209. The test still uses 240 of 100,000 F-ENV records | Read |
| T155 | a | 900 simulated seconds at most, on a small store | Read |
| T168 | a | 8 deletions, not the burst of D-128 | Read |
| X6 | a | An injected clock and staged jobs. No sustained load at the bound workload | Read |
| BK-1 | a | Default is 24 events. The run of 100,000 events and 10 GiB never reached the archive step | Read; the last point from the ledger |
| S-7 | b | Barrier branch: SC-16C7-01. The backup process and the 60 s hold have tests now | Named |
| ENC-1 | b | (i): SC-16C7-01. (h): the coordination-key branch is a text question. Small gaps in (g) and the shutdown step of (i) are group (a) work | Part read |
| TE-02 | b | "Copy" is not defined. I found no test for "withholds the item" | Read |
| RETRY-1 | b | (c) and (e) for `record_coordination`: the case text and D4 differ | Named |
| X27 | b | The case expects an unpublished span to be found through the A delta. The code names it as waiting. Queries during a rebuild can give `worker_saturated` | Named |
| BK-3 | b | (viii): `upms restore` has no input for a copied log (read). The library branch has a test. The nonlocal processor is an owner question | Part read |
| T97 | b | 200 events a month and no burst by default. No accepted text binds the pilot volume | Read |
| V-10 | b | The case expects an `en` tag for the middle run. The test checks byte ranges and scripts only | Read |
| V-13 | b | The case says the line is withheld. The code assembles a line from the sources the reader may see | Read |
| V-64 | b | Evidence allows a JSON-only acknowledgement. D4 section 19 still says every tool returns JSON and text | Read |
| S-9 | c | The write tap watches a changed configuration. No observer of the protected one exists. Last live runs were at `2e9589c`; much of `src/upms` has changed since | Named |
| X18 | c | Timed RPO and RTO of a site loss on the bound host | Named |
| X31 | c | (d) needs a second kernel user; it was skipped in the last suite. (i) also rests on a proposed reading | Read |
| W-1 | c | The lock file still lists `age`, `bao` and `rclone` as missing | Read |
| W-27 | d | Needs qualification; closes at increment 20 by the rule | Rule read |

## 3. The review findings

| Finding | State at HEAD |
|---|---|
| F-S16CM3-01 | Repaired in the later rounds. The rule behind it belongs to the migration contract (section 5) |
| -02 | **Open.** `test_upgrade_matrix_db.py` changed by one line since `a407106`. It still lacks a fresh-install control, an upgrade really interrupted in a batch, predecessor data with real custody, and the 0043 repair followed by a public capture and search |
| -03 | Repaired (parser), by the ledger. Not re-read |
| -04, -05 | Open as S-9 |
| -06 | Partly open. The driver improved; some mutant results still do not show the named check |
| -07 | **Looks closed.** The X21 test now shows that the next hub line would not fit (read; `e57700d`). No review names this finding as closed |
| -08, -09 | Open (T148/T167, BULK-1) |
| -10 | Ledger corrections made in r6 |
| F-S16CM4-01 to -03 | Repaired in code. The tests exist in `test_serving_exclusion_db.py` and `test_migration_contract.py` (named) |
| -04 | Repaired (parser), by Sol's round-two review; a live qualification was still owed |
| -05, -06 | Open in part; what is left is S-9 |
| -07 | Partly closed, as -06 above |
| -08 | Ledger r7 repaired it only in part (Sol). r8 to r11 have no outside review that I found |

## 4. New or changed cases in evidence 1.80 to 1.89 and the amendments

| Case | Change | Test at HEAD |
|---|---|---|
| Q4-7 (a) to (f) | New | All six parts (read, `test_search_waiting_db.py`). Small gap: I saw no tie between two records at one commit position |
| Q4-8 (a) to (h) | New | All eight parts, and a kill after each commit (read) |
| X32 (a) to (g) | New (Amendment 3) | All parts (read, class `LostPurgeParts` in `test_index_rebuild_db.py`) |
| BK-10 (i) | New branch | Refusal, set-aside and the owner's warning are tested (read, `16c5_round1` and `_round2`). Not asserted: that the refusal writes no log entry or row, and that after a repair the original is served and a new redaction succeeds |
| CM-8 | Also covers a refused `search` | Covered (read, `test_skeleton.py`) |
| X21, CM-6 | Amendment 2 | Fixed cases in `16c8c_db` (X21 read, CM-6 named) |
| CH-1, CH-2, CH-3, Q2-1 | Amendment 1 | Tests in `test_increment10b.py` and `10b_db` (named) |
| Q4-4 | Reworded | Tests in `16c6a_db` and `16c8b_db` (named) |

X31 did not change. Counted the ledger's way there are now 262 cases. No reviewed ledger lists the three new ones.

## 5. The open work by group

### (a) Buildable now in local fixtures: 17 cases and 5 other items

The other items are the upgrade matrix (F-S16CM3-02), X10, the rest of BK-10 (i), the small gaps of ENC-1, and the final package. Sizes are guesses.

| Order | Work | Size | Files |
|---|---|---|---|
| 1 | T148/T167 case B; X25 with a real capture; rest of BK-10 (i); ENC-1 (g) and shutdown; V-16 measured gaps | Small each | `16c8a_db`, `16c8c_db`, `16c5_round1`, `16c8d_db`, `16c8f_db`, `test_replica` |
| 2 | X3 with a killed `upmsd`; X10 with three real cuts between append and commit | Small to medium | `16c8b_db`, process fixture of `test_restore_assembly` |
| 3 | BULK-1 through clock and scheduler. The injected database clock of the T97 test may be reusable | Medium | `16c8b_db`, `16c8c_db`, `test_deletion` |
| 4 | BK-4 witnesses 7, 8 and 10 after a real restore; BK-11 child environments | Medium | `16c8e_db`, `test_deletion`, `16c8b_db` |
| 5 | Upgrade matrix | Medium | `test_upgrade_matrix_db` |
| 6 | W-4 log scan; W-22 and W-26 as tracked documents with a review | Medium; small | Suite runner, new documents |
| 7 | Q4-6 probe | Medium to large | `16c8d`, `16c8d_db` |
| 8 | Full-size or sustained runs: T145, T159, T155, T168, X6, BK-1 | Large, mostly machine time | `16c8b_db`, `16c8c_db`, `16c8f_db`, `fretrieval` |
| 9 | Final package on one frozen commit: full ledger with 262 rows, mutant campaign, whole suite, Appendix B reconciliation, outside review | Large | Ledger, `review_mutants`, `mutant_campaign` |

Steps 1 to 7 can start before any decision. Ask decision 9 before step 8.

### (b) Needs a decision: 10 cases

"Text" means a new wording of D4 or evidence, which the owner ratifies after an outside review.

| No. | Decision | Whose | Blocks |
|---|---|---|---|
| 1 | SC-16C7-01: must a barrier remove a key that a worker holds, or is refusing its publication and the 60 s limit enough? | D4 and evidence text; owner | S-7, ENC-1 (i) |
| 2 | How a copied log enters `upms restore`; whether a nonlocal processor is needed in this slice | D4 text; owner | BK-3 |
| 3 | RETRY-1 (c) and (e) for coordination records | D4 and evidence text | RETRY-1 |
| 4 | X27: found through the delta, or named as waiting? Is `worker_saturated` allowed during a rebuild? | Evidence text | X27 |
| 5 | TE-02 "copy"; V-10 language tag; ENC-1 (h) key branch; X31 (i) reading | Evidence text | TE-02, V-10, parts of ENC-1 and X31 |
| 6 | V-13: withhold the whole line, or build it per reader? | D4 and evidence text | V-13 |
| 7 | V-64: let D4 section 19 allow a JSON-only acknowledgement | D4 text | V-64 |
| 8 | T97: the pilot volume, or closure at 18 as an owner-adopted value | Owner | T97 |
| 9 | May the full-size runs (T145, T155, T159, T168, X6, BK-1) and timed X18 move to 20? The rule does not allow it today | Workplan change; owner | Step 8, X18 |
| 10 | The 17 readings: T36, T46, T55, T143, CAP-1, F1-man, T17, CM-1, CM-6, T04, BK-2, Q4-1, Q4-5, V-3, V-60, W-18, W-23. I found no owner record for them. D-211 changed the text of CM-6 but does not settle its reading in words I found | Owner | Full credit for 17 cases |
| 11 | Migration contract: M8, M9 and the recovery profile. The Gate B allocations (0.28, 0.42) are ratified. I found no record that ratifies 0.15 as a whole | D4 text; owner | T16(a), V-54, X10, X23, W-21 |

### (c) Needs the host, an installation or another permission: 4 cases

- **S-9:** an observer of the protected configuration. What counts as an acceptable observer is also a D4 or evidence question.
- **X18:** a timed site-loss restore on the bound host.
- **X31 (d):** a host where a second kernel user can run.
- **W-1:** pinned `age`, `bao` and `rclone` files, or a ruling that they are not dependencies.
- **Also held here:** the production upgrade path (T16(a), V-54, X23, W-21 after decision 11), the installed Gate B stages, and T15 (real quota, crash, busy disk). These are not among the 32.

### (d) Increments 18 and 20: 1 case

- W-27 with row N-27 closes at 20. T97 could move to 18 under decision 8.
- Sections 5 and 6 of the evidence (integration cases and studies) close at 20 and do not block 16c.

## 6. What I could not determine

- Whether the 166 rows from `d623bf4` still hold at HEAD. The suite passes, but nobody has mapped them again.
- Whether the tests marked "named" cover every branch. I did not read their bodies.
- Whether the write tap still passes. It has not run since `2e9589c`, as far as I found.
- Whether four older branches (`upms-increment-12`, `-14a`, `-14b`, `-15`) hold stronger tests that HEAD lacks. They have 1, 4, 1 and 3 commits that are not in HEAD.
- How long the full-size runs take.

## 7. Required statements

- **Material findings.** (1) No ledger exists after 16 December, and none covers the three new cases. (2) D4 section 19 and evidence V-64 disagree inside the accepted texts. (3) BK-10 (i) lacks two assertions. (4) F-S16CM3-07 looks closed but no record says so. I launched no agents. The search commands I ran gave no finding of their own.
- **Null envelope.** Examined: ledgers r1 to r11, the audit rows of the open cases, the two closure reviews behind F-S16CM3 and F-S16CM4, the evidence changes from 1.79 to 1.89, the owner records of December by search, and the test bodies marked "read". Not examined: most rows counted as realized, the suite logs, the mutant logs and the Gate B code. Two older Sol reviews were read in part.
- **Variants.** None compared. One commit was examined, against one ledger line.
- **Tensions in accepted D1 and D2 authority.** I searched the ledgers, the reviews and the December owner records for recorded challenges. Found: SC-16C8C-01 with the reading of D1 F-46.3, settled by D-209; and SC-16C7-01, open, which concerns D4 and evidence. I did not re-read D1 1.22 or D2 1.18, so a tension recorded only there would be missed.
