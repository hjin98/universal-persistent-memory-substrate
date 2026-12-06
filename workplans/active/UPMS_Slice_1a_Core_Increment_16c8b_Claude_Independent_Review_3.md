# Review of increment 16c-8b, round three

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI). This is a cross-family review of the author. I am the same family as the integrator and as the closure audits, so it is not independent of either.
- **Subject:** branch `upms-increment-16c8b` at `80796a4`, the diff against `2bc5c9d`, which holds my round-two record. The diff touches 12 paths: 6 under `src/upms`, 6 under `tests`. Tests ran in the extracted copy `.dev/rev8b3`. Every file under `src/` and `tests/` there equals the commit's blob, except `src/upms/_hostcheck_tool.py`: git stores it as a symlink, and the copy holds its target's content.
- **Scope:** the round-one repairs (F-16C8B-01 to -09) and the rows round three closes. Round-two findings (F-R2-*) are not raised again; Sol is repairing them in round four.
- **Protocol:** SSDP 7.2.1. Falsification only. I changed no candidate code and committed nothing.
- **Verdict: PASS with recorded limits.**
  - Every round-one finding is repaired.
  - `coordination.py`, `e2.py` and `src/upms/README.md` are byte-identical to the base `d623bf4`.
  - `search.py` differs from the base only by the three compact `reached` tokens and the `plan_ref` refusal.
  - My round-one probes now give the base behavior.
  - All 13 registered round-three mutants I sampled were killed.
  - The findings below are Low and do not block.

## Inputs (SHA-256)

