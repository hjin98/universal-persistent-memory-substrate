# Review of increment 16c-8b, round five, with a closing summary

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This is a cross-family review of the author. I am the same family as the integrator, the closure audits and the Claude builders, so it is not independent of them.
- **Subject:** branch `upms-increment-16c8b` at `da6c38d`, the diff against `6f3d07b` (my round-four record). The diff touches 6 paths:
  - `src/upms/README.md`, `src/upms/db/migrate.py`, `src/upms/db/migrations/0044_manifest_exclusions.sql`, `src/upms/deferred_language.py`;
  - `tests/review_mutants.py`, `tests/test_increment16c8b_db.py`.
- **Test copy:** tests ran in the extracted copy `.dev/rev8b5`. Every file under `src/` and `tests/` there equals the commit's blob, except `_hostcheck_tool.py`, which git stores as a symlink.
- **Protocol:** SSDP 7.2.1. Falsification only. I changed no candidate code and committed nothing.
- **Verdict (round five): PASS with recorded limits.** F-R3-01 and F-R3-03 are repaired, and my round-three tag-drop mutant is now killed. Migration 0044 upgrades cleanly and its index serves the lookup. F-R3-02 is rightly an owner question, though Sol's framing overstates it (see Q3).
- **Closing verdict (16c-8b at `da6c38d`): mergeable**, with the open rows carried by other branches, one Low finding open (F-R4-01) and the owner questions listed below.

## Inputs (SHA-256)

| Input | SHA-256 |
|---|---|
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `.dev/runs/s16c8b5/report.md` | `6a0288e7b0eb440a92707b8fcbcec198a79003e6872548c11915d4258e832f5b` |
| `.dev/wt8b/.dev/wip/s8b/r5-REPORT.md` | `798c0966ddba1b2bb1bedf28c16b38b0273091023b5716a7f7548a93925c3bf6` |
| `.dev/wt8b/.dev/wip/s8b/r5-before.log` | `4ba9ba778dc9f1b7d33960884f7a428c39088cb015223f1b668ea8b7573cecfa` |
| `.dev/wt8b/.dev/wip/s8b/r5-index-before.log` | `abda3719c004ece8ab74bb10aae257a7bb829158c142a6c8b1a95a9584255f9d` |
| Round-one record (`..._Review.md`) | `8a979293cee9eea9cd8a76d9baf8f14ea4aa3fdba8231707410eb1443de1ee05` |
| Round-two record (`..._Review_2.md`) | `ac0499f16f6698bd019b73ae69b50a6d30edd5d8599c9eeffdfebc5b6a99126b` |
| Round-three record (`..._Review_3.md`) | `c5d3fedab0f1c6aed8a7c719a68356d31f1649a27cd1bf65c2210d629b52a7de` |
| Round-four record (`..._Review_4.md`) | `32dcad6d51a98ed43085cc7c898ad8b8f2b4f4361fd0b562d1d1e0347ea15453` |
| `src/upms/deferred_language.py` at `da6c38d` | `fd6f5d50f17362e8794493361b13fd82f2ded9aae817d792456b522d6a36fe37` |
| `src/upms/db/migrate.py` at `da6c38d` | `3a537cb426de999c0f1fafa1611b699d1e6b6d8f6825fb48c447748a641b61cb` |
| `src/upms/db/migrations/0044_manifest_exclusions.sql` at `da6c38d` | `a74f54167b18e3969822ccc490543372692b96fd35e40246517c95e5c5759679` |
| `src/upms/README.md` at `da6c38d` | `08b44801596ee23a587f77a167865341b6c6d2788c284852443060856942e6d8` |
| `tests/test_increment16c8b_db.py` at `da6c38d` | `68b26e5c644c0d8982564afc5d4d1893786acbbeb99b5f55d14ce5d6a3982cf7` |
| `tests/review_mutants.py` at `da6c38d` | `6cd6bc31488957f6e062e836a05430552b3859785a2a1e3c6aa6805b1c794b6e` |

