# UPMS Slice 1a-core Increment 9 Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), Anthropic family. The implementation was written by GPT-6.2 Sol (OpenAI family), so this is the outside-family review. Claude (Anthropic) integrated four lines. Those lines are in my family and are also covered by Astra's review.
- **Harness:** Claude Code (Claude Agent SDK), running as a read-only review subagent. I applied the `software-design` skill's independent implementation-review procedure under SSDP 7.2.1. No task or workplan assigns a `protocol_version`, so 7.2.1 governs.
- **Date:** 23 November 2026.
- **Read-only:** I created, edited, renamed and deleted no file in the repository. I ran no tests or mutants and did not run PostgreSQL. My only computation was in-memory Python run with `-B` and `PYTHONDONTWRITEBYTECODE=1` under `.dev/env/bin/python`. It called `analyzer`, `lexical.compile_plan`, `index._exact`, `index_reference.match` and `lang.tag` on literal strings. `git status --short src tests` was empty before and after.
- **Independence:** a grep result showed me that `workplans/active/UPMS_Slice_1a_Core_Increment_9_Astra_Review.md` exists. I deliberately did not read it. I read Claude's integration notes only as far as the request states them.

## 2. Files and hashes checked

Every hash below matches the request's table. I recomputed each one with `sha256sum`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Second_Repairs_Astra_Review.md` | `33ef0f998cdaaa67aa9c5f290c79ed91eace009031c28f114c2023ebfc513fc0` |
| `.dev/runs/s9/brief.md` | `0a73796ec60784e8e948f657d1af679ca80a1279a56e27286f83c6a70164a83d` |
| `.dev/runs/s9/report.md` | `a0012d81ee6b7163958015f8e660c30299b06fcf943aa05197908e4650619318` |
| `src/upms/README.md` | `a8449a036b9ffb64f4a2eb0ea3ac354523e0601b649e510dcb80de8a538009a8` |
| `src/upms/analyzer.py` | `6c30d79041d21167dde8c8c9ccee5bda8dbd3fd4df547d9dc7e5bbeb1e39b134` |
| `src/upms/lexical.py` | `ee8ee79c978af54dfdf4da905daaba7ce0caac7c3286c174b208772bb21427f3` |
| `src/upms/index.py` | `de58bf5059f7654cc8b98b0d28436b127d3e73d7b565ddf6775ebf7447d7027b` |
| `src/upms/index_jobs.py` | `cdba49f6eaec709ee6e85ef4c7c27326452241e9095786cee4e820429dfd96a4` |
| `src/upms/index_reference.py` | `439236d928c1ce754ab70b6d5af631f12b878256ab024838371e551f7f87ce89` |
| `src/upms/worker.py` | `4075fdfaaf3aee86310fb5c419b2a1e091c65b9ae63a0d5698e94f8ef146e2d1` |
| `src/upms/process.py` | `e20a36b97214394b3e4c3a92cf502676b20da7a0490330b992ab1974b3c53a8e` |
| `src/upms/db/migrations/0008_lexical.sql` | `9dc3b5a908490d36898eb2ed04db990493a1e56b72b3ce0c0a70947e471cb399` |
| `src/upms/db/migrate.py` | `df8ea40743e03c9263eeae8f568b3acec0ff32a449b2dccb7f755252fe5d9b77` |
| `src/upms/daemon.py` | `ba6475a57ccfedeab1e5fb1b0594d93b467baa9b63dfe45eaebb664bd85e49ab` |
| `src/upms/client.py` | `ac619a2d70815cc9ce129225277d5da44d950768158e2399d56fd18089de73a0` |
| `src/upms/config.py` | `36bf00979f877f43450266c6192148f7baef2e3d0f432de15ffe348fe94165ff` |
| `src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` |
| `src/upms/cli.py` | `78922f7934f2662c29097dee683ac0dcc78486912201d13319e4aa84d87dfc1c` |
| `src/upms/restore.py` | `5a80c51f9ffb90d5057e0f3a13a3da40c954185c15c87f60debc096bf2245b6a` |
| `src/upms/reads.py` | `65dbc0bdbcc506edf1b0ca564b06fd38f106c9a9b671ddec2bc11b14d7c7a51b` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` |
| `src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` |
| `src/upms/lang.py` | `ba9ba4b8e905ae61b9b4b3238e0338ad0fe216cb38a48630578b790319d4a810` |
| `src/upms/capture.py` | `628cf329f2a1f2d49c1293cb24710f5d7b9a2a567c82e37d014358546477627e` |
| `src/upms/authz.py` | `fdef29fb09985573a7052e88c4fe05dc39063d875e7f8c4b24d1b6a0ac4fd997` |
| `tests/test_index.py` | `658c3bb38d98ffefc65dbc3787383d3db152d8644d5b46f8102e33e682543948` |
| `tests/test_skeleton.py` | `879949557a173f746cf5836faaeb69631732534cc7f04ce0477334d9e6978c02` |
| `tests/test_migrate.py` | `16cd09d9d5680405b7f5467053ea0b531b8d2ebc3bc7235787b2235584faa1fc` |
| `tests/review_mutants.py` | `4edaa83653fa17c5d522c008d649a96c88edd25cf52fdca0de01d95eea7c4e11` |
| `tests/README.md` | `6e94ef4525032a4166a582febd1b6cd0f623b338048ed24bde570d635ed97e2a` |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9.md` (the request, commit `ee3b427`) | `b719ef256db07634ce6e9b453f446eb55dd271f19557080a1d2325912816e7b3` |

