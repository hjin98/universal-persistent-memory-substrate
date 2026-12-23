# Slice 1a-core chunker implementation R2 · 23 December 2026

SSDP 7.2.1. D-209 binds D4 0.85 and evidence 1.89. This R2 candidate is for proposed Amendment 1, SHA-256 `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820`. It is development evidence for Claude's recheck and awaits owner ratification.

## Findings

**SERIOUS CHALLENGE · D4 · skipped-passage coverage across rebuild batches.** Amendment 1 point 1 preserves valid passages and sends skipped ones to D4 §10.5, which counts every eligible span with bytes in a chunk lacking a published vector. A disposable rebuild forced one 513-position input above the limit and continued the same span in a second batch. Chunks 1 and 2 published, but the durable skip disappeared and search returned an exact waiting count of zero. A single-batch skip and its sibling vectors passed. The remaining repair reaches `src/upms/index_jobs.py:1170` and `:1303–1312`, which accept skips only for covered revisions and replace coverage by revision, and `src/upms/search.py:819` and `:845`, which read and count it at revision granularity. These files are reserved. The input length and batch cap were injected to reach the branch. See `skip-across-batches-final.log`.

| R1 finding | R2 change and witness |
| --- | --- |
| F-CHR1-01 | A nonwhite uncovered run is a unit. `test_uncovered_marker_lines_do_not_split_a_fitting_heading` keeps bytes 0–1016 together. R1 cut at 483. The 253-token variant and the one-line heading stay whole. After a nested list, a lone marker can still stand alone under Amendment 1 when it cannot join the preceding chunk at the target. |
| F-CHR1-02 | `test_region_clips_its_list_item_start_before_descending` checks the four exact ranges. `test_two_full_neighbors_leave_no_whitespace_chunk` keeps the NEL gap with the first paragraph. Fixed cases cover trailing blanks, fence and heading source, same-range descent, a sole table child, final own text and empty-quotation list blank lines. |
| F-CHR1-03 | R1 assigned the white-only gap's path to B. R2 attaches those bytes in A. `test_whitespace_window_uses_its_own_section` checks the path. `test_expand_takes_a_whitespace_only_chunk_whole` checks the live byte range and text. |
| F-CHR1-04 | `test_bare_list_marker_does_not_split_a_fitting_paragraph` checks ends 2, 1026 and 1429. R1 cut the first paragraph at 513. |

Point 1 uses Unicode White_Space at the two ends of originals and renderings for counting, windowing and passage assembly. Points 2–4 keep the source ranges, omit blank units, preserve heading and fence source, and give unclaimed bytes to the previous chunk or the region's first. Oversized items split into direct children and own-text runs, then into contained blocks and sentences or physical lines as applicable. Fixed cases cover definitions alone, NBSP, GFM lone pipes, vertical tabs and form feeds, the Unicode 18 sentence rules and both ends of windowed units. Point 5 uses the existing header construction, with a corrected white-only path. Point 6 uses the existing query guard. CH-2 and CH-3 compare the exact prefixed inputs and check the 512-position bound including special tokens.

## Version change

| Version | Identity |
| --- | --- |
| Incumbent | `e5-1-b184f6f723b2a0f688e94119f6174cc7abecf6054f3c80c09ab836343db35e2d` |
| Earlier version 2 | `e5-2-38d898cf77d3c2eeab4eda23e340723b74a4feaa771ad8830975b4c4401a0db3` |
| Amended version 2 | `e5-2-a0be62488c093822c2114ca52b12949595b38b352bbdd660868199646c183d42` |

CH-1 starts with a published old-identity body, an eligible span in the delta and a live old-identity page token. At the new build's pre-publication hook, a newly bound plan reports both old-covered and delta spans as waiting. Its search and the old continuation open no earlier-identity vector rows. The rebuild publishes under the amended identity and the stored witness vector equals the pinned model's output for its body. §§9.3 and 9.5 bind the catalog and staged rows by embedding identity. Q2-1 returns the exact record for a 512-plus-position query and reports similarity unevaluated. Adding short semantic text evaluates similarity.

## Corpus and timings

