# Slice 1a-core chunker repair R1 · 23 December 2026

**SERIOUS CHALLENGE SC-CH-01 remains with the D4 owner.** D4 0.85 §9.7 item 3 caps each chunk at 256 tokens, protects a fitting heading and other fitting units, assigns intervening white space to the preceding chunk, and requires coverage of every byte. With `"# " + "one " * 254 + "\n\x85\n\n"`, the heading alone counts 256 and adding the gap costs two more. A later unit can take such a gap when it fits. In this witness the record ends, so coverage, the cap, heading integrity and the brief's ban on white-space-only chunks cannot all hold. R1 keeps the heading, cap and all bytes, and emits the trailing gap by itself. A similar conflict can occur when both neighboring units are already at the cap and the gap adds tokens on either side. The review's marker-only quotation lines remain an open coverage clause question.

SSDP 7.2.1 governed this D4 repair of the `6100052` export. D4 0.85 and evidence 1.89 match D-209 at `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` and `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`. The reviewed NO-PASS record hashes to `b0fbc3af26793572bda9a09cb1d0708a0607c5e461b1853db668197808f87a80`. This is development evidence for Claude's independent recheck.

## Repairs

Clip the outer units to their region and descend only when the visible unit exceeds the cap. Keep every source line of a heading and the indentation of lines with text. Give white space between the resulting units to the preceding piece when it fits, starting the next piece with the gap when it would overflow. Apply that rule once across blocks, nested item runs, sentences, lines and the last window of an oversized unit.