## 3. SERIOUS CHALLENGEs

### SC-I9C-01: D4 defines the delta two ways (Sol's challenge 1, sustained, routed to D4; does not block increment 9)

**The two texts.**
- D4 0.51 §2 (Terms) defines the delta as "the spans committed after the **newest** published watermark". So do D2 1.11 §2 (Δ) and annex 6.28 R6 item 3.
- D4 §9.3 says "above the **lowest** covered watermark of the published set that the plan uses". Evidence 1.53 C-9.3-2 copies §9.3.
- The §9.3 wording has been in D4 since candidate 0.1. I found no review record that discusses it.

**Safety is not at stake.**
- Under contiguous append segments, §9.3's delta contains R6's delta, so scanning it is a sound and more conservative realization.
- The implementation also catches a gap in the published set: positions at or below the lowest watermark that no segment covers are reported unevaluated (`index.py:380-382`). So neither reading can produce a false absence here.

**Cost is at stake.**
- Under §9.3, publishing an append segment never shrinks the delta. Only a segment that covers everything up to the newest watermark does.
- Keeping the delta within the 10,000-span / 60 s bound of §9.3 and R15 therefore needs a full-scope rebuild at least every 60 s. That is what I-91 realizes: `MERGE` starts at position 1 (`index_jobs.py:180`) and is triggered at 8,000 spans or 45 s.
- The work is O(N) in the scope's population every 45 s. Once one full rebuild takes more than about 15 s, the bound can no longer be met. Under R6's "newest" reading, append work is proportional to the new spans only.

**Requested D4 resolution.** Define the delta as the population's spans that no used, published, own-version segment covers. Equivalently: the spans above the newest watermark of a gap-free published set, with any gap reported unevaluated. Align §2, §9.3 and C-9.3-2. The current code may keep its conservative reading until D4 rules.

### SC-I9C-02: the cadence bound cannot hold unconditionally (Sol's challenge 2, sustained, routed to D4 §9.3 and the annex R15 profile row; does not block increment 9)

D4 §9.3 states "The indexer publishes before the delta exceeds 10,000 spans or 60 s" as an unconditional Contract. Three things break it:
- one canonical commit can carry more than 10,000 spans;
- a KMS outage prevents any build;
- with SC-I9C-01's reading, build time grows with the scope's size.

Exactness does not depend on the bound, because every plan scans the delta exactly (`index.py:366-368`). The bound governs only cost and latency.

**Requested D4 resolution.** Follow the two-branch shape of annex T168:
- within the bound workload and with the KMS available, meet the bound;
- under overload or outage, report delta size and age in `processing.unprocessed` and in execution timing, and never affect exactness.

