# UPMS Review Request: Slice 1a-core Increment 9, Serving Plane I (Analyzer and Lexical Tiers)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 9 against D4 0.51, D2 1.11, annex 6.28 and the approved workplan, and decide as stated in §5.**

## 1. Who wrote what

- **Implementation:** written by GPT-6.2 Sol (OpenAI family, Codex) from Claude's brief. The brief is `.dev/runs/s9/brief.md`, untracked; its SHA-256 is in §2.
- **Integration:** Claude (Anthropic family) made four fixes, after running the tests Sol's sandbox could not run (it refused every socket):
  - **`src/upms/db/migrations/0008_lexical.sql`:** the closing `RESET ROLE;` was missing, so the migration runner recorded the migration under `upms_owner` and failed. Migrations 4 and 5 end the same way.
  - **`tests/test_index.py`, `Concurrent.test_T145_…`:**
    - a misplaced parenthesis passed the language to `Random.choice` instead of `compile_plan`;
    - its waits were a fixed 20 s, which a larger `UPMS_INDEX_TRIALS` outran, so every wait is now `20 + size` seconds.
  - **`tests/test_migrate.py`:** the new canonical table `e1_pruning_incident` is added to the inventory of tables that D4 §5.2 does not list.

  Claude changed nothing else. Astra's review is from outside Claude's family, so it also covers these lines.
- **Reviewers:**
  - **This review (independent):** a Claude reviewer, outside Sol's family. It has not seen Claude's integration notes beyond this request.
  - **Additional, not independent:** Astra (GPT-6, OpenAI family, the same family as Sol) reviews the same package separately. Its review is extra scrutiny and does not count as the outside-family review.

  **The workplan's frozen decision 2** names "Astra's review" as the outside-family review, because it assumed a Claude author. For a Sol author, Claude reads it as requiring a review from outside the author's family. That reading is put to the owner.

Workplan increment 9 is "Serving plane I: analyzer and lexical tiers":
- **D4 scope:** §9.1, §9.2's E0 and E1, §9.3, §9.5, §9.6 and index keys, and `upms-worker` with its role.
- **Main cases:** ML-1, T60, T144 to T147 and SUMM-1.
- **Also touched:** T156 (rebuild) and S-1 (the worker role).
- **Done when:** "Segments publish atomically and encrypted, and agree with the brute-force reference under concurrent insert, merge and rebuild".

Under §4.1, no case closes here; the increment realizes branches. The late dependencies stay with their own increments:
- T60's cross-language branch: 10 and 11;
- ML-1's tag correction: 13;
- T144 and T145's renderings and purge: 10 and 14.

**F-I8BS-01 is also repaired here.** Astra's nonblocking finding on increment 8b: the stand-in's budget counts were labelled `reference_tokens`.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message.

**Reported results:**
- **The suite:** 429 tests, OK, 7 skipped (Unix-domain socket tests, among them the live worker-role and `upms rebuild` test, and the `o200k_base` test), with PostgreSQL over TCP in Claude's sandbox; source `tree_digest` `7130a234e5837e1af5dd9ef9f65e291b3a97acd807f55cf09c7d075da9bf75ee`.
- **The owner's-terminal run, with Unix-domain sockets:** `tests/test_daemon.py`, `tests/test_skeleton.py` and `tests/test_index.py` gave 93 tests, OK, 1 skipped (the `o200k_base` test); the live worker-role and `upms rebuild` test ran.
- **The exit criterion at a larger size:** `UPMS_INDEX_TRIALS=200`, `tests.test_index.Concurrent`: 1 test, OK, in 59 s (the default of 12 trials takes about 3 s).
- **The hand mutants:**
  - **The run:** the runner gives every mutant the full suite, about 7 minutes each, so the 34 `c9_` and the 34 `c8b_` mutants take about 8 hours. They run on this exact tree while you review, and their results are not in this package. The `c8b_` mutants are rerun because `reads.py`, `daemon.py` and `client.py` changed.
  - **Their record:** the new file `tests/review_mutants_result_increment_9.md`, filed with your review.
  - **Your review:** judge the mutant definitions in `tests/review_mutants.py`. A PASS here is **conditional on every mutant being killed by its intended test**; any other outcome reopens this review.
- **Sol's own checks:**
  - **Possible:** only database-free checks (the analyzer tests, an offline exact-agreement check of 108 seeded predicates, six mutant spot checks).
  - **Blocked:** every PostgreSQL test, by its sandbox.

  Sol's report is `.dev/runs/s9/report.md`, untracked; its SHA-256 is in the table.

