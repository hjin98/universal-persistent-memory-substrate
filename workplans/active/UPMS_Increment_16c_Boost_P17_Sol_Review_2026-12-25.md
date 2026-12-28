# P17 merged review · 25 December 2026 · SSDP 7.2.1

**Overall NO-PASS.** Q1 NO-PASS (mapping passes, latency misses). Q2 NO-PASS (lease and progress). Q3 NO-PASS (§6.2 refusals). Q4 NO-PASS (publication proposal incomplete). Q5 NO-PASS (evidence too narrow). Codex, reviewing Claude’s implementation. No agents, acceptance or integration.

## Findings in owner-impact order

**F-B10-01 · High · A second restriction can wait behind the first.** The operation lock in logged.py and commit lock around publication serialize a redaction with the next correction. The redaction’s COPY never yields. A waiting capture can yield to a barrier, but two barriers have no FIFO guarantee. Until commit the second item can still be released. P17’s own 12,000-span sample already has a 2.04 s redaction and 2.03 s neighbor. At 182,909 both took about 22 s. These are author observations. The 8,000-span test starts the second call after copying starts, checks elapsed time and rows, and never compares commit positions or exercises an old sender or worker. The 18,000-span corrections have separate timers. Require ordered admission where order matters, record commit positions, and test loaded pairs with held rights and workers (T02, X15, S-7). Count arrival, commit, clearance and reply separately.

**SERIOUS CHALLENGE · D3/D4 §§12.5, 13.2 and core §14.2.** The acknowledgement target and atomic replacement are jointly costly. Amendment 4 starts the hard shared fence clock at commit. A long queue can miss the target and still clear that fence. Neither impossibility nor a universal safe span threshold follows. Of the three, prefer option 1 for confidentiality and retention **only with owner-approved recovery and visibility rules**. Option 2 leaves removed text releasable longer, option 3 refuses otherwise valid input and leaves existing large records exposed to delay. Keep one durable transaction for the original’s restriction, replacement identity, retained bytes, offsets, ancestry and a closed pending state. A direct-read error alone lets a search join see zero or a prefix of the spans and silently omit retained evidence. Fence every read, history, retry, export and derived surface, count authorized missing coverage, and publish all generations atomically after validating complete coverage and current permissions. Resume idempotently after crash or restore, cancel on deletion, and test every cut including backup and replay (T04, T112). Prefer private pre-staging with atomic activation if feasible. Measure staging and the fence before promising 2 s. No such split ships here.

**F-B10-02 · High · A timeout can retain the owner’s text past the lease.** In deferred_language.py:195–226 a failed call skips `del texts`. Inside the exception handler the parent still holds the strings, lease and potentially the worker-call traceback with encoded input while waiting for `committer.internal(failed)`. That lock has no lease deadline (committer.py:562). Stall a single-span call until expiry, then block the failure transaction. Killing the child cannot clear the parent’s copies. Success also retains the key across the publication hook and lock. D4 §9.6 and Amendment 4 bound these lifetimes. Isolate key and plaintext handling in a deadline-supervised attempt, release references and traceback frames before any database wait, and test a stalled failure writer and revocation during detection. Static counterexample, no timed memory inspection. The underlying single-span risk predates P17.

**F-B10-03 · Medium · An exact disable retry can change its error.** At revision 2 send a switch with stale expected_revision 1 and omitted targets. BackupConfig.prepare raises revision_conflict. LoggedOperations._refuse_unlogged stores this terminal result with no log position. Change targets at revision 3 and retry verbatim. first_entry finds no entry, daemon.py:959–977 fills revision 3 targets and committer.py:681–685 sees a different digest. The owner gets idempotency_conflict instead of the recorded revision_conflict (§6.2). Bind omitted fields durably for refusals too, or digest the canonical client arguments before filling defaults. Test that sequence and a changed payload. Traced in source.

For a logged committed disable, the original precondition restores omitted defaults even after later writes. Matching explicit revisions replay too. Different effective digests conflict. Containment admits only the active disable with matching targets and both keys. Pending unresolved positions and stored unresolved entries in their contained scope stay closed. The contained test uses a mock replica and injects an unresolved position. The daemon test omits the revision on an already-disabled configuration. Neither establishes the combined restore and outage matrix.

**F-B10-04 · Medium · Deferred progress depends on a quiet interval.** _candidate always selects the oldest due eligible revision. Processing.enter refuses every ordinary dispatch during capture. A continuous stream covering every half-second poll can leave all due notes waiting indefinitely. A barrier epoch change before each publish can also repeatedly discard the same prefix. Give aged eligible work a reserved bounded turn with capture headroom and immediate barrier priority. Test sustained contention. Persistent payload loss deliberately sets infinite retry, which needs a visible failure and an explicit recovery path. No evidence of double publication under an unchanged generation. Each step rechecks policy, binding, restrictions, inactivity, tombstones, epoch and generations. The transaction advances only the completed prefix and fences rights. A crash before commit leaves uncertain work due, after commit the advanced rows leave the queue. A failed first identification backs off separately. A lone oversized span exceeds the usual byte budget.

**F-B10-05 · Evidence limits.** For sorted nonempty retained intervals the first old end strictly above the span start and first old start at or beyond its end delimit exactly the old intersections. COPY preserves row order and metadata including deferred status. Empty retention emits no rows. Empty requests, zero-width cuts, overlaps and split UTF-8 characters are rejected upstream. Adjacent cuts coalesce by omission of the empty gap. A synthetic differential checked all 64 deletion masks × 32 span partitions of six mixed-width characters, including both ends, against direct intersection (2,048 matches, fake transaction, offsets, numbering and origin only). Add an independent database oracle for confidence, notation, classes, payload and language correction races. The test for stopped answers uses a scripted child. The 300-span test sets the step to 120. Neither establishes crash recovery or fair scheduling.

