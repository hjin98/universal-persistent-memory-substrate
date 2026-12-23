# Sixth independent review of the UPMS waiting-span rules

SSDP 7.2.1 · Read-only review at `39fa10c979ce37d12d51f2948b682f7e2dc2555e` · Codex reviewing Claude-authored texts. I could not verify the exact GPT-6.2 Sol build.

| Subject | Verdict |
|---|---|
| **D4 0.85** | **PASS.** The single release-record rule covers every population-dependent `search` answer I traced. I found no new contradiction with §§10.3, 10.6, 10.10, 13.1–13.3 or core 6.34. |
| **Evidence 1.87** | **NO-PASS.** Four evidence gaps require text repairs. The estimate mutant can pass, the postcommit fence misses a scope whose counts are unknown, the accounting oracle can accept a split commit, and the size-only ordering case excludes request-only search refusals. |
| **D4 change map** | **PASS.** All nine edits replay byte for byte and account for every changed byte. |
| **Evidence change map** | **PASS.** All eight edits replay byte for byte and account for every changed byte. |

The open owner decision on D1 reading r2 did not affect these verdicts.

## Material findings

### F-085-01 · High · The unchecked estimate can pass Q4-8(h)

**Place** — Evidence Q4-8(h), C-10.5-10. **Repair before ratification.** Introduced by evidence 1.87.

The fixture requires an estimate above the remaining task budget. It does not require A to change a displayed estimate field. If the displayed estimate is six seconds both before and after withdrawal and four seconds remain, the unchecked mutant returns the same `escalation_required` and estimate as the fresh request. Require independently established, different displayed estimates that both exceed the same budget, and compare the released estimate with the B-only value. For example, nine seconds with A and six without A against four seconds remaining. The fixture review can choose the workload and verify what the issued `approval_ref` resolves to.

### F-085-02 · High · A scope with unknown counts can disappear from the committed send right

**Place** — Evidence Q4-8(b)–(d), C-10.5-10. **Repair before ratification.** The coverage gap survives the 1.87 edits. It concerns the waiting-span rule added after D4 0.77.

A mutant checks both scopes at commit, then stores only scopes with established counts in the committed right for a page. It passes both withdrawals in (b). Part (d) specifically makes A’s deleted span a counted oldest span for (b) and (c), so it supplies no unambiguous postcommit run with A’s counts unknown. With B’s item and names, A still effective and its counts unknown, a deletion in A must fence the right, prevent any write and add the attributed `revoked` control. Require that run explicitly. The fixture review can choose the failpoint and the span.

### F-085-03 · High · Two concurrent calls can pass the oracle with a split record and debit

**Place** — Evidence Q4-8(g), CM-5 and C-10.10-5. **Repair before ratification.** The incomplete structure-only oracle is in the 1.87 edits. D4 0.77 already required an atomic task draw-down.

With 700 tokens left and two 700-token pages, a mutant can commit the winning release record, debit in a second transaction and serialize both calls across the two transactions. The oracle sees one delivery, the right sizes and a 700-token debit. An interruption between those commits leaves a durable release record with the allowance still undrawn. Require a transaction-boundary observation or interruption that distinguishes the split, alongside the overspend and omitted-debit checks. The fixture review can choose how to expose the boundary.

### F-085-04 · Medium · CM-8 excludes the remaining size-only search branch

**Place** — Evidence CM-8 and C-13.1-7. **Repair before ratification.** The explicit exclusion is introduced by 1.87. Size-only accounting for this kind of response was already required by D4 0.77.

A new `search` without `query_text` returns `plan_invalid{reason: query_text}` from the request alone. A mutant can send that envelope before its accounting entry commits. CM-8 now selects only a non-search read and a write acknowledgement. Q3-2 checks the refusal and Q4-8 checks population-dependent results. Neither checks the ordering of this refusal’s size-only entry. Use a request-only search refusal in the stall and commit-failure runs.

### F-085-05 · Medium · Partial-send audit for a release record with no spans needs a fixture check

**Place** — Evidence Q4-8(d), T02(c) and C-13.2-8. **Leave to the case implementation and its review.** The audit duty existed in 0.77. Applying it to an estimate envelope with an empty span set follows from the 0.85 release-record change.

If the send owner writes part of an estimate envelope and exits before `end_send`, the release record must report the bytes as prior exposure. An audit implementation that skips records with empty span sets can pass Q4-8(d), which fences before any write, and T02(c)’s item-bearing run. D4 §13.2 already specifies the transition and audit destination. Use its existing process-exit case with one of the newly covered envelope shapes in fixture review.

## Disposition of the fifth-review findings

| Prior finding | Disposition |
|---|---|
| **F-084-01** | **Closed in D4.** The structure-only page commits its exact sizes and `G_ref` debit with its release record. Evidence now measures the delivered texts and rejects an omitted debit. The atomicity oracle remains open under F-085-03. |
| **F-084-02** | **Closed in D4 and for the pre-send evidence.** The recovery has a release record for the attributed `revoked` control and for any prior exposure after an interrupted send. Part (d) checks the former. F-085-05 carries the latter into fixture review. The specific missing audit destination arose when 0.84 assigned a right to a size-only response. |
| **F-084-03** | **Closed in D4, open in evidence.** Section 10.5 expressly covers §10.3 step 2 before plan execution, including `escalation_required`. F-085-01 gives the surviving mutant. |
| **F-084-04** | **Partly closed in evidence.** Part (d) now includes the terminal envelope and structure-only page. Part (b) tests the precommit check on an unknown scope, and C-10.5-10 now says every effective scope. The unknown scope’s postcommit fence remains open under F-085-02. |

