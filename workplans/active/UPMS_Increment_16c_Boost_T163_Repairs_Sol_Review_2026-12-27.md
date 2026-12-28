# B76 outside review of F163 and T163

**Overall NO-PASS.** SSDP 7.2.1. Codex reviewed the Claude lead's repairs and the Claude agent's tests. The subject is the F163 export, identified by SHA-256 of the supplied F162→F163 diffs below.

| Question | Verdict |
| --- | --- |
| 1. Confirmation retry | **NO-PASS** · F-B76-01 |
| 2. Index request binding | **NO-PASS** · F-B76-02 |
| 3. Restricted E2 names and staged parts | **NO-PASS** · F-B76-03–04 |
| 4. Due deletion reader | **PASS** for the barrier wait question |
| 5. T163 evidence | **NO-PASS** · F-B76-05–07 |
| 6. Removable code | **PASS** · F-B76-08 |

## Findings

**F-B76-01 · Must · Two overlapping replies lose the token of a completed delivery.**
`src/upms/deletion.py:344–355,464–469,514–524,549–561` checks the previously read token before the release transaction and writes its replacement within that transaction.
I admitted two deliveries of one changed preview, finished the first send while the second remained committed, and retried. The retry returned the same preview ID with a third token. Finishing the second send is ordinary scheduling and need only be delayed. A concurrent pair that both read the earlier state can also overwrite each other. See `scratch/logs/b76-overlap.txt`.

An isolated serial retry of a cancelled right works.
`sending` and `uncertain` do not prove delivery. Issuing a candidate for a new authorized delivery is safe, but the old right must remain tracked and the retry must leave it unable to authorize confirmation unless its send is proved. An open applicable fence can still block the new release.
Tokens and historical lookups are session-bound (`daemon.py:1925–1931`, `deletion.py:369–381`), so another session cannot recover the original operation with its token. A deletion confirmation has no age limit in `tokens.py:46,148–158`. A clock rollback can leave the original token valid while the newer stored token appears more than 300 seconds in the future. Verification can also fail under a different server key. The broad suppression still echoes an invalid stored token.

Cheapest repair. Keep candidates tied to their completing release. In the send-end transaction pin the first proved token for the preview and session. Recheck that binding under the release commit lock and rebuild if it changed. Retire proved unsent candidates and retain unresolved rights for the fence. Verify a stored candidate before reusing it, and reissue only after current preview and session validation. Exercise opposite send orders, a lost send-end, and replay from another session.

**F-B76-02 · Must · Index bindings and first answers are incomplete.**
`src/upms/index_jobs.py:755–791,845–871,924–930` now finds the other scope in all four tables. The single active tenant committer serializes the lookup and write (`committer.py:419–451,773–783`). A simultaneous rotation and rebuild in two scopes produced one acceptance and one conflict.
A same-scope retry avoids a second job but returns the live state after publication. Both answers changed from `pending` to `published`, with stable rotation version. The initial `pending` described a durably accepted job. An A rebuild also checks eligibility before finding its prior binding. Conversely, a queued rebuild's ID subsequently admitted an ordinary capture. The standard binding lookup has no reciprocal index check. See `scratch/logs/b76-index-targeted.txt`.

Cheapest repair under §6.2 with Amendments 13 and 28. Bind both admissions through the canonical request path, in the enqueue or reservation transaction, and store the enqueue or reservation receipt. Resolve rightful replays under current authorization before new-work eligibility. Keep rebuild status on the explicit status path. Reconcile legacy rows with their owners before accepting an ID a second time. The four table fix alone settles the reported two-index-operation race.

**F-B76-03 · Must · A restriction misses names reached through rendering links.**
`rendering.py:29–49` permits only an event as the copied source, but an edit may link to a rendering, and `authz.py:238–254` follows that link recursively. `index_jobs.py:119–129,1222–1229` checks one hop. A rendering of ordinary text can link to a first rendering of a now-barred source. A new E2 body still contained the second rendering's name. In the reverse direction, `scope_controls.py:120–128` passes only the target and its direct renderings to `deletion._affected`; its declaration lookup misses notes that name the second rendering. Thus a staged part or an in-flight job in the note's scope can survive the tag. See `scratch/logs/b76-e2-witness.txt`.

E2 merge replans surviving spans and extracts fresh fields (`index_jobs.py:1012–1020`, `worker.py:610–650`). It fixes direct stale names but repeats the indirect omission. The slice offers tag addition. An out-of-band removal can leave an omitted name absent until re-extraction, and this review found no accepted live removal path. Cheapest repair. Share a cycle-safe dependency walk for filtering and its reverse for fencing. Cover both source and edit links and the declaring scopes. Refuse unproved dependencies at the bound. Test the indirect case at build, staged switch and merge.

