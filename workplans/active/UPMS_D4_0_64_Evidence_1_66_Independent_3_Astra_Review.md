# UPMS D4 0.64 and Evidence 1.66 Review, Independent Round Three (Astra)

29 November 2026 · Read-only · SSDP 7.2.1

**Reviewer:** OpenAI GPT-6-based Codex, designated “Astra.” The precise serving-model suffix is not independently exposed by this harness.  
**Harness:** Codex shell tools, Python 3, SHA-256, in-memory change-map replay and textual falsification. No subagents.

This review is outside Claude’s author family. It is not blind: round two and the proposed repairs were available. Shared-family anchoring with earlier Astra reviews remains possible. Increment 11c’s implementation was neither inspected nor executed. No repository files were changed.

## 1. SERIOUS CHALLENGE

### SC-D462-01 — High, blocking — The proposed recovery is noncommitting, but its argument contract rejects the offered call

**Disposition: partially repaired; remains open as written.**

**Locations:** D4 0.64 §10.10, line 523; §12.1, line 556; §19, lines 960 and 971. Evidence 1.66 Q3-9(l), line 424; C-12.1-25, line 1062.

The chosen mechanism addresses the original architectural problem: a recorded offer can be re-delivered without offering the committing second call. It expressly counts re-delivered pages toward that second call’s release precondition.

However, §12.1 simultaneously specifies:

- `record_coordination{offer_ref, task_ref?, max_content?}`;
- “any other argument beside `offer_ref`” is refused with `plan_invalid{reason: argument}`.

The second statement rejects the two optional arguments expressly permitted by the first. C-12.1-25 repeats that prohibition. This is consequential because §10.10 requires the recovery to carry `max_content` and the request’s `task_ref`.

**Concrete counterexample:**

1. Session S receives an envelope-only key offer under named task T because no row fits.
2. Its envelope offers `upms_record_coordination{offer_ref: O, max_content: M, task_ref: T}`.
3. The caller follows that call verbatim, as Q3-9(k)/(l) require.
4. The literal §12.1 argument rule returns `plan_invalid{reason: argument}` before resolving O.
5. Removing T violates task propagation; removing M removes the recovery’s specified delivery bound. The required way forward is therefore not unambiguously executable.

The blanket prohibition also needs reconciliation with the continuation arguments required to finish a multipage re-delivery.

**Bounded repair:** State the allowed argument set explicitly, including `task_ref`, `max_content` and the applicable continuation form. Reject arguments outside that set before resolving the reference. Continue to prohibit write arguments such as `kind`, `key`, `value`, `request_id`, `declarations`, `key_offer_ref` and `key_choice`. Reconcile C-12.1-25 and exercise the complete offered call and subsequent continuations verbatim.

**Routing:** D4 specification and evidence. No D3 exception is needed for this repair. Core 6.30 §10.4.2 item 2 remains coherent; the candidate does not yet concretize its executable way-forward obligation consistently.

## 2. New findings

### F-D464-01 — Medium, blocking — The unproven-restore oracle omits authentication, visibility and session-binding prerequisites

**Locations:** D4 0.64 §12.6, line 592, compared with §§4.2, 7.2, 14.6 and 14.7, particularly lines 841–845 and 853–868. Evidence 1.66 Q3-9(j3)/(j4), line 424.

The new §12.6 says a contained scope returns `scope_contained` “as it refuses every agent request.” That is broader than §14.6:

- unauthenticated connections receive `unauthenticated`;
- ordinary visibility is checked before containment;
- callers without read eligibility receive `not_found_or_unauthorized`;
- every pre-restore session is ended after an unproven restore;
- `preview_ref` remains bound to its original principal **and session**.

Q3-9(j4) specifies only an unproven restore before scope review. That does not determine a unique response.

**Concrete counterexamples:**