At target 200, maximum 256 and overlap 32, version 1 matched on all 1,679 workplan files, including every byte range, citation, region and path. The pinned version 1 vector checks were byte-exact. Version 2 changed in 670 Markdown files. Restoring raw counting reproduced the earlier ranges in 659. Two changed only where a quote-marker line became its own unit, and nine showed both effects. The full file list, reason and sample old/new byte ranges are in `corpus-final.log`. The scan included 1,677 Markdown files, a checksum file and an empty marker. An unchanged range can still have a different version 2 model input when it carries outer white space. The final replay reproduced the earlier corpus log byte for byte.

R1 → R2 paired median wall seconds on the R1 report's actual generators. The native tokenizer cache was disabled. In all 42 size/version cases any slowdown was inside the larger within-side sample spread. The 12-pair sparse repeat was 0.488 → 0.373 seconds and confirmed the improvement. The largest file repeats one line, so its speedup describes this input. `timing-final.log`, `timing-sparse-repeat.log` and `timing-summary.log` retain the samples and the noise comparison.

| Input | Bytes | Version 1 | Version 2 |
| --- | ---: | ---: | ---: |
| Ordinary headings and prose | 2,160 | 0.002461 → 0.002434 | 0.001602 → 0.000536 |
| Nested quotation markers | 16,011 | 0.01932 → 0.0185 | 0.03612 → 0.03218 |
| Same-line list markers | 64,007 | 0.135 → 0.1386 | 0.2551 → 0.2289 |
| Increasing list indentation, long continuation | 551,500 | 0.4242 → 0.4371 | 0.8449 → 0.8269 |
| Long marker run | 300,002 | 0.2933 → 0.2842 | 0.5778 → 0.4077 |
| Long Unicode line | 640,000 | 1.069 → 1.146 | 2.174 → 1.723 |
| Sparse blocks before a long line | 61,000 | 0.05773 → 0.0511 | 0.4976 → 0.3827 |
| Many short headings | 96,000 | 0.1646 → 0.1552 | 0.1913 → 0.09467 |
| 5 MiB file | 5,242,880 | 7.355 → 6.893 | 18.56 → 0.613 |
| Largest declared text file | 10,485,760 | 13.46 → 13.35 | 37.54 → 1.256 |
| One-character lines | 400,000 | 0.8256 → 0.8389 | 22.84 → 0.7707 |
| x with carriage returns | 399,999 | 1.064 → 1.073 | 20.44 → 0.8027 |
| Repeated A! | 399,999 | 0.6016 → 0.5996 | 11.05 → 1.524 |
| [a lines | 399,999 | 0.8082 → 0.7999 | 10.32 → 0.5088 |

## Test and mutant evidence

Python 3.12.16 and PostgreSQL 16.15 over fixture Unix sockets. **1751 tests in 55 modules**, with **8 skips**, zero failures and zero errors. The 58 oracle tests, 46 structure tests, 20 model tests and 5 seeded environment tests all passed. The structure property exercised 1,480 generated cases. Both small and long rendered passages were checked. The fixture reported zero real-host probes. Gate B integration was rerun with the resolved fixture root after the process-relative path was refused. I ran each module at nice 19 with up to six concurrent test and benchmark runs. Exact module counts and all skip names are in `final-test-summary.log`. The skips were `test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status` (compat syscall cannot reach the guard on this host), `test_X31_d_second_kernel_uid_is_refused_before_authentication` (X31(d) second kernel UID cannot run in this host namespace), 6 Gate B cases because the relocatable E24 build and patchelf were unavailable (`test_layout_source_unproved_stop_preserves_live_residents`, `test_layout_source_uses_the_pg_child_through_clear_stop`, `test_pinned_postgres_uses_installed_loader_libraries_and_share`, `test_source_packets_admission_dump_and_no_spill`, `test_sparse_source_runs_over_a_recovered_cluster`, `test_supervisor_runs_both_postmasters_and_native_clients_in_one_attempt`).

On the final source, **93 mutants were killed** in 95 named test executions, with 70 distinct passing controls. Three pre-existing entries stopped at stale anchors (`c10b_flat_pretruncates`, `c10b_a_serves_retired_vectors`, `c10b_a_rewrite_keeps_retired_vectors`). The final outcomes and test names are in `final-mutant-summary.log`. The control runs, mutation hashes and failures are in `mutants-bound-final.log`.

The independent oracle rule was kept. I ran the supplied module and read no reference source. Final logs are named above. The comparison excludes this report, which was written after the corpus run.

## Choices and bounds

The earlier source-text identities keep their serialization. The new body rule adds a version-2 identity field. The count cache keeps at most 256 short inputs within one split. I selected it after the small-cache timing replay exposed repeated counts, then restored the existing packer signature when the oracle's mutation hook exposed its change. The GFM table cases follow the documented row and delimiter scanners. [GFM 0.29 table scanner](https://raw.githubusercontent.com/github/cmark-gfm/0.29.0.gfm.13/extensions/ext_scanners.re)

The run evaluated at least nine timed states in the R1-to-R2 lineage, including count-cache and prefix changes, two worker error-handling paths, and a raw-sizing replay used for file attribution. Some trials overlapped. I retained the candidate by exact source coverage, the amendment's clauses, independent fixture agreement and paired timings. The mutants were single-fault branches used to test the assertions.

This is realized development evidence. I examined original byte ranges, body counts, chunk locators, independent pinned-model vectors, fixture catalogs, publication and waiting coverage, query and continuation responses, mutation controls and paired timings. I did not qualify deployed data, retrieval quality, full Markdown or Unicode conformance, production performance or owner acceptance. No agents were launched. The benchmark and fixture sets were reused and no held-out evaluation was performed.

## Exact changes

| File | Removed / added | R1 SHA-256 | R2 SHA-256 |
| --- | ---: | --- | --- |
| `src/upms/chunks.py` | 67 / 56 | `bb785c24d34bc9e411a32d5167fd2852595a3e6d9b0b6b35c40b00e711617155` | `80395d9b41e1b17f58afb44294772bbd2bfe621b7372f677855001dfe53bfb04` |
| `src/upms/chunk_markdown.py` | 5 / 9 | `4d8f729a0c7f630404743b501aee44c0b804765f6afa6d267d7052e5192a5979` | `8905f7b84f99c89f9d14b09ecb0004d9cff2743e388ba05fb8969c341e197b9d` |
| `src/upms/embedding.py` | 3 / 24 | `d46437a0aa85a3a90521c1947036900f062c454374d61c144247b8cafd254d80` | `b929a8193887b49b1bbcef805d9cc156170afa360c1f43ee6cc694dc343a9605` |
| `src/upms/similarity.py` | 1 / 1 | `326fcb0175a006b09c915a901dbcea18726930f3eaf19ec5386eb90f8f24f983` | `e27316cce3c55677259dd030ee960bc068c3d525afb5f7960199e332539cbda4` |
| `src/upms/worker.py` | 2 / 9 | `20d440ca3d4ee77dded7d1ada31449bbd1eb16247a856a2783dd9956087829f9` | `29547c53601991cc3657f335192737f60698a15331d9ac1917bdcfcab3161583` |
| `tests/test_chunk_structure.py` | 13 / 126 | `25bfe93c562ae889a9cd00b1cc889cfee692932892b75a9d1664206cd63fc095` | `aff3315821919719b1b3b46d5391f78f256a170d522f98e4489403f526e13705` |
| `tests/test_increment10b.py` | 9 / 45 | `c718f0ed48f4ca787f27b10ccd433e336612f82f2359c700e48354bcd247fc2d` | `ed77fdb85dd25c9ed4348684a06dcfda809e963d52640b2d8749b50582ec9b09` |
| `tests/test_increment10b_db.py` | 1 / 125 | `be6bf4809fe38e8ea30c81a2b2d64abedc8f448f7015655ec3c9a2dbe9c43cfc` | `c6ff0341941873ef766383650785e7202722f71947145df1edaf0745bb34e66f` |
| `tests/test_increment16c8b_db.py` | 1 / 2 | `56f30b0fb7599a71bd7ce592f5eca01e513dde0263c9ee37786823e1db0c477f` | `99334e63a2233e81e1e2fd08d60f0b91c4814decc1f025e7289798b0258c5cb3` |
| `tests/test_increment16c8d_db.py` | 2 / 2 | `3d3a10d9af51151697b83d62c14873e386412d4bb56e2209557cb25d34b04317` | `ccce21facae3b7b11c771491dd06018f9430bba029381672a4570463d3e12208` |
| `tests/review_mutants.py` | 29 / 131 | `ec5f9947cd76bcc7f6511949295d8a0e74131434e46af9a2ece32e2fe0912035` | `513e6b37a08e4e639eeb56421923fecdcd85eb2b567c031aa2d737d7c43311ad` |

The report's SHA-256 is in `report-sha256.log`.
