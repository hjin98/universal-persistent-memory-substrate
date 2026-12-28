# UPMS increment 16c, piece P2: long texts in the index worker, and the last word of a search

24 December 2026. Findings F-CT2-01 and F-CT3-01. Base: commit `d0a90b4`. Governing SSDP version: none assigned, so 7.2.1.
Author: Claude (Opus 5.6). Nobody has reviewed this yet. No contract text and no schema was changed.

## 1. F-CT3-01: the last word of a search stayed in memory

**What was wrong.** The English stemmer was kept for the whole process. Its native buffer held the last word it was
given, so the last English word of a search stayed readable in process memory (Q4-6).

**What changed.** `analyzer._stemmer()` makes a new stemmer for each English run. It is freed with the run. Making one
costs about 0.9 µs. No fixed word is written over the old one, since a longer last word would survive that.

**What is checked.** The held test `test_Q4_6_no_last_word_of_a_search_stays_in_memory` is in `test_increment16c8d_db`.
A second test uses a last word of 60 parts and looks for its middle and its end, also after a shorter search.

## 2. F-CT2-01: files of 10 MiB stopped exact indexing

**What was wrong.** A batch was bounded by 256 spans, not by bytes. The analysis of one 10 MiB span was one step of 11 to
103 s here, while a key lives 60 s. The watchdog then ended the worker with 124. The next worker took the same batch, so nothing
after it was ever indexed. The old code also needed up to 5.8 GB. E2 had shorter single steps (up to 11 s) but renewed no lease
inside a span. Tier A needed up to 39 s before its first chunk without looking
at a lease.

**What changed.**

- **Batch.** A batch of E1, E2 or A holds at most 1 MiB of text (`BATCH_BYTES`). A longer span is alone in its batch. Spans are not
  divided. The order stays oldest first. An exact merge keeps the same bound, because it analyzes its spans again.
- **Steps.** Analysis gives tokens one at a time and calls the worker back every 32,768 characters. So do extraction
  and the writing of a body. The worker renews the index lease there. The old lease stays watched until the new one is
  here. The watchdog and the 60 s rule are unchanged.
- **The text itself.** D4 §9.6 and reading R-14 end each decrypted copy 60 s after the unwrap of the key that opened
  it. A new lease does not prolong an old copy. So with less than 15 s left E1 and E2 drop the text, open it again under
  a new lease, repeat the analysis and pass over the items already added. A copy that adds nothing fails the span with
  `key_deadline`. My first version kept the text across renewals. That broke the rule, and I replaced it.
- **Chinese runs.** jieba computes a whole run before its first word. `_dictionary_words` is the same computation in one
  pass that can stop. It replaces the call of `jieba.cut`. **This is the part most worth an outside look.**
- **Memory.** Positions are kept as machine numbers, and a body is written straight to JSON text.
- **Tier A.** Only the batch bound and the failure rules below changed. See point 2 of section 6.
- **Failure.** A batch that does not fit in memory is a failed one (`index_input`) and waits. When a worker goes away, the daemon
  records its batch as `worker_lost`. The attempt stays `uncertain` (D4 §9.2). The first loss costs no wait. From the
  second loss on the batch waits 1 s, then twice as long each time, up to 256 s.

## 3. Measurements

10 MiB in one span, one process at nice 19, on a host with a load of 40 to 60. Old and new ran one after the other. Times are noisy;
each pair ran once. The bodies, summaries and statistics had the same SHA-256 in old and new code in every row.

| Tier, text, language | Longest step, old → new | Processor time, old → new | Peak memory, old → new |
| --- | --- | --- | --- |
| E1 words, en | 37.2 → 0.4 s | 40 → 36 s | 1.80 → 0.74 GB |
| E1 words, und | 102.6 → 1.4 s | 141 → 92 s | 5.83 → 1.30 GB |
| E1 one letter, und | 62.2 → 0.8 s | 84 → 71 s | 5.12 → 1.11 GB |
| E1 one word of 10 MiB, en | 11.0 → 0.4 s | 11 → 12 s | 1.81 → 0.74 GB |
| E1 Chinese sentences | 58.6 → 1.4 s | 84 → 62 s | 2.86 → 1.18 GB |
| E1 one Chinese run | 57.9 → 1.4 s | 79 → 55 s | 3.00 → 1.25 GB |
| E2 words | 2.5 → 0.3 s | 2.5 → 3.3 s | 0.50 → 0.17 GB |
| E2 paths | 4.2 → 0.6 s | 13.5 → 13.6 s | 0.84 → 0.70 GB |
| E2 only `#1 ` | 11.2 → 1.0 s | 41 → 42 s | 1.66 → **2.05 GB** |

