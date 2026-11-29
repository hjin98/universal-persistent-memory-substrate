# UPMS D4 0.63 and Evidence 1.65 Review, Independent Round Two (Astra)

29 November 2026 · Read-only · SSDP 7.2.1

**Reviewer:** OpenAI GPT-6-based Codex, designated “Astra.” The precise serving-model suffix is not independently exposed by this harness.  
**Harness:** Codex shell tools, Python 3, SHA-256, in-memory change-map replay and textual falsification. No subagents.

This review is outside Claude’s author family. It is not blind: the previous review and proposed dispositions were available. Shared-family anchoring with earlier Astra reviews remains possible. Increment 11c’s implementation was neither inspected nor executed.

## 1. SERIOUS CHALLENGE

### SC-D462-01 — High, blocking — The key-offer exception remains incompatible with the unchanged parent

**Disposition:** Not resolved. The omission is now explicit, but the proposed exception changes a parent obligation.

**Locations:**

- D4 0.63 §10.10, line 523; R-37, line 1076; §25, line 1083.
- Evidence 1.65 Q3-9(l), line 422; C-10.3-22, line 936.
- Accepted core 6.30 §10.4.2 item 2, lines 992–997.

Core §10.4.2 expressly includes key offers among content-bearing responses. Its envelope carries “the cheapest call that would obtain the rest”; when the agent requests less than any item needs, the envelope still supplies “the cheapest way forward.” It specifies no key-offer exception.

D4 now requires no recovery call, and Q3-9(l) requires **no next call**. R-37 and §25 make recovery conditional on somebody subsequently wanting it. That is stronger than disclosing an unresolved implementation limitation: it specifies behavior contrary to the unchanged parent.

**Concrete counterexample:**

1. Similar open coordination records exist, and the named task has sufficient allowance.
2. The caller requests a key offer with `max_content` below every offer row.
3. D4 and Q3-9(l) require an envelope containing counts and no next call.
4. Core §10.4.2 requires that envelope to supply a way forward.

The manual’s instruction to ask again with a larger `max_content` is not information delivered in the required response. D4 §12.1 correctly prevents using the committing second call as recovery; that restriction does not remove core’s envelope obligation.

**Bounded repair:** Either specify a bounded, noncommitting way forward that satisfies the parent, or obtain an explicit D3 ruling/revision permitting this scoped exception and reconcile D4 and its evidence with it. Until then, retain the omission as an unresolved parent-conformance obligation, not a completed repair.

**Routing:** The current mismatch is in D4. Retaining the proposed exception requires D3 authority. This finding does not establish that core itself is unrealizable.

**Correction to round one:** My earlier suggestion to narrow the claim was incomplete: naming the limitation cannot, by itself, authorize an exception to the parent. It needed this explicit authority qualification.

## 2. New findings

### F-D463-01 — Medium, blocking — Q3-9(j)’s restore-equivalence oracle is not derivable

**Owner:** D4 evidence specification.

**Location:** Evidence 1.65 Q3-9(j), line 422, compared with D4 0.63 §§6.2, 12.6, 14.4 and 14.6–14.7; particularly §14.4, line 743.

The oracle is:

> The answer a retry of the preview’s own request gets after that restore.

A request retry and a `preview_ref` lookup have different contracts. Retry uses principal-scoped idempotency and restore receipts. Reference re-delivery requires a recorded preview bound to the caller’s principal **and session**. No general equivalence is specified.

**Concrete counterexample:**

1. A refused `delete_confirm` records a fresh preview and a terminal `void` receipt.
2. Restore recovers the decided operation and its receipt, but the preview’s result record is missing—the case §14.4 explicitly supports.
3. Retrying the original request returns its receipt, with the result record identified as missing since restore.
4. `delete_preview{preview_ref}` cannot resolve a surviving recorded preview. Under §12.6, it receives the indistinguishable reference refusal.

These are different conforming answers. Q3-9(j) would reject them.

Session replacement supplies another distinction: an unproven restore ends existing sessions, whereas the idempotency key in §6.2 does not include session identity.

**Bounded repair:** Replace the unrestricted differential oracle with specified restore fixtures and independently derived outcomes. Distinguish at least:

- surviving preview and surviving session after a proven restore;
- missing preview/result record;
- ended session after an unproven restore;
- replacement credentials and invalidated opaque tokens.

State authentication, containment, eligibility and delivery conditions for each. Compare retry and re-delivery only where D4 actually entails agreement. A fixed-length result identifier is not automatically an old opaque token.

### F-D463-02 — Medium, blocking — Cancelled-schedule re-delivery still lacks the no-mutation assertion

**Owner:** D4 evidence specification.

**Locations:** Evidence 1.65 Q3-9(d), line 422; C-12.6-31, line 1112. D4 0.63 §12.6, line 592.

Q3-9(a) explicitly prohibits added deletion state before confirmation. Part (b) imports the same counts. Part (d) checks both fresh-preview routes, status, task reference and completing-page token, but does **not** import the unchanged-state assertion.

