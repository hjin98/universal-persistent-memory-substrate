# Increment 16c · P22 implementation for Claude review

SSDP 7.2.1 · D4 0.85 and evidence 1.89 with Amendments 1–6 and 8 · Sol, implementer · supplied merged export, 23 pieces. The export carries no Git identity. The manifest binds the changed inputs and outputs. D4 implementation only. No migration. Independent review pending.

## Findings and checks

- **F-B12-01.** The relationship collector and hub projection stopped keeping evidence while still counting conflicts. The overlay had the same defect. Carry all distinct readable dependencies into the class and tag union, release and projection fingerprint (§11.2 A4.3 and §13.1). Bound only visible citations. Use a line's `source_continuation_token` as the same call’s `continuation_token` to walk the rest. Every step checks the selection and projection and releases the whole line. R3 checks the sole new restriction at 64 and 65, suffix replacement, the complete walk and 165 release items. D12 exercises the authenticated walk. A scan cut or a citation too big for the allowance can still prevent progress.
- **F-B12-02.** The old handler guessed the cause of SQLSTATE 57014 after rollback. Now setup and cleanup lie outside the catch. Only a statement-timeout diagnostic with the lease as the strictly shorter active limit and less than 1 ms left permits lease renewal. Unknown or localized messages propagate. Search metadata and overview map their own timeouts to budget exhaustion. Direct reads propagate other cancels, delivery unwinds the held right and the daemon may close the channel after its health check. The separate restore-gap fallback refuses on unavailable coverage. Workers propagate cancellation to connection backoff without blaming a unit. Purge retains its database retry. Tests cover setup, body, cleanup, earlier and equal timers, clock jumps, native SQL timeout, caller cancellation and snapshot reuse. No end-to-end claim about every daemon interleaving.
- **F-B12-03.** Check the current lease at each E1 term, E2 identifier, vector, segment summary, statistics body and purge rewrite, including after serialization and digest work (§9.6). Clock and call-count tests check entry into the next operation. Shared files changed only in `worker.py` (cancel disposition and checked providers for all three tiers) and `purge.py` (per-referent hash and all three seals). No edits to daemon, release, restore, committer or lifecycle.
- **Counts and page fitting.** Frozen scope and reason totals replace fabricated identities. Live routes deduplicate real identities. An intermediate implementation lost the partial status of an unusable tier on publication between pages and broke three replay controls. The repair preserves that decision and checks both pages. The 1/200 damaged-part contrast checks counts and token growth. Search removed 48 lines and added 44 for this refactor, excluding the timeout edit. One fitting loop for hub lines and context hits removed 24 lines and added 21. It keeps the indivisible checkpoint, measured tokens and index fallback. Counts use line diffs against the supplied tree.
- **Coverage.** Discover returns a null record count with unknown status for an uncounted scope. Expand reports deletion markers with null value and unit and unevaluated status, matching search. The stopped-count and expansion tests check the wire fields.

## Evidence and limits

**924 executions in the seven groups below.** 919 passed, three skipped, one expected failure and one startup failure. Totals include overlaps and the separately enabled memory control. Diagnostic repeats, superseded runs and mutant executions are outside the total. Ran named modules via `python -m tests` on two nice-19 lanes at most. Logs are retained as text. Each completed control group reported zero host probes and zero logged payloads.

