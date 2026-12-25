# Sol review 2 · 25 December 2026 · SSDP 7.2.1

**NO-PASS overall. Amendment 9 draft 3 NO-PASS. Amendment 10 draft 1 NO-PASS. Joint consistency NO-PASS** under the combined W-44 and W-51 requirements and the texts in force. Only must findings block. GPT Sol reviewing Claude, D4 text and evidence only.

## Amendment 9

**F-A9-17 · must · A16, W-42.** I withdraw the blanket scope closure. Core T04, X12 and Amendment 8 U4 require preservation on proven replay and blocking the original. D4 §14.4 closes a scope for an unappliable operation. A committed, enforceable barrier with a known replacement identity and unavailable bytes can leave other records readable under §8.2, subject to §14.6 and unresolved entries. But §8.2 step 7, Q4-3 and C-8.2-17 expressly forbid restoring records through payload repair. Step 3 still calls every absent record missing. X12 and U4 have no third outcome. **Repair** “Replay a bound unavailable revision with its restrictions and expected digest where established. Otherwise use a separately specified owner recovery transaction for missing metadata, rechecking all later restrictions and tombstones before publication. Close the scope if the decision cannot be safely applied.” Exempt inaccessible references from the general missing rule and qualify X12 and U4 for temporary inaccessibility. Preserve ordinary repair's record invariant.

**F-A9-18 · must · A16 copy selection.** Restore under K1, guard under K3 damaged, intact remote under K2. Neither requested kit opens K2. A wrong kit can be mistaken for damage. Full step 1 includes loading, replacing credentials and archiving the live instance. **Repair** “Validate each named copy in isolation with its matching kit, without installation or credential replacement. Record instance, archive identity, cut and verified digest before switchover. Missing or mismatched kit or unreachable target means inaccessible until resolved. Retry all candidates before declaring loss.” Distinguish proven divergence from damage. Preserve the binding across restart.

**F-A9-19 · must · W-42.** An unproven restore cannot serve before acknowledgement or guarantee a redaction absent from the applied log. A later deletion wins even with readable bytes. A rebuild from the original passes byte equality. **Repair** “Require the commit in the applied prefix. Check closure before acknowledgement, owner-only containment after it, and unresolved closure independently. Run a separate omitted-commit warning case. Judge final eligibility before bytes. Trace replacement provenance and forbid construction from the original. Delay kit delivery past a later deletion and verify repair cannot revive it.” Test an unrelated readable event and missing-result notices too.

**F-A9-20 · must · A14, W-40.** Preview one of two readable notes, remove the other, confirm. The targets, dependencies and rights can all be identical. §12.6 never binds the difference between immediate execution and an hour's wait. **Repair** “Show and bind the bulk classification and delay at preview. Recompute at re-delivery and confirmation. A change returns `preview_changed`.” Exercise the reverse transition too. Keep the confirmation-time classification fixed during scheduled execution. The readable-set rule is a substantive owner decision. Name the eligible record kinds so surviving control and release history cannot silently defeat the wait.

**F-A9-21 · must · A4, T159.** A constant lower bound of zero passes even after 17 counted. **Repair** “Cut after 17 qualifying units, assert exactly `lower_bound: 17`, and check `unknown` with null, exact zero and exact positive in that run, including units.” Supply enough independently readable scopes and a controllable count cap.

**F-A9-22 · must · A8–9, W-38–39.** §14.6 requires a new grant after review. The old session stays contained. §18's log error carries a pending request, impossible for a read refused before admission. §14.2 permits recall during log-only outage. **Repair** “In W-38 acknowledge first, use recoverable independent reissue targets, verify the new effect and test an otherwise authorized session before review and a newly granted one after. Limit log-first refusal to the blocked restore state, give it a distinct nonpending shape and test log-only outage after standby repair.” Test a change and each listed administrative exception as well.

