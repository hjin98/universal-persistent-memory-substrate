# Amendment 9 draft 2 · Sol review · 25 December 2026

**NO-PASS overall · SSDP 7.2.1 · D4 and evidence · GPT-6.2 Sol reviewing Claude**

**PASS** A3, A6, A7, A11, A12, A13. A10 is empty and passes as a referral only. B1 follows A14.

**NO-PASS** A1, A2, A4, A5, A8, A9, A14, A15 and each of B2, B3, B4, B5, B6, B7, B8, B9. All 33 Old fragments occur exactly once across the four bound files. The four hashes match. The defects concern their effect in context.

## Serious challenges

**F-A9-01 · must · B2 · D4 §§14.4–15, A6 T04, X12, A8 U4, core T04.** Preserving a surviving replacement on proven replay is already decided. “Always missing” requires D3 reopening. Restore an old archive under kit K1 after rotating to K2. The local safety archive uses the live public key K2. K1 can open the selected archive alone. guard_archive checks signing identity and returns name and cut, no decryption capability. A damaged copy, missing kit and destroyed last copy are three different outcomes. A remote copy can survive the local one. Step 1 does not always write a guard. Step 3 also lists absent records and results before the proposed exception.

**Repair.** Bind the exact local guard by instance, archive ID, cut and verified digest before replacement. Accept its own matching kit transiently and validate separately in isolation. Recover only the committed revision and its authenticated payload, key and required metadata at its replay position. Never import live decisions or credentials. Reconcile missing lists and receipts after replay. If recovery is uncertain, keep the affected scope closed pending verified repair from a surviving copy or established loss. Report inaccessible separately from lost. Test rotation, absent guard, damage after verification, another surviving copy, restart and a second redaction or deletion. Enforce original and derivative blocking and purge before service even on failed recovery. Qualify “never” to proven committed history. Unknown continuity can omit the redaction altogether, and setting aside an undecided operation leaves the original in force. Retain the owner warning and U4 closure rules in both branches.

**F-A9-02 · must · B8 · core §§9.4, 14.2, A4 point 1, D4 §16.** The 2 s monotonic fence deadline starts at commit. The core leaves the target origin implicit. Reporting both intervals is available at D4. Excluding queue and write time from the owner's acknowledgement target needs a D3 ruling. A 61 s lock wait can age several captures without one yield (P25 F-B17-02). Each can precede a waiting barrier. A small deletion can also queue behind a large redaction. Two isolated measurements cannot prove a bound through 10,000 spans.

**Repair.** Keep the 2 s issue-to-ack target pending D3 clarification. Report queue, write and commit-to-fence separately, including failures. Preserve the shared postcommit deadline and pending failure. Retain §16 priority unless separately amended. If changed, define actual yielding, one turn across all captures and mandatory barrier handoff. Test multiple aged writers, a second barrier and both sides of the threshold. Remove the universal key-recall promise. A stuck participant can miss the deadline.

**F-A9-03 · must · B8 · §§12.5–12.6, 14–15.** Delete the only note and A14 schedules it for an hour. A crash or quota refusal between delete and save loses continuity and possibly the only retained text. A fresh save creates a different identity. **Repair.** Withdraw the instant-delete advice. Explain confirmation, cancellation, pending status and successful serving block, separate index and payload purge, surviving backup copies and restore risk, prior releases beyond recall, and the need to secure retained text before deletion. Prefer atomic redaction. Show the quota branch that blocks now and adds text later. A staged design must preserve atomicity or reopen it at D3.

## Other material findings and shortest repairs

