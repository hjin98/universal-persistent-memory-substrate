# UPMS Slice 1a-core · search waiting spans · Claude review

23 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code; the reviewer wrote none of it. Claude wrote the D4 and evidence text it is judged against, so this is outside review of the code, not of that text.

Subject: the change `scratch/change.diff` to the export of commit `5393d01`. Judged against D4 0.85 §§10.3, 10.5, 10.10, 13.1, 13.2 and evidence 1.89 (Q4-7, Q4-8, CM-8), whose hashes match the ratification of D-209.

## Verdict: NO-PASS

The counts, names, ages and the release of nearly every kind of `search` answer are right. Three things are not:

1. The embedding number can stay `unknown` for good in a scope where every vector is published (F-SWS-01).
2. The count takes the engine time that finding records needs, even with nothing waiting. At 25,000 spans the old code found the record at recall and at decision basis in 5 of 5 calls each, the new code in 0 of 5 (F-SWS-02).
3. One answer that carries a search estimate still has no release right and no check (F-SWS-03). No product code makes such an estimate yet.

F-SWS-01 and -02 block. Their smallest repairs are local to `search.py` and need no schema change.

## Ruling on the SERIOUS CHALLENGE

**It does not stand against D4 0.85.** It is a gap in the code, and nothing goes back to the D4 owner.

- **The text can be met.** The challenge says that the published catalog cannot name every later span that an unpublished chunk crosses. That is true of the catalog. But §9.7 item 5 makes each A segment store, for every vector, the chunk and the `spans[]` it crosses. With those locators the exact number follows: a span waits if some byte of it lies in no published vector's chunk. §10.5 also allows `unknown` for a number that an evaluation did not establish, so the present answer is honest, though poorer than it must be.
- **Checked.** For 11 partly published records the union of the stored locators gave the exact waiting set 11 times; the catalog alone gave it twice. It cost 5 to 6 ms a record (1 to 5 vectors read). One edge was not tried: the last-resort overlapping windows (§9.7) across a span boundary, where bytes in two chunks could look covered when only one is published.
- **How often, how long.** Two states give `unknown`:
  - *Some spans of a record done, others not.* It arises when a batch ends inside a record of several spans. In the probe it ended with the next batch. Here the answer is `unknown` more often than it must be, for the reason above.
  - *A published segment holds a continuation pointer into the record.* This state does not end. A long note in two languages (3 spans, about 400 short sections) needs two batches at the default limits. After the second, all vectors are published, nothing is left to do, and the answer still says "embedding: at least 0 spans" with the number `unknown`. Segments with a pointer are never merged, so only a rebuild can clear it, and a rebuild can leave a new one. One such record makes the whole scope's number `unknown`.
- **Never the other way.** In 600 answers over random histories no exact number was wrong.
- **Smallest repair, no schema change.** (1) Delete the continuation `EXISTS` clause (`search.py` 789–791). With it gone the note above ends at an exact 0, two random histories (520 answers) stayed right, and mixed records still gave `unknown`. (2) For mixed records, read the locators of the published vectors that touch them and count by bytes; say `unknown` only when a part or its key cannot be read or the deadline passes. Step 1 is needed to pass. Step 2 may be recorded as a limit if the coordinator prefers.

## Findings

