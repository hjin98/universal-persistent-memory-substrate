# UPMS waiting-span rules · fourth independent review

SSDP 7.2.1 · Read-only review at `f9afc8fa07e02f91d8c055e9707f6596436fd0d9` · Reviewer: Codex, outside the Claude author family. The exact GPT-6.2 Sol build was not independently verified.

| Text | Verdict |
|---|---|
| D4 candidate 0.83 | **NO-PASS.** The new release rule leaves data-dependent recovery envelopes unfenced after commit and leaves the commit check undefined for a delivered structure-only answer with no named spans. |
| Evidence candidate 1.85 | **NO-PASS.** Q4-8 can miss the scope-dependency regression it is meant to catch, and its recovery setup can eliminate the offered call it is meant to compare. |
| D4 0.83 change map | **PASS.** All 10 edits replay byte for byte and account for every change. |
| Evidence 1.85 change map | **PASS.** All 8 edits replay byte for byte and account for every change. |

The open owner decision on the D1 reading r2 did not affect these verdicts.

## Material findings

### F-083-01 · SERIOUS CHALLENGE, high · A recovery can cross the send boundary after its data has been barred

**Place:** D4 §§10.5, 10.10, 13.1–13.2. Accepted core 6.34 §§8.2, 9.4, 10.1 and 10.4.2. D2 §7.2 item 3. Evidence Q4-8(c)–(d). **Repair both texts before ratification.**

Scope A contributes the oldest waiting span. All names and excerpts are from B. The assembled page is over its class limit, so the recovery envelope carries an estimate or chooses an offered call using that page’s size. The size-only entry commits while A is eligible. A deletion then removes A’s oldest span before the send begins. Choose a rendering where the resulting age changes the measured size. The new text explicitly drops the right after the size-only commit, so the stale `estimated_structure_ref` or recovery choice can still be sent.

Core §8.2 supplies the permission check at commit. Core §9.4 orders an affected release against the barrier through the controlled boundary. Core §10.1 supplies the eligibility rule, and §10.4.2 expressly includes counts and recovery hints in the envelope. **No D3 change is needed to carry those rules into D4.** The ordinary commit-and-fence rule makes the existing architecture explicit. The new envelope exception conflicts with it. Keep the dependent envelope under the send fence while retaining size-only accounting. Add a postcommit barrier case in which the envelope’s estimate or offered call actually changes.

### F-083-02 · High · A delivered structure-only answer can miss the commit check

**Place:** D4 §§10.4–10.5, 10.10 and 13.1–13.2. Evidence Q4-8(a) and C-10.5-10. **Repair both texts before ratification.**

Take a complete search over two effective scopes. A time filter admits no spans, the query vector is available, and the answer fits. It delivers JSON and text with zero waiting counts for both scopes, no item, and no named span. Withdraw the caller’s grant to A before commit. Section 13.1 sends a response without memory content through size-only accounting. The new §10.5 applies the check to a release-record commit and explicitly extends it to an *envelope-only* answer. This answer takes neither described path. It can retain A’s scope entry and its count.

Bind the check and the send fence to the effective scopes of every answer that depends on the evaluation, including a delivered structure-only answer with zero or unknown counts and no names. State which accounting entry commits in that case and exercise it. Q4-8(a)’s names-only branch correctly covers a different case.

### F-083-03 · High · The one-scope barrier case can pass with an item-scope-only right

**Place:** Evidence Q4-8(d), D4 §13.2. **Repair the evidence text before ratification.**

Put a cited item and all 11 waiting spans in the same scope, as Q4-8(d) permits. A mutant derives its right from the cited item’s scope alone. Deleting the unnamed oldest span advances that scope’s epoch. The mutant returns `release_revoked` and writes nothing, exactly as the test expects.

Use two scopes. Put every named and cited span in B and make A contribute a counted-only span. Delete that span after commit. The correct right is fenced by A’s barrier. A right derived from the released spans’ scopes survives. The one-scope case can still exercise the ordinary epoch fence.

### F-083-04 · Medium · The recovery comparison can have no offered call to compare

**Place:** Evidence Q4-8(c), D4 §10.10. **Repair the evidence text before ratification.**

