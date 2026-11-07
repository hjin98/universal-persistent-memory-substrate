# UPMS R-19 and R-20 Item-Level Closure (Astra)

**Reviewer and asserter:** Astra, `gpt-6-astra`, OpenAI family, in the Codex CLI.  
**Date:** 7 November 2026.  
**Repository:** branch `upms-candidate-6-d1-formulation`, HEAD `6729066e92998803f252710e3f8323a6aab94837`.  
**Governing method:** SSDP 7.2.1; no task-specific `protocol_version` assigned.

## Input identities and reading limits

The request’s hash was checked first with `sha256sum`. All seven hashes it binds were then checked before substantive review. **Every hash matched.** The request and seven inputs were checked again before completing this record; they remained unchanged. No file was created, edited, renamed or deleted. No Git command that writes was run.

In the following table, repository filenames are relative to `workplans/active/`, except `AGENTS.md`.

| Alias | File read | SHA-256 |
| --- | --- | --- |
| Request | `UPMS_Review_Request_R19_R20_Item_Closure.md` | `9265ff8b1898450d4b64eba45d66d54f405b12c3a32db29ef1c859b4ff6fefab` |
| Q62 | `UPMS_Candidate_6_2_Same_Family_Review.md` | `255bf6a844f8b17caaf39eed531156d1aa600efcb2dbbdb9a16b2909a24742b9` |
| Q64 | `UPMS_Candidate_6_4_Independent_Review.md` | `82941db24d9213921e03b6732d4101d4a58984891bd109d6da53fc4de645d5b6` |
| Ledger | `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| C | `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| R | `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| A | `UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md` | `ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e` |
| D1 | `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| Q61 | `UPMS_Candidate_6_1_Same_Family_Review.md` | `f1ff9606f256f60a39394d7eb6e0485f0d137f1cda740fffb81fdcbe2d942592` |
| Ratification-5 | `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| Ratification-6 | `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| Decisions-3 | `UPMS_Owner_Decisions_2026-11-03.md` | `c1455f6f11246f697d68be7a449472f28209826146bcf4940a761dcae7ebb79e` |
| Decisions-4 | `UPMS_Owner_Decisions_6_4_Review_2026-11-04.md` | `20144a3a92753313d1163378c3bdf338509a0910962bdb44fd38f458104c9671` |
| Checking | `UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Checking.md` | `e507f9bb72f018e48fe0582ac8a4b22d8a5b8175d787c57a268db2a1de127e51` |
| Slice4 | `UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Slice_4.md` | `f328d51e4e1422cf603b2059fcb9795e01720832ea858d32df34b2fe6bd5c5c7` |
| Repository instructions | `AGENTS.md` | `a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb` |

The additional Q61 hash matches the hash Q62 §0 binds. The decision-record hashes also match their bindings in C §1.1. Checking and Slice4 were hashed as supplemental documentary inputs; neither is accepted-current under Ratification-5 §3.

The following local workflow and memory files were also read or searched:

| File | SHA-256 | Coverage |
| --- | --- | --- |
| `/home/samjin/.codex/skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` | Full |
| `/home/samjin/.codex/skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` | Full |
| `/home/samjin/.codex/skills/software-design/references/abstraction-and-concretization.md` | `0decccf3d35c25de5bdbb286fe03e058523ef9a2e8127324e3029b851a3dddc6` | Full |
| `/home/samjin/.codex/memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` | Keyword matches identifying the earlier 6.4 review only; no closure conclusion relies on memory |

**Parts read and not read:**