| Id | Severity | Where | Failing case | Smallest repair |
| --- | --- | --- | --- | --- |
| F-SWS-01 | Major | `search.py` 789–791, 808–812 | A fully embedded scope whose record once ended a batch: truth 0 waiting, answer `unknown`, with no end. Every answer over that scope then hints at a loss that does not exist | Delete the clause; add the two-batch note as a test. Mutant r05 makes this deletion and no test notices |
| F-SWS-02 | Major | `search.py` 743–812, called at 1153 before the exact routes | See Timings. The query compares every span with every published part, so its cost grows faster than the store, and it runs first under the same deadline. The size is inside core §14.2's envelope of 100,000 event revisions. The report timed only waiting spans, up to 10,000, not a large indexed store | Count from the coverage that the search already computes in memory (`index.coverage`: 390 ms where the query takes 9,931 ms), or join against the expanded ranges as a set. Do not let the count use up the exact routes' time |
| F-SWS-03 | Medium, latent | `escalation.py` 141–145, called from `search.py` 1941 | A follow-up with `escalate: true` when the task's engine budget has since fallen: `consume` raises `escalation_required` with the old estimate. Probe: the estimate (7,000 ms) was made with scope A, A's `read` was withdrawn, and the answer still stated it, `size_only`, with no right. §10.5 Release names `escalation_required` | Estimate again inside the checked build, or send this refusal through the same `checked` release over the scopes of the estimate |
| F-SWS-04 | Minor | `search.py` 1997–2009 | The engine reservation fails, and `read` is withdrawn before the commit. The second build skips the refusal because `reserved_once` is already true, runs the search and delivers a page on a budget that was refused | Keep the failed reservation across builds and refuse again |
| F-SWS-05 | Minor | `search.py` 808–812 | A partly published record: `unknown`, though the stored locators establish the number (see the ruling) | Step 2 of the ruling |
| F-SWS-06 | Minor, tests | `test_search_waiting_db.py` 412–447 | `test_Q4_8c` fails now and then on unchanged code: once in 4 whole-module runs and once in 20 runs alone. It leaves 24 to 32 tokens for random identities, and the differences seen were 36 and 43 | Freeze identity sizes, as `test_Q4_8f` already does |
| F-SWS-07 | Minor, tests | the same module | Conditions of the count and the release that no test in the modules run checks: see the surviving mutants. The fixture also replaces the evaluation clock, so no test checks the product's own (a probe found it right) | Add the listed cases |

**Recorded limits, not findings against this change**

- **Orientation.** On a one-item page over one scope the structure grew from 2,300 to 2,417 tokens with nothing waiting, and from 2,440 to 2,637 with 5 spans waiting. The limit is 2,500, so from a few waiting spans orientation gives a recovery instead of a page. D4 §22 records this as an open D3 question.
- **`test_X21_hub_reuses…`** failed once in my run of its module ("811 not greater than 815"). Rerun alone it passed 20 of 20 on the changed code and failed once in 20 on the old source ("653 not greater than 659"). It is an older unsteady test of `get_context`.

## Every answer path

| Path | Record, right over all scopes, check at commit, rebuild, fence, one transaction |
| --- | --- |
| Page with items; names only; neither | Yes |
| Continuation, and its refusals inside the build | Yes |
| Recovery; `page_over_limits`; `coverage_unavailable` | Yes |
| Estimate and `escalation_required` made inside the build | Yes |
| `escalation_required` from `escalation.consume` | **No** (F-SWS-03) |
| Refused engine reservation | Yes, but a rebuild forgets the refusal (F-SWS-04) |
| Refusals on the request alone (`plan_invalid`, token and position checks before the build) | Size-only, as §10.5 allows |

Other callers of the changed code: the CLI and MCP both send and fence an answer without a body. `get_context` does not run the count. Searches with a suppressing intent are now also fenced by a suppression, which agrees with §13.2.

## Q4-7 and Q4-8

"Oracle" means the test's reference is built apart from the product query.

| Part | Test does what the evidence says | Note |
| --- | --- | --- |
| Q4-7 (a) | Yes | Sizes and the 10,289 case asserted. A tie between two records at one position is not exercised |
| Q4-7 (b) | Yes | Four classes and MCP orientation with a raised limit; the rendering counts |
| Q4-7 (c) | Yes | "10 of 26" and all names in the line |
| Q4-7 (d) | Yes | Both searches complete is asserted |
| Q4-7 (e) | Yes | Three stops and the known zero. The stop is injected, so the real slow query (F-SWS-02) is not seen |
| Q4-7 (f) | Yes | |
| Q4-8 (a) | Yes | Exact spans and bytes compared |
| Q4-8 (b) | Yes | Two builds asserted; that every name lies in B is not asserted |
| Q4-8 (c) | Yes, unsteady | F-SWS-06 |
| Q4-8 (d) | Yes | Six kinds of answer, real deletion, `release_revoked`, control `revoked` |
| Q4-8 (e) | Yes | |
| Q4-8 (f) | Yes | One name fewer is shown to fit |
| Q4-8 (g) | Yes | Withdrawal, two calls at once, and a kill after each commit |
| Q4-8 (h) | Yes, with a patched estimate | Does not reach the path of F-SWS-03 |
| CM-8 | Yes | Write, `expand` at a spent allowance, refused `search`; stall and failure |