**F-A9-23 · must · W-41, W-43.** Immediate restarts pass the pause ceiling. A checkpoint alone need not revoke a hit. “As without A17” lets the defective product define success. **Repair** “Measure increasing configured backoff to its cap with a controlled clock and inject an old result after reassignment. For context, revoke access to a known next hit and require omission or refusal. Separately change the checkpoint and compare the authorized hub, checkpoint and retrieval shares with the specified projection, requiring refusal only when reproduction fails.” Keep publication alone isolated with fixed hits and room for multiple pages.

**F-A9-24 · limit · W-37–44.** W-37 is buildable with separate IDs per fault and a successful retry per ID. W-38–43 need the above qualifications. For W-40(d) establish cross-scope admission first. W-44 is buildable with nonempty, distinct quotations and both levels. Assert the locator fields too. A product quoting only M must fail. These are static mutation predictions.

Prior findings F-A9-04, -12 and -15 close on the proposed duties. F-A9-05, -06, -07, -08 and -09 close respectively on capture retry, size semantics, closure precedence, caller-relative selection and restart duty, with the exceptions above for replica errors, evidence, reissue, confirmation and restart timing. F-A9-01 remains open. F-A9-16 remains a limit. Carry the deleted-status question to D1 and timeline history to D4.

## Amendment 10

**Q1, Q2, Q3, Q7, Q8, Q9, Q11 NO-PASS. Q4, Q5, Q6, Q10 PASS as recommendations. Q12 PASS for keeping priority and referring any exception to D3.**

**F-A9-25 · must · Q1.** W-45 tests idle samples at two starting sizes. A growing run can exceed 100,000. Its 1.2 growth gate rejects bounded work even below 2 s. R13 already requires bounded work. **Repair** “Vote on the idle sample's 2 s maximum separately from the proposed growth gate. Use matched fixtures ending within the envelope, specify replica and log mode, paired per-operation counters and quota-scan exception.” A running total is one design. Remove “no growth” as a synonym for it.

**F-A9-26 · must · Q2.** The fallback emits trigrams. A traditional-only span cannot match a two-Han query through that route. A simplified bigram hit also lets a query missing fallback pass W-46. The 38-entry observation under another tag does not predict the size of the new double representation. **Repair** “Shared zh/Hani spans get dictionary words and bigrams. Shared queries also try fallback. Traditional-only spans still need three characters on that route.” Use 部署 for the new two-character match, explicit Hans and Hant controls, and a shared run of at least three characters with a fallback-only traditional hit. Assert actual tags, postings, offsets, version isolation and loss of that hit with fallback disabled. Measure index size and retrieval changes before claiming an advantage. Offer bigrams for traditional spans if two-character coverage there is wanted. Keep D2 §3 version parity.

**F-A9-27 · must · Q3–5.** §§11.2–3 and 12 still project the latest checkpoint and filter its sources. A hidden closing checkpoint can remove the old line before filtering. Literal page identity also compares positions that differ. **Repair** “Choose the latest eligible, unsuppressed checkpoint before projecting task state and context. Compare visible lines, counts and overlay boundaries modulo opaque positions.” Test a readable owner closure, no readable checkpoint, and a visible change between watermarks. Q4 must inherit visibility even without Q3. Q5's alternative needs separate authority for disclosing others' grants. Keep ordinary visibility in both views.

**F-A9-28 · must · Q7.** “Every kind of line” can add a key and change to A19's locator-only event. **Repair** “Render only fields permitted for that line. Locators retain only time, source and author.” Run W-51 with W-44, including page overflow and recovery.

**F-A9-29 · must · Q8–9.** Core §14.2 counts protected payloads, including protected columns and other records. Live event bytes can understate usage. W-53 resets age on completion even when a second overdue job remains. **Repair** “Show live event revisions and all protected bytes against their respective bounds. Compare against an independent inventory including non-event payloads. Time due age from due time and unanswered polling from the last same-kind poll or first due time if never polled. On completion advance to the next due job, omit when empty.” Test 59/60 s, two due jobs and a poll without progress.