The review request says this assertion is present in (d); the pinned evidence text does not contain it.

**Concrete surviving mutant:** Only when a preview originates from a cancelled scheduled deletion, re-delivery creates a new deletion schedule. Both routes still return the expected `preview_changed` pages, charge the correct task and issue a token only on the completing page.

Parts (a) and (b) exercise different preview origins. Part (d)’s listed observations and part (k)’s accounting checks can all pass.

**Bounded repair:** Apply the no-mutation invariant explicitly to both routes in (d), including their continuation pages. Compare deletion requests, schedules and their states, barriers, result records and idempotency entries, allowing required release/accounting changes. Instantiate the schedule-on-re-delivery mutant specifically for this preview origin.

Until then, C-12.6-31 overstates the designed coverage of that branch.

## 3. Disposition of round-one findings

| Finding | Disposition |
| --- | --- |
| **SC-D462-01** | **Open.** The limit is explicit and respects §12.1’s prohibition on premature commitment, but conflicts with unchanged core §10.4.2. |
| **F-D462-01** | **Repaired as a task-propagation evidence-design gap.** Q3-9(k) requires every applicable operation/next-call-kind pair, follows arguments verbatim, and checks named-task charging rather than default-task charging. It includes `get_context`, key offers and continuations. This does not resolve the separate key-offer contract conflict. |
| **F-D462-02** | **Repaired.** D4 §12.6 specifies `plan_invalid{reason: argument}` for both forbidden pairings and makes that judgment precede reference resolution. Q3-9(e), including foreign references, now derives its discriminator from D4. |
| **F-D462-03** | **Partially repaired.** D4’s nonmutation rule is explicit; (a) and (b) assert it; (i) exercises changed authorization and descendants. The cancelled-schedule branch remains underasserted, and the new restore oracle is unsound: F-D463-01 and F-D463-02. |

These are specification-review dispositions, not observed mutant kills or implementation acceptance.

## 4. Delta and evidence checks

| Check | Result |
| --- | --- |
| Supplied identities | All six supplied hashes—four candidate/map files and the round-one request/review—matched. The four delta files retained those hashes at completion. |
| D4 change-map replay | All **9** replacements matched exactly once, in sequence, and reconstructed 0.63 byte for byte. |
| Evidence change-map replay | All **8** replacements matched exactly once, in sequence, and reconstructed 1.65 byte for byte. |
| Change scope | No changes outside the maps. Edits address the four findings and associated metadata, mappings and reopen text. The key-offer edit nevertheless changes an inherited obligation. |
| Task accounting | Releasing earlier pages again remains chargeable again under D2 1.14 §§2 and 7.3. The delta introduces no exemption. |
| Q3-9(i) | Its `preview_changed`/no-token oracle follows the new §12.6 rule for changed target effects or authorization, assuming the reference itself remains valid and session-bound. |
| Q3-9(j) | Not generally derivable; see F-D463-01. |
| Q3-9(l) | Derivable from candidate D4, but not conforming to the unchanged core; see SC-D462-01. |
| Mutant discrimination | On paper, (k) discriminates dropped task references; (e) discriminates an externally visible reversal of argument-validation precedence; (i) discriminates stale-preview delivery. The schedule mutant is discriminated for (a)/(b), but not the origin-specific variant in F-D463-02. No mutant campaign ran. |
| Appendix B counts | Correct and unchanged: **717 covered, 3 later-slice, 22 not-testable, 3 owner-blocked, 3 partial, 31 structural; total 779.** Arithmetic does not establish coverage adequacy. |

No additional unrelated semantic edit was found. No runtime fit, security, deletion or restore qualification is established by these checks.

## 5. Recorded tensions against relied-on D1 and D2 authority

I searched active and archived workplans and semantic history using current and predecessor revision identities, clause locators and finding identifiers, including D1 1.20/1.22, D2 1.11/1.14, F-46.2, SC-I11A-01 to -03, SC-R10-A/B, F-D122-01 and F625-01, with ambiguity, contradiction and tension terms. I then read the relevant current owner-question and ratification passages. This was a targeted locator search, not a semantic rereview of every matching file.

| Binding | Recorded entries and status examined | Recorded asserter |
| --- | --- | --- |
| D2 §6; core §10.2; D4 §10.3 | OQ16 §8 records SC-I11A-01 on baseline ordering and proposes task association first. OQ22 §3 and D-199 retain the question as open. | OQ16 is Claude’s record attributing the challenge to Astra. |
| D1 exact-absence semantics; D4 §10.4 | OQ16 §8 records SC-I11A-02, the stronger implementation reading and unresolved tier quantification. OQ22 and D-199 retain it as open. | Claude’s record attributing the challenge to Astra. |
| Temporal semantics; D4 §§5.2, 10.1 | OQ16 §8 records SC-I11A-03 and refusal of valid-time filters as the implementation limit. OQ22 and D-199 retain it as open. | Claude’s record attributing the challenge to Astra. |
| D1 F-46.2; core §7.4; annex T148 | OQ16 §11 records the E2 tag/coverage tension, competing per-entry/per-segment readings, current exclusion and its limitations. OQ22 and D-199 leave the ruling open. | Claude, attributing the investigation to Claude review rounds and earlier Astra treatment. |
| D1/D2 documentary debt | Ratification records carry F-D122-01 and F625-01 forward. D-191 records the accounting revision’s ratification; this is a recorded authority disposition, not fresh empirical validation. | Claude’s records of owner decisions and earlier findings. |