**SERIOUS CHALLENGE against ratified D4 0.77, resolved in candidate 0.85.** The old §§10.10 and 13.1 allowed a page with structure and no memory text, yet put responses without memory content on the `E_ref`-only accounting path. The old §§10.3 and 13.1 also let a population-derived escalation estimate take that path without the release-record authorization check. A 700-token structure page could miss its debit, and an estimate could retain A’s contribution after `read` was withdrawn. Those conflict with core 6.34 §§8.2 and 10.4.2 and D2 1.18 §§7.2–7.3.

In 0.85, the same release gate covers ordinary pages, pages with names alone, structure-only pages, zero-allowance and recovery envelopes, terminal envelopes, pre-execution estimates, and a continuation refusal chosen from the evaluated projection. The commit checks all effective scopes. Before commit, withdrawal requires rebuilding under a fresh right. After commit, a deletion barrier fences that right before `begin_send`. This follows core §§6.7, 8.2, 9.4 and 10.1. Section 13.3 can record exposure to a release with an empty span set without adding count-only spans to ancestry. Request-only refusals still take the size-only path.

## Q4-8 reachability and mutants

| Part | Result |
|---|---|
| **(a)** | Reachable. Comparing the named and cited spans with the actual release record rejects both missing names and a size-only entry for the names-only answer. |
| **(b)** | Both variants are reachable. A’s withdrawal must force a second build even when all cited items are in B and A’s numbers are unknown. The build-count and fresh-answer checks distinguish both named mutants. |
| **(c)** | Reachable. The full-scope page can require decision basis while the B-only page fits recall, including the recovery margin and scope uplift. The two actual offers distinguish an unchecked recovery. The fixture must measure the thresholds it uses. |
| **(d)** | All five listed response shapes are reachable. A real deletion barrier in A distinguishes an item- or name-only right, a missing right for any of the five, and a missing `revoked` control. For (g), delete a span outside the time filter. For (h), delete after the estimate response commits and before sending. The unknown-count variant is the gap in F-085-02. |
| **(e)** | Unchanged. I relied on the fifth review’s three reachable trajectories and mutant dispositions. |
| **(f)** | Reachable. The full page is over the class limits, a one-name-shorter page fits, and the task can hold the page plus its margin. The shortening mutant delivers a page where the oracle expects a terminal envelope. |
| **(g)** | Both runs are reachable. A stale nameless page retains A, and an omitted debit fails the allowance check. A split commit can pass under F-085-03. |
| **(h)** | Reachable. The named mutant is distinguishable when withdrawal changes the displayed estimate and both evaluations still require escalation. The text does not force that condition. |

## Authority, checks and limits

- **D1 tensions searched.** I checked D1 1.22 Definitions 16.1 and 16.5 and F-45, F-46 and F-49 against D-110, the R2/R3 critiques’ SC-R2-01, D-205 A6/A8, the December 22 owner direction and the unchanged r2 reading. The short list with per-scope totals or unknowns fits r2, subject to the owner’s decision. Pending embeddings remain a disclosed processing limitation alongside plan-scoped absence. An unavailable tier still withholds absence. The revised release rule preserves the exclusion of hidden records and the unconditional scope note.
- **D2 tensions searched.** I checked D2 1.18 §§2, 6, 7.2–7.4 and 10.7 against SC-D219-01 and SC-D2110-01 in the core 6.25 closure ledger, SC-R10-A/B in D-186/D-188, and D-205 B1 and annex 6.32 R5/R6 and T167. Structure is measured separately and debited together with content. The versioned eligible population governs coverage. The engine cap includes inference per build, and a changed served projection can be refused. Resource outcomes can differ while displayed estimates and offers still use eligible statistics. D-208’s disposition of SC-D205-R3-01 concerns the comparative study and supplies no exception to these duties.
- **What I ran and reviewed.** I used `rg`, `diff`, read-only Git checks, `sha256sum` and in-memory Python. I matched the accepted upstream hashes to their ratifications and r2 to the third review. Both maps replayed in their listed order with one match per old passage. Evidence edit 7 targets an earlier line than edits 5 and 6, and its match remains unique. Appendix B has 763 rows in both versions. Only C-10.5-10 and C-13.1-7 changed. I reviewed the fifth review’s recorded results and the zero-waiting measurements in D4 §22.
- **Realized results and limits.** I ran **16 contract and arithmetic checks**, selected to distinguish known and unknown scopes, precommit withdrawal and postcommit deletion, recovery fit boundaries, equal and changed estimates, split and atomic accounting, and covered and omitted audit and refusal paths. The results were textual counterexamples and arithmetic witnesses. I did not run UPMS, the real fixtures or product mutants, the tokenizer, the database or workers. I did not examine implementation code, unrelated carried text, comparative-study results, restricted locations or the real host. The worktree remained clean.

## SHA-256

| File | SHA-256 |
|---|---|
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85_Change_History.md` | `ce33660ccbabffcb9613a29b66837048f323da45c886d17e07c0727d0bc23742` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87.md` | `97b6bad8459c491674c56ac945c78d8f504f658689805c4d17010430e95e0e94` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87_Change_History.md` | `dbea70af37c59a79fc23c23ed81c56bcda69be7963520b4688c70573abad07b1` |