**F-B76-04 · Must · Staged withdrawal can restart unaffected work.**
`src/upms/scope_controls.py:113–128` retires by canonical names even when the tag already stands. A newly staged E2 part can contain the declaring note with the name already left out, then be retired by repeating that tag. The same false hit is possible with another tag that makes no additional entry ineligible. Amendment 27 A requires actual input/dependency binding and preservation of unaffected staged parts. The current switch checks catalog, epochs and backed rows (`index_jobs.py:1095–1124,1365–1396,1463–1464`), without a staged E2 referent manifest to justify that inference.
Cheapest repair. Skip stage retirement for a no-op tag while still fencing older sends. Bind the dependencies actually included in each staged part and compare them to durable restrictions at switch under the commit lock. Rebuild only the unproved parts and their dependent continuations.

**Question 4.** `src/upms/purge.py:728–745` enrolls before the snapshot, drops the computed preview, and exits custody before entering `ops.run`. `deletion.py:255–324,721–727` uses snapshot metadata and does not wait for the barrier. A concurrent removal can wait for that snapshot to close, but there is no application lock cycle here. A stalled database read can still run out the barrier deadline. The rb71 test observes registration, not the wait relationship. Its claim that the look opens texts is inaccurate.

**F-B76-05 · Evidence must · The reader inventory counts functions, not call sites.**
`tests/test_readers.py:32–49,729–783` found the new function with the supplied T163 mutation. It passed with a second direct registration inside the already listed `IndexJobs.input_fields`. That insertion is itself a new call site. Aliases, package subdirectories, async definitions and some receivers also escape or collapse in the AST scan. The stack match identifies a function and does not establish registration before opening. A worker method in the table is only a reference. Its separate worker test ran and passed (`scratch/logs/b76-worker-custody.txt`).
Cheapest repair. Compare a per-call-site inventory and observe which registration precedes the first protected receive/open, including wrapper and child paths. Add both structural mutants and run the worker case explicitly.

**F-B76-06 · Evidence must · A repair test depends on order.**
`tests/test_index_rebuild_db.py:1430–1461` leaves a rotation pending in `self.a`. The next test's E2 append can fail with `index_not_due` before tagging. Both cases ran in one class and showed the failure. The rendering test passed alone. Cheapest repair. Give each case its own fixture or finish the rotation before leaving the identity test. Inspect the staged part as well as the in-flight attempt.

**F-B76-07 · Evidence must · T163 adds useful controls but leaves accepted oracles open.**

| T163 test or evidence row | What the test establishes and what is missing |
| --- | --- |
| W-62 changed preview / W-55 | Stored void precedes the second removal at both cuts. A third case confirms by preview reference. The three separate W-55 controls passed, including the four competing save kinds. W-62 still needs each save's durable once-only effect checked on the stated trajectory. |
| W-62 lost reply | Serial cancellation, new token, stable next replay and successful confirmation. Add the overlap, uncertain end and session controls of F-B76-01. |
| W-63(a), 8e | L1 in three areas, L0 and the context start, including the seven-day fallback bracket. Checks the intended area and start. The named later-start fault can manifest as an unwanted refusal. |
| W-64 content pages | Checks both forms across page kinds and owner/agent; the deadline and empty branches inject assembly outcomes. W-47 equal-work and mode-specific coverage remain separate. |
| W-64 no row fits | Checks the notice with recovery and the bare envelope. Missing a status-sentence negative assertion on the bare envelope, a checkpoint-sentence negative for owner recovery, and the named-task tight bound. |
| W-90 R3 vector | Search hit and unchanged vector bytes under a stand-in query. A needless re-embedding that reproduced the bytes would pass. Observe calls or stable body identities and exact-tier withdrawal. |
| W-90 R3 restore | Four useful restore controls. The between-cut excludes the blocked payload, while the earlier cut plus log exercises removal of bytes. Still need pre-ack gap presentation, post-ack containment/tier rules, and the combined expired-input control. |
| W-90 R4 holders | Observes selected denial claims and clearance. Does not cover each registration race, fixed-byte-only versus source-holding senders, late reply disposal, restart and child inheritance. See F-B76-05. |
| T180 U1 redaction | Compares in-time and late redaction, no pre-entry effect, and retry. Needs positive wait-hit checks, distinct input/attempt clocks, the boundary at equality, late key non-installation and the other named routes. |
| T180 U2 private act | The two cuts permit a single private open and refuse the next use. The log, SQL and publish admission/effect cuts are separate obligations. |
| T180 U3 rebuilt batch | Checks reopen evidence and catalog coverage for E1, E2 and A. `test_long_text_index_db.py:882–888` checks backing rows, so corrupt or incorrect published bodies with intact metadata could pass. Actually decode the rebuilt bodies and open the survivor. |
| T180 U5 archive pin | Observes pin at the cut check and its end after the job. Check the failed covered act's boundary and retain the restore and upgrade controls. |
| T180 U7 finished answer | Checks `begin_send` authorization after three changes and the in-time/late no-change control. Broken wire transmission could pass. Observe the admitted bytes and no new unwrap, and exercise reassembly, substitution and a send already admitted. |
| T180 U9 archive keys | Export and encrypt with an ordinary unwrap control. The string scan is only a call-site clue. Run the authorized imports and check the actual service boundary. |

