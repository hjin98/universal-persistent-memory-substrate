# UPMS Slice 1a-core Increment 9 Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), Anthropic family. The repairs are by GPT-6.2 Sol (OpenAI family), so this is the outside-family review.
  - Claude (my family) changed `tests/__main__.py` and the module selection in `tests/review_mutants.py`.
  - I read those changes. Astra's review is the outside-family review of them.
- **Harness:** Claude Code (Claude Agent SDK), as a read-only review subagent. I applied the `software-design` independent implementation-review procedure under SSDP 7.2.1; no `protocol_version` is assigned.
- **Date:** 23 November 2026.
- **Read-only:**
  - I created, edited, renamed and deleted no file.
  - I ran no tests, mutants or PostgreSQL.
  - My only computation was in-memory Python, run with `-B` and `PYTHONDONTWRITEBYTECODE=1` (`.dev/env/bin/python`). It called `analyzer`, `lexical.compile_plan`, `index._exact`, `index._applicable_rules` and `index_reference.match` on literal strings.
  - `git status --short src tests` was empty.
- **Independence:** as instructed, I did not read Astra's increment-9 reviews. I read Sol's repair report and the repair brief.

## 2. Files and hashes checked

All hashes match the request's table. I recomputed them with `sha256sum`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9.md` | `b719ef256db07634ce6e9b453f446eb55dd271f19557080a1d2325912816e7b3` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Claude_Review.md` | `bc385b80af8f0926e0971404240fdc34dd07dcc26374d821f565b2ae950b6ff5` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Astra_Review.md` (hash only; not read) | `0f2b1d20c7c1f4ce3c15fa5a73a109b497ea9658d876e1b042e8a24488a6345c` |
| `.dev/runs/s9r1/brief.md` | `67f73dadbd3f7a017630a3b8fba1c721c1579610fd1f7d75e0b2a7f2dd0cfada` |
| `.dev/runs/s9r1/report.md` | `a59d8bbddec497ac03b715bf4c0efecc52ac133f02bfe6869c315d2e3adbe1d8` |
| `src/upms/README.md` | `4838e7db8b2cb427d246409e2f3b4ef8939b3cdd1607b8e9edc47ec97487c7c1` |
| `src/upms/analyzer.py` | `8138a6a7637500c636e26088fafbde7db0fc50a2409e3d35ebdf58255e5acdcd` |
| `src/upms/lexical.py` | `27315a72533d5c2bc5269ed7188887e619a7b796d08e0cd405d3cba7c54f820b` |
| `src/upms/index.py` | `54c6e75cd6927a05e29182ccec86fd917ab66ec2966197c89adeebaf661b4ecb` |
| `src/upms/index_jobs.py` | `bcedcad3e8708a3e5f1ec467ec6514785447607d5b8867c061154f1b5c4fd1f5` |
| `src/upms/index_reference.py` | `dc4ff378bb11f304bba76461c57e48ae744303ee49b9efc353fa3eeeecc3efed` |
| `src/upms/worker.py` | `a20f67cbf6bf422a51c823dacde3e6fa15790e2e15ae97e44a5e166ceb3df3c1` |
| `src/upms/cli.py` | `e2cc5c0cfdb538b70cddb36e90f48809372aa7c0766d38448f48f3eefb814a89` |
| `src/upms/mcp.py` | `9bf1607c2bf8fd3ec70db4cde95e05919e31a387b7e579ae4c657e24ea982dcf` |
| `src/upms/process.py` | `e20a36b97214394b3e4c3a92cf502676b20da7a0490330b992ab1974b3c53a8e` |
| `src/upms/db/migrations/0008_lexical.sql` | `9dc3b5a908490d36898eb2ed04db990493a1e56b72b3ce0c0a70947e471cb399` |
| `src/upms/daemon.py` | `ba6475a57ccfedeab1e5fb1b0594d93b467baa9b63dfe45eaebb664bd85e49ab` |
| `src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` |
| `src/upms/client.py` | `ac619a2d70815cc9ce129225277d5da44d950768158e2399d56fd18089de73a0` |
| `src/upms/config.py` | `36bf00979f877f43450266c6192148f7baef2e3d0f432de15ffe348fe94165ff` |
| `src/upms/restore.py` | `5a80c51f9ffb90d5057e0f3a13a3da40c954185c15c87f60debc096bf2245b6a` |
| `src/upms/reads.py` | `65dbc0bdbcc506edf1b0ca564b06fd38f106c9a9b671ddec2bc11b14d7c7a51b` |
| `tests/test_index.py` | `0eb0f6b1c11b5d7857d2468ac68aaf90949ce7dbd90c876afd4937fa4479ccb9` |
| `tests/review_mutants.py` | `8d65deb013896f424a8e6a94fc7a8012d908dd0a08bd41e9107d73a17d95c44a` |
| `tests/__main__.py` | `ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29` |
| `tests/README.md` | `8f6972db6b8f0e1721a9d98c078dce68ed76710073d79e9e8f84a5c3200b1ad9` |
| `tests/test_skeleton.py` | `879949557a173f746cf5836faaeb69631732534cc7f04ce0477334d9e6978c02` |
| `tests/test_migrate.py` | `16cd09d9d5680405b7f5467053ea0b531b8d2ebc3bc7235787b2235584faa1fc` |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9_Repairs.md` (this request, commit `a8472e9`) | `3ad3577122e78da2227b73c83bf0f88fd8c41e1b879e8aabed4a4cff5b4953ac` |

## 3. SERIOUS CHALLENGEs

No new SERIOUS CHALLENGE.

My two first-round challenges stand as recorded. Both are with the owner and neither blocks this increment:
- **SC-I9C-01 (delta definition):** D4 §2, D2 §2 and annex R6 item 3 say "newest". D4 §9.3 and evidence C-9.3-2 say "lowest". The code keeps the conservative lowest-watermark reading.
- **SC-I9C-02 (unconditional cadence bound):** a miss is now observable. `Execution` reports the delta count, the age of the oldest delta span not covered by any segment, and `cadence_target_missed` (`index.py:262-268`). This leaves matching and absence unchanged.

## 4. Disposition of my first-round findings

| Finding | Disposition |
| --- | --- |
| F-I9C-01 (blocking): a path matched another stream | **Closed.** See below. |
| F-I9C-02 (blocking): `zh` dropped digits and kana | **Closed.** See below. |
| F-I9C-03: the oracle reused the production query compiler | **Closed for the query side**, with a design-correlation residual. See below. |
| F-I9C-04: absence over unrepresentable degraded spans | **Closed**, with a precision note (F-I9CR-02). |
| F-I9C-05: front ends did not disable crash dumps | **Closed.** `cli.py:136-140` and `mcp.py:305-309` call `disable_dumps()` before parsing arguments and exit with code 2 on failure. Both have tests and mutants. |
| F-I9C-06: test and mutant gaps | **Mostly closed.** See below. |
| F-I9C-07: the readings rows did not render as a table | **Closed.** I-83 to I-98 now follow I-82 in one table (`README.md:272-288`), with a test and a mutant. |
| L-1 to L-4 | **Kept as stated.** L-3 is narrowed by the worker watchdog and the SQL deadlines (I-97). |

**F-I9C-01, closed.**
- `lexical.Path(stream, positions)` replaces the stream-free paths. `index._occurrences` follows only `entries[path.stream]` (`index.py:160-174`), and the oracle's `_atom` requires `first[1] == stream` (`index_reference.py:116`).
- I re-ran my four counterexamples on both production and the oracle. "then"/"the hen" under `und` and `ko`, "band"/"ban and", and the phrase "the hen" against "then" now all give no match.
- Neighbour pair checked: the bigram path `中国人` against the word stream of `中国国人` gives no match.
- Pruning stays sound. `_possible` tests the positions of every path against the stream-free dictionary, which still covers every stream, and a negated atom is still always possible.

**F-I9C-02, closed.**
- `_CHINESE_RUN` sends `[\p{sc=Han}\p{Nd}]+` to the dictionary. Other word content between runs gets UAX #29 words that consume positions (`analyzer.py:121-145`). The oracle mirrors this (`index_reference.py:72-97`).
- Rechecked, with production and the oracle agreeing on each:
  - "2026" matches "我们在2026年发布了3个版本" under `und`, `zh-Hans` and `en`;
  - the phrase "我们 发布" no longer matches "我们 2026 发布";
  - タワー matches "東京タワー 参观" under `zh-Hans` and `und`;
  - full-width ２０２６, Arabic-Indic ٢٠٢٦, the roman numeral ⅻ, Hangul inside a `zh` span ("我在서울"), "v2" inside a Latin run, and the phrase "2026 年" against "在2026年" all match.
- I checked positions on unusual Han: 〇, 々, Extension A and B characters, and a combining mark after Han. jieba partitions each run exactly, and production and oracle positions agree.

**F-I9C-03, closed for the query side.**
- The oracle now takes the raw predicate and query language (`index_reference.py:141-185`) and analyzes the query with its own tokenizer.
- `test_T145_oracle_does_not_use_the_production_query_compiler` patches `compile_plan` and `analyze` to fail if called.
- **Residual:** one author wrote both sides from one brief. The oracle copies the same design choices: the applicability rule, the intersection for composite predicates and the `zh` run definition. A shared misreading of D4 would still agree. The fixed fixtures are the guard (I-93).

**F-I9C-04, closed.**
- `Atom.applicable_rules` and `_applicable_rules` mark every span whose rule cannot carry any of an atom's streams as `atom_not_representable`. Those spans are skipped and reported unevaluated, and absence is withheld (`index.py:140-143`, `283-285`, `329-330`, `415-418`).
- Negation is included. For composite predicates the rules intersect.
- Rechecked as unevaluated: "서울" and NOT "서울" under `und` and `ko` against "서울에서 만나요"; 京大 against a `zh-Hant` span "北京大學"; a `ko` query 한국어 against an `en` span.
- An atom with an empty path set under a plan language (for example `ko` "서울") can let a segment be pruned. Its spans are still reported unevaluated (`with_coverage`), so no false absence results.

**F-I9C-06, mostly closed.**
- Done:
  - publication-refusal tests and mutants for a changed prior set and for a barrier after staging;
  - `c9_no_manifest` reworded;
  - the socket-only mutant noted.
- Still open, nonblocking: the concurrent T145 test still draws an English-only vocabulary (`test_index.py:866`). Multilingual and stream cases are covered by fixed fixtures, not by the concurrent comparison. That is acceptable while the case only realizes branches; it should widen before T145 closes at increment 16.

## 5. New findings

### F-I9CR-01: nonblocking. Better stated as a limit carried to increment 11. Applicability checks the stream name, so a single-language plan can state absence over text that contains the atom

**Locations:** `src/upms/lexical.py:105-114` (`applicable` is computed from stream names); `src/upms/index.py:213-217` and `283-285`. The oracle copies the rule (`index_reference.py:159-170`), so the two agree.

**Counterexamples (reproduced, production and oracle in agreement):**
1. An `en`-tagged `Term("北京大学")` against a `zh-Hans` span whose text is "北京大学".
   - The `en` path is single-character words ({北},{京},{大},{学}).
   - The `zh` rule has a word form for this text, so `zh` counts as applicable and the span is evaluated.
   - The span's word stream holds 北京大学 as one word, so nothing matches. If execution is otherwise complete, `absence` is true.
2. An `en` query `Term("12.5")` or `Term("2,000")` against "价格12.5元" or "共2,000个节点": no match, span evaluated. The same text under `und` or `zh` matches.
3. Conversely, a `zh` query "12.5" against an `en` span "price 12.5 today" does not match.

**Why it is a limit, not a blocker.**
- D4 §9.2 allows cross-language reach through shared terms only. D4 §9.1 analyzes a query "in each language its text is tagged with". With per-run tagging, which increment 11's compiler owns, Han text would be tagged `zh` and Common-only numbers would be `und`.
- I-95's wording ("a stream supported by the span's rule for that text") is met literally. Its purpose, no absence over text that contains the atom, is not.

**Bounded repair, owner's choice under D-147:**
- (a) Withhold absence, or report `cross_rule: shared terms only`, for any span whose rule is not among the rules the plan's paths came from.
- (b) State it as a limit that increment 11 must close, by tagging query runs before any absence is released.

### F-I9CR-02: nonblocking. A disjunction with one unrepresentable branch hides a determinable match

**Location:** `src/upms/index.py:213-217` (intersection for OR as well as AND); `index_reference.py:149-154` likewise.

**Counterexample (reproduced).** `Or(Term("서울"), Term("만나요"))` under `und` against the `ko` span "서울에서 만나요":
- the span is unevaluated, although the representable branch alone matches bytes (13, 22);
- `Term("만나요")` by itself matches.

This is honest, since the span is reported unevaluated and absence is withheld, but it loses a match. Repair: for OR, evaluate the span on its representable branches. Report a match if one holds, and mark the span unevaluated only otherwise.

### What I checked in the repairs and found sound

- **The watchdog leaves no published or half-published state.**
  - It runs only inside `_stage` (`worker.py:107-138`). Staging is inserted after the watchdog closes, and publication is one committer transaction after that.
  - An `os._exit(124)` therefore leaves the attempt `uncertain` and nothing staged. The scope lock and the daemon-side job go away with the connections.
- **`statement_deadline` behaves correctly** (`lexical.py:169-188`).
  - It sets `statement_timeout` locally inside a savepoint rolled back with `force_rollback`. PostgreSQL reverts settings at a subtransaction rollback, so the repeatable-read snapshot and the outer timeout are kept.
  - It turns `QueryCanceled` into `payload_unavailable{key_statement_timeout}`, so a stalled read becomes unevaluated and never "no match".
- **Reference-detected false prunes are contained.**
  - `verify_against_reference` routes a reference match that falls in a pruned segment to `stop_pruning`, then reports it as `pruning_omission`.
  - A disagreement unrelated to pruning is reported as `mismatch`.
  - Operational detection keeps using the same incident owner (`index_jobs.py:95-124`).
- **No regression found:**
  - `evaluate` dropped `on_false_prune`, and it has no other callers;
  - `Span` gains `committed_at` in the selected order, and only when `confidence=True`;
  - publication splits its prior-set and key-version checks, with the same refusals;
  - `tests/__main__.py` runs all of discovery when given no arguments;
  - unchanged context files keep their hashes.
- **New mutants.** I read all 18. Each, if killed, shows what its finding says. Every intended test is in `test_index` or `test_skeleton`, which `UPMS_MUTANT_MODULES` includes. The changed anchors match the repaired code.

## 6. Readings

| Reading | Disposition |
| --- | --- |
| I-83 | **Accept** (unchanged). |
| I-84 | **Accept** as revised: dictionary over Han and decimal runs; other content per I-94. |
| I-85 | **Accept.** |
| I-86 | **Accept** (round-one note unchanged). |
| I-87 | **Accept** with L-3 as narrowed by I-97. |
| I-88 | **Accept.** |
| I-89 | **Accept**, pending SC-I9C-01. |
| I-90 | **Accept.** |
| I-91 | **Accept.** Cadence is reported, not claimed, pending SC-I9C-02. |
| I-92 | **Accept.** |
| I-93 | **Accept** with the design-correlation residual above. |
| I-94 | **Accept.** Keeping analyzer version 1 is sound: no segments are deployed. |
| I-95 | **Accept**, qualified by F-I9CR-01 and F-I9CR-02. |
| I-96 | **Accept.** |
| I-97 | **Accept** as stated limits: thread scheduling, non-preemptible CPU in `upmsd`, no zeroing in Python. Additional liveness limit: a unit whose analysis takes more than 60 s can never be staged, because the unit lease is never refreshed; it stays in the delta, scanned or reported unevaluated. |
| I-98 | **Accept.** |

## Decision

**PASS for increment 9 within its stated scope.** The PASS is conditional, as the request states:
- every mutant must be killed by its intended test in `tests/review_mutants_result_increment_9_repair1.md`;
- `c9_worker_core_connection` must be killed in the run with Unix-domain sockets.

**What this PASS rests on:**
- both first-round blockers, re-run against their counterexamples and neighbours: other stream pairs, digits of several scripts, kana, Hangul, Extension and special Han characters, and phrase gaps;
- the oracle's own query compiler;
- the rule that unrepresentable atoms are unevaluated, under negation and in composite predicates;
- the containment of reference-detected false prunes;
- the watchdog's effect on publication state;
- the SQL deadline's effect on the snapshot;
- the front ends' crash-dump guard;
- the readings table;
- the 18 new mutant definitions;
- regression in the changed and context files.

F-I9CR-01 and F-I9CR-02 are nonblocking. F-I9CR-01 is a limit increment 11's query tagging must close before absence is released. SC-I9C-01 and SC-I9C-02 remain with the owner.

## Answers for my own work

- **Material findings:**
  - F-I9CR-01 (a limit carried to increment 11) and F-I9CR-02 (nonblocking precision);
  - residuals: the oracle's design correlation, the English-only concurrent vocabulary and the I-97 unit-lease liveness limit;
  - no blockers. I launched no tools or agents beyond my own read-only commands.
- **Realized results:** I ran in-memory probes of the repaired code: about 45 literal inputs over 4 invocations, through production `_exact` with `_applicable_rules`, and through the oracle's `match`. I produced or reviewed no gate evidence.
  - **Null envelope, examined:**
    - the analyzer's `zh` path and stream binding;
    - applicability and absence;
    - oracle compilation;
    - reference verification;
    - watchdog and deadline code;
    - front-end startup;
    - mutant definitions;
    - the readings table.
  - **Null envelope, not examined:**
    - the suite, PostgreSQL execution, timeout firing and live publication;
    - the concurrent and 200-trial runs;
    - the pending mutant results;
    - performance, a real KMS, and Astra's records.
  - **Materiality basis:** wrong or missed matches, false absence, key holding and publication atomicity.
- **Variants:** I evaluated many probe inputs. I built the cross-rule cases (F-I9CR-01) and the OR case (F-I9CR-02) from reading the code, then confirmed them; no input was chosen after a failed attempt. There were no held-out data, models or parameters. All lineage is within this session, and my first-round probes are reported in my first review.
- **Recorded-tension search** (relied-on authority: D2 1.11 §2 Δ, §3.3, §3.4, §4 and §9.4; D1 F-43 to F-45):
  - **Searched:**
    - the files changed in `workplans/` and `history/` between `ee3b427` and `a8472e9`: only the two reviews and this request, and `history/` is unchanged;
    - Sol's repair report, whose own search names F-G0-33, F-G0-37, SC618-02 and SC619-01;
    - the repair brief.
    - I also rely on my first-round search, which found no recorded tension against these sections.
  - **Not reached:** remote trackers, and Astra's reviews (deliberately unread).
  - **Found:** nothing new recorded against D2 or D1.
  - **New, raised here:** F-I9CR-01 is a local tension with D2 §4.3 and §4.5 (exact reach and coverage across analyzers). It is not a defect in D2. Asserter: Claude Opus 5.5 (AI), this review.
