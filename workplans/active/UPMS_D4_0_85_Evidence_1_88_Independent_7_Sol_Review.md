# Seventh independent review of the UPMS waiting-span rules

SSDP 7.2.1 · Read-only review at `33db97a819a83e4e2bf8169e80ebd5cd81b04246`. Codex reviewed the Claude-authored texts. The exact GPT-6.2 Sol runtime build was unverified.

| Text | Verdict |
| --- | --- |
| **D4 0.85** | **PASS.** Its bytes match the sixth review. The five evidence edits introduce no contradiction with its release, accounting, or barrier rules. |
| **Evidence 1.88** | **PASS with repairs.** The changed cases are reachable and distinguish their named mutants. F-088-01 requires a text repair before ratification. |
| **Evidence 1.88 change map** | **PASS.** All five edits replay byte for byte and account for every change. |

## Material finding

### F-088-01 · Medium · The clause mutation run omits the new split-commit check

**Place** — Evidence §7, Appendix B `C-10.10-5`, and Q4-8(g). **Repair the text before ratification.**

Section 7 requires each duty to be mutated separately and checked by the cases listed for its clause. `C-10.10-5` still lists T17 and V-49 for both atomic draw-down and prevention of overspend. The new transaction-boundary check in Q4-8(g) is absent from that row.

With 10 tokens left and two concurrent calls requiring 8 each, a mutant can hold the task lock, commit the winning release record, debit 8 in a second transaction, then send. The second call gets an envelope alone. T17 and V-49 see one content delivery and no overspend, even though an interruption after the first commit leaves a durable record and an undrawn balance. Q4-8(g) catches that same split on a structure-only page, but the required clause mutation run does not route the atomicity duty there.

Add Q4-8(g) to `C-10.10-5` as the case for the same-transaction duty. T17 and V-49 still cover overspend. The fixture review can choose the commit hook and verify that it captures durable state at the selected boundary before restart or retry.

## Prior findings and changed-case reachability

| Prior finding | Disposition |
| --- | --- |
| **F-085-01** | **Closed.** Q4-8(h) requires two different displayed estimates that both exceed the same remaining budget. With estimates of 9 seconds for A+B and 6 for B alone against 4 seconds remaining, both evaluations require escalation. The unchecked estimate returns 9 and fails the fresh B-only comparison. |
| **F-085-02** | **Closed.** Q4-8(d) adds a sixth run. A is still effective, its numbers are unknown, and the items and names come from B. Deleting an unnamed span in A after commit must produce `release_revoked`, zero transport bytes, and an attributed `revoked` control. Omitting unknown A from the right fails that run. The five carried response shapes remain reachable. |
| **F-085-03** | **Closed in Q4-8(g).** A fitting page with an empty span set can have `C_ref = 0` and positive `G_ref`. Killing the daemon at each commit boundary exposes either order of a split record and debit. The concurrent run still checks one page delivered and one exact debit. The clause mutation routing remains open under F-088-01. |
| **F-085-04** | **Closed.** A valid new call missing only `query_text` reaches the request-only `plan_invalid{reason: query_text}` refusal. Its size-only entry can be stalled or failed. Early refusal bytes fail the stall oracle, and a failed entry must yield only `release_unavailable`. Section 2.3 requires the harness to verify that the failpoint fired. |
| **F-085-05** | **Leave to case implementation and review.** In the T02(c) extension, a send owner that exits after writing part of an estimate envelope must leave those bytes recorded as prior exposure, even with an empty span set. Q4-8(d) exercises the earlier, pre-send fence. |

D4 §§10.3, 10.5, 10.6, 10.10, and 13.1–13.3 support these trajectories. A population-dependent answer uses a release record even when it carries only structure or an estimate. The missing-query refusal uses size-only accounting. D4’s reference to 1.87 remains in the reviewed bytes, with the 1.88 pairing reserved for the owner’s binding record. The proposed D1 reading r2 also still requires the owner’s decision.

## Recorded tensions checked

- **D1 1.22.** I checked Definitions 16.1 and 16.5 and F-45, F-46, and F-49 against D-110 as cited in F-46, SC-R2-01 in the R2/R3 retrieval critiques, D-205 A6/A8 in Owner Questions 25, and the December 22 direction and proposed reading r2. The changed cases preserve eligible-only coverage and plan-scoped absence. Pending embeddings remain a disclosed processing limitation. The question of whether F-46.3 permits a short list with totals remains with the owner.
- **D2 1.18.** I checked §§2, 6, 7.2–7.4, and 10.7 against SC-D219-01 and SC-D2110-01 in the core 6.25 closure ledger, SC-R10-A/B in D-186/D-188, D-205 B1, and retrieval annex 6.32 R5/R6 and T167. The edits preserve separate content, structure, and envelope accounting. Structure is charged with content, and displayed estimates and offers use eligible statistics even when resource outcomes differ. D-188’s per-build cap still applies. D-208’s disposition of SC-D205-R3-01 concerns study inference and leaves these rules intact.

## Checks and limits

I used `rg`, read-only Git inspection, and in-memory Python. Each old passage matched once in replay order. Forward and reverse replay reproduced the exact files. The five edits cover the title, revision note, change-map reference, CM-8, and Q4-8. All 763 Appendix B rows are byte-identical. I verified the governing hashes against the owner records.

I ran **22 in-memory contract witnesses** covering estimate thresholds, known and unknown scope fencing, commit order, concurrent debit, refusal ordering, and clause mutation routing. I selected cases where the expected behavior and the named fault should produce different observations, including two where a split commit passes settled-state checks. I reviewed the sixth review’s recorded traces. I did not run UPMS, any real fixture or product mutant, the tokenizer, the database, or workers. I did not examine implementation code, unrelated carried text, comparative-study results, restricted locations, or the real host. The checkout remained clean.

## SHA-256

| File | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_88.md` | `96e0c57ac4e9e9601aaa5ae851be4e31b1cb9e506c66a9fc5c1cb229ad4acc0f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_88_Change_History.md` | `f318ecf61d651bf9df68b67ed9f7aa89247a39eb696778c6462407b31ecf4d69` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_87.md` | `97b6bad8459c491674c56ac945c78d8f504f658689805c4d17010430e95e0e94` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| `UPMS_D4_0_85_Evidence_1_87_Independent_6_Sol_Review.md` | `a19308292ffe6560fc6d10306e4b6da10d1ab99df10c2428a0b6aa4928b85c7e` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_D1_1_22_Reading_F46_3_Waiting_Spans_Proposed_r2_2026-12-22.md` | `56efa65fb2540eb7ca55ff15643b6c3660770bbcd6da80246745eccfb0a9c14b` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| `UPMS_Architecture_Manual_Review_Candidate_6_32_Annex_Retrieval_Scale.md` | `f8190d9bb3900c90dd6e236944fc046f3bc0e140df2d3dd1c786c83be1ae6c9b` |