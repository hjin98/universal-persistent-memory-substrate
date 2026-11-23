# UPMS Slice 1a-core Increment 13a Review (Astra)

## 1. Reviewer and scope

- **Reviewer:** Astra, GPT-6, OpenAI family, through the Codex harness.
- **Date:** 23 November 2026.
- **Independence:** This is the **additional same-family review**. Sol and I share the OpenAI family; this does not satisfy the required outside-family review of Sol’s implementation.
- **Governing protocol:** SSDP **7.2.1**, explicitly bound by the approved workplan.
- **Candidate:** `dfff846bc9fcb2e476e8c26d1fb001b1fbaf4c5a`.
- **Parent:** `8a9f796f878cd01ed10fb2c833bb4bdfa0f712ef`.

I reconstructed the applicable contracts, inspected the executable delta and surrounding dependencies, and reviewed the tests and all 62 `c13a_` mutant definitions. I created, modified, renamed and deleted no files. I ran no tests, database operations or implementation programs. Read-only checks covered hashes, Git identity and literal mutant-anchor matching.

**Decision: NO-PASS within increment 13a’s stated scope.** Concrete implementation counterexamples follow; this decision does not depend solely on missing runs.

## 2. Files and hashes checked

All **36 supplied hashes match**. The candidate worktree was clean at inspection.

Prefixes below are exact repository-relative paths:

- **W:** `workplans/active/`
- **S:** `.dev/wt13/src/upms/`
- **T:** `.dev/wt13/tests/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| W `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| W `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| W `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| W `UPMS_Slice_1a_Core_Increment_12_Repairs_Claude_Review.md` | `9baeb7eca9019df55d9b5a0a49626e571ad4c8664c8fdca8e5334a31d3d6379b` |
| `.dev/runs/s13a/brief.md` | `6a7ce2daaaa424f8c33426108eb73f71b07615fa2f89a4d1513e9207df2a2f22` |
| `.dev/runs/s13a/report.md` | `22034bcf1e616e0b8fef7b96878e77bf6db105f29987af53cba60fad8376ed0e` |
| S `README.md` | `547c4ad8c8b12c7e9516e0e8b675c679be8ace7dbef1416eebffe3c714e3afc8` |
| S `authz.py` | `8acc972e71dc69e1bc6198f252a55b655716351ce85b200c16e743be383e0851` |
| S `capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |
| S `checkpoint.py` | `e323ac0458af81e152aea207366fae0b8ec91ed5e81dfe8c229bd820e31072db` |
| S `cli.py` | `a5aede9282df14ac152d3872369cfa2110a0a56abc92e82cb6d3135c4e00bdb3` |
| S `coordination.py` | `0e40c320e61f042d125b9342993fa11ceb0b7ef7b56b83d8469ea6b19e60bb11` |
| S `daemon.py` | `4fd0a1aa41bdf6f8bb652c41b0fd9b54f155172eb556bb77481f103ecac49ecf` |
| S `db/migrate.py` | `af527bb10559ce9fc52ca19130d5e7b83357bb28517095061e5680fc2ae2200d` |
| S `db/migrations/0012_coordination_overview.sql` | `7bb4fe05d96b31ef8cb20b2e69e34c070c1852ab00c31f9a31a34d4d7c97ff66` |
| S `delivery.py` | `d09cbd05d8dfefd660d86dc8c3d575c76a98eb3a02082fd26b925791c0962d6e` |
| S `index_jobs.py` | `9da19201ebd1a2d4393216689d731b4d31f44101f3dec905d3c40cd8506fce04` |
| S `mcp.py` | `5a4489a9cddde6d26886adb3c44204684a3bf22afe89dc8a7e0a0cf5ab037ce1` |
| S `overview.py` | `fffac0b0ad81be477c091f38ed2ac2e91d802934ab2cd66f9ff7aa70fd8f14c7` |
| S `reads.py` | `4dfff0ea9de3ed76960e68c803a8598d4ad476b86f9daabe55396f3f7b9157c5` |
| S `release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` |
| S `rendering.py` | `d33f9c389b4c01df4518b94a2c80319caeaa37633728b847bf17d87899dbc3da` |
| T `README.md` | `a1e8a5fc8d6039734810cbfde68cf5d70f93a49a42a38411c4705b21f9bf023e` |
| T `review_mutants.py` | `3b4deb9d95c1dd6f2a2e6b1d965c0f782cf737c94a23d43e6f8069e1e376d3a7` |
| T `test_coordination.py` | `9de243f19da02285d0f113d30434463b5d988adf90ce3d36bdbdbf0a8612cc31` |
| T `test_migrate.py` | `819f8421f39678a914fb5c71ca8017bd6b3ca6b6b60035219a1391d0facfa9fe` |
| T `test_overview.py` | `43066fa536ccb1b1a4d269d4f89f309296c7974ecb68d24c059039eb0705e566` |
| T `test_session_capture.py` | `0cf12b1c2629f9f7e151c8a71f17caf399e97e4539beb3afcf8271a20620018f` |
| T `test_skeleton.py` | `e48b1eb360619742a13c4fc769f8a8b543b61c115268243403974f76a45d4e47` |
| S `committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` |
| S `outbox.py` | `a60cd08c25075b6f17e486e37c1225c2fdd0af5730f2169ec6febb7e2ef519ea` |
| S `tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` |
| T `base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |

