# P18 review · NO-PASS

SSDP 7.2.1 · D4 · GPT-6.2 Sol reviewing Claude's work · merged B12 export

## Material findings

**F-B12-01 · High · A served conflict count loses its sources' restrictions.** Using the R3 projection helper I gave just the last conflict dependency class X and tag `peer-tag`. At 64 sources the page reports R+X and the tag and includes that revision in its release items. At 65 it reports R alone, empty tags, 64 omitted conflicts, and leaves that revision out of the release. The conflict still affects the answer. `coordination.py:888–913` bounds dependencies while continuing to count peers. `overview.py:226–235,124–142,989–994` bounds them again, then derives the union and release from the prefix. The overlay uses the same prefix rule. `more_sources` cannot supply the required union or the missing release dependency. This violates §11.2 as amended by A4 item 3 (T111/V-13) and undermines §13.1 accounting. The probe shows lost metadata for an eligible reader. It did not demonstrate access by an ineligible reader.

Keep the full eligible dependency set through projection and release, aggregate tags and classes over it, and bound only displayed citations. Page the supporting identities or give a usable source walk with the true remaining count. Withhold an indivisible line if that cannot be done honestly. Keep both R3 boundary tests, move the only distinct tag/class to source 65 and assert its inclusion in the release. The old blanket omission lost whole records (§§11.1, 12.1). The replacement tests accept an incomplete union and even require the truncated release set.

**F-B12-02 · High · Renewal can repeat a cancellation the lease could not have caused.** `lexical.py:217–239` checks time after rollback. With a 60 s lease I raised a user cancellation during timeout **setup**, advanced the clock to 61 before the handler, and got `LeaseEnded`. The new timer had never been installed. In the body the same injection at 3 s ran once and propagated. At 59.9995 and 61 it ran twice through `index.renewing`. An earlier caller timeout plus delayed cleanup has the same ambiguity. Catch narrowly around the protected statement, preserve an earlier/equal limit and require evidence of the local timeout. Propagate ambiguous cancellation. Add setup, late user cancel and delayed rollback cases.

A raw cancellation leaves E1/E2's typed catches. Direct search can raise, delivery aborts the held right and the daemon can close the channel after checking serving health (`delivery.py:403`, `daemon.py:673,1476,2516`). Overview can turn it into a partial scan (557), metadata counting into a budget stop (`search.py:411`), purge into database failure (668). The worker loop logs connection failure and backs off (803), while per-unit catches can mark an input failed (334,544,576). Preserve caller cancellation and handle an owned cap at its boundary. Test the client result and worker disposition.

**F-B12-03 · High · Key reuse remains outside the repaired readers.** The E1 and E2 lookup decodes and term operations now recheck the active lease. Generic key failures no longer request fresh keys. But `similarity.Builder.seal` (156–160) receives one byte string from `worker.py:707`. With a clock advanced during the first encode, the two encode entries were 0 and 61 for deadline 60. The last check only discards the work. Also see the E2 batch in `worker.py:524–530` and the three encodes in `purge.py:223–235`. Pass the lease or a checked provider through those loops and check immediately before each use, including after preparing a large body. This is a pre-existing §9.6 limit on a service-wide claim.

## Verdict by question

1. **NO-PASS.** F-B12-01. The twelve-view context walk and the 66-view overview walk complete under their fixture clocks. Displaced known and unknown conflicts are counted and the continuation ciphertext is reused for each pair of endpoints (overview:768). A single locator can still exceed the allowance. §10.10 allows explicit recovery, and §11.3 permits stale partial scans. The tests freeze scan time and raise task allowance. They establish neither every allowance nor progress under the real 200 ms scan. Shrinking an excerpt into an index locator also needs an explicit layer/omission indication (§10.8). Keep the locator and mark that cut.
2. **PASS for search within the same reproducible window.** §10.3 step 7 and R-28. The token retains the missing-vector decision and scope/reason counts across publication, filters the reasons by current readable scope and refreshes waiting coverage. No second inference. A cap cut can be retried in a new shrunk window. Later windows report the first window's status. A fresh issue starts over. Built and empty or pending-only allows absence under §10.4 when exact coverage is complete. Missing bodies and model failure block it. R-28's closed list omits the case with no usable part. D4 should align it with step 7. No restart of a daemon was exercised.
3. **NO-PASS.** F-B12-02 and F-B12-03. The clear early cancellation and the E1/E2 checks pass their controls.
4. **PASS · F-P18-01.** §7.1 grants read on the owned release. That readable record keeps its scope in the population under the remaining checks. No right to other records follows. Test both scope orders (`release.py:467–483`, `authz.py:338–350`).
5. **PASS · F-RP13-06.** No ratified rule found requiring `get_context` to retain that page after publication. §10.3 step 7 and R-28 govern search windows. §10.8, A2 and X21 require continuation and coverage. The context fingerprint can reject a changed projection (overview:717–726). The owner can specify replay separately.
6. **NO-PASS for the full claim.** Eight sampled edits failed against passing controls. The 65th source and cancellation provenance escape the assertions. The fixed scope order exercises only actual loss of all entitlement. The relaxed count test still tests cancellation before the 20 s sleep completes, with a weaker time bound. The archive change correctly separates the admitted 43 branch from the missing 36 refusal on both paths (A8). The scan alarm bounds the child, without proving progress under load.

**Excess code.** Search expands stored counts into one synthetic pair per damaged segment, then builds sets to count them again (1569, 707–730). Carry integer totals directly for frozen disjoint groups. Keep deduplication for live identities. The repeated halving and special recovery paths in overview could share one fitting routine. Keep the sealed token per position.

