# Increment 16c · T1 and T3 acceptance tests · 25 December 2026

**NO-PASS overall.** SSDP 7.2.1, D4 review by Codex (Sol), of the Claude-authored additions in the supplied merged export. Judgments apply to the claimed increments of evidence.

| Question | T1 | T3 | Together |
| --- | --- | --- | --- |
| 1. State, observation and independent expectation | NO-PASS | NO-PASS | NO-PASS |
| 2. Two product findings and their tests | NO-PASS | — (T1 only) | NO-PASS |
| 3. Boundaries of coverage | NO-PASS | NO-PASS | NO-PASS |
| 4. Failure for the named reason, executed sample | NO-PASS | PASS | NO-PASS |
| Piece | NO-PASS | NO-PASS | NO-PASS |

## Material findings and shortest repairs

- **F-B3-01 · T1, X25 (8c, QueueOrder and QueueProcesses).** F-T1-01 is real. With capture still active, ordinary indexing is refused. Release capture before the A request and embedding starts ahead of waiting E1. I reproduced that inversion. D4 §16 and X25 order work, so sorting an obsolete list once is insufficient. But line 1346 requires reaching the embedding request. A correct worker that ends the pass on deferral fails there. Conversely the no-A branch substitutes the waiting set for actual starts. Race the checkpoint against pass completion, accept a clean deferral, then require progress in a fresh pass. Assert priority among eligible ordinary jobs independently of the schedule returned by the server. The process test copies that schedule and additionally fixes the sweep last. D4 reserves sweep capacity separately and specifies no such serial order.
- **F-B3-02 · T1, RL-1.** F-T1-02 is material and the disable regression is right. D4 §§14.4–14.5 contain the unresolved scope and expressly allow disable with a complete local log after continuity proof. The owner can change protection while the operation stays contained. I reproduced `restore_unresolved` on disable after proof. `test_restore_assembly.py:2070` never attempts resolution first. A build that permits resolution with no standby would still fail this test, yet the two-way lockout would be gone. On the same fixture first assert the unresolved position, enabled mode and exact standby refusal with no decision, then disable, check containment persists and resolve. Keep the present disable assertion. The reported alternative of provisioning a standby was outside this run.
- **F-B3-03 · T1, X3 (8a:1378–1396).** Attempt identities, uncertainty through restart, new manifest, completion and publication answer X3. The report’s “in full” goes further. The program comes from the attempt itself, classes and tags from the post-retry store. A shared wrong program label passes, as does an unchanged manifest paired with a worker that drops a note. The exclusion check projects only IDs. Pin the fixture version, classes and tags before dispatch, compare actual worker inputs and exclusion reason, or narrow the claim to persisted metadata consistency. Fields and lineage are already disclosed.
- **F-B3-04 · T3, T56 (6a:715–752).** The 1,000/1,001 boundary passes on **L1**. Evidence requires **L0**. An L0-only error at 1,001 passes both this test and the older reduced-limit test. Run both reads at L0 as well, with a positive line control. Keep the disclosed frozen clock. The scope-count issue is separate.
- **F-B3-05 · T3, T168 (8c:1689–1818).** The hourly check reads internal states and aggregate debt. Per-deletion status is checked only after the loop. Status could hide two failures at hour 24 and catch up by hour 30. Check every public state at each miss. The burst test pages exact results, but inspects only the first semantic page and looks only for IDs. A later semantic page or target-only snippet without its ID escapes. Seed a unique payload marker, demonstrate a semantic hit before deletion and check every page for ID and marker after restart. Keep the existing exact, structural, expansion and survivor controls. The separate S-9 kill proves eventual state and two search samples for one deletion.
- **F-B3-06 · T3, T97 (8c:2012–2145).** The inventory omits the new correction revision from the independent set while adding the redaction replacement. A cleanup losing only the corrected payload can pass because growth comes from the same event rows and the byte floor excludes changed events. Add each correction result ID, check its expected payload, and compare the entire eligible event set. The ledger’s unreferenced release witness is selected once. Recheck absence of rights at the later processing commit. The full-size setting still batches arrivals on day one despite Amendment 4 §6. Distribute arrivals before claiming the amended year.

## Other row judgments

**T1.** T148/T167 B is inherited and limited as stated. X25 exercises real competing processes, reserve refusal and recovery with synthetic free-space reporting. BK-10(i) checks both lost replacements, unchanged canonical tables and log on refusal, containment, warning before consent, denial, repair and fresh redaction. Check the offered targets too (§14.4). V-16’s structural run binds the actual commit range by transaction ID and checks durable names against listing. The forced switches and clock jump cannot qualify Amendment 5’s 900 s branch. T13(d) checks two post-base rows and readable objects. Both calls use the same default text. Use distinct markers and compare restored bytes to detect payload aliasing. W-18 is explicitly a 4 GiB smoke run. Job counts and a generic refusal do not demonstrate both tiers stopping or a purge rewrite concurrent with growth. Start the purge during growth and trace admissions by tier for the full run.

