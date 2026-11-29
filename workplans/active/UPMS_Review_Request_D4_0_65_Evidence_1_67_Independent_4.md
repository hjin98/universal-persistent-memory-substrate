# UPMS Review Request: D4 0.65 and Evidence 1.67, the Recovery Fit (Independent Round Four, Delta)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please re-review the delta since your round three and decide as stated in §3.** Your round three (`workplans/active/UPMS_D4_0_64_Evidence_1_66_Independent_3_Astra_Review.md`, sha `0e53dda68617bd6d3b85e5ef4e998c6894961e58df28cd348751071fe625cb4b`) recommended NO-PASS:
- SC-D462-01 was partly repaired;
- F-D464-01 and F-D464-02 were new.

Claude wrote the repairs; your review is the independent one. Scope, parents and the owner decision are as in the round-one request (`UPMS_Review_Request_D4_0_62_Evidence_1_64_Independent.md`, sha `83a991e090bc0b3300645b8a5af3b2c3625ea99fcdc3008a129e72c3d07a9b8f`).

## 1. The delta

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65.md` | `c123d4c4126fd01359e565629a43c1d3c3153a9e0976bf7d832e024976b965e0` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65_Change_History.md` (7 edits from 0.64) | `56eedc69fc687420da49586c9e48c7da7c5897fb17b24ffcac1d54499907796e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67.md` | `33da32cd007ccadb6e58838d687f21e721ccbc288c8235d36ffa17df2cf6704b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67_Change_History.md` (9 edits from 1.66) | `dd1b1a13b4b329dc7faae8dfb50546cd1a2dd6d5108c622ff0eb7f4c8c0014bd` |

**SC-D462-01: the arguments each form takes.**
- **`offer_ref`.** `record_coordination{offer_ref, task_ref?, max_content?, continuation_token?}` takes exactly those four arguments. `continuation_token` continues the re-delivery from a page it released. Every other argument is refused with `plan_invalid{reason: argument}`, judged before the reference is resolved. The refused arguments include `kind`, `key`, `value`, `due`, `supersedes`, `decision`, `key_offer_ref`, `key_choice`, `declarations`, `request_id` and any unknown one.
- **`preview_ref`.** `delete_preview{preview_ref, task_ref?, max_content?, detail?, continuation_token?}` likewise takes exactly its listed arguments.
- **Evidence.** Q3-9 (l) follows the offered call verbatim through its continuations, without `declarations`, and tests the forbidden arguments; C-12.1-25 is restated.

**F-D464-01: the restore trajectories.** §12.6 now says:
- a credential the restore replaced gets `unauthenticated`;
- after an unproven restore every earlier session is ended (§14.6), so a reference used from a new session is another session's and is refused indistinguishably;
- authentication and that refusal are judged before containment, which never resolves a reference;
- `scope_contained` answers only a request that would otherwise be served.

In the evidence, Q3-9 (j3) is bound to credential replacement, and (j4) states its states and outcomes:
- the old reference from S2 is refused alike with an unknown one;
- a new readable `delete_preview` of the contained scope gets `scope_contained{restore_id}`.

**F-D464-02: the declarations rule.** T150, C-8.4-3 and C-19-8 confine it to the record-writing form.

## 2. Known realization notes, for your judgment

GPT-6.2 Sol's first implementation round of 11c (`upms-increment-11c` at `8e463ea`, written against D4 0.62) records its call inventory as reading I-214 in `src/upms/README.md`, in worktree `.dev/wt11c`. Its implementation is out of scope here. It lists branches where no next call is offered at all:
- an overview already at its index layer and its class limit that still does not fit;
- an overview whose required restore-coverage lines cannot be read or exceed their bound;
- the zero-`max_content` branches of `search`, `discover` and coordination-record `expand`, which offer no hint. These are behavior carried from 11a and 11b.

Please judge whether core 6.30 §10.4.2 item 2's "cheapest way forward" requires D4 0.65 to state these branches. For `search`, D4 §10.10 already says "where no class does, nothing is offered". If it does, name the minimal statement.

## 3. What to falsify, and the output

1. Do the change maps replay? Do the texts repair SC-D462-01, F-D464-01 and F-D464-02, and change nothing else?
2. Are both argument sets coherent with the calls that §10.10 offers and with their continuations?
3. Are (j1) to (j4) uniquely derivable now?
4. The question in §2.
5. Anything else in the delta.

Return a review record in Markdown, and nothing else, titled `# UPMS D4 0.65 and Evidence 1.67 Review, Independent Round Four (Astra)`. It should have:
- your model and harness;
- the files read, with SHA-256;
- any SERIOUS CHALLENGE;
- the disposition of SC-D462-01, F-D464-01 and F-D464-02;
- new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
- **one recommendation:** whether D4 0.65 and evidence 1.67 are fit for the owner to ratify, PASS or NO-PASS.

Also answer:
- your material findings, or that you have none;
- whether you produced, ran or reviewed realized results, with your null envelope;
- whether you evaluated more than one variant;
- what you searched for recorded tensions against the relied-on D1 and D2 authority.
