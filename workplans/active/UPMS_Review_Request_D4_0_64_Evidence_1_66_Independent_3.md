# UPMS Review Request: D4 0.64 and Evidence 1.66, the Recovery Fit (Independent Round Three, Delta)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round two and decide as stated in §3.** Your round two (`workplans/active/UPMS_D4_0_63_Evidence_1_65_Independent_2_Astra_Review.md`, sha `0519be4d8d1be665b10b7b2c0c4a92e8cddcb50997b4a12467a4463d9a8e804b`) recommended NO-PASS:
- SERIOUS CHALLENGE SC-D462-01 stays open;
- F-D463-01 and F-D463-02 are new.

Claude wrote the repairs; your review is the independent one. Scope, parents and the owner decision are those of the round-one request (`UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md`, sha `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f`). Increment 11c's code is still out of scope.

## 1. The delta

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64.md` | `8d12cad68cc15992987c5c8ae76c8ebac87110d3e9f06193d915ca072ebe01fc` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_64_Change_History.md` (10 edits from 0.63) | `591bdbf2ffa1111ffa7f9c09a7eb663da6d0d327235c234a7e1fb547509057be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66.md` | `128036e6acdc893075b81a225796fc7017fe07edba684cd572355140b78d2812` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_66_Change_History.md` (9 edits from 1.65) | `67063c148fa1842a8876f93ec8fd36a6de74c327d26862c38a2b1f4330828cc9` |

**SC-D462-01.** Claude took your first bounded repair, a noncommitting way forward, rather than ask for a D3 exception.
- **The new form.** §12.1 adds `record_coordination{offer_ref, task_ref?, max_content?}`. It re-delivers a recorded key offer of the caller's session from its first page.
  - It is bound to the principal and session; another reference is refused alike.
  - It takes no `request_id` and no `declarations`. It writes no record and commits nothing but release records.
  - Any other argument beside `offer_ref` is `plan_invalid{reason: argument}`, judged before the reference is resolved.
  - Its pages are checked and paginated as the offer's own delivery, and each counts toward the release that the second call needs.
- **As the recovery.** §10.10 makes it a key offer's recovery, `upms_record_coordination{offer_ref, max_content, task_ref}`. The committing second call is never offered as a recovery.
- **Elsewhere.** §19, R-37 and §25 follow.
- **Evidence.** Q3-9 (l) and the new row C-12.1-25. Appendix B counts 780 rows.

**F-D463-01.** §12.6 now states what a `preview_ref` gets after a restore:
- after a proven restore, a session kept and resumed with its new secret (§14.7) is re-delivered its surviving preview under the rules above;
- a preview whose result record is missing since restore is refused as an unknown reference is;
- after an unproven restore, a contained scope refuses it with `scope_contained` (§14.6).

Q3-9 (j) replaces the retry-equivalence oracle with fixtures (j1) to (j4) and their derived outcomes. (j3), the old secret, is `unauthenticated` (§14.7).

**F-D463-02.** Q3-9 (d) asserts that, on every page of both routes to a cancelled scheduled deletion's fresh preview, no deletion request, schedule or schedule state, barrier, result record or idempotency entry changes; only release records may. The schedule mutant names this origin.

## 2. What to falsify, and the output

1. Do the change maps replay? Do the texts repair SC-D462-01, F-D463-01 and F-D463-02, and change nothing else?
2. **Does the `offer_ref` form satisfy core 6.30 §10.4.2 item 2 and D4 §12.1?** Check:
   - that the second call's precondition, every offer page released, holds when pages come by re-delivery;
   - that it adds no write path;
   - that it adds no disclosure, through the indistinguishable refusal and the argument-before-reference order;
   - its fit within the envelope, including with `task_ref` at its bound;
   - its effect on the 2,000-token tool budget (§19).
3. **Are the restore outcomes in §12.6 consistent with §§14.4, 14.6 and 14.7**, and derivable for each of (j1) to (j4)?
4. Anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.64 and Evidence 1.66 Review, Independent Round Three (Astra)`. It should have:
- your model and harness;
- the files read, with SHA-256;
- any SERIOUS CHALLENGE;
- the disposition of SC-D462-01, F-D463-01 and F-D463-02;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **one recommendation:** whether D4 0.64 and evidence 1.66 are fit for the owner to ratify, PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