I-91's residual is the honest statement of the current limit.

### Conditional challenge to D4 §9.1

If the owner reads D4 §9.1 as limiting dictionary segmentation in `zh-Hans` spans to Han runs, F-I9C-02 becomes a SERIOUS CHALLENGE to D4 §9.1. Text in those spans would then be unreachable by any route, which conflicts with annex R2 ("exact for literal predicates") and D2 §4.1 and §4.5. On the plain reading, F-I9C-02 is a D4 implementation defect, and no challenge arises.

## 4. Findings

### F-I9C-01: blocking. A query path is matched against the wrong token stream, producing wrong matches and wrong citations

**Locations:**
- `src/upms/lexical.py:83-94`: each analysis stream becomes a path, and the stream name is dropped (`Atom.paths` holds position sets only).
- `src/upms/index.py:153-167`: `_occurrences` tries every path against every stream of the span (`for stream in entries.values()`, line 157). Both the canonical confirmation (`index.py:274-283`) and candidate generation (`index.py:358`) use it.
- `src/upms/index_reference.py:91-102`: the oracle's `_atom` takes the stream of any first token, so it repeats the defect.

**Counterexample.** I traced it in code and reproduced it in memory with production `index._exact` and with `index_reference.match`; both give the same answer.
1. `compile_plan(Term("then"), "und")` produces the paths `({then},)` and, from the fallback trigram stream, `({the},{hen})`. That second path passes the complete-path check, because the trigram "the" covers bytes 0–3 and "hen" covers bytes 1–4.
2. Take an `en` span "the hen". Its `word` stream holds "the" at position 0 with step 1 and "hen" at position 1.
3. The trigram path walks the `word` stream: "the" at 0, then "hen" at 1. Both production and the oracle return a match citing bytes (0, 7), which is "the hen".

The original text does not contain "then", so this is a wrong match with a citation to non-matching bytes. That breaks the E1 contract of D4 §9.2 ("exact for literal and phrase predicates under the analyzer version") and ML-1 ("every citation points to original bytes").

**Other instances:**
- Without `und`: a `ko`-tagged query "then" matches a `ko` span "the hen" through the fallback span's own `word` stream.
- `Term("band")` (`ko`) matches "ban and".
- `Phrase("the hen")` (`und`) matches a fallback span "then": the word path walks the trigram stream.
- Every query in a contained scope is compiled as `und` (`index.py:232-234`), so there every query of four or more letters carries trigram paths over every span.

Pruning keeps these false matches (both keyed terms are present), and the oracle agrees with them, so no test can see them.

**Bounded repair:**
1. Carry the stream in each path, for example `(stream, positions)`.
2. Match a path only against the same-named stream of a span, both in `_occurrences` and in the oracle's first-token choice.
3. Leave pruning as it is; a stream-free dictionary is still covering.
4. Add fixtures for the four counterexamples above, and a mutant that removes the stream restriction.

### F-I9C-02: blocking. In `zh-Hans` spans, text that is neither Han nor Latin is silently dropped, so numbers cause false absence and phrases match across them

**Locations:**
- `src/upms/analyzer.py:120-138`: only Han runs reach the dictionary (line 129). A Latin/Common/Inherited run is analyzed only if it contains a Latin letter (line 137); otherwise it emits nothing and consumes no position.
- `src/upms/index_reference.py:77-88`: the oracle makes the same choice (line 86), so the two agree.

**Requirement.** D4 §9.1 restricts only the bigrams to "every run of Han characters", and sends Latin runs to the `en` rule. Dictionary word segmentation applies to the span. Run over the span, the pinned jieba dictionary emits digits as words: `['版本','于',' ','2026',' ','年','发布']`, which I verified.

**This occurs in real capture.**
- `lang.script_runs` joins Common characters to the run they follow.
- So `lang.tag("我们在2026年发布了3个版本")` returns one `zh`/`Hans` span with confidence 1.0, and the analyzer emits no token containing a digit.
- The same holds for "部署服务，共 12 个节点".

