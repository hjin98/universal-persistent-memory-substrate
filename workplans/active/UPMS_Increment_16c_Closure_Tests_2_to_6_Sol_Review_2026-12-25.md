# Increment 16c closure tests · Sol review · 25 December 2026

**NO-PASS overall** · SSDP 7.2.1 · D4 evidence review of Claude’s tests. Q1 NO-PASS. Q2 NO-PASS. Q3 NO-PASS for resistance to wrong implementations. Q4 PASS for the eight selected edits. Q5 NO-PASS. No acceptance decision.

| Part | Verdict | Decisive evidence |
|---|---|---|
| 1 repair 2 | NO-PASS | Missing cache oracle and a false durability witness |
| 2 | NO-PASS | T36/T46 can lose the association between the rendered value and its author |
| 3 | NO-PASS | W-4 missed a fixture hash in a positive control |
| 4 | NO-PASS | BK-11 can accept a disclosure on an expired search position |
| 5A | NO-PASS | T17 can skip the mutation it claims to measure |
| 5B | NO-PASS | Q4-1(c) counts barriers without binding their exact membership |
| 6 | NO-PASS | TE-02 trusts the producer’s size and discards client-visible distinctions |
| W-22 | NO-PASS | T17 gets more credit than the mapped tests support |

## Findings in priority order

- **F-CTR-01 · Q4-1(c).** In `test_increment16c5_db.WithdrawnRight.assert_decided` (319–325), four matching tombstone rows at one position suffice. The query loses both set identity and any extra targets. A restart that commits all four plus an unrelated target passes. The positive branch never reads that survivor. Seed a second scope and compare the complete barrier set at the decision position, including the deletion identity. Check the peer operation after both restarts. The two grant controls really distinguish commit from void.
- **F-CTR-02 · BK-11(a,b,d,f).** `test_increment16c8b_db.ArchiveCases._search_position` (2373) uses `test_restore_assembly.released` (617). On a refusal that helper returns just the error. The test excludes four names there. A search that returns the expected error while disclosing the retired query in a sibling rendering or in error metadata passes. Check the complete raw response, require no release right or body, and compare the precise permitted error fields. Exercise each retired epoch with a distinctive source.
- **F-CTR-03 · F-S1R-08.** The export lacks the promised red method. Unittest discovery on `test_increment16c8d_db.KeyCopies` finds only the lasting-copy method. Line 352 drops cache rows. `KeyCustody` checks live cache entries against canonical inventory, which cannot detect a fabricated holder in the listing. A product that adds a single invented holder for every version passes those comparisons. Restore the exact bidirectional holder test and bind the expected holder independently. The exported module also differs from the repair report’s hash.
- **F-CTR-04 · F-S1R-11.** `test_replica.DurableNames` (1845–66) identifies bytes by device, inode, length and mtime. I synced synthetic `wrong` at 10, rewrote it in place to `right` at 899, restored mtime, and omitted both new syncs. `since` returned **10**. A publisher preserving timestamps can therefore receive timely credit for unsynced bytes that now match the primary. Bind the synced bytes or enforce immutable file generations and test this trajectory.
- **F-CTR-05 · F-S1R-13.** `SecondaryWalInRealTime` (2263–82) accepts one test run and `wasSuccessful()`. A skipped inner case meets both conditions, as my one-skip probe confirmed. A worker that never delivers after restart can escape if that case skips. Require zero skips and one completed deadline record per case. Require full-window records for D-215.
- **F-CTR-06 · TE-02.** `test_contained_restore_db.ArchiveRoundTrip.assert_bounds` (461) derives both limits from the server and checks its own counts. Its paged search drops the rendering, compares two JSON fields per revision and collapses duplicate revisions. A server that understates costs consistently or drops “unconfirmed” from continuation text alone passes this comparison. `test_increment16c8d_db.StatusSurvives` (699–746) similarly uses the retried response’s own size. Its fresh preview discards text and folds rows into a dictionary. A repeated target on the last page can pass with total three. Independently tokenize both wire texts, count occurrences and check the marks on each page. This concerns the oracle even when the ordinary unbounded answer is correct.
- **F-CTR-07 · T17.** In `test_increment16c8c_db.AccountingCases` (185–200, 247–266), a setup preview with no confirmation token returns None and the loop continues. A product that wrongly refuses fresh previews only at the nearly spent grant can avoid the intended changed-set call. Require the setup to succeed on a separate ample grant, then set the tested balance. Require an observed operation for each cell. The concurrent matrix at 473 uses only search, expand, evidence and discovery. A double spend confined to two simultaneous confirmation retries survives. The other mapped concurrent pair is search and expand. W-22 calls T17 executed with body review and propagates it to T169. Qualify both rows and add mixed read/write contention. This is a coverage gap even under the narrower reading of “several concurrently”.
- **F-CTR-08 · T36/T46.** `test_overview_replay_db.OverviewReplay.agree` (245–256) checks structured facts by revision but finds values and labels anywhere in concatenated text. Swapping just the displayed values of two attributed obligations while retaining correct JSON passes. Bind text to the same line, author and status. These tests explicitly give the projection 30 seconds and a raised allowance. The conflict mutant failed in the independent replay comparison.
- **F-CTR-09 · W-4.** `log_custody.Report` filters words before hashing them. For the same three-word fixture, stderr containing SHA-256 of its inner word `red` produced zero hits, while SHA-256 of the long final word produced one. A daemon logging a digest of a short query term passes. Hash every original word before applying the plaintext noise filter.