| Finding | Change and witness |
| --- | --- |
| F-CH-01 | Empty clips yield no unit. `test_no_empty_run_after_a_heading_in_a_continuing_item` covers the original empty range. `test_unclosed_list_fence_indexes_with_the_capture_span_division` uses the review's fence and real capture spans. `test_spanless_locator_retries_its_record_and_keeps_the_next` injects a spanless locator after two valid spans and checks durable `index_input` for both, rollback of that record's vectors in the attempt, and publication of the next record. |
| F-CH-02 | Blank-only runs become gaps. `test_gap_follows_previous_unit_unless_that_would_exceed_the_maximum` checks U+00A0 and U+3000 before prose and the U+0085 overflow after both a block and a sentence. The seeded property also covers the leading and trailing nested-list witnesses. |
| F-CH-03 | A region starts from its outermost blocks. `test_a_fitting_item_that_begins_with_a_heading_stays_whole` protects the whole item. |
| F-CH-04 | An item with an empty quotation has content. `test_empty_quotation_is_content_of_a_list_item` covers a heading, a fence and section lookup. |
| F-CH-05 | The fence stops taking blank lines at the next heading's source start. `test_fence_gap_stops_before_a_whitespace_setext_title_line` retains the U+00A0 line with the title. |
| F-CH-06 | The definition-only paragraph is still open when an empty list marker tries to interrupt it. The appendix detects definitions on closing, so the marker becomes paragraph text. `test_definition_only_open_paragraph_rejects_an_empty_list_interrupt` checks the resulting `- Title` heading. [CommonMark 0.31.2 block parsing](https://spec.commonmark.org/0.31.2/#phase-1-block-structure) · [List items](https://spec.commonmark.org/0.31.2/#list-items) |
| F-CH-07 | Eight named cases and register entries cover a region at exactly the cap, HTML sentences, fitting own-text runs between nested items, descent into oversized own-text runs, quote blank lines inside items, five-space markers, tabs crossing an item edge, and ten-digit markers. The eight entries run from `ch85_r1_region_max` through `ch85_r1_ten_digits`. |

The seeded version 2 property generated 1,036 cases with maxima 5–40 and 256. It checked byte coverage, increasing order and numbering, positive lengths, visible content, token counts and intact fitting units and heading lines. The same test failed on the two hash-matched R0 files in 609 subcases (148 empty chunks, 406 white-space chunks and 55 split fitting units). The R0 witnesses and property failures are in `r0-witnesses.log` and `r0-seeded-properties.log`. The final run also checked heading observations in 588 CommonMark examples outside the raw-HTML sections. [CommonMark 0.31.2 examples](https://spec.commonmark.org/0.31.2/spec.json)

## Execution

The completed runs covered **1514 tests in 50 modules**, with 7 skips, 0 expected failures, 0 failures and 0 errors. The exact module counts, outcomes and skip reasons are in `test-final-counts.log`. Runs used Python 3.12.16 and PostgreSQL 16.15, with `nice -n 19` and at most six test or benchmark processes. PostgreSQL and the daemon Unix sockets ran on short paths inside the disposable fixture. Skipped cases were `test_X31_d_second_kernel_uid_is_refused_before_authentication`, `test_layout_source_unproved_stop_preserves_live_residents`, `test_layout_source_uses_the_pg_child_through_clear_stop`, `test_pinned_postgres_uses_installed_loader_libraries_and_share`, `test_source_packets_admission_dump_and_no_spill`, `test_sparse_source_runs_over_a_recovered_cluster`, `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt`. `chunk-structure-final.log` records the 31 structure cases. The two database witnesses passed on R1 and failed on R0 (`worker-final.log`, `r0-worker-record-controls.log`). In the injected R0 case only span 1 entered retry. R1 placed both selected spans on retry and kept the good record's vector.

T04 and the simulated pilot-year case passed on final code. Six Gate B workload cases needed the optional relocatable E24 PostgreSQL build and patchelf, which were absent from the run configuration. The seventh skip was X31(d) because the host namespace could not provide a second kernel UID. Unix sockets were available. Gate B routing's initial run used the short socket path alias and failed ancestry checks. All 69 cases passed with the resolved scratch path (`verify-test_gateb_routing.log`, `final-test_gateb_routing.log`). The study isolation module also passed all 29 cases after switching to the resolved path (`launch-test_study_plant.log`, `resolved-test_study_plant.log`).

A test-fixture assertion was first tried on a region that fit within 256 tokens. Adding a third unit made it test gap ownership in an oversized region. An in-flight edit of the scratch launcher produced shell exit 2 after several Python suites printed OK and the fixture sentinel. Clean reruns of `test_increment16c8d_db` and `test_archive_ops` passed again. The complete Python results for the longer suites are in `repeat-test_increment16c8b_db.log` and `final-test_increment16c8c_db.log`.

**47 mutants killed**, covering the 32 prior chunker entries and 15 R1 entries. All 50 unchanged named control executions passed and all 50 mutated named executions failed their intended assertions. `mutants-final.log` binds the file hashes and failing cases. The old table mutant survived because its blank-suffix anchor no longer reached table runs. Its row-versus-sentence replacement failed the same whole-row assertion after its control passed (`mutants-table-rerun.log`).

## Timings

Paired R0 → R1 wall seconds with the pinned tokenizer's native cache disabled. The original and doubled-size inputs and individual CPU samples are in `timing-verified-0.log`, `timing-verified-1.log` and `timing-verified-2.log`. Both sides covered every byte in these runs.

| Input | Bytes | Version 1 | Version 2 |
| --- | ---: | ---: | ---: |
| Ordinary headings and prose | 2,160 | 0.0023 → 0.0023 | 0.0015 → 0.0015 |
| Nested quotation markers | 16,011 | 0.017 → 0.018 | 0.030 → 0.030 |
| Same-line list markers | 64,007 | 0.12 → 0.12 | 0.30 → 0.22 |
| Increasing list indentation with long continuation | 551,500 | 0.39 → 0.39 | 0.79 → 0.77 |
| Long marker run | 300,002 | 0.28 → 0.29 | 0.56 → 0.57 |
| Long Unicode line | 640,000 | 0.90 → 0.92 | 1.95 → 1.94 |
| Sparse blocks before a long line | 61,000 | 0.050 → 0.049 | 0.53 → 0.49 |
| Largest declared text file | 10,485,760 | 12.58 → 12.58 | 34.89 → 34.95 |
| One-character lines | 400,000 | 0.78 → 0.77 | 23.13 → 21.82 |
| x with carriage returns | 399,999 | 1.05 → 1.03 | 20.52 → 20.12 |
| A! repeated | 399,999 | 0.54 → 0.56 | 11.34 → 10.78 |
| [a lines | 399,999 | 0.72 → 0.73 | 10.80 → 10.21 |

The 5 MiB version 2 file was 17.51 → 17.75 seconds in the first two pairs and 17.31 → 17.48 in four additional pairs. The latter 0.16-second difference is within the observed 0.35-second baseline spread. No other slowdown exceeded the spread of its repeated samples. The timing bound is local to these inputs and this host.

## Scope and choices

I confirmed F-CH-01 through F-CH-07. The terminal U+0085 example extends the recorded D4 challenge. Within a build attempt I chose to discard the spanless record's staged vectors and use the existing retry reason for all its selected spans. Same-range list descendants share their range decision. The pinned tokenizer's exact count is reused for short repeated units. With that cache, `chunks.py` is 437 lines, four more than R0, after replacing the separate gap decisions.

I produced and reviewed source ranges, fixture vectors and retry/publication rows, timings and mutant results as development evidence for independent review. These cover the changed outputs of chunking and the worker. The envelope excludes exhaustive CommonMark/GFM and tokenizer behavior, deployed vectors, production latency, retrieval quality or adoption, and owner acceptance. Both embedding identities are retained. The owner's hand-off calls for an A rebuild per held version before serving or measuring if that instance has A segments built by earlier code.

I evaluated at least eight functional states in one lineage. R0 was followed by recursive gap assignment, flattened units, clipped region metadata with an ASCII gap check, last-window gap assignment, same-range list descent, the short-count cache, and the final iterator cleanup. I selected by D4 and CommonMark behavior, the pinned token counts, and paired runtime after seeing the results. The fixture inputs and seeds were reused. The 47 single-fault mutants were diagnostic branches and were excluded from implementation selection. There was no held-out assessment. The oracle rule was kept. I ran the existing comparisons without opening, printing or changing either reference source file. Claude's five oracle repairs are outside this candidate.

## SHA-256

| File | Export | R1 |
| --- | --- | --- |
| `src/upms/chunks.py` | `a4b94299d4787f826fe3ebf4f9f3aaac262b09505c684564e2fa1268a5d53f68` | `bb785c24d34bc9e411a32d5167fd2852595a3e6d9b0b6b35c40b00e711617155` |
| `src/upms/chunk_markdown.py` | `2d597a286f5351c633c63964689d2851c4d319f1d356f0de8e1a01f189376647` | `4d8f729a0c7f630404743b501aee44c0b804765f6afa6d267d7052e5192a5979` |
| `src/upms/worker.py` | `d37bf10d18ab8512c11c7caa4a8be8ae634be26d7a948cc880f18d75c3e756e6` | `20d440ca3d4ee77dded7d1ada31449bbd1eb16247a856a2783dd9956087829f9` |
| `tests/test_chunk_structure.py` | `e5325105866cdad73446bf70f91451af7e6aab297c69b910dd29204169fd76ea` | `25bfe93c562ae889a9cd00b1cc889cfee692932892b75a9d1664206cd63fc095` |
| `tests/test_increment10b_db.py` | `295b1518fc2c0cb8989a88ff9fc7c5fc12e1798cb46c76d5e8eda0021b784c51` | `be6bf4809fe38e8ea30c81a2b2d64abedc8f448f7015655ec3c9a2dbe9c43cfc` |
| `tests/review_mutants.py` | `2dc1a5f857eb6c68429295db96eeedcacf65ac7889803778a000b94fe2c1fcf3` | `cf0d74916357d3a23cf8183ce4fbb9badf06a77173cb5b93e78ac66b21b584d2` |

The new report's SHA-256 is in `final-hashes.log`.
