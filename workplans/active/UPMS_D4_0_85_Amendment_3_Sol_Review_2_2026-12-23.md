# UPMS D4 0.85 Amendment 3 · Sol review 2

23 December 2026 · SSDP 7.2.1 · D4 · **NO-PASS on draft 2.** The recovery rule is substantially sound. X32 overstates what the fixture establishes, and the explanation and limits promise recovery more broadly than §9.5 permits. The search and X21 repairs below are separate from that verdict.

Draft 2 SHA-256 `3393864e60ab3b06de8209ae7f5e11567a898e485b8da9c0ea147c4c55371ed6` was checked against the first Sol review `dad35fbfb107010c665cfe12fee51879f2c1fb652d715cfa77c8b7bff103f1f7` and D-209's D4 0.85 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` and evidence 1.89 `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`, with D-210 and D-211 applied. Core 6.34 `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` §§12.3–12.4 permits discard and regeneration of derived data and requires the barrier and copy duties to continue. The R6 recheck and disposition hashes are `416803814d56ae15b924a05880d8de55e8debe8bea77ce3d8ec1c2f249bdf901` and `685ee43dec9aa211133333507faae830070451a53125acbaffee46eefadfe057`.

## Draft 2

| Prior finding | Disposition |
| --- | --- |
| F-A3-01 damaged A wrap | Closed in the rule, with a recovery limit. A failed unwrap leaves the work due. A requested rebuild of the eligible served version can replace the part while a correction is pending. Purge priority and containment still apply. The stuck-wrap condition predates the amendment. |
| F-A3-02 bytes required | Closed. E1/E2 regenerate summaries and statistics from postings. A requires all three fields. The lease, read and error wording preserves the distinction between stored damage and operational failure. A missing A wrap is sufficient to discard. An existing wrap that fails to open is a retry. |
| F-A3-03 dependent parts and restart | Closed in the rule. Retire the forward coverage dependencies in the same scope, A version and publication set, rewind the scan, and advance the queue in one transaction. Staged work is checked under the worker locks. Archive pin and restart wording is sound. X32's evidence claim is open below. |
| F-A3-04 erasure and survivors | Closed in the operative text. Eligibility and the ordinary live and copy duties still apply. The summary of the effects overstates regeneration, below. |
| F-A3-05 correction and other reads | The correction rule closes the write-side issue. A merge defers and retries, and a presence check can admit a damaged staged body. These older limits remain. Draft 2 needs to state them accurately. |

The extra words in §9.3 preserve retrieval annex R6 item 6 for ordinary replacement segments. The discard sentence provides the narrow exception. Keep that wording and the §12.7 heading. Read the added lost-part rule as the exception to the opening rewrite sentence in §12.7.

**F-A3-07 · X32 evidence · amendment text.** X32(e) calls the test a crash and says nothing changes. The fixture injects an exception before commit. It checks the body, live key and queue entry, then retries. A database process crash and a concurrent archive are outside this witness. X32(a) reads the tier's body table and accepts `purged_live` or a later state. Its E1 case checks a delta hit, its A case checks a waiting locator, and its E2 case checks a pending structural route. The later publication is the per-survivor assertion in all three. The byte flip in A can fail the body digest check before a vector is opened. In (b), the post-retry assertion is local live purge, and (c) drains the correction queue and reaches live purge for a separate deletion. Use these X32 cells:

- **(a) expected.** “The deletion reaches at least `purged_live`. The tier's live body table no longer holds the retired part or its dependent A tail, and in A their keys are retired. Before indexing, E1 finds the survivor in the delta, A lists the survivor as waiting for embedding, and E2 reports the structural route pending. The next index work publishes the survivor in each tier.”
- **(b) expected.** “On refusal the stored body is unchanged and the tier reports a failed surface. After key access returns, the rewrite succeeds, the survivor remains indexed and the deletion reaches at least `purged_live`.”
- **(c) expected.** “The damaged part is discarded, the correction queue drains, and the separate deletion reaches at least `purged_live`. The old revision’s payload is retained for historical fidelity.”
- **(d) setup and expected.** “Damage a stored A wrap once with a deletion and once with a correction in an eligible scope of the served version. The body stays and rewrite work remains due. A completed requested rebuild replaces the part, then rewrite work drains.”
- **(e) setup and expected.** “In A, inject an archive pin and then, in a separate tick, an exception after the rewrite but before commit. The pin leaves the body in place. After rollback the old body, live key and queued rewrite remain. Retry retires the part and key, reaches at least `purged_live`, and reoffers the survivor.”