| Input | SHA-256 |
|---|---|
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_77.md` | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `.dev/runs/s16c8b3/brief.md` | `a010b971f1c8d5849bfff8234b3d63d52d66196bfc1821eaf53ad343712da1be` |
| `.dev/runs/s16c8b3/report.md` | `18aa132a585a1610b4c093417fae51c2e4ea983357a3232e261a6d86a16f58ec` |
| `.dev/wt8b/.dev/wip/s8b/r3-REPORT.md` | `bc5e0747417e1ac243f56faaf152664d494e07c516d73970960ddb961402269b` |
| `.dev/wt8b/.dev/wip/s8b/r3-warning-origins.log` | `ebb4ec5160daab57cd9b73131e3c3890dbfe1413d976e4eb219c64c5e2de1309` |
| Round-one record (`..._Review.md`) | `8a979293cee9eea9cd8a76d9baf8f14ea4aa3fdba8231707410eb1443de1ee05` |
| Round-two record (`..._Review_2.md`) | `ac0499f16f6698bd019b73ae69b50a6d30edd5d8599c9eeffdfebc5b6a99126b` |
| `src/upms/coordination.py` at `80796a4` (= `d623bf4`) | `f3202056474185fddd28f4ecc59529b52700c1dc9b9ea078991d0f9131a3ab93` |
| `src/upms/e2.py` at `80796a4` (= `d623bf4`) | `fa02a1131c42f63131c82afc88a9c8ce6ea34b7bf1158f7c236250ed3d1e2dfc` |
| `src/upms/README.md` at `80796a4` (= `d623bf4`) | `fcac124cc10030917c57c3159e81d10430c16464557baf19112bb52facbd25e2` |
| `src/upms/search.py` at `80796a4` | `44a3ffcae545ebdc34c960ed7f55fc162e021d3a34c451f13acaea693048e0c8` |
| `src/upms/deferred_language.py` at `80796a4` | `222e08d7bce259b4d3e4efeba281023a67fa3cee0d98928bd44182ab22c45acd` |
| `src/upms/index_jobs.py` at `80796a4` | `7ba13ecff878fc9a0afd654955a3afa72d03b714340effde4335e134e8419bdb` |
| `tests/test_increment16c8b_db.py` at `80796a4` | `636df24437f0279655c6db90581abf2d9ce55168f655e324b54cb57090801141` |
| `tests/review_mutants.py` at `80796a4` | `9d89978801e73e7ababba0bb8e41a3e3e73a8bbbcceecca8503315cea90107c0` |
| `tests/fretrieval.py` at `80796a4` | `d0deb64e9e74ee968b2b5129fca4ee27d3bd9e8a346c904b4e38996ad9bdc093` |

## Question 1: round-one findings

| Finding | Repair | Fails before | Mutant (killed here) |
|---|---|---|---|
| F-01 `key:` reached coordination records | `coordination.py`, `e2.py` and README I-208/I-102 are byte-identical to `d623bf4`. In `search.py`, the structural check, the coordination loop, `_page_texts` and `Coordinated` are back to the base code. New test `test_X16_key_atom_withholds_absence_over_coordination_and_unextracted_spans` covers both route forms, an existing and a missing key, and asserts the `structural_atom_not_evaluated` part and a nonempty `E2 delta` part | `r3-x16-before.log` at `561d142`: 5 failures (Sol's log) | `c16c8b_r3_x16_coordination_claims_absence`, `c16c8b_r3_x16_key_skips_extraction_delta` |
| F-02 inverted 16c6a test | `test_increment16c6a_db.py` is identical to `d623bf4` | the same log | `c16c8b_r3_x16_coordination_claims_absence` |
| F-03 X7 at one site, by proxy | `test_X7_each_reached_refusal_fits_the_reference_token_envelope` drives all three sites 8 times each. For every reply it asserts that the rendered envelope's measured size equals `envelope_ref` and is within 256, and that the bound still holds with one token reserved per ASCII byte of the `reached` token | the d6b4a75 legacy sites; mutants | `c16c8b_r3_x7_request_floor_legacy`, `_execution_floor_legacy`, and my round-one `rev_floor_reached_legacy_other_sites` (now killed) |
| F-04 unbounded exclusion list | One cancelled, input-free manifest per tagged pending revision, recorded once (`_UNRECORDED`), including tagged-only scopes. Untagged jobs list only their own input. The processing record carries the tagged revision's tags | `r3-review-before.log` (F1-man) | `c16c8b_r3_f1_man_repeat_exclusion`, `_no_tagged_only_attempt` |
| F-05 F-MIX tags | The real detector now decides. The Latin runs are `und`, and the V-10 disagreement is routed to the evidence owner. My detector probe now matches all three texts | `r3-review-before.log` (3 subtests) | Sol's `c16c8b_r3_fmix_accept_unconfident_language` (not run here) |
| F-06 untested key paths | Moot: the paths are removed. Every compact site is now mutated | — | as F-03 |
| F-07 `plan_ref` beside a continuation | Refused with `plan_invalid{reason: plan_ref}` before verifying the token, whether the plan matches or not (D4 §10.1). An escalation replay drops `plan_ref` when it carries a page (`delivery.py:351`) | `r3-review-before.log` (X7, 2 subtests) | `c16c8b_r3_x7_mixed_continuation_and_plan` |
| F-08 T145 oracle | `verify_against_reference` returns `incomplete` when any E1 or E2 part, the delta or a span is unevaluated. T145 no longer stops at the first disagreement: it counts every non-agreement, `incomplete` included, logs part statuses and fails at the end | `r3-review-before.log` (T145 incomplete) | `c16c8b_r3_t145_incomplete_as_mismatch` |
| F-09 X18, BK-4 | X18 places a plaintext restore-point name in WAL, shows it in the raw spool, and shows it absent from the encrypted retained copy. That is a real positive control; I could not run it here (Unix sockets). BK-4 now runs through a real daemon `Connection` and MCP server with the one-human and one-personal-scope indexes intact | — | `c16c8b_r3_bk4_mcp_containment_before_visibility` |

**My round-one probe, rerun:** `r3-run2-probe.log`, with E1 and A built and a span never extracted into E2.

| Plan | Absence | `total` | Skipped parts |
|---|---|---|---|
| `key:` as a lexical formula | withheld | `unknown` | `E2 e2_unbuilt`, `coordination records structural_atom_not_evaluated` |
| `key:` as a structural route | withheld | `unknown` | the same two parts |
| `path:` (control) | withheld | `unknown` | the same two parts |

The key plans are now indistinguishable from the control. A key identifier in `query_text` is still unresolved, as at the base (`resolved: []`), and found only by lexical match. That is the base behavior, and Sol's proposed reading that the opaque ID resolves stands unchanged. Nothing from round one's key path remains: no `structural_kinds`, `coordination_key`, `coordination_formula` or `Key.identifier_hmac`, and no `kind: key` fact.

## Question 2: production changes and proposed readings

- **`deferred_language.py`:**
  - `cancelled` is a D4 §5.2 processing outcome.
  - A tagged attempt commits a manifest with no input revisions and no spans and makes no detector call; the job returns before the hook.
  - The candidate check repeats inside the committing transaction.
  - Lifting a tag makes the revision untagged and eligible again.
  - **Reading (one cancelled, input-free manifest per tagged attempt): accepted as consistent with D4 §9.2**, which says "The exclusion is listed in the job's manifest, ... only to readers who may know that it exists". The attempt is the job, and its processing record carries the input's tags. See F-R3-01 for the missing test.
- **`index_jobs.py`:** `incomplete` is a new outcome of a production method. No production caller treats it as an incident, and the prune-conflict path is still checked first. README I-96 lists agreement, pruning omission and mismatch, so `incomplete` is undocumented (F-R3-03).
- **`search.py`:** see F-07 above. No other change against the base.
- **X7 reading (one reference token reserved per ASCII byte of `reached` ciphertext): accepted.** It is a sound upper bound, because every token of the pinned tokenizer covers at least one byte of ASCII text. It is a test assertion, not a production rule, and it is stated for this slice's one personal scope.

## Question 3: test strength

| Row | Assessment |
|---|---|
| X5 | Real. The correction and deletion cases go past the walk bound with `graph.NODES` patched to 4, and assert `ancestry_coverage: truncated`. The deletion case keeps the published segment set pinned (stale indexes), searches at `decision_basis`, checks neither IDs nor text is released, keeps the authored observation readable, and finds every generated rendering tombstoned |
| X30 | Real. A decision's `cites a withdrawn record` label appears in search JSON and text after a retraction, and history shows the `retraction` control. After deletion and a proven restore, identical bytes get fresh identities; `c16c8b_r3_x30_capture_reuses_deleted_logical_id` was killed |
| ENC-1(a) | Real. The same term in two scopes gives different keyed postings, decoded from the sealed bodies with each scope's key; both agree with the reference; search returns both. Uses the 16c6a `second_scope` fixture, which drops the one-human index (F-R3-02) |
| ENC-1(e) | Real. A warm cache, a cache bounded to one segment, and a zero cache each give the same search with similarity evaluated, and the on-demand decrypt counts differ as expected |
| BK-3 | Real. A proven archive restore with the surviving log replays the deletion, the grant narrowing, the embargo and the processor removal. Removed processors receive nothing: language and model are patched to fail, `schedule(tier="A") == []`, `queue` is refused, and no processing row is added |
| BK-4 | Through MCP with constraints intact. The peer scope belongs to an existing service principal, not a second human (F-R3-02) |
| X31(k) | Real. With `statistics=NULL` and empty postings in one segment and its read failing, total is `unknown`, that segment is named with `statistics_unavailable`, and the readable match survives. Plans of every other kind give totals in {`exact`, `lower_bound`, `unknown`}. `c16c8b_r3_x31_unavailable_total_estimated` was killed |

## Question 4: mutants

I ran 13 of the 27 `c16c8b_r3_` mutants, each in a fresh copy against its intended test only (controls: r3-run1). All 13 were killed:

- `x16_coordination_claims_absence`
- `x16_key_skips_extraction_delta`
- `x7_request_floor_legacy`
- `x7_execution_floor_legacy`
- `x7_mixed_continuation_and_plan`
- `f1_man_repeat_exclusion`
- `f1_man_no_tagged_only_attempt`
- `t145_incomplete_as_mismatch`
- `bk4_mcp_containment_before_visibility`
- `x31_unavailable_total_estimated`
- `enc_scope_terms_share_key`
- `x30_capture_reuses_deleted_logical_id`
- `bk3_drop_replayed_grant`

The X7 kills surface in the log as the final `len(observed) == 24` count, after the per-reply checks of the affected site failed inside `subTest`.

Reviewer mutants:
- `rev_floor_reached_legacy_other_sites` (round one) is now **killed**.
- `rev_r3_tagged_attempt_untagged_record` is **not killed** (F-R3-01). It writes the tagged attempt's processing record with no tags.

In all: 15 mutant runs, 14 killed (13 registered, 1 reviewer) and 1 reviewer mutant not killed.

## Question 5: ENC-1(h) against D4 §10.3: no conflict with §10.3; a vacuous branch to route

- **§10.3 step 10 concerns coordination records.** "Coordination records are matched on their text in the canonical tables ... Structural atoms do not reach them".
- **ENC-1(h) concerns a different tier.** It asks for "E2 lookups of ... a coordination key" with "the same matches as an unkeyed reference". That is the E2 tier over spans. D4 §9.2 lists "coordination keys ... each with extractor version and span" in E2, and §10.3 does not forbid E2 key entries on spans.
- **The real gap is a D4 silence, not a conflict.** §9.1 item 4, "Rule-based E2 extraction, version 1", lists paths, URLs, issue references, dates, quantities and code identifiers, but no coordination key. No other D4 rule says which spans carry a coordination-key E2 entry. So in this slice a `key:` E2 lookup always matches nothing, and ENC-1(h)'s key branch can only be met vacuously: an empty match equals an empty reference.

Sol is right to send it to the owner, but the question to ask is "should ENC-1(h) drop the coordination key, or should D4 define a coordination-key E2 entry?", not "§10.3 versus ENC-1(h)". Dropping the key from Sol's ENC-1(h) test is correct meanwhile.

## Question 6: the three psycopg warnings

Sol's explanation is correct. All three allocation sites in `r3-warning-origins.log` end at `daemon.py:1509`, the advisory-lock connection that `op_index_begin` opens. That connection is closed by `_leave_index_lane`, which runs on job completion and from `Connection.closed()` on disconnect (`daemon.py:1665`). The three tests drive the daemon through `tests/test_index.LocalIndexer`, which never disconnects, and two of them interrupt or abandon a job, so the connection outlives the test. This is a test-harness leak. The production disconnect path releases it.

## Findings

### F-R3-01 (Low): the tagged attempt's restriction tags are untested

`deferred_language._record` sets the processing record's `restriction_tags` to the tagged input's tags. That is what keeps the exclusion visible "only to readers who may know that it exists" (D4 §9.2). Reviewer mutant `rev_r3_tagged_attempt_untagged_record` writes `[]` there and survives the F1-man test.

No current read surface lists a processing record with an empty input list, so I found no disclosure today. The claim is still untested.

**Repair:** assert the cancelled processing record's tags, and that a reader lacking the tag cannot see the attempt; add the mutant.

### F-R3-02 (Low): BK-4's second principal is now a service principal

The F-MULTI peer scope's owner is the existing `cli` service principal, and the opaque-refusal branch is the owner reading the peer scope's target. Evidence §2.1 F-MULTI defines "a second human principal", and BK-4's first expectation is "The second principal gets `not_found_or_unauthorized`" for a target in a contained scope.

The test keeps the production indexes, which is good, and its per-scope review branch holds. But no human reader other than the owner is exercised.

Meanwhile, ENC-1(a) in the same module creates a second human by dropping the index, through the 16c6a `second_scope` fixture.

**Repair:** either record this as a reading of F-MULTI, or add a variant with a second human and a scope identity that sorts after the owner's, as my round-one SC-16C8B-02 verdict suggested.

### F-R3-03 (Low): `incomplete` and the exclusion lookup are undocumented or unindexed

- **Undocumented outcome:** README I-96 still lists only agreement, pruning omission and mismatch for `verify_against_reference`. Add `incomplete`.
- **Unindexed lookup:** `_UNRECORDED` runs a JSON-containment `NOT EXISTS` over every language-processor manifest, with no index on `canonical.input_manifest`. It runs for each tagged pending candidate on every `run_once` poll and again in the committing transaction. That is negligible now, and it grows as tagged revisions times manifests. Record the bound or key it.

## What I ran

All runs were `nice -n 19`, one process at a time, in `.dev/rev8b3`. PostgreSQL ran over TCP because my sandbox refuses Unix sockets. Logs are in `.dev/logs/r16c8b/`.

| Run | Result |
|---|---|
| `r3-run1-modules-tcp.log`: `tests.test_increment16c8b tests.test_increment16c8b_db tests.test_increment16c6a_db tests.test_increment16c6b_db` | 167 ran in 528.9 s. 1 expected failure (CH-1). 4 skipped (BK-5, T13 ×2, X18: sockets or standby). 5 errors: `ArchiveCases`, whose missing skip guard is F-R2-06, already raised. Every other test passed, including X16, X7, X5 ×2, X30 ×3, ENC-1 (a), (c), (e), (h), X31(k), T145 ×3, F1-man, BK-3, BK-4 and the restored 16c6a test |
| `r3-run2-probe.log`: round-one probe `review_probe.probe8b_db` | Key plans withhold absence with both skipped parts, the same as `path:` |
| `r3-run3-fmix.log`: round-one F-MIX real-detector probe | All three texts match the fixture |
| `r3-mutants.log`: `probe3/run_mutants8b3.py` | 13 registered killed; 1 reviewer killed, 1 not killed |

| File (`.dev/logs/r16c8b/`) | SHA-256 |
|---|---|
| `r3-run1-modules-tcp.log` | `0119893d3ba78513aa25f7496e60eb3ac45db62f895fd373725649bbc709eb79` |
| `r3-run2-probe.log` | `8cbf9984b915a5d1b520f22b30ed08a896e66a71168e557686872b6eba0b0556` |
| `r3-run3-fmix.log` | `8c24f0216a5b27cb8d27522526f76cc6633c66842144a3074f4b5eaa9c8660dc` |
| `r3-mutants.log` | `cc74e2808b86f87e397deb252fafd7d703c720d61f55fbd8204614a660ef46bd` |
| `probe3/run_mutants8b3.py` | `b24a37223336de648039dada1eee88af74259a096cf83414eec4e034f9f89e8b` |
| `probe/review_probe/probe8b_db.py` (unchanged since round one) | `4839f5ef636f835c0e964b7a47201ea1e5d6caa8e726695ff81b06065d9e3e50` |
| `probe/fmix_real_detector.py` (unchanged since round one) | `6531341f0a5e563021814868b757c18a77306672ddb89127ee0db659a0ecf714` |

**Not run:**
- the whole suite;
- the socket-bound X18, BK-5, T13 and `ArchiveCases` tests;
- the other 14 `c16c8b_r3_` mutants;
- the "fails before" runs at `d6b4a75` or `561d142`. For those I rely on Sol's logs plus the killed mutants, which restore the round-one code paths.

## Answers

- **Material findings:**
  - F-R3-01 to F-R3-03, all Low.
  - ENC-1(h) is a vacuous branch from a D4 silence, not a conflict with §10.3.
  - Every round-one finding is repaired.
  - I launched no agents.
- **Realized results:** development checks on synthetic fixtures. I examined the round-three diff, four modules over TCP, 15 mutant runs and two reruns of round-one probes. I did not examine the whole suite, socket-bound tests, F-ENV at scale, timing envelopes or gate evidence.
- **Variants:** none beyond the 15 mutant runs. The round-one probes ran unchanged. There was no selection and no held-out data.
- **D1/D2 authority:** none relied on, none searched. My judgments rest on D4 0.77 and evidence 1.79.