## Repair 2 and scope of review

F-S1R-08 and -11 NO-PASS as above. **PASS on the specific source repairs** for -09 (split counts, echo path and cold/warm worlds), -10 (two-scope queue, actual starts and separate host-space refusal), -12 (primary WAL range, decrypted descriptor, verified base and negative cuts) and -14 (changing captures, opened snapshots and expiry identities). **NO-PASS for -13 as evidence**, despite the timer count, bounded stimulus and last-pass checks. Aggregate timer counts alone cannot attribute each switch. I ran the three offline `WalOutcomes` controls successfully. I did not run the real-time, fault-path or eight-day replica classes. I could bind the reported replica revision to the export. Later edits changed shared modules, so verdicts apply to the supplied bytes.

I compared selected evidence rows and amendment readings with the recheck, repair report, parts 2–6 reports and W-22. I traced the cited bodies, replay reader, bulk delay, contained restore, credential replacement, upgrade interruption, accounting tap, detection race, upload gate, coverage states, source resend and W-26 name checks. The detection race reaches the admitted span and checks the correction after rebuild and restart. The upload smoke case measures from scheduled arrival. A product that stores the wrong body under each new revision still satisfies its final existence check. Compare reopened bytes with the submitted texts for the report’s durability claim (**F-CTR-10**, `test_stalled_upload_db.py:113–119`).

W-22 maps core and annex obligations. I found no additional wholly missing obligation in the rows checked. For the current export, add `RetrievalCases.T149` to the T149 and T170 cross-references. It exercises four reads on the same session and a reconnect. The two connections are created before the loop, so the “resume” can already exist before any release. A defect specific to reopening a previously used session can pass this test. Open the second connection after the first reads (**F-CTR-11**, `test_increment16c8b_db.py:914–931`).

## Realized results and null envelope

I produced, ran and inspected synthetic results. All material tool findings are above and below. No agents participated. Eight matched single-method controls passed. I applied each exact registered edit once to a fresh copy after its control, using the first intended method. All eight failed there for the intended reason.

| Mutant from `tests/review_mutants.py` | Observed discriminator |
|---|---|
| `o5_q41_refused_right_taken_as_unchanged` | committed instead of void after withdrawal |
| `o5_q41_void_row_decided_as_commit` | restart committed position 67 instead of voiding it |
| `o3_bulk_count_omitted` | 101 explicit targets blocked immediately instead of scheduled |
| `o4_bk11_secret_in_record` | credential scan detected the planted value in the record or log |
| `o6_te02_restore_loses_status` | fulfilled became open on restore, also caught at both search bounds |
| `o1_superseded_record_stays` | T46 replay found the extra coordination row |
| `o5_v60_structure_not_counted` | zero against 2,210 independently counted structure tokens |
| `o5_bk2_one_slow_answer` | 3.230 s against 2 s in the 20-capture smoke case |

Nine product variants in one lineage, the export and eight single mutants. The filesystem, skip and hash probes varied observer inputs only. I inspected the logs including six failed PostgreSQL socket setups and four daemon path-length refusals before the successful short-path runs. PostgreSQL used loopback TCP. A Unix bind succeeded. No selected test remained blocked by sockets. I did not run the separate Q4-1 daemon crash cases, BK-11 daemon gates, replica socket cases, full BK-2, full W-18, predecessor upgrade, model corpus or assembled client. I did not audit all tests, map rows, amendments line by line, or the remaining mutant registry. No host qualification, real user data, statistical selection or holdout. PASS denotes only the named check.