**F-A9-30 · must · Q11.** D4 §12.3 already permits withholding at quota with replacement later. A failed precommit write has no commit-to-fence interval. I-5 exempts the queued small deletion along with the large operation. **Repair** “At quota the old text can be withheld while the replacement waits for room. Report request to acknowledgement or failure, absent phases null, and the shared commit deadline separately. Score the waiting deletion under its usual rule. Label request origin a proposed reading.” Retain the D3 referral for general staging.

**F-A9-31 · limit · Q12.** §16 gives barriers and purge priority. Remove the elapsed-time bypass now. Neither priority nor a 60 s exception guarantees progress under sustained contention. The measured redaction time gives no save bound. Replace “up to some 20 s” with “one write of unknown duration.” Test several saves aged behind a lock, actual yields either side of 60 s and two queued barriers. For permanent fairness ask D3 also about bounded work before commit with renewed validation and reserved removal capacity.

**F-A9-32 · wish · Owner load.** Default Q5 to least disclosure, Q7 to parity within locator limits, Q8–10 to diagnostics, and Q12 to enforcing §16. Q6 can retain exact counts by default. Zero for uncounted work and disclosure by omission are invalid alternatives. Keep Q1's qualification cost, Q2's recall tradeoff, Q3–4's continuation semantics and Q11's future gap explicit.

## Scope and evidence

Static SSDP 7.2.1 review of the split descendants of A9 draft 2, restricted to requested changes. The two drafts are distinct proposals. Zero realized variants evaluated, no executable lineage. No realized results produced, run or reviewed. Null envelope has no datasets, runs, scores, selected variants or qualification. Prior timings read as assertions only. No agents or product tests. File searches, parent comparisons and static counterexamples yielded the material findings above. No host, performance or implementation ruling.

Searched W22 and Open Text for D1 F-46.3 waiting spans (D-209), F-46.2 hidden counts (F-A4-14/21, D-214), F-54 known sizes (A4), F-W26-01 (open), D2 SC-D205-R3-01 (D-207/208), F-D207-R3-01 and Amendment 6's one-span limit (carried). D2 §3 requires common versioned analysis. No new upstream contradiction established. External registers, private decisions and history outside this export were unreachable. Selected parent clauses and rows only. No repeat verdict on previously passed points or acceptance decision.

### Inputs read in whole or in part · SHA-256

Names relative to this directory. Source names relative to the export root.

- `UPMS_D4_0_85_Amendment_9_Draft_3_2026-12-25.md` `1c2fa76c1f7973e17e08286a3cb4c104fcd19cdb5472c91483a1f3abb43dbafa`
- `UPMS_D4_0_85_Amendment_10_Draft_1_2026-12-25.md` `8b1373c7800c11fc071ed456e6244d68198cabdbb207ca14fb1044534496e575`
- `UPMS_D4_0_85_Amendment_9_Sol_Review_2026-12-25.md` `0ab2f5c7293f08aa63cdeee87d6d8607b6400e746c0e47c692988ea0ef3387e9`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_Architecture_Manual_Review_Candidate_6_34.md` `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`
- `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b`
- `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26`
- `UPMS_Retrieval_Method_D2_Candidate_1_18.md` `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d`
- `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`
- `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f`
- `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03`
- `UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md` `e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b`
- `UPMS_Increment_16c_Open_Text_Points_2026-12-25.md` `d683e86d09fc7ea3b5c1c48ecfd0f06ece3cf07571e12bbf128fcd880f46bb6e`
- `UPMS_Increment_16c_Boost_P25_Sol_Review_2026-12-25.md` `ce0f863b75be8aff3634d03007a753176cf03849c845cab217397acce4354170`
- `UPMS_Increment_16c_Boost_P4_Report_2026-12-24.md` `5dd5edd4cc360edde38a9fb0fa876f52223cc6f703ffb3700ed3918049ebcc4b`
- `src/upms/capture.py` `33392a4b7b0d00d25f6104e26a2311fd78f64d6a85d31907ba9de5d8bfbb56de`
- `src/upms/language_worker.py` `80e297263e64d032461f5cbc0386e8e582da4fbbe7382706152a1154e0615861`
