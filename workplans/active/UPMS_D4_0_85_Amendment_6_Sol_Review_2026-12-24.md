# Amendment 6 draft 1 · NO-PASS · 24 December 2026

SSDP 7.2.1 · D4 · GPT-6.2 Sol (OpenAI), cross-family review of Claude’s draft. **Return for revision before owner ratification.** The send limit conflicts with §13.2 and two proposed witnesses can pass broken implementations. Findings block unless marked optional. Quoted edits are replacements.

| Point | Verdict | Reason |
|---|---|---|
| 1 · T17, CM-1 | PASS | Explicit class choice within D2 defaults |
| 2 · CM-1, CM-6 | NO-PASS | Layer oracle undefined for some answers |
| 3 · V-3 | NO-PASS | Required field weakened, recency unbounded |
| 4 · W-23 | NO-PASS | Mixed-query defect survives |
| 5 · BK-2 | PASS | New owner-set target and real stall |
| 6 · Q4-1, Q4-5 | NO-PASS | Fixture scope and skipped detection |
| 7 · V-60 | NO-PASS | Conflicting send ceilings |
| Final table | NO-PASS | T55 fixed pair needs an outcome oracle |

### F-A6-01 · 2

D4 §§10.5, 10.8, 10.10 distinguish memory, structure and envelope. A complete empty search can serve index with zero excerpts and positive structure. A key offer contains memory but has no read layer. Applying fallback to every CM-1 result is undefined. Preserve D-211’s positive CM-6 witnesses.

> In §10.8 and CM-1/6 a read releasing a layer states its mapped detail, including a structure-only search page. Envelope-only reads and operations outside the layer table state detail: null. Run CM-6’s mappings with fitting data and ample allowance, then repeat at zero task allowance and require the envelope alone and null detail.

This expressly qualifies “the envelope states the layer served”. Kill null on every page and requested detail on denial. See delivery.py:456, search.py:2997 and coordination.py:826.

### F-A6-02 · 3

Core §5.6 and D4 §§5.1–2 require the observation field. Optionality would allow omission. Seven days in §11.1 governs the overlay. Commit recency for events is a defensible new choice requiring its own cutoff. capture.py:475–478,748 and overview.py:80,94,300 support the axis and seven-day implementation. F-16C8A-02 records how observation-based selection hid undated turns.

> Keep observed_at required and nullable. It is null iff precision is unknown. Recent events at the projection cut have commit time ≥ cut time minus 168 hours. Render observed time and precision under existing attribution rules, including null and unknown. V-3 reads both fields, retains the October filter and checks overview membership at and just before the cutoff with old, unknown and future observation times.

### F-A6-03 · 4 · SERIOUS CHALLENGE to D4 evidence

§§8.3, 9.1, 10.1 and 10.3 support the split and alternatives. The old lexical positive contradicts one-span matching. Two monolingual inputs silently weaken W-23. An analyzer using only the first tag per input passes both the alternative positive and the mixed negative. test_increment16c8a_db.py:425–446 overrides the detector to put both words in each stored span. Similarity remains separate.

> X16 with the real splitter and analyzer, index separate zh-Hans “部署” and en “deployment” records and one mixed record. Assert “部署 deployment” generates both language analyses and their lexical routes, with no exact hit on those records. Repeat in reverse order. With “部署” and alternative “deployment” require both single-language records in exact results. Check similarity proposals separately. Kill first-tag-only per text and cross-span conjunction.

Require eligible indexed fixtures and an uncut plan. D2 §10’s mixed-language evaluation can measure the loss. Any change to matching reopens D4 and its retrieval dependencies.

### F-A6-04 · 6

Evidence §1 restricts doubles. Q4-1(c) in test_increment16c8f_db.py:75 inserts a grant revision using the session’s original commit position. A history-inconsistent row could void for another reason. In Q4-5, lifecycle.py:556–557 clears deferral on correction and deferred_language.py:205–207 guards publication. A job on another span could pass without challenging the correction.

> Q4-1(c) alone permits a stopped-daemon fixture after the durable entry, before restart. Change only the effective grant by a consistent later revision. Verify the sole failed precondition is the withdrawn right and compare with the authorized twin through real startup, decision and retry. This witnesses recovery only.

> Q4-5 replaces ordinary re-detection with this race. Pause real deferred detection after admission of the same span, correct it, resume with a differing detector result and require the correction and its generation to survive. Keep the ordinary correction sequence, history, restart, restore and separate uncorrected deferred positive. Kill stale detection overwriting the correction.

This expressly changes the trajectory. If admission excludes that race, require a real worker rescan excluding the corrected span while processing an uncorrected peer and disclose the reduced coverage. test_increment16c8b_db.py:888 restarts and builds. test_increment16c6b_db.py:255 corrects before review.

### F-A6-05 · 7 · SERIOUS CHALLENGE to D4 §13.2

A search with a one-token cap and 500 structure tokens can clear §10.10 and fail §13.2’s literal 257-token ceiling. Amendment 4 adds worker fencing and leaves this sentence in force. Increasing only V-60 relaxes a ratified release check. The owner must explicitly approve the larger maximum.

> Replace the size clause in §13.2, C-13.2-11 and V-60 together. Count exact released parts per §10.10. Require C_ref ≤ min(class limit, requested limit if present), G_ref ≤ applicable structure limit (zero outside search), C_ref + G_ref ≤ remaining allowance and 0 < E_ref ≤ 256. The tool write is their sum. Retain the 1 s timeout and exit. At zero allowance send the envelope alone. At the content limit send the full envelope. X15 also exercises positive search structure beyond the content cap, a structure-only page and a binding joint allowance. Kill dropped structure accounting and a content-only write cap.