**Authority and identity.** D-209 and D-210–D-216 govern. The D4 0.85 and evidence 1.89 base hashes match the owner records. W-22 names an earlier tree. The local 527-entry SHA-256 manifest binds the export’s source, tests, tools and review inputs by relative filename. Its SHA-256 is `9b85ea0e53b8a78bff98ff130c11672d768d5fbbce07d274b8f6d85d568bd6e7`. The table below gives the principal input hashes directly. File stems under `workplans/active` use the UPMS prefix. All dates are December 2026.

| Input | SHA-256 |
|---|---|
| review_mutants.py | `668f5f7a8da8978445366578507321aa88df3ff6b17f40eac1e51ee1862d765c` |
| D4_Specification_Slice_1a_Core_Candidate_0_85.md | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Evidence_Specification_Slice_1a_Core_Candidate_1_89.md | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
| Increment_16c_Acceptance_Map_W22_2026-12-24.md | `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b` |
| Increment_16c_Closure_Tests_1_Repair_2_Report_2026-12-24.md | `58fd66b8aab3c9e665a68f98ba4e0385ec03bc66515546d53d43971690c93912` |
| Increment_16c_Closure_Tests_1_Sol_Recheck_2026-12-24.md | `e1b4c2cbe230ae83f4b90303f543ef0753c7c09482c9eae8af6f35ba3466c64b` |
| Increment_16c_Closure_Tests_2_Report_2026-12-24.md | `cfca5177bc9c7e16b4c340d7a5a40f4d83c2f3b34965fa33d4ec8cc9cad90c91` |
| Increment_16c_Closure_Tests_3_Report_2026-12-24.md | `94e56e9f0b1b360d99b6289e6c382848174e6e686f38aae0be87fd3a1058f0c7` |
| Increment_16c_Closure_Tests_4_Report_2026-12-24.md | `ebdf425dededbb3b2944788a40e8162da359de21e7a0a575f1f0c403cf700675` |
| Increment_16c_Closure_Tests_5A_Report_2026-12-24.md | `4ef91c1844c382dfaf7fdb5e0401a33bfe3342ad6863888ed28f51c94cfdd808` |
| Increment_16c_Closure_Tests_5B_Report_2026-12-24.md | `df7ac77b65d8e1d1c0e165862a6350c108da98bc914b9beb108030c14a7fc640` |
| Increment_16c_Closure_Tests_6_Report_2026-12-24.md | `cfd55111fe85268a44cb297bc33868ab24952bd781f2846ca1e4c75063cadb2e` |
| Owner_Ratification_D4_0_85_Amendment_1_2026-12-23.md | `d4012fcb6326865d977d5441e66cb9e78e08919312210f8c2b9f7c338f8411da` |
| Owner_Ratification_D4_0_85_Amendment_2_2026-12-23.md | `fbd1cb351e36b52c26715dadb5f72932702ec37ae075f83607c728341277b5be` |
| Owner_Ratification_D4_0_85_Amendment_3_2026-12-23.md | `c64c267771eaf7c3a1dcc8caecaa8c22604f0fa8c8908ff497609070c4ab7028` |
| Owner_Ratification_D4_0_85_Amendment_4_2026-12-24.md | `ad2334816309aef922fda936558c17dace403074baab79b53c0a929f7d89dfdd` |
| Owner_Ratification_D4_0_85_Amendment_6_2026-12-24.md | `df05b332871a6a33ad7034c423dbe8cba3a3207470e2a17035c2fdb60fac4d72` |
| Owner_Ratification_D4_0_85_Evidence_1_89_2026-12-22.md | `b871856c57c1bc8f7b985b2ebf64eafbc06b9fb53a8b339bc11df5363a62d8f4` |
| Owner_Ratification_Evidence_1_89_Amendment_5_2026-12-24.md | `e2ef702ab2a17ef750d425ebcd7f45b6a0f1b40778beed9689246ebcd34ef9e0` |

**Recorded tensions.** I searched the local checklist, recheck, reports, history, ratifications and evidence for SC-G0-01 and F-W26-01 against D1 §11, F621-01 and SC-16C8C-01 against D2’s resource and coverage rules, and the D-215 timing change. D-123 settled the three earlier surfaces. F-W26-01 remains a reading question. T148/T167 distinguish resource outcomes and D-209 records the waiting-span reading. The older timing outcomes retain their original criterion. I found no new conflict requiring a serious challenge. Other branches, hosted issues, private discussion and an independent rereading of the full accepted D1/D2 texts were outside this review.
