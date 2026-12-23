# UPMS waiting-span rules · fifth independent review

SSDP 7.2.1 · Read-only review at `8cacdb9dd70ebcd79c64900e8b1fa233763c1a26` · Reviewer: Codex, independent of the Claude author. I could not verify the exact GPT-6.2 Sol build.

| Text | Verdict |
|---|---|
| **D4 0.84** | **NO-PASS.** The new rule fixes the release check and fence for assembled answers. Structure-only accounting, the audit outcome of a fenced size-only send, and the pre-execution estimate still need text repairs. |
| **Evidence 1.86** | **NO-PASS.** The changed Q4-8 trajectories are reachable, and their named mutants have distinguishing stimuli. The coverage claim still misses independently breakable release duties. |
| **D4 0.84 change map** | **PASS.** All eight edits replay byte for byte and account for every changed byte. |
| **Evidence 1.86 change map** | **PASS.** All six edits replay byte for byte and account for every changed byte. |

The open owner decision on D1 reading r2 did not affect the verdicts.

## Material findings

### F-084-01 · SERIOUS CHALLENGE, high · A delivered structure-only page has no specified accounting commit for its structure

**Place** — D4 §§10.5, 10.10 and 13.1, evidence Q4-8(g) and CM-5. **Repair both texts before ratification.**

Q4-8(g) delivers JSON and rendered text with `C_ref = 0` and `G_ref > 0`. It commits a size-only entry, for which §13.1 specifies `E_ref`. Section 10.10 requires the task to pay for `G_ref`, but places the atomic debit at the release-record commit. Section 10.5 substitutes the size-only commit for §13.2’s state transition and leaves the debit and size record unresolved.

With 1,000 tokens left, two concurrent structure-only pages of 700 tokens each can both pass the fit check if the size-only transaction records only the envelope or checks the balance without debiting it. Both pages can ship, and the ledger can understate the amount released. This conflicts with accepted core 6.34 §10.4.2 and D2 1.18 §§2, 7.3 and 10.7. Specify the recorded sizes and atomic debit for delivered structure at the size-only commit. Require an oracle that measures the delivered texts and detects an omitted or non-atomic debit.

### F-084-02 · High · A fenced recovery has no release record to receive the required audit control

**Place** — D4 §§5.2, 10.5 and 13.1–13.3, evidence Q4-8(d). **Repair the D4 text and its evidence before ratification.**

Let Q4-8(d)’s recovery commit its size-only entry, then delete A’s oldest span before `begin_send`. Section 10.5 now requires the right to be fenced. Section 13.2 also requires an attributed `revoked` control on the release record. That recovery has no release record. The same mismatch appears if a dependent size-only send starts, writes bytes and exits before `end_send`. Section 13.2 directs the prior-exposure report to the missing release record.

Specify where these outcomes are recorded for a right backed by size-only accounting, and require evidence for that disposition. The existing right and fence can serve both paths. Count-only spans should stay outside release ancestry.

### F-084-03 · SERIOUS CHALLENGE, high · A data-dependent estimate can leave before any page is evaluated

**Place** — D4 §10.3 step 2 and §§10.5, 10.6, 10.10 and 13.1–13.2, accepted core §§8.2 and 10.1, D2 §7.2 item 3. **Repair both texts before ratification.**

A `decision_basis` search estimates work using eligible statistics from A and B. Its estimate exceeds the remaining task budget, so it returns `escalation_required{estimate, approval_ref}` without running the plan. Withdraw `read` on A after the estimate and before the outgoing result commits. The old estimate can still describe A. There is no waiting-count evaluation or sized page to trigger the rule as §10.5 states it, and §13.1 supplies no dependency check for this path.

Bind the gate to every outgoing search value derived from the eligible population, including admission estimates produced before page assembly. An input-validation refusal carrying no evaluation-derived information is outside that dependency. This distinction preserves D2 §7.2’s allowance for reporting the actual resource outcome while protecting the estimate itself.

### F-084-04 · Medium · The evidence claims an all-scope fence but misses branches that can discard it

**Place** — Evidence Q4-7(e), Q4-8(d), (f) and (g), and C-10.5-10. **Repair the evidence text before ratification.**

A mutant can run the precommit check in (g) and then drop the send right only for delivered structure-only pages. It passes (g), which stops at the withdrawal and accounting result, and both runs of (d), which use a page with an item and a recovery with an offer. A second mutant can drop the right only for a terminal `page_over_limits` envelope. Part (f) has no barrier and (d) offers a next call. Both mutants can survive the written cases.

C-10.5-10 also says “every scope counted.” D4 requires **every effective scope**, including a scope whose count is unknown. An implementation that excludes unknown scopes at commit can pass Q4-7(e), which has no permission change, and Q4-8(g), which establishes zero. Amend the inventory and pair these response shapes with the relevant withdrawal or postcommit barrier. The real fixture can choose the exact records and failpoints.

## Fourth-review dispositions

