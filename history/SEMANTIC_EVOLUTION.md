# UPMS Semantic Evolution History

This file preserves concise reasons for material semantic changes to UPMS that ordinary Git chronology cannot explain economically. It is historical context, not current authority. Current normative truth lives in the accepted owners; until an architecture manual is accepted, the records in `workplans/` carry the design lineage.

Each entry names the previous semantics, the replacement, the triggering evidence or rationale, the affected surfaces and the disposition.

---

## 2026-11-02 — Theory–evidence memory; SCIRE as front end (owner decisions D-20 to D-25; proposed)

- **Previous:**
  - UPMS held general context and logistics. Scientific argument belonged to a separate SCIRE system (SCIRE owner decisions D-A and D-D).
  - Candidate 5 certified none of what it recorded and needed no D1 parent.
  - Its security was sized for an operational environment, including instrumented-runtime information flow, release-segment access inheritance (D-6) and owner-confirmed publication.
  - Retention was time-based (for example, raw sources after 180 days).
- **Replacement (proposed):**
  - UPMS becomes one theory–evidence memory: evidence (what was acknowledged) and theory (what was believed, analyzed and argued) on one record model with three axes (provenance, content, standing).
  - SCIRE becomes the front end that runs the discussion process; UPMS is its memory engine.
  - SSDS stays outside, referenced only; its mechanisms may be borrowed.
  - Security is reduced to what open science needs: provenance, source classes, data-never-instructions, quarantine, attribution integrity and simple scopes, with an opt-in strict profile.
  - Retention follows importance and relevance: recommended-retention flags, an archive tier, and deletion only on explicit request.