- Request, `AGENTS.md`, both ratifications, Decisions-4, A and Slice4 were read in full.
- Q61: §§3.6–3.7 and heading/search matches. Other findings were not substantively rereviewed.
- Q62: opening and §0, §§3.6–3.7, §§5–6, and selected surrounding excerpts/search matches. No full-review claim.
- Q64: §4.2 and §7, with heading/search matches elsewhere. Its other findings were not independently re-adjudicated here.
- Ledger: §2.3 and §§4–5, with heading/search matches elsewhere.
- C: focused reading of §1; §§4.4, 5.3, 5.7–5.9, 5.11, 6.1–6.2, 6.9–6.10, 7.4–7.9, 9.3, 9.7–9.8, 9.10–9.14, 10.5, 12.4, 14, 15.2, 16–18 and Appendices A–B; selected schema, invariant and test rows in §§4.3, 5.4, 15 and 15.1; full-file keyword searches. Unlisted sections were not read continuously.
- D1: Definition 2.5 and nearby excerpts; F-8; Definition 6.0 and the route-status table; §§6.3–6.5, §7, §10.3, §11 and Appendix B; selected additional search matches. The remaining formulation, including the retrieval formulation in §16, was not reviewed in full.
- R: opening, R1–R3 and R17–R18; heading inventory elsewhere. R4–R16 were not substantively reviewed.
- Decisions-3: relevant portions of §§2–4, particularly D-39, D-42 and D-45.
- Checking: heading inventory, status, §5.9, §9.13a and the acceptance-test table, with selected search matches. Its detailed screening and adapter contracts were not reviewed.
- No change-history companion was read as proof of repair. The historical C6.1 and C6.2 manuals, D2 method, D4/evidence specifications, runtime evidence, SCIRE sources and external issue systems were not reviewed. References to them do not imply verification.

## 1. Scope, provenance and decision rule

**No new SERIOUS CHALLENGE is established within this bounded review.** The remaining failures below concern completion of simplification and documentary dispositions, not a demonstrated failure of the accepted runtime architecture.

There is a source-location error in the request: **R-19 a–m and the nine numbered R-20 recommendations originate in Q61 §§3.6–3.7.** Q62 §5 inherits them and summarizes their status; it does not reproduce their individual wording. I therefore followed Q62’s hash-bound reference to Q61. Q62 §3.7 supplies further simplification recommendations, which are also accounted for below.

Accepted authority comes from the ratifications, not from the manuals’ pre-ratification status lines:

- Ratification-5 §1 binds D1 1.20.
- Ratification-6 §1 binds C and retains R and A. Its compatibility paragraph expressly says references to core 6.21 are read as references to core 6.25.
- Ratification-5 §3 expressly excludes Checking and Slice4 from ratification.

**Closed** means operative text resolves the item. **Owner-decided** means a named accepted choice disposes of it, including a deferral or a reasoned retention; it does not mean the deferred mechanism was proved correct. **Open** means some requested change or explicit disposition remains absent. Proposed dispositions in this record do not close themselves.

This review is outside the Claude author/reviewer family. It is not blind: I read the supplied findings and prior OpenAI-family ledger. It does not supply a new model-family check on that ledger, and shared OpenAI-family blind spots remain possible.

## 2. R-19: all thirteen subitems

The source quotations below are from **Q61 §3.6, R-19**.