Use `C-9.3-7` obligation “Summaries are never edited. Merge and ordinary deletion rewrites publish new segments from the complete surviving input. Deletion may discard a lost part under §12.7.” Use `C-12.7-1` obligation “Purge independently rewrites target-holding segments and publishes their replacements atomically, or atomically discards lost parts under §12.7.” Add X32 to both. Keep C-12.7-11's limited local claim and its separate evidence references. A real process-crash claim needs its own witness.

**F-A3-08 · Recovery wording · amendment text about inherited limits.** A failure to obtain a key does not establish that the body is sound. Dependent A parts can include healthy stored bodies. An eligible survivor can remain without coverage. For the last two sentences of the rationale, use “The worker can discard a damaged part and offer its eligible uncovered spans to later indexing when their inputs and processors are available. A failed key access leaves the body’s integrity undetermined and keeps the part for retry or repair.” For the safety paragraph, use “A wrong key returned as usable can make a sound part fail validation. Discard can also retire dependent A coverage, including healthy parts when the catalog cannot identify which prefix supplied it. Discard leaves canonical inputs untouched.” For the first two limits, use “Search reports affected work as unevaluated when it detects damage in bytes it needs. An A merge that cannot read a carried part defers and retries. Neither detection queues a rebuild. An authorized rebuild can replace affected parts when it completes coverage for the eligible served version. The staged presence checks can admit damaged bytes. A fresh rebuild that replaces those parts can recover. Containment, a retained other-version part, unavailable inputs or an incomplete rebuild can leave work due and require authorized repair.” For the schema entry, use “Schema and configured bounds are unchanged. Retired catalog rows and queue state are the durable record. The worker logs discarded identities after commit.” For the queue limit, use “The controller takes deletions before corrections. A permanently failed deletion can delay later failed deletions and corrections. A permanently failed correction rewrite can delay other correction rewrites while retirement and delivery continue where available.” Queue ordering predates the amendment. Scope-wide key refusal, damaged registry or hub rotation rows, and canonical recovery are also existing limits.

## Search and X21

- **F-SWSR6-01.** The count is a lower bound when the similarity route is unevaluated or the page shows fewer items than its candidate window, including the last page of a split window. It still counts unreadable sources on the current page. `test_whole_e1_outage_counts_all_spans_once_per_phrasing_and_scope` and `test_X24_known_match_with_unavailable_payload_retains_locator_only` now expect `lower_bound`. Directed tests exercise both conditions separately.
- **F-SWSR6-02.** An `atom_not_representable` skip also makes the count a lower bound. The directed test refuses an English source read during the exact scan of a mixed-language delta and checks that the hidden reason stays hidden while the count says `lower_bound`. `src/upms/README.md` records the limit.
- **F-SWSR6-03.** Two tests refuse the E1 key for one representation at a time in a three-span fixture. The originals-only outage leaves one evaluated span. The rendering-only outage leaves two. Each checks the skipped route and its span count.
- **F-A3-06 / R6 question 6.** The unstable bound predates Amendment 3. The X21 test uses the actual first waiting row from the continuation. For an untrimmed page, the margin is the positive difference between the packer's empty-page estimate and the fixed cost of the served page. If the packer measured the rejected page with exactly that extra row and the same hits, the margin is the positive difference between that row's whole-page incremental cost and its standalone size. This accounts for separators, tokenizer joins and page fields in the actual request. In R6’s case with 203 tokens left and a 198-token waiting row, adding five would only tie the standalone-row comparison’s strict bound. The test still checks the checkpoint, the hit, the page cap, hub reuse and continuation. A directed native replay found one case in 420 bounds across the two fixture layers. At `excerpt` bound 1,407, the packer left 196 tokens and the waiting row cost 195 alone, plus 9 tokens of page overhead. The measured check passes. The standalone-row check fails. The probe ran one test with zero skips (`a3r2-x21-margin-witness.log`).