**Sol raised two possible SERIOUS CHALLENGEs**, given here in its words. Claude has not dispositioned them; please do.
1. "D4 §9.3 and annex R6 item 3 specify different delta boundaries. With published watermarks of 100 and 200, D4 includes positions 101–200 in the delta while R6 starts it at 201. The evaluator follows D4's lowest watermark and deduplicates overlapping spans."
2. "D4 §9.3 and annex R15 leave the hard cadence bound unresolved. A single canonical commit can add more than 10,000 spans before the asynchronous worker sees it. A KMS outage can prevent publication for more than 60 seconds." The worker triggers early (8,000 spans or 45 s); reading I-91 states the residual.

**A stated limit, unchanged.** The pinned `o200k_base` file is not on this machine (reading I-74); sizes are the labelled stand-in's.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§3.1, §3.2, §5, §9.1 to §9.3, §9.5, §9.6, §15) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` | Accepted D2 1.11 (§3, §4) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted retrieval annex 6.28 (R1, R2, R6, R12, R15) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§5.9) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (ML-1, T60, T144 to T147, SUMM-1, T156, S-1) |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 9 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Second_Repairs_Astra_Review.md` | `33ef0f998cdaaa67aa9c5f290c79ed91eace009031c28f114c2023ebfc513fc0` | Astra's PASS of 8b, F-I8BS-01 |
| `.dev/runs/s9/brief.md` | `0a73796ec60784e8e948f657d1af679ca80a1279a56e27286f83c6a70164a83d` | Claude's brief to Sol (untracked) |
| `.dev/runs/s9/report.md` | `a0012d81ee6b7163958015f8e660c30299b06fcf943aa05197908e4650619318` | Sol's report (untracked) |
| `src/upms/README.md` | `a8449a036b9ffb64f4a2eb0ea3ac354523e0601b649e510dcb80de8a538009a8` | Implementation record: increment 9 layout, readings I-83 to I-93, I-82 revised |
| `src/upms/analyzer.py` | `6c30d79041d21167dde8c8c9ccee5bda8dbd3fd4df547d9dc7e5bbeb1e39b134` | Subject (new) |
| `src/upms/lexical.py` | `ee8ee79c978af54dfdf4da905daaba7ce0caac7c3286c174b208772bb21427f3` | Subject (new) |
| `src/upms/index.py` | `de58bf5059f7654cc8b98b0d28436b127d3e73d7b565ddf6775ebf7447d7027b` | Subject (new) |
| `src/upms/index_jobs.py` | `cdba49f6eaec709ee6e85ef4c7c27326452241e9095786cee4e820429dfd96a4` | Subject (new) |
| `src/upms/index_reference.py` | `439236d928c1ce754ab70b6d5af631f12b878256ab024838371e551f7f87ce89` | Subject (new) |
| `src/upms/worker.py` | `4075fdfaaf3aee86310fb5c419b2a1e091c65b9ae63a0d5698e94f8ef146e2d1` | Subject (new) |
| `src/upms/process.py` | `e20a36b97214394b3e4c3a92cf502676b20da7a0490330b992ab1974b3c53a8e` | Subject (new) |
| `src/upms/db/migrations/0008_lexical.sql` | `9dc3b5a908490d36898eb2ed04db990493a1e56b72b3ce0c0a70947e471cb399` | Subject (new) |
| `src/upms/db/migrate.py` | `df8ea40743e03c9263eeae8f568b3acec0ff32a449b2dccb7f755252fe5d9b77` | Subject (changed) |
| `src/upms/daemon.py` | `ba6475a57ccfedeab1e5fb1b0594d93b467baa9b63dfe45eaebb664bd85e49ab` | Subject (changed) |
| `src/upms/client.py` | `ac619a2d70815cc9ce129225277d5da44d950768158e2399d56fd18089de73a0` | Subject (changed) |
| `src/upms/config.py` | `36bf00979f877f43450266c6192148f7baef2e3d0f432de15ffe348fe94165ff` | Subject (changed) |
| `src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` | Subject (changed) |
| `src/upms/cli.py` | `78922f7934f2662c29097dee683ac0dcc78486912201d13319e4aa84d87dfc1c` | Subject (changed) |
| `src/upms/restore.py` | `5a80c51f9ffb90d5057e0f3a13a3da40c954185c15c87f60debc096bf2245b6a` | Subject (changed) |
| `src/upms/reads.py` | `65dbc0bdbcc506edf1b0ca564b06fd38f106c9a9b671ddec2bc11b14d7c7a51b` | Subject (changed): F-I8BS-01 |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` | Context (unchanged): segment, key_inventory, roles |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` | Context (unchanged) |
| `src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` | Context (unchanged) |
| `src/upms/lang.py` | `ba9ba4b8e905ae61b9b4b3238e0338ad0fe216cb38a48630578b790319d4a810` | Context (unchanged) |
| `src/upms/capture.py` | `628cf329f2a1f2d49c1293cb24710f5d7b9a2a567c82e37d014358546477627e` | Context (unchanged) |
| `src/upms/authz.py` | `fdef29fb09985573a7052e88c4fe05dc39063d875e7f8c4b24d1b6a0ac4fd997` | Context (unchanged) |
| `tests/test_index.py` | `658c3bb38d98ffefc65dbc3787383d3db152d8644d5b46f8102e33e682543948` | Subject (new) |
| `tests/test_skeleton.py` | `879949557a173f746cf5836faaeb69631732534cc7f04ce0477334d9e6978c02` | Subject (changed): F-I8BS-01 |
| `tests/test_migrate.py` | `16cd09d9d5680405b7f5467053ea0b531b8d2ebc3bc7235787b2235584faa1fc` | Subject (changed) (by Claude) |
| `tests/review_mutants.py` | `4edaa83653fa17c5d522c008d649a96c88edd25cf52fdca0de01d95eea7c4e11` | Subject (changed): 34 c9_ mutants |
| `tests/README.md` | `6e94ef4525032a4166a582febd1b6cd0f623b338048ed24bde570d635ed97e2a` | Subject (changed) |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` | Context (unchanged) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **The analyzer (§9.1; I-83 to I-85).**
   - Are normalization, tokenization by language, positions and original-byte offsets as §9.1 states?
   - Can a citation point at bytes other than the matched original text?
   - Can a mixed-script or `und` query silently lose part of its text?
2. **Keys and encryption at rest (§9.6, §15; I-86, I-87).**
   - Can any token, term or memory text reach the serving tables unkeyed or unencrypted?
   - Can a wrong, missing or expired key look like "no match"?
   - Can the worker obtain a key, or a unit's data key, that its attempt does not name, or hold one past 60 s?
3. **Publication and the worker (§3.1, §3.2, §9.3; S-1; I-88).**
   - Is publication one atomic step, with its summary, statistics, version and watermark?
   - Can the worker write a canonical table, or read a canonical column indexing does not need?
   - Does a crash between staging and publishing leave the old set serving?
4. **The evaluator (§9.3, D2 §3 and §4; T144 to T147, SUMM-1; I-89, I-90).**
   - Can any plan prune where D2 §3.3 does not allow it, prune on a negated atom alone, or match a phrase across spans?
   - Can the delta be skipped?
   - Can a damaged or other-version summary be used or skipped?
   - Is absence stated only when everything was evaluated?
   - Does a snapshot hold under concurrent publication?
5. **Merge, rebuild and restore (§9.5, §14.4; T145, T156; I-91, I-92).**
   - Is merged and rebuilt output built from the complete surviving input?
   - Do the old segments serve until the new set covers the population?
   - After a restore and before E1 is rebuilt, are lexical plans E1-unavailable with no absence?
6. **The oracle (evidence §2.2; I-93).** Is the reference matcher independent enough to serve as the exit criterion's oracle, given that it shares the compiled predicate with E1?
7. **F-I8BS-01.** Does the `MemoryResult` JSON now name the stand-in wherever it counted?
8. **The tests and mutants.**
   - Do they test what their evidence-case names claim?
   - Is the exit criterion's test truly concurrent?
   - Would each `c9_` mutant, if killed, show what its finding says?
9. **Regression** against increments 1 to 8, in particular the changes to `daemon.py`, `committer.py`, `client.py`, `config.py`, `restore.py` and `cli.py`.

## 4. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what D4, D2 and the annex require, without relying on the readings' rationale. Then compare the assembled code with that.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 9 Review (Claude)` or `# UPMS Slice 1a-core Increment 9 Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's two;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of readings I-83 to I-93, and of the revised I-82.

Then decide **PASS or NO-PASS for increment 9 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so: the owner prefers scoping a claim to chasing narrow edge cases (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