- The last row needs more memory than before. The rise is in the sealing. I did not find its cause.
- The table measures the parts without the opening of the text again. Repeating a whole analysis without adding took 5 to 32 s
  at a load of 60 to 77. It has to fit in 45 s.
- A real worker process indexed one 10 MiB file of English words and a note in two passes, 33 s, 0.77 GB peak; two such files
  and a note in three passes, 84 s, 0.77 GB.
- The largest body (words, `und`, 333 MB) went through a real worker process and was published. The pass took 232 s, with
  1.32 GB peak. With the text kept it had taken 87 s. The difference is the price of the rule, and of a noisy host.
- A file of `#1 ` only went through a real worker process as well: 71 s, 2.16 GB peak.
- A Chinese file of 10 MiB was measured in parts only. My end-to-end run of it failed, because the text was over the file limit.
- Tier A with the real tokenizer: one call over 10 MiB takes up to 10.6 s, and the first chunk comes after 9 to 39 s. No whole
  10 MiB file was embedded.
- Besides these files, 4,980 short random bodies were equal in old and new code (English, Chinese, Korean, `und`, E2).

## 4. What is checked now

`tests/test_long_text_index_db.py`:

- every long part of an analysis, an extraction and a body's writing gives control back again and again;
- bodies equal a single encoding, and tokens equal those of the independent analyzer, which uses jieba's own cut;
- the real worker over E1 and E2 texts that outlast several leases, on a clock that the test moves. No copy is used after the
  deadline of the lease that opened it, and the postings are those of one analysis. A text that cannot advance fails, and
  the next span goes on;
- the byte bound of batches and merges, the lost worker, the full memory;
- `upms-worker --once` as its own process with a memory limit. A note is exactly indexed, in agreement with the
  reference, while a 10 MiB file does not fit, while a long text ends its worker each time, and after a 10 MiB file.

The worker processes reach the real daemon handlers over socket pairs, because this sandbox refuses named sockets. Files are stored with a
fixed language tag, so these tests do not depend on the capture of large texts (piece P1).

## 5. Runs

All with PostgreSQL over TCP in the sandbox, at most two or three processes at once.

| Modules | Result |
| --- | --- |
| `test_long_text_index_db` (new, now 16 tests) | OK, 2 skipped. After the last full run one test was added; its class then passed alone. |
| `test_long_text_index_db`, two files at full size (`UPMS_LARGE_FULL=1`) | OK |
| `test_index` (43), `test_index_e2` (23), `test_index_rebuild_db` (84), `test_search_waiting_db` (70) | OK |
| `test_increment10b` (20), `10b_db` (53), `11a_db` (90), `11b_db` (57), `16b_db` (24, after the change below) | OK |
| `test_increment16c_db` (24), `16c5_db`, `16c5_round1`, `16c5_round2`, `16c6a_db` (70), `16c6b_db`, `16c6c`, `16c7`, `16c7_db` | OK |
| `test_increment16c8a` (10), `16c8b`, `16c8b_db` (85), `16c8c_db` (31), `16c8d` (8), `16c8d_db` (17) | OK |
| `test_deletion` (37), `test_lifecycle`, `test_session_capture`, `test_study_plant`, `test_study_reports`, `test_contained_restore_db`, `test_serving_exclusion_db` | OK |
| `test_increment16c8a_db` (32), `16c6c_db` (85), `16b` (38), `test_migration_contract` | only the sandbox failures listed below |

