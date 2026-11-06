# UPMS Gate 0 Confirmation Record: the Proposal and Decisions D-1 to D-100, Revision 3, 6 November 2026 (for the owner)

6 November 2026 · prepared by Claude (AI, Opus 5.5) under D-124 · **not a decision record**: nothing here is confirmed until the owner answers

Revision 3 changes only the gate guidance of §1, after the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, F-G0-68), which found revision 2 "fit for the owner to answer 'Confirm as listed,' understood exactly as direction-only acceptance and the listed decision confirmations/resolutions". Revision 2 replaced `UPMS_Gate0_Confirmation_Record_Proposal_D1_D100_2026-11-06.md` (SHA-256 `44b0961caff4834a302740a796c3eb27dfa0b660d36a10375cdca1ee41962084`) after the Codex review of package 1.7 (`UPMS_Gate0_Specification_1_7_Independent_Review.md`), which found its inventory and sampled resolutions "substantially useful" but the record "not yet fit for the proposed blanket 'Confirm as listed' answer" because §1 overstated what earlier reviews checked (F-G0-64). §5 lists the changes.

Core 6.21 §16 requires at Gate 0 that "the proposal" be "accepted with named owners" and "decisions D-1 to D-100 confirmed or changed". Under D-124 the author prepared this one record so that the owner can answer both at once. A read-only subagent (Claude, Opus 5.5) built the inventory from every record the core's §18.2 names; the author checked three of its claims against the sources (the D-91 wording, the stale D-16 sentence in core §16 and the proposal review's verdict) and found them as stated. Same-family work is not independent review.

**How to answer.** Either "Confirm as listed", which confirms the direction of §1 (closing no technical finding) and every row of §2 with the recommended answer and the resolutions of §3, or name the rows to change. A change to a decision that a ratified text applies needs that text's owner to revise it, with review.

## 1. The proposal

| Item | State |
| --- | --- |
| Which proposal | `workplans/active/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md`, SHA-256 `0053686dad6d1ca88d6b95daa9c22120c8eb4a08c3f43dc58d6053735b3dcbdc`: core §1.1 binds it by this hash ("Direction; owner decisions D-20 to D-36; this candidate is its §14 step 2") |
| Outside review | `UPMS_Theory_Evidence_Proposal_v0.1_Independent_Review.md` (Codex): "**NO-PASS / SERIOUS CHALLENGE for acceptance of this exact proposal; SUPPORT WITH REVISIONS for the one-memory direction.**" Its Serious Challenges SC-TE01 to SC-TE05 concern contracts (standing dependencies, the sealed chair, screening, anonymous objections, decision currentness) that D1 1.20 and core 6.21 now define; core 6.21 §18.1 lists "each finding of the Codex reviews of the proposal" as evidence still required, to be checked against the core's body text. Codex passed core 6.21 and D1 1.20 for Gate 0 entry, but within a stated scope: its review says "Earlier review chains were not recursively reaudited" and "Their original evidence chains were not freshly reaudited". **No record shows that every finding of the proposal review has been checked and closed** |
| Ratification so far | Both ratification records leave it "a direction input"; its own status line ("Not accepted and not reviewed") is stale on "not reviewed" |

**Recommended answer.** Accept the proposal v0.1 **as the direction record only**: the one theory–evidence memory and decisions D-20 to D-36 as confirmed in §2. Wherever its text differs from the ratified D1 1.20, D2 1.7 and core 6.21, the ratified texts govern; the proposal's own contracts are not accepted as specifications. **Confirming the direction closes no technical finding:** any finding of the proposal review that the ratified texts do not resolve stays open, and confirming this record does not certify that any such finding was checked. Core 6.21 §18.1 separately requires each finding of the earlier reviews, the proposal review's included, to be checked against the operative text ("a finding closes only when the operative text resolves it"); **that check remains outstanding on the Gate 0 closure path** unless applicable evidence establishes it, and waiving it would need its own owning decision. A ledger of the findings against the ratified texts, reviewed outside the Claude family, is one way to present it; the author will prepare one. It does not block confirming the direction. **Named owner:** the product owner (Sam), who holds the architecture, security and infrastructure, evaluation and Codex runtime roles (core §18.1).