- 75 focused controls passed, including the real source walk, cancellation diagnostics, lease clocks, count and expansion controls, damaged-tier pages and all three prior replay failures. Both waiting/search and 16c6a reran together on the final source, 148 passed.
- 252 cases across 16c8d, 11b, 11e, 16c8b, 16c8c and 16c8f on the development tree. 251 passed. X31(d) lacked a second kernel UID. These modules began before the final search simplification. Separate controls bind the changed boundary cases. Scale phases used fixture defaults.
- Rebuild, worker leases, deletion and 10b database tests ran 217 cases. 214 passed, one deletion case was skipped (F-B5-01), one was an expected failure (T84), and one failed. LastingWorker F-M-01 exits with startup status 3 before the first held payload. The same failure reproduced on the supplied source overlay and P22 with TCP, and on P22 with local PostgreSQL sockets. With Unix worker sockets, the fixture keeps the local-cluster ownership check even though it uses a separate fixture cluster. Exit 3 precedes staging. The captured log was temporary, so the exact refusal reason remains open. The separate 16c8f worker custody controls passed.
- Coordination and 11c database tests passed all 60. Index, E2, long-text, overview replay, overview and 10b ran 171 cases. All 170 enabled cases passed. The extra two-file 2 GiB case passed separately with `UPMS_LARGE_FULL=1`. The real two-file fixture also passed.
- Initial overlong fixture socket paths, incompatible timeout doubles, an incorrect 64-prefix fixture and the replay failures were superseded by controls. A first broad attempt stopped early. Only final controls count for the touched cases. No socket-specific skip. No full repository sweep.
- The final `python tests/review_mutants.py --check-anchors` verified 2,675 definitions after retargeting older substitutions. The 19 `p22_` single edits each ran in a separate source overlay against the named test. Fourteen gave assertion failures alone. The four cancellation translations raised the wrong exception. The count-to-one edit returned 1 for 200 and then errored in the size comparison after that assertion. No size inference follows from the secondary error. An earlier digest mutant survived because a later expiry masked the first use. The test now also demands zero seals after the digest consumes the lease. The rerun rejected all 19. The remaining definitions received only the anchor check. The first anchor pass after the final count simplification caught two stale replacements. Both now target their original faults.

Realized results produced, run and reviewed in synthetic development fixtures. The null envelope is confined to these records, scopes, timings, clocks, models, damage and selected statement diagnostics. No owner corpus, production timing, exhaustive race coverage, qualification or acceptance. All material tool findings are above or in the run dispositions. No agents. Independent review remains with Claude.

**Variants.** Two control lineages (received tree and its P22 descendant), plus 19 one-edit derivatives. Two rounds ran the same 19 labels for 38 mutant executions. Development controls included the oversized walk token, compact token and two replay repairs in sequence. These are serial revisions of P22. No model, threshold or corpus comparison. Early fixture and intermediate revisions lack a complete per-run source digest.

**Upstream tensions.** Checked D1 F-46, F-49 and F-54 for attribution, pending spans and unknown counts, and the D2 budget and answer limits via D4 R-27, R-28, R-46 and P18. D-209 resolves the pending-span reading. The stopped-count evidence and scale questions and R-28's missing no-usable-part case remain for the evidence and D4 owners. Found no new contradiction with accepted D1 or D2. The full accepted D2 text, external issues and branch-only decisions were unreachable. The brief excluded the local skill directory. I used the repository instructions and owner-bound texts directly.

## Input and output SHA-256

P18 review and the nine specification and amendment inputs checked against its manifest in the active directory. Amendment 5 applies only to evidence.