## Question 1: F-R3-01 and F-R3-03

- **F-R3-01, the tagged attempt's restriction tags.** The production code was already right at `80796a4`; the finding was a missing test. `test_F1_man_BK3_tagged_source_stays_deferred_even_after_review` now asserts three things:
  - each cancelled exclusion attempt's processing record carries `['embargo']`;
  - a reader without the tag gets `not_found_or_unauthorized` from `authz.require`;
  - an untagged job's record carries `[]` and stays readable.

  **Before and after:** my round-three mutant `rev_r3_tagged_attempt_untagged_record` survived at `80796a4` and is **killed** at `da6c38d` (`[] != ['embargo']`), as is Sol's identical `c16c8b_r5_deferred_attempt_untagged`.
- **F-R3-03, part one: README I-96** now lists `incomplete`.
- **F-R3-03, part two: migration 0044** adds a partial GIN index on `input_coverage->'excluded'`, and the lookup gains the matching `input_coverage ? 'excluded'` predicate.
  - **Failing before:** `test_F_R3_03_deferred_manifest_exclusion_has_an_indexed_lookup` fails at `31531f4` (`r5-index-before.log`).
  - **Mutant:** `c16c8b_r5_deferred_exclusion_scan` was killed here.
  - **Limit:** the test plans with `enable_seqscan=off`, so it shows the index *can* serve the query, not that the planner picks it. My probe (Q2) covers that.
- **F-16C8B-R5-01 (Low, record hygiene):** Sol's `r5-before.log`, offered as the failing-before run, is an `IndentationError` at import (`test_increment16c8b_db.py:3107`) and ran no test. The before/after evidence for F-R3-01 is therefore the mutant pair above, not that log.

## Question 2: migration 0044

Reviewer probe `probe8b5_db` (`r5-run1-probe.log`):
1. Migrate a fresh database through version 40.
2. Insert 6,000 `input_manifest` rows: language and embedding processors, with and without an `excluded` key, a third of them listing a revision.
3. Run the full migration.

Results:
- **Upgrade:** the database reaches version 44 and the index is valid and ready (`indisvalid`, `indisready`).
- **Query plan:** with default planner settings, after `ANALYZE`, the lookup's inner query plans as `Bitmap Index Scan on input_manifest_excluded_gin`. The tenant and processor are a heap recheck filter, which is correct for a `jsonb_path_ops` index. A hit returns 1 row and a miss 0.
- **Ordering:** `migrate_connection` applies every migration not recorded as applied, in list order, so the gaps (42 unused) and a later 41/43 from 16c-8a apply correctly after the merge.

**Locks and rewrite.** A plain `CREATE INDEX` takes a SHARE lock on `canonical.input_manifest` for the build. It rewrites no table. Migrations run before `require_current` lets `upmsd` serve, so nothing is blocked in service. On a large database the build time scales with the manifests; there is no `CONCURRENTLY`, which a transactional migration could not use anyway.

**Custody.** After `ANALYZE`, `pg_statistic` holds a row for the index expression whose values include revision identities. These are plaintext identifiers already stored in the heap, and `input_coverage` and `input_revisions` are already sampled. They are not protected bytes, which are what migration 0032's `SET STATISTICS 0` rule and 0040's catalogue rewrite cover (sealed columns, wrapped keys, keyed postings). The index holds no sealed or tagged *content*. I see no new custody class. If the owner treats tagged revisions' *identities* as protected, that would apply equally to the existing columns.

## Question 3: F-R3-02 (BK-4's second human)

Sol is right that within one tenant the production index `canonical.principal_one_human` (`0001_canonical.sql:126`, unique on `tenant_id`) rejects a second human; the new guard test shows it. "Cannot without weakening a production constraint" overstates it, though:
- **Weaken the test database only.** The harness can drop that index in its own test database, which leaves production unchanged. 16c6a's `second_scope` already does this, and ENC-1(a) uses it in this branch.
- **A second tenant would not serve.** A human in a second tenant does not exercise same-tenant scope authorization: every canonical row is keyed by `tenant_id`, so the refusal would come from tenant isolation, not from the visibility-before-containment order BK-4 tests.