- **Trigger:** the owner's conversation of 2 November 2026, answering the integration questions raised after the SCIRE v0.4 re-review.
- **Affected:**
  - `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md`;
  - the next manual candidate (candidate 5 §§1.4, 5, 7, 8, 10.5, 12, 14.2, 16 and 18.2, per the proposal's §13.3);
  - the SCIRE repository's proposals, which become inputs.
- **Disposition:**
  - D-20 to D-25 are owner decisions.
  - The proposal applying them is unreviewed and unaccepted.
  - Candidate 5 stays frozen as an input, and its independent review is not requested (D-23).

## 2026-11-03 — Works ranked, persons never; scope of the first product (owner decisions D-26 to D-30)

- **Previous:** the theory–evidence proposal left five questions to the owner. It would have shown a person's assessed claims on request as a per-person track record.
- **Replacement:**
  - D-26: source assessment ranks works, never persons, because ranking people introduces politics. No score, ordering or track record is computed over a person's works taken together.
  - D-27: no strict profile in the first product.
  - D-28: four access rights (read, write, curate, manage).
  - D-29: any curator of a scope confirms archival.
  - D-30: project memory first, the theory layer second.
- **Trigger:** the owner's answers in conversation on 3 November 2026.
- **Affected:** `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` §0.2, §6.4, §8, §9.1, §12 (TE-13), §14, §15 and §17. The proposal was edited in place before any review bound it.
- **Disposition:** owner decisions; the proposal stays unreviewed.

## 2026-11-03 — A person's track record, conservatively (owner decision D-31, superseding D-26)

- **Previous:** D-26 banned ranking persons. Only works were assessed, and nothing was computed over a person's works together.
- **Replacement:**
  - Works and precise arguments are still assessed one by one.
  - A person's track record may be built from those assessments, as a record of past tendency that can change with subject, context, time and incentives. It is not a ranking of the person.
  - The proposal makes it conditional (per subject, context and period, with declared incentives), never a single score, "insufficient record" when evidence is thin, on request rather than proactive, disputable by the person, and never a source of standing for a new work.
- **Trigger:** the owner reconsidered on 3 November 2026. A person's acts are more complicated than a score, but a record built from their works is useful. "Do this conservatively, and don't over-claim on someone who you don't know well."
- **Affected:** `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` §0.2, §6.4, §12 (TE-13), §15 and §17. Candidate 5's non-goal "no person reputation" is narrowed to "no single person score".
- **Disposition:** owner decision; D-26 stays in the record as superseded; the proposal stays unreviewed.

## 2026-11-03 — Judge work, never score people (owner decision D-32, superseding D-31)

- **Previous:** D-31 allowed a conditional, conservative per-person track record (counts of outcomes per subject and period, shown on request).
- **Replacement:**
  - People are never scored, ranked or labeled. There is no person-level output of any kind: no score, rank, rating, track record, tendency, outcome count or label.
  - Authorship is never an input to a work's assessment, source assessment or retrieval ranking.
  - No view aggregates works by author to compare or characterize authors, and synthesis must not characterize a person's reliability, competence or motives.
  - Works and precise arguments are judged one by one, attribution stays on every record, and non-person channels may still be assessed.
- **Trigger:** the owner's clarification on 3 November 2026. The focus is the work, not the person. Reputations can be consequential to a person's life and career, and this is an area of sensitivity: "The most conservative solution is simply don't score them… We are dealing with real people here."
- **Affected:** `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` §0.2, §6.4, §12 (TE-13), §15 and §17. Candidate 5's non-goal "no person reputation" is restored and extended.
- **Disposition:** owner decision; D-26 and D-31 stay in the record as superseded; the proposal stays unreviewed.

## 2026-11-03 — D-32 confirmed; anonymous and blinded review with a neutral judge (owner decisions D-33, D-34)

- **Previous:**
  - D-32 had been recorded but not yet confirmed.
  - The proposal had no review modes. Every critique was attributed openly, and no one was named to hold anonymous identities.
- **Replacement:**
  - **D-32 confirmed, with two clarifications.** The owner's reasoning: in human debate, a critic of a person stakes their own reputation and can be rebutted, while a system or agent stakes nothing and over-simplifies, which damages its neutrality. So only humans judge people, as signed, attributed claims linked to replies, and there is no track-record view.
  - **D-33.** Critiques and rebuttals of works may be open, single-blind or double-blind. An anonymous critique is a record, not authority, and is judged on its argument. Claims about people and AI critiques are never anonymous. Identity is sealed, not unknown: it is used for conflict checks and independence accounting. Anonymous personal attacks are blocked and returned to their writer for revision (de-escalation), never unmasked.
  - **D-34.** A neutral judge holds the sealed identities: an agent, or an assigned role with no conflict of interest. It was first called the review editor and renamed at the owner's request, because this is not a journal.
- **Trigger:** the owner's discussion on 3 November 2026, drawing on peer-review practice. On abuse: "the correct action is de-escalation instead… a revealed name there would likely cause personal escalation."
- **Affected:** `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` §0.2, §6.4, new §7.1, §12 (TE-15), §15 and §17.
- **Disposition:** owner decisions; the proposal stays unreviewed.

## 2026-11-03 — The chair as the general discussion role (owner decision D-34, revised)

- **Previous:**
  - D-34 named a review editor, then a judge, as a neutral role existing only for anonymous review.
  - SCIRE v0.4 had a separate meeting facilitator.
- **Replacement:**
  - Discussion is open and spontaneous by default, and anonymity is a reserved choice.
  - The **chair** is the general discussion role: it organizes and orchestrates the discussion, manages its direction, takes views from all sides, summarizes, and runs anonymous critique when needed. It absorbs the facilitator.
  - Steering is not deciding, and the chair's summaries are attributed, labeled synthesis.
  - When the chair has a conflict with an anonymous critique (author, close collaborator, or PI of the work), the seal and any blocking for that critique pass to a conflict-free agent. This preserves D-34's requirement of a neutral, conflict-free holder of identities.
- **Trigger:** the owner's request on 3 November 2026 for a more appropriate name than "judge", and the clarification that the role is "basically like a chair in the discussion room".
- **Affected:** `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` §0.2, §7, §7.1, §15 and §17.
- **Disposition:** owner decision; the proposal stays unreviewed. The SCIRE front-end specification will define the chair in full.

## 2026-11-03 — Reserved review chair, separate from facilitation (owner decision D-34, revised again)

- **Previous:** one "chair" both ran discussions and held the sealed identities for anonymous critique. When it had a conflict, the seal passed to an agent.
- **Replacement:**
  - Ordinary discussion is open, decentralized cross-review in which the PI's arguments are reviewed like anyone's, with no central reviewer and no anonymity.
  - An optional **facilitator** (SCIRE's existing role) organizes, steers and summarizes, holds no seal and decides nothing.
  - A **review chair** is appointed only when anonymity or blinded review is needed. It is a neutral agent, or a third-party person, who has not participated in the discussion and has no stake in it, and it holds the sealed identities for that review.
  - The conflict hand-off rule is no longer needed, because the review chair has no stake by definition.
- **Trigger:** the owner's observation on 3 November 2026 that the PI's arguments need review too, so a discussion chair cannot be the neutral party. "Let's just reserve this function only when it is needed."
- **Affected:** `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` §0.2, §7, §7.1, §15 and §17.
- **Disposition:** owner decision; the proposal stays unreviewed.

## 2026-11-03 — Review-chair appointment; anonymous objections never block (owner decisions D-35, D-36)

- **Previous:**
  - The proposal said a review chair is appointed when someone needs anonymity, but not by whom.
  - An anonymous objection was subject to SCIRE's ordinary objection rule, so it could block a decision.
- **Replacement:**
  - **D-35.** Any participant may ask for a review chair, and posting anonymously counts as asking. By default the system appoints a fresh agent. A person serves only by explicit assignment from a participant with the manage right on the discussion's scope.
  - **D-36.** Anonymous objections inform but never block a decision, finalization or publication. They are shown with everything they apply to. A critic who later signs makes the objection an ordinary one from then on.
- **Trigger:** the owner's answers on 3 November 2026. A fresh agent is always available; a human chair needs explicit assignment by someone with administrator permission; an anonymous critic likely has little or no stake, so should not block progress.
- **Affected:** `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` §0.1, §0.2, §7.1, §12 (TE-15), §15 and §17. The objection rule itself is SCIRE front-end policy, and its specification must reflect D-36.
- **Disposition:** owner decisions; the proposal stays unreviewed. It keeps the label v0.1 and is frozen at its current hash for review.

## 2026-11-03 — Candidate 6 and the D1 theory–evidence formulation (proposed)

- **Previous:** candidate 5 had no D1 parent. Deletion propagated along inherited access requirements (D-6). The proposal left candidate 5 §§11, 12, 13 and 15 unreconciled and judgment on judgment open.
- **Replacement (proposed, unreviewed):**
  - A D1 formulation (`UPMS_Theory_Evidence_Formulation_D1_Candidate_1.md`) defines the meaning of the theory–evidence records, standing as a read-time report with no aggregate verdict, and a one-hop applicable set of objections from a decision's cited basis.
  - Candidate 6 (`UPMS_Architecture_Manual_Review_Candidate_6.md`) applies D-20 to D-36 to candidate 5. Deleting a source purges UPMS-derived representations but not records people wrote from it, which get review obligations; an erasure creates deletion obligations for their owners instead of deleting them.
  - Two repairs of the proposal's text: a curator's deletion of another's objection, judgment or dissent leaves an attributed marker (SC-61); everything an anonymous-role session causes is sealed, so release records cannot unmask a critic (SC-62).
  - After Codex's outside-family review of the proposal (NO-PASS) arrived during drafting: standing reads premises only through their effective judgments, so support needs no fixed point; decisions are reported, recorded or validated, and only validated ones make a position current; dissent is kept visible by deterministic mandatory lists, not by screening; an anonymous objection is read as never a procedural veto, though an independently verified invalidity still counts; anonymity is unavailable until its contract is qualified.
  - Judgment on judgment stays open as a proposed contract; candidate 5's rule governs until the owner decides.
- **Trigger:** the owner's request on 3 November 2026 to draft candidate 6 and the D1 formulation (proposal §14 step 2), and the Codex review of the proposal that arrived during drafting.
- **Affected:** the two new files; the review request `UPMS_Review_Request_Candidate_6.md`; `workplans/README.md`, which now also indexes the Codex review.
- **Disposition:** proposals only. The repairs and the deletion semantics need the owner's confirmation and a reviewer outside the Claude family. Candidate 5 and the proposal are unchanged.

## 2026-11-03 — Candidate 6.1 and D1 formulation 1.1 (proposed)

- **Previous:** candidate 6 counted independence between anonymous and signed records from sealed attribution, returned a failed conflict check's reason class, masked critic counts that per-critic pseudonyms already revealed, let `content` judgment-basis entries count without going stale, and named no owner for a scope's decision policy.
- **Replacement (proposed, unreviewed):**
  - Nothing a reader sees depends on sealed attribution: analyst independence between an anonymous and an attributed record, or across reviews, is "not established", and a conflict on sealed grounds shows as an ordinary decline.
  - Signing attributes every record under the critic's pseudonym in the review. Only the critic's own agent, or a temporary review-service session, may assist an anonymous critic.
  - A scope names its decision-policy owner, and only that front end can write `validated` decisions there.
  - Only `current` judgment-basis entries count. Assessments of channels and their track records move to a later slice.
  - De-attribution of derived statements is proposed. The author's recommendation is recorded on every open owner decision.
- **Trigger:** the owner's request to re-read the Codex review against candidate 6's body text, and then to add recommendations before drafting.
- **Affected:** the two new files; the review request `UPMS_Review_Request_Candidate_6_1.md`, which supersedes the unsent one for candidate 6; `workplans/README.md`. Candidate 6's word count was also corrected (about 40,600 words, not 37,900).
- **Disposition:** proposals only. The recommendations decide nothing; the owner decides, and a reviewer outside the Claude family reviews. Candidate 6 and D1 candidate 1 are unchanged.

## 2026-11-03 — Owner decisions D-37 to D-46

- **Previous:** D-36's reading, operator custody, erasure propagation, when anonymous review arrives, the first-product boundary, de-attribution, channel assessment and judgment on judgment were open or proposed, with the author's recommendations in candidate 6.1 §18.2 and §18.3.
- **Replacement:**
  - **D-37:** D-36 is read narrowly: no veto, but an independently established invalidity changes standing.
  - **D-38:** SCIRE's basis statement addresses every unresolved applicable objection.
  - **D-39:** judgment on judgment is deferred.
  - **D-40:** the operator-custody residual is accepted and disclosed to contributors.
  - **D-41:** erasure creates obligations, with an administrator fallback.
  - **D-42:** anonymous review arrives in Slice 3.
  - **D-43:** restricted material is excluded, with the creator's attestation.
  - **D-44:** de-attribution applies to derived representations.
  - **D-45:** channel assessment is deferred.
  - **D-46:** the SC-61 and SC-62 repairs are the chosen direction.
  - Confirmed: D-1, D-4, D-8, D-9, D-16, D-18, D-19 and the recency rule.
- **Trigger:** the owner accepted the recommendations ("Yes I accept the recommendations, proceed.").
- **Affected:** `workplans/active/UPMS_Owner_Decisions_2026-11-03.md`, bound to candidate 6.1 and D1 candidate 1.1 by hash. The texts fold the decisions in at their next revision.
- **Disposition:** owner decisions. Neither text is accepted. A same-family review was requested because the outside-family reviewer is unavailable for now; it cannot substitute for the independent review Gate 0 needs.

## 2026-11-03 — Candidate 6.2 and D1 formulation 1.2 (proposed)

- **Previous:** a same-family review found that, in candidate 6.1:
  - revising a claim resolved every objection to it;
  - "assessed-sound" depended on candidate 5's project-memory freshness, so no route could ever be sound;
  - sealing could leak through sessions, placement, edges, assignment and lifecycle acts;
  - any objector could block a joint decision at commit;
  - restore could lose revocations, access records and deletion markers.

  A same-family check found that the candidate 5 reconciliation (A.3) had dropped or misdescribed several candidate 5 properties still needed.
- **Replacement (proposed, unreviewed):**
  - Objections are carried to a revised target and stay unresolved.
  - Scientific standing uses its own effectiveness: latest in its line, in its validity interval, on a current target, with no wall-clock bound. Disagreement shows as "disputed".
  - The anonymous role is a distinct session type, and only a temporary review-service session may assist a critic.
  - The core never refuses a decision because an objection exists; late objections travel as a delta. A validated decision is current only once every required signature is in.
  - A recovery log holds every restrictive and sealing control, and restore applies it before serving.
  - Records that outlive deletion carry no payload. UPMS-derived representations carry their inputs' restriction tags.
  - The manual is split into a core, an anonymous-review annex, a checking annex and a change history.
  - Owner decisions D-47 to D-56 (the owner's "Draft on these", 3 November 2026) are folded in. D-49 amends D-9 as confirmed; D-48 bounds D-39's reach to judgments citing judgments.
- **Trigger:** the same-family review of 6.1 and the reconciliation check, run because the outside-family reviewer is unavailable for now.
- **Affected:** the six new files; `workplans/README.md`.
- **Disposition:** proposals only. Neither check is independent, and the repairs are unreviewed. Candidate 6.1 and D1 1.1 are unchanged.

## 2026-11-03 — Mathematical support: owner decisions D-57 to D-62 and first drafts (proposed)

- **Previous:** mathematics was text. D1 1.2 excluded general theorem proving and had no meaning for models, derivations, symbols or checks.
- **Replacement (proposed, unreviewed):**
  - **Owner decisions:**
    - D-57: models and derivations first, pure mathematics later;
    - D-58: Lean as the default formal system, in the pure-mathematics package;
    - D-59: LaTeX;
    - D-60: checking and computation run as tools of an extended SCIRE, not in the memory;
    - D-61: agents formalize and humans inspect, with briefs that direct attention, and end-to-end inspection by a designated verifier as the robust route.
  - **D1 formulation for models and derivations:**
    - notation is not meaning, so bindings are required;
    - dimensional checks are cues;
    - conditions and approximation orders travel with results;
    - tool checks are relative evidence, and numerical exploration only suggests;
    - check, fidelity and inspection coverage are separate;
    - verifiers are designated by project rule, never assessed (D-32);
    - a brief ranks but never omits, and showing it is exposure, not inspection.
  - **D3 mathematics annex**, with six core hooks to absorb at the next core revision.
  - **SCIRE extension proposal**, in the SCIRE repository.
- **Trigger:** the owner's request for native mathematical support and their answers on 3 November 2026.
- **Affected:** the four new files; the 6.2 review request (a note that the annex is not under review); `workplans/README.md`.
- **Disposition:** proposals and owner decisions. The 6.2 core is unchanged; the hooks wait for its next revision.

## 2026-11-03 — Candidate 6.3 and D1 1.3: the 6.2 same-family review and owner decisions D-63 to D-70 (proposed)

- **Previous:** in 6.2 and D1 1.2:
  - retracting or deleting a target resolved its objections as `superseded`;
  - the route-status table had no status for a valid step on an unestablished premise;
  - any assessor could supersede another's judgment, and anonymous sessions could submit judgments;
  - the anonymous annex homed every record in a sealed area, contradicting objection homing;
  - restore could silently lose objections, and the recovery log could not prove it was the latest;
  - the late-objection delta was stored on an immutable revision.
- **Replacement (proposed, unreviewed):**
  - withdrawal leaves objections unresolved and live (D-63);
  - a total status table with "premises not established", defined compatibility and cross-scope premises (D-69), and discharged hypotheses excluded from premises (D-70);
  - supersession by the same assessor only, and no anonymous judgments (D-64);
  - published anonymous records homed normally with sealed authorship, operational records in a sealed area outside scope permissions;
  - dissent in the recovery log, a synchronous off-site log copy and a disclosed restore gap (D-65);
  - a derived delta; front-end registration shown (D-66); the front end and transport in the sealing TCB (D-67); closed-review obligations to curators (D-68).
  - The mathematics hooks are absorbed, with a seventh (H7) allowing the annex's record kinds. History, concept-level language rules and consolidation moved out of the core.
- **Trigger:** a same-family review of 6.2 by Claude Fable 5.1, NO-PASS (`UPMS_Candidate_6_2_Same_Family_Review.md`); the owner accepted the author's recommendations ("Proceed with your recommendation").
- **Affected:** the ten new files listed in `workplans/README.md`.
- **Disposition:** proposals and owner decisions. The review is not independent and the repairs are unreviewed. The 6.2 files are unchanged.

## 2026-11-03 — Mathematics package revised: owner decisions D-71 to D-78; candidate 6.4, D1 1.4 and mathematics D1 1.1 (proposed)

- **Previous:** in the mathematics package and core 6.3:
  - a tool-backed step stayed sound after its rendering was found to diverge;
  - open assumptions and model relations could never be established, so no derivation from a model was ever sound;
  - discharge was a set difference, so a side-branch use of a hypothesis could vanish;
  - agents could record inspections and clear their own renderings from the brief;
  - no ruleset covered fidelity or inspection judgments.
- **Replacement (proposed, unreviewed):**
  - carried conditions instead of premises for open hypotheses and model relations (D-71);
  - path-scoped discharge, checked at commit and listed (D-72);
  - only humans inspect, and agent or author fidelity is labeled and never clears the mandatory list (D-73);
  - a divergence triggers review (D-74);
  - designation guards (D-75), parsing and dimensional screening in a later slice (D-76), tool registration as an operator act (D-77), and same-family checking agents allowed with a label (D-78);
  - renderings, bindings and tool checks as objection targets; the inquiry ruleset covers fidelity and inspection; models folded into symbol contexts; "verified in full" as a derivation property.
- **Trigger:** a same-family review of the mathematics package by Claude Fable 5.1, NO-PASS (`UPMS_Mathematics_Package_Same_Family_Review.md`); the owner accepted the author's recommendations ("Accept, draft it").
- **Affected:** the new files listed in `workplans/README.md`; the SCIRE extension proposal v0.2 in the SCIRE repository.
- **Disposition:** proposals and owner decisions. The review is not independent and the repairs are unreviewed. The 6.3 files and mathematics D1 candidate 1 are unchanged.

## 2026-11-04 — Candidate 6.5 and D1 1.5 after the first outside-family review (proposed)

- **Previous:** D1 1.4 and core 6.4 listed objection endpoints in two places that disagreed, promised that nothing released depends on sealed attribution, checked objection audiences only at creation, counted any usable route as support, let one favorable comparability judgment settle compatibility, and relied on an unenforced ban on citing withdrawn records.
- **Replacement (proposed, unreviewed):**
  - one applicability definition in D1 F-6, reaching cited tool checks, renderings and the originals of sharing copies (D-85);
  - a conflict-based appointment refusal as the one disclosed fact that may depend on sealed attribution, warned of before anonymous writing (D-79);
  - a coverage statement on every projection whose reader could miss an objection, independent of whether one exists, and a rebind audience check (D-80);
  - support by direction, with separate supporting and adverse predicates (D-81); "compatibility disputed" (D-82); citable, labeled withdrawn records (D-83);
  - recovery-log payload erasure, restore closure and outage behavior, keeping D-65 (D-84);
  - change history moved out of the D1 and core texts (D-85).
- **Trigger:** the independent review of D1 1.4 and candidate 6.4 by Codex, OpenAI GPT-6 family, NO-PASS (`workplans/active/UPMS_Candidate_6_4_Independent_Review.md`); the owner accepted the author's recommendations ("Proceed with youre recommendation").
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals and owner decisions; the repairs are unreviewed. The 6.4 files, D1 1.4 and the 6.3 anonymous-review annex are unchanged.

## 2026-11-05 — Candidate 6.6 and D1 1.6 after the second outside-family review (proposed)

- **Previous:** D1 1.5 and core 6.5 kept a decision's objections as held at commit plus those reached at the read position, so a later objection to an endpoint dropped out when the assessment citing it was replaced; followed one step of sharing copies; computed the coverage statement over the basis only, not the endpoints applicability reaches, and ignored record-level restriction tags, lineage exclusions and retired objection homes; checked rebinds against registration rather than current readers; required a share-time audience check that could not be existence-independent; and left relation target shapes open.
- **Replacement (proposed, unreviewed):**
  - one reliance footprint in D1 F-6, over every assessment effective from a decision's commit to the read and the full chain of sharing originals, from which both applicability and coverage are derived; a decision's set only grows (D-86);
  - coverage over that footprint by configuration alone, with lineage exclusions and retired homes triggering it, and objections that carry no restriction tags of their own (D-87);
  - sharing labeled with a shared-copy statement instead of guarded, amending D-80, and rebinds checked against current readers (D-88);
  - fixed target shapes per relation kind (D-89);
  - more drafting history moved out of both texts (D-85 continued).
- **Trigger:** the independent review of D1 1.5 and candidate 6.5 by Codex, OpenAI GPT family, the same reviewer as the 6.4 review, NO-PASS (`workplans/active/UPMS_Candidate_6_5_Independent_Review.md`); the owner accepted the author's recommendations ("Proceed").
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals and owner decisions; the repairs are unreviewed. The 6.5 files, D1 1.5 and anonymous-review annex 6.5 are unchanged.

## 2026-11-05 — Candidate 6.7 and D1 1.7 after the third outside-family review (proposed; decisions pending)

- **Previous:** D1 1.6 and core 6.6 tested coverage only over the reliance footprint, while applicability also follows disputes of resolutions, which could be homed elsewhere; selected objections by their current target, so a rebind dropped an objection from decisions on the earlier target; and defined the late-objection delta against a baseline that ended before the decision's commit.
- **Replacement (proposed, unreviewed; three rules depend on decisions the owner has not made):**
  - resolutions and their disputes homed among the resolved objection's possible homes, with no restriction tags of their own (D-90, pending);
  - append-only objection bindings: an objection applies through every target it has been bound to (D-91, pending);
  - the existence of an objection stated as not confidential, as a first-product limitation (D-92, pending);
  - the delta's evaluation baseline derived from the policy result's basis and position;
  - earlier predecessors and reviews moved out of the inputs tables.
- **Trigger:** the independent review of D1 1.6 and candidate 6.6 by Codex, OpenAI GPT family, the same reviewer as the 6.4 and 6.5 reviews, NO-PASS (`workplans/active/UPMS_Candidate_6_6_Independent_Review.md`); the owner delegated the revision and review cycle to the author, keeping judgment questions for the end.
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals; D-90 to D-92 await the owner. The 6.6 files and D1 1.6 are unchanged.

## 2026-11-05 — Candidate 6.8 and D1 1.8 after the fourth outside-family review (proposed; decisions pending)

- **Previous:** D1 1.7 and core 6.7 homed resolutions and disputes by the resolved objection's homes, which a chain of registrations defeated; called any relation with clean use history an independent confirmation, even a refutation; gave each objection one global resolution, so settling it for a successor settled it for earlier revisions; and promised that every target reader sees every objection's existence.
- **Replacement (proposed, unreviewed; rules marked pending depend on decisions the owner has not made):**
  - transitive possible homes, resolutions homed by the bindings they resolve, and the induction that makes footprint coverage sufficient stated once in core §5.11 (D-90 amended, pending);
  - an independent test separated from an independent confirmation, which needs a confirming kind and an effective positive assessment;
  - resolution and withdrawal per binding (D-93, pending);
  - objection existence not promised confidential, disclosure left to the access rules (D-92 amended, pending).
- **Trigger:** the independent review of D1 1.7 and candidate 6.7 by Codex, OpenAI GPT family, the same reviewer as the 6.4 to 6.6 reviews, NO-PASS (`workplans/active/UPMS_Candidate_6_7_Independent_Review.md`), under the owner's delegation of the review cycle.
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals; D-90 to D-93 await the owner. The 6.7 files and D1 1.7 are unchanged.

## 2026-11-05 — Candidate 6.9 and D1 1.9: the simplified objection model (proposed)

- **Previous:** D1 1.8 and core 6.8 propagated objections through transitive objection-home registrations, append-only bindings and per-binding resolution, and five reviews in a row found failures where those mechanisms met; Definition 5.3 also let missing provenance pass as independence.
- **Replacement (proposed, unreviewed):** the owner's simplified first-product model (D-94): objections live in the target's home scope or a registered review scope, which registers none of its own; a carry or rebind keeps the earlier target in a target history; one resolution, labeled with the target it assessed, settles an objection everywhere; a resolution and its disputes live in the home of what they resolve or dispute, so the whole chain sits in one scope. D-92 (objection existence not promised confidential) and D-95 (late delta by identity) decided; Definition 5.3 requires recorded provenance.
- **Trigger:** the independent review of D1 1.8 and candidate 6.8 by Codex, NO-PASS (`workplans/active/UPMS_Candidate_6_8_Independent_Review.md`); the owner's answers "Simplify the scope" and "2. Accept. 3-6 Proceed with your recommendation."
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals; the author's D-90, D-91 and D-93 are superseded. The 6.8 files and D1 1.8 are unchanged.

## 2026-11-05 — Candidate 6.10 and D1 1.10 after the first Gemini-family review (proposed; D-97 pending)

- **Previous:** D1 1.9 and core 6.9 settled an objection everywhere once resolved, so a resolution assessing a revised claim left the earlier, refuted revision showing sound support; travel selected only unresolved or disputed objections, so the "resolved at" label could not appear; a disputed resolution never stopped being disputed; and cross-scope rebinding was promised where the homing rule forbade it.
- **Replacement (proposed, unreviewed):** one resolution closes an objection's workflow everywhere, but for standing it settles the objection only for the target it assessed (D-97, pending); travel selects objections "open for" a footprint record, with the label; a resolution is disputed only while a dispute of it is open; cross-scope rebinding stated as possible only through a shared review scope.
- **Trigger:** the independent review of D1 1.9 and candidate 6.9 by Gemini 3.8 Flash, the first by a Gemini-family model, NO-PASS (`workplans/active/UPMS_Candidate_6_9_Independent_Review.md`), under the owner's delegation of the review cycle.
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals; D-97 awaits the owner. The 6.9 files and D1 1.9 are unchanged.

## 2026-11-05 — Candidate 6.11 and D1 1.11: one objection test (proposed; D-97 pending)

- **Previous:** D1 1.10 and core 6.10 judged an objection "open for" a record, but a dispute, which applies to a claim only through the resolution it disputes, stayed open for the claim forever once resolved; F-7, SCIRE's objection rule, the route rule in F-6 and the mandatory lists used different tests.
- **Replacement (proposed, unreviewed):** "applies through" and "open in" a view, defined once in D1 Definition 2.5, with a dispute applying through the resolution it disputes; every consumer uses that one test; settled objections leave decision lists and stay in history.
- **Trigger:** the second Gemini-family review, NO-PASS (`workplans/active/UPMS_Candidate_6_10_Independent_Review.md`), under the owner's delegation of the review cycle.
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals; D-97 awaits the owner. The 6.10 files and D1 1.10 are unchanged.

## 2026-11-05 — Candidate 6.12 and D1 1.12: owner decisions D-97 to D-99 (proposed texts)

- **Previous:** D1 1.11 and core 6.11 said both that an anonymous objection marks a route challenged and that route status changes only through attributed judgments; Definition 5.3 could label a relation an independent test of a claim it does not target; and a premise whose supporting judgment cited a source event and no route made its step circular, because the circularity rule was vacuously true for an empty set of cited routes. D-97 was pending.
- **Replacement (proposed, unreviewed):** D-97 decided in amended form; D-98: an anonymous objection marks routes challenged like any objection and supplies no assessment, nothing being refused because of it; D-99: a supporting judgment may cite an applicable event directly as a terminal basis, a basis that cites nothing is rootless and establishes nothing, and a step is circular only when a premise's grounded support depends on the step's conclusion; the independent-test labels apply only to a relation's own targets.
- **Trigger:** the Codex cross-check of D1 1.11 and candidate 6.11, NO-PASS (`workplans/active/UPMS_Candidate_6_11_Codex_Cross_Check.md`), which overturned the Gemini PASS; the owner's answer "Accept all three".
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** the decisions are the owner's; the texts are proposals. The 6.11 files, D1 1.11 and annex 6.5 are unchanged.

## 2026-11-05 — Candidate 6.13 and D1 1.13: rooted support (proposed)

- **Previous:** D1 1.12 counted any supporting judgment that cited a route as grounded, so two claims supporting only each other could give a step sound support with no event behind it; an event-backed judgment under an incompatible condition could clear a cycle; an empty set of effective assessments made a route `broken`; and "nothing is refused" overstated D-98.
- **Replacement (proposed, unreviewed):** a premise is established only when eligible supporting judgments, compatible with the step that uses them at every depth, root it in an applicable event or evidence relation without passing through the step's conclusion; it is circular when it is not so rooted and its eligible support reaches the conclusion, and otherwise without a root; `broken` needs at least one effective assessment; no decision is refused because of an objection.
- **Trigger:** the Codex review of D1 1.12 and candidate 6.12, NO-PASS (`workplans/active/UPMS_Candidate_6_12_Independent_Review.md`), under the owner's delegation of the review cycle.
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals within owner decisions D-97 to D-99. The 6.12 files, D1 1.12 and annex 6.6 are unchanged.

## 2026-11-05 — Candidate 6.14 and D1 1.14: root witnesses (owner decision D-100; proposed texts)

- **Previous:** D1 1.13 rooted a premise through any cited step whose premises were rooted, so a step with no premises, assessed by nobody, rooted its conclusion with no event behind it and could clear a cycle; rooting ignored whether the steps on the way were valid; a premise identical to the conclusion was not counted as reaching it.
- **Replacement (proposed, unreviewed):** owner decision D-100. A premise is established only by a finite root witness: eligible supporting judgments and steps with an effective positive inference assessment and no negative one, each meeting the conditions of the step it supports, ending at an applicable event, at an evidence relation not judged unusable, or at a valid step with no premises left. A conclusion rooted only in such a valid argument holds under its carried conditions and is labeled "rooted in a valid argument, not in an event". Circularity stays actual dependence, now including a premise that is the conclusion itself.
- **Trigger:** the Codex review of D1 1.13 and candidate 6.13, NO-PASS (`workplans/active/UPMS_Candidate_6_13_Independent_Review.md`), which asked the owner how conditional arguments meet F-25; the owner's answer "Adopt the rule".
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** the decision is the owner's; the texts are proposals. The 6.13 files, D1 1.13 and annex 6.7 are unchanged.

## 2026-11-05 — Candidate 6.15 and D1 1.15: conditions stop at their discharge (proposed)

- **Previous:** D1 1.14 required every step of a root witness to meet the conditions of the step it supports, with no allowance for discharge, so a valid proof that introduced a hypothesis, reached an intermediate conclusion under it and then discharged it could not support an unconditional step, against D-70 and D-72.
- **Replacement (proposed, unreviewed):** a step's context is its stated conditions, its conclusion's carried conditions and the hypotheses it discharges; what serves a step is checked against that context, so a condition travels until a step discharges it, and a hypothesis used on a bypass branch stays a carried condition.
- **Trigger:** the Codex review of D1 1.14 and candidate 6.14, NO-PASS (`workplans/active/UPMS_Candidate_6_14_Independent_Review.md`), under the owner's delegation of the review cycle.
- **Affected:** the new files listed in `workplans/README.md`.
- **Disposition:** proposals within owner decision D-100, correcting the author's first completion of it. The 6.14 files and D1 1.14 are unchanged.

## 2026-11-05 — D1 1.16 and core 6.17 with annex 6.7 ratified (accepted-current)

- **Previous:** no UPMS D1 or architecture text was accepted-current; every manual in `workplans/active/` was a proposal or review candidate.
- **Replacement:** the product owner ratified D1 1.16, core 6.17 and anonymous-review annex 6.7 at their hashes after Codex passed them for Gate 0 entry (reviews of 6.15 to 6.17). Core 6.17 and D1 1.16 are editorial revisions of 6.16 and 1.15, which moved history into their change histories.
- **Trigger:** the owner's answer "Ratify them" (`workplans/active/UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md`).
- **Affected:** `AGENTS.md` (authority statement), `workplans/README.md`.
- **Disposition:** Gate 0 is not passed; the checking, Slice 4 and mathematics texts and the proposal are not ratified; the ratified files are frozen and keep their pre-ratification status lines.

## 2026-11-05 — Retrieval at scale: D2 opened, D3 adequacy challenged (direction only)

- **Previous:** the ratified core sized memory at a 10 GiB pilot envelope with requalification beyond it, left partitioning, index structures and filtering to D4, and needed no D2 parent (core 6.17 §1.4, §10.1, §14.2; D1 1.16 §9).
- **Replacement (direction, no text yet):** memory is designed for GB to TB; a complete fidelity plane is separated from a rebuildable serving plane; retrieval rests on a deterministic tiered index in which approximate methods only add candidates; ingestion and query compilation share one translation layer that annotates and never replaces text; cost is spent by value and every loss is declared.
- **Trigger:** the owner's requirement that "the system must separate memory fidelity (record completeness) and I/O efficiency and accuracy" at archival size, and decisions D-101 to D-116 (`workplans/active/UPMS_Owner_Decisions_Retrieval_Translation_Economy_2026-11-05.md`).
- **Affected:** `workplans/README.md`; the design note of the same date.
- **Disposition:** a SERIOUS CHALLENGE to core 6.17's adequacy is routed to D3, with a D1 addendum and a new D2; D1 1.16, core 6.17 and annex 6.7 stay accepted-current until ratified successors replace them.

## 2026-11-05 — Retrieval direction revised after outside critique (direction only)

- **Previous:** design note revision 1 treated an exactly evaluated predicate as a complete answer, promised a cheap exact discovery map, and combined content deduplication with key destruction.
- **Replacement (direction, no text yet):** exact checks (source, eligibility, predicate) are reported apart from fallible judgments of fidelity, relevance and support; the discovery map starts from cheap qualified summaries; content is deduplicated only within an independently deletable unit; coverage never counts hidden records; reference-only reuse needs shown availability, with refetch always allowed (design note revision 3).
- **Trigger:** three Codex critiques (revision 1 and 2: REVISE BEFORE DRAFTING; revision 3: SOUND TO DRAFT FROM) and owner decisions D-117 to D-120.
- **Affected:** `workplans/README.md`; the retrieval decision records, notes, requests and critiques of this date.
- **Disposition:** the D1 addendum, D2 candidate and core revision are to be drafted from revision 3; no ratified text changed.

## 2026-11-05 — Retrieval texts drafted and passed for Gate 0 entry (not ratified)

- **Previous:** the retrieval direction existed only as design note revision 3; the ratified core 6.17 had no governed design beyond its pilot envelope, and no D2 text existed.
- **Replacement (proposed, unratified):** D1 1.20 adds §16, the meaning of an answer from memory, and opens D2 for retrieval only; D2 1.3 states the pruning guarantee, separate budgets for engine time, internal tokens and returned context, the processing schedule, translation-error measurement and an evaluation that counts every known error and charges shortfalls against one jointly reachable count per request; core 6.21 adds the retrieval-and-scale annex.
- **Trigger:** owner's request "Start drafting" and four Codex review rounds (6.18 to 6.21), the last giving PASS for Gate 0 entry for all three texts.
- **Affected:** `workplans/README.md`; the candidate, change-history, request and review files of 6.18 to 6.21.
- **Disposition:** awaiting the owner's ratification; D1 1.16, core 6.17 and annex 6.7 stay accepted-current until then.

## 2026-11-05 — D1 1.20, D2 1.3 and core 6.21 with its annexes ratified (accepted-current)

- **Previous:** accepted-current authority was D1 1.16 and core 6.17 with anonymous-review annex 6.7; no D2 text existed, and the core had no governed design beyond its pilot envelope.
- **Replacement:** the owner ratified D1 1.20, D2 retrieval method 1.3, core 6.21, its retrieval-and-scale annex and annex 6.7 at their hashes after Codex passed them for Gate 0 entry, together with D2's evaluation objective of charging a partial answer against the largest jointly reachable number of parts.
- **Trigger:** the owner's answer "Ratify them" (`workplans/active/UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`).
- **Affected:** `AGENTS.md` (authority statement), `workplans/README.md`.
- **Disposition:** Gate 0 is not passed; D2's proposed numbers are not set; the checking, Slice 4 and mathematics texts and the proposal are not ratified; the ratified files are frozen and keep their pre-ratification status lines.

## 2026-11-05 — Pilot languages named; evaluation values set by calibration, acceptance on bounds (D2 1.7 proposed)

- **Previous:** pilot languages were "English plus the languages pilot users write in, named at Gate 0"; D2 1.3 proposed evaluation values "for the owner to set before measurement" and accepted a variant on point rates.
- **Replacement (proposed, unratified):** D-121 names English and Chinese. Under D-122, D2 1.7 sets values after calibration on development episodes and freezes them before qualification; acceptance uses one-sided exact binomial bounds over independent episodes, one counted request per class, with a stated population for every rate; planted-fact references with oracle isolation; and one error schedule over all qualification attempts, each joint and all-or-nothing, so the 95% assurance covers the variant finally selected.
- **Trigger:** the owner's answers on pilot languages and "Go ahead" (`workplans/active/UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md`); four Codex reviews (D2 1.4 to 1.6 NO-PASS, D2 1.7 PASS).
- **Affected:** `workplans/README.md`; the D2 1.4 to 1.7 candidate, change-history, request and review files.
- **Disposition:** awaiting the owner's ratification of D2 1.7; D2 1.3 stays accepted-current until then. No evaluation value is set.

## 2026-11-06 — D2 1.7 ratified (accepted-current), replacing D2 1.3

- **Previous:** accepted-current D2 was 1.3, which proposed evaluation values "for the owner to set before measurement" and accepted a variant on point rates.
- **Replacement:** the owner ratified D2 1.7 at its hash after Codex passed it: values set after calibration and frozen before qualification, acceptance on exact one-sided bounds over independent episodes with a stated population per rate, planted-fact references with oracle isolation, and one error schedule over all qualification attempts, each joint and all-or-nothing. D1 1.20 and core 6.21, which cite D2 1.3, are read as citing 1.7; every cited section keeps its number.
- **Trigger:** the owner's answer "Ratify D2 1.7" (`workplans/active/UPMS_Owner_Ratification_D2_1_7_2026-11-06.md`).
- **Affected:** `AGENTS.md` (authority statement), `workplans/README.md`.
- **Disposition:** Gate 0 is not passed; no evaluation value is set; the pilot's class, language and workload claims remain the owner's to decide with the qualification plan after calibration.

## 2026-11-06 — Gate 0 specification package drafted, reviewed and, in part, ratified

- **Previous:** Gate 0 lacked a bound profile, a bounded D4 specification and an executable test specification (core 6.21 §16).
- **Replacement (proposed, unratified):** a pilot profile binding, a D4 specification for Slice 1a-core (log-first recovery-log commit with decision entries, send-owner release fencing, per-input context reservation, scheduled bulk deletion) and an executable evidence specification with a clause-level inventory of the D4 contracts. Codex passed the D4 specification and the evidence specification; the owner decided D-123 to D-132 ("I accept all. Proceed."); the probes that need neither a secondary node nor a KMS ran on synthetic data; the profile awaits owner bindings and the remaining probes; probe P-6 raised SC-P6-01, a sustained challenge to the core's context-allocation rule under Codex, routed to D3.
- **Trigger:** the owner's instruction to work autonomously toward Gate 0 (6 November 2026) and eighteen Codex review rounds.
- **Affected:** `workplans/README.md`; the Gate 0 candidate, change-history, request, review, proposed-decision and owner-question files of this date.
- **Disposition:** the D4 specification 0.12 and evidence specification 1.9, revised to core 6.25's context modes, were ratified on 6 November 2026 with D-138 to D-142 (`UPMS_Owner_Ratification_D4_0_12_Evidence_1_9_2026-11-06.md`); the proposal is accepted as direction and D-1 to D-100 confirmed (D-138); Gate 0 is not passed: the profile awaits the second machine, the encrypted volume and OpenBao, and probes P-2, P-3, P-8 and P-10.

## 2026-11-06 — Context reaches the agent in two modes (ratified)

- **Previous:** core 6.21 §10.4 and §14.2 bounded UPMS extras to min(8,000 tokens, 20% of remaining input), reserved once per model input by the integration (D4 0.9 §10.10).
- **Replacement:** core 6.25 with D2 1.11. **Assembled mode** keeps the per-input allocation for runtimes that expose their assembly; **tool-mediated mode**, for runtimes that do not (Codex through MCP), bounds each response's content and the content released per task, always sends a small bounded control envelope, disables reuse unless availability is shown, and measures context cost per task in reference tokens, with no claim about the model's context. The OMP harness is an unqualified assembled-mode candidate.
- **Trigger:** Gate 0 probe P-6 (Codex reports no remaining input to an MCP server), SERIOUS CHALLENGE SC-P6-01 sustained by Codex, and the owner's decision D-133 ("Yes, draft it"); four Codex review rounds, the last a PASS.
- **Affected:** `workplans/README.md`; the core 6.22 to 6.25 and D2 1.8 to 1.11 candidates, change histories, requests and reviews; probe P-11 and its records.
- **Disposition:** ratified on 6 November 2026 ("Ratify both, and Accept the answers as recommended.", `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`), with D-134 to D-137; core 6.25 and D2 1.11 are accepted-current; D4 0.9 and evidence 1.6 must be revised to the modes (D-136).

## 2026-11-06 — Encryption at rest belongs to UPMS, not to the host disk (ratified)

- **Previous:** the pilot profile relied on an encrypted host volume (D-140: a LUKS2 volume, swap encrypted or off) for confidentiality at rest.
- **Replacement:** D-143 makes application-level encryption the default: UPMS stores ciphertext and keyed hashes itself (keyed index terms, encrypted embedding segments in a bounded cache, a derived-key inventory, crash dumps off in its own processes), and host disk encryption is an optional extra, never a precondition, since the disk serves other files outside UPMS's scope.
- **Trigger:** the owner's request to encrypt at the file level and the owner's reasoning that relying on disk encryption "is an overreach of scope" (`workplans/active/UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`); probe P-12 (cost); Codex review rounds to a PASS.
- **Affected:** D4 0.13 to 0.16 and evidence 1.10 to 1.14; the pilot profile.
- **Disposition:** ratified with D4 0.16 and evidence 1.14, with the narrower KMS claim (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`).

## 2026-11-06 to 2026-11-07 — A host confidentiality check that reports what UPMS cannot govern

- **Previous:** settings outside UPMS's authority (swap, hibernation, crash dumps, process inspection, the data directory's storage, other clients' session records) were stated as residuals in the profile, unchecked.
- **Replacement:** D-144 adds a read-only, never-blocking host check (D4 §16.1) whose standalone tool is its initial default. D-145 makes kept user crash dumps and hibernation with unencrypted swap warnings; D-146 counts a temporary plaintext core as kept; D-147 makes the check state its limits rather than emulate the host's software (a dm-crypt null cipher is a stated residual; systemd-coredump is read only in plain form under its standard path).
- **Trigger:** the owner's request for "a runtime checker that warns the user regarding /swapfile and any other system settings" (D-144), a blind Gemini review that found the crash-dump and hibernation demotions (D-145), and successive Codex Sol, Codex Astra and Gemini reviews whose edge cases showed that an unprivileged reading cannot be made exhaustive (D-147).
- **Affected:** D4 0.17 to 0.36, evidence 1.15 to 1.38, profile 0.19 to 0.42, `tools/hostcheck/`.
- **Further replacement (D4 0.29, proposed):** four Astra rounds (packages 1.29 to 1.32) each found another way the plain-form reading of systemd-coredump's configuration diverged from systemd's own (main-file search by version, line separators, rejected headers, line limits, hidden drop-ins). Applying D-147, the author (Claude, under the owner's delegation of regular decisions) stopped reconstructing that configuration: systemd-coredump is never reported as keeping nothing, only `UNKNOWN` when disabling settings appear or a source cannot be read, and otherwise a warning. An error now costs a false warning or `UNKNOWN`, not false reassurance. In the same spirit (D4 0.30), the data directory's storage is reported as presented to the system (`INFO`), never as established to be physically local (`OK`), since a virtual machine's local-looking disk can be network-backed. D4 0.36 and evidence 1.38 passed Astra's review in package 1.40, and Gemini's blind review of the code concurred; the owner ratified them with the host-check files on 7 November 2026 ("Approve as recommended", `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md`).
- **Disposition:** D4 0.22 with evidence 1.24 and the tool's files was ratified (`UPMS_Owner_Ratification_D4_0_22_Evidence_1_24_2026-11-06.md`); the later revisions realizing D-145 to D-147 are proposals under review.

## 2026-11-07 — Type-specific propagation, terminal warrants and SSDS exchange deferred (owner decisions)

- **Previous:** the core §18.1 findings ledger left TE-R11, TE-R17, V4-12 and V4-15 open as scope, with no decision whether they must precede Slice 1a.
- **Replacement:** D-148 defers type-specific propagation and domain terminal warrants: Slice 1a keeps the bounded generic bearing and root-witness semantics and claims neither, reopening them in D1 before any capability relies on them. D-149 defers the versioned SSDS exchange vocabulary to the slice that integrates SSDS.
- **Trigger:** the findings closure ledger (`UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md`) and the 6.26 review, which named them as scope rather than defects; owner questions set 5.
- **Affected:** no text changed; the ledger items stay open with a recorded scope disposition.
- **Disposition:** decided by the owner on 7 November 2026 ("Approve as recommended", `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md`).

## Start-up resolution of a logged operation whose preconditions fail (8 November 2026)

**Affected:** D4 0.36 §14.2(d) and §14.4 step 3; the implementation's `upms.logged`.

**What changed and why.** Astra's review of increment 2 (`UPMS_Slice_1a_Core_Increment_2_Astra_Review.md`, SC-I2-01) found that accepted D4 0.36 gives two incompatible start-up dispositions for an operation entry with no decision, no canonical idempotency row and failing preconditions. §14.2(d) decides it `void`; §14.4 contains its scope and says start-up applies that rule too. The owner chose the direction (D-150): ordinary start-up decides `void`, because it runs against the latest committed state, and a missing row then proves the operation never applied. Restore contains, because its replay state is an earlier cut. The D4 text change became 0.37 (reviewed sound by Astra), then 0.38 with evidence 1.40 (RL-1(n)), which Astra passed as a pair and the owner ratified on 8 November 2026 (`UPMS_Owner_Ratification_D4_0_38_Evidence_1_40_2026-11-08.md`); the implementation then moved from containment to `void` at ordinary start-up.

## The retrieval design of 9 November 2026

**Affected:** D4 0.38 §§9.2, 9.4, 9.7 (new), 10.1 to 10.3, 10.8, 16, 19, 22 to 25; evidence 1.40 §§2, 4.12 (new), 6.10 (new), 8.1 and Appendix B; the new retrieval bench plan.

**What changed and why.** The owner asked where embeddings and vector search fit and how to make retrieval more accurate without machinery that does not pay for itself (D-154, D-155). D4 0.41 adds the query in two forms written by the calling agent, at most five similarity proposals per page, chunk-aware `expand`, and a second, structure-aware embedding configuration. It keeps D4 0.38's retrieval in service until a bench shows another configuration wins on development and fresh held-out data and the owner ratifies the adoption. Three Astra rounds removed a speaker identity from the embedded header (D1 F-39), divided text at hard boundaries before packing, and made the bench unable to adopt a configuration that has not won.

**Disposition:** ratified by the owner on 9 November 2026 (`UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md`). The owner then asked that F-39 be refined to person-level reputation (D-162), which goes to D1 1.21.

## F-39 guards reputation, not relevance (9 November 2026)

- **Previous:** D1 1.20 F-39, from D-32: "Authorship is never an input to a work's assessment, to a source assessment or to retrieval ranking."
- **Replacement:** D1 1.22 F-39 keeps every ban on person-level output and on authorship in assessments. In retrieval, authorship may enter matching and ordering only through the request's resolved author relations ("works by Bob", "what I said"), never as a sealed or withheld identity. Retrieval must be identity-neutral: renaming persons consistently leaves selection, order and scores unchanged beyond numerical error.
- **Trigger:** the owner's clarification (D-162): "The 'ranking' that D1 forbids is only for reputation … the ranking for relevance of a search … does not count as 'reputation'." Astra's review of 1.21 showed that an order-only permutation check misses a per-person boost (SC-D121-01), which led to the neutrality statement.
- **Affected:** D1 F-39 only. Core 6.26 §§9.13 and 10.2, D2 1.11 §6 and D4 0.41 stay stricter, as conforming concretizations.
- **Disposition:** ratified by the owner on 9 November 2026 (`UPMS_Owner_Ratification_D1_1_22_2026-11-09.md`).


## Backup becomes optional (15 November 2026)

- **Previous:** core 6.26 §§12.4 and 14.2, from D-65, D-84 and D-125: a synchronous off-site copy of the recovery log on a second machine on another site, no commit writing the log acknowledged while that copy is unreachable, and no Gate 0 without the second machine.
- **Replacement:** core 6.27, ratified as core 6.29, makes backup optional and highly recommended (D-163, D-164).
  - **Methods.** A portable archive (compressed, encrypted under the owner's recovery key, complete, restored in one step) to local folders or cloud drives, as a single updated copy or as dated copies keeping the latest N; and an online replica.
  - **Protection statement.** The instance always states what it would lose.
  - **Unproven restore.** A restore that cannot prove its log position opens only on the owner's acknowledgment, with grants suspended and the interval disclosed.
  - **Deletion.** Deletion status lists every archive copy, including provider-held versions and trash.
- **Trigger:** the owner: "not every user have an available second machine … the backup is highly recommended but optional", with cloud drives as "probably the most practical" target.
- **Affected:** core §§1, 4.3, 12.4, 12.7 (new), 13, 14.2, 14.3, 15, 16, 18; D1 1.22 and D2 1.11 unchanged. The accepted D4 0.41 and pilot profile still require the second node until their next revisions.
- **Disposition:** ratified by the owner on 15 November 2026 with D4 0.48 and evidence 1.50, and the defaults confirmed as D-165 (`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md`). Astra passed core 6.29 with annex 6.28 after three rounds (`UPMS_Core_6_29_Astra_Review.md`), and D4 0.48 with evidence 1.50 and profile 0.54 after eight (`UPMS_D4_0_48_Evidence_1_50_Astra_Review.md`). The D4 rounds also removed a restore rule inherited from D4 0.41 that inferred a historical commit from preconditions holding at an earlier state: an unknown outcome is now contained and resolved only by the owner's recorded disposition. Ratification was asked in `UPMS_Owner_Questions_9_2026-11-15.md`.

## The pilot profile is ratified before Gate 0 (18 November 2026)

- **Previous:** every pilot profile revision stayed a proposal until Gate 0, which was to accept a profile together with its evidence (profile 0.54 in the ratification of 15 November; D-165).
- **Replacement:** the owner ratified profile 0.58 at its hash (`UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md`). Its instance bindings, including the exclusive cloud and local folders (D-171), the backup claim limits (D-168 to D-170, D-172) and probe P-15, are accepted-current. Gate 0 still judges the evidence bound to it.
- **Trigger:** the owner's "Ratify 0.58", after Astra's PASS of 0.58 as a proposal (`UPMS_Pilot_Profile_Binding_0_58_Astra_Review.md`).
- **Affected:** what counts as accepted-current authority (`AGENTS.md`); later profile changes need a reviewed and ratified revision, and a probe result that contradicts a binding (for example a P-15 Fail) needs one.

## A restore replaces credentials (20 November 2026)

- **Previous:** D4 0.48 §§4.2 and 14.4 to 14.6 required the owner's re-authenticated direct entry to acknowledge, resolve and review a restore, but archives did not carry the server key that keys the credential hashes, so a restored instance could authenticate no one (Astra's SERIOUS CHALLENGE SC-R6A-01).
- **Replacement:** D4 0.51 §14.7 (D-173). Every archive restore generates a new server key and new secrets for the owner and every service principal, authorized by the recovery kit; the server key is never archived; principal identities, attributions and permissions are kept; old credentials and tokens stop working; a test restore keeps its credentials inside its scratch instance. Profile 0.60's P-13 comparison allows exactly the changed credential hashes.
- **Trigger:** the owner's choice "(b) Kit replaces credentials" over archiving the server key, after the increment-6 review raised SC-R6A-01.
- **Affected:** D4 §§4.2, 5.2, 14.1, 14.4, 14.5, 14.7, 15 and R-26; evidence BK-11; profile P-13. Core 6.29, D1 1.22 and D2 1.11 unchanged.
- **Disposition:** ratified by the owner on 20 November 2026 (`UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md`) after three Astra rounds (`UPMS_D4_0_51_Evidence_1_53_Astra_Review.md`, PASS). SC-R6A-01 stays open until §14.7 is implemented.

## A response's structure is bounded beside its memory text (28 November 2026)

- **Previous:** core 6.29, D2 1.11 and D4 0.51 counted a search answer's whole rendering, its ids, scores, paths and envelope included, as returned content against one content bound. An orientation answer could fail its content limit on structure alone (SC-R10-A). The engine cap's scope was unsettled (SC-R10-B).
- **Replacement:** core 6.30, D2 1.14, D4 0.58 and evidence 1.60.
  - **Content.** Content `C` is memory text only: each item excerpt, counted once in the JSON and once in the rendering (D-186).
  - **Structure.** The rest is a bounded structure part `G`, with limits per response class and per scope.
  - **Task allowance.** It is charged with `C + G`.
  - **Scope statement.** Every read of records states its scope.
  - **Engine cap.** The work budget binds per build (D-188, with R13-1 accepted).
  - **Re-issue.** A cursor can be re-issued by `plan_ref`. The terminal path re-issues at the next larger engine cap (D-187).
- **Trigger:** the owner's rulings D-186 to D-190 on Owner Questions 17 and 18, after SC-R10-A and SC-R10-B.
- **Affected:** core §§10.4.2 and 14.2 and test T169; D2's `X` and task budget; D4 §§10.3, 10.6 and 10.10 and readings R-27 to R-37; evidence C-10.3 rows. D1 1.22, annexes 6.28 and 6.7, bench plan 1.2 and profile 0.60 are unchanged.
- **Disposition:** ratified by the owner on 28 November 2026 with increment 11a accepted at `fdf9689` (D-191, D-192, `UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md`). This followed two Claude reviews and Astra rounds four to nine, the last PASS and PASS (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_9_Astra_Review.md`). The recovery defects that other operations carry are routed (Owner Questions 19 §3), and C-10.3-22 stays partial.

## `discover` re-issues by reference, bounds its filters and proposes nothing without query text (29 November 2026)

- **Previous:** D4 0.58 §10.7 had no `plan_ref` for `discover` and left its filters unbounded. A recovery that copied the caller's filters could exceed the 256-token envelope, and the envelope then dropped the only call (F-I11B-01). §10.7 and annex R14 item 1 also asked for "at most 5 similarity proposals, labeled" and hub orientation. A proposal is defined only against a query vector, and `discover` has no query text (SC-11B-01).
- **Replacement:**
  - **D4 0.60 and evidence 1.62 (D-193, D-194):**
    - `discover` re-issues a recorded plan by `plan_ref`, and that re-issue is its recovery;
    - filters are at most 256 reference tokens in their normalized JSON, judged again for stored plans;
    - every offered `discover` call stays within the bound.
  - **D-196:**
    - no similarity proposals without query text, stated as `not_evaluated`, `no_query_text`;
    - hub orientation is served by `get_overview` and named, labeled, in the `discover` answer;
    - this is the owner's reading of annex R14 item 1 for Slice 1a-core.
- **Trigger:** Astra's F-I11B-01, Claude's SC-11B-01, and the owner's rulings on Owner Questions 20 and 21.
- **Affected:** D4 §10.7 and readings R-33, R-37 and R-38; evidence Q3-8, X31(n), T159 and rows C-10.7. D1 1.22, D2 1.14, core 6.30 and annexes 6.28 and 6.7 are unchanged; the annex is to state the R14 reading at its next revision.
- **Disposition:** D4 0.60 and evidence 1.62 were ratified by the owner on 29 November 2026 (D-195, `UPMS_Owner_Ratification_D4_0_60_Evidence_1_62_2026-11-29.md`), after Astra rounds three and four, the last PASS for the texts. D-196 is ruled. D4 0.61 and evidence 1.63, which are to state it, bind only when ratified. D4 0.61 and evidence 1.63 were then ratified by the owner on 29 November 2026, with increment 11b accepted at `dce85c8` (D-197, D-198, `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md`), after a Claude review and Astra's round five, PASS and PASS. The annex is still to state the R14 item 1 and T159 reading at its next revision.

## Every other operation's recovery fits the envelope and states why when there is none (30 November 2026)

- **Previous:** D4 0.61 fixed the recovery envelope for `search`, `discover` and `expand` only. Other operations' recovery and continuation calls could drop `task_ref`, outgrow the 256-token envelope or carry a continuation token. Key offers and deletion previews had no re-delivery, and a read with no way forward did not say why (R-37's routed defects; C-10.3-22 `partial`).
- **Replacement (D4 0.68 and evidence 1.70, D-199, D-200):**
  - every recovery, fallback and continuation call keeps `task_ref`, fits the envelope and restarts at the first page (R-40);
  - R-41's order: unreadable coverage (`coverage_unavailable`), then the task allowance (owner escalation), then class limits (`page_over_limits`), then a zero `max_content` (compact recovery);
  - `record_coordination{offer_ref}` and `delete_preview{preview_ref}` re-deliver without committing (§12.1, §12.6);
  - `release` names `key_offer_ref?` and `deletion_preview_ref?` (§5.2).
- **Trigger:** R-37's routed recovery defects; the owner's D-199; Astra's rounds one to seven (SC-D462-01, SC-D466-01, SC-D467-01 among them).
- **Affected:** D4 §5.2, §10.3, §10.10, §12.1, §12.6 and §19, and readings R-40 and R-41; evidence Q3-9 (RF-1) and rows C-10.3-22, C-10.10-21, C-12.1-25 and C-12.6-31. D1 1.22, D2 1.14, core 6.30 and annexes 6.28 and 6.7 are unchanged.
- **Disposition:**
  - ratified by the owner on 30 November 2026, with increment 11c accepted at `3d58c86` (D-200, D-201, `UPMS_Owner_Ratification_D4_0_68_Evidence_1_70_Increment_11c_2026-11-30.md`);
  - this followed Astra's round-seven PASS and Claude's cross-family round-four PASS for Sol's code;
  - D-202 directs the next D4 revision: a later row that no permitted page can hold within its class limits answers `page_over_limits` before the allowance judgment (F-11C-R4-01).

## A later row no class can hold is judged before the task allowance (3 December 2026)

- **Previous:** D4 0.68's R-41 judged the task allowance before the class limits. At a later page whose row no permitted page could hold, a short allowance asked for the owner's escalation, although the approval could deliver nothing new (F-11C-R4-01).
- **Replacement (D4 0.69 and evidence 1.71, D-202, D-203),** for later pages of every operation except `search` and `discover`:
  - a row no permitted page or layer can hold within the class's limits answers `page_over_limits` before the allowance is judged;
  - the allowance judgment covers a later row the class can hold, and the escalation estimates that row's page when the allowance cannot hold it.
- **Trigger:** Claude's F-11C-R4-01 and the owner's ruling on Owner Questions 23 §3.
- **Affected:** D4 §10.10 and reading R-41; evidence Q3-9 (p) and row C-10.10-21. D1 1.22, D2 1.14, core 6.30 and annexes 6.28 and 6.7 are unchanged.
- **Disposition:** ratified by the owner on 3 December 2026, with increment 11d accepted at `6a333a8` (D-203, D-204, `UPMS_Owner_Ratification_D4_0_69_Evidence_1_71_Increment_11d_2026-12-03.md`), after Astra's PASS for the texts and round-two PASS for the code.

## The open rulings of 23 to 27 November are written into the texts, and the study's statistics are suspended (3 December 2026)

- **Previous:** Owner question sets 10 to 16 proposed changes for "D4 0.52". That revision was used for D-186 to D-190, and the proposals reached no accepted text. Two definitions of the indexing delta stood side by side, a deleted unit's key could never be destroyed while archives continued, and a whole-scope deletion above about 4,000 units was refused.
- **Replacement (D-205, D-206):**
  - one delta: the eligible spans that no used, published segment of the plan's own version covers;
  - a large deletion is one logged operation written in parts;
  - a purged unit's wrapped key leaves the live store, so deletions complete;
  - a tag correction re-analyzes its span under a new analysis generation, and restriction tags apply per index entry;
  - a named task's records lead a search, and the valid-time filter is withdrawn from this slice;
  - the comparative study's interval method is stated as open, and every use that depends on it is suspended.
- **Trigger:** the closure audit of increment 16c, which found the proposals unwritten; Astra's five rounds on the package; the Claude review of the study programs.
- **Affected:** D2 §2; core §§5.4 and 7.4, T04 and T177; annex R4, R6, R14, R15 and T159; D4 §§2, 5, 8 to 10, 12, 14 to 16, 18, 20, 22 and 24; evidence §§4.15, 6.5, 6.6, 6.10 and Appendix B; the bench plan. D1 1.22 is unchanged.
- **Disposition:** ratified by the owner on 3 December 2026 (D-206, `UPMS_Owner_Ratification_D205_Package_2026-12-03.md`), after Astra's PASS for each text.

## The comparative study decides by a betting test, overall and per category (3 December 2026)

- **Previous:** the study accepted at Gate 0 used bootstrap intervals over 100 held-out conversations, and asked that UPMS be at most 5 points worse in every category. Such an interval can pass a real regression at those sizes (SC-D205-R3-01).
- **Replacement (D-207, D-208):** a test for the mean of bounded paired differences that is valid at any size (D2 §10.8); at most 5 points worse overall and 20 in any category; 200 held-out conversations; a stricter level for each repeated attempt; requirements on the study's text.
- **Trigger:** Astra's SC-D205-R3-01 and the Claude reviews of the study programs.
- **Affected:** D2 §10.8; core §15.2; evidence §§6.1, 6.5, 6.6 and 6.10; bench plan §5; D4 §§9.7 and 10.5.
- **Disposition:** ratified by the owner on 3 December 2026 (D-208, `UPMS_Owner_Ratification_D207_Package_2026-12-03.md`), after Astra's PASS.