1. Record preview P in session S, perform an unproven archive restore with credential replacement, then present S’s old credential and P. This satisfies the stated timing of (j4), but §4.2/§14.7 requires `unauthenticated`, not `scope_contained`.
2. Authenticate with the new credential and open S2. S has ended. P belongs to S, so P is a foreign-session reference under §12.6. Resolving P sufficiently to return `scope_contained`, while an unknown reference returns `not_found_or_unauthorized`, would defeat the required indistinguishable refusal. Applying session binding first instead contradicts (j4)’s unconditional oracle.

These are specification trajectories, not observed implementation disclosures.

**Bounded repair:** Preserve authentication and indistinguishable reference refusal explicitly before any containment response that could disclose a reference’s existence. Define (j4)’s credential, session and visibility state. A straightforward repair is to test the old preview reference’s foreign-session refusal after opening a new session, and separately test containment using an authenticated, otherwise-readable request. Do not make containment authorize lookup of another session’s preview.

This is the remaining part of **F-D463-01**, rather than evidence that the earlier retry-equivalence oracle should return.

### F-D464-02 — Low, nonblocking — Declaration inventory rows retain the superseded unconditional rule

**Locations:** Evidence 1.66 C-8.4-3, line 821, and C-19-8, line 1379; related T150, line 193. Compare D4 0.64 §19, line 971.

Both inventory rows still state that `record_coordination` requires declarations without naming the new re-delivery exception. D4 §19 now expressly excludes `offer_ref` re-delivery. D4 §8.4’s reference to **record-writing** operations can accommodate that distinction, but the inventory’s unqualified statements do not express it.

**Concrete counterexample:** A valid `offer_ref` call omits declarations as §12.1 requires. Q3-9(l) expects re-delivery, while an unconditional realization of C-8.4-3 expects `declarations_required`.

**Bounded repair:** Restrict those rows and T150’s missing-declarations fixture explicitly to the ordinary record-writing form. Retain a separate positive re-delivery fixture without declarations and a negative fixture with forbidden `declarations`.

## 3. Disposition of round-two findings

| Finding | Disposition |
| --- | --- |
| **SC-D462-01** | **Partially repaired, open.** Noncommitting re-delivery is an appropriate bounded mechanism. Its argument contract still rejects the required recovery call. |
| **F-D463-01** | **Partially repaired, open.** The unrestricted retry-equivalence oracle is removed. Surviving and missing preview records are distinguished correctly. The unproven-restore branch remains underdetermined: F-D464-01. |
| **F-D463-02** | **Repaired at evidence-design level.** Q3-9(d) now asserts unchanged deletion requests, schedules and schedule states, barriers, result records and idempotency entries on every page of both routes. Only release records may change. The schedule mutant expressly includes this origin. |

These dispositions concern the texts and designed discrimination, not executed cases or observed mutant kills.

## 4. Delta and contract checks

| Check | Result |
| --- | --- |
| Supplied identities | All six supplied hashes matched: the four delta files, round-two review and round-one request. |
| D4 change map | All **10** replacements matched exactly once, sequentially, and reconstructed 0.64 byte for byte. |
| Evidence change map | All **9** replacements matched exactly once, sequentially, and reconstructed 1.66 byte for byte. |
| Change scope | No changes outside the maps. The edits address the three findings and associated metadata, mappings and reopen text. The defects above are within that repair surface. |
| Appendix B | Correct: **718 covered, 3 later-slice, 22 not-testable, 3 owner-blocked, 3 partial, 31 structural; total 780.** These are design statuses, not execution results. |
| Second-call release precondition | §12.1 expressly makes each re-delivered page a release of the same offer. Once the argument conflict is repaired, completing its delivery satisfies the stated precondition. Q3-9(l) discriminates failure to count those releases. |
| Write behavior | The new form expressly creates no record and commits only release records. It excludes the committing second call from recovery. No new business-state write path is specified. |
| Offer-reference disclosure | Principal/session binding, indistinguishable refusal and argument-before-reference ordering are appropriate. The permitted argument set must first be made coherent. No runtime confidentiality qualification was performed. |
| Task accounting | Re-delivered content is charged again under D4 §10.10 and D2 1.14 §§2 and 7.3. The delta creates no exemption. |

