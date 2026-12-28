# P15 · Language identification of large texts · 25 December 2026

SSDP 7.2.1 · D4 implementation for Claude review. Owner approval pending. **SERIOUS CHALLENGE, F-B6-03, D3/D4.** Barrier priority protects acknowledgement but repeated rollback can starve a large capture. No migration or contract change.

## Barrier measurements

Times are handler arrival to receipt, including admission. The first arrived at the start of span COPY. Targets were three separate existing revisions. No sender was stalled. P1 supplied no replayable seed, so I matched its 10 MiB and 182,909 rows with alternating Latin and Cyrillic sentences. A correction waited 13.79 s before repair on a separate 10 MiB random mixture (118,907 rows). Checks inside one COPY still missed 2 s. The daemon now registers a waiting barrier through the receipt. COPY yields between 1,024-row statements, rolls back everything and retries under a fresh fence. Once at most two batches remain after a yield point, the transaction can finish. This improved progress at 512 KiB, which once exhausted ten retries with unconditional rollback.

| 10 MiB, 182,909 spans | Seconds from arrival |
| --- | ---: |
| Correction | 0.145 |
| Restriction | 0.214 |
| Deletion confirmation | 0.200 |

The capture committed after three yields. With a correction due each second from COPY, **608 KiB (10,860 spans)** was the largest passing sample (2.55 s to commit, longest correction 0.545 s). At 640, 768 and 1,024 KiB and 10 MiB the writer needed the six-request stream to end. All six 10 MiB acknowledgements took 0.456 s or less. These are synthetic samples under load, not a safe byte limit. The brief and §§13.2 and 16 supply no barrier arrival envelope. Sustained arrivals can starve this writer.

**Owner question (D3/D4).** What maximum barrier rate and burst must coexist with a 10 MiB capture, and by when must that capture commit? If it cannot finish between barriers, will you authorize durable, invisible staging of spans with atomic publication, or specify a smaller admission envelope and its refusal? I retained the 10 MiB limit.

## Other findings and repairs

- **F-B6-01.** Relative time restarted during encoding and spawn. A single absolute monotonic deadline covers admission, encoding, launch, feed, collection and decoding. The Linux child arms an absolute kernel kill timer before input. A stopped parent, stopped child and delayed launch are exercised. No claim of erasure or hard real-time scheduling.
- **F-B6-02.** One due citation span per manifest and key lease. The generation and policy checks still fence publication. Three spans finish under three completed manifests despite an intervening expired key. A single span may still outlast a fresh lease. Each turn reads the payload again.
- **F-B6-04.** The v2 boundary rule, limit, threshold, pilot languages and script data enter the recorded version and restore review. The old binary-only review is refused. Two frozen boundary examples distinguish a moved cut and a removed cut. Existing offsets are retained.
- **F-B6-05.** Reserve either large turn before the manifest. Saturation creates no attempt. An admitted timeout or loss records a failed outcome beside the initial uncertain record. The same request can retry and replay one event. Overlap on the last COPY row rolls back earlier batches.

**Proposed missing sentence for the owner (§§6.2, 16, 18).** “Large captures have capture priority behind barriers and purge and ahead of indexing and embedding, subject to the reserved sweep share. A busy identifier before admission, or a lost or timed-out identifier after admission, returns transient payload_unavailable with its existing reason. Record a known failure against the attempt manifest and allow retry under the same request identity.” This uses the nearest existing transient form. Capacity accounting and the exact error mapping need owner review.

## Evidence and limits

**F-B6-06.** Isolated fixtures, nice 19. Modules passed: lang and language_worker (35), increment16c6b_db (18), capture, committer, daemon, lifecycle and the S2 capture case of increment16c6c_db (106), gateb_routing (69), increment16c8b and the two language restore classes of increment16c8b_db (11). Large capture (1 MiB default) passed across two final runs, 8 capture and arrival tests plus 6 deferred and socket tests. I also ran the full-size mixed workload above. No real-host probes reported. I did not run the unrelated remainder of the 16c8b/6c database matrices or the 10 MiB prose/JSON sweep.

Three combined runs missed the original 1 s ping bound on both 1 MiB texts (up to 5.52 s). The case passed twice on its own. The heavy rollback fixture now owns a separate cluster. All original bounds remain. Loaded status latency is unqualified. The routing fixture rejected the aliased directory and passed with a physical directory. A run across the worker protocol edit mixed builds and failed. The clean restart passed.

Anchor check: 2426 mutant definitions, 0 invalid anchors. Nine isolated single-fault controls failed intended assertions (admission, approval, barrier, decode, encoding, parent_clock, progress, saturation, spawn). I refreshed displaced P1 and historical anchors. No full campaign claim.

I produced, ran and reviewed local synthetic results and reviewed P1 timings. All material tool findings are above. No agents. Four related designs on reused fixtures: exported P1, polling within COPY, checks between statements, bounded finish. Nine additional faults. Null envelope — fixed synthetic fixtures, shared host, reused inputs, no held-out language quality, production rate, transport deadline or independent approval inference. Searched decisions, P1 review and semantic history for D1 F-46.3, the pending-span challenge, D2 same-span retrieval, I-12 and the correction race. A cut changes same-span hits and work counts. Amendment 6 preserves the race fence. No new D1/D2 conflict established. Full accepted D2, other branches and external issues were beyond the export.

## SHA-256

Checked D4 0.85, evidence 1.89 and Amendments 1–6 against the review. No self-hash.

```text
21309fa7004b6920166a12577f7381f12a765c543500552e018f65bdaeb3c2d2  UPMS_Increment_16c_Boost_P1_Sol_Review_2026-12-25.md
25dc65a363663de883d949914ef6a73e8f86ebd82dab296b6461d6ed919099a2  UPMS_Increment_16c_Boost_P1_Report_2026-12-24.md
dd01b27b4f62521304856f668f63c55d2deac5e0c1159cc29d2ad7a9ec78d013  src/upms/capture.py
56442b4e3d93137af655958de5406131eb2d799b68c8c43f987660491f17bb18  src/upms/committer.py
ecfb87a4b69423419101182123b06620fcc38317d9511326710014e75a3bd69c  src/upms/daemon.py
00a63b55419a90df9fad24a2b20202c59a34688605692be917d70602268ca85b  src/upms/deferred_language.py
c74d9d8d2d69cf617d15345e1ddcfe1ae749495a786f37ace5bee839fd23c1db  src/upms/lang.py
60031c5843b420a6c4fc19340b2a5ac79f2f47b5f4982245d8b9993f09050557  src/upms/language_worker.py
281c96d9320093f97b5fdcd854d3a41f6d656f7cb2481a4cbc4c6e6b59fc9174  tests/review_mutants.py
2e592dbbcc6380843da3c0c4b145e4515dbe2576096fc3ce4371c946429ad2f3  tests/test_increment16c6b_db.py
811a63a0e1ffc1297492282e7ddb127c97f8d94bb064cf4e578114bd475807f2  tests/test_language_worker.py
62bfb8cbb7b83862fdeef9e9573fe9cb43c361209e54526d6cde538780e042fb  tests/test_large_capture_db.py
```