Additional authority and disposition records checked:

| File under W | SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |

Hash verification establishes identity, not conformance or acceptance.

## 3. SERIOUS CHALLENGE

### SC-I13A-A01 — Restricted registry membership versus creation and uniqueness

**Disposition of Sol’s challenge: upheld as an unresolved contract ambiguity. Blocking for an unqualified acceptance of this admission behavior.**

**Owners:** D3 core §§5.4 and 10.1; its D4 concretization in §§5.2, 7.2 and 12.1. This is not a numerical-method issue.

**Location:** `coordination.py:151–171`, particularly the unrestricted existence lookup and duplicate refusal.

**Counterexample:**

1. A registry entry with identifier `secret-project` exists in the caller’s writable scope but carries a restriction the caller cannot satisfy.
2. The caller requests an offer for that identifier. The unreadable entry is withheld.
3. After receiving the empty offer, the caller submits `new{label: "secret-project", language: "en"}`.
4. The unqualified-key branch returns `revision_conflict{reason: duplicate_key}`.
5. In an otherwise equivalent database without that entry, the request creates the key.

The caller learns membership despite the offer’s filtering. The system-qualified branch similarly distinguishes an unreadable existing entry from an absent entry through refusal versus creation. Replacing the duplicate error with a generic refusal alone would not remove that distinction.

**Required disposition:** The owning contract must explicitly reconcile extension rights, globally unique identifiers and restricted membership. It must specify whether equality testing is permitted and for whom, or change admission/namespace behavior to preserve the intended confidentiality boundary. Implement and test the accepted rule afterward.

D-147 permits regular implementation and review decisions; it does not authorize this review to accept a new disclosure policy. I do not close the challenge by calling the leak a harmless residual.

## 4. Implementation findings

Locations in this section use the **S** prefix defined above.

### F-I13A-A01 — High, blocking: `expand` reveals an unreadable record’s existence/type

**Location:** `daemon.py:639–658`; `overview.py:252–256`; contrast `reads.py:198–214, 286–306`.

**Contract:** D4 §7.2, indistinguishable refusal.

**Counterexample:**

```text
expand{revision: R, span: 0}
```

- If `R` is an unreadable coordination revision, the daemon’s database lookup selects the coordination branch before authorization. That branch passes `span` into `overview.get`, which rejects it as `plan_invalid{reason: argument}`.
- If `R` is an absent, syntactically valid revision, the ordinary expand path accepts `span: 0`, then returns `not_found_or_unauthorized`.

Thus a valid public request distinguishes a hidden coordination revision from an absent revision. No timing measurement is needed.

**Bounded repair:** Perform a common authorized target lookup before dispatching on record kind, with identical absent/unreadable behavior. Apply kind-specific argument handling only after that boundary. Add paired absent/hidden tests using valid `span` and `neighbors` arguments, plus a mutant that restores pre-authorization dispatch.

This finding independently establishes NO-PASS.

### F-I13A-A02 — Medium, blocking: targeted coordination expansion inherits proactive archive filtering

**Location:** `overview.py:101–115, 300–308`; `coordination.py:645`.

**Contract:** D4 §7.1 limits archive filtering to proactive routes; core §12.2 says archived records remain fully retrievable on request.

**Counterexample:**

1. Coordination revision `R` is readable by the caller.
2. Its canonical `archive_state` becomes archived.
3. `expand{revision: R}` passes the explicit `authz.require` in `overview.get`.
4. `Projection` nevertheless replaces the caller’s route with `"proactive"`.
5. `state.usable(R)` rejects the archived revision, no targeted line is assembled, and expansion returns `not_found_or_unauthorized`.

The generic event expansion path does not impose this proactive filter.

**Bounded repair:** Preserve explicit-read eligibility for targeted expansion and its required supporting records. Keep proactive filtering for overview membership. Test that an archived coordination record leaves the hub while remaining explicitly expandable. This requires no new archive operation.