- **F-A9-04 · must · A1, A5.** Keep the four named processes unconditionally protected at startup. Add every content/key child before receipt, including respawns, and update C-9.6-9 and ENC-1 together. Keep the explicit degraded status beside the counts and language names in §9.5, T60 and C-9.1-11. Core §5.9 requires a degradation indication. Naming the method alone loses it.
- **F-A9-05 · must · A2, A9.** A transient processor refusal and a replica reason mapping are D4 interface choices. Specify busy, failure and timeout reasons, no saved event, retained attempt where started and same-ID retry without a terminal refusal (§6.2). Exercise all three. In A9 name the operations refused, precedence when both dependencies fail and the return to normal after repair or disable. Test both reasons. State the boundary with log-copy failures in §14.2.
- **F-A9-06 · must · A4.** A cap in scope B cannot erase a completed count in A (F-54, R14). Preserve exact completed sizes, partial lower bounds with units, and null for unvisited parts. Test all three together, including a proven empty part. Replace “no size is called exact” accordingly.
- **F-A9-07 · must · A8.** Closure follows step 3. Its blanket ban on changes until disposition would also forbid the resolving transaction and necessary replay or purge. Close ordinary access including owner reads, expressly permit recovery, disposition and mandatory restriction work, then retain any independent containment. Test resolution with another entry outstanding and after the last one.
- **F-A9-08 · must · A14.** The rendering example establishes collateral removal. It does not decide requester-relative scope or whether a post-delete receipt counts. A hidden independent note changes the answer under an all-record rule and can leak through timing. Ratify the reader criterion explicitly. Use the nonempty readable set immediately before confirmation, per affected scope, wholly covered by the effective removal set. Exclude new receipts. Test hidden survivors and revalidation at confirmation.
- **F-A9-09 · must · A15.** Restart is a new availability duty and prescribing children selects a design. Require supervision to resume eligible work after confirmed exit with fresh leases and fenced old attempts. Cover supervisor loss and repeated failure. Extend the dump and lease checks to each successor.
- **F-A9-10 · must · B3.** R13 already bounds work within the workload. Constant SQL count permits one full payload scan. A fast scan passes W-37, and an unchanged statement count can conceal pre-ack extraction or merging. Specify measured row/byte ceilings and trace all forbidden work through acknowledgement, including merges and extraction. Pin the profile, operation sizes and load. Vote separately on latency and deferral. D-217 and BK-2 supply neither automatically. A capture case cannot settle deletion preview.
- **F-A9-11 · must · B4.** W-23 tests query languages. A stored note alone cannot distinguish the new route. Require the actual ambiguous tag on both sides, dictionary postings and exact verified offsets after rebuild, including an old index, mixed script and traditional controls. Apply D2 §3 to indexing and verification. Describe possible traditional segmentation changes and similarity as conditional on availability. Include automatic fallback to both script analyses as an alternative subject to measurement.
- **F-A9-12 · must · B5.** Limit inheritance to §10.3 step 7 vector replay for retrieval hits. Keep context allocation, refreshed coverage, rights and projection checks. Test publication alone with no inference and separately a changed right or checkpoint that must still invalidate or omit.
- **F-A9-13 · must · B6.** A hidden closing checkpoint can make an old open task look current (§§11.1, 12, X21). Define visibility before selecting task state and watermark, label the latest visible checkpoint, and forbid hidden checkpoints silently advancing the overlay. Specify principal versus session, cross-task omissions and which grant changes the owner and other sessions can see. Retain locator-only mixed restricted events as required by core §10.5.1. Offer the six decisions separately and bind OVL-1, V-36 and X21 to hidden, mixed and cross-session fixtures.
- **F-A9-14 · must · B7.** Live event revisions do not measure remaining byte quota. A polling worker can make no progress. Offer the lines independently. Define byte basis, queue age and poll reset by job kind, and the zero-exit value for last reason. Compare to independent inventory and test a stalled poller, repeated exits and expiry.
- **F-A9-15 · must · B9.** BK-11 also requires old credentials to fail. Require positive and negative checks through the serving verifier against the installed state for each internal identity at every applicable observation, including restart and second restore. Exercise actual connections wherever used. A direct verifier test can already demonstrate authentication. Keep the stronger alternative of exercising each provisioned identity through a test client.

**F-A9-16 · limit · omitted routing.** Carry F-W26-01 to D1 §11 explicitly. Decide whether a deleted status counts as a deletion marker before treating every such quantity as unevaluated. Preserve the open timeline-history question from Open Text §4 for D4 verification. I found no further demonstrated parent contradiction in the reviewed material.

## Evidence and limits

Single draft reviewed against its parents, including all eight questions. Zero realized variants evaluated, no experimental lineage, no realized scientific results produced, run or reviewed. Null envelope includes no runs, datasets, scores, selections or qualification claims. I read reported synthetic timings as claims only. Static searches, quote comparisons and source inspection contributed the findings above. No agents or product tests. No independent validation of measurements, host behavior or implementation coverage.