**T159:** its assertions are unchanged; only the expected-failure mark and its comment went. It passed.

**Other changed tests.** None is skipped or doubled. Three were moved off orientation because its page no longer fits: the two-scope check in `16c6a` now runs at recall, one in `11a` raises the orientation limit to recall's, and the tap tests in `16c6a` and `16c8c` follow the recovery. No test now shows a two-scope orientation page at the real limit. The rest follow the new fields.

## What was run

PostgreSQL over TCP, `nice 19`, at most six test processes at once. Another reviewer shared the host (load 11 to 12).

| Module, unchanged code | Run | Result |
| --- | ---: | --- |
| `test_search_waiting_db` | 17 | 1 failure (`test_Q4_8c`, F-SWS-06), 1 skip. Three control copies: no failure, 1 skip each |
| `test_increment11a_db` | 90 | OK |
| `test_increment11c_db` | 40 | OK |
| `test_increment16c6a_db` | 69 | OK |
| `test_increment16c8a_db` | 32 | 1 error, 4 skips. The error is `test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`: my sandbox blocks its Unix socket |
| `test_increment16c8c_db` | 22 | 1 failure (`test_X21_hub_reuses…`, older unsteady test, see above) |
| `test_skeleton` (CM-8) | 38 | OK, 1 skip |
| `test_release`, `test_coordination` | 13, 20 | OK |
| `test_increment11b_db`, `11e_db`, `11e_repair_db` | 57, 17, 19 | OK |

**Not run for the socket reason:** `test_F085_05_partial_estimate_is_recorded_as_exposure` (skipped) and the `S6` test above. Codex's logs show both passing; that is its evidence, not mine.

**Own checks of the counts.** Random histories (capture, index, embed, merge, rebuild, correct, redact, delete, suppress, embargo, render) in configurations 1 and 2, compared with a reference built from decrypted locators and chunks cut again. On the code as delivered: 3 histories, each in both configurations, 600 answers, no wrong number, 8 `unknown`, 6 of them with nothing waiting. With step 1 of the ruling: 2 histories, 520 answers, no wrong number, 9 `unknown`, 3 of them with nothing waiting (mixed records). Also right: analysed again after indexing, a published rendering, renderings not windowed, another embedding version, an empty population.

## Mutants

**Own.** 23 single edits, each in its own copy, against `test_search_waiting_db` (17 tests). Five control copies without an edit passed (3 of that module, 1 of each wider set). Survivors were also run against wider sets: W1 = `11a` class `Search`, `11c`, `16c6a` (118 tests); W2 = the four `11e` modules (51); W3 = W1 with `16c8a` (150), where the socket test errors in every run and is not counted. A failure of `test_Q4_8c` alone is not counted as a rejection, since that test fails on unchanged code too.