The real question is whether evidence §2.1's "created by the test harness through the canonical tables" permits that relaxation.

**Owner question (one sentence):** May the BK-4 F-MULTI fixture drop `principal_one_human` in its own test database, as 16c6a's `second_scope` already does, to add a second same-tenant human, or should evidence §2.1 accept the existing service-principal reader as BK-4's second principal?

## Question 4: BK-11's new checks

Real owners at process level:
- **C1/C2:** a restore staged by the `upms` archive command, then `upmsd` launched with `restore.before_log_apply` and `restore.after_replay` held as failpoints. C1 asserts that every principal kept its fields while its credential hash changed, and that permission, configuration and grant rows equal the archive's. C2 asserts that the decided permission revision and the narrowed grant were replayed and the principals were not changed again. The checkpoints are released through the held process's stdin.
- **(f):** after C4 the test archives again, destroys the data directory, restores, acknowledges by the re-authenticated owner, checks the credential gate against the retired credentials, and checks that both earlier tokens are refused.

These need Unix sockets, so I could not run them. Their four mutants are unverified here.

## Question 5: mutants

Of the seven round-five mutants, three can run without Unix sockets. I ran all three, and all three were **killed** (`r5-mutants.log`):
- `c16c8b_r5_deferred_attempt_untagged`;
- `c16c8b_r5_bk4_second_human_allowed` (unique index made non-unique → "the same-tenant second human was accepted");
- `c16c8b_r5_deferred_exclusion_scan`.

My `rev_r3_tagged_attempt_untagged_record` was also killed. The four `bk11_*` mutants are socket-bound.

## Closing summary across rounds one to five

**Findings by round:**
- **Round one (`d6b4a75`, NO-PASS).** F-16C8B-01 to -09, all repaired and verified in round three: `key:` back to base behavior exactly; X7 bounded at all three sites; deferred-language exclusions recorded once and tagged; F-MIX through the real detector; `plan_ref` refusal per D4 §10.1; T145 oracle distinguishing `incomplete`; X18 positive control; BK-4 through MCP. SC-16C8B-01 and -02 were withdrawn as misreadings.
- **Round two (`561d142`).** F-R2-01 to -06, all repaired and verified in round four: E2 near-expiry; work-bound tests and reason strings; X27 through the worker lane; BK-5 provider copy; the BK-10 mutant; the skip guard.
- **Round three (`80796a4`).** F-R3-01 and -03 are repaired here. F-R3-02 is with the owner (Q3).
- **Round four (`31531f4`).** **F-R4-01 (Low) remains open:** E2 retries only around the body fetch, so a lease that expires while a segment is decoded leaves that segment `incomplete`. That is an honest, never wrong, answer, and E1 handles the same case. It was not in round five's scope; carry it to the next build on these files.

**Owner questions to carry**, none of them blocking the merge:
- **F-R3-02:** the BK-4 second human (Q3).
- **ENC-1(h):** its coordination-key branch can only pass vacuously. D4 §9.1 item 4 defines no coordination-key E2 extractor. Drop the branch from ENC-1(h), or define the entry in D4.
- **V-10 / F-MIX:** the pinned detector tags the English runs `und`, where evidence expects `en`.
- **CH-1:** reference byte agreement awaits OQ29.
- **X27:** no similarity proposals during an A rebuild (`worker_saturated`). A stated limit to accept, not a conflict.
- **X31(i):** Sol's proposed reading that a key resolves only by its opaque ID.
- **Workplan §4.1:** T97, T155, T168 and X6 deferrals to increment 20 need an amendment. T97's accelerated-clock year is buildable now.