## Evidence and limits

Ran nice 19, TCP fixtures, at most two concurrently. ContainedSwitch and SmallSpans passed (3), CopiedSpans and two LargeDeferred P17 tests passed (3, 300 spans in three steps). BarrierArrival setup rejected the socket path length before either redaction or correction timing test ran. No live replica, full suite, Unix process suite, production workload or fresh largest-size timing. Two isolated single-edit descendants of this export, p17_repeat_refused and p17_finished_answers_lost, failed at the intended replay and two-answer assertions. The other twelve P17 mutant claims remain unverified here. One baseline and two negative controls, three executable variants. Compared three design proposals on paper. Produced, ran and reviewed synthetic fixture outcomes and reviewed author measurements. Null envelope for scientific results, owner data, qualification and acceptance. All material tool findings above and below.

Read P17.diff, P9 and P15 Claude findings, P17 report, merged paths and tests discussed above. Checked D4 0.85 §§6.2, 8.3, 9.6, 12.5, 13.2, 14.5, 16, 18 and evidence 1.89 selectively against D-209 and ratifications 1–6 and 8. Searched prior reviews, semantic history and D1 F-46.3 for recorded tensions over waiting coverage, language fallback, deletion and release. Found the settled exact authorized counts reading and the outstanding capture starvation challenge. No new D1 or D2 contradiction found. Could not independently trace the full D2 1.18 and core 6.34 objection history in this export. Installed protocol skills excluded by the brief.

SHA-256 for review inputs, relative to the export or workplans/active. P17 report hashes match 14 of 20 files. Merged committer.py, daemon.py, both READMEs, review_mutants.py and test_archive_ops.py differ. Findings apply to the export.

```text
e3129112083ba327032cfe00e0d978dec481b30af6154d3c06ca5e284a9ceea3 P17.diff
d6835c76c7e21b36e9107199d5c3844c6a6734eb7b85e600652e44187baf84a2 UPMS_Increment_16c_Boost_P17_Report_2026-12-25.md
b1daa155e90ab886fc9356db2c898c83d2be9b263f9651038230aeaa0b8d7dea UPMS_Increment_16c_Boost_P9_Claude_Review_2026-12-25.md
b9ebc286392bf25166c5b04c8a24b9ec51ec8353b3e1dbf41343405aad100827 UPMS_Increment_16c_Boost_P15_Claude_Review_2026-12-25.md
ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820 UPMS_D4_0_85_Amendment_1_2026-12-23.md
6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md
deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8 UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md
2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md
62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826 UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md
1a54f5d80404800e7c26ffdf832357dd72aef24a2bea5b20780902bd74e7d871 UPMS_D4_0_85_Amendment_3_Code_Claude_Recheck_2026-12-23.md
790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485 UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md
530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md
949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03 UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md
56efa65fb2540eb7ca55ff15643b6c3660770bbcd6da80246745eccfb0a9c14b UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md
89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md
3ac32349656c7758a2e0452eb6efa6d36723c1b14081a72e373f39db7be945e0 src/upms/backup.py
1ce8c4c7d7d1edf63cf7fc9dc30fe90a69c89ebbdc1c74334258d5d6b191518e src/upms/capture.py
d4f92f578e0da896e49109de1d37eeb67607bc1cd5f774dc292e83e9377c4fca src/upms/committer.py
898ac6e8df262b0920a2f792331c066a8777a0f0c3327a6402abfe63dc3216f1 src/upms/daemon.py
795b1ca1abfec5e1eba500774e85756df5e90a3330947f83314a49c8d35b12ff src/upms/deferred_language.py
6ac53961a2e73f78a8aaa28970121297309d2809869f1a798e65061973eea540 src/upms/language_worker.py
6bd01418292d29d61d394481be536d4523c8b083979886fbb7ce32f3236d85b8 src/upms/lifecycle.py
0f644bcccd48bce1f52b57d6d4d737bafd0aa8dc6b610a8ecd00c1616e8a5f33 src/upms/logged.py
c8efd334475615ecaebf8c976a8bdca78489f15f2fb5337fa1434b99f73c1d5a src/upms/purge.py
309ddc910ca3aa5e5f9cf716ead253e5163d39f00cbf01f23021acbdf38f04e8 src/upms/README.md
e66401bcf1bc27b7080038b90623f8d06d48c2a9667eaf85fed6a84695fb9643 src/upms/replica.py
4739e3914262765ebcb5c4bdb81cf82b61fe0ac619bcceeeba5d220af0327d72 tests/mutants_increment16c6b.py
277151626081ca2f8fb617c4c6ae562df6648eadba0d88f78f6c6816567c971d tests/README.md
9f51b901404f511bcc8884e460a3863f9a7f17d70c7b379160994248e047f375 tests/review_mutants.py
4e2000b5e2acaab95964882c55f3eda96d6b31dac55007241e05764377e16255 tests/test_archive_ops.py
cc1613944a375f47039b6b4549300cca058342c1974bf1d8765540c144d03802 tests/test_backup.py
4a8f11ec01da264508f6493ce93865d99140f3128094e30e6566ce94500a908c tests/test_daemon.py
1fbc619902b30336d62a3e4b51bc5072167884adeac50093378778d46820b6cb tests/test_deletion.py
99b1c8d1b3758d649f19b89332c4747b9c2acd2fe5e9adfdc9b70b2bb50e34c0 tests/test_language_worker.py
7bae09ea038a451b082479b57e0fd6f6578f3706462abb88e41dc9a84c3296f5 tests/test_large_capture_db.py
```