The last change to the worker clears the index lease when the sealing ends. `11a_db`, `test_index_e2`, `16c8a`, `16c_db` and
`16c8b_db` started before it and did not run again as whole modules. Everything else in the table ran on the final worker or, in the
`16c5` to `16c7` group, may have started shortly before it.

**Not run here, to be run outside.** These need Unix sockets or a writable `/tmp`:
- `test_long_text_index_db.RealWorker` (new, never run, so it may itself hold a mistake);
- `test_increment16c8a_db.RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`;
- `test_increment16c6c_db.RoundTwoMirror` (two tests);
- `test_increment16b.HostWiring` (three tests) and `EgressDevelopment.test_profile_egress_counts_denied_abi_even_when_parent_consumes_child_status`;
- `test_migration_contract.LiveSocket`, `test_daemon`, `test_restore_assembly`, `test_increment16c8f_db`, and the real-process cases
  of `test_increment16c8b_db`, X23 (worker exit) above all, since the daemon now records a lost worker.

**One existing test was changed.** `test_X25_publication_rechecks_capacity_after_staging_and_allows_retry` failed with the
new bound. Another test of its class stores a file of just over 1 MiB, so a rebuild now takes two pieces and is still
`building` after one step. The test now sets a batch bound that holds the scope. Its assertions are the same.

**Mutants.** 2,310 definitions, no invalid anchor. 27 new ones with the prefix `p2_` (2 for F-CT3-01, 25 for F-CT2-01), all killed at an assertion.
Eleven older ones had moved anchors or bear on the changed lines and ran again. Nine are killed by the tests they named; one of these,
`c9_bad_original_offsets`, ends in a decoding error, not an assertion. The other two:
- `c16c8a_r2_seal_renews_at_expiry` survived its old test, since the lease is now renewed between items too. It names a new test,
  `test_a_body_is_encrypted_under_a_lease_with_time_for_it`, and is killed there.
- `c9_exception_keeps_worker_leases` survives the test it names, in the base code as well. The new `p2_failure_keeps_its_frames` makes the same
  edit and is killed by a new S-1 test in `test_index`.

## 6. What stays open

1. **Order.** The queue stays oldest first. A note saved after several large files waits for one batch of each, unless they fail.
2. **Tier A and the 60 s of a copy: a finding, not repaired.** Tier A renews its leases between passages and goes on with the same
   decrypted text (`_embedding_inputs`, unchanged from the base). D4 §9.6 and R-14 count the 60 s from the unwrap of the key that opened the
   copy. §9.6 speaks of the search cache; §3.2 says it of all four processes. For a long text tier A seems to break that. A repair has
   to continue the chunker at a chunk, which is accepted code. I tried a renewal inside the chunker and removed it, because it would
   have extended this practice. So tier A still has the fault of F-CT2-01 on a slow machine: a first chunk after more than 60 s
   ends the worker. The batch then waits, and the batches after it go on. **This needs a decision.**
3. **Slow machines.** An analysis that does not fit in about 45 s without adding anything fails for ever, with its reason and
   a retry. The largest measured here is 32 s under heavy load.
4. **Flags.** A text of flag characters only takes quadratic time in the `regex` library (1.6 s for 80 KB). Its steps are
   divided, but 10 MiB of flags would take hours. This is not new.
5. **Tier A speed.** Each batch of A chunks the whole file again. For 10 MiB that is about 100 batches. This is not new.
6. **Rebuild.** A rebuild cannot finish while one of its spans always ends its worker. Reading and appending go on.
7. **A batch with one bad span.** If the worker dies, all spans of the batch wait together, since nobody knows which one it was.
8. **Search over a 333 MB body.** The daemon decodes the whole body. I did not measure that.

## 7. Questions of the protocol

- **Findings.** Those of sections 1, 2 and 6. No agents were launched.
- **Realized results.** The tests, mutants and measurements above, all synthetic. Not examined: a whole 10 MiB file through tier A, the real
  daemon with its socket, search time over such files, and the capture of long texts.
