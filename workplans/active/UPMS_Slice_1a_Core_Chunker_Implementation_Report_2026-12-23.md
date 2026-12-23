# Slice 1a-core chunker implementation · 23 December 2026

**SERIOUS CHALLENGE SC-CH-01 (D4 §9.7 item 3).** The 256-token maximum, the indivisibility of a fitting heading, and assignment of whitespace between units to the preceding chunk conflict. Use `"# " + "one " * 254 + "\n\u0085\nBody.\n"` in one span. The heading occupies bytes [0, 1019) and counts 256. The next line is entirely Unicode White_Space. Appending it makes [0, 1022) count 258. The product and independent reference both return version 2 ranges [0, 1019) and [1019, 1028) in region 0. The product preserves the heading, byte coverage and maximum by putting that whitespace in the following chunk. D4 needs to state which rule yields in this case. The witness is in `heading-whitespace-conflict.log`.

SSDP 7.2.1 governed the implementation on the export identified as `8d7543a`. D4 0.85 and evidence 1.89 matched D-209. Their SHA-256 values were `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` and `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`. This report is development evidence for independent review.

## Rules and checks

| Rule | Implementation and witness |
| --- | --- |
| Blocks and hard regions | An iterative CommonMark block parser tracks container indentation, lazy continuation, fences, code, HTML, list items, link definitions and GFM tables. The source ranges retain CR, LF and CRLF. `ChunkStructure` checks contained and unclosed fences, tabs, HTML ends, complete and incomplete definitions, the 999-character label limit, escaped pipes, one-column tables and block-start precedence. |
| Heading lines, paths and expand | Complete setext source lines and ATX headings start regions. Paths retain inline source marks and discard container and heading syntax. Both embedding versions use the same section boundaries as `expand`. `test_tabs_indented_code_and_full_setext_source_in_both_versions` checks source labels and expand's section. The EXP-1 cases drive expand with stored proposals and spans, including neighbors when the section will not fit. |
| Sentences and packing | Oversize blocks descend to whole list-item runs, their nested items, sentences or code and table lines. UAX #29 uses the pinned Unicode 18 properties. Chinese terminal runs retain closing marks, ignored characters and the line end. Greedy packing keeps fitting units intact, packs toward 200, and preserves a fitting region up to 256. `test_nested_runs_and_fitting_items_stay_whole`, `test_indented_code_splits_only_between_complete_lines`, `test_tailored_sentence_run_closers_and_line_end` and the CH-1 packing cases distinguish the rules. A long multi-line count reuses exact E5 interior line counts at normalized space boundaries. The count-reuse case compares these with independent whole-slice counts. |
| Windows and postings | Both versions and the rendering fallback take the latest allowable token-start boundary, recheck the slice and calculate overlap from its final end. The UTF-8 scalar, shortened-window and X27 cases check byte offsets and overlap. CH-2's storage test checks all 83 version 1 and 118 version 2 original vectors against F-STRUCT and independent ONNX inference, with exact locators and derived headers. The old vector exceptions were removed. CH-2 also checks original and rendered postings separately from the header. |
| Stored numbers | Indexing uses `similarity.vector_inputs` and `search._missing_chunks` calls the same `split` on original text and ordered spans for the plan's embedding version. Both use its revision-local number. The partial-catalog and overlapping-window waits exercise incomplete publication, stored locators and completion to zero waiting spans. |

**Embedding identity.** Item 1 requires a new version and a versioned rebuild when an embedding constituent changes. Item 3 calls the increment 10b windows a departure from the specified calculation and says no deployed index holds them. This change implements the ratified version 1 and 2 definitions under their existing identities. A same-identity development segment produced by 10b cannot be distinguished by the §9.3 version check alone. If any such segment must survive the handoff, the owner must decide how to invalidate and rebuild it before serving it alongside corrected chunks. I found no owner-tool pin on a changed path.

## Agreement and stress evidence

I kept the reference independent. I neither opened nor printed either reference implementation. I ran the existing comparisons, read the inputs, F-STRUCT’s hand-derived expectations and reported ranges, and resolved differences from the ratified rules and the standards. The compare logs retain inputs and both byte-range results for old mismatches. All three chunking expected-failure marks were removed.

| Input | Inputs per version | Old differences v1 / v2 | Final differences v1 / v2 |
| --- | ---: | ---: | ---: |
| F-STRUCT | 62 | 6 / 27 | 0 / 0 |
| Seed 20261203, mixed and malformed Markdown | 1,200 | 265 / 402 | 0 / 0 |
| F-ENV seed 164805, first revisions | 1,000 | 0 / 0 | 0 / 0 |