**Counterexample, traced:**
1. An `und` query `Term("2026")` compiles, through the `en` word path `{2026}`, into a valid plan.
2. In a published segment holding that span, none of the plan's keyed terms are in the dictionary, so the segment is pruned (`index.py:336-344`).
3. `Execution.absence` is then `True` (`index.py:138-142`), stated over text that contains "2026": a false absence.

**Further consequences:**
- A `zh`-tagged `Term("2026")`, or a query such as "2026年", is refused as `plan_invalid{no_lexical_terms}`.
- `Phrase("我们 发布")` (`zh-Hans`) matches "我们 2026 发布" and cites `我们 2026 发布`. The match spans words that are not adjacent in the original. In `en`, by contrast, "alpha 2026 bravo" does not match "alpha bravo".
- Kana in a `zh` span is dropped too: "東京タワー 参观" emits nothing for タワー.

**Why it is blocking now.** Analyzer version 1 is "versioned and stable" (D4 §9.1). Once segments exist, a fix would need analyzer version 2.

**Bounded repair:**
1. In the `zh` rule, segment every non-Latin run with the pinned dictionary, or at least emit UAX #29 words for any run with word content. Either way, these tokens consume positions.
2. Make the same change in the oracle.
3. Add fixtures: `Term("2026")` matches "我们在2026年发布了3个版本", and `Phrase("我们 发布")` does not match "我们 2026 发布".

If the owner prefers the Han-only reading, see §3: it becomes a D4 challenge.

### F-I9C-03: nonblocking for increment 9, blocking for T145 closure. The oracle is not independent on the query side (I-93 against evidence §2.2)

**Locations:**
- `src/upms/index_reference.py:11` and `:114-119` take a `lexical.Plan`.
- That plan comes from `lexical.compile_plan`, which runs the **production** analyzer on the query (`lexical.py:79`, `analyzer.query_analyses`) and builds the paths in production code (`lexical.py:83-94`).

**Requirement.** Evidence 1.53 §2.2 requires the reference to be written from D4 §9.1 "not by calling the production analyzer". D2 §9.4 warns that sharing analyzer identity does not validate the analyzer.

**Counterexamples.**
- F-I9C-01 lives entirely in the shared compiled predicate, and the oracle agrees with it.
- F-I9C-02 shows the document-side reimplementation copying the same reading.
- The fixed fixtures do not cover digits in Chinese spans or stream identity.

**Bounded repair:**
- Pass the oracle the `Predicate` tree (`Term`, `Phrase`, `And`, `Or`, `Not`).
- Have it do its own query analysis, normal form and stream-tagged paths.
- Add fixed examples for F-I9C-01 and F-I9C-02.

Until then, scope the exit criterion's claim: agreement with a reference that is independent on the document side only.

### F-I9C-04: nonblocking; owed before absence is rendered (increment 11). Absence can be stated over degraded spans that cannot represent the atom

**Locations:**
- `src/upms/index.py:138-142` (`absence`) does not consider whether the plan's atoms are representable in fallback spans.
- `src/upms/lexical.py:95-97` accepts an atom when any one analysis has a complete path.

**Counterexample (reproduced).**
1. An `und` query `Term("서울")` compiles through the `en` and `zh` word path `{서울}`. The fallback analysis has no trigram for two characters.
2. The `ko` span "서울에서 만나요" is fallback-analyzed into trigrams only, so it cannot match. A `ko`-tagged query "서울" is refused.
3. With every part evaluated, `absence` is `True`. The span is listed `degraded: n-gram only`, but it is effectively reported as not found, against T60's "never as not found".

**Bounded repair.** When an atom has no complete path under a span's analyzer rule, report that span unevaluated for the plan, with a reason such as `atom_below_trigram`, so absence is withheld. If the owner reads D4 §10.4 as allowing absence here, route the question to D4 instead.

### F-I9C-05: nonblocking. `upms-mcp` and `upms` do not disable crash dumps

**Locations:** `src/upms/mcp.py:303-311` and `src/upms/cli.py:134`. Only `daemon.py:782` and `worker.py:92` call `process.disable_dumps()`.

