# UPMS Slice 1a-core Increment 11a Repairs Review, Round Nine (Claude, not independent)

## 1. Reviewer, harness and date

- **Reviewer:** Claude (Anthropic), Opus 5.5 (`claude-opus-5-5`). Claude also wrote the repairs, so under AGENTS.md **this review is not independent**. It cannot stand in for the independent Codex (Astra) pass that must come before any PASS of record.
- **Harness:** a read-only Claude Code subagent.
  - I used only `git log`, `git show`, `git diff`, `git status`, `git rev-parse`, `grep`, `sed -n`, `awk`, `tail`, `ls`, `wc` and `sha256sum`.
  - I launched no agents. I ran no repository code, tests, mutants or databases. I created, changed or deleted no file.
- **Date:** 27 November 2026.
- **Subject:** `f8a0d96..d0a94fe` (`93a3939`, `d0a94fe`) in worktree `.dev/wt11a6`.
  - HEAD, `upms-increment-11a` and `upms-increment-11a-r6` all resolve to `d0a94fea059fedfd08d7a62405f9c54f35ac6de8`.
  - `git status --short` in the worktree was empty, so I reviewed exactly the committed tip.
- **Anchoring:** I used the round-eight record only for the R8 dispositions. I rebuilt the contract from the accepted text and traced the code against it.
  - Every counterexample below is a static trace, not an observed run.