Searched the export's W22 register, open points, review and owner references for F-46.3 waiting spans (D-209), F-46.2 hidden counts (F-A4-14/21), F-54 known sizes, F-W26-01, F-D122-01, SC-D205-R3-01 and F-D207-R3-01. Found the first two addressed, F-54 relevant to A4, the marker reading open, D2 study accounting answered by D-207/208 and both editorial residues carried. No new D1 or D2 challenge established. Private decisions, predecessor history outside the export and external issue records were unreachable. Selected clauses and report passages only. No acceptance or implementation ruling.

### Inputs · SHA-256

Paths relative to this report’s directory except source paths relative to the export root.

- `UPMS_D4_0_85_Amendment_9_Draft_2_2026-12-25.md` `3474287f1d9ece875a07e4eeab4aa46552fcd22a45831b1674635f54d424a9fb`
- `UPMS_Increment_16c_Open_Text_Points_2026-12-25.md` `d683e86d09fc7ea3b5c1c48ecfd0f06ece3cf07571e12bbf128fcd880f46bb6e`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`
- `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f`
- `UPMS_Architecture_Manual_Review_Candidate_6_34.md` `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`
- `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b`
- `UPMS_Retrieval_Method_D2_Candidate_1_18.md` `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d`
- `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26`
- `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03`
- `UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b`
- `UPMS_D4_0_85_Amendment_1_2026-12-23.md` `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820`
- `UPMS_D4_0_85_Amendment_2_2026-12-23.md` `f43a4a9a83fc3779fbf1f56822ee80b0009ab4d235965f2c23775e2e60dcfd60`
- `UPMS_D4_0_85_Amendment_3_2026-12-23.md` `221a74ab1c06411a1ea1c52a13d8bf2fca75754c47995e75ddfc1b382373b729`
- `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af`
- `UPMS_Increment_16c_Boost_P4_Sol_Review_2026-12-25.md` `debaaa95f1ba7c14e99b634afd87b5dccd89b1c44098ff4e7512317de04ab285`
- `UPMS_Increment_16c_Boost_P12_Sol_Review_2026-12-25.md` `3eaf5ef665aafea6e98bff4a08e297939c883258e3f8a07484dc975e3310601a`
- `UPMS_Increment_16c_Boost_P13_Claude_Review_2026-12-25.md` `cfc15322c4ccd8b2e049700f649edf0ae5cc3e7f97478c3702f350220bb029de`
- `UPMS_Increment_16c_Boost_P17_Sol_Review_2026-12-25.md` `13c3c9815459d1ff65e859df35895ed85206e07725afd918e8e7fcc789b64781`
- `UPMS_Increment_16c_Boost_P18_Sol_Review_2026-12-25.md` `30ad302b08e7b480d48a7090a4f936fb9fa47f7f91593d7e5129fa8b44c65347`
- `UPMS_Increment_16c_Boost_P19_Sol_Review_2026-12-25.md` `347714f0feb65afefda45ab53d80b179a776afe48a95e2d8eb9c8f4e513a21f6`
- `UPMS_Increment_16c_Boost_P21_Sol_Review_2026-12-25.md` `60d3c2590a673c6c8b0b2a0f10a42e326a50d6ee7330d1c17d11c8d02ffe9677`
- `UPMS_Increment_16c_Boost_P25_Sol_Review_2026-12-25.md` `ce0f863b75be8aff3634d03007a753176cf03849c845cab217397acce4354170`
- `UPMS_Increment_16c_Boost_P1_Report_2026-12-24.md` `25dc65a363663de883d949914ef6a73e8f86ebd82dab296b6461d6ed919099a2`
- `UPMS_Increment_16c_Boost_P4_Report_2026-12-24.md` `5dd5edd4cc360edde38a9fb0fa876f52223cc6f703ffb3700ed3918049ebcc4b`
- `src/upms/restore_command.py` `8b78647b1ccadef62803dbe856029a154b18e5ddf9eb8badf284eb8b70484344`
- `src/upms/capture.py` `33392a4b7b0d00d25f6104e26a2311fd78f64d6a85d31907ba9de5d8bfbb56de`
- `src/upms/language_worker.py` `80e297263e64d032461f5cbc0386e8e582da4fbbe7382706152a1154e0615861`
- `src/upms/daemon.py` `bdc0bf5ed3fcaf83d2e605bbe22b233395221db4e1843ef07decf0e23eeb9990`
