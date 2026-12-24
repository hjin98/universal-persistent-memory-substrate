# UPMS · Full test suite at `f4f4870` · Record

23 December 2026 · SSDP 7.2.1 · Run and recorded by Claude (AI, Opus 5.6). Evidence only; it binds and accepts nothing.

## 1. Subject and result

An export of commit `f4f48708414a3d2d0b15a34b72310d78a046738a` of `upms-increment-16c-merged`: the version 2 chunker, the search for waiting spans, the handling of damaged index parts, and Gate B R13 part B, rounds 1 to 7. After the run every file of the export still matched the commit. PostgreSQL 16.15 ran outside the sandbox on Unix sockets, with the relocatable build for the B-3 cases. Six streams, temporary files on disk, from 20:18 to 21:40. Free space was about 326 GB at the start.

| Parts | Tests | Result |
|---|---:|---|
| 244 | 3,114 | 243 parts passed; 1 part failed with one failure; 1 test skipped; no expected failures |

Every part reported zero real-host probes. No part was run twice at this commit to get a pass.

## 2. The failure

`test_R3_01_default_context_checkpoint_and_bilingual_hits_to_last_page` in `test_increment11e_repair3_db` counted 501 reference tokens in the fixed structure of a context page. The test allows 500.

- **Cause.** The page holds three opaque tokens of random text. In 56 measurements they took 228 to 248 reference tokens together. The rest of the structure took exactly 250 in this code and exactly 246 at `28c078c`. The four added tokens are the field `parts`, which says how many index parts were not read, here unknown.
- **Judgment.** The product keeps its contract: a page of at most 1,500 reference tokens, which the same test checks on every page. The limit of 500 is the test's own. It failed by chance, and the four tokens made that more likely.
- **Repair.** A first form (`57f9b61`) counted the opaque tokens at a fixed 240. Codex's review was a NO-PASS: a page whose real size was 514 passed. The second form counts the whole page again, with seeded stand-ins of the same format and length for the opaque tokens, and takes the mean of 16 sets. It gives 490.2 for this code and 486.2 for `28c078c` on every run. Growth of up to nine tokens still fits under the limit. Codex's second review closed both findings and was a NO-PASS for one new point, F-TF-03: the test's own over-limit case depended on the live page. That case is now a separate fixed one, in the reviewer's words. The integrator checked this last step; Codex has not seen it. All five tests of the module pass, and a page grown by two sentences fails. Claude wrote every form.

No file under `src`, `tools` or `ops-draft` differs between `f4f4870` and the commit that holds this record.

## 3. Skipped, and no longer expected to fail

- `test_X31_d_second_kernel_uid_is_refused_before_authentication` in `test_increment16c8f_db` was skipped: a second kernel user cannot run on this host.
- The four expected failures of the last record (`28c078c`) are gone. The chunker cases and T159 now pass as ordinary tests.

## 4. Limits

- One run. Other work used the machine at the same time.
- It covers fixtures only: no real quota, encrypted device, installed host, crash of the machine or production key service. T15 is not run.
- It says nothing about retrieval quality or speed on real data.

**Null envelope.** I examined the result line of all 244 parts, the log of the failed part and the skip. I did not read the logs of the parts that passed. **Material finding:** the test of section 2; none in the product. **Variants:** the suite ran on one version of the code. For the failure I measured two versions 14 times each, and tried three forms of the repair on both and on deliberately larger pages.

## 5. Logs

| Log | SHA-256 |
|---|---|
| Stream 0 | `83c6ac4b73258cc549729cc89a4d2882311a695b9e4a05bc8aba026ad2ef6271` |
| Stream 1 | `46ad2abbb9bf8cf84a476553a7b966af8230170e22d42d28860d028e922a8dee` |
| Stream 2 | `6e6ab0bda7f108e48221572d8e7086579e574ab8e1feae71d35778ffc69a90d0` |
| Stream 3 | `10081282eb27366c1d7d1c2ff5684324243f2464b957138e394377c469942927` |
| Stream 4 | `3db1b61f8eb9fe24a0c7a735b2d44ff8b2ca6752f2c60a206def52ef48275856` |
| Stream 5 | `38e10e5d0738e5b45bb3c7b2473c4c8e55fe5b6689b865787b58c39d11084841` |
| The failed part | `a9e01ba3657a0ec72604911a5d133438e777efd42f07c9d8648bf2f100196830` |