## 2. Files read and their SHA-256

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a_Repairs_9.md` | `15abbb4727f080f4dd1b24e85bab2dbbcb163f9d6911317c02a416c179ed3594` (matches the brief) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11a.md` (hash; scope as the request states it) | `b8259f7766fc30daa71461ea7fc442035fc7e94e4508d71c2eb90e850bd06c76` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_8_Claude_Review.md` | `753f99c63b24612f20b0ecbbfb64f99fc8ecfe4711055b8987d1b1f4b31737e3` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§7.3.4, §7.3.5, §7.4, §9.5) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (R5, R6, RT5, T148, T167) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§9.2–§9.5, §10.3, §10.4; §19 through the tests) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` (F-TAG, F1-man, V-31; grep) | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§7.2, §7.4) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (F-46) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` (SC-I10B-04; grep) | not hashed |
| `.dev/wip/oq16/draft.md` (§11) | `e48bb99cb0b540ae92e0a44933e8dcdf92124051403e9fac7e0ea13d97e04e34` |
| `src/upms/index_jobs.py` (`Job`, `evaluate`, `verify_against_reference`, `_reference_fields`, `schedule`, `begin`, `_begin_a`, `_record`, `lease`, `input_fields`, `_field_page`, `publish`, `_embedding_coverage`) | `997d0bb3185bd4c304cba52ba203bc807d5bd08872eedc0483d1ebaa5368439d` |
| `src/upms/worker.py` (`_stage`, `_seal`, `_seal_a`, `_fields`, `_extract`) | `c302e37973352dc5d67d571d77746f72faaca0af17fc7ddfa5fd218e5bcd95f3` |
| `src/upms/daemon.py` (`op_session_open`, `op_index_fields`) | `54c33a4f5ee0ceadd6b025f65cf39466e5f4ed15fc6e90c321c32986607c1a0a` |
| `src/upms/mcp.py` (`initialize`, `TOOLS`, `tools`, wire serialization) | `f994b9bc416c8337d147a1c47e359aff4dae1f8cafba496d2f5ebdc073add070` |
| `src/upms/similarity.py` (`published_vectors`, `eligible_spans`, `_eligible_vectors`) | `7ae39a9d505e855c0f0c5769e5876741855f9fa00df7808c897f11d707ba4b45` |
| `src/upms/search.py` (`_complete`, `_skipped`, `_coordination_population`, the population loop, watermarks, unprocessed, the similarity route) | `8a0bfc45fd8933203800d26138da48013fda62950631f584c167b6633cdeeccd` |
| `src/upms/README.md` (I-96, I-102 to I-104, I-198, I-207, I-209) | `ebd93d61c95c0b61d6e1facb7e173b7224a097008a654bf2820efb7b0040125b` |
| `src/upms/e2.py` (whole) | `58428b18dd9d259b0e62f57b16fb1789a0ed86b39175b8a6494db067d94cd960` |
| `src/upms/index.py` (`Snapshot`, start of `_evaluate`) | `9973406c17c11575abcd1149fe93e0dffc4c18ff279f522e5e610795ab8f35dc` |
| `src/upms/authz.py` (`TAG_SEMANTICS`, `rights_on`, `tags_allow`, `readable`) | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| `src/upms/lexical.py` (`SURVIVING`, `spans`, `payload`) | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `src/upms/purge.py` (`rewrite_postings`, `_rewrite`, `_rewrite_exact`) | `9aa85ca5d463e432e0497c2bc97d98c78ba84a3a2c861ba47ee3ba0e187207a7` |
| `src/upms/capture.py` (`add_rendering`, record and rendering inserts) | `39f4fdaa2df4272868f33eeb90ef41cbaea2cb5dad25510850ae72d336889e1c` |
| `src/upms/scope_controls.py` (`add_restriction_tag` write) | `ef23bb30da4a7ca39c211f0598b763ddb4b088ee43d2480f3b7cb0419633a4d0` |
| `src/upms/restore_coverage.py` | `d8fcc4dacbdc349dbd30d007106dc715f754b952a995ea264dcd7b651625e6df` |
| `src/upms/embedding.py` (`SATISFIED_TAGS`) | `7cdf25c1ddd12bdece0f745e64dc18df93b18001fa2e5b746403ff97bdfc0df8` |
| `tests/test_index_e2.py` (range diff; T142, F1-man, S1, T163, `snap`) | `9e449b4734f686c899cc5cbee03224a74f879780a759918fc3e58b28f23f280e` |
| `tests/test_increment11a_db.py` (range diff; helpers) | `b04a853b756fac58dae8cfcb04e654561e73b4cd26e05b76cc2f7bc048572ee9` |
| `tests/review_mutants.py` (range diff; count of `c11a_` entries) | `52c64e33979209f8c6d9e44034c380defb17a2140ddba1adfd653b6392d3c69e` |
| `tests/README.md` (round-eight and round-nine sections) | `27b65ee85eaad46528e38439db218c7ac0493004b6f7f1e05f1aa8a96c06d110` |
| `tests/test_skeleton.py` (CM-7 test, `Tokenizer`) | `be690dd87ef8e732cc17bed54dcdda1ea8a67bccbe433f3d2f19a627d15a7f43` |
| `tests/test_coordination.py`, `tests/test_lifecycle.py` (range diff) | `fd1d32ada089386223964a06e79eb177d52f3a6720da061bc72ab1018586e352`, `cf401e8643a1c72325744dbd1d391e515012ce680b1ec175c0801cf83c51bc26` |
| `tests/test_daemon.py` (hashed only, not read) | `ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1` |
| `tests/review_mutants_result_increment_11a_r5_shard1-4.md` (survivor rows) | `1f73bc95…81bd7`, `1304bb9d…3fd52`, `6261fb61…6726d7`, `cc419a78…26d7` |
| `.dev/logs/wt11a6_t5.log` | `174f559cf662d92708bb1ff6d9ddc3abff2043ceeef371e4f6d3641c1429ff4d` |
| `.dev/logs/wt11a6_t4.log` | `75440762d531e195598eb3a39409c5408064fd730288aa031f48d2b240aef139` |
| `.dev/logs/wt11a_unix7.log` (unfinished) | `892a6ec5da6be5545baf810fde0e297c84691a89d3e482ad30e58505dcb3b380` |

**What the logs show:**
- `wt11a6_t5.log`: "Ran 231 tests … OK", exit 0.
- `wt11a6_t4.log`: "Ran 195 tests … OK", exit 0.
- Neither log names its modules or its commit. I take the module lists and commits from the request and the file times.
- `wt11a_unix7.log` had no summary line when I read it, so the whole-suite run at `d0a94fe` was still running.
- I found no `m11a12` mutant logs.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE now. One is conditional on D3's ruling.**

**Why the accepted texts can all be met.** Core §7.4, annex R5, F-46 item 2, T148, D4 §9.2 and evidence V-31 can be satisfied together under one reading of §7.4:
- §7.4 says a derived representation carries its inputs' tags. Its list of such representations names "an … **index entry**".
- R5 lets shared structures internal to the trusted computing base hold ineligible content, provided that content "cannot affect exposed snippets, counts, explanations or model inputs".
- E2 already records each span's tags as values (D4 §9.2) and filters postings by eligibility.
- Read per index entry, then, a segment may hold a hidden tagged record, provided no reader's output depends on it.

**The exclusion in `d0a94fe` is a sufficient realization, not a required one.**
- It meets §7.4, F-46 and T148.
- But it makes V-31's E2 branch unrealizable in the conforming configuration (R9-2).

**The conditional challenge.**
- **Trigger:** D3 rules that §7.4 binds the whole segment, so a segment carries its inputs' tag union and every reader must satisfy all of it.
- **What then conflicts:** V-31 ("E2 rows carry … `embargo`") and T148 (identical coverage for a reader without `read` on the tagged record) cannot both hold while the tag registry is empty.
- **Where it goes:** a SERIOUS CHALLENGE to D3 and the evidence owner, extending SC-I10B-04 from E5 to E2.

SC-I11A-01 to -03 and SC-I10B-04 remain with their owners. I did not re-assess them.

## 4. Disposition of R8-1 to R8-5 and O-2

| Item | Disposition |
| --- | --- |
| **R8-1** hidden coordination rows ran with no checkpoint | **Repaired.**<br>• The check before the loop (search.py:696) covers row 0.<br>• `stop()` now runs every 256th row counted over all rows (701–707), and still at every readable row (712).<br>• Between checks the overrun is at most 255 calls to `authz.readable` (`rendering.inactive` short-circuits for hidden rows). That is the granularity `Snapshot` already uses for eligibility (index.py:327–330).<br>• **Confidentiality:** the stop part still carries `scope: None` and `records: None`. Where the stop falls among readable rows depends on hidden work. That is T167's resource-outcome boundary, and the same class as before, since the wall-clock deadline already moved with hidden work.<br>• The real per-row cost is unmeasured. No test pins the new checkpoint (R9-3). |
| **R8-2** a tagged record no reader may read made its E2 segment `output_ineligible` for everyone | **Repaired for every reader path in this slice (static trace).**<br>• `begin` leaves records whose tags are not all in `authz.TAG_SEMANTICS` out of E2 (index_jobs.py:452–459) and lists them in the manifest (462–465).<br>• The segment record's union of tags (`_record`, 567) is then empty under the production registry, so `e2.lookup`'s check (e2.py:182–183) always passes.<br>• `worker._seal` skips the excluded units before any lease or payload read (worker.py:180–184), so the extractor no longer processes tagged content.<br>• `op_index_fields` admits a unit-less call only for E2 and A jobs (daemon.py:1396–1398). An E1 job is still refused.<br>• I traced the cases the request lists and found no reader-facing counterexample. The details are under "Other checks".<br>• **Residues:** R9-1, R9-2 and O-3. |
| **R8-3** O-1 fetched bodies before deciding coverage | **Repaired.**<br>• `covers` now runs before the version check, `segment_body` and the policy query (similarity.py:163–164).<br>• A segment that does not cover the population costs one bisect and is neither fetched nor named.<br>• A covering segment's body is still fetched before search's budget check: an overrun of at most one body, as before O-1.<br>• The other callers (`test_increment10b_db`) pass no `covers` and keep their behaviour.<br>• I-207's text is corrected. There is no test (R9-3). |
| **R8-4** whole-suite failures at `3ef0bfc`; the D4 §19 bound | **Repaired for the named failures; the whole-suite evidence is pending.**<br>• **`session_open`:** the retrieval fields now sit inside `result`, so the receipt's own keys stay `outcome`, `result`, `replayed` (daemon.py:793–797). The only consumer is the MCP adapter (mcp.py:347); the ConfigurationTwo test is updated. There is no CLI consumer (grep).<br>• **`Jobs.evaluate` fake:** it takes `stop`.<br>• **Proxy bound:** it is 2,400 in `test_coordination` and `test_lifecycle`.<br>• **D4 §19:** `test_skeleton.Tokenizer` asserts ≤ 2,000 pinned `o200k_base` tokens for both configurations (test_skeleton.py:864). That class is skipped without `UPMS_TOKENIZER_DIR`. `t5` ends "OK" with no skip count, which implies the class ran. That is an inference from the summary line, not a named result. The test serializes with `ensure_ascii=True` and the wire with `False`; the tool text is ASCII, so the counts agree.<br>• **Pending:** the whole suite at `d0a94fe` (`unix7`) and the 58 `c11a` mutants. |
| **R8-5** tests | **Partly repaired.**<br>• The four survivors at `3ef0bfc` each have a stronger test. I checked each change against its mutant's effect; none has been re-run.<br>• R7-1's in-loop order is still not pinned on its own.<br>• O-1, R8-1 and R8-3 have no tests.<br>• No mutant outcome exists at `d0a94fe`. |
| **O-2** per-segment parts follow a layout that counts hidden records | **Stands, unchanged (Low; for Astra and D4 R6).**<br>• R8-2 removes the tag-driven E2 part.<br>• Scheduling still counts hidden spans: E2 APPEND and MERGE triggers, and E1 merges.<br>• So do build failures caused by records hidden other than by tags.<br>• O-3 adds one more instance. |

## 5. New findings

### R9-1 — Medium (non-blocking: an internal path and a latent reader hazard, not a reader answer in this slice): E2 lookup counts excluded records as evaluated non-matches

**Location:**
- e2.py:157, 194 and 221. `lookup` treats every population span whose position lies in `[segment.first, segment.last]` as evaluated, whether or not it was an input.
- index_jobs.py:452–459. The exclusion has no counterpart in coverage. A records its exclusions in `serving.a_unprocessed` (index_jobs.py:766–775), and search counts them as pending (search.py:1092–1100). E2 records its exclusions only in the manifest.

**Counterexample (caller-less evaluation, reachable now):**
1. Take 10a's T142 set-up without the new `SATISFIABLE` patch. `source` = "Do not merge PR #123 …" carries tag `embargo`.
2. An E2 REBUILD excludes `source`.
3. `self.snap()` is caller-less (`index.Snapshot(c, tenant, scope)`, test_index.py:411), so `source`'s span is in the population.
4. `lookup(issue:#123)` finds no posting. It still adds `(source, 0)` to `evaluated`, and the segment part is `evaluated`. Therefore:
   - `issue:#123` yields no match and `ExactExecution.absence` is true, although `source` holds #123;
   - `NOT issue:#123` is true for `source`, a false positive under negation, against e2.lookup's own docstring ("Unprocessed inputs remain unknown, including under NOT");
   - `verify_against_reference` (I-96) returns `mismatch`.
5. This is exactly why T142, F1-man and S1 had to register `embargo` as satisfiable.

**Latent reader case:**
1. A later release adds an entry to `TAG_SEMANTICS`.
2. Records excluded under the old registry become readable to some readers.
3. No E2 rebuild is forced: neither `schedule` nor readiness depends on the registry.
4. Those records then sit inside a segment's range, neither in the segment nor in the delta, and are reported as evaluated non-matches. That is a false absence, against D4 §10.4, D4 §9.3/R6 item 3 and R6 item 5 ("stale … searched or reported unevaluated, never skipped").
5. With the registry fixed and empty, no reader reaches this case in this slice.

**Bounded repair (either suffices):**
- (a) Have `lookup` drop the segment's excluded units from `eligible`, through the manifest or a `serving.e2_unprocessed` table mirroring A's. They then stay unknown. Have `verify_against_reference` compare only what E2 evaluated.
- (b) Adopt the per-entry reading of R9-2, which removes the exclusion and with it this case.

Add a caller-less test without `SATISFIABLE`. State the registry-change case in I-104 until either repair lands.

### R9-2 — Medium (evidence and routing; non-blocking by the SC-I10B-04 precedent): the exclusion makes accepted evidence V-31 unrealizable in the conforming configuration, and the D3 question is framed incompletely

**Location:**
- index_jobs.py:452–459;
- test_index_e2.py:27–29 (`SATISFIABLE`) on T142, F1-man and S1;
- README I-104;
- tests/README.md, round-nine section;
- `.dev/wip/oq16/draft.md` §11.

**Accepted text:** evidence 1.53, V-31: "F1-man: E2 extraction over an F-TAG event → manifest before input; E2 rows carry M plus input classes and `embargo`".

**Counterexample:**
1. Under the production registry, an F-TAG (`embargo`) event is now excluded from E2.
2. No E2 row ever carries `embargo`.
3. V-31 holds only under the test-only binding `SATISFIABLE`.
4. That is the same evidence-contract inconsistency that SC-I10B-04 and I-198 record for E5 and T111, now extended to E2. I-104, tests/README and draft §11 neither name it nor link it to SC-I10B-04.

**Two statements are also inaccurate or incomplete:**
- **"neither arises with the empty registry" is wrong for tags added after a build.** `add_restriction_tag` is live (scope_controls.py:116–120), and no handler rebuilds E2. A record tagged after a build stays in its segment, and the segment's tags lack the new tag. Under the per-segment reading that breaks §7.4 now, not later. Under the per-entry reading it is fine, because postings are filtered by eligibility.
- **E1 also relies on the per-entry reading.** E1 has no segment-wide tag check, and its segment records carry the tagged union.

So the code as a whole is consistent only under the per-entry reading. Draft §11, however, asks D3 to confirm the exclusion "rather than" the per-entry reading.

**Bounded repair:**
- Record V-31's E2 branch beside I-198 as a test-binding realization under SC-I10B-04.
- Correct I-104's last sentence.
- Re-frame draft §11 so it puts both readings with their consequences. **Per entry** (§7.4's "index entry", R5's shared-structure clause): realizes V-31, F-46 and T148 together; E2's segment-wide check becomes unnecessary; R9-1 disappears. **Per segment:** needs the exclusion, leaves V-31 synthetic, and needs a rebuild on tag addition.
- My recommendation is the per-entry reading. It requires D3 to confirm it.

### R9-3 — Low (tests)

**What `test_R8_2_…` covers:** only a REBUILD with an E2 segment holding a readable record and an embargoed one. Its mutant `c11a_r9_e2_keeps_unsatisfiable_tags` covers only the exclusion expression. The worker skip and the `inputs` filter are killed indirectly: the build fails or the segment is tagged.

**Untested:**
- APPEND;
- a rendering of an excluded source;
- a tag added after a build;
- caller-less evaluation (R9-1);
- R8-1's every-256th-row checkpoint;
- R8-3's skip before fetching;
- R7-1's in-loop order.

The test also leaves the similarity parts out of its comparison. That is acceptable only because A is unbuilt in the test; it should say so.

**Repair:** add two-world tests for APPEND and tag-after-build, and a counted-checkpoint test for R8-1. Record the mutant outcomes at the final tip.

### O-3 — Low observations (no reader exposure found)

1. **APPEND with only hidden inputs.** `begin` tests APPEND's emptiness before the exclusion (index_jobs.py:450 against 458). A write consisting only of hidden tagged records therefore publishes an empty E2 segment and moves the E2 watermark; a MERGE follows about 45 s later. The parts stay unnamed (`if not spans`, e2.py:158), and watermarks reach the reader only as opaque tokens. This is O-2's layout class.
2. **Purge rewrite statistics.** `_rewrite_exact` sets E2 statistics to `spans = len(surviving)` over the whole range (purge.py:150). That includes excluded spans, while the builder counts processed spans. E2 statistics are decoded but never used.
3. **Segments built before this change.** E2 segments published before `d0a94fe`, with tagged unions, stay `output_ineligible` until the next MERGE or REBUILD. Nothing bumps a version or resets readiness. This matters only for databases carried across the change.

### Other checks (no defect found)

**Renderings:**
- **Rendering R of an excluded source X:** R is an authored, untagged record (capture.py:731–735). It stays in E2 from its own payload, which is consistent with §7.4's authored-record rule. R never enters a reader's population, because `_rendering_blocked` requires X readable.
- **A differs, rightly:** A also excludes R, because A embeds from X's payload (`_a_fields`).
- **A tagged rendering of a readable source:** it is excluded and hidden; the source is unaffected.

**Readers:** no reader path includes a tagged record. Search constructs the only `Snapshot` in `src` and always passes the caller. `rights_on` applies `tags_allow` with no administrator bypass.

**Delta and parts:**
- The E2 delta and the parts count population spans only.
- `_skipped` omits zero-span parts.
- `evaluated` = population − skipped spans.

**Other tiers:**
- **E1:** no segment tag check; BM25 statistics over the population. Only O-2 remains.
- **A and the label index:** already filter on `SATISFIED_TAGS`; the label index is not used by search.
- **Coordination records:** tags hide them through `authz.readable`.

**Purge, restore and races:**
- **Purge:** it rewrites from surviving spans, and the excluded record has no postings.
- **Restore coverage:** it reads readiness only.
- **A tag added between `begin` and the worker:** the race pre-exists and falls under R9-2.

**`session_open`:** a replayed open gets the current configuration, which is harmless.

## Recommendation

**PASS for increment 11a within its stated scope, conditional on the running whole suite (`unix7`) and the 58 `c11a` mutants finishing with no failure and no unexplained survivor.** This is not a PASS of record. If either run fails, the recommendation becomes NO-PASS on that result.

**Why no NO-PASS:**
- I found no counterexample in which a reader's answer contradicts accepted text.
- R8-2's exclusion makes the two worlds of round eight answer alike on every reader path I traced, for REBUILD and APPEND.
- R8-1 and R8-3 bound their cost and disclose nothing new.
- R8-4's fixes are right for every consumer of `session_open`.

**What should be done before the Codex pass:**
- **R9-1 and R9-2 (Medium):** repair or state as limits, and route as above. R9-1's caller-less wrong answers and V-31's loss of production realization contradict an internal contract and an accepted evidence row, not a reader answer. By the SC-I10B-04 and I-198 precedent they are limits to record, not blockers.

**What I checked:**
- every changed line in the range;
- E2 build, worker, field and lookup paths for REBUILD, MERGE and APPEND;
- renderings in both directions;
- the E2 delta and the empty-segment parts;
- caller-less evaluation and `verify_against_reference`;
- tags added after a build;
- purge rewrites and restore coverage;
- E1, A, the label index and coordination for tag-driven disclosure;
- R8-1's checkpoint arithmetic and its confidentiality;
- R8-3's order of checks and its callers;
- `session_open` consumers and the §19 tokenizer test;
- the new and changed tests and mutants;
- the four survivors' answers;
- the logs.

## Disclosures

- **Material findings:**
  - R9-1 and R9-2: Medium, non-blocking.
  - R9-3: Low.
  - O-3: Low observations.
  - The SERIOUS CHALLENGE is conditional on D3's ruling (§3).
  - I launched no agents. I used only the read-only commands in §1.
- **Realized results and null envelope:**
  - I produced only hashes, Git observations and static traces.
  - I reviewed realized results: `wt11a6_t4.log` (195 OK), `wt11a6_t5.log` (231 OK), the unfinished `wt11a_unix7.log`, and the recorded mutant results at `3ef0bfc` (survivor rows only).
  - I ran nothing and prepared no gate evidence.
  - I establish nothing about:
    - the whole-suite or mutant outcomes at `d0a94fe`;
    - which modules and commit `t4` and `t5` ran (taken from the request and file times);
    - whether `Tokenizer` actually ran (inferred from "OK" without a skip count);
    - real costs and latency for R8-1 and R8-3;
    - retrieval quality;
    - concurrency.
  - I did not examine:
    - `index.py` beyond `Snapshot` and the start of `_evaluate`;
    - `deletion.py`;
    - `label_index.py` beyond grep;
    - `restore.py`;
    - `overview.py`;
    - `index_reference.py`;
    - `test_daemon.py`'s content;
    - the full evidence specification beyond F-TAG, F1-man and V-31.
- **Variants:**
  - I evaluated none by execution.
  - By reasoning I traced two-world pairs with and without hidden tagged records for:
    - REBUILD;
    - APPEND, including a hidden-only APPEND;
    - MERGE;
    - renderings of excluded sources, and excluded renderings;
    - tags added after a build;
    - a change of registry;
    - caller-less snapshots;
    - purge;
    - coordination rows at the every-256th-row checkpoint;
    - A segments that do and do not cover the population.
  - I also traced each new mutant against its test.
  - Nothing was selected on results.
- **Recorded tensions against D1 and D2:**
  - I read D1 1.22 F-46, D2 1.11 §7.2 and §7.4, annex R5, R6, RT5, T148 and T167, core §7.3.4, §7.3.5, §7.4 and §9.5, D4 §9.2–§9.5, §10.3 and §10.4, and evidence V-31.
  - I grepped `workplans/active/` for SERIOUS CHALLENGE records naming §7.4, restriction tags, F-46, T148 or "index entry". I found SC-I10B-04 (core §7.4 against T111 and F1-man; reclassified by Astra as a policy and evidence limit). It bears directly on R9-2.
  - I found no recorded tension against F-46 item 2, D2 §7.2 item 3 or D2 §7.4.
  - I did not read the D1 tension maps, the full owner-decision records or every standing SERIOUS CHALLENGE record, so I cannot exclude a tension recorded there.
  - **What each finding relies on:**
    - R9-1: D4 §9.3, §10.4 and R6 items 3 and 5;
    - R9-2: core §7.4, annex R5, V-31 and SC-I10B-04;
    - R8-1 and R8-3: D2 §7.4 and T167.