With the ample allowance specified by Q4-8, setting all effective class limits below the one-item page can yield `page_over_limits` both before and after withdrawal. Both offered calls are then absent. That comparison cannot establish that the recovery choice was rebuilt. An estimate difference could still catch a mutant that skips the entire check.

Require a recovery envelope at the requested class in both evaluations and bind a case where the stale and fresh recovery outputs differ in the field being tested. If the test claims to check the offered call, require a real offer and a distinguishing class or action. Compare the call’s meaning and what its references resolve to, since fresh requests can issue different plan references.

### F-083-05 · Medium · Continuation needs a stable projection and a waiting span before the cursor

**Place:** Evidence Q4-8(e), D4 §10.3 steps 4–9 and R-30. **Leave to implementation of the case, with these checks in fixture review.**

A published vector can add a similarity route match to an existing exact item without adding a proposal. That can legitimately change the replayed window and cause a refusal. Conversely, if all still-waiting spans lie after the second-window cursor, a mutant counting only the remainder returns the correct numbers. Both are concrete non-discriminating fixtures.

The required trajectories are reachable. For a coverage-only A publication, keep the complete replayed projection fixed, including exact-item route matches, or publish between pages of a later window that serves no proposals. For the second-window assertion, leave an eligible waiting span before its cursor. For the refusal, change a proposal in a first window whose query vector was served. The existing requirement to reach each state and run each named mutant can enforce these choices in the realized fixture.

## Disposition of F-082-01 through F-082-06

| Prior finding | Fourth-review disposition |
|---|---|
| **F-082-01** | **Partly closed.** D4 now checks current `read` and epochs at the ordinary release commit, rebuilds under a fresh right within four builds, and includes a precommit check for recovery. The postcommit envelope exception, structure-only accounting path, and evidence gaps remain under F-083-01 through F-083-04. Count-only spans stay outside exposure ancestry. |
| **F-082-02** | **Closed.** The embedding number and age measure missing vectors, including a scope disallowed from embedding. The per-scope entry and text state `processor_ineligible`. Q4-7(f) exercises the policy exclusion separately from ready-A absence. |
| **F-082-03** | **Closed as a text finding.** F-MULTI, configuration 2, ready A, MCP orientation and the names-only release record are specified. Use a completed absence with zero eligible vectors for the names-only fixture. The fixture review can verify that it actually returns no item, proposal or excerpt. |
| **F-082-04** | **Closed at the contract level.** The cap, page size and matching records permit both within-window replay and a second window. E1 publication, coverage-only A publication and changed-proposal refusal are separate. F-083-05 records the fixture conditions. |
| **F-082-05** | **Closed.** Q4-8(f) puts the effective limit below the actual assembled page, measures the one-name-shorter page independently and gives the task ample allowance. The margin belongs to recovery sizing. |
| **F-082-06** | **Closed at the text level.** The nested size comparison preserves names and extrema. The partial oracle compares numeric ages and names to the known scope alone, covers all unknown and known zero, preserves counts established before a stop, and checks the cut in absence text. Run the hidden pair under the same admission and execution outcome. |

## Q4-7 and Q4-8 reachability and discrimination

I traced all 13 grouped mutant entries in Q4-7 and all 8 in Q4-8, including the alternatives grouped under one entry. This was a review of the written cases.