| Finding | Disposition |
|---|---|
| **F-083-01** | **Closed for the reported stale recovery.** The size-only commit now advances a right covering both scopes and the barrier fences it before `begin_send`. Q4-8(d) exercises this. The audit consequence and pre-execution estimate are separately open under F-084-02 and F-084-03. |
| **F-083-02** | **Closed for precommit authorization.** A delivered page with neither item nor name takes the size-only path and checks both scopes, including a known-zero scope. Q4-8(g) distinguishes skipping that check. Accounting and postcommit evidence remain open under F-084-01 and F-084-04. |
| **F-083-03** | **Closed.** All cited and named spans are in B. A’s count-only deletion now distinguishes an item- or name-scope right from the required right. |
| **F-083-04** | **Closed.** Part (c) requires actual decision-basis and recall offers and compares the rebuilt offer’s meaning with a fresh request. The fixture review should verify the measured thresholds, the per-scope uplift, the margin and what the opaque references resolve to. |
| **F-083-05** | **Closed in the text.** Part (e) now preserves route matches in the coverage-only A run and leaves waiting work before the second cursor. The realized fixture still needs to prove that the full ordered projection is stable in the first two runs and that the third changes a served proposal. Those checks belong to fixture review. |

## Q4-8 reachability and mutant discrimination

| Part | Result of the written-case review |
|---|---|
| **(a)** | Reachable with a completed search whose eligible waiting spans have no available vectors and whose routes produce no item. The record inspection rejects both dropping names and using a size-only entry. |
| **(b)** | Reachable with an independently withdrawable grant to A. The rebuild and fresh comparison reject checking released items alone. |
| **(c)** | Reachable with orientation failing in both evaluations, recall fitting only after withdrawal, and decision basis fitting before withdrawal. The two real offers reject an unchecked recovery. The numerical check demonstrated consistent bounds, including uplift and margin. Actual token counts are for the fixture review. |
| **(d)** | Both fence trajectories are reachable. An item- or name-scope right misses A. A recovery that bypasses the right can write where the baseline must return `release_revoked`. The audit assertion needs F-084-02. |
| **(e)** | All three trajectories are reachable. E1 and A publication separately make the index-count and embedding-count carryover mutants fail. Leave waiting work of both kinds before the second cursor to distinguish a remainder-only count. Change a served proposal in the refusal run. Verify those conditions in the fixture. |
| **(f)** | Reachable with effective class limits below the measured full page and ample task allowance. Show independently that the one-name-shorter page fits. The shortening mutant then delivers where the baseline returns `page_over_limits`. |
| **(g)** | Reachable with positive allowance, a fitting page and a time filter admitting no spans. Establish both zero-count scope entries before withdrawal. The unchecked size-only mutant retains A. The current oracle stops short of the accounting and send checks in F-084-01 and F-084-04. |

For assembled pages and page-derived envelopes, §10.5 and §13.2 agree on the ordering: a barrier fences a held or committed right, and an already-started send remains blocking until resolved. The pre-execution estimate in F-084-03 is the uncovered dependency. The accounting and audit mismatches above arise where the new rule gives a send right to a response backed by a size-only entry.

## Authority, checks and limits

- **D1 tensions.** I checked D1 1.22 Definitions 16.1 and 16.5 and F-45, F-46 and F-49 against D-110, SC-R2-01 in the R2/R3 retrieval critiques, D-205 A6/A8 and the December 22 owner direction. The short list with totals is consistent with the unchanged r2 reading, subject to the owner’s decision. Waiting embeddings remain a processing limitation alongside plan-scoped absence. An unavailable tier still withholds absence. Hidden records remain outside the counts, and the scope note is unconditional. F-084-03 carries that eligibility concern to estimates produced before execution.
- **D2 tensions.** I checked D2 1.18 §§2, 6, 7.2–7.4 and 10.7 against SC-D219-01 and SC-D2110-01 in the core 6.25 closure ledger, SC-R10-A/B in D-186/D-188, D-205 B1 and annex 6.32 R5/R6 and T167. Waiting coverage uses the eligible, versioned population. Structure is separately measured and charged with content, which exposes F-084-01. The per-build cap includes query inference and a changed served projection can be refused. Resource outcomes may differ while displayed estimates and offers still use eligible statistics. I checked D-208’s disposition of SC-D205-R3-01 for relevance. It governs comparative-study decisions and does not change these release rules.
- **Produced and reviewed.** I used `rg`, read-only Git status, history and whitespace checks, `sha256sum`, and in-memory Python 3. I matched the upstream hashes to their ratifications and r2 to the third review. I replayed both change maps with unique ordered matches. For the eight inline snippets across the two maps, the newline before the closing Markdown fence was a delimiter. Appendix B still has 763 `C-` rows, with only C-10.5-10 changed. I reviewed the fourth review’s recorded results and the zero-waiting size measurements in D4 §22. The checkout remained clean.
- **Variants and limits.** I ran **14 contract-level logic and arithmetic variants**, selected to distinguish real recovery offers, item scopes from evaluation scopes, withdrawal from postcommit deletion, known zero from unknown, stable from changed replay, and a single debit from concurrent overspend. These checks produced review counterexamples and arithmetic witnesses. I did not run UPMS, Q4-7, Q4-8, product mutants, the tokenizer, a database or a worker. I did not examine implementation code, unrelated carried text, the comparative study’s realized results, restricted locations or the real host.

## SHA-256

| File | SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84.md` | `7a6a0862a1764eadd296fa198662e15fe9d9bf5fd09e83733c2e47746feea520` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_84_Change_History.md` | `c051011aff6a12feac3d4807f1778ed71ed09913779ae1fffa5111844c17bbba` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_86.md` | `b35a6ae43717bc7b1d665e4f93f55e5935e1d1f76359ab0050568df867c0e98a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_86_Change_History.md` | `8eb494e5cf69636adfd0b982774c57f9463fd1778dfafa5838e12d766148ba8f` |