**Requirement.** D4 §9.6 says all four UPMS processes disable dumps "before any key or memory content reaches them", and a process that cannot do so exits. The workplan gives §9.6 to increment 9. `upms-mcp` already carries memory text in tool results.

**Counterexample.** A crash in `upms-mcp` while it holds an expanded excerpt can leave a core with plaintext on a host whose `RLIMIT_CORE` allows dumps.

**Bounded repair.** Call `disable_dumps()` first in both `main` functions and exit with code 2 on failure, with a test like `test_S1_worker_disables_dumps…`. Otherwise list the gap under "Not yet implemented" with its owning increment.

### F-I9C-06: nonblocking. Gaps in tests and mutants

- **No test exercises the publication refusals.** Nothing covers the prior-set check or the barrier check (`index_jobs.py:241,244`).
  - The scope's advisory lock serializes the test's workers, so mutants removing either check would survive.
  - I traced both removals. Neither causes a wrong match: the retire statement names `job.prior`, and readers filter tombstoned spans. These are defense in depth plus purge correctness.
  - Repair: add a test that bypasses the lock (two `Worker` objects with the lock patched) and one with a barrier during staging, plus two mutants.
- **`c9_no_manifest` is over-described.** It claims "key release is bound to a durable processing attempt", but its kill shows only that the `uncertain` record exists. The binding holds by construction, because `begin` creates the job and the record in one committer transaction. Reword it.
- **`c9_worker_core_connection` depends on where the mutants run.** Its only target is `test_S1_live_worker_SQL_role_and_CLI_rebuild`, which is skipped without Unix-domain sockets. That kill is valid only in a run with sockets.
- **The concurrent T145 test cannot reach F-I9C-01 or F-I9C-02.** It uses a four-word English vocabulary and English plans, and it has no deletions. Its interleaving is controlled, not free-running. It does run real threads with real lock contention, and it re-evaluates a pinned snapshot after the catalog is replaced. That realizes the branch; it does not close the case.

### F-I9C-07: nonblocking. README rows I-83 to I-93 do not render as a table

**Location:** `src/upms/README.md:276-287`. The rows sit after the F-R6-01 bullet with no header or delimiter row, so GitHub Markdown shows them as plain text.

**Repair.** Move them into the readings table above the bullet, after I-82.

### Stated limits (not findings)

- **L-1: KMS cost.** The evaluator does a fresh KMS unwrap for every span it confirms canonically (`index_jobs.py:81-83`). A delta of up to 8,000 spans means thousands of unwraps per plan. This is for increment 11's budgets and D2 §7.
- **L-2: event spans only.** The E1 population is event spans only (`lexical.py:119-127` joins `canonical.event`). Spans of record fields, which D4 §2 allows, are owed later.
- **L-3: barriers and leases.** Leases are local to a job or an evaluation and are kept out of the shared key cache (I-87). A barrier therefore does not drop an in-flight lease, which lives up to 60 s from its unwrap. Publication is refused after a barrier. Increment 11 must revalidate at release. A worker's expired lease is dropped at its next check, so it is held at most one span's analysis past the deadline. Python cannot zero key bytes.
- **L-4: no re-enable.** A pruning incident disables dictionary pruning for the whole tenant permanently. There is no path to re-enable it once the cause is fixed (D2 §3.4).

### What I checked and found sound

