# Increment 16c · P13 search repairs · 25 December 2026

Implementation candidate for Claude review under SSDP 7.2.1. I verified D4 0.85 and evidence 1.89 with amendments 1–6 against seven owner records. This export supplied only an upgrade draft for 8.

## Findings and checks

1. **F-B4-01.** Unbuilt scopes lost their replay reason. The authenticated window now binds each scope’s reasons and the no-vector decision. Publishing A after page one preserved all four distinct exact hits, one per page, without inference. Rights and waiting coverage refresh.
2. **F-B4-02.** Admission time used to come back. One deadline covers setup, both counts and execution. One ordered pass counts each eligible revision once for the root and tracks narrowed membership across batches. Batches shrink and SQL timeouts refresh with remaining time. A 1.5 s database sleep was canceled during the initial count and the same snapshot returned the exact hit. A retry requires more time left than the first share. Together they can exceed 25%.
3. **F-B4-03.** Readiness overstated usable coverage. Selection checks assignment, continuation, version and backing before inference. Token counting can load just the tokenizer. A damaged neighbor keeps its reason beside a healthy match or a model failure. The waiting suite exposed a missing scope on timeout before snapshot creation. I restored its budget reason. Two failure fixtures now prove the model was called. They distinguish zero known losses on inference failure from one known missing body without inference.
4. **F-B4-04.** Reusing the scanner planted a 32-byte prefix. Fresh copy-on-write scans saw zero twice and one with a planted copy. Python warns that forking a threaded fixture may deadlock. Both model calls were required. The offered vector passed after offer and search, the query vector after search. I found no retained product copy in these scans.
5. **F-B4-05.** Removing nulls, empty events and the implied tier preserved every reason. Unbuilt and forced model failure now pass both detail levels through the last bilingual page with the checkpoint. Restoring the repetition measured 508.1875 fixed tokens for both unbuilt cases, above 500. The original whole-page bound is 1,500.

## Text decisions

**SERIOUS CHALLENGE · D4 R-28.** Its closed list omits this cause. The candidate uses the existing authenticated field. I found no admitted exact reason. I propose adding this sentence to the next revision.

> If no selected part of tier A can use a query vector, the window records that no vector was computed and the skip reasons for each scope, and each page replays those reasons without inference after rechecking access, while refreshing waiting coverage.

**SERIOUS CHALLENGE · D4 and evidence.** D1 F-54 and annex R14 item 4 ask for known sizes. T159 asks for sizes even when the cap interrupts counting. What must a stopped count show for a partly visited cell and an untouched scope? What sizes must T159 require for a pass under that stop? Both questions remain open. Observed partial sizes stay qualified as unknown. No full-size or hard real-time qualification.

## Proposed default and measurements

I propose 25% for the initial count. It was the smallest share that finished on the first attempt in every class in two fixed-order probes. On 300 synthetic events, one scope and one cell, the default caps gave these times in ms. Each completed count had to account for 300 excluded records.

| Class | Count ⅛ | Count ¼ | Count ⅜ | Execute at ¼ | Whole call at ¼ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Orientation | 26.34 stopped, then 21.87 | 48.71 | 44.17 | 24.43 | 177.79 |
| Explanation | 49.96 | 48.21 | 42.49 | 26.39 | 190.03 |
| Recall | 46.83 | 34.48 | 36.61 | 18.73 | 159.34 |

The first stop overshot by 1.34 ms. Orientation also stopped at ⅛ on 256 records. I fixed a missing fresh-page upper bound found in the 128-event pilot and excluded its timing. I excluded a raised-cap control too. The initial mixed fixture rebuilt its own catalog. The replacement pairs a phantom entry with a served part, then removes the last body.

## Runs and limits

During development I ran `python -m tests` across 29 modules. Of 926 distinct tests, 924 passed, one failed and one skipped. The waiting suite first failed three methods, then passed all 70 on rerun. I shortened an overlong fixture socket path on retry.

- Failure in `test_increment16c8c_db.QueueOrder.test_X25_no_embedding_starts_before_the_indexing_that_a_capture_held_back`. Embedding overtook held indexing, matching the T1 report F-T1-01.
- Skip in `test_increment16c8f_db.PeerUidProcesses.test_X31_d_second_kernel_uid_is_refused_before_authentication`. The namespace cannot provide a second kernel UID.

I ran the six final `p13_` edits separately in isolated copies. Each failed its target assertion, covering publication, native timeout, setup time, empty selection, scanner contamination and context size. The anchor check found 2,373 definitions and zero invalid anchors.

I produced, ran and reviewed synthetic results and read the P3 measurements. All material code and tool findings are above. No agents. The null envelope covers only these fixtures, scanner snapshots and assertions. Production, lifetime erasure, scale and held-out performance remain untested. I iterated on one repair of the merged export, compared three time shares and tested six descendants with one mutation apiece.

I searched the local P3 records and governing readings for D1 F-54 sizing and D2 §7.4 priority. SC-R10-B was settled by D-188. F-11B-R2-03 requires one cap. F-FS7-02 leaves the size question above. I found no prescribed share or extra time. Earlier originals outside the export were unreachable.

## SHA-256 of the review input and changed files

```
bdc05f02f3d59f1262a4ebcd7ef96672d79f53750553609870d9c66e27b935f1  workplans/active/UPMS_Increment_16c_Boost_P3_Sol_Review_2026-12-25.md
2b349765248f2555fd2b8b1923e5ef4899166d7bb65a42655b88c6823a69cff6  src/upms/search.py
2b3fedd35381b2a14cb498a09071138fa773ed5dbdc3526dfabd54e43cef5a7f  src/upms/discover.py
53b55943671591c099e4f16a459eec86b8c0db15c29be1923dac9aa00cb1a64a  src/upms/embedding.py
e4703dc5a1d989dcd09a3644c36779b0be2c6f877bbf6000800c02268e4e0b05  tests/test_increment16c6a_db.py
f6b123c79957cd214170cb4fa4ec1949a3003e2f792abfa667b024028636c93d  tests/test_increment11b_db.py
5e1e462eb7ca32385d67f8da6aebef3aa75eca93a912f01fa153750dad682dd7  tests/test_increment16c8d_db.py
f475959ad3ed124c6ee151bbbbbd9533f6f5e09789c08fe05549efbab8aa3606  tests/test_increment11e_repair3_db.py
18b3f16a2debf7ad70326518c577e38722c73afeccd08a9d0637e67b91ebbd8a  tests/review_mutants.py
98566a51677e740f10ae4884f7b782dc74d072db88ac81fe5baf7e3a25fe04fe  tests/test_search_waiting_db.py
```