| Item | Source defect, quoted | Status against accepted text |
| --- | --- | --- |
| a | `"its four conditions hold"; §9.10 lists five (stale since candidate 6)` | **closed.** The operative exception containing the erroneous count is gone. C §15, E3 now prohibits admission from the listed derived inputs and says: “§9.10 defers the judgment-basis contract, D-39”. C §9.10 states: “A judgment whose basis cites another judgment is not effective”. There is no current four-versus-five condition contract to reconcile. |
| b | `"T01–T103", "T65–T103"; T104–T107 exist` | **closed.** C §15.2 replaces a terminating numeric range with: “Every applicable scenario of the bound core and annex inventories runs separately and passes before any comparative study of the same slice is reported”. C §16 explicitly includes “T104–T106” in Slice 3 and “T107” in Slice 1a-team. A contains T104–T106; C §15.1 contains T107. C Appendix A routes the old change-map appendices to history and states: “It is change history, not architecture.” Historical ranges are not current test-selection authority. |
| c | `Lists T70 and T99, both anonymous-objection cases, though anonymity is unavailable before Slice 3 (§7.8, D-42).` / `Gate 2 cannot run them` | **closed.** C §16 assigns “T70, T99” to Slice 3, not Slice 2. A §7.8 states: “Until Slice 3 qualifies this contract, anonymity is unavailable”. Both cases appear in A’s acceptance-test table. |
| d | `T03 requires an `input_deleted` review obligation at 1a-core; review obligations arrive in Slice 2 (§5.12, TE-08)` | **closed.** C §15.1, T03 now distinguishes “shows "input deleted" (part a, Slice 1a-core)” from “gets an `input_deleted` review obligation (part b, Slice 2)”. C §16 assigns those parts accordingly. C §15, DL1’s first-slice cell reads: “1a-core; markers 1a-team; obligations 2”. |
| e | `"unresolved, whatever its handling (D1 F-5)"; F-5 is self-resolution` | **closed.** C §5.11 now says: “An objection without a resolution is **unresolved**, whatever its handling (D1 Definition 2.5, P3).” Both cited owners exist; D1 Definition 2.5 defines `unresolved(O)` by absence of a resolution, independently of handling. |
| f | `Target list omits "resolution", which F-4 and C6.1 §5.11 use` | **closed.** D1 Definition 2.5’s target list explicitly includes “an applicability condition, a resolution, another relation”. C §5.11 likewise includes `resolution` in the schema. |
| g | `Chair appointment is SCIRE's in §4.4 and a core check in §14.2 and T88 (R-10)` | **closed.** The accepted text separates appointment authority from integrity checks. C §4.4 assigns “requesting and appointing a review chair” to SCIRE. C §14.2 permits a person chair “only by appointment through the front end that opened the review, under its policy”. A §7.8 states: “Conflict and appointment checks are **core functions**”. A T88 refuses a person chair appointed by another front end. These are complementary responsibilities, not competing appointing authorities. |
| h | `"Archive" means the canonical corpus, while §2 defines Archive as the curator-moved tier (Codex §5.3 asked to separate the two)` | **closed.** C §10.5’s figure now labels the base “Canonical records: events (original text), claims and statements”. C §10.5.1’s “Canonical records” row separately says: “the archive tier (§12.2) is reachable from here”. The two specifically identified surfaces no longer use “Archive” for the entire corpus. |
| i | `"A narrative that drops the live alternative: flagged"; after SC-TE03 the guarantee is the mandatory list, and the flag is a cue` | **closed.** D1 §10.3, case 8 now reads: “A narrative that drops the live alternative: the mandatory list still shows it; the omission flag is only a cue”. C §10.5.1 agrees: “This list, not screening, is what keeps dissent visible.” |
| j | `"Candidate 6 §17.2 repeats this marking"` | **closed.** D1 §11 now says: “Architecture candidate 6.21 §17.2 repeats this marking.” Ratification-6 §1 expressly rebinds citations of core 6.21 to core 6.25 while retaining section numbers. C §17.2 exists and refers to D1 §11 as the owner of the list. Thus the operative citation resolves, despite the frozen D1 wording retaining 6.21. |
| k | `Condition 1 requires *every* cited judgment to be admitted, fresh and head; condition 5 says only `current` entries count for admission` | **owner-decided — D-39.** Decisions-3 §3 states: “Judgment on judgment is deferred” and “Revisit, with `current` dependencies only, if the Slice 2 demonstration shows assessors need it”. C §9.10 and D1 §6.5 retain only the deferral and the rule that such a judgment is not effective. This disposes of the first-product obligation; it does **not** certify the historical five-condition proposal. Reopening it requires a fresh consistency review. |
| l | `§4.4: "the back end itself blocks nothing"; §6.9 refuses on applicable-set change (R-04)` | **closed.** C §4.4 now says: “It never refuses a decision for policy reasons, nor because an objection exists or arrived late”. C §6.9 says: “The core never refuses because an objection exists or arrived”. It separately preserves conflicts on changed expected basis revisions or signatures. The late-objection delta is derived and does not veto commit; T100 agrees. |
| m | `Decision status (`reported`, `recorded`, `validated`), deletion markers and the participant-visible anonymous-review records are product inspectability surfaces not listed or marked` | **closed.** D1 §11 explicitly lists decision status, “deletion and withdrawal markers” and “the participant-visible fields of anonymous-review records”, under “beyond the requested deliverable”. C §17.2 incorporates that list and says: “Technical review cannot accept any of these on the owner's behalf.” Ratification-5 §3 likewise excludes acceptance of these beyond-deliverable surfaces. Closure here is of the missing marking, not product authorization to build them. |