## Evidence and limits

Read P18.diff, the P18 report, P8/P10 and P13 reviews, changed hunks, merged serving and caller paths, tests and mutant definitions. Checked D4 §§7.1, 9.6, 10.2–10.10, 11.1–2, 12.1, 13.1, R-28, evidence T111/V-13, X21 and related retrieval rows against the owner records and amendments 1–6 and 8. Bases and amendments matched owner hashes. All six changed product Python files matched the P18 manifest. Some merged tests and both READMEs differ. Export only, merge identity unverified.

**Realized results.** Produced, ran and reviewed synthetic controls and probes. 60 passing test executions, including one repeated timeout control, across focused overview, context, search, counts, index and restore cases. Initial fixture path and selector errors were superseded. No socket-specific skip in final controls. The null envelope covers only these fixtures, clocks, pages and SQL limits. No owner data, full suite, qualification, exhaustive interleavings or production timing. No agents. All material tool findings are above.

**Variants.** Nine executable product variants from the merged export, one control and eight isolated single edits from `tests/review_mutants.py`. Each failed its named assertion. The larger damage token also caused a secondary missing-size error after projection refusal, so its failure alone cannot establish a size limit. Synthetic tag, clock and cancellation inputs varied fixtures only. No repair was selected by results.

**Upstream search.** Checked recorded D1 coverage, waiting counts, attribution and unexplored sizes (F-46, F-49, F-54), D2 shared work caps and answer limits via D4, R-27/R-46 and the earlier reviews. Found the settled waiting-count reading and the open scale and stopped-count evidence questions. No new contradiction with accepted D1/D2 found. Full D2 1.18, external issues and branch-only decisions were out of reach.

## Input binding · SHA-256

- `P18.diff` — `55f3afc6c2a23294ff0ec5e94e778423c73b6dce1f4459ef37413669ae84c8b6`
- `workplans/active/UPMS_Increment_16c_Boost_P18_Report_2026-12-25.md` — `cd34e16da35bd2ca766ff6e091df298438cee6ccf509edf0ec6a25909d6f4f29`
- `workplans/active/UPMS_Increment_16c_Boost_P8_P10_Sol_Review_2026-12-25.md` — `9c9dc86b56507c3420c6fb942c348446d56580f4242966adb7df4fee8a6c1fb5`
- `workplans/active/UPMS_Increment_16c_Boost_P13_Claude_Review_2026-12-25.md` — `cfc15322c4ccd8b2e049700f649edf0ae5cc3e7f97478c3702f350220bb029de`
- `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` — `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` — `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `src/upms/coordination.py` — `acd40215f3651bdde4ed226ce10a3b3804ce8d0f7144fe698de075d1d677d77b`
- `src/upms/e2.py` — `cc772bdb2cf09517f382a44900fc73540d9cba71c9e7c3f5915f950f7ab0abbe`
- `src/upms/index.py` — `5217fda70156dad4eeff78a5f9b6e3afcab1173b089521bcb5e219d4676c1103`
- `src/upms/lexical.py` — `022678a60f019f3aa74a6d6faac0d9e11b349db07b9f3cb7f7b11949b68ee691`
- `src/upms/overview.py` — `6128e7273af5f1d51da7bd2e40fca4ed5784a56f67cdf66c10ef93a1a5bff588`
- `src/upms/README.md` — `676a41b92cc3486cc3909ac767e9a1d3f6a27ab0a919fec097f6972f6839e4de`
- `src/upms/search.py` — `76ddd9bd8b036209d246299ce57f6c76f743f77752b7dd758ec4ca14fb49b445`
- `tests/README.md` — `e5051fce79ccdaebd05fbbd5be999c65488d7b6e9349bb7c52c745bb8c2cfdc2`
- `tests/review_mutants.py` — `daa0cee45535bf504dea5e699305dc6f7966bf4e5321314638d67a0a7466bd5c`
- `tests/test_increment11b_db.py` — `8b89a69ffe3474f79420c39a1e192dbef9d823875d9d71364d2721d1aeb039ee`
- `tests/test_increment16c6a_db.py` — `0f62e0089e34eb70f36cf97b7aec3b80cd79fa26acfbd65306b1cf871be8bfbb`
- `tests/test_increment16c8b_db.py` — `0afb9d3cf4432d9011ba073bb1475a2f884dedec04bb6e64e551c7560b746dd4`
- `tests/test_increment16c8c_db.py` — `ea40b024e392d66824d453698d845a7af7c2fa076f6cd7317c330cce75c74fcc`
- `tests/test_increment16c8d_db.py` — `c100a771f3bf99710af87dfa9250fde11a7bd027796adb7f65eeeea50ea4af08`
- `tests/test_overview.py` — `f9bae820bcaaf02c99ec32fcf6990af9d064bad158cd4ac5048ca56ee3a5f3c2`
- `tests/test_restore_assembly.py` — `8dbfe5b2a3688f5c96aa2c4e4ab468ae60ead2f65c0194e6418b2b510387ebdf`
- `tests/test_restore.py` — `cc544d3515d7b4356f877aa32fbf6b4e248829a1e89f86a3ed07dfd6bc0f5407`
- `workplans/active/UPMS_D4_0_85_Amendment_1_2026-12-23.md` — `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820`
- `workplans/active/UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md` — `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c`
- `workplans/active/UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md` — `62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826`
- `workplans/active/UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` — `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`
- `workplans/active/UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` — `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f`
- `workplans/active/UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` — `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03`
- `workplans/active/UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` — `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af`