test_increment16c8a_db.py:369–420 exercises expand. It cannot discriminate the two search rules.

### F-A6-06 · Table and effect

Core and evidence T55 require the named pair’s offer and cue. §12.1 supplies a provisional predicate without guaranteeing a given embedding clears it. test_increment16c8a_db.py:537 checks cues after embedding both decisions. A broken first offer survives that check. The separate 10b offer test controls scoring.

> T55 requires an eligible open same-kind first key, offered before the second decision, reciprocal cues and no cross-key conflict. Record the §12.1 criterion and, for embedding, pinned score and threshold. A miss on the named pair fails T55 and reopens calibration.

The remaining table interpretations **PASS** within these limits.

- T36/T46 use evidence §2.2’s independent complete replay for all §11 facts. Retain scripted orientation, correction before release and paused-outbox catch-up or stale partial coverage. W-18 permits measured sparse starting ballast only. Require concurrent captures, indexing, embedding and purge rewrites, in-flight accounting, continued barriers and purge, peak bound and the separate 2 GiB refusal. test_increment16c8a_db.py:1146–1188 grows ballast a second time.
- T143/CAP-1 require §10.4’s complete negative control and §16’s distinct candidate and work cuts. The synthetic engine clock at test_increment16c8b_db.py:189–192 needs a conforming witness or express §1 exception. F1-man distinguishes writer-set restrictions from inherited classes (§8.1). Check both jobs’ pre-input manifests, eligible outputs and tagged exclusions (§9.2). T04 preserves bytes through a surviving replacement and lists a lost one as missing without reconstruction (core T04, §§14.2, 14.4). Retain both archive cuts, crash and boundary checks.
- Replace the six-settled claim and product-effect sentence with “The table resolves only the stated interpretations. Recheck affected cases under revised oracles. Reconcile send bounds and disclose changed evidence obligations before counting passes.” Include V-3, CM-1/6, W-23, Q4 and V-60 in the test delta. Update Appendix B and preserve §1 mutant duties.

### Passing choices and optional precision

**1.** D2 §§2, 7.3 and core §10.4.2 allow recall for bounded lookup. delivery.py:55, reads.py:429, history.py:38 and deletion.py:1013 agree. Optional replacement for “nothing is lost” is “Continuation is subject to §10.10 recovery and page limits.” Orientation is smaller and an oversized row can exhaust recovery.

**5.** Evidence §1 excludes advancing archive cadence for this witness. Profile P-10 concerns the secondary. The 2 s per capture is a new local criterion. Optional precision for BK-2 is “During a continuously blocked upload issue 600 captures on independent monotonic one-second deadlines over 600 s. Require each durable success within 2 s of issue, including the last. Keep the stall through the last acknowledgement.” The accelerated loop at test_increment16c8f_db.py:1084 cannot qualify. Retain mutant runs.

### Record and limits

Static review of the supplied c171385 export, relevant clauses and rows above, amendments 1–5, pilot P-10, the 16c status and merged-tip ledger review, F-16C8A-02, cited source and test paths and lang.py. Local search and hashing supplied the material findings above. No agents. No tests or mutants run. The local skill directory was excluded by instruction. Export ancestry was unverified.

**Realized results.** I produced and ran none. I reviewed Claude’s reported parent/candidate overview probe summary only. Its null envelope lacks raw logs, database, probe, build binding and independent replay here. No measured latency, score, capacity or case pass inferred. **Variants.** One Claude draft against the accepted baseline. The companion is its rationale. Two inherited probe configurations, parent d623bf4 and its 16c8a candidate, were compared in that account. Zero executable variants evaluated here. Replacement wording is unrun review advice.

**Recorded tensions.** Searched exported active reviews, owner references and revision histories for D1 F-46/46.3 hidden or skipped coverage, unknown time and attribution, D2 §§2, 6, 7.3 and 10 mixed routes, content versus structure, cap versus absence and comparative testing. Found R-33’s overcount and scope growth, F621-01’s resource boundary, F-16C8A-02’s recency ambiguity and the D-208 disposition of SC-D205-R3-01 with F-D207-R3-01 carried editorially. No new D1/D2 ruling needed. Original off-export ledgers, private decisions and remote history were unreachable. The local D4 challenges remain open.

### Input identities

Under workplans/active, SHA-256. Both base hashes agree with the draft.

- `UPMS_D4_0_85_Amendment_6_Draft_1_2026-12-24.md` `3c0068743eb29659115ab3cfc80d0891a4d7e12f8aa351c67796113286c424bf`
- `UPMS_Increment_16c_Readings_For_The_Owner_Draft_1_2026-12-24.md` `dd67efd2c5eb14722ac0d1d823199725eca62c8df238bbff1910c9a5f0f213d8`
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`
- `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26`
- `UPMS_Retrieval_Method_D2_Candidate_1_18.md` `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d`
- `UPMS_Architecture_Manual_Review_Candidate_6_34.md` `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6`
- `UPMS_D4_0_85_Amendment_1_2026-12-23.md` `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820`
- `UPMS_D4_0_85_Amendment_2_2026-12-23.md` `f43a4a9a83fc3779fbf1f56822ee80b0009ab4d235965f2c23775e2e60dcfd60`
- `UPMS_D4_0_85_Amendment_3_2026-12-23.md` `221a74ab1c06411a1ea1c52a13d8bf2fca75754c47995e75ddfc1b382373b729`
- `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485`
- `UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md` `89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af`
- `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`