## Regression on the final files

Python 3.12.16, PostgreSQL 16.15, Unix sockets and the pinned tokenizer and model. The module runs used `nice -n 19` and at most three concurrent test invocations. **36 modules, 1,154 tests reported, 1,153 passed, one skip, zero failures and errors.** Each module’s log is `a3r2-<module>.log`. Counts include skipped tests. `test_index_rebuild_db` includes all 13 X32 cases at SHA-256 `6764832c26c3fb6ae84f5abe0996a24bd7ed0b4c0b62b5bc1f2cf7e992eb9f21`. The X32 A cases use the served version 2 fixture.

| Module | Ran / skipped | Module | Ran / skipped |
| --- | ---: | --- | ---: |
| `test_coordination` | 20 / 0 | `test_increment16c8a_db` | 32 / 0 |
| `test_daemon` | 34 / 0 | `test_increment16c8b_db` | 88 / 0 |
| `test_deletion` | 38 / 0 | `test_increment16c8c` | 5 / 0 |
| `test_increment10b_db` | 53 / 0 | `test_increment16c8c_db` | 24 / 0 |
| `test_increment11a` | 12 / 0 | `test_increment16c8d_db` | 10 / 0 |
| `test_increment11a_db` | 90 / 0 | `test_increment16c8e_db` | 13 / 0 |
| `test_increment11b_db` | 57 / 0 | `test_increment16c8f_db` | 17 / 1 |
| `test_increment11c_db` | 40 / 0 | `test_increment16c_db` | 24 / 0 |
| `test_increment11e_db` | 17 / 0 | `test_index_e2` | 23 / 0 |
| `test_increment11e_repair2_db` | 11 / 0 | `test_index_rebuild_db` | 61 / 0 |
| `test_increment11e_repair3_db` | 4 / 0 | `test_lifecycle` | 24 / 0 |
| `test_increment11e_repair_db` | 19 / 0 | `test_mutant_launcher` | 5 / 0 |
| `test_increment16b_db` | 24 / 0 | `test_overview` | 48 / 0 |
| `test_increment16c6a_db` | 69 / 0 | `test_search_waiting_db` | 70 / 0 |
| `test_increment16c6b_db` | 18 / 0 | `test_serving_exclusion_db` | 16 / 0 |
| `test_increment16c6c` | 10 / 0 | `test_session_capture` | 39 / 0 |
| `test_increment16c6c_db` | 83 / 0 | `test_skeleton` | 38 / 0 |
| `test_increment16c7_db` | 13 / 0 | `test_upgrade_matrix_db` | 5 / 0 |

`test_X31_d_second_kernel_uid_is_refused_before_authentication` was skipped because a second kernel UID cannot run in this host namespace.

## Matched mutants

Each overlay used the final source tree (source digest `4795130bbc7dbf0c705e3d31dc9b9d5fa806ae7fba0b160a6e777427dd410107`) and the same named test as its control. Seven controls ran one test each and all passed. Seven overlays ran one test each and all failed at the named test's assertion. Zero skips and zero errors in both groups. For each label, the logs are `a3r2-<label>-control.log` and `a3r2-<label>.log`. `a3r2-anchors.log` checked all search and the two selected X21 definitions (281). `a3r2-all-anchors.log` checked the entire registry (2,092). Both found zero invalid anchors.