**T3.** T16(a)/V54 checks erased object and destroyed key after injected rollback and resume with a retained control. Real upgrade remains open. T145 compares the same seeded 1,000 plans at four states, explicitly excluding deleted revisions. The shared snapshot can silently lose an unrelated survivor on both sides. Assert the fixture’s complete expected revision population at each phase. Preserve the reported incomplete run. T159 independently counts eligible spans before indexing and applies the language rule afterwards. Equal totals can hide exchanged members. Add separate language and embargo windows. The stated scale, client, study, migration, text and R13 limits stand. The year’s monthly growth and local inventory checks do not provide a service inventory report. T168’s injected stall and exception restart cover only their small trajectories. No full workload or joint overload/crash conclusion follows.

## Execution and mutant attribution

I produced, ran and inspected realized fixture results and reviewed the authors’ reported results. In the merged tree 15 selected controls ran, 13 passed and only F-T1-01/02 failed. Passes were case B, both other X25 controls, X3, BK-10(i), V-16 structural delivery, T13(d/g), T56, V54, T168 overload and burst restart, S-9 and T159 at 240. Unix sockets worked throughout after shortening the temporary path and normalizing the model paths. Initial path setup errors excluded. No socket skips. Logs inspected individually. Fixture credentials only.

Six distinct supplied single-edit descendants of this merged source ran in scratch copies, three per piece, with unchanged intended tests and green controls. Eight invocations including two T168 import failures retried with the missing tools tree. No tuning, generated variants, agents or held-out sample. Prefixes below identify unique definitions in `tests/review_mutants.py`.

| Mutant | First discriminating observation |
| --- | --- |
| t1_x3_manifest_names_another_model | PASS. Both attempts disagree with the pinned model digest. |
| t1_bk10_any_answer_resolves | PASS. “No” already wrote a disposition. Later failures follow that write. |
| t1_x25_sweep_before_the_queue | NO-PASS for attribution. Timeout at 8c:1441 awaiting refusals with the table locked. Consistent with the author’s checkpoint account. No observation of the lane that started. Trace lane entry before the lock wait and assert the named inversion directly. |
| t3_v54_erased_object_kept | PASS. Both objects present at rollback. The mutation prevents erasure before migration as disclosed. |
| t3_t168_crash_keeps_half_a_rewrite | PASS. Published segment map changed across the injected failure. |
| t3_t168_failed_debt_hidden | PASS. Zero bytes at hour 24 despite failed deletions. |

For the other 19 I read the edits and reported results only. The T1 author reports a cut refusal before the payload checks, the T56 stale mutant a final release refusal. Both are indirect. Retain the guards and add observations of replay position and pre-release hub candidates respectively. The T3 rewrite-progress mutant has no reported process kill. I exercised S-9 only on the control.

## Basis and null envelope

Read T1.diff, T3.diff, the two Boost reports, affected merged tests and fixtures, mutation definitions and relevant worker, resource, manifest, restore, log, lifecycle, discovery and rewrite paths. Applied the named rows, D4 0.85 and evidence 1.89 under the owner records through Amendment 6 (including Amendment 4 point 6 and Amendment 5). Both authors cite d0a90b4. Results here belong to the supplied merge.

Searched W22, the full-size scaling integration check, active reports and semantic history for D1 hidden-work and D2 exactness tensions. Located SC-16C8C-01/F-080-01 and F-A4-14 as settled in the map, F-D122-01 and F-D207-R3-01 as residual text debt, SC-D205-R3-01 as answered and Amendment 6’s single-span evaluation limit as open. F-FS7-04 remains a T145 scale conflict with evidence, not a D2 sample-size ruling. F-FS7-02 remains open for T159. I could not reach branch-only records or the authors’ private probes and did not independently replay the D1/D2 studies. No new upstream challenge found. T3’s R13 measurements and E2 expiry diagnosis remain author observations here.

Null limited to the reviewed assertions, schedules and fixtures, with loss, disclosure, wrong ordering and false coverage counted as material. No rerun of the full suite, real-time deadline, allocation growth, pilot year, T145, full corpora, live client or study. Six mutants cannot qualify either catalogue. This review grants no acceptance.

Input SHA-256 (reports in the same directory)

- `T1.diff` `52bcee205c648be19e321b2278a84bca860e8d61adde31240bf0fe6adaf9855a`
- `T3.diff` `f1e217a4c744ea6550791f46d902705e5837f54b5debc945409d1475ce8473e7`
- `UPMS_Increment_16c_Boost_T1_Report_2026-12-24.md` `d87f65c581721f4f4f92441d7b6c0a598b02967a17705d1d494ba11d2556861b`
- `UPMS_Increment_16c_Boost_T3_Report_2026-12-24.md` `674caa3cf51c3a9732d9d73f4e9d37fada7505270364ce075408c3b60604cf63`