| Mutant | Result | Meaning |
| --- | --- | --- |
| r04 a mixed record counted from the catalog | rejected, by the partial-record test | intended |
| r06 tie order reversed | rejected by a crash, so not counted | the edit was a bad one; r06b replaces it |
| r06b span order of names reversed | rejected, 11 tests | intended |
| r07 overall age is the youngest | rejected, 9 tests | intended |
| r08 withdrawn read not checked at commit | rejected: Q4-8 (b), (c), (g), (h) | intended |
| r16 unknown scope with an exact total | rejected: Q4-7 (e), Q4-8 (d) | intended |
| r20 reason only in the entry | rejected: Q4-7 (f) | intended |
| r17 `coverage_unavailable` not recorded | survived here; rejected in W1 | covered elsewhere |
| r05 continuation clause deleted | **survived** | F-SWS-01: this is the repair |
| r01 analysis generation ignored | **survived**, W1 too | a span analysed again is not tested |
| r02 `windowed_renderings` ignored | **survived**, W3 too | an old A segment that skipped renderings is not tested |
| r03 excluded-from-embedding list ignored | **survived**, W3 too | R-46 names this case |
| r22 filtered neighbour spans ignored | **survived**, W3 too | a filter that splits a partly published record is not tested |
| r14 product clock a day off | **survived**, W3 too | the fixture replaces the clock |
| r15 later commits counted on a later page | **survived**, W1 too | no test commits a waiting span between pages |
| r12 proposal spans not in the record; r13 further matched spans not in the record | **survived**, W1 too | Q4-8 (a) has one matching span and no proposal |
| r10 barrier before the commit refuses instead of rebuilding | **survived**, W1 too | my own probe rejects it; Q4-8 has barriers only after the commit |
| r09 changed epoch accepted at commit | **survived**, W1 and my probe too | the fenced state and `checked` catch it first; the guard is a second one |
| r11 suppressing search not fenced by a suppression | **survived**, W1 too | not tested |
| r18 `search_projection_changed` inside the build unrecorded | **survived**, W1 too | Q4-8 (e) checks the refusal, not its record |
| r19 one approval reused for two estimates | **survived**, W2 too (only `test_Q4_8c` failed) | not tested |
| r21 structure limit stated for one scope | **survived**, W3 too (only `test_Q4_8c` failed) | that test sets the per-scope part to 0 |

The code is right in all the surviving cases that a probe reached: r01, r02, r10 and r14. The others were read, not run.

**The author's.** 11 of the 37 D-209 mutants were sampled, each with its named test: `7a_count_only_named`, `7b_original_vectors_only`, `7d_include_unreadable`, `7e_unknown_age_or_names`, `7e_later_stop_erases_counts`, `8a_names_without_items_size_only`, `8d_omit_unknown_scope_from_right`, `8e_count_after_cursor_only`, `8f_shorten_names_to_fit`, `8g_allowance_check_in_second_transaction`, `8h_estimate_unchecked`. All 11 were rejected by the named test. Every mutant that Q4-7 and Q4-8 name has an entry.

## Timings

Count query alone, nothing waiting but one span; events of one span; segments of 256 spans, the largest that merging makes. Median of 3, in ms.

| Spans | Eligibility | Count query | Old `coverage()`, both tiers |
| ---: | ---: | ---: | ---: |
| 1,002 | 36 | 66 | 3 |
| 5,002 | 125 | 216 | 17 |
| 10,002 | 265 | 387 | 29 |
| 20,002 | 477 | 996 | 93 |
| 40,002 | 1,020 | 3,324 | 198 |
| 80,002 | 1,908 | 9,931 | 390 |

Whole search by direct entry at the real engine caps, one matching record: calls of 5 that found it, old → new.

| Spans | Orientation (0.2 s) | Recall (1 s) | Decision basis (2 s) |
| ---: | ---: | ---: | ---: |
| 1,000 | 5 → 5 | 5 → 5 | 5 → 5 |
| 3,000 | 5 → 4 | 5 → 5 | 5 → 5 |
| 8,000 | 2 → 0 | 5 → 5 | 5 → 5 |
| 15,000 | 0 → 0 | 5 → 2 | 5 → 5 |
| 25,000 | 0 → 0 | 5 → 0 | 5 → 0 |

The large stores were made by cloning catalog rows. The cloned segments have no bodies, so the exact routes had less to read than in a real store, for old and new alike. The host was shared; read the figures as sizes, not as a qualification.

## §9.7 fences

Confirmed: `_structure` gives one ordinary region for a fenced block inside a `>` quotation, where §9.7 asks for a separate fenced region. It is older and outside this change.

## Answers to the four questions

**(a) Material findings.** F-SWS-01, -02 and -03 above. No agents were launched, and no tool reported anything else material.

**(b) Results or gate evidence.** Null envelope: this review produced, ran and reviewed no realized scientific results and prepared no gate evidence. Examined: the change, its tests, its report and synthetic stores. Not examined, and material: see the next section.