- `UPMS_Increment_16c_Boost_P18_Sol_Review_2026-12-25.md` — `30ad302b08e7b480d48a7090a4f936fb9fa47f7f91593d7e5129fa8b44c65347`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` — `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` — `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_D4_0_85_Amendment_1_2026-12-23.md` — `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820`
- `UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md` — `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c`
- `UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md` — `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826`
- `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` — `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`
- `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` — `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f`
- `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` — `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03`
- `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` — `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af`

| File | Export | P22 |
|---|---|---|
| `src/upms/README.md` | `bca8a014003fac725253a970d2b73d105eb499280bf5ca82dafd3d7c1aea52ef` | `00dfc72c5fb5e9462966182b12e8eae2b362c3fc6c06c06370c8474e578c220d` |
| `src/upms/coordination.py` | `acd40215f3651bdde4ed226ce10a3b3804ce8d0f7144fe698de075d1d677d77b` | `2ff2a77610808a4e4ec0b82975a95f64241acc907dc2ab175e430836913098ec` |
| `src/upms/discover.py` | `2b3fedd35381b2a14cb498a09071138fa773ed5dbdc3526dfabd54e43cef5a7f` | `6a07ab88a26d3d3e4b1b2f6788e1d7dbc1575a037a5960838e56b3b51c5fe506` |
| `src/upms/index.py` | `5217fda70156dad4eeff78a5f9b6e3afcab1173b089521bcb5e219d4676c1103` | `65327202a1be9224db162869db93755186ae5562874e98b1a02b461301b81e36` |
| `src/upms/lexical.py` | `8afce5d0b6457d3ce982f8f08e0e79d8d4853283af21a10f4232119f318af6fd` | `88a6f5704dcc0cac728d8bc018e92ca4426b52cc4b22c9c04a1c081e2b7a6d03` |
| `src/upms/overview.py` | `6128e7273af5f1d51da7bd2e40fca4ed5784a56f67cdf66c10ef93a1a5bff588` | `918fbfb90a21537c24f752086b0fa0f0b70b218e00b6bf93a001b36fa7fa655e` |
| `src/upms/purge.py` | `c8efd334475615ecaebf8c976a8bdca78489f15f2fb5337fa1434b99f73c1d5a` | `445592812b64012806cb946655414422f562aad12f57b3be4b1e532b35eb9b79` |
| `src/upms/reads.py` | `e3f16a70f1a33f2cc9d20df32f300ee65ab65bdea4d03d9a3485151493599013` | `147c24c7e9c4551e1da555230968401df9eea40e2037613e7cf0e5b98254e01f` |
| `src/upms/search.py` | `76ddd9bd8b036209d246299ce57f6c76f743f77752b7dd758ec4ca14fb49b445` | `2d05f45b8d35a149d8f354f6e81f18e76c820247ed5a04406af3e385f3f898c6` |
| `src/upms/similarity.py` | `af19d6c627c6686758f15d1783265e858cedb20446b22e40fe8f18db5438ea53` | `3a379f2a4406091330d7bde912f23265be1c90d85981215de981a93848bc3f42` |
| `src/upms/worker.py` | `af8f5c7e355c38fc31a5fe800453553103740d8dde5786fbea6c6f288a8cc50d` | `f3a0ba51ddad0f40cdba2a5c04a749b99f6696b8b4fa50043e14e67833e52800` |
| `tests/review_mutants.py` | `e51a9d814c9264021e63376a198257a5d3c173b321e3ed27534a30bc413b6e89` | `7c6e02df575657646a74f9ab8ebca7ae5c4555d38b10948fbd81ce1bad077371` |
| `tests/test_deletion.py` | `ea644956ab5cb9c5a869790a0306001d7f3272fc5a70ae54b3bbbeeb6d45a4a0` | `53b824bb5aa007068f129c2bf4eb75d035a49634e21a063b5f7faa677eb48570` |
| `tests/test_increment10b.py` | `ed77fdb85dd25c9ed4348684a06dcfda809e963d52640b2d8749b50582ec9b09` | `bf683e6d27486613e93d7b09a06e05aaba8872f64075e5f31821520c8ff17106` |
| `tests/test_increment11b_db.py` | `8b89a69ffe3474f79420c39a1e192dbef9d823875d9d71364d2721d1aeb039ee` | `359ec7030865d9fc5e18956d092b3daf01b069c163b7d154e4f7fae407506242` |
| `tests/test_increment16c6a_db.py` | `0f62e0089e34eb70f36cf97b7aec3b80cd79fa26acfbd65306b1cf871be8bfbb` | `76d010e13e196e76721c73d4fe61b877b20bf5f2d24af19707c5fa8a0021f466` |
| `tests/test_increment16c8b_db.py` | `0afb9d3cf4432d9011ba073bb1475a2f884dedec04bb6e64e551c7560b746dd4` | `2e71c61eca2b0ffa71d192c581cdee0fbfc502c60302492207d2889991bc3a91` |
| `tests/test_increment16c8d_db.py` | `c100a771f3bf99710af87dfa9250fde11a7bd027796adb7f65eeeea50ea4af08` | `532ae711e3badea8fb9f7c9206deef322a6b8cfcf5de5980d459536f449af8d5` |
| `tests/test_index.py` | `32f3543d9c87ed68985abedd6e5cffbf7bee40106c8e5f69fab6134df06fc2eb` | `a8d8a094cd34aae24cbf4a15ea0fbe87dc3ab33038f2f9e3018437bc397fad1e` |
| `tests/test_long_text_index_db.py` | `a9764fba51a41a952a61eb999307fb51f7677839a588d141acea22559b7c4a9f` | `c772368f0707d8cc3ff42d448e158d61ced1b61023efb91e0b40a7013111c31c` |
| `tests/test_overview.py` | `f9bae820bcaaf02c99ec32fcf6990af9d064bad158cd4ac5048ca56ee3a5f3c2` | `e644d0af3485d217073c2195f772a84386398c8aea0413acab4668ac93e15141` |