**Merge with 16c-8a (`e97d2a3`).** A dry-run three-way merge from `d623bf4` (old-form `git merge-tree`, which writes no refs) conflicts only in `src/upms/db/migrate.py` (adjacent list entries 41/43 vs 44), `src/upms/README.md` (adjacent reading rows) and `tests/review_mutants.py` (appended blocks). All three are mechanical. There is no semantic overlap in the lease code: 16c-8a's worker keys are issued fresh, and 16c-8b's checkout change applies only to cached keys on daemon read paths (round four).

**Open rows.** Open rows stay due in 16c, carried by the Claude builders (backup rows BK-1, -2, -3, -4, -6, -7, -11 remainder, Q4-*) and the other 16c rows Sol listed:
- T04, T155, T159, T168, T97, TE-02, X3, X6, X7, X21, X24, X25, X31(d), X31(v), ENC-1 remainder;
- HC-1, CH-2, ORD-1, Q3-5, T17, CM-1;
- full F-ENV serving runs.

**Not established by my reviews:**
- the whole suite at `da6c38d`;
- every socket-bound test (archive, BK-5, BK-11, T13, X18, `S1_live_worker`);
- about half of the registered mutants;
- F-ENV at scale.

The integrator should run the whole suite, with Unix sockets, after the merge.

## What I ran (round five)

All runs were `nice -n 19`, one process at a time, in `.dev/rev8b5`. PostgreSQL ran over TCP because my sandbox refuses Unix sockets. Logs are in `.dev/logs/r16c8b/`.

| Run | Result |
|---|---|
| `r5-run1-probe.log`: `review_probe6.probe8b5_db` | upgrade, plan and statistics as in Q2 |
| `r5-run2-modules-tcp.log`: `tests.test_increment16c8b tests.test_increment16c8b_db tests.test_migrate tests.test_increment16c6b_db` | 125 ran in 401.7 s, **OK**: 1 expected failure (CH-1), 16 skipped (Unix sockets or standby). F1-man, both F-R3 tests and the hub-custody upgrade passed |
| `r5-mutants.log`: `probe7/run_mutants8b5.py` | 3 registered and 1 reviewer mutant, all killed |
| `git merge-tree d623bf4 e97d2a3 da6c38d` | 3 files with mechanical conflicts |

| File (`.dev/logs/r16c8b/`) | SHA-256 |
|---|---|
| `r5-run1-probe.log` | `ea74bbbaa161d36188aef8916acbbfb0aff3b094ed83f4f6bc674bbd99fc3886` |
| `r5-run2-modules-tcp.log` | `5e49e20631df1e35483f8ec83d172f6e8c3389b1005890dd55bdde2adb4a2782` |
| `r5-mutants.log` | `1548f4a664c0d9658a05a6a95c6292cf9acbafda4d1049a9ba000095e373097a` |
| `probe6/review_probe6/probe8b5_db.py` | `4b132d62b26d3037386e91f185c3c66dd419550fc85af44443bdd60463d9979e` |
| `probe7/run_mutants8b5.py` | `f2444a944b55a625c8ba413a387eda24548822acfd65311686a5334df476061a` |

## Answers

- **Material findings:**
  - Round five: F-16C8B-R5-01 (Low): Sol's failing-before log for F-R3-01 ran no test.
  - Still open: F-R4-01 (Low).
  - The owner questions listed above.
  - Every other finding of rounds one to four is repaired.
  - I launched no agents.
- **Realized results:** development checks on synthetic fixtures.
  - Examined: the round-five diff, four modules over TCP, a migration upgrade probe, 4 mutant runs, a dry-run merge.
  - Not examined: the whole suite, socket-bound tests, F-ENV at scale, timing envelopes, gate evidence.
- **Variants:** one probe. No selection and no held-out data.
- **D1/D2 authority:** none relied on, none searched. My judgments rest on D4 0.77, evidence 1.79 and workplan §4.1.