### F-I13A-A03 — Medium, blocking: the assembly deadline does not bound Python projection work

**Location:** `overview.py:84–98, 284–324, 365–394`; `coordination.py:677–691`.

**Contract:** D4 §11.3: the read-time budget includes whole-L0 assembly.

**Counterexample trajectory:**

1. The last database query before relationship construction finishes just before the deadline.
2. `projection_rows` enters its pairwise loop over open coordination records.
3. That loop performs normalization and potentially quadratic edit-distance work for each pair, with no deadline check.
4. The next deadline observation occurs only after this work, at another SQL call or the final `scan.check()`.
5. Fingerprinting, serialization and page fitting likewise perform unchecked Python work before that final check.

Increasing the eligible population increases work performed after the deadline. Returning a stale marker afterward does not make the preceding work budget-bounded.

**Bounded repair:** Carry the same deadline through relationship construction, projection enumeration and serialization/page fitting, checking at bounded work intervals. Avoid requiring the complete pairwise population before returning a bounded partial result. Add an adversarial deterministic test that advances the clock during these loops, rather than raising at the first check.

**Evidence limit:** I did not measure an overrun on this host and assert no latency magnitude. The finding is the missing enforcement path; real 200 ms qualification remains separate.

### F-I13A-A04 — Medium: decision `index` results retain full purpose prose

**Location:** `overview.py:58–69, 407–412`; `coordination.py:671–674`.

**Contract:** D4 §10.8 specifies overview `index` as line titles, handles, status and counts.

**Counterexample:**

1. Record a decision whose purpose contains a distinctive paragraph.
2. Request `get_overview{detail: "index"}`.
3. `Line.public` copies the complete `decision` dictionary, including `purpose` and `display`.
4. `_line_text` emits that display, which repeats the purpose.

The index therefore retains excerpt-level prose. A sufficiently large accepted purpose can also prevent the decision from fitting the smaller layer, defeating the offered fallback to `index`.

**Bounded repair:** Define a compact decision-index projection retaining required status and qualification labels, with a handle to the fuller decision. Omit full purpose/display prose from that layer. Test both absence of a purpose sentinel and successful compact projection of a long-purpose decision.

### F-I13A-A05 — Low, nonblocking: UTC repair misses the decision’s display string

**Location:** `coordination.py:668–674`.

**Counterexample:** With the database session using a non-UTC zone, `effective_interval` is normalized through `_utc`, but `display` interpolates the original `TimestamptzRange`. Its string representation uses the original datetime endpoints, so the same response contains UTC structured endpoints and local-offset display endpoints.

**Bounded repair:** Construct the display from the normalized bounds, retaining the interval’s endpoint semantics. Assert UTC in both JSON fields and rendered decision text under a non-UTC database session.

Claude’s helpers correctly repair the due-date and overview-time paths inspected; the repair is incomplete for this display path.

### F-I13A-A06 — Medium evidence finding: several mutant claims exceed their discriminating evidence

**Locations:** T `review_mutants.py:1916–1921, 1964–1966`; T `test_overview.py:113–132`; T `test_coordination.py:171–186`.

**Concrete counterexamples to the evidence claims:**

- `c13a_decision_wrong_kind` and `c13a_decision_validated` replace refusal codes with different refusal codes. Their intended tests can kill them while both mutants still refuse every prohibited decision. Those kills establish error-code fidelity, not rejection of wrongly admitted decisions.
- `c13a_task_ref_legacy` is described as preserving previous budget **charges**, but its test seeds a legacy allowance of 999 and no legacy release charge. An implementation that preserves the grant while ignoring historical spending would pass that test.

**Bounded repair:** Retain the error-code mutants under narrower claims; add admission mutants that make the prohibited branch actually reachable and verify that no prohibited coordination row commits. Seed a nonzero legacy `C_ref` charge, then verify combined historical/current debits and eventual exhaustion.

The mutant runner counts named-test failures, including errors. An intended-test kill must therefore be inspected for the intended assertion; setup, SQL or integrity failures are not automatically evidence for the named semantic claim.

## 5. Readings I-112 to I-120

These dispositions concern conformance readings, not owner ratification.