## 2. Decisions D-1 to D-100

Status counts (from the inventory): 89 decided and in force (57 with the owner's words quoted in a decision record, 10 recorded only in candidate text with "Draft on these", 22 recorded without the owner's words in candidate 5's narrative or the proposal §0.2); 4 superseded (D-5, D-6, D-26, D-31); 3 author proposals never decided (D-90, D-91, D-93); 4 moot (D-8, D-12, D-13, D-17); none missing.

| ID | Decision | Source | Later changes | Recommended answer |
| --- | --- | --- | --- | --- |
| D-1 | An administrator's read of a personal scope is elevated and recorded before release, and the owner is notified (C5 form); as simplified, it is logged in the canonical store before release and the owner sees the access records, which also covers drafts an anonymous critic keeps in a personal scope | C5 §18.2; CH-A.12; R37 §2 | Simplified per P §13.3 (C6.1 §18.2); D-53 adds the recovery log ("logged in the canonical store and the recovery log before release", CH-A.12) | Confirm |
| D-2 | Agent sessions never gain administrator power | C5 §18.2; CH-A.12 | None found; Core §7.3 cites it | Confirm |
| D-3 | A child scope copies its parent's permissions as defaults at creation, with no live inheritance | C5 §18.2; CH-A.12 | None found | Confirm |
| D-4 | Groups come from an identity-provider interface (built-in directory for the pilot); revocation is reduced to change and observation | C5 §18.2; CH-A.12; R37 §2 | None after R37 | Confirm |
| D-5 | Six rights `l r w c d m` plus own-record and oversight entitlements | C5 §18.2; CH-A.12 | D-28 | Confirm superseded by D-28 |
| D-6 | A derived memory is lost when access to its source is lost (no laundering) | C5 §18.2; CH-A.12 | D-24, D-27 (strict profile deferred); Core §7.3.5, §10.6 | Confirm superseded in the default profile by D-24; a simple form returns only in a strict profile (D-27) |
| D-7 | Agents are persistent principals, each with a human overseer | C5 §18.2; CH-A.12 | None found | Confirm |
| D-8 | Who decides publication (C5 proposed an agent-publication rule with owner confirmation for derived items) | C5 §18.2; CH-A.12; R37 §2 | D-24; Core §18.1 | Confirm moot |
| D-9 | An agent principal's read is capped at its overseer's, its curate is capped outside its own scopes, its write is uncapped, it never holds `manage`, and the overseer's grant is protected | C5 §18.2; CH-A.12; R37 §2 | Amended by D-49: assistance to an anonymous critic only by a temporary review-service session ("amending D-9 as confirmed"); Core §7.3.1 "D-9, confirmed and amended by D-49" | Confirm, as amended by D-49 |
| D-10 | Blind review in the pilot uses a lineage-exclusion primitive in Slice 1a-team, with team policy later | C5 §18.2; CH-A.12 | D-33, D-42 (anonymous review in Slice 3) | Confirm |
| D-11 | Domain adaptation of small models is in scope as gated per-scope adapters, query-side only in the pilot | C5 §18.2; CH-A.12 | Slice move written by the author (P §14 Slice 4); Core §16 Slice 4 | Confirm |
| D-12 | A published copy survives deletion or expiry of its private original under stated retention rules | C5 §18.2; CH-A.12 | D-25; Core §10.6 ("is moot: nothing expires") | Confirm moot |
| D-13 | Audit retention is at least one year, with a fixed maximum and no shortening path (C5 proposed form; candidate 4 form had no upper bound) | C5 §18.2; CH-A.12 | D-25; Core §7.3.6, §11.4 | Confirm moot |
| D-14 | Rule screening in the pilot covers prohibitions only | C5 §18.2; CH-A.12 | None found | Confirm |
| D-15 | The Slice 1a overview comes from author-entered coordination records with a deterministic same-key conflict rule | C5 §18.2; CH-A.12 | Core §5.4 cites it; keys namespaced in Core | Confirm |
| D-16 | Slice 1a is split into 1a-core and 1a-team, with import and export in 1a-team | C5 §18.2; CH-A.12; R37 §2 | None; but Core §16 (line 1537) still says the move "is kept, pending the owner" (see §3, item 2) | Confirm; the core's "pending the owner" wording in §16 is stale (§3, item 2) |
| D-17 | Agent publication before runtime lineage (C5 proposed release-segment ancestry plus an overseer check) | C5 §18.2; CH-A.12 | D-24 | Confirm moot |
| D-18 | Narrative coverage is a measured fraction (T54), without expiry, with scope and reader-language counts | C5 §18.2; CH-A.12; R37 §2 | None | Confirm |
| D-19 | Multi-language support is in scope, with one narrative language per scope, and detected locales never decide a typed value; pilot languages are named at Gate 0 | C5 §18.2; CH-A.12; R37 §2 | D-121 names the pilot languages English and Chinese (R121) | Confirm |
| D-20 | UPMS becomes one theory–evidence memory recording both evidence and theory, so consistency can be checked across both | P §0.2 | Reverses SCIRE owner decision D-A and the UPMS–SCIRE half of D-D (P §0.2) | Confirm |
| D-21 | SSDS stays outside for now; its ideas may be borrowed | P §0.2 | R57 §2 (a proposal, not a decision) references it | Confirm |
| D-22 | SCIRE is a module: SCIRE keeps the discussion process as front end, UPMS is the memory engine behind it | P §0.2 | D-38 (binds SCIRE's spec), D-60 (SCIRE extended for pure mathematics) | Confirm |
| D-23 | Because the change is substantial, move to the new structure before the independent review of candidate 5 | P §0.2 | C5 frozen as input (P §15 item 7); C6-6 process deviation acknowledged in R94 (about P §14 step 1) | Confirm |
| D-24 | Security is sized for open, academic-like science: simplify what conflicts with science, keep fact-checking, source assessment and basic injection protection | P §0.2 | D-43 (first-product boundary); used to make D-6, D-8, D-17 superseded or moot | Confirm |
| D-25 | Retention is by importance and relevance, never by time: no automatic deletion of scientific records, recommended retention flags deprecated memory for archival, deletion only on explicit request | P §0.2 | D-41 (erasure obligations); D-112 clarifies "D-25 forbids retention by time, not placement" (R101); used to make D-12, D-13 moot | Confirm |
| D-26 | Rank a person's work, never the person | P §0.2 | D-31, then D-32 | Confirm superseded by D-31 |
| D-27 | No strict profile in the first product; added when a project with restricted data needs it | P §0.2 | D-43 (exclude restricted material from the first product) | Confirm |
| D-28 | Four access rights: read, write, curate, manage; "list" merges into read and deleting others' items into curate | P §0.2 | D-46 (curator deletion of others' standing-bearing records needs a reason and an attributed marker); supersedes D-5 | Confirm |
| D-29 | Any curator of the scope may confirm that a flagged record moves to the archive | P §0.2 | R37 §2 confirms the importance reading: recency of use only orders records with a substantive reason (C6-2) | Confirm |
| D-30 | Project memory first: the first slice delivers evidence memory, theory and the SCIRE demonstration follow | P §0.2 | R101 §3 moves some retrieval content into Slice 1a-core (not stated as a change to D-30) | Confirm |
| D-31 | A person's track record may be built conservatively from assessed works | P §0.2 | D-32 | Confirm superseded by D-32 |
| D-32 | Judge work, never score people; judgments of people come only from humans as signed claims linked to replies, and there is no track-record view | P §0.2 | D-45 (channel assessment deferred), D-55 (author search) | Confirm |
| D-33 | Critiques of works may be anonymous or single- or double-blind; an anonymous message with a plain personal attack is withheld and returned, never unmasked | P §0.2 | D-40, D-42 (Slice 3), D-46, D-49, D-64, D-67, D-79; extends D-10 | Confirm |
| D-34 | Anonymity is a reserved function run by a neutral review chair holding sealed identities; an optional facilitator holds no seal and decides nothing | P §0.2 | D-40 (operator custody), D-52, D-67 | Confirm |
| D-35 | On any participant's request the system appoints a fresh agent as review chair; a person serves only by explicit assignment from a `manage` holder | P §0.2 | D-52: "chair appointment belongs to the front end that opened the review … the core drops its `manage` rule for person chairs"; Core §14.2 "a person only by appointment through the front end that opened the review" | Confirm, as amended by D-52 (§3, item 3) |
| D-36 | An anonymous objection is recorded and shown but never blocks a decision, finalization or publication | P §0.2 | D-37 (read narrowly), D-38, D-50, D-98 | Confirm |
| D-37 | D-36 is read narrowly: an anonymous objection is never a procedural veto, but an attributed judgment establishing what it pointed out changes route status like any judgment | R37 §3 | D-64, D-98 cite it | Confirm |
| D-38 | SCIRE's rule requires a consequential decision's basis statement to address every unresolved applicable objection; this binds SCIRE, not the UPMS core | R37 §3 | None found | Confirm |
| D-39 | Judgment on judgment is deferred; candidate 5 §9.3 governs the first product | R37 §3 | D-48 bounds its reach (history log: "D-48 bounds D-39's reach to judgments citing judgments"); Core §9.10, §16 | Confirm |
| D-40 | Operator custody: whoever controls storage and keys can technically read sealed identities; contributors are told before writing anonymously | R37 §3 | Extended by D-66 ("extends D-40's operator residual"); D-67 | Confirm |
| D-41 | Erasure creates deletion obligations for owners of authored descendants; nothing is deleted automatically, except an administrator may delete on a declined verified external request | R37 §3 | None found | Confirm |
| D-42 | Anonymous review arrives in Slice 3; no sealed identity is collected before then | R37 §3 | None found | Confirm |
| D-43 | The first product excludes embargoed, human-subject and industry-restricted material, attested at project creation | R37 §3 | None found | Confirm |
| D-44 | On request, UPMS-derived representations name a person by role (de-attribution) | R37 §3 | Bounded by D-54 (accountability renderings exempt; de-attribution presentational) | Confirm |
| D-45 | Channel assessment is deferred to Slice 4 and built only on measured need; works are assessed from Slice 3 | R37 §3 | None found | Confirm |
| D-46 | The SC-61 and SC-62 repairs are the chosen direction: a reason and attributed marker for a curator's deletion of another's standing-bearing record; everything an anonymous-role session causes is sealed | R37 §3 | D-79 narrows the C61-5 guarantee "nothing released depends on sealed attribution" to one disclosed fact; D-49 | Confirm |
| D-47 | A revision carries every objection to the successor, unresolved, until withdrawn, rebound or resolved | C6.2 §18.2; CH-A.12; CH-A.15 | Kept in D-94(b) ("D-47 kept"); D-63 | Confirm |
| D-48 | Effectiveness for scientific standing is defined by D1 Definition 6.0, with no wall-clock bound unless the ruleset states one | C6.2 §18.2; CH-A.12; CH-A.15 | None found | Confirm |
| D-49 | The anonymous role is a distinct session type with sealed acts; only a temporary review-service session may assist, amending D-9 | C6.2 §18.2; CH-A.12; CH-A.15 | None found | Confirm |
| D-50 | The core never refuses a decision because an objection exists or arrived late; late objections travel as a delta | C6.2 §18.2; CH-A.12; CH-A.15 | D-95 (delta compares identities); D-123 keeps the late-objection delta unaccepted as a product surface until its slice | Confirm |
| D-51 | `validated` decisions are awaiting signatures or complete; only complete ones make a position current | C6.2 §18.2; CH-A.12; CH-A.15 | D-123 keeps the `validated` states and signatures unaccepted as a product surface until their slice | Confirm |
| D-52 | Front-end registration is an operator act; a policy-owner change needs attestation or an administrator act; chair appointment belongs to the front end that opened the review; the core drops its `manage` rule for person chairs | C6.2 §18.2; CH-A.12; CH-A.15 | D-66 (registration shown); changes D-35's person-chair rule | Confirm |
| D-53 | Every restrictive or sealing control joins the tombstones in a separately backed-up recovery log applied before restore serves | C6.2 §18.2; CH-A.12; CH-A.15 | D-65 (synchronous off-site copy), D-84 | Confirm |
| D-54 | Accountability renderings are exempt from D-44; de-attribution is presentational | C6.2 §18.2; CH-A.12; CH-A.15 | None found | Confirm |
| D-55 | Author search shows works without their assessment values; assessments appear when a work is opened | C6.2 §18.2; CH-A.12; CH-A.15 | None found | Confirm |
| D-56 | The review package is the core plus annexes plus a separate change history; the core and anonymous-review annex are reviewed at Gate 0, the checking annex before Gate 3 | C6.2 §18.2; CH-A.12; CH-A.15 | D-85 (simplify by owner); Core §16 adds "the Slice 4 annex before Gate 4 (D-56)"; retrieval annex added in 6.18 (D-101) | Confirm |
| D-57 | Models and derivations first; pure mathematics later as a separate package | R57 §1 | Mathematics annex and math D1 1.1 not ratified (both ratification records) | Confirm |
| D-58 | Lean is the default formal system, part of the pure-mathematics package | R57 §1 | None found | Confirm |
| D-59 | LaTeX is the canonical mathematical notation | R57 §1 | None found | Confirm |
| D-60 | Checking and computation run outside the memory as tools of an extended SCIRE environment | R57 §1 | D-76 (parsing and dimensional screening may run in UPMS later, "not the external checking of D-60") | Confirm |
| D-61 | Agents formalize and humans inspect, with agents presenting work to make human attention efficient | R57 §1 | D-73 (only humans inspect) | Confirm |
| D-62 | The author's sequence proceeds: hooks in core 6.2, a D1 paper, a SCIRE extension proposal and a UPMS mathematics annex | R57 §1 | None found | Confirm |
| D-63 | Withdrawing a target does not resolve its objections; `superseded` is no longer a resolution | R63 §2 | D-83 (objections to withdrawn records apply to citing decisions) | Confirm |
| D-64 | Anonymous-role sessions submit objections, critiques, questions and claims not about a person, never judgments | R63 §2 | Clarified by D-98 (R97: "Clarifies D-64") | Confirm |
| D-65 | Restore discloses what it may have lost and dissent survives it; the recovery log has a synchronous off-site copy | R63 §2 | D-84 ("D-65 stands, with its availability cost"); D-123 accepts the restore coverage line as a Slice 1a-core surface; D-125 places the log copy on the secondary node | Confirm |
| D-66 | Operators may register front ends; every `validated` decision shows its front end and registration | R63 §2 | D-77 applies the same to tools | Confirm |
| D-67 | The anonymity guarantee depends on the review's front end and the transport, both in the sealing TCB; logs are pseudonymous | R63 §2 | None found | Confirm |
| D-68 | Obligations on anonymous records after a review closes go to the review scope's curator under a rule fixed at opening | R63 §2 | None found | Confirm |
| D-69 | A premise judged in another scope counts only when both scopes register the same ruleset identity | R63 §2 | Used by D-100's first completion (R100) | Confirm |
| D-70 | A discharged assumption is not a premise needing support; fidelity judgments are never cited in an inference basis | R63 §2 | Kept by D-71, D-74, D-100 | Confirm |
| D-71 | Open assumptions and model relations are conditions carried with the conclusion, not premises | R71 §2 | Kept by D-100 | Confirm |
| D-72 | Discharge is path-scoped, checked at commit and listed | R71 §2 | None found | Confirm |
| D-73 | Only humans inspect; self-assessed fidelity is labeled and never clears the mandatory list | R71 §2 | None found | Confirm |
| D-74 | A `diverges` fidelity judgment triggers review obligations | R71 §2 | None found | Confirm |
| D-75 | A verifier designation must name a person; self-designation is allowed and labeled | R71 §2 | None found | Confirm |
| D-76 | Parsing and dimensional screening may run inside UPMS in a later slice | R71 §2 | None found | Confirm |
| D-77 | Registering a tool is an operator act shown on its tool checks | R71 §2 | None found | Confirm |
| D-78 | A checking agent of another model family is preferred, not required; a same-family check is labeled | R71 §2 | None found | Confirm |
| D-79 | Conflict-based appointment refusal is a disclosed predicate, narrowing the sealed-attribution guarantee to that one fact | R79 §2 | None found | Confirm |
| D-80 | Objection coverage is stated by a uniform rule; rebinds and shares recheck audiences; permission changes are never refused | R79 §2 | Amended by D-88 (sharing qualified, not guarded); D-94(a) "narrows D-80's registered objection homes" | Confirm |
| D-81 | Only a positively bearing route counts toward support; other relations are reported as their own kind | R79 §2 | None found | Confirm |
| D-82 | While comparability judgments disagree, compatibility is not established and shows "compatibility disputed" | R79 §2 | Used by D-100's first completion | Confirm |
| D-83 | Objections to a withdrawn record apply to any decision citing it, labeled "cites a withdrawn record"; nothing is refused | R79 §2 | D-123 accepts the label as a Slice 1a-core surface | Confirm |
| D-84 | D-65 stands with its availability cost; log grounds are under ordinary erasure; no protected commit is acknowledged while the off-site copy is unreachable | R79 §2 | None found | Confirm |
| D-85 | Simplify by owner: change histories move to companion files; the applicability rule is defined once in D1 | R79 §2 | Continued in R86 §2, PD66, PD67 ("D-85 continued") | Confirm |
| D-86 | Replacing an assessment never ends an objection's applicability; a decision's reliance footprint only grows | R86 §2 | None found | Confirm |
| D-87 | The coverage statement is computed over the same footprint by configuration alone; objections carry no restriction tag of their own | R86 §2 | None found explicitly (D-94(a) later narrows objection homes) | Confirm |
| D-88 | Sharing is qualified, not guarded; a rebind is refused unless every current reader of the new target can read the objection's home | R86 §2 | Amends D-80 | Confirm |
| D-89 | Relations have fixed target shapes: `favors` compares exactly two claim revisions, other kinds have one target | R86 §2 | None found | Confirm |
| D-90 | Resolutions and disputes are homed where the resolved objection may live (amended in PD67: possible homes are transitive) | PD66 §2; PD67 §2 | D-94 | Confirm as not decided (superseded by D-94) |
| D-91 | An objection applies through every target it has been bound to | PD66 §2 | D-94(b) | Confirm as not decided; its selection rule is kept inside D-94(b) (§3, item 1) |
| D-92 | The existence of an objection is not promised confidential; hidden-existence objections are outside the first product | PD66 §2; PD67 §2 (amended); R94 §2 | None found | Confirm |
| D-93 | Resolution is per binding | PD67 §2 | D-94; D-97 later limits a resolution's effect on standing to the target it assessed | Confirm as not decided (superseded by D-94) |
| D-94 | Simplified objection model: home scope or one registered review scope; carry or rebind keeps a target history; one resolution, labeled with what it assessed, settles the objection everywhere | R94 §2 | D-97 decides how clause (c) reads for standing (PD69: the two clauses "conflict for the standing of `K1`") | Confirm, with "settles everywhere" limited to workflow by D-97 (§3, item 4) |
| D-95 | The late-objection delta compares objection identities | R94 §2 | D-123 keeps the delta unaccepted as a product surface until its slice | Confirm |
| D-96 | The next review is by a reviewer from another model family | R94 §2 | Met: Core §18.1 "D-96 was met by the reviews of 6.9 to 6.11" | Confirm |
| D-97 | A resolution settles an objection for scientific standing only at the target it assessed; its workflow closes everywhere; a dispute applies through the resolution it disputes | R97 §2; PD69 (proposal) | None found | Confirm |
| D-98 | Clarifies D-64: an anonymous objection marks routes challenged like any objection but supplies no assessment, and no decision is refused because of it | R97 §2 | D-100's fourth completion relies on it | Confirm |
| D-99 | A supporting judgment may cite an applicable event directly as a terminal basis; a basis citing nothing establishes nothing; circularity is actual dependence | R97 §2 | Extended by D-100 | Confirm |
| D-100 | Root witnesses: a chain of support passes only through steps assessed valid and not invalid and ends at a terminal basis or at a valid step with no premises left, labeled "rooted in a valid argument, not in an event" | R100 §2 | Core §18.2: the first completion "is corrected in 6.15 so that a discharged hypothesis stops travelling (change history A.25)" | Confirm, with the author's four completions as corrected in 6.15 (§3, item 5) |

## 3. Ambiguities and their recommended resolutions

1. **D-91.** Core §1.1 and §18.2 call D-90, D-91 and D-93 "superseded by D-94", but the D-94 record says "D-91's selection of objections through every target in their history is kept, inside D-94(b)". Recommended: D-91 was never decided as such; its rule lives on as D-94(b). The core's wording is a harmless simplification, corrected at its next revision.
2. **D-16.** Confirmed in the D-37 record §2 ("Slice 1a split, with import and export in 1a-team"), yet core §16 still says the move of import and export to 1a-team "is kept, pending the owner". Recommended: confirm D-16; the sentence is stale and is corrected editorially at the core's next revision.
3. **D-35 and D-52.** D-35 let a person serve as review chair by assignment from a `manage` holder; D-52 moved chair appointment to the front end that opened the review, and the core follows D-52. Recommended: confirm D-35 as amended by D-52.
4. **D-94 and D-97.** D-94 says one resolution "settles the objection everywhere"; D-97 limits its effect on scientific standing to the target it assessed and closes only the workflow everywhere. Recommended: confirm both, D-94's "everywhere" read as workflow.
5. **D-98 to D-100.** Their records say the decision text is the author's and the quoted recommendation governs where it says less; D-100 carries four author completions "the owner may overrule", the first corrected in 6.15. Recommended: confirm them as applied in D1 1.20 and core 6.21.
6. **Statuses written by the author.** The supersessions and moot states of D-5, D-6, D-12, D-13 and D-17, D-10's extension by D-33 and D-11's move to Slice 4 were written by the author in candidate 6 and change history A.12, and no owner record states them. Recommended: confirm them as listed in §2.
7. **D-1 to D-19, D-20 to D-36 and D-47 to D-56.** Their owner acceptance is recorded only in the author's narrative (candidate 5 §18.2), in the proposal's §0.2 (paraphrased) or in candidate text ("Draft on these"); D-2, D-3, D-7, D-14 and D-15 were never re-confirmed after the candidate 6 restructure. This record is the confirmation core §16 asks for.

## 4. Sources

| File (`workplans/active/` unless stated) | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |
| `UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` | `0053686dad6d1ca88d6b95daa9c22120c8eb4a08c3f43dc58d6053735b3dcbdc` |
| `UPMS_Review_Handoff_Candidate_6_4/inputs/UPMS_Theory_Evidence_Memory_Proposal_v0.1.md` (identical copy) | `0053686dad6d1ca88d6b95daa9c22120c8eb4a08c3f43dc58d6053735b3dcbdc` |
| `UPMS_Theory_Evidence_Proposal_v0.1_Independent_Review.md` | `cf7433bf6fe7225ef096971ce2ec3e6b4c4af7c2f7776a66fc9b891da79b79b1` |
| `UPMS_Architecture_Manual_Review_Candidate_5.md` | `406cf3b44d1ece405bf6690b2aba0ba861d17a7abd116e604345362bd26bc750` |
| `UPMS_Architecture_Manual_Review_Candidate_6_1.md` | `d9246151302ba268569b89ffd95cc42905413b61cc9a489defb339dc1fe0b91a` |
| `UPMS_Architecture_Manual_Review_Candidate_6_2.md` | `0240825365cc66b645e3f78e52b790efe6ca4066f7490fd1e7ac6525c29662dc` |
| `UPMS_Architecture_Manual_Candidate_6_3_Change_History.md` (A.12) | `c2a7ded8dd9198a92989c81ca8216718b7a3af8ff2875bf48cce60c40775e571` |
| `UPMS_Architecture_Manual_Candidate_6_5_Change_History.md` (A.15) | `0fc9822778e3851fb7fec9593e1bfe150064e09a84982a02fe51aa4310ecd733` |
| `UPMS_Architecture_Manual_Candidate_6_17_Change_History.md` (A.27 index) | `c0012fd927e43d9932338a5479a0dd2b5e95d35d90d41259848ceaafbcc3583d` |
| `UPMS_Owner_Decisions_2026-11-03.md` | `c1455f6f11246f697d68be7a449472f28209826146bcf4940a761dcae7ebb79e` |
| `UPMS_Owner_Decisions_Math_2026-11-03.md` | `a1f0cce9e6963ef3ebdbc66e5f67ab4eb35fd28b2992d20fe8cdc3f3469b9297` |
| `UPMS_Owner_Decisions_6_2_Review_2026-11-03.md` | `e47594521218b5124b6d9914b6cc3c988520af29edaf1a4466d8ea7cf433a485` |
| `UPMS_Owner_Decisions_Math_Review_2026-11-03.md` | `161b6318ab3734357fd213ea98f47deb40f01bcdaeff2c33ce9313a24f09210f` |
| `UPMS_Owner_Decisions_6_4_Review_2026-11-04.md` | `20144a3a92753313d1163378c3bdf338509a0910962bdb44fd38f458104c9671` |
| `UPMS_Owner_Decisions_6_5_Review_2026-11-05.md` | `8cc6ffc8e9bf89119a92b0500ac4be3fee9775e0d818821bfb30985ee0aa59fa` |
| `UPMS_Proposed_Decisions_6_6_Review_2026-11-05.md` | `3a9fd1d4a46f70e115664e8233c6aad4fc07bde86a610a24442bd30ff1ed4236` |
| `UPMS_Proposed_Decisions_6_7_Review_2026-11-05.md` | `3a0741c43d9d71802f99c5cce148bba8ab0c19c33878fc0ce1c87c3640c99d8a` |
| `UPMS_Owner_Decisions_6_8_Review_2026-11-05.md` | `5e9b40d43746059cbd4f23ff671bab735af7eccec5b940d3a36890f24cec33e9` |
| `UPMS_Proposed_Decisions_6_9_Review_2026-11-05.md` | `4d5b32f04d94950b7cd0536f1874d0873c62623d41e8a201dc559f37159a56b6` |
| `UPMS_Owner_Decisions_6_11_Review_2026-11-05.md` | `e9f0bd7e0abfd80fcdd763a61bb9542a027dff726bb6fced4a1681f4bc033295` |
| `UPMS_Owner_Decisions_6_13_Review_2026-11-05.md` | `e4bf98de8acb0f4dc11f27ed521e085e0f78b6cb9715bfe60aaad28e4b8cf343` |
| `UPMS_Owner_Decisions_Retrieval_Translation_Economy_2026-11-05.md` | `34aef9d97785c9f2b861cf27074bd9679d78071723453fda1a620e043eab739c` |
| `UPMS_Owner_Decisions_Retrieval_Critique_2026-11-05.md` | `2a971426b0f3c631be7b9760540471046d65f7f930088a0d2b7123ef0002c951` |
| `UPMS_Owner_Decisions_Pilot_Languages_Evaluation_2026-11-05.md` | `2f7d25814aaa045e95902a13d6e5feaaf8be418ac27b293e4627e90f43d77e58` |
| `UPMS_Owner_Ratification_D1_1_16_Core_6_17_2026-11-05.md` | `7c5a079342ed548cb78c78fff42ddd27731062ec9d27a6d72544c7568ca25310` |
| `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| `UPMS_Owner_Ratification_D2_1_7_2026-11-06.md` | `f7c1d142cc67e05c2ac9e11ab3d60374d33d6878a78e113fd4bc6ada34a6d6d9` |
| `UPMS_Gate0_Owner_Questions_2026-11-06.md` | `14f95265796956beb409b6f732a8be114813c3c9c78edcc5002de5437bbf77a0` |
| `UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md` | `99c54e534a2e610360eacc2ce70ca6b1892d610191c6c2ee1923958611b34b03` |
| `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |

## 5. Changes from revision 1

| Finding | Change |
| --- | --- |
| F-G0-64 | §1 no longer says the 6.21 review checked every proposal finding; it quotes that review's scope limits, states that confirming the direction closes no technical finding, and offers a findings ledger |
| Editorial | The D-16 row cites §3, item 2 (revision 1 said §6); the duplicated header of §4's table is removed |