**Envelope fit.** The new recovery removes the variable-length write arguments and continuation token. Its reference, bounded `max_content` and task reference introduce no evident unbounded-size dependency. Q3-9 applies the 32-reference-token, escaped-JSON task-reference boundary to (l) and requires the whole envelope to fit.

That is a suitable designed check, **not a measured fit result**. I did not tokenize a realized envelope; the system Python lacks `tiktoken`. Fixed-size fields alone do not prove that the complete envelope is within 256 tokens.

**The 2,000-token tool budget.** The revision adds an option to an existing tool, consistent with core §10.4.2 item 5, and retains the aggregate cap. The option and conditional declaration requirements consume definition space. CM-7 and C-19-2 still require measuring the complete tool-definition set. No realized updated tool definitions were inspected or counted, so remaining headroom is unestablished.

**Restore derivation:**

| Fixture | Derivable outcome |
| --- | --- |
| **j1** | Re-delivery follows after a proven, credential-replacing restore when the session and result survive, authentication uses the new credential, and the ordinary preview-validity and delivery conditions hold. New confirmation tokens are issued only on completion; old opaque tokens remain invalid. |
| **j2** | A missing preview result receives the unknown-reference refusal. §14.4’s retry receipt does not recreate that result or make reference lookup equivalent to retry. |
| **j3** | `unauthenticated` follows for the old credential **when credentials were replaced**. The fixture should retain that explicit binding: §14.7 also permits restore paths that preserve credentials. |
| **j4** | Not uniquely derivable from its stated conditions. See F-D464-01. |

## 5. Recorded tensions against relied-on D1 and D2 authority

I searched active and archived workplans and semantic history using current and predecessor identities—D1 1.22/1.20 and D2 1.14/1.11—their filenames, F-46.2, SC-I11A-01 to -03, SC-R10-A/B, F-D122-01 and F625-01, with challenge, tension, contradiction and ambiguity terms. I inspected the relevant owner-question and ratification passages. This was a targeted search, not a complete semantic rereview of all matching records.

| Binding | Recorded entries examined | Recorded asserter and status |
| --- | --- | --- |
| D2 §6; core §10.2; D4 §10.3 | OQ16 §8: ordering dimensions and task association, SC-I11A-01 | Claude’s record attributes the challenge to Astra. OQ22 §3 and D-199 retain it as open. |
| D1 exact-absence meaning; D4 §10.4 | OQ16 §8: tier quantification and unembedded A delta, SC-I11A-02 | Claude records Astra’s challenge, the stronger implementation reading and a proposed disposition. OQ22 and D-199 retain it as open. |
| Temporal meaning; D4 §§5.2, 10.1 | OQ16 §8: advertised valid-time filtering without its field, SC-I11A-03 | Claude records Astra’s challenge and the implementation refusal. OQ22 and D-199 retain it as open. |
| D1 F-46.2; core §7.4; annex T148 | OQ16 §11: E2 exclusion, per-entry/per-segment readings, availability and disclosure implications, and rebuild limitations | Claude records the investigation, earlier Astra treatment and Claude review rounds. The requested ruling remains open in OQ22 and D-199. |
| D1/D2 documentary and accounting history | D1 ratification carries F-D122-01; D-191 carries F625-01 and records the D2 1.14 accounting ratification; D-197 carries the documentary debts forward | Claude’s records of owner decisions and earlier review findings. These are recorded dispositions, not fresh validation. |

No additional previously unraised D1/D2 tension was established by this search. This review does not close the entries above.

**Coverage limit:** The native GitHub issue query failed to connect to `api.github.com`; live issue status was not refreshed. Private correspondence was not searched. No conclusion assumes those sources contain no tensions.

## 6. Files and SHA-256 bindings