| Reading | Disposition |
|---|---|
| **I-112** | Supported within the inspected scope. Session-specific authorship, curator authority, attributed unsuccessful actions and atomic applied transitions follow the relevant branches. Broader regression remains unexecuted. |
| **I-113** | Lexical normalization, distance and shared-token implementations are consistent with the stated bounded reading. Registry admission remains challenged by SC-I13A-A01. Embedding similarity remains deferred. |
| **I-114** | Offer custody and page-release proof are substantially supported: identity/session binding, release-backed enumeration and retry filtering are present. This does not qualify unseen-candidate races or resolve registry membership disclosure. |
| **I-115** | Supported for the implemented decision checks and coordination-withdrawal label, subject to F-I13A-A04/A05. Event retractions and search/history projection remain deferred. |
| **I-116** | Supported for ordinary latest-checkpoint continuation, opaque watermarks and the rendering guard. Wording correction needed: SQL selects the latest revision **before** visibility filtering; it does not search backward for the “latest readable revision.” I do not require stale fallback without an explicit contract reading. Legacy charge preservation needs F-I13A-A06’s evidence repair. |
| **I-117** | Supported as a description of the coordinate catalog and canonical reconstruction. It does not establish bounded assembly cost or qualify the full lifecycle projection. |
| **I-118** | **Not supported as a complete deadline-enforcement claim**, under F-I13A-A03. Stale marking and absence of a current token are implemented. The timeout fallback also returns before attaching the ordinary epoch validator; 13b must explicitly cover that branch in its lifecycle/release-race work. |
| **I-119** | Partially supported. Counted pagination, transport routing and the retrieval limitation are explicit. Decision `index` behavior violates the claimed layer distinction under F-I13A-A04. |
| **I-120** | Upheld and routed as SC-I13A-A01; unresolved. |

## 6. Tests, mutants, regressions and the split

### Tests and mutants

Read-only literal inspection found **62 `c13a_` definitions and zero missing or nonunique anchors**. I did not execute any mutant. I did not independently reproduce the reported 468-definition preflight.

| Branch | Evidence inspected and limits |
|---|---|
| **T55, W-6, V-21, V-22, V-38, X30** | Tests exercise key choices, duplicate refusal, system keys, attributed conflicts, curator/non-author actions, private duplicate cues and overdue commitments. They do not cover the hidden-target dispatch counterexample or resolve restricted-key membership. |
| **V-23** | Offline tests distinguish normalized equality, distance two, shared tokens and distance-three rejection. They test the helper directly; they do not separately demonstrate each criterion end-to-end through offer and cue construction. Embedding and its 0.84 negative remain deferred. |
| **DEC-0/DEC-1** | Tests cover exact/readable bases, prohibited states/kinds, interpretation labels, exposure and coordination withdrawal. Event retraction, search/history and comprehensive L0/L1 label propagation remain outside demonstrated coverage. F-I13A-A06 narrows two mutant claims. |
| **X1, T64-sum, T63** | Tests inspect declarations, exposure/class inheritance, encrypted values, acknowledgement accounting and offer release failure. These are meaningful branches, not whole-case closure. |
| **COORD-1 / checkpoint continuation** | Tests inspect newer checkpoint selection, changes after its cut, claimed-work attribution, closed-task behavior and opaque watermarks. They do not establish all task/visibility combinations. |
| **F-I12C-R1** | The guard excludes all `task_checkpoint` sources. The test and guard-removal mutant address the reported escape path. Repaired by inspection; execution remains pending. |
| **T36** | Synthetic correction metadata exercises the invalidation reader. It does not test an actual correction transaction, suppression/lifting, redaction or barrier/send race. |
| **T46** | Before/after-consumer comparison checks catch-up consistency on the fixture. Both views use the same projection implementation, so this is not an independent reference-projection oracle. |
| **T56 / V-40** | Tests exercise a reduced commit threshold and immediate synthetic timeout. They do not exercise expiration during CPU assembly or the specified projection-version-change trajectory. |
| **OVL-1** | Tests exercise the seven-day window, earlier count and exact page accounting. Pinned-tokenizer bounds and timeout-path enumeration remain unqualified. |
| **T63 overview** | Exact released source/line identities and failure withholding are asserted. Full lifecycle and concurrent release behavior remain deferred or unrun. |

The remaining mutant definitions generally target the named fixture assertions, but an anchor match or prospective kill is not proof of the whole contract claim. In particular, failpoint-skipping mutants discriminate the injected failure path, not every real database commit failure.

### Regression and Claude’s fixes

I inspected the changes in all specifically requested regression files.

- The `authz.py` joins extend session ownership to coordination/action records.
- `capture.py` adds coordination and registry payloads to quota accounting.
- `index_jobs.py` factors the existing scope-index-key creation path into a shared helper.
- Delivery still records and sizes content before send, with new line and offer references.
- Named task accounting uses keyed references and reads both historical and current spellings; the historical-spending test gap is identified above.
- Migration 0012 is registered, brackets its owner role, inventories the new canonical support table and denies worker access to the hub catalog.
- F-I13A-A01/A02 identify regressions introduced by routing coordination expansion through the overview machinery.