- **Variants.** For F-CT3-01 one repair was built; reuse against renewal of the stemmer was timed. For F-CT2-01 two designs of the renewal were built: with the text kept, and with the text opened
  again. The second was chosen because of the rule, not by speed. A change to tier A was built and removed. The rule
  "small spans first" was rejected on paper, because the sweep works by age. Extraction's loop was written twice and the first wait after a lost
  worker was set to none after reading test X23. The new tests were corrected after failing runs: text sizes of probes, fixture errors, the real clock replaced by a moved one, the
  number of passes, one text added for equal routes, and one test added for a surviving mutant. No expected result was taken from the product. There was no
  selection by measured speed and no held-out data. Count: a lower bound, about fifteen.
- **Tensions.** I relied on D-205 ("all words in one span") and D4 §§3.2, 9.2, 9.3, 9.6, 15 and reading R-14. I searched the texts in `workplans/active/` of this tree and the
  finding files of the brief. The one tension found is point 2 of section 6 (existing code against D4 §§3.2, 9.6 and R-14); it is recorded only here, by me (an AI). I could not
  search records on other branches or outside this tree.

## 8. Changed files

**F-CT3-01:** `_stemmer`, `english` and the imports in `analyzer.py`; the two tests in `test_increment16c8d_db.py`; the first `p2_` block and the anchors of
`c9_loses_stem` and `c16c8d_r2_q46_stemmer_word_cache` in `review_mutants.py`; the row `Residue` in `tests/README.md`. **F-CT2-01:** everything else. The two are also
cut as patches to apply in this order, checked to give this tree: `p2_1_F-CT3-01.patch` and `p2_2_F-CT2-01.patch` in the log folder of this piece.

| File | Finding | SHA-256 |
| --- | --- | --- |
| `src/upms/analyzer.py` | both | `3c01005cba9d89603461e0a06ecbe5541eeb116abb53d5b3e4fd3bd928b0e06c` |
| `src/upms/daemon.py` | F-CT2-01 | `c38a10f4e1184793c8cf78127c45854bf99e6d9726d5cf17267f68de721cb414` |
| `src/upms/e2.py` | F-CT2-01 | `7e8a607fc28bf04f59e3b4756453e7f30da15786a3ba91a249f50f4b51713725` |
| `src/upms/eq.py` | F-CT2-01 | `072fe19f9b3907dd0b1b40155b0d13125f63ca08a7c31ce3aa83ae4e3dc60e2f` |
| `src/upms/index_jobs.py` | F-CT2-01 | `61aef72568c7954de748ea928b63b850f51c6ef0a25531c954333eac9349c6b3` |
| `src/upms/index.py` | F-CT2-01 | `8e494528bb374cf40121da2622550e1f78f306b60015bb6acf6aeebeaf92420a` |
| `src/upms/lexical.py` | F-CT2-01 | `1176a4ecc50671a1ef1b9177c253c9b039fc468942b2df22b6e56bab475c7d72` |
| `src/upms/README.md` | F-CT2-01 | `5d2a8ae3c4764f0ab6d3355ed159b4708169d2c4daa3dfac5ed5bff5a332c206` |
| `src/upms/worker.py` | F-CT2-01 | `1eca9bdac194485e122b80fe9aa0e9b6092466aa567b3a295f8e3f22644ac460` |
| `tests/README.md` | both | `0c5bc020dc8ecea7be48ad3cd3d210563aefba1bc66c2b619383ae0d866680ac` |
| `tests/review_mutants.py` | both | `8f6d72d66ea52c0de30067e93d379c46fca5e92da8aa276975fa5f1338638c41` |
| `tests/test_increment16b_db.py` | F-CT2-01 | `83793d14152c6467a57be7ad279f5800d1d347323d851da62d6a54c65d49f319` |
| `tests/test_increment16c8d_db.py` | F-CT3-01 | `f6af374aac1340a089bb93781f024b45f30f06aa85ff4f87b66f56abf025a090` |
| `tests/test_index.py` | F-CT2-01 | `363aaeb401cbf74cc00871b2ff07f90c0c8ee3773794861bff22c224542eeb15` |
| `tests/test_long_text_index_db.py` | F-CT2-01 | `62aa757d0bdefa40e3090d364f996ca3a036b6e6a27559fe221290c0400e86b8` |