| Part | Reachability and mutant result |
|---|---|
| **Q4-7(a)** | Reachable with fixed times and controlled publication. The 11-span boundary and ordering oracle distinguish naming everything, dropping the cut total, counting only names and sorting oldest first. |
| **Q4-7(b)** | Reachable with a fitting MCP orientation page and a published original whose required rendering vector is missing. The reference sets and each delivered text line distinguish the merged-list, original-only and class or transport omission variants. |
| **Q4-7(c)** | Reachable with A ready, the query vector served, zero exact matches and complete execution. The 26 missing spans give the `10 of 26` text oracle. Similarity proposals are compatible with this absence statement. |
| **Q4-7(d)** | Reachable with matched resource outcomes. The reference comparison rejects counting either filtered or unreadable spans. |
| **Q4-7(e)** | Reachable with stops before one or both counts and after both. The null, numeric reference and exactness checks distinguish each named mutant. |
| **Q4-7(f)** | Reachable with readable, unembedded text in a scope whose processor is disabled. The entry and text checks distinguish omission of the reason. |
| **Q4-8(a)** | Reachable by filtering to eligible spans that are awaiting embedding and have no published vectors, then completing a no-match search. Both release-record mutants fail the specified record-type and identity assertions. |
| **Q4-8(b)** | Reachable with an independently withdrawable grant. A contributes to the counts while every released identity remains in B. The rebuild and fresh-result comparison distinguish checking only released items. Compare equivalent results with fresh opaque references resolved or normalized. |
| **Q4-8(c)** | A discriminating recovery is reachable. The written setup also permits two absent offers. See F-083-04. |
| **Q4-8(d)** | The refusal is reachable. The named mutant can give the same refusal in the specified one-scope setup. See F-083-03. |
| **Q4-8(e)** | All three outcomes are reachable under F-083-05’s fixture conditions. Separate E1 and A publications distinguish staleness of either count. The live waiting prefix distinguishes a remainder-only count. The third branch directly asserts the changed-projection refusal. |
| **Q4-8(f)** | Reachable with fixed opaque tokens, effective limits including the scope uplift, and ample task allowance including the margin. The full page fails and the measured shortened page fits, so the shortening mutant delivers where the baseline refuses. |

## Authority, tensions and checks performed

- **D1 1.22.** I checked Definitions 16.1 and 16.5 and F-45, F-46 and F-49 against SC-R2-01 in the R2/R3 retrieval critiques, D-110, D-205 A6/A8, and the December owner direction. The recorded resolution prohibits hidden counts and requires the unconditional scope note. F-083-01 reopens the eligibility issue at send time. Pending embeddings are a processing limitation alongside plan-scoped absence. An unavailable tier still withholds absence under D4 §10.4. The r2 interpretation and its hash are unchanged.
- **D2 1.18.** I checked §§2, 6 and 7.2–7.4 against SC-D219-01 and SC-D2110-01 in the core 6.25 closure ledger, SC-R10-A/B in D-186/D-188, D-205 B1, and annex 6.32 R5/R6 and T167. Waiting identities and counts are structure. Query inference spends the per-build cap. A changed served projection can be refused. Hidden work can change the resource outcome, while estimates and offered continuations still use eligible statistics. I checked SC-D205-R3-01’s recorded disposition in D-208. That study ruling does not change these conclusions.
- **Realized checks.** I used `rg`, read-only Git status, history and whitespace checks, `sha256sum`, and in-memory Python. I verified the upstream hashes against the owner ratifications. For both maps I verified the endpoint hashes, matched every old passage exactly once in order, and reproduced the full successor bytes. The maps’ edit blocks account for all changed bytes. Appendix B has 763 clause rows in both evidence versions, with only C-10.5-10 changed.
- **Variants and limits.** I ran 12 small contract-level variants selected to distinguish same-scope and count-only-scope fencing, recovery with and without a live right or offered call, full versus shortened fit, stable versus changed replay, and whole-plan versus remainder-only counts. These were logic and arithmetic checks. I reviewed the recorded zero-waiting size measurements, the retained SC-16C8C-01 expected-failure source and prior disposition, and a narrow source excerpt on the replay projection. I did not run the product, Q4-7, Q4-8, product mutants, the tokenizer, a database or a worker. I did not re-review unrelated carried changes, the comparative study, private locations or the real host. The checkout remained clean.

## SHA-256

| File | SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83.md` | `7336c6f4176336c451736ed0ca28d3214b9bd84d960b70df35700fb2d68982b9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_83_Change_History.md` | `d235a10e73b034eb5b5a815ffcfcf90e3efdad0587bb0ca4d4f88935ad76ffca` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_85.md` | `9ffa278d443d422daab1372fda8f83a0729dfb327e2fc10fa2ef8c23a3968afe` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_85_Change_History.md` | `b4ab212bfccd926bc6c1f716b4b82297848949831b325bf17c28c71e275bd201` |