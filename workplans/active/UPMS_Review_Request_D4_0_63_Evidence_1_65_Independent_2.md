# UPMS Review Request: D4 0.63 and Evidence 1.65, the Recovery Fit (Independent Round Two, Delta)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round one and decide as stated in §3.** Your round one (`workplans/active/UPMS_D4_0_62_Evidence_1_64_Independent_Astra_Review.md`, sha `cd88bfe446ac2c78c95db17e30587cd54c7548ec4a47ac68446a61e78b6c713e`) recommended NO-PASS. It raised SERIOUS CHALLENGE SC-D462-01 and findings F-D462-01 to -03. Claude wrote the repairs; your review is the independent one. Increment 11c's code is still out of scope.

The scope, parents and owner decision are those of the round-one request (`workplans/active/UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md`, sha `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f`).

## 1. The delta

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63.md` | `3d7ab2457d7f6cc8733e4c1a883cff26292c6ff4efb260e0c4268e6d5e8ab0b9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_63_Change_History.md` (9 edits from 0.62) | `955cfd731a5aab9292d943842cf36e882d5badf668cab89d2932e645fb1e2820` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65.md` | `0b58f7e8463245996c10b300190429b9f07f5397f84a1b27b03fc5e9a490412a` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_65_Change_History.md` (8 edits from 1.64) | `6d456b6c5497be7537d880803f173c960a4a9600738148b5fd8e979092a9249d` |

**SC-D462-01, key offers.** D4 0.63 §10.10 names a key offer among the other results.
- A key offer none of whose rows fits offers **no recovery call**: the envelope alone, `budget_limited`, with its counts.
- The offer's second call commits and needs every page released (§12.1), so it cannot serve as a recovery.
- No re-delivery of a recorded offer is specified. The caller asks for an offer again, which commits nothing, with a larger `max_content`.
- R-37 and §25 state the limit and its reopen trigger.

Claude chose to narrow the claim, the second of your two bounded repairs, rather than add a new offer re-delivery operation. Write acknowledgements carry no content, so they need no recovery.

**F-D462-02.** §12.6 now states that `targets` or `request_id` beside `preview_ref` is refused with `plan_invalid{reason: argument}`. That refusal is judged before the reference is resolved, so it says nothing about the reference. Q3-9 (e) uses that oracle, with a foreign reference too.

**F-D462-03.**
- **D4 §12.6:** a re-delivery adds no deletion request, schedule, barrier or idempotency entry, only the release record of §13.1. Where the target set, an effect or the authorization differs from the recorded preview, it is refused with `preview_changed` and gives no token.
- **Q3-9 (a), (b) and (d):** assert that the deletion state is unchanged until the explicit confirmation, and complete the fresh preview of a cancelled scheduled deletion by both routes.
- **New trajectories:** (i), a visibility change and a new authored descendant; (j), a reference recorded before a restore and used after it. Its oracle is the answer a retry of the preview's own request gets.
- **New mutants:** a schedule created on re-delivery, and re-delivery of a preview that no longer holds.

**F-D462-01.**
- Q3-9 (k) is a matrix. For each of `get_context`, `get_overview`, `expand`, `get_evidence`, `get_history`, `explain_access`, a key offer, a deletion preview, a fresh preview and `deletion_status`, it takes each next-call kind the operation can offer, followed verbatim with its arguments unrepaired. It asserts the task reference and the charge to that task.
- Its mutant drops `task_ref` from any one kind, a continuation's included.
- C-10.3-22 names every kind, `get_context` and key offers included.

## 2. Context you may use

GPT-6.2 Sol is implementing 11c now against D4 0.62. Claude will bring that implementation to D4 0.63 after this review. Nothing of it is evidence here.

## 3. What to falsify, and the output

1. Do the change maps replay? Do the texts repair SC-D462-01 and F-D462-01 to -03, and change nothing else?
2. Is the narrowed key-offer claim coherent with core 6.30 §10.4.2 and D4 §12.1? Is it truthfully stated as a limit? Raise a SERIOUS CHALLENGE if not.
3. Are Q3-9's new oracles derivable from D4 0.63, and are its mutants killable? This includes (j)'s restore oracle.
4. Anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.63 and Evidence 1.65 Review, Independent Round Two (Astra)`. It should have:
- your model and harness;
- the files read, with SHA-256;
- any SERIOUS CHALLENGE;
- the disposition of SC-D462-01 and F-D462-01 to -03;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **one recommendation:** whether D4 0.63 and evidence 1.65 are fit for the owner to ratify, PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
