# Review of increment 16c-8b, round one

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This is a cross-family review of the author; I am the same family as the integrator and as the authors of the closure audits and ledger, so it is not independent of the integration or of the audits.
- **Subject:** branch `upms-increment-16c8b` at `d6b4a75`, the diff against `d623bf4` (10 paths: 5 under `src/upms`, 5 under `tests`). Tests ran in the extracted copy `.dev/rev8b` (I confirmed every file under `src/` and `tests/` equals the commit's blob, except `src/upms/_hostcheck_tool.py`, which git stores as a symlink and the copy holds as its target's content).
- **Protocol:** SSDP 7.2.1. Falsification only; no candidate code was changed and nothing was committed.
- **Verdict: NO-PASS.** The X16/X31(i) build makes `key:` atoms reach coordination records and state absence over them, which accepted D4 0.77 §10.3 step 10 and the owner's ruling D-205 B20 (reading R-44, "as built ... (keep)") forbid; the ledger's "code gap" that asked for it is a misreading of D4, and the one existing test that pinned the accepted behavior was inverted (F-16C8B-01, F-16C8B-02). The other production changes are local and hold their stated purpose, with weaker tests than claimed (F-03 to F-05). The sampled tests of the data and authority rows mostly drive real owners, and every registered mutant I ran was killed.

## Inputs (SHA-256)

| Input | SHA-256 |
|---|---|
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` (main checkout) | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` (main checkout) | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` (main checkout) | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Questions_25_2026-12-03.md` (B20 row) | `497f3789860e098109c3c1c45c00022d936d132ca4cd83187c372aae446ed6c4` |
| `.dev/wip/i16c/closure/LEDGER.md` | `9e2c6df1ce4e2e4752ea7c67f8d1ef6b14a50a2bfeb742c800c85d984116fa7a` |
| `.dev/wip/i16c/closure/audit_B.md` | `b149b730cff38ebc811e7ac0e8919aab2f13f324463a8d1fb9cbfc3c73e16b6b` |
| `.dev/wip/i16c/closure/audit_C.md` | `76e779580f440622703aeea60619c996ca5f6d1d35e0f8aa7893a8aa3d2ce5a1` |
| `.dev/runs/s16c8b/brief.md` | `b5ebb33d6901a7dbcc4b4ff32edf004e8af7a11df2107025591fb48dd7098c70` |
| `.dev/runs/s16c8b/report.md` | `f8ec7628210d087eb74062a3c1b166fad208e30ce3d0a136b93bf98209f3b0f4` |
| `.dev/wt8b/.dev/wip/s8b/REPORT.md` | `0426314f381dc93670509426b15e9d706c5e350f27f3a14a6a0aa780167c00c2` |
| `src/upms/README.md` at `d6b4a75` | `8b979ff38d3d0316f09d2e0ccf17a4078b293198b9404438bb35fb2cde21bf5e` |
| `src/upms/coordination.py` at `d6b4a75` | `e1b06431fb91b6a66fbe2ad7ea02c07c79889cdadf3c7b4f93cf0c1294c34986` |
| `src/upms/deferred_language.py` at `d6b4a75` | `964cc5a58fbcbbfaaf2ea864c34c8883008ffc10298bf284f540dce3f2158f97` |
| `src/upms/e2.py` at `d6b4a75` | `245030c09831f01e0274f639dc6d8e3ec858dad85935996765b4ac9671dbe9b3` |
| `src/upms/search.py` at `d6b4a75` | `a7d5dc67f9708ef1bb84a42529a6c3792c03210957db9c147c6773ee4cc7bca0` |
| `tests/fretrieval.py` at `d6b4a75` | `82226d1ccd59c0887eabea7e93a05072b39c7ad236366b0add6bc56c38167eb8` |
| `tests/review_mutants.py` at `d6b4a75` | `10ebced95ad4a8e81e54a6204d46e59cff62d0d6e1d8ad7c9b33c8ce127f7182` |
| `tests/test_increment16c6a_db.py` at `d6b4a75` | `2ef1f180ec80ba457258be7de1e56abde504627eb1aa511377c54ae90775485f` |
| `tests/test_increment16c8b.py` at `d6b4a75` | `100c9ce496ca45cfc10687d80347f25e8b5227e08ac1f3a27c3da9c400c21ce5` |
| `tests/test_increment16c8b_db.py` at `d6b4a75` | `529241ffca6cf3cfe8e8bc12ff9c0cca963da23296ee3877387e09ae65d240ec` |