Old differences included a quoted fence, multiline setext labels, Unicode window boundaries and the restart after a shortened end. A separate check matched the heading inference of 588 official CommonMark examples and all 508 exercised default Unicode sentence-break cases outside the explicit Chinese tailoring. It compared heading observations, with raw HTML examples excluded. GFM cases were tested through source ranges. [CommonMark 0.31.2 examples](https://spec.commonmark.org/0.31.2/spec.json), [CommonMark block parsing](https://spec.commonmark.org/0.31.2/#phase-1-block-structure), [GFM 0.29 tables](https://github.github.com/gfm/#tables-extension-), [Unicode 18.0 sentence-break cases](https://www.unicode.org/Public/18.0.0/ucd/auxiliary/SentenceBreakTest.txt)

The stress pass checked 1,212 version/document pairs for Unicode byte coverage, monotonically numbered chunks, the 256-token cap and overlap only when adjacent chunks could not fit together. The largest declared text file passed the product's 10 MiB capture-size check and was chunked and checked for gaps.

Wall seconds at `nice -n 19`, old → new. Short repeated cases use medians. Larger cases use one sample. Both runs use the pinned E5 tokenizer with its native cache disabled.

| Input | Bytes | Version 1 | Version 2 |
| --- | ---: | ---: | ---: |
| Ordinary headings and prose | 2,160 | 0.0025 → 0.0023 | 0.0015 → 0.0015 |
| Nested quotation markers | 16,011 | 0.018 → 0.017 | 0.023 → 0.030 |
| Same-line list markers | 64,007 | 0.075 → 0.126 | 0.168 → 0.316 |
| Increasing list indentation with long continuation | 551,500 | 14.70 → 0.41 | 2.47 → 0.76 |
| Long marker run | 300,002 | 0.41 → 0.27 | 0.62 → 0.56 |
| Long Unicode line | 640,000 | 1.10 → 1.13 | 2.77 → 2.12 |
| Sparse blocks before a long line | 61,000 | 0.045 → 0.049 | 54.50 → 0.54 |
| Largest declared text file | 10,485,760 | 14.65 → 12.68 | 53.28 → 38.53 |

The doubled-size cases and CPU times are in `timing.log` and `timing-bound.log`. The sparse and heading-heavy cases avoid the old repeated scans. All tested records retained coverage. These are local measurements of representative and adverse inputs. The native tokenizer's worst-case cost remains outside the measured envelope.

## Tests and mutants

Python 3.12.16 and PostgreSQL 16.15. 926 cases across 32 modules. 925 passed after reruns and 1 skipped. Counts treat each case once. Detailed results are in `test-summary-final.log`.

| Module | Cases | Skips |
| --- | ---: | ---: |
| `test_chunk_structure` | 15 | 0 |
| `test_coordination` | 20 | 0 |
| `test_deletion` | 38 | 0 |
| `test_increment10b_db` | 37 | 0 |
| `test_increment10b` | 18 | 0 |
| `test_increment11a_db` | 90 | 0 |
| `test_increment11a` | 12 | 0 |
| `test_increment11b_db` | 57 | 0 |
| `test_increment11c_db` | 40 | 0 |
| `test_increment11e_db` | 17 | 0 |
| `test_increment11e_repair2_db` | 11 | 0 |
| `test_increment11e_repair3_db` | 4 | 0 |
| `test_increment11e_repair_db` | 19 | 0 |
| `test_increment16c6a_db` | 69 | 0 |
| `test_increment16c6b_db` | 18 | 0 |
| `test_increment16c7_db` | 13 | 0 |
| `test_increment16c8a_db` | 32 | 0 |
| `test_increment16c8b_db` | 88 | 0 |
| `test_increment16c8b` | 5 | 0 |
| `test_increment16c8c_db` | 22 | 0 |
| `test_increment16c8d_db` | 10 | 0 |
| `test_increment16c8e_db` | 13 | 0 |
| `test_increment16c8f_db` | 17 | 1 |
| `test_increment16c_db` | 24 | 0 |
| `test_index_e2` | 23 | 0 |
| `test_index` | 42 | 0 |
| `test_mutant_launcher` | 5 | 0 |
| `test_overview` | 48 | 0 |
| `test_reference_chunker` | 8 | 0 |
| `test_search_waiting_db` | 34 | 0 |
| `test_session_capture` | 39 | 0 |
| `test_skeleton` | 38 | 0 |

- `test_T04_rebuilt_exact_tiers_only_serve_the_retained_replacement` returned `revision_conflict` at index publication and passed on a fresh fixture. The first result and retry are in `queue-00-8b-archive.log` and `bound-8b-archive-retry.log`.
- The first launcher run compared the short path used for Unix sockets with the resolved scratch path. All five launcher cases passed when rerun with the resolved scratch path. Both `test_mutant_launcher.log` and `bound-test_mutant_launcher.log` are retained.
- `test_X31_d_second_kernel_uid_is_refused_before_authentication` skipped because the host namespace cannot run a second kernel UID. The required PostgreSQL Unix-socket fixtures ran.


All 32 registered chunk mutants failed a named assertion after their unchanged controls passed. The campaign ran 33 targeted test executions against unmodified code and 33 against individually mutated copies. The registry binds the anchors and case names. The retained results include bounds, table precedence, escapes, tabs, link definitions, heading integrity, sentence tailoring, list items, the maximum, clipped sibling lookup, byte coverage, overlap and CH-2’s stored header. `mutants-bound.log` identifies the exact control and mutation for each row.

## Inspection and lineage

The findings are the agreement counts, exact storage and locator checks, the old growth on sparse long input, and SC-CH-01. I ran these checks directly. I produced and reviewed fixture ranges, vectors, serving and expand results, stress timings and mutant controls as development evidence. I examined the storage and request behavior above because these are the outputs directly changed by chunk boundaries. The envelope excludes deployed index contents, retrieval adoption, production throughput and latency, production owner operations, and exhaustive Markdown and tokenizer conformance. Independent review and owner ratification remain pending.

I evaluated at least nine functional builds in one lineage. They were 10b, the first parser and window rewrite, table and whitespace repairs, sentence and nested-item repairs, compact offsets and bounded marker scans, exact line-count reuse, cached line counts and HTML refinements, the Unicode heading-gap choice, and the final label-length and sibling-lookup repairs. A defective regex import was corrected before its control could run. Intermediate tool probes were exploratory and the retained functional count is a lower bound. I selected changes by the ratified text, pinned tokenizer counts, external grammars and resource safety. I reused development fixtures and seeds after fixes. No held-out confirmation or retrieval configuration selection took place.

## SHA-256

| File | Export | Implementation |
| --- | --- | --- |
| `src/upms/chunks.py` | `8d598c84f408ca088f3ffce6d81e6c5b3481a5efa841b4efd41505d362f3e953` | `a4b94299d4787f826fe3ebf4f9f3aaac262b09505c684564e2fa1268a5d53f68` |
| `src/upms/chunk_markdown.py` | New file | `2d597a286f5351c633c63964689d2851c4d319f1d356f0de8e1a01f189376647` |
| `tests/review_mutants.py` | `2f5ce87914643c3df7a3d5123a45f1b826cefc9b50f6cd3c3c74e8d84e85aeb7` | `2dc1a5f857eb6c68429295db96eeedcacf65ac7889803778a000b94fe2c1fcf3` |
| `tests/test_chunk_structure.py` | New file | `e5325105866cdad73446bf70f91451af7e6aab297c69b910dd29204169fd76ea` |
| `tests/test_increment10b.py` | `f5a04f870d336054ded89b413aeded34c6a09904f58a7c84586955b8defaa72c` | `c718f0ed48f4ca787f27b10ccd433e336612f82f2359c700e48354bcd247fc2d` |
| `tests/test_increment16c8b.py` | `6b71341bd7913a250cbcfe8c9cc566d1ed224a6ab67c1acb35814972b7124f65` | `826282a59e08dcc0799034e2cbd8126d28d98e5d97564a9625daa703c8640ab8` |
| `tests/test_increment16c8d_db.py` | `38d07d00481773fe373b429e8a872ff45d6b8b80a1b3d178a236eb08b7d66bdc` | `3d3a10d9af51151697b83d62c14873e386412d4bb56e2209557cb25d34b04317` |
| `tests/test_reference_chunker.py` | `f0684667c2a82fcb0d0dd9f3429da7b6223ddd214d8baf6484254fabab9ab32c` | `130f934805e6281dbde886355b268440fe3dbfa686b65398d51e2063bbfadce1` |

The new report’s own SHA-256 is in `final-hashes.log`.