**R-19 count:** 12 closed; 1 owner-decided; 0 open.  
**R-19 whole-finding closure: PASS**, with D-39’s deferral preserved.

## 3. R-20: distinct recommendations and operative dispositions

Q61 §3.7 contains nine numbered recommendations. Items 1 and 7 contain separable recommendations, so they receive separate rows. Q62 §3.7’s refinements are mapped afterward; its additional recommendations receive their own rows.

### 3.1 Recommendations originating in Q61

| Item | Source recommendation, quoted | Status, evidence and disposition |
| --- | --- | --- |
| 1a | “§9.10's full contract, T94 and E3's conditional clause.” / “Keep one paragraph naming D1 §6.5 and this candidate's hash as the proposal to revisit.” | **closed.** C §9.10 is now one paragraph identifying the governing D1 effectiveness rule and the historical C6.1 §9.10 proposal by SHA-256. D1 §6.5 independently preserves its proposal by hash. C §15.1, T94 says: “Retired with §9.10's contract (D-39); T109 covers a judgment citing a judgment”. E3 contains the deferral, not the old conditional admission exception. |
| 1b | “Consider removing `judgment_basis[]` from the Judgment schema too: a field with no semantics while deferred invites D4 to give it some.” | **closed.** C §5.3’s schema has no such field. C §9.10 expressly says: “the Judgment schema carries no `judgment_basis[]` field meanwhile”. |
| 2 | “The "critic's own agent principal" assistance route (C61-6).” / “Keeping only the temporary review-service session removes the overseer-link sealing, agent-scope placement and persistent-memory leaks (SC-R3 A and B).” | **closed.** A §7.8 permits “Only a temporary session of the review service that has no persistent scope and ends with the review round.” It states that the core refuses sealed submission and review-package release “to any session of an agent principal”. A T105 tests both refusal and the temporary-session path. This closes the requested route removal, not every anonymity risk. |
| 3 | “Channel assessment text deferred by D-45 (D1 Definition 7.2, F-41a, the track-record paragraph of C6.1 §9.13, T82). Move it to a deferred annex so it is not reviewed as current text each round.” | **closed.** D1 §7 redirects Definition 7.2 and F-41a to Appendix B, whose opening says: “Kept so the meaning is ready when channel assessment is built; not current text.” C §9.13 redirects channel track records to Checking §9.13a, which says: “Not current text; kept for the slice that builds channel assessment.” T82 is in Checking, and C §16 assigns it to Slice 4. Decisions-3 §3, D-45 supplies the deferral. |
| 4 | “`reported` and `recorded`.” / “One non-validated status, labeled with the result of each integrity check, gives the same information.” | **owner-decided — retention in ratified C §6.9.** The accepted text explicitly declines the merger: “`reported` and `recorded` stay distinct: whether the decider entered a decision themself is the authority distinction SC-TE05 asked for.” It also gives them different checks: “Checks 2 and 4 apply to `recorded` and `validated` decisions”; a reported decision instead carries the check-2 label and may lack exposure. Ratification-6 §1 accepts this exact core. This is an express retained distinction with a reason, not an inferred endorsement of an author’s change history. |
| 5 | “Check 3 as a refusal becomes a label (R-07).” | **closed.** C §6.9 check 3 requires the label “sole uninstrumented backing” and says: “The core does not refuse it; SCIRE's finalization rule decides”. C §15.1, T79 requires the decision to be “committed and labeled”. |
| 6 | “`applicable_at_decision`, if derived (R-08).” | **closed.** C §6.9 states: “The applicable set at a decision is derived as "as held then" at the decision's position under the pinned projection version (§9.9); it is not stored separately”. Q62’s related concern about a replacement stored delta is also resolved: C §6.9 says the delta is “derived at read”, “never stored”, and “never touches the decision revision”. T100 requires objections during signing to “change neither the decision revision nor any signature”. |
| 7a | “SE1 and TE-15 overlap almost entirely; merge them.” | **closed.** C §15, TE-15 reads: “Merged into SE1 (R-20)”. SE1 identifies the single sealing-guarantee owner in A §7.8. |
| 7b | “§4.4's bullet list restates TE-01 to TE-15; cite them instead.” | **open.** C §4.4 still introduces “Back-end invariants a front end relies on” followed by six substantive bullets. Its anonymous-objection bullet also repeats material from D1 F-8 and C §5.11, the residual Q62 §3.7 item 4 identifies. **Bounded repair, regular D3:** replace the introductory sentence and six bullets with: “The back-end invariants a front end relies on are TE-01 to TE-14 and SE1 (§15). Objection semantics are owned by D1 F-3 to F-8; their back-end realization is specified in §§5.11, 6.9 and 9.9.” Check that those owners preserve every removed constraint. No new product-owner choice is needed for faithful deduplication. |
| 7c | “§7.7's anonymity row restates §7.8.” | **closed.** The row now routes to “the sealing and independence rules of SE1 (annex §7.8)”. SE1, in turn, says what a result may depend on “is stated once, in annex §7.8”. The remaining short threat-table summary is a route to the owner, not a second detailed sealing contract. |
| 8 | “Slice 3 and 4 machinery (§5.7–§5.9 statement language, §9.7–§9.8 screening and adapters, §10.5.3–§10.5.4 consolidation and narrative economics) could move to slice annexes bound by hash, leaving the Gate 0 to Slice 2 core reviewable at about half the size. Persisted narratives are already conditional on E2.” | **open, substantially implemented.** C §§5.7–5.8 and 9.7–9.8 are annex stubs. C §5.9 moves concept-level rules; §10.5.3 says “Overlay notes, consolidation and their rules are Slice 4 and are in the Slice 4 annex”; §10.5.4 moves the model-maintenance budget. C §15.2 preserves the E2 condition. However, the accepted package identifies Checking and Slice4 by filename without binding their bytes by hash; Ratification-5 §3 expressly does not ratify them. Q62’s stronger request to remove retrieval-language rules and all routing also needs an explicit disposition because current Slice 1a uses those capabilities. **Regular D3 repair/disposition:** add the two hash bindings and retain their Gate 3/Gate 4 review status; explicitly decline moving the early-slice language and routing contracts. Exact proposed text is below. |
| 9 | “Appendix A.1 to A.7 and the moot rows of §18.2 are change history, not architecture. After acceptance they belong in a review record or `history/SEMANTIC_EVOLUTION.md`.” | **open for the continuing history-removal recommendation.** The specifically named old appendices and moot table rows have left the operating text: C Appendix A calls its external material “change history, not architecture”, and §18.2 mainly routes decision records. But Q62 §3.7 items 3 and 9 extend this recommendation to drafting chronology, and Decisions-4 §2, **D-85**, directs that “the core's drafting history in §1 and §18 is cut to bindings”. C §1 still contains the long “Revision 6.18 and its files” chronology through 6.25; §18.3 recounts repairs across those revisions. **Regular D3 repair under D-85:** preserve that chronology in a new versioned history companion and replace those narrative blocks with the precise history bindings, retaining live scope, authority, open obligations and decisions. The old-location cleanup is established; the broader accepted simplification is incomplete. |