My probes and logs are under `.dev/logs/r16c8b/` in the main checkout, outside the candidate tree; the scripts are bound in "What I ran".

## Findings

### F-16C8B-01 (High, blocks; route to the owner, not to code): `key:` now reaches coordination records and states absence over them, against accepted D4 and an owner ruling

- **Where:** `src/upms/search.py:1055-1056` (structural atoms other than `key` alone mark coordination records unevaluated), `search.py:1161-1202` (key plans matched against each coordination record through `e2.coordination_key` and `e2.coordination_formula`), `src/upms/e2.py:146-150` (`lookup` returns every snapshot span as evaluated for a `key` atom, before any E2 readiness or key check), README I-208 and I-102 rewritten.
- **Accepted text:** D4 0.77 §10.3 step 10, adopted by D-205 B20 as reading R-44: "Coordination records are matched on their text in the canonical tables ... Structural atoms do not reach them, so a plan with a structural atom never states absence over them." and "The extraction index's delta is not evaluated at query time, so a structural route over spans not yet extracted states no absence." The owner's B20 row (`UPMS_Owner_Questions_25_2026-12-03.md`, "coordination records in search") is "As built, with the limits recorded (keep)"; the README I-208 that D-205 adopted said "`key:` atoms are not resolved against coordination keys". This commit rewrites that adopted reading to its opposite.
- **Evidence (reviewer probe `probe8b_db`, run3):** a population of one coordination record and one note whose span was never extracted into E2, E1 and A built. `key:<absent>` as a lexical formula and as a structural route both return `absence: "No item of the population satisfies the plan at these versions."`, `total: exact`, no skipped part. The control `path:<absent>` on the same population withholds absence and reports `E2 e2_unbuilt` and `coordination records structural_atom_not_evaluated`. At `d623bf4` the key plans took the control's path (code at `d623bf4` `search.py` appended the `structural_atom_not_evaluated` part for any structural atom, and `e2.lookup` had no `key` branch).
- **Why the ledger's "code gap" is not one:** evidence X31(i) asks that "the key, path and issue [be] resolved as exact identifiers"; D4 §10.2 step 2 resolves "exact identifiers of records, keys, paths and issues", which `search` already did at the base by the key's opaque identity (Sol's own report: "Bare opaque coordination IDs already resolved at the base"; `RepairsOne.test_F06_*`). Evidence X16 asks for "expected ... matches" of the structural atom `key:` without saying it must reach coordination records. Read with §10.3 step 10, the base behavior (no `key:` match over coordination records, no absence stated) satisfied both rows. The closure audit (audit_C X16 row) and ledger cited D4 §9.2 and §10.1 but not §10.3 step 10 or B20; that is the audits' error (same family as me and the integrator), and the brief passed it on as a build item.
- **Also:** the `e2.lookup` `key` branch marks unextracted spans evaluated, contrary to §10.3 step 10's third bullet and to the E2 tier of §9.2, which lists coordination keys "each with extractor version and span". The reading "ordinary spans have no key field" is a D4 question, not an implementation choice.
- **Repair required:** restore the base behavior for `key:` over coordination records and spans (the `d623bf4` code paths, README I-208/I-102 text and the 16c6a assertion of F-02), keep the new tests only where they hold under it, and record X16/X31(i) as realized by the base. If the owner wants `key:` to reach coordination records, that is a D4 revision of §10.3 step 10 and R-44 with its own absence rule, raised to the owner as a possible SERIOUS CHALLENGE against the ledger's reading, not built ahead of it.

### F-16C8B-02 (Medium, blocks with F-01): the one test that pinned the accepted behavior was inverted

- **Where:** `tests/test_increment16c6a_db.py:933-941`, `AuditSearchWindows.test_X16_key_atom_and_similarity_only_have_no_absence_claim`.
- **Change:** it asserted an empty exact group and a `structural_atom_not_evaluated` part for `key:<key_id>`; it now asserts a match and the absence of that part. Its name still promises "no absence claim", which now holds only because a match exists. No test left in the tree exercises a `key:` plan with no match over coordination records or unextracted spans. Reviewer mutant `rev_e2_key_spans_unbuilt` (the `key` branch reports E2 unbuilt instead of evaluated) survives every X16 test.
- **Repair required:** with F-01, restore the original assertions; add the no-match `key:` case over coordination records and over an unextracted span (absence withheld), with a mutant.

### F-16C8B-03 (Medium): the X7 refusal-envelope repair is covered at one of three sites, by a proxy

- **Where:** `search.py:1842`, `1883`, `1990` now issue the `reached` snapshot token compact. Sol observed the defect: a legacy `reached` token randomly pushed the `restart_required` refusal over the 256-token envelope, and `delivery.envelope` raised `EnvelopeTooLarge` out of `op_search` (Sol's `final-edited-modules.log`).
- **Gap:** the test asserts only that `reached` starts with `v2.`, not that the refusal envelope is within D4 §10.10's bound, and only the continuation-floor site is driven. Reviewer mutant `rev_floor_reached_legacy_other_sites` (legacy encoding at `1883` and `1990`) survives `test_X7_*`. The compact token grows by 16 bytes per scope, so the bound holds for this slice's one personal scope (D4 §5.2) but no test states the margin; and the refusal path still has no handler for `EnvelopeTooLarge`.
- **Repair required:** drive the two new-search floor refusals; assert the rendered refusal envelope's `envelope_ref` against `ENVELOPE_LIMIT` over repeated issues (the overflow was random); record the scope-count bound or handle the overflow.

### F-16C8B-04 (Medium): the deferred-language manifest's exclusion list is unbounded and attached to unrelated jobs

- **Where:** `src/upms/deferred_language.py:123-137`.
- **Behavior:** every language job, inside its write transaction, scans and lists in its manifest **every** tagged pending revision of its home scope as `processor_ineligible`, without a limit. A tagged revision is listed again in each later job's manifest for as long as it stays pending (no rule lets it be processed), and it is listed nowhere if its scope has no untagged pending input. D4 §9.2 requires "The exclusion is listed in the job's manifest"; these revisions were never candidates of the job that lists them. Under F-TAG at F-ENV scale this grows as tagged × jobs. No current read surface exposes `input_coverage`, so I found no disclosure today, but the manifests ride in backups and archives.
- **Test:** `test_F1_man_BK3_*` uses one tagged and one untagged revision; it does not discriminate the growth, the repetition or the no-untagged case.
- **Repair required:** record each exclusion once (for example an exclusion attempt per tagged revision, or a bounded list with a count), and test two tagged revisions, a later job, and a scope with only tagged pending input.

### F-16C8B-05 (Medium): F-MIX's expected language tags are not what the pinned detector produces

- **Where:** `tests/fretrieval.py` F-MIX; `tests/test_increment16c8b.py` `test_F_MIX_*` patches `lang.detect` with the fixture's own answers.
- **Evidence (reviewer run5):** the three F-MIX texts through the real `lang.tag`: byte ranges and Han scripts agree, but every Latin run is `und`, not `en` (the pinned detector's confidence is below D4 §8.3's 0.8 threshold; the 16c-8a review found the same for V-10's sentence). Evidence §2.1 says F-MIX carries "expected spans, language tags and analyzer tokens"; with the detector bound to the fixture, the test checks `lang._segments` only, and the expected tags were adjusted after observing outputs (Sol's REPORT: "Development reruns also corrected oracles, fixture annotations"; "after the F-MIX annotation change"). `T60` declares its spans, so no case runs F-MIX through the real detector.
- **Repair required:** keep the split test, but add F-MIX through the pinned detector with the tags it gives, and route the `en`-versus-`und` disagreement with evidence §2.1/V-10 to the evidence owner with the 16c-8a finding rather than encoding the desired tags in the fixture.

### F-16C8B-06 (Low): production branches of the key path with no killing test

Reviewer mutants on the commit's own production lines: `rev_e2_key_spans_unbuilt` survived (F-02), `rev_key_budget_only_every_256` (the per-record budget check for key plans reverted to every 256th record) survived the X16 tests, `rev_floor_reached_legacy_other_sites` survived (F-03). Of the 66 `c16c8b_` mutants, 8 mutate lines this commit changed; the rest mutate pre-existing code (legitimate for the test-strength rows, but they do not cover the new production paths). If F-01's repair removes the key path, the first two lapse.

### F-16C8B-07 (Low): `plan_ref` beside a continuation token is refused with the wrong error, and an equal one is accepted

`search.py:1820` refuses a mismatched `plan_ref` with `position_unsatisfied{reason: token}` and accepts an equal one. D4 §10.1: a re-issue "may carry `min_position`, `request_id`, `task_ref`, `max_content` and `detail`. Any other argument ... is refused with `plan_invalid{reason: plan_ref}`"; `continuation_token` is not in `REISSUE_ARGUMENTS`. The refusal reveals nothing of the token, which satisfies X7, but the code and the accepted equal case differ from §10.1. Repair: refuse `plan_ref` with `continuation_token` as §10.1 states, or record a proposed reading.

### F-16C8B-08 (Low): T145's oracle cannot tell a mismatch from a partial execution; the failure was moved, not explained

See "T145" below. Repair: before comparing, assert that every segment part and the delta are `evaluated`; on disagreement, continue the pass and log counts and part statuses (no predicates or locators); rerun the original shared-fixture placement. Also, the merge-omission mutant is killed by the test's `assertFalse(delta)` coverage check, before the reference comparison runs, so the oracle itself is not shown to discriminate it.

### F-16C8B-09 (Low): weak witnesses on two closed or exercised rows

- **X18:** the plaintext scan of WAL and archive copies has no positive control: the capture's marker is sealed under its unit key before it reaches PostgreSQL, so an unencrypted WAL copy would likely not contain it either; `c16c8b_wal_written_clear` is killed by the `age` header assertion. (Not run here: the test needs Unix sockets.) Add a positive control (a value known to be on disk in clear, or the mutated copy shown to expose it).
- **BK-4:** the second-principal refusal is checked by calling `reads.target` directly, not through MCP or the daemon, and the agent-session, tagged-grant and review branches remain open (Sol says so). See SC-16C8B-02 for the review branch.

## The SERIOUS CHALLENGES Sol proposed

- **SC-16C8B-01 (X31(k) "`estimate` never appears in any result" vs D4 §10.3 step 2): misreading, no conflict.** X31(k)'s oracle cites "(D4 0.9 §10.5)", whose sentence, kept in 0.77 §10.5, is about the total: "`execution.total.status` is `exact`, `lower_bound`, `estimate` or `unknown` ... `estimate` is not produced in this slice, since no total is computed from statistics alone". Branch (k) is about a segment with unavailable statistics giving `unknown`. The admission estimate of a budget-limited answer (§10.3 step 2, X20) and `budget_limited{estimate}` (§17) are other fields. The evidence owner may tighten the words to "no `execution.total.status` is `estimate`"; X31(k) stays open for Sol to test on that field.
- **SC-16C8B-02 (BK-4 second human vs D4 §4.1): misreading of the authority; the `forbidden` is a fixture defect, not a production defect today.** Evidence §2.1 itself declares F-MULTI "a **fixture-only** extension beyond this slice's one-user, one-personal-scope contract ... Production still has exactly one human user and one personal scope (D4 §4.1, §5.2)". In production the unique index `canonical.principal_one_human` (`0001_canonical.sql:126`) guarantees one human per tenant, so `backup._owner`'s `ORDER BY s.scope_id LIMIT 1` is unambiguous. The BK-4 test drops that index; with two personal scopes, the owner chosen depends on scope-ID order, and the recorded owner's valid review is refused when the peer's scope sorts first. The harness must make the recorded owner the one `_owner` selects (for example create the peer's scope with an identity that sorts after the owner's, or register the owner explicitly in the fixture); no authority question is needed. A fail-closed check for more than one human would be a robustness improvement, not a contract duty.

## T145 shared-fixture mismatch: my view

Sol's `final-control.log` shows one `mismatch` at the rebuild pass, plan 825, a `Term`, in `RetrievalCases` after 30 agreements on the same predicate in the same pass; the moved test passed in an isolated `DeletionFixture` (`index-sequence.log`). I do not think this is evidence of a data-owner defect, but it is not explained:

- The snapshot connection is `REPEATABLE READ` (`reads.read_snapshot`), so concurrent canonical or serving writes from earlier tests' background work cannot change what production or the reference read within the pass.
- `verify_against_reference` for a lexical predicate returns `mismatch` whenever `execution.matches` differs from the reference, without looking at the execution's segment parts. `index.py` turns a key-lease expiry or a statement deadline during a segment into an `unevaluated` part (`index_key`), dropping its matches. The pass runs 2,000 plans on one snapshot under a 60 s index-key lease while the machine was loaded; a lease expiring mid-plan would produce exactly one honest partial execution that this oracle calls a mismatch. That is the most likely cause.
- A real disagreement (a wrong posting or a reference error) would recur on the later 170 plans with the same predicate; the test stops at the first failure, so the log cannot exclude it.
- `verify_against_reference` is production code (README I-96), so the same misclassification would appear in any production self-check that uses it.

The repair is F-08's. Moving the test to a fresh fixture removed the observation without explaining it.

## Production changes against the brief's questions

- **`key:` and exact resolution (D4 §9.2, §10.1, §10.3):** F-01. Exact key resolution by opaque identity predates this commit. A key's own identifier written in `query_text` is not resolved (probe `PROBE-RESOLVE`: `resolved: []`, the record found only by lexical match on its text); Sol records "A bare exact key mention uses the opaque ID" as proposed. That reading of §10.2 "exact identifiers of ... keys" needs the D4 owner if X31(i) is to rely on it.
- **Disclosure:** I found no path that shows a coordination key, value or locator to a reader without the right. The population is readable records only; `load_key` checks the registry revision's readability; an embargoed key yields no match and no identity (`test_X16_key_atom_*`, mutants killed); the `index_key` part counts only readable records, once per scope (`c16c8b_double_count_unavailable_key` killed). The excerpt now shows the readable key identifier for a key match.
- **X7 envelope:** F-03. Within this slice's one personal scope the compact token fits; the proof is missing.
- **Unrelated search behavior:** the coordination fact's `route` is now the member's group (unchanged value for lexical members); key plans check the budget on every record; `plan_ref` beside a continuation is now refused when it differs (F-07). The touched modules pass (run4).
- **`deferred_language.py`:** F-04. Moving the tag filter from `_PENDING` into `_pending` changes no other caller.

## Tests sampled (data and authority first)

| Row | Owner driven | Outcome asserted | Note |
|---|---|---|---|
| X16 key atom | real `search` through MCP | match, witness, embargo hides, case-exact, corrupted HMAC | tests the behavior F-01 forbids |
| X16 one unavailable | real KMS unwrap failing for the index key | one `index_key` part, absence withheld | real |
| X31(i) | real `search` | identifier route, path and issue facts, `compiler_version` | key part passes at the base; not new |
| T143/CAP-1 | real `search`, injected monotonic clock | absence then none, one E1 segment part, `lower_bound`, no `page_limit` | real; candidate-cap branch is in older tests |
| X7 | real `search` | tamper, conflicting plan, floor, reached position | prefix proxy for the envelope (F-03) |
| Q4-6 | real coordination offer and correction | duplicate refusal without identities; quota retry | real |
| CM-1, CM-6, CM-2 | MCP server and daemon restart | status, bounds, layers, re-send and re-check after a tag | real; CM-1 sets the allowance by SQL |
| RETRY-1(a) | real deletion confirmation | one tombstone, replayed, same identity | real |
| Q4-1 (c), (e) | real recovery log and logged operations | one commit, nothing re-run | restart is a new log object in-process |
| BK-4 | `reads.target` | opaque refusal, `scope_contained` only for the readable target | not through MCP; review branch open |
| F1-man / BK-3 | real deferred-language job after restore | detector not called before the manifest; exclusion recorded | see F-04 |
| X18 | real replica commands | `age` header, marker scan | scan lacks a positive control (F-09); not run here |
| T145 | real index jobs | reference agreement | see T145; mutant killed by the delta check |

## Mutants

All 66 `c16c8b_` anchors occur exactly once in the candidate and every intended test exists. I ran 13 registered mutants, weighted to the commit's production lines, each in a fresh copy against its intended test only (controls: run1/run4): `c16c8b_key_atom_ignored`, `_key_digest_not_checked`, `_key_witness_from_value`, `_double_count_unavailable_key`, `_cross_plan_continuation`, `_restart_reached_legacy_encoding`, `_tagged_language_job`, `_deferred_exclusion_missing_from_manifest`, `_containment_before_visibility`, `_duplicate_witness_leaks`, `_segment_budget_unreported`, `_budget_as_page_limit`, `_merge_only_last_input`: **all 13 killed** by their intended test, each failing on the asserted claim (the last at the delta check, F-08). Reviewer mutants: `rev_key_as_unevaluated_structural` (base behavior restored for key atoms) killed only by the inverted 16c6a test; `rev_e2_key_spans_unbuilt`, `rev_key_budget_only_every_256`, `rev_floor_reached_legacy_other_sites` **not killed**; `rev_excluded_any_scope` invalid (my edit produced a SQL type error; discarded).

## Sol's open-row accounting (a check, not a review of rows Sol is finishing)

- Audit C does hold 37 `partial` rows and one `none` (T97), as Sol says; the ledger's 36 is wrong. Audit B holds 20 `partial` and CH-1 blocked. Sol's table names every one of the 58 rows.
- Rows Sol marks exercised or closed: BULK-1, T156, E1/TE-01, X20, X23, Q4-4, T62, T143, CAP-1, T60, T160, F1-man (with F-04), CM-2, CM-6, CM-8, Q3-1, Q3-9, X16 (contradicted by F-01), X31(i) (base behavior). Rows still open by Sol's own table, in 16c-8b unless stated: T04, T13, T155, T168, T97, TE-02, ENC-1, HC-1, X3, X5, X6, X7, X21, X24, X25, X27 (A-delta oracle reserved), X30, X31 (d), (k), (v), X18 (timed RPO/RTO, increment 20), RETRY-1 (c), (e) (reserved), BK-1 to BK-7, BK-10, BK-11, Q4-1, Q4-2, Q4-5, Q4-6, T17, CM-1, T145, T159, Q3-5, CH-2, ORD-1, CH-1 (OQ29). Many "remaining" cells name no increment; per the brief they stay in 16c-8b unless workplan §4.1 sends them on, which it does only for X18's timed branch.

## What I ran

All runs `nice -n 19`, one process at a time, in `.dev/rev8b` (the extracted `d6b4a75` tree), with the pinned Python, model and tokenizer and `ORT_DISABLE_TELEMETRY=1`. My sandbox refuses Unix-domain sockets, so PostgreSQL ran over TCP (`UPMS_PG_TCP=1`). Logs in `.dev/logs/r16c8b/`.

| Run | Result |
|---|---|
| run1: `tests.test_increment16c8b tests.test_increment16c8b_db` | 61 ran in 190.4 s: 54 passed, 1 expected failure (CH-1), 6 skipped for Unix sockets (BK-6, BK-7, T04 ×2 with T156/BK-11, X23, X18) |
| run2/run3: reviewer probe `review_probe/probe8b_db.py` (two versions; digests below) | run2: absence withheld only for A unbuilt; run3: absence stated for both `key:` plans, withheld for `path:` (F-01); key identifier in `query_text` unresolved |
| run4: `tests.test_increment16c6a_db tests.test_increment11a_db tests.test_increment11e_db tests.test_coordination tests.test_index_e2 tests.test_increment16c6b_db tests.test_lang` | 248 ran in 884.8 s, all passed |
| run5: `probe/fmix_real_detector.py` | all three F-MIX Latin runs `und` (F-05) |
| mutants: `probe/run_mutants8b.py` | 13 registered killed; 3 reviewer not killed, 1 killed, 1 invalid |

Log and script SHA-256:

| File (`.dev/logs/r16c8b/`) | SHA-256 |
|---|---|
| `run1-new-modules-tcp.log` | `965f64d758f3ec832aecd3b93b30359a7ab886d0d07562a8a4235a9ec7a6872a` |
| `run2-probe.log` | `f083b64abc83333cfe1df8491ca1874e4059d8fd663186f4e0bff5d3652e3e3d` |
| `run3-probe-built.log` | `3b4135314db896e649b65ca772404c385aedcbfffa3c602b1f6371e8555423f2` |
| `run4-touched-modules-tcp.log` | `e4cea8f4367fda8e1ac2add92907f368ac4fb37b139d6c86aee5dd14b5d4b08b` |
| `run5-fmix-real-detector.log` | `9f7912937ab4eddf3ab982b825c97b4c8327e946df262b72e906b4fe4f089178` |
| `mutants.log` | `99a9750b4ef4622fd65287cc3512f894aea80ba52c8260ae9c0373566d511643` |
| `probe/review_probe/probe8b_db.py` (run2 version) | `6ee362e57dc85909f6dc46fcbfe239074a6d0bf02ec9a5b755d7c74c9f51a658` |
| `probe/review_probe/probe8b_db.py` (run3, final) | `4839f5ef636f835c0e964b7a47201ea1e5d6caa8e726695ff81b06065d9e3e50` |
| `probe/fmix_real_detector.py` | `6531341f0a5e563021814868b757c18a77306672ddb89127ee0db659a0ecf714` |
| `probe/run_mutants8b.py` | `c6a88e138ebecd376dc3bc719a7bfd8a63719ad519ab3b5c669745d0af4aa509` |

Not run: the whole suite; the six Unix-socket tests of the new module; the other 53 `c16c8b_` mutants; a reproduction of T145 in its original shared placement (the original placement is not in the commit); the base `d623bf4` run of my probe (the base behavior is read from its code).

## Answers

- **Material findings:** F-16C8B-01 to -09 above; the closure ledger's X16/X31(i) "code gap" is a misreading of D4 §10.3 step 10 and D-205 B20; neither proposed SERIOUS CHALLENGE is a real conflict.
- **Realized results:** development checks on synthetic fixtures only. Null envelope: examined the commit's diff, the new and touched test modules over TCP, 18 mutant runs, two probes, the pinned language detector. Not examined: whole-suite behavior, Unix-socket and daemon-process tests, F-ENV at scale, external providers, timing envelopes, gate evidence.
- **Variants:** one probe revised after its first run (added E1 and A builds so absence could be stated), one reviewer mutant discarded as invalid; no model, data or parameter selection; no held-out data.
- **D1/D2 authority:** my judgments rest on D4 0.77, evidence 1.79 and the owner's B20 row, not on D1/D2. I searched the active workplans for B20, R-44 and I-208 and found the adoption chain above; I did not search D1/D2 records for tensions.
