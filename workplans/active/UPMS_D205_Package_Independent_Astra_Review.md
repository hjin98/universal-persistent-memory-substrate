3 December 2026 · **Independent D-205 package review** · Asserter: Astra, OpenAI GPT-6-family Codex, AI · Governing method: **SSDP 7.2.1**.

This is a read-only review of the six candidates’ edits and affected contracts. Claude/Opus 5.5 is the attributed author, outside this reviewer’s model family. No subagents were used. Independence remains limited by shared specifications, historical review records and author-selected examples.

**SERIOUS CHALLENGE SC-D205-01 — High — A10’s confidentiality exception exceeds the owner-adopted scope.**

**Location:** core 6.31 §5.4, with AC1/F3 and §7.4; D-205 A10; Owner Questions 11 §5.

The adopted recommendation concerns the single-owner slice: disclosure reaches the owner’s own sessions about the owner’s hidden keys. Questions 11 explicitly recommends the exception “for this slice.” Core §5.4 instead permits **any `write` holder**, without that boundary, to discover a hidden key’s existence.

**Failing trajectory:** in a shared scope, principal B can extend the registry but cannot satisfy the restriction tag on A’s key. B proposes its identifier. Refusal versus successful creation reveals whether A’s hidden key exists. The new general D3 sentence permits this, although the owner was presented a same-owner-session exception. The unqualified AC1/F3 statements also remain unreconciled with the exception.

**Bounded repair:** restrict the exception explicitly to the adopted single-owner slice and reconcile its invariant/test references. A broader exception requires an owner decision describing the cross-principal disclosure. Do not infer that decision from A10.

**Route:** D3 and the product owner. This blocks the core-and-annex package.

**SERIOUS CHALLENGE SC-D205-02 — High — B16’s non-retention promise conflicts with required retained plans.**

**Location:** D4 0.70 §9.2 “Request content,” §§5.2 and 9.6, R-43; annex R3; evidence Q4-6.

The new rule says the request input and vector are not retained after the request. Q4-6 strengthens this into a scan of every table, file and log expecting neither text nor vector. But the canonical `plan` contains protected `query_text`, `semantic_text` and alternatives; annex R3 requires recording the plan with the answer’s release. Stored plans are expressly encrypted under §9.6.

**Failing trajectory:** submit search text Q, embed it and release an answer. Retaining the required plan retains Q and fails §9.2/Q4-6. Removing Q to satisfy those provisions loses the required plan representation. Encryption does not make retained text unretained. An offered label subsequently committed as a registry label creates the same distinction between transient processing and canonical retention.

**Bounded repair:** return this conflict to the owner under D-205’s conflict rule. A narrow resolution would prohibit retaining the transient inference vector and extra inference copies, while expressly preserving canonical plans and deliberately committed labels under their ordinary lifecycle. Then rewrite Q4-6 to distinguish those stores. Alternatively, eliminating canonical query retention requires a D3 plan/provenance revision.

**Route:** D3’s plan-retention owner, D4 and the D-205 owner. This is not resolved by describing R-43 as an equivalent reading.

The requested decisions are:

| Subject | Decision | Meaning |
|---|---|---|
| **(a) D4 0.70, evidence 1.72 and bench plan 1.3** | **NO-PASS** | Replay, retention, state-transition and evidence defects below prevent ratification as written. |
| **(b) Core and retrieval annex 6.31** | **NO-PASS** | SC-D205-01 blocks the combined subject. The changed annex provisions themselves produced no separate blocking counterexample. |
| **(c) D2 1.15** | **PASS for the reviewed D2 revision** | The uncovered-population definition repairs the watermark conflict. This does not approve its siblings or authorize operating the unratified package. |

D-205 provides direction, not ratification. These decisions accept no implementation, assembled gate or deployment.

**Input binding and checks.** All filenames below are relative to `workplans/active/`. Every supplied hash was checked and matched, and the fourteen supplied files were checked again at closeout.