### 3.2 Additional recommendations in Q62 §3.7

| Item | Source recommendation, quoted | Status, evidence and disposition |
| --- | --- | --- |
| S6 | “The `Rebind` transition (§6.10). It "records re-examination" and changes nothing; it is a handling state ("re-examined against revision n"), not a lifecycle row. Fold it into handling.” | **owner-decided — D-94 and its accepted realization.** The premise no longer holds. C §6.10’s Rebind row now “makes the successor, or another record that restates a withdrawn target, the objection's target and keeps the earlier one in its target history”. D1 Definition 2.5 defines that history and the latest target; C §18.2’s D-94 row explicitly preserves carry/rebind history. Folding this into handling would conceal a target-binding change. Retain the transition under that accepted decision. |
| S8 | “§9.3, about 650 words, repeats §6.2 and §7.6 on project-memory admission. One statement of the ancestry rule and one of the epoch rule suffice; the flag-investigation paragraph can be two sentences.” | **open as an undisposed compression recommendation.** C §9.3 remains the detailed owner of epoch advancement, ancestry rejection, commit freshness and read freshness. It states: “The epoch comparison is the safety condition; the reassessment queue is only liveness.” C §6.2 is a short lifecycle summary referring to §9.3; §7.6 specifies the default ruleset and separates scientific standing. **Recommended explicit disposition, regular D3:** “Decline further compression solely to meet the historical word estimate. Section 9.3 owns epoch advancement, assessment ancestry and commit/read freshness; §§6.2 and 7.6 are lifecycle and ruleset summaries. Preserve those distinct contracts and remove only literal duplication.” This recommendation is not itself an adopted disposition. |
| S10 | “§12.4 "Honest claims" duplicates D2 and DL2; keep the invariant rows.” | **open as an undisposed removal recommendation.** C §12.4 retains “Honest claims”. It includes more than the acceptance summaries: “Unknown dependency coverage contains the affected scope and prevents an unqualified completion claim”, and the purge controller’s access is “neither recall nor model processing”. C §15 invariants D2 and DL2 summarize deletion reporting and payload-free survivors. **Recommended explicit disposition, regular D3:** “Decline wholesale removal of §12.4’s completion-reporting contract. Keep its operational requirements with the lifecycle owner; keep D2 and DL2 as acceptance summaries. Deduplicate only after every operational requirement has an explicit surviving owner.” Here D2 denotes the core’s deletion invariant, not the numerical-method domain. |
| S11 | “Not recommended: merging `reported` and `recorded` (the author's reason stands); removing the "disputed" row (needed, with F62-01 fixed).” | **closed for retaining the disputed row;** the decision-status distinction is covered by item 4. D1 §6.1 retains `disputed`: “effective positive and effective negative assessments of the route coexist; both are listed, and neither is chosen”. C §5.3 also prevents another assessor from replacing a judgment by treating their assessment as “a concurrent head, never a replacement”. |

### 3.3 Coverage of every Q62 §3.7 recommendation

This mapping prevents the inherited R-20 numbering from hiding the supplied source’s later recommendations.

| Q62 §3.7 item | Disposition location |
| --- | --- |
| 1: move Slice 4 overview machinery and defaults | R-20 item 8. Consolidation, maintenance and defaults moved; early projection and routing contracts remain. |
| 2: reduce natural-language core to three bullets | R-20 item 8. Concept-level material moved; explicit disposition of retained early-slice retrieval and pilot-language rules remains required. |
| 3: move historical §18.2–§18.3 material | R-20 item 9. Old tables moved; renewed drafting chronology remains. |
| 4: remove repeated D-36/D-37/D-38 prose | R-20 item 7b. |
| 5: make the threat row cite SE1 | R-20 item 7c. |
| 6: fold Rebind into handling | S6. |
| 7: derive `late_objections[]` | R-20 item 6. |
| 8: compress freshness/admission prose | S8. |
| 9: remove §1’s drafting chronology | R-20 item 9. The literal old paragraph is gone, but the same history pattern has returned and D-85 remains applicable. |
| 10: remove “Honest claims” | S10. |
| 11: retain useful decision and disputed-status distinctions | R-20 item 4 and S11. |

### 3.4 Concrete text for item 8’s residual disposition

The following is **proposed**, for a new revision or disposition record; it was not written into any file:

> The deferred checking annex is `UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Checking.md`, SHA-256 `e507f9bb72f018e48fe0582ac8a4b22d8a5b8175d787c57a268db2a1de127e51`. The deferred Slice 4 annex is `UPMS_Architecture_Manual_Review_Candidate_6_3_Annex_Slice_4.md`, SHA-256 `f328d51e4e1422cf603b2059fcb9795e01720832ea858d32df34b2fe6bd5c5c7`. These bindings identify proposals for review before Gate 3 and Gate 4 respectively; they do not ratify either annex.
>
> Retain the record-level language and retrieval contracts in §5.9 and the deterministic projection, assembly and routing contracts in §10.5 that earlier slices require. Concept-level language processing remains in the checking annex; consolidation and model-maintenance economics remain in the Slice 4 annex. Decline the further relocation of early-slice contracts proposed in the 6.2 review §3.7 items 1–2.

The early-slice basis is explicit: C §16 requires “scoped lexical and hybrid recall across pilot languages” and overview projections in Slice 1a-core. R R2 retains lexical lookup under a versioned analyzer, and R R17 puts the initial retrieval machinery in Slice 1a-core. Keeping these contracts accessible is therefore supported by accepted scope.

Hash identification and a reasoned refusal of unnecessary editorial relocation are regular D3 work. Ratifying the deferred annexes, weakening early-slice behavior or changing their delivery gates would require the owning acceptance process.

## 4. Counts and decisions

A parent recommendation remains open when any constituent recommendation is open. Counts distinguish the source’s nine numbered R-20 recommendations from the expanded rows; repeated recommendations are not counted twice.

| Set | Closed | Owner-decided | Open | Total | Whole-finding decision |
| --- | ---: | ---: | ---: | ---: | --- |
| R-19 a–m | 12 | 1 | 0 | 13 | **PASS** |
| R-20: nine source-numbered recommendations, including Q62 refinements | 5 | 1 | 3 | 9 | **NO-PASS** |
| R-20: distinct rows in §§3.1–3.2, including additional Q62 recommendations | 9 | 2 | 5 | 16 | **NO-PASS** |

The open R-20 parent recommendations are **7, 8 and 9**. The expanded open rows are **7b, 8, 9, S8 and S10**.

For the supplied ledger, this record supports changing **R-19 from open to whole-finding closure established**, recording D-39’s deferral explicitly. **R-20 remains open**, now with item-level evidence and bounded residual dispositions instead of an undifferentiated evidence gap. No ledger file was changed.

No new product choice is needed to prepare the proposed editorial repairs or regular D3 dispositions. An accepted manual revision still follows its normal review and ratification process; this review neither performs that acceptance nor treats a proposed disposition as already decided.

## 5. Evidence and limits

This is documentary closure evidence. I checked the original obligations against current operative clauses, schema fields, invariant rows, scenario definitions, slice assignments and ratification boundaries. I used prior review dispositions as claims to investigate, not proof that repairs succeeded.

The bounded challenge pass distinguished:

- nomination authority from core appointment checks;
- integrity conflicts from objection-based vetoes;
- deletion labels from later review obligations;
- deferred judgment semantics from a repaired judgment-on-judgment mechanism;
- inspectability marking from authorization to build the marked surface;
- mechanism removal from a recommendation merely awaiting editorial disposition.

The tension search was limited to the named source reviews, their inherited R-19/R-20 rows, the supplied closure ledger, the read decision records and relevant accepted-text passages. Other findings in those reviews, external issue systems and the complete D1/D2 evidence history were not reconciled. This is not an unqualified acceptance review of D1, D2 or the architecture as a whole.

No runtime, test suite, model experiment, scientific dataset or realized scientific result was executed or assessed. No measured reliability, leakage resistance, performance or implementation readiness follows. No experimental variants were selected. Product inspectability surfaces marked beyond the deliverable remain subject to their owner’s acceptance.

**R-19 passes item-level closure; R-20 does not. Gate 0 and implementation qualification are unchanged.**

