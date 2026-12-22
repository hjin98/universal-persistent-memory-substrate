# UPMS Gate B · Full test suite at `28c078c` · Record

22 December 2026 · SSDP 7.2.1 · Run and recorded by Claude (Opus 5.6). Evidence only; it binds and accepts nothing.

## 1. Subject and result

An export of commit `28c078c4c131a3f95023d07faadee80ea33a0539`: rounds A1 and A2 of R13 with their repairs, layout round L2 with R1, and the stop-signal and tracer repair. After the runs, every file of the export still matched the commit. PostgreSQL ran outside the sandbox on Unix sockets, with the relocatable build for the B-3 cases.

**Every one of the 229 parts has passed at this commit with its files on a real disk, but not all in one run.**

| Run | Parts | Tests in the passed parts | Result |
|---|---:|---:|---|
| Full suite, temporary files on disk | 229 | 1,837 | 102 passed, 127 failed |
| Rerun of the 127, temporary files in memory | 127 | 949 | All passed |
| Second rerun of the 127, temporary files on disk | 127 | 949 | All passed |
| **Together, each part counted once** | **229** | **2,786** | **1 skipped, 4 expected failures** |

Every part reported zero real-host probes.

The Claude check of `28c078c` asked for two results. This record gives both: the full suite, and `test_A10_T7_adoption_and_readiness_are_separate` with its Unix socket. That test is in `test_gateb_scope_a2` (31 tests, none skipped), which passed in the first run.

## 2. Why 127 parts failed

The product refuses to write when free space falls to its reserve: 20 % of the allocation, which is 13.74 GB for the default 64 GiB. The tests use that default. Free space was 13.57 GB just after the suite ended, and it was not logged while the suite ran.

- 115 of the 127 logs contain `disk_reserve`.
- The other 12 do not name it. Most of their errors are a reply without a `result`. The cause is inferred from the reruns, not shown in those logs.

Both reruns used the same export, runner and settings, with eight streams instead of four. The reserve rule was not changed.
- **First rerun:** the disk was still nearly full, so temporary files were on a memory file system with 33.6 GB free.
- **Second rerun:** space had been freed. Temporary files were on the disk, as in the first run. Free space was logged every 20 seconds and never fell below 104.7 GB.

**All Gate B modules (`test_gateb_*`) passed in the first run, on disk.** So did `test_increment16b`, which holds the stop-signal unit tests. The process test of the stop signal, in `test_increment16c8a_db`, passed in the first run too: its class is not among the parts that failed.

## 3. Skipped and expected to fail

| Test | State |
|---|---|
| One case in `test_increment16c8f_db` | Skipped. The log does not give the reason. |
| `test_CH_1_seeded_environment_agrees_with_the_reference`, and two cases in `test_reference_chunker` | Expected failures: the reference chunker of D4 §9.7 is not built |
| `test_T159_a_search_within_the_permitted_indexing_delta_is_answerable` | Expected failure: the open question SC-16C8C-01 |

## 4. Findings and limits

- **No new finding in the product or the tests.** The tokenizer memory check (F-FS-03) and the start-up tracer test (F-FS-01, F-FS-02) passed once each. One pass does not explain F-FS-03, which stays open.
- **The first run did not check or log free space.** The script of the second rerun does both. The runner itself should do so.
- The machine was under other load. The suite does not cover a real device, an installed host, or R13 part B.
- **Variants:** none. The code was the same in every run. The parts to rerun were exactly those that failed, and no part failed in either rerun.

## 5. Logs

| Log | SHA-256 |
|---|---|
| Full suite, stream 0 | `fd0e3db7ebe5fc33e6294290de410c0e49ae5fe34cf48f9d209bd0bd2535f732` |
| Full suite, stream 1 | `c439d2297b4bce3efc548b4fd267709f1ac864eccf3a3b5390e99909c98b121a` |
| Full suite, stream 2 | `82a3b7e8217756b08b8155265a47650fbfbad9d231c3fc84dcb341f1465a7b1f` |
| Full suite, stream 3 | `89e5bb8f0da385d7ee4999c721496934dc96236131ecb5398fd3c22ae1dc9cd4` |
| Rerun in memory, 118 parts, stream 0 | `0c60fbccf9958fa9f58301bc251e02f1c851af5bf29023c935d42a828688e4e9` |
| Rerun in memory, 118 parts, stream 1 | `3d2a28280758eec3e1920beabf6d1640f683ebde47b644c495c1e620e9ace473` |
| Rerun in memory, 118 parts, stream 2 | `c8917c0c50e7cfca94e68702a74cf8851107d3dd3c33ede5d518a6786f961dbb` |
| Rerun in memory, 118 parts, stream 3 | `e9391472598cc81aa2fdb5bbee15282e9d12360e512228d3f55eb7004243b518` |
| Rerun in memory, 118 parts, stream 4 | `cb0a808ed4cb0a182f14f09ef302e91bf1b02fec4337a69b24dbd7e644283ee7` |
| Rerun in memory, 118 parts, stream 5 | `71dd220ddfaf9bd1631df644dbcd58a89c9e3197fab333105bcd71e3c24e53db` |
| Rerun in memory, 9 parts, stream 0 | `224205c27fc02c1c82a95accb120fb8425b53311a490244d8898bbb50cd3fda0` |
| Rerun in memory, 9 parts, stream 1 | `199056290901315e46460b4eb394a638336fb42137b968b7173062d675f9d4a4` |
| Rerun on disk, stream 0 | `e0eaf76c875e1f33d62c4299902b5ad260b421317ee985aedd22957d811ea937` |
| Rerun on disk, stream 1 | `170f93a68489ba0784f7a17cd6cd3ab616d148d183c060a3800d707b0b8d0114` |
| Rerun on disk, stream 2 | `6f51781cf2665fd2a445697168bfa543f661e622cd56e05a1da73b39219c3367` |
| Rerun on disk, stream 3 | `75fe22a629fc1f298bf7b33493e5c4975b48d09ca89d721b8c996874db90ebe6` |
| Rerun on disk, stream 4 | `68519d6eb3ed078a9b09455ed55f331c77285f8686878cb1ab12e292c2456131` |
| Rerun on disk, stream 5 | `c3985d345ea2112a5db6f28924a7aa1aaec428897ba9fb0fd90a43bf2114b948` |
| Rerun on disk, stream 6 | `b2058afd4c6f2ea4ed2f6cc2637857844ddb5825a926df8828198ef6f5d63735` |
| Rerun on disk, stream 7 | `6be3fce86fd6dd2c47c9202b44ecc65bdc0b954c178f2533941863278b102e32` |
| Rerun on disk, free space | `d5c34a330a901801edae6f6b1910e0d9337e8ad40d07b4718269c9d2127e6858` |