Repository paths below are relative to `workplans/active/` unless stated otherwise. Parent and coordination documents were read selectively. Search-only hits are not represented as complete document reviews.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64.md` | `8d12cad68cc15992987c5c8ae76c8ebac87110d3e9f06193d915ca072ebe01fc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64_Change_History.md` | `591bdbf2ffa1111ffa7f9c09a7eb663da6d0d327235c234a7e1fb547509057be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66.md` | `128036e6acdc893075b81a225796fc7017fe07edba684cd572355140b78d2812` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66_Change_History.md` | `67063c148fa1842a8876f93ec8fd36a6de74c327d26862c38a2b1f4330828cc9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63.md` | `3d7ab2457d7f6cc8733e4c1a883cff26292c6ff4efb260e0c4268e6d5e8ab0b9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65.md` | `0b58f7e8463245996c10b300190429b9f07f5397f84a1b27b03fc5e9a490412a` |
| `UPMS_D4_0_63_Evidence_1_65_Independent_2_Astra_Review.md` | `0519be4d8d1be665b10b7b2c0c4a92e8cddcb50997b4a12467a4463d9a8e804b` |
| `UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md` | `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md` | `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` | `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61` |
| `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md` | `3bada12f785e20ea4466930d735581037382da2214f793ecb00af225d338e37d` |
| `UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` |
| `UPMS_Owner_Questions_22_2026-11-29.md` | `72a8ea9256fa4c5d17a6216f7782f4e2c2bdc8f1d24eb9bd7ed474b8d08ef4ed` |
| Repository `AGENTS.md` | `008ce5195a4a03c0dc99c7e5c6e217263ddea2b4e3abd1124528cdc5f8e0047b` |
| Repository `history/SEMANTIC_EVOLUTION.md` — targeted search | `65b480d87525d1389b9007067a6962af905346d4559293e5032fd328e444ac43` |

Procedural sources read under `/home/samjin/.codex/skills/software-implementation/`:

| File | SHA-256 |
| --- | --- |
| `SKILL.md` | `2342cdde6b5f6f5713db95aeb7e8fb20464784d671991f9a0aa12df5bf25f620` |
| `references/specification-and-implementation.md` | `37e463959fbd08bedf0c06d2010b4b7a7473b6252fa75c1755e96a4d5c139aba` |
| `references/testing-and-validation.md` | `ad94b0a98443a81ed35ac1ccc6a90beb067ae81fa7faf61317a7efdeb4c044c0` |

## 7. Findings, realized results and variants

**Material findings:** The executable-recovery contradiction in SC-D462-01 and the restore/refusal ambiguity in F-D464-01. F-D464-02 is a nonblocking evidence-inventory reconciliation. No empirical scientific or retrieval-quality finding is claimed.

**Realized results and null envelope:** I produced structural results—hash verification, exact change-map replay and inventory counts—and this review is evidence for an owner decision. I examined the changed contracts, relevant parent clauses, refusal ordering, release accounting, restore branches and designed evidence discrimination. I did not produce, run or independently review realized 11c behavior, restore executions, database integration, mutation campaigns, rendered-envelope token counts, tool-definition token counts, performance, retrieval quality or comprehensive security qualification. Materiality here means a defect capable of changing contract conformance, disclosure behavior or the ratification decision.

**Variants:** I compared two textual package versions, predecessor 0.63/1.65 and candidate 0.64/1.66. No product variant was implemented or selected and no held-out data were used. Structural counting probes were refined during inspection; the final count includes both C-series and N-series inventory rows. Earlier author/reviewer search history was not reconstructed, so this is a local comparison count, not a campaign-wide variant count.

**Persistence:** This response is the review record. Under the read-only scope, no repository copy was created. The existing review-record area in `workplans/active/` remains the proposed destination for owner-managed retention.

## 8. Recommendation

**NO-PASS — D4 0.64 and evidence 1.66 are not yet fit for owner ratification.**

Repair the offer form’s allowed-argument contract and make the restore fixtures and refusal precedence jointly consistent. The cancelled-schedule evidence repair is sufficient at specification level.