| Mutant | What the assertion caught |
| --- | --- |
| `swsr6_availability_without_similarity_exact` | `exact` on a one-item page whose A route was unevaluated. |
| `swsr6_availability_partial_page_exact` | `exact` on a partial page of a healthy window. |
| `swsr6_availability_unrepresentable_exact` | `exact` while the reason for an unreadable source was hidden. |
| `swsr6_original_outage_claims_whole` | Zero evaluated instead of one. |
| `swsr6_rendering_outage_omitted` | Three evaluated instead of two. |
| `c16c8c_r2_hub_reuse_before_packing` | Only the checkpoint served in both layers. |
| `c16c8c_context_hub_no_reuse` | Only the checkpoint served in both layers. |

## Evidence limits and choices

I produced and reviewed synthetic PostgreSQL and tokenizer results and prepared developer evidence for the D4 decision. The material findings are above, including the two text findings, five search mutant catches, both X21 mutant catches, and the native trim witness. I launched no agents. I read the relevant rules, the rewrite and rebuild paths, and the X32 test assertions. Prior R6 sweep counts and historical evidence came from their reports. The Amendment 3 evidence excludes live service, production KMS and copy custody, maximum-size timing, a process crash during lost-part retirement, a real archive pin or rotation during that retirement, and other-version A wrap recovery. Independent code review and owner ratification are separate.

Variants were the exported product baseline and one search product repair, with no change to the product patch after the first run. There were three successive search test fixtures. The first left a removed body absent across shared-class tests and produced three setup errors in test bodies. Restoring the body between cases exposed one hidden-reason fixture failure because the read refusal also changed page delivery. The final fixture limits that refusal to the exact scan. The X21 oracle changed once from standalone row size to a per-request margin. I chose the final fixtures to isolate the three label guards and both partial outages, and the X21 margin to match the packer's two sizing stages. Five new search overlays and two existing X21 overlays branched independently from the final candidate. The native replay varied only the bound in two sets of 210 adjacent sizes and kept every witness where standalone row cost was at most the room left after trimming. The first launch with a long fixture path ran zero tests and had two setup errors. One retry fell back to the system temporary directory after a shell redirection error. A corrected short path into workspace scratch enabled Unix sockets. Trial logs are `a3r2-search-trial.log`, `a3r2-search-focused.log`, `a3r2-search-focused-socket.log` and `a3r2-search-availability-trial.log`.

## Changed file SHA-256

The pin declarations and load sites in `ops-draft/upms-luks.sh` cover none of these files. Draft 2 and the three protected product modules keep their input hashes.

| File | Input | Final |
| --- | --- | --- |
| `src/upms/search.py` | `a0b3f15f40419fbb4a475e8505f3d4f0fc3452e21a1140f904e51866793d583a` | `d2bb1c90fd28c00e701a43ec9bb12e12d81f07026bf6bb40932f5c843ac337ec` |
| `src/upms/README.md` | `608b8563d9a47eecc4d7974d6db9389cba871d61dfa550b305ae650849663d14` | `3137c81a4f06faf2e415c5c6a6b1ce137cf89daa6738211dfdb78b80f33f20a2` |
| `tests/test_search_waiting_db.py` | `53c379908c1ce7711f707f37c550f161d86102c1b60994de4d462d1a0d78bbba` | `8f75014c61dbf8ac6fdb0f40dd9646ef25d80737f3d798fee3491e17d15a7929` |
| `tests/test_increment16c6a_db.py` | `f4eef0b163a9298bc5f3690e7207df3e4e308f1823a10d3819572a8cc93833ac` | `7b60ff0a3370af2b503e0f3f170214cb9ceb1d709ba81cbae93a93426b4197d8` |
| `tests/test_increment16c8c_db.py` | `2b37188d2fc2eab193aa4617123fe8271fb2c24a23d550e4da74114b3ef60a30` | `24e07fc837d253354c944b8472f51858c2ffebce373637126f549e0c8831dcb6` |
| `tests/review_mutants.py` | `61c4bf55293553eae0a7a511c0d358218fe7bbe7849c9deedc25cb0049d00a45` | `a9ae40cb2125bd561d4c3f55321eeab7ecb456553bb27cedfd44270cd4975378` |