- **Pruning is sound under D2 §3.3.** Positive atoms are false only when the dictionary lacks every alternative of every path. A negated atom is always unknown. `AND` is all and `OR` is any. Negation normal form follows De Morgan correctly.
- **Phrases never cross spans.** Postings and confirmation are per span.
- **The delta is never skipped.**
- **Damaged metadata forces a canonical scan.** A summary that is missing, has the wrong digest or has an unknown format, or damaged statistics or postings, all lead to a canonical scan (SUMM-1). A segment of another analyzer version is scanned under the plan's version (T146).
- **Detected false-negative prunes are handled.** The incident is recorded, earlier prunes in that run are rescanned, and absence is withheld.
- **Absence needs every part evaluated.** It requires no unavailability, an evaluated delta, no coverage gap and no pruning stop.
- **A wrong, expired or missing current key makes the route unavailable.** The `key_check` comparison and lease expiry ensure this, and an old-version key that fails is reported unevaluated. Neither ever looks like "no match".
- **Bodies are protected.** They are AES-GCM under a key derived from the scope index key in its own domain, with associated data binding tenant, segment, range, versions and part. Summary and statistics are also bound by digest. Terms are HMAC-SHA-256 truncated to 128 bits over version and representation. No plaintext or unkeyed term reaches the serving tables.
- **The worker's keys are confined to its attempt.** It can obtain only its job's scope index key at the job's version and the data keys of the job's revisions, each checked against the barrier epoch (`index_jobs.py:223-234`).
- **The worker role is minimal:**
  - it has no canonical writes;
  - it can read only the revision, scope, logical, payload, span-offset/language/script and tombstone columns;
  - it cannot read `canonical.segment`, the outbox or `key_inventory`;
  - it cannot write `e1_ready` or `e1_rebuild`.
- **Publication is one committer transaction.** It inserts the descriptor with watermark, version and references, retires the prior set for a merge or rebuild, upserts readiness, writes the completion record and removes abandoned staging. A crash after staging leaves the old set serving and the attempt `uncertain`.
- **Snapshots hold across publication.** A pinned repeatable-read snapshot keeps its catalog and bodies through a concurrent publication (PostgreSQL MVCC), and the test re-checks it.
- **Merge and rebuild read the complete surviving prefix** `[1, txn.position-1]`.
- **Restore (T156).** It leaves E1 `e1_unbuilt`, unavailable and without absence until a rebuild is published, while E0 targeted reads serve.
- **F-I8BS-01 is repaired.** `budget.tokenizer` is present, and both budget counts carry the stand-in's identity as their unit. Those are the only token counts in `MemoryResult`.
- **No regression found** in the changes to `committer.py` (`cache=False` is opt-in), `daemon.py` (the indexer handshake checks the `indexer` service principal; index operations are limited to `indexer` and `rebuild` to `cli`), `client.py`, `config.py`, `restore.py` and `cli.py`.

## 5. Readings

| Reading | Disposition |
| --- | --- |
| I-82 (revised) | **Accept.** `budget.tokenizer` and the stand-in unit settle F-I8BS-01. |
| I-83 | **Accept.** Normalization runs per grapheme cluster with original intervals. Folding ideographic space goes slightly beyond "ASCII range". Half-width katakana punctuation U+FF61–FF65 is not folded. Neither is material. |
| I-84 | **Not accepted as stated.** The `zh` positions drop text that is neither Han nor Latin (F-I9C-02). The `en` and fallback parts are accepted. |
| I-85 | **Accept the complete-path rule, with repair F-I9C-01.** Paths must carry their stream. Single-language compilation of mixed text waits for increment 11's query tagging. F-I9C-04 applies. |
| I-86 | **Accept.** Optional hardening: postings are bound by GCM only, not by a catalog digest, so a role with write access to `e1_body` could swap them. Not material for a trusted worker. |
| I-87 | **Accept, with limit L-3.** |
| I-88 | **Accept.** |
| I-89 | **Accept the conservative lowest-watermark delta, pending SC-I9C-01, with limit L-2.** |
| I-90 | **Accept, with limit L-4.** |
| I-91 | **Accept as an honest residual.** The cadence problem is SC-I9C-01 and SC-I9C-02. A merge is a full rebuild. |
| I-92 | **Accept.** |
| I-93 | **Not accepted as meeting evidence §2.2 (F-I9C-03).** Accepted as a development oracle whose claim is scoped to document-side independence. |

## Decision

**NO-PASS for increment 9 within its stated scope**, on two concrete counterexamples. Both survive the exit criterion, because the oracle shares them.

- **F-I9C-01:** query "then" matches the text "the hen", and phrase "the hen" matches "then", with citations to bytes that do not match. The cause is that `_occurrences` and the oracle match a path against any token stream.
- **F-I9C-02:** digits, and other text that is neither Han nor Latin, in a real `zh-Hans` span are never indexed. An `und` "2026" plan then states absence over text containing "2026", and a `zh` phrase matches across the digits.