No additional previously unraised D1/D2 tension was established by this targeted inspection. None of the open entries above is closed by this review.

**Coverage limit:** The native GitHub issue query failed to connect to `api.github.com`; issue status was not refreshed. Private correspondence was not searched. The decision below does not assume those sources are empty.

## 6. Files and SHA-256 bindings

Paths are relative to `workplans/active/` unless prefixed otherwise. Parent documents were read selectively at the relevant clauses. Search hits alone are not represented as complete file reviews.

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63.md` | `3d7ab2457d7f6cc8733e4c1a883cff26292c6ff4efb260e0c4268e6d5e8ab0b9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63_Change_History.md` | `955cfd731a5aab9292d943842cf36e882d5badf668cab89d2932e645fb1e2820` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65.md` | `0b58f7e8463245996c10b300190429b9f07f5397f84a1b27b03fc5e9a490412a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65_Change_History.md` | `6d456b6c5497be7537d880803f173c960a4a9600738148b5fd8e979092a9249d` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_62.md` | `873b2785c53d9a9e64deebf80cc76270ff703093373d9602deda1514d1be9738` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_64.md` | `9583b14a41f5dca16d5c72803aafd15fb4916d191d2b9e4519269e66ab83ea79` |
| `UPMS_D4_0_62_Evidence_1_64_Independent_Astra_Review.md` | `cd88bfe446ac2c78c95db17e30587cd54c7548ec4a47ac68446a61e78b6c713e` |
| `UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md` | `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_30.md` | `2b7c93b77637aac64f436f7086d12cc0759d42ca820740f544a809476b4d19f7` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` |
| `UPMS_Owner_Decision_Recovery_Fit_Increment_2026-11-29.md` | `ace3c099816ed1ad3957bd892c70bda1d619fbf3044ef6203d2a090e3f5dcf5e` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` | `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61` |
| `UPMS_Owner_Ratification_D4_0_61_Evidence_1_63_Increment_11b_2026-11-29.md` | `3bada12f785e20ea4466930d735581037382da2214f793ecb00af225d338e37d` |
| `UPMS_Owner_Questions_16_2026-11-27.md` | `33bd1e7780f8ec32053f2fe2cf9e875f705e59675cc506b84016c115265db160` |
| `UPMS_Owner_Questions_22_2026-11-29.md` | `72a8ea9256fa4c5d17a6216f7782f4e2c2bdc8f1d24eb9bd7ed474b8d08ef4ed` |
| Repository `AGENTS.md` | `008ce5195a4a03c0dc99c7e5c6e217263ddea2b4e3abd1124528cdc5f8e0047b` |
| Repository `history/SEMANTIC_EVOLUTION.md` — searched | `65b480d87525d1389b9007067a6962af905346d4559293e5032fd328e444ac43` |

## 7. Findings, null envelope, variants and recommendation

**Material findings:** The unresolved parent-conformance challenge SC-D462-01 and new findings F-D463-01 and F-D463-02 above. No empirical scientific or retrieval-quality finding is claimed.

**Realized results and null envelope:** I produced structural verification results—hash checks, exact change-map replay and inventory counts—and this review as evidence for an owner decision. I did not produce, run or review realized increment-11c behavior. Examination covered the textual delta, applicable parent clauses, proposed oracles, counterexample trajectories and recorded authority tensions. It excluded implementation, database/daemon integration, executed mutations, measured envelope fit, production restore/deletion behavior, retrieval quality and performance. Materiality was judged by parent conformance, unauthorized state-change risk and whether the proposed evidence could accept incorrect behavior or reject conforming behavior.

**Variants:** One successor package was evaluated against one predecessor package. These were two document revisions, not competing executed analyses or implementations. No parameter search, held-out-data reuse or empirical survivor selection occurred. Earlier author trials were not reconstructed; no whole-lineage optimization claim is made.

**Persistence:** No repository files were changed. This response is the review record; filing an immutable copy remains with the caller.

**Recommendation: NO-PASS.** D4 0.63 and evidence 1.65 are not yet fit for the owner to ratify together. Resolve the key-offer parent exception, replace the unrestricted restore oracle and close the cancelled-schedule nonmutation assertion gap. This recommendation makes no acceptance decision about increment 11c.