| File | Verified SHA-256 |
|---|---|
| `UPMS_Owner_Decision_Open_Rulings_2026-12-03.md` | `4f2ac490079a77ff57b24aed112ad0194bb55f70e71813a8866a6e62fb92ffb6` |
| `UPMS_Owner_Questions_25_2026-12-03.md` | `497f3789860e098109c3c1c45c00022d936d132ca4cd83187c372aae446ed6c4` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` | `afdc8708e41370e589e904dde298bd64267a7bf354125bcb79fac2e404db058a` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70_Change_History.md` | `c5ec3083d2bf36a3028bcf83293862fcac1da16ee8b5a9069f8211aeb0564851` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md` | `b29fce26fe159bd2b08a03667581a6740da4466daf37627e383b16afa6844702` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72_Change_History.md` | `66ac8b81566bf4e4dcf6ffd5038f21bca0318f3c39f5ca7a4b377f870b9e950a` |
| `UPMS_Architecture_Manual_Review_Candidate_6_31.md` | `7b963209f14a223ef2dddeca8927bcd38b7c025eb09a4baf7832640e96635709` |
| `UPMS_Architecture_Manual_Candidate_6_31_Change_History.md` | `36e8259932029a59510ad7123621de6149a16b4172a711bed769b5909cc8ddcb` |
| `UPMS_Architecture_Manual_Review_Candidate_6_31_Annex_Retrieval_Scale.md` | `479f2fdd1a9fa4a88c0aec70c9b71dec6993060b2c2550ecdf499b2485675aee` |
| `UPMS_Architecture_Manual_Candidate_6_31_Annex_Retrieval_Scale_Change_History.md` | `d7bd01ef622b66a87dfba12408c5154f5f17d8aab2b56a3f071701dfa29d96e9` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15.md` | `03e51b808eda3693cb7884dc93ae96c2798d3d1e9a57719cbbcf05bce871599a` |
| `UPMS_Retrieval_Method_D2_Candidate_1_15_Change_History.md` | `5189073cc8138da091c823480f3a34cafac00790ba8f18ea39343be5b85ef70f` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_3.md` | `6295d75a0c346a7653c38c88983702a38ddc108875ef59ad90087c43075e372b` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_3_Change_History.md` | `01e94ff87bba9dc729445e8a9092cd4e390348ea8bc930a02ddc697d45d43070` |

The local review request also matched its stated subject; its hash is `b5bea78f248bf0b2ea7eff10d9141f0fe465da72ce42d19bf44236f20f11df5c`.

The accepted baselines were bound through the ratification records, rather than their frozen “PROPOSED” status lines:

| Baseline file | Verified SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_69.md` | `0b4aa1f07119425b1ea6e6722d93df41a084844bdae70f9252a164ac4b1e06c5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_71.md` | `b18c1cdfc581bcf6e0239c93c3f32930c9df25fbccc9ac3297da0795b31c8f77` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |

The governing ratification records inspected were:

| Record | Verified SHA-256 |
|---|---|
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` | `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61` |
| `UPMS_Owner_Ratification_D4_0_69_Evidence_1_71_Increment_11d_2026-12-03.md` | `35336f6a949906bd21d1fe83e7726223d7127f5e60d6915b579ce4a2a0b83625` |

All six maps replayed byte for byte, with unique replacement occurrences: D4 **50 edits**, evidence **54**, core **9**, annex **9**, D2 **7**, bench **5**. This verifies edit accounting, not semantic correctness.

**F-D205-01 — High — Language-tag correction cannot be reconstructed from its recovery entry.**

**Location:** D4 §§12.3, 14.1–14.4; evidence Q4-5.

Section 12.3 adds a correction that preserves the event revision and changes one span’s language. Section 14.1 still permits only `replacement` or `retraction`, with target and optional replacement identities. It carries neither the corrected span nor its new tag. The keyed argument digest cannot reconstruct either.

**Failing trajectory:** archive E with tag `en`; acknowledge a correction of one span to `zh-Hans`; lose the newer canonical state while retaining the authenticated operation and decision; restore the earlier archive. The log establishes that a correction committed but cannot reconstruct its value. The implementation must lose an acknowledged correction, invent state, or leave the scope closed.

There is a second reconciliation problem: the generic correction barrier rejects representations of the old revision and regenerates from a replacement. A language correction has no replacement revision. Regenerated postings need a correction/version discriminator that distinguishes them from stale postings of that same event revision.

**Bounded repair:** specify the language-correction variant’s replayable span, tag and correction identity/order; retain attribution and history; define which representation generation the barrier invalidates. Add ordinary-restart and pre-correction-cut restore cases, including repeated corrections and subsequent detection.

Q4-5’s “matches under the corrected language only” is also too broad. D4 §9.1 deliberately analyzes Latin runs in Chinese spans with the English rule. Use explicit language filters and a fixture whose analyzer outputs discriminate stale versus corrected analysis.

**F-D205-02 — High — Q4-1 requires replay where the recovery contract requires containment.**

**Location:** evidence Q4-1; D4 §14.4 step 3 and §14.5’s undecided archive branch.

The oracle says a prefix ending after the operation entry applies the deletion whole. Presence of the entry establishes its existence, not its outcome.

**Failing trajectory:**

1. Take a canonical cut before the deletion’s transaction.
2. Append all parts and the operation entry.
3. Delay canonical commit and the decision.
4. Let the archive’s closure wait expire. It validly carries the entry as undecided.
5. Restore with no outcome row or decision available.

Section 14.4 requires `restore_unresolved` containment. Q4-1 instead demands application. A mutant that commits undecided restored operations can therefore satisfy the new oracle while violating the recovery contract.

**Bounded repair:** distinguish prefixes containing only orphan parts, an undecided operation, a committed operation and a void operation. Assert containment for the second. Ordinary-startup cases must separately cover surviving committed/void rows and failed rechecked preconditions. Include torn-part tails and replica lag explicitly.

I found no separate multipart safety counterexample in the specified append-before-entry and decision-before-acknowledgement rules. This finding concerns their acceptance oracle.

**F-D205-03 — High — The key-removal and payload-repair cases do not discriminate important named mutants.**

**Location:** Q4-2, Q4-3; D4 §§8.2, 14.3–14.5 and 15.

Q4-2 names “key removed before the live surfaces are purged” as a mutant, but observes the key only after purge. A mutant that removes it early and subsequently completes cleanup can pass. Its archive-mode trajectory also never exercises the newly required physical-table rewrite or WAL/base-copy classification.

Q4-3 runs the valid repair first, then the wrong-kit and wrong-digest attempts. Once the repair list is empty, a defective implementation that skips verification whenever there is nothing to repair can return unchanged state and satisfy the stated negative oracle.

**Bounded repair:**

- Pause purge at failed and unfinished surfaces and under an archive pin; assert that the required key remains available until the removal boundary.
- Add physical-backup cases observing old tuple/WAL residue, the rewrite boundary and which copies continue to hold completion. A logical-table scan cannot establish physical absence.
- Use fresh missing-payload state for each invalid repair attempt; assert the verification refusal as well as unchanged state.
- Exercise redacted originals and repair under containment, preserving all controls and serving restrictions.
- Arrange Q4-2’s old-archive restore before that archive is rotated away, or state that it is a separate branch.

These are evidence-design gaps, not observations that the implementation erases keys early or admits foreign payloads.

**F-D205-04 — High — Chunking evidence still asserts the superseded overlap and does not exercise the new long-rendering duty.**

**Location:** evidence CH-1, CH-3, X27 and C-9.4-5; D4 §§9.4 and 9.7; bench factor C0.

D4 and the bench now allow the smallest whole-character overlap covering **at least** 32 tokens. CH-1 and X27 still demand 32-token overlap. A character-safe overlap exceeding 32 can satisfy D4 and fail those oracles—the precise case B17 was meant to repair.

C-9.4-5 marks long-rendering windowing covered by CH-3, but CH-3 uses a short rendering. A mutant that truncates or emits one vector for an oversized rendering can pass its stated trajectory.

**Bounded repair:** reconcile CH-1/X27 with the revised maximum and overlap rule; add a character-boundary fixture that cannot realize exactly 32 tokens. Extend CH-3 with rendered text exceeding the maximum, independent expected ranges, and a query whose relevant material lies beyond the first window. Require explicit fixtures for the newly specified Markdown distinctions, rather than relying on the generic F-STRUCT description.

**F-D205-05 — High — The quota oracle chooses an unspecified partial outcome for a failed correction.**

**Location:** D4 §§12.3, 14.2 and 16; Q4-6; Owner Questions 11 §7.

Q4-6 requires the correction’s barrier to proceed while its replacement is refused with `quota_exceeded`. The cited earlier recommendation checks replacement bytes **before admission** and says retraction or redaction remains available to withhold the wrong text.

**Failing trajectory:** at quota, submit `correct{replacement: ...}`. One implementation rejects it before mutation. Another withholds the old revision, stores no replacement and returns an error. These differ materially in retained accessibility, history and retry behavior. Section 14.2 provides committed and void outcomes, not this unspecified partial correction.

**Bounded repair:** state the operation-level outcome. The bounded reading consistent with the cited recommendation is that a replacement correction fails admission atomically, while barrier-only operations remain available. If partial application is intended, it needs explicit control, receipt, history and replay semantics. Then make Q4-6 test that chosen contract.

**F-D205-06 — Medium — Three reconciliations remain incomplete.**

| Location | Concrete conflict or failing interpretation | Bounded repair |
|---|---|---|
| D4 §5.1/R-42 versus §5.2 `event` | The new rule says no occurrence time is stored, while the normative event schema still offers `stated_occurrence_time?`. Two implementations can accept/store or reject the same metadata. A7 expressly addresses valid-time filtering; the occurrence-time withdrawal needs a consistent contract. | Reconcile the schema and supported inputs, and explain the occurrence-time disposition separately. |
| D4 §5.1; evidence X7 and C-5.1-6; B24 | The token tuple still contains `scope set`, and C-5.1-6 still claims rejection of scope-set mismatch, while X7 deletes its discriminator on the premise that D4 has no such binding. | Specify whether the stored scope set constrains token use or is contextual metadata; align the inventory and test. Current permission rechecking does not answer that question. |
| D4 §2 versus §9.3, annex R6 and D2 §2 | Section 2 omits **used** from the published-segment definition. Published-but-not-used segments must not remove spans from a plan’s delta. | Use the same plan-bound definition throughout, including the selected tier/version and query view where needed. |

The delta issue is in D4’s abbreviated definition; it does not defeat D2 1.15’s corrected definition.

**F-D205-07 — Medium — The chunker remains insufficiently fixed for its byte-identical reference obligation.**

**Location:** D4 §9.7 items 2–4; CH-1; bench C0.

“At most 256 tokens” with the stated overlap does not uniquely determine version 1’s window ends. On a sufficiently long ASCII span, deterministic 128-token windows and deterministic maximal 256-token windows can both obey the stated maximum, character boundary and overlap requirements, yet produce different vectors under the same version identity. The requirement that repeated runs be deterministic does not choose between them.

The new underlined-heading import also requires replacing the single “heading line” model with a source-range rule: CommonMark setext headings can span multiple content lines plus their underline. That matters to regions, heading paths and original-byte coverage. [CommonMark 0.31.2, §4.3](https://spec.commonmark.org/0.31.2/#setext-headings)

**Bounded repair:** specify the window-end selection rule, suffix token-counting rule and progress condition; define heading regions from complete heading-node source ranges. Pin expected byte ranges for multiline setext headings and nested fences. Check compatibility with the incumbent before retaining its version identity; this read-only text review does not establish incumbent equivalence.

Bench 1.3 should also reconcile its new “Bound with D4 0.70” line with §1’s operative statement that it holds D4 0.40’s response contract fixed.

**Assessment of the requested attack surfaces.**

- **A1, multipart recovery:** parts precede their operation, authenticate, have no independent effect and require durability in enabled copies before the operation is appended. Interleaving does not by itself violate atomic application. Existing log-copy outages can still queue log-writing operations; A1 does not remove that stated availability cost. The defective restore oracle is F-D205-02.
- **A2, removing wrapped keys:** I found no documentary need to read a unit’s data key *after every live surface has genuinely completed purge*. Archive pins defer that boundary; earlier recovery cuts carry their own inventory; result records are separate deletion units; redaction replacements have new keys; segment/index/hub keys have separate lifecycles. Thus the simpler mechanism is plausible, but its equivalence is not established by Q4-2. It must remain an explicit alternative presented to the owner, not be called the adopted separate-store design.
- **Physical backups:** a real table rewrite is technically available, but carries locking and resource costs; ordinary vacuum is not the same mechanism. The PostgreSQL documentation distinguishes those behaviors. The candidate’s rule therefore needs evidence for the physical-copy boundary and workload compatibility, not merely a logical row scan. [PostgreSQL 16 VACUUM](https://www.postgresql.org/docs/16/sql-vacuum.html), [continuous archiving](https://www.postgresql.org/docs/16/continuous-archiving.html)
- **Erasure claims:** the candidate expressly withholds per-unit cryptographic-erasure claims. I did not treat the inventory label `destroyed` as evidence that all physical or outside copies are irrecoverable.
- **B1, delta:** set subtraction against the used, published, compatible coverage handles older gaps and append segments without making the lowest watermark force repeated full scans. A merge preserving that coverage union preserves the delta; another version’s coverage cannot fill its gaps. This supports the D2 PASS.
- **A5/A6/A8, retrieval and confidentiality:** task precedence is explicit within the accepted candidate-window boundary; eligible-only BM25 statistics avoid the hidden-statistics ordering defect; unavailable query embedding withholds absence; unembedded eligible spans remain disclosed as unprocessed. Per-entry tags resolve the segment-wide exclusion problem. These conclusions retain R5/T167’s resource-outcome qualification—no constant-time or identical-status guarantee is established.
- **A3/A4, restore and repair:** refusing to reconstruct a missing redaction replacement while purging the original is coherent with the revised T04/X12. Payload repair’s digest and tombstone conditions express the intended safety restriction; F-D205-03 prevents treating the supplied cases as sufficient evidence for its negative branches.
- **Other register rows:** the edits generally place the promised changes. The consequential departures or incomplete reconciliations are identified above. “Keep/as built” and the unreviewed audits were not used as behavioral authority.

Appendix B’s arithmetic is correct:

| Status | Count |
|---|---:|
| covered | 735 |
| structural | 32 |
| not-testable | 22 |
| later-slice | 3 |
| owner-blocked | 3 |
| partial | 3 |
| **Total** | **798** |

There are **798 distinct inventory identifiers**, including 36 `N-*` rows. Correct counts do not cure an incorrect oracle or an unexercised clause. As Appendix B itself says, these statuses describe designed evidence, not executed passes.

The inspected product-inspectability boundaries remain in D1 §11, core §17.2 and D4 §21. This review accepts no beyond-deliverable surface. A9’s removal of objection coverage is consistent with the stated slice boundary.

**Material findings and realized-results envelope.** The material findings are SC-D205-01–02 and F-D205-01–07. Their significance is unauthorized disclosure scope, irrecoverable acknowledged control state, contradictory retention and mutation outcomes, and acceptance cases capable of rejecting conforming behavior or passing broken behavior.

This work **prepared ratification evidence** and produced documentary observations: hashes, exact change-map replays and inventory counts. It also inspected author-reported historical observations where they explain the rulings. It ran **no database suite, daemon, recovery experiment, model, chunker or benchmark**, and reviewed no implementation in `.dev/wt*`. Historical timings, model similarities and implementation summaries were not independently reproduced. No files were edited, and no Git publication action was taken. This response is the complete record delivered for the user-designated saving step; it does not claim that I wrote that file.

**Variants.** Six candidate texts were compared with six predecessors. No empirical analysis, model, preprocessing or parameter variants were run or selected. The failure trajectories and mutants above are conceptual discriminators, not realized trials. Earlier author/reference-chunker search and tuning history was not reconstructed; no claim of independent empirical confirmation or complete variant accounting is made for it.

**Recorded-tension search.** I searched the local workplan index, active review/decision/ratification records, archived-workplan locators and semantic history using current and predecessor D1/D2 identities and anchors including F-39, F-43, F-44, F-46, F-49, SC-I9-01/02, SC-I10B-01–04, SC-I11A-01–03, SC-I14AR-C01, SC-I15B-01, SC-I16B-01/02, F621-01, F625-01 and F-D122-01. Targeted reading followed those searches; this was not a reread of all historical work.

The principal ruling records inspected were Owner Questions 10–16, whose hashes were:

| Record | SHA-256 |
|---|---|
| `UPMS_Owner_Questions_10_2026-11-23.md` | `6a8902de734e4a43436caa7009538ba6ce83b8bf14f36e4fa85951df2bcf1a4d` |
| `UPMS_Owner_Questions_11_2026-11-23.md` | `1f270b83486cbcd88e58ae025871dd9311201dca8e4c91786113a6516d85c84c` |
| `UPMS_Owner_Questions_12_2026-11-24.md` | `5c194b6d8bc8b80896e9525c87b36b0bcf5c497af08a81d0863c633335a2ed99` |
| `UPMS_Owner_Questions_13_2026-11-24.md` | `6ed2e5d1f3c56090cc888a3f4201d4385ce14356d3ea9527d1405700b8c17279` |
| `UPMS_Owner_Questions_14_2026-11-25.md` | `f9179a2281a12bcaaa9c5d84013d0845a2174942ea415759301ab365d17282c7` |
| `UPMS_Owner_Questions_15_2026-11-25.md` | `540cf51b56b8a92cae1c878d5b35a2479fac407e9a9e05a77af689e889092c6d` |
| `UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` |

The following entries remain distinguished rather than flattened into “closed”:

| Record/binding and native asserter | Recorded entries and this revision’s proposed applicability assessment |
|---|---|
| Questions 10 §§1–2; increment-9 reviews; Astra and Claude findings against D2’s delta/cost meaning and D3/D4 cadence | Previously open conflicting-delta and unconditional-cadence challenges; D-205 adopts revision direction. **Applicable:** D2/annex wording addresses them; D4’s abbreviated definition and cadence evidence still need reconciliation. No implementation closure inferred. |
| Questions 16 §§1–11; original Astra findings and Claude’s subsequent records; D2 §6, D1 F-46 and D3/D4 retrieval | Ordering, absence, valid-time and per-entry-tag questions were open; D-205 adopts direction. **Applicable:** most documentary repairs are present, with the exceptions in this review. Resource-side-channel limits remain. |
| Questions 11–13; findings attributed to Sol, Astra and Claude; recovery, deletion and key custody | Pending-key completion, missing redaction replacement, disable preconditions and correction-quota disputes were carried to the owner. **Applicable:** this package proposes resolutions; A2 remains an alternative mechanism and the quota oracle remains ambiguous. |
| Questions 15 §1, Claude reporting observed label similarities; D4’s 0.85 key-offer threshold | Recorded noisy-pair observation; provisional calibration recommended and adopted by B14. **Applicable to later calibration**, not evidence that D2 retrieval or a new threshold is qualified. |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md`, Claude/Opus 5.5, hash `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` | **Open**, single-host synthetic capture timings, bound to D4 0.48 §§8.2–8.3 and core 6.29 latency qualification. **Review-required for the affected language-processing descendants**; no performance closure supplied here. |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md`, Astra, hash `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` | SC618-02/SC619-01 recorded closed through cost/cap repairs; F625-01 owner-decided editorial debt. **Unchanged by the delta definition.** |
| Same ledger, F621-01, and later annex/evidence entries | Older ledger says **open**; later T148/T167 text and evidence record documentary reconciliation, without an executed pass. **Applicable:** retain the same-resource-outcome qualification in new confidentiality cases. |
| Same ledger, TE-R11, TE-R17, V4-12 and V4-15; D1 propagation and integration boundaries | Recorded **open** domain/integration obligations. **Outside this bounded retrieval/recovery edit**, not closed or globally inapplicable. D1 predecessor-label debt F-D122-01 also remains carried. |
| Evidence 1.72 change map, attributed Sol finding SC-I16C1-01 | Joint-cost correction attributed to increment 16c-1. The revised expectation agrees with inspected D2 §§2 and 10.1; **no judgment of the in-progress implementation or its realized results**. |

These applicability assessments are mine, **AI/Astra, proposed until considered in the revision’s acceptance**. They do not change the findings’ native statuses. No additional defect in accepted D1’s scientific meaning was established.

The live GitHub issue query failed to connect to `api.github.com`; current native issues were therefore not refreshed. Private correspondence and the excluded worktrees/raw audit material were not searched. Those are explicit coverage limits, not evidence of absence.