**(c) Variants.** Yes. Of the code: the change as delivered; the old source, for comparison; and one trial repair (step 1 of the ruling), made after the first probe showed the permanent `unknown`. The trial was chosen as the smallest edit that removes that state, not by comparing results of several repairs. Two ways of counting mixed records were compared (catalog, stored locators) against one reference. Probes were corrected after harness errors; one random history was dropped for that reason (seed 1) and is not counted. The mutants are single edits, listed above. Lineage: export of `5393d01` → delivered change → trial repair, in scratch copies only.

**(d) Accepted D1/D2 authority.** The ruling and F-SWS-01 rest on D1 1.22 F-46 item 3 in the reading that D-209 accepted, and F-SWS-02 on D2 1.18's cost terms and core 6.34 §14.2. Searched for recorded tensions: D1 1.22 at F-45, F-46 and F-49; the proposed reading r2 and its section "What speaks against it"; the owner's direction on SC-16C8C-01; the ratification record; D4 R-46; D2 1.18 and core 6.34 by keyword; and `history/SEMANTIC_EVOLUTION.md`. Found: the reading's own counter-arguments (settled by D-209) and the orientation limit (open at D3). None bears on the ruling. Not reached: the Git history, records outside this tree, and most of the review records that led to D-209, which were not read in full.

## What was not examined

- A real store of large size with real bodies, cold caches, or many scopes; trained estimates (the product has none yet).
- The two socket tests above, and the modules not listed under "What was run".
- `tests/review_mutants.py` beyond its D-209 entries; the report's 49-module total was not repeated.
- The last-resort overlapping windows for counting by locators.
- Restore, archive and upgrade paths, which the change does not touch.

## Files reviewed (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/cli.py` | `4c5ef4d5355190886a82a4ff4888dc0414ec5856ae9fad854dd359385dc4b1bd` |
| `src/upms/delivery.py` | `80648e8942d97792ae1ba4c8c3f107babf732ad006216bdf6b3e8c2edeaf8975` |
| `src/upms/escalation.py` | `924e30ed2bf97d69caeb186de417c858315f69722951e96409a34b3efc7cacf4` |
| `src/upms/release.py` | `51f677924db455f91b697f0d87553f212817da97c8376fc1b6471c830e53edfe` |
| `src/upms/search.py` | `9c5d1de89e46206fd3d1b87ef78d4767cc7312308f8731c11fc2ef3cf0bad9dd` |
| `tests/review_mutants.py` | `6b78fabea6468c06cd50071c9002ecba7c555fed46c8fd912cfd3b45c5aa09f5` |
| `tests/test_increment11a_db.py` | `f37a168e7eef6d338097f0bbd3e3858b67976442dff4763778c47f06fa4fb248` |
| `tests/test_increment11c_db.py` | `e72ea9b7f675a42f09b51d707cd60ca2a93041c3af6ea567fa6397d8572e7dc7` |
| `tests/test_increment16c6a_db.py` | `f4eef0b163a9298bc5f3690e7207df3e4e308f1823a10d3819572a8cc93833ac` |
| `tests/test_increment16c8a_db.py` | `effdf497bb7d0a23f4a250b08ce9429c18f79528199eec08cdab8d3b88d324b7` |
| `tests/test_increment16c8c_db.py` | `736a77f183e2d936c203d11fecccce3bdaeb586b9be4c27215aaf6b62060c66e` |
| `tests/test_skeleton.py` | `05872cdb2e72b186cd712ad8c744565399e5934c7dba9e057e5c2827456a2ad8` |
| `tests/test_search_waiting_db.py` | `af76c9c81b214012364c1f29008a3e82b29668b4f1bb1ce1381060c1ea8d45bc` |
| `scratch/change.diff` | `d32f2e06d0263d76c4bee74d2b32cce0e930acd5af116aeb976568db11a11601` |
| `workplans/active/UPMS_Slice_1a_Core_Search_Waiting_Spans_Implementation_Report_2026-12-22.md` | `1248b20dae2e4a6bd3f97bff1e63a10437408eb891963a9b3e04555b4274fa76` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

Left in `scratch/`: the probe tests (`x/tests/test_rev_*.py`), the mutant script `mut.py` and the logs in `rev-logs/`. The reviewed source and tests were not changed.