**Checkpoint loop change:** Widening 20 to 40 iterations retains the per-page size checks and projected-document assertions. I found no defect in that change. I did not verify the claimed 20–21-page runtime distribution.

**UTC change:** Correct in the inspected due-date and overview timestamp paths; F-I13A-A05 identifies the remaining display inconsistency.

### Split and 13b hooks

The **13a/13b split is acceptable as review sequencing** under D-147 and the workplan’s §4.1, provided none of the deferred cases is closed here.

The documents correctly retain these obligations:

- **13b:** actual correction state, suppression/lifting, redaction, synchronous regeneration, event-retraction labels and barrier/release races.
- **10b:** embedding similarity and its discriminating negative.
- **11:** retrieval integration and decision/conflict projection on search/history surfaces.

The existing `withdrawn_basis` and eligibility hooks are useful attachment points. They are not substitutes for the deferred operations. In particular, 13b must test the timeout fallback as well as ordinary overview assembly: the fallback returns before `result.validate` is assigned.

Increment 12’s pending suite, Unix run and mutants remain inherited conditions. Its previous PASSes are not evidence that those conditions have been met.

## 7. Decision

**NO-PASS for increment 13a within its stated scope.**

F-I13A-A01 supplies a direct confidentiality counterexample. F-I13A-A02 supplies a targeted-read regression. F-I13A-A03 identifies missing enforcement within the claimed assembly budget. SC-I13A-A01 remains an unresolved admission-policy challenge.

A new candidate should repair the implementation findings, obtain the owning disposition of restricted registry membership, and provide the required control runs and intended mutant kills. Passing those runs alone would not resolve the challenge or the counterexamples.

No contract case closes here. This record grants no implementation acceptance, deployment authority or Gate 1a-core passage.

## 8. Findings, realized results, variants and recorded tensions

**Material findings:** SC-I13A-A01 and F-I13A-A01 through A06 above. No empirical scientific discovery is claimed.

**Realized results and null envelope:** I produced documentary review evidence, hash comparisons and static anchor-inspection results. I reviewed the authors’ reported development outcomes as reports, without verifying their raw execution traces.

Examined: the candidate delta, both new implementation modules, affected authorization/release/checkpoint/transport paths, migration changes, new tests, 62 mutant definitions and relevant authority/disposition sections.

Materially unexamined: executed PostgreSQL behavior, full regressions, Unix transport execution, mutant kills, pinned-tokenizer measurements, real latency/resource behavior, crash/recovery operation, concurrent lifecycle/send races, deferred retrieval/model branches and scientific-use outcomes. Materiality was assessed against confidentiality, authority preservation, truthful projections, bounded delivery and the accepted contracts. This is not whole-system qualification.

**Variants:** One assembled candidate and its parent delta were reviewed. I also reviewed 62 supplied fault-injection definitions and applied their textual substitutions in memory solely to check anchors; none was executed. No alternative implementation was selected or benchmarked. Sol reports six unmutated development checkpoints and eight executed fault variants; those counts are author-reported lineage, not my independently established totals. No held-out dataset was used by this review.

**Recorded tensions:** I checked the current D1 1.22 and D2 1.11 bindings, their ratifications, relevant D1 modality/withdrawal/decision provisions and D2 reference-token/budget definitions. I searched local active and archived workplans and semantic history for recorded identifiers including `R64-03`, `S62-1`, `F625-01` and `F-D122-01`, then inspected the relevant closure and owner records.

- **R64-03 / S62-1:** Astra’s closure ledger records documentary closure against D1 F-3b and the core’s withdrawal treatment. These entries do not establish implementation closure; event-retraction realization remains deferred here.
- **SC-TE05 / reported versus recorded:** The item-closure record attributes retention of the distinction to ratified core §6.9. I preserved that distinction.
- **F625-01:** Astra records the D2 unit-cell defect; owner D-135, recorded by Claude, retains it as editorial debt with the defining equation governing.
- **F-D122-01:** Astra records predecessor-label debt; the D1 ratification recorded by Claude carries it forward.

These are the records’ stated asserters and dispositions, not new closures by me. The ledger’s older D1 binding is 1.20; its use here was bounded by the current ratification’s statement that 1.22 changes F-39 and metadata.

Native GitHub issues and unpublished owner discussions were not searched; this is a coverage gap. I found no additional D1/D2 tension in the inspected local material that changes this bounded decision. Historical memory supplied review discipline only; current authority and candidate identities were verified locally.