Both repairs are local and small:
- add the stream to each path, in production and the oracle;
- run dictionary segmentation over the non-Latin text of `zh` spans, in production and the oracle;
- add fixtures and mutants.

The other findings are nonblocking. I would expect a re-review to pass once both blockers are repaired, the oracle is made independent on the query side or its claim scoped (F-I9C-03), and every mutant is killed by its intended test, as the request already requires. That last condition includes `c9_worker_core_connection` in a run with Unix-domain sockets.

## Answers for my own work

- **Material findings:** F-I9C-01 and F-I9C-02 (blocking); F-I9C-03 to F-I9C-07 (nonblocking); SC-I9C-01 and SC-I9C-02 (sustained, routed to D4 and the annex R15 row); limits L-1 to L-4. I launched no tools or agents beyond my own read-only commands.
- **Realized results:**
  - **What I did:** I ran in-memory probes of the code under review on about 15 literal inputs, across 7 Python invocations. They exercised analyzer tokens, compiled paths, `index._exact`, `index_reference.match` and `lang.tag`. I did not produce or review any gate evidence.
  - **Null envelope, examined:** the analyzer's rules and normalization, query compilation, positional matching, pruning logic, absence logic, key and lease handling, publication, the grants in migrations 1 and 8, the worker and the daemon operations, restore readiness, the tests in `test_index.py`, and the 34 `c9_` mutant definitions (read, not run).
  - **Null envelope, not examined:** I did not run the suite, PostgreSQL, the live worker or socket paths, the concurrent test, the mutant run or any performance measure. I did not read its results, which are still pending. I did not check behavior against a real KMS. I did not review the 34 `c8b_` mutants or other increments beyond the changed lines.
  - **Materiality basis:** wrong matches, false absence, plaintext exposure, over-privileged roles and non-atomic publication, as the request lists.
- **Variants:** I evaluated several probe inputs. Three probe scripts failed for environment or API reasons (no `psycopg` on the system Python; the `TaggedSpan` attribute names) and were rerun unchanged in substance. For the phrase counterexample, my first two inputs ("价格上涨 50 倍" with "上涨 倍", "价格 倍" and "涨 倍") did not show the defect: jieba cuts "价格上涨" as one word, and a single-character run has no bigram. After seeing that, I chose "我们 2026 发布" and "版本于 2026 年发布", which show it. The selection criterion was exhibiting the traced mechanism. No held-out data, models or parameters were involved. All lineage is within this session.
- **Recorded-tension search** (relied-on authority: D2 1.11 §2 Δ, §3.3, §3.4, §4 and §9.4; D1 F-43 to F-45 through annex R2 and R6):
  - **Searched:**
    - `history/SEMANTIC_EVOLUTION.md` for delta and watermark;
    - `workplans/active` and `workplans/archive` review records for "lowest covered watermark" and "lowest watermark" (none outside the increment-9 files);
    - the D4 candidates for when §9.3's wording first appears (candidate 0.1);
    - review records for the independence wording of evidence §2.2 and D2 §9.4;
    - the 8b Astra review for F-I8BS-01.
  - **Not reached:** remote issue trackers. I also did not read the D2 1.4–1.7 independent reviews in depth, and I deliberately did not read Astra's increment-9 review.
  - **Found:** no recorded tension against D2 §3.3, §3.4, §4 or §9.4, or D1 F-43 to F-45, bearing on these findings. The existing record is F-I8BS-01, a nonblocking tension with D2 §2 and D1 F-46 recorded by Astra (GPT-6) in the 8b second-repairs review; this increment repairs it. The D4 §2 / §9.3 inconsistency (SC-I9C-01) has no prior record.
  - **New tensions raised here:** F-I9C-02 is a local implementation tension with D2 §4.1 and §4.5 ("reachable through n-gram routes"). F-I9C-03 is one with D2 §9.4. Neither is a defect in D2. Asserter: Claude Opus 5.5 (AI), this review.