The cheapest evidence repairs are local assertions at the named boundaries and independent controls for each missing variant. Keep the earlier evidence rows open until their full trajectories run. The F163 CM8 case passed and uses separate IDs for rebuild and rotation. The reported F-T163-02 case no longer failed here.

**F-B76-08 · Removable code.** Inline `self.log.settle()` at `src/upms/logged.py:199,769` and remove `_settle` at lines 188–190. Its request argument is unused. Preserve both lock sites and the RL-1(i) ordering. Re-anchor the literal mutations at `tests/review_mutants.py:14356,14456,14556` to the inlined call. In `tests/test_readers.py:751–757` the unused worker callable can be replaced by an explicit inventory label and an independently selected test.

## Basis and limits

- Read the three diffs, the GB71 and T163 reports, changed test bodies and local callers. Matched D-209's D4 0.85 and evidence 1.89 and the relevant ratified drafts for Amendments 10, 12, 13, 15, 16, 21, 27 A and 28. Read the consolidated 0.86/1.90 excerpts as reading aids. The full governing set is Amendments 1–23 and 25–28. The review checked the clauses named above.
- Material findings are F-B76-01–07, with tool-observed overlap, identity, E2, inventory and fixture-order results identified above. No agents contributed. F-B76-08 is cleanup. The implementation and evidence findings require D4 disposition. No new serious challenge to accepted text was found.
- Produced, ran and read synthetic test and mutant results. The null envelope covers selected PostgreSQL TCP tests, fixture restore/archives, synthetic model inputs and auth/clock/order controls. Full suite, 18-fault campaign, production providers, real suspend, replica outage, independent process/wire cuts beyond the named worker test, additional restore branches and throughput qualification remain outside this review. No selected test was skipped because of a blocked Unix socket. A lost reply plus an independent recovery-path outage remains a double-fault limit. No scientific or acceptance result.
- Variants: three executable product states, unmodified F163 and two one-change F163 inventory mutants. The first adds custody to `unprocessed_spans` (T163's supplied fault), the second to an offset branch of the already listed `input_fields`. The first was killed, the second survived. The extra witnesses exercise unmodified F163. F162 was read as the diff parent. No scientific or parameter variants.
- Searched W22/W26 references, input reports, reviews, ratifications and semantic history. Found F-D122-01's editorial predecessor label, D-209's settlement of SC-16C8C-01/F-080-01 on waiting spans, D-214's hidden-coverage clarification and F-W26-01's open D1 §11 marker question. F-A20-23's repeated-offer warning remains separate.
  W22 records SC-D205-R3-01 as settled. Found the D2 §10.8 editorial residue F-D207-R3-01 and F-GB71-02's unresolved retry-age question against D2 §8 item 2.4. The D2 1.18 text and D-208 package were unavailable in this export and inspected local refs. Hosted issues, private deliberations and absent logs were out of reach. No new D1/D2 contradiction established.
- Read the baseline logs `b76-repairs-short.txt`, `b76-e2-isolated.txt`, `b76-pages-readers-short.txt`, `b76-timing-short.txt` and `b76-w55.txt` under `scratch/logs/`. The baseline groups ran 5 (1 failure), 1, 8, 7 and 3 tests, respectively. The latter four groups passed. Inventory logs `b76-mutant-new-function.txt` and `b76-mutant-second-site.txt` each ran one test.

| Input | SHA-256 |
| --- | --- |
| `scratch/1-product.diff` | `35fbd509f8476748d8deb2fdc469e235c1bf013141d53f29d7ee58f8cea549a7` |
| `scratch/2-tests.diff` | `e7e6f5c25289fd8fde6386d73ac0ad0315d7fffc19d3ba478202eef55c7300a7` |
| `scratch/3-faults.diff` | `2440d7a8aef7e4359dc7cec2ee818d993dbc7ee7e1ebce31dcd69da7cdb7e316` |
| `UPMS_Increment_16c_Boost_P76_P77_P78_Gemini_Review_2026-12-27.md` | `f29efc548180e941d218d88193e70869c91d3ba283607ecc2b0ddfc58a114a38` |
| `UPMS_Increment_16c_Boost_T163_Report_2026-12-27.md` | `294ed0533adb1a6effefa1c3a422112515fc9c84d7cbbcdaaaf80f3649f342d5` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |
