# D4 0.86 and evidence 1.90 · Amendment 7, draft 3

27 December 2026 · SSDP 7.2.1 · Author: Codex (AI, Sol) · **PROPOSED: not ratified**

Vote on each point with its checks. D1, D2 and profile stand. Estimates exclude tests.

## Files

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` |
| `UPMS_Architecture_Manual_Review_Candidate_6_35.md` | `f6679362a3c5eae397953bc1adc4e9994cedf8359f60155906d84dbbcdda3427` |
| `UPMS_Architecture_Manual_Review_Candidate_6_33_Annex_Retrieval_Scale.md` | `b2d40123696acefe87d9ca63a73a0eb3fbc5f3df9b0fbe7b75668dc9c1a5eb35` |
| `UPMS_Retrieval_Method_D2_Candidate_1_18.md` | `d5a74d4ff1425c3f016f258aca4e551c97201279b8c52bdb288bd1aff9fbd09d` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_61.md` | `4ed2141b49472176c5359c4f74a3e56de1b292a0aa8bc23beedb992d88a33c68` |
| `UPMS_D4_0_86_Amendment_1_Draft_6_2026-12-27.md` | `6b249535a89b910668ba69b3b406c09cdbdb9000dc795fdc816b872f77e222b6` |
| `UPMS_D4_0_86_Amendment_2_Draft_5_2026-12-27.md` | `19933d95f04f561c724634c5c9b34f1433747e23bbe8fed04791f70c19cce555` |
| `UPMS_D4_0_86_Amendment_3_Draft_5_2026-12-27.md` | `e0a4373589dc9a92fd990520bec27a97f25fbbf31a6d86e44a456ddbc595a742` |
| `UPMS_D4_0_86_Amendment_4_Draft_3_2026-12-27.md` | `ee9b8415296acc59b58cb8ac00bb28d94adbfdc038d8abb56935a6bea301cd7b` |
| `UPMS_D4_0_86_Amendment_6_Draft_4_2026-12-27.md` | `23991074a255c621f02b8a2fa4ae8f8e11189e58d88618e4834c49c365bf13f6` |
| `UPMS_D4_0_86_Amendment_7_Draft_1_2026-12-27.md` | `f7e50ab31df4ca8bc7ea5c59122c9b7ed9f5a11f8664ab243e94d84f248ea5d1` |
| `UPMS_D4_0_86_Amendment_7_Claude_Review_1_2026-12-27.md` | `edd3cc254e663a655cd82d9ed4981a4be4f54881e924102de3db1451d38ee03a` |

D-242–D-248 govern, with Amendment 1 choice 6(a) and Amendment 6 marking first. `scratch/apply.py` checks the anchors.

## 1. Checkpoint hits

**If it waits:** Hidden references can leak.

**Cost by reading.** 190–350 lines. Rebuild affected tiers and version plans.

**Place.** D4 §10.8, before release.

Old:
> Every read operation's result is released only through §13.

New:
> **Checkpoint hits.** No route searches a checkpoint's reference lists (`evidence_refs`, `decision_refs`, `obligation_refs`, `artifact_refs`), for any reader. They are in no index, vector, match or count. Derive retrieval spans from the remaining fields, with a boundary at each omission. Serve only indexes built to this rule. A hit cites the whole revision, in place of the span of §10.5, and takes its excerpt from §12.2's projection, labeled orientation. Show no stored checkpoint byte coordinates. Cite the whole checkpoint in `get_evidence` in place of stored span rows. For checkpoints `expand` ignores span, chunk and neighbors and pages the projection using only its own byte coordinates. Beside every search absence statement add in data and text: "Reference lists of checkpoints are not searched." Give it even with no eligible checkpoint.
>
> Every read operation's result is released only through §13.

**Place.** Annex R2.

Old:
> ## R2. Index tiers and the span unit

New:
> ## R2. Index tiers and the span unit
>
> In Slice 1a-core apply D4 §10.8's checkpoint representation to every retrieval route.

**Place.** D4 §12.2, checkpoint projection.

Old:
> The operation may omit `checkpoint_watermark`.

New:
> The operation may omit `checkpoint_watermark`. Filter reference lists before deriving qualifications. Omit unreadable identities, using authorized deletion markers where applicable.

## 2. Decision authority

**If it waits:** Unreadable rule identities can leak.

**Cost by reading.** 15–40 lines. F-B78-09 · **SERIOUS CHALLENGE, D3**.

**Place.** Core §6.9, decision rendering.

Old:
> Whether it is in force under the project's rules is the front end's determination.

New:
> Whether it is in force under the project's rules is the front end's determination. Show the authority basis only to a reader who may read the record it names; otherwise say "authority basis unavailable".

**Place.** D4 §12.1, decision projection.

Old:
> this decision-status surface is built once D-123 is decided.

New:
> this decision-status surface is built once D-123 is decided. `authority_basis_ref` is an identity (§5.1); only its form is checked when it is written. In data and text, on every delivery, show it only if the reader may read the record it names, and name that record in the release. Otherwise say "authority basis unavailable", with the same words for a hidden, deleted, absent or outside rule. Treat an older non-identity value as unavailable without looking it up.

## 3. Decision basis

**If it waits:** The basis direction can disappear.

**Cost by reading.** 0–10 lines.

**Place.** D4 §10.8, get_evidence return.

Old:
> shown as "private source" (core §7.3.5)

New:
> shown as "private source" (core §7.3.5). For every decision add “not listed here; upms_expand with detail excerpt or full lists those you may read” in data and text.

## 4. Renew a reviewed binding

**If it waits:** An upgrade can stall detection.

**Cost by reading.** 60–120 lines.

**Place.** D4 §14.6, after review.

Old:
> It then clears the scope's containment.

New:
> It then clears the scope's containment. By re-authenticated direct entry, the owner may renew the exact processor binding on a scope released from containment. Log renewal against the latest completed review. Recheck scope state and binding at commit. Change only the binding.

**Place.** D4 §14.1, restore review entry.

Old:
> | `restore_review` | Scope identity, restore identity, the revisions the review committed |

New:
> | `restore_review` | Scope identity, restore identity, the revisions the review committed. A renewal (§14.6) names instead the latest completed review, the `scope_config` revision it commits and the new binding. Its replay applies that revision and changes neither containment nor permissions. |

## 5. Task engine allowance

**If it waits:** Ordinary calls could be charged.

**Cost by reading.** 0–10 lines. D2 §§7.2–7.4 and annex R9 stand.

**Place.** D4 §10.6, escalation.

Old:
> its returned-context component bounds the content UPMS releases for the task (§10.10).

New:
> its returned-context component bounds the content UPMS releases for the task (§10.10). Only escalated calls draw on its engine time. Every other build is bounded by its class's engine cap (§10.3 step 7).

**Place.** Evidence C-10.6-5.

Old:
> Task budget 30 s / 50,000 tokens per `task_ref` | T158, X31(m), V-50 | covered

New:
> Task budget 30 s for escalated calls / 50,000 tokens per `task_ref` | T158, X31(m), V-50, W-119 | open for revised oracle

## 6. Possible exposure and decision admission

**If it waits:** Status omits stopped sends; decisions can admit them.

**Cost by reading.** 45–85 lines.

**Place.** D4 §13.1, after reply precedence.

Old:
> A committed release record proves that UPMS released the content, not that anyone received or read it.

New:
> A committed release record proves that UPMS committed the content for release, not that anyone received or read it. For later notes and decisions and in `get_evidence`, every committed release of items counts as possible exposure, also one stopped before its send began. Check 4 of §12.1 needs at least one whose send began (`sending`, `sent`, `uncertain` or `aborted`).

**Place.** D4 §12.6, Status.

Old:
> and the releases outside UPMS (D2, T84, T112).

New:
> and each release that held it, with its send state (§13.1). Apply current visibility and omit the status replies themselves.

**Place.** Evidence Appendix B, C-13.1-6.

Old:
> Committed-but-unsent release counts as released (exposure) | X30 | covered

New:
> Committed-but-unsent item-bearing release counts as possible exposure across the named surfaces | X30, W-120 | open for revised oracle

**Place.** Evidence D2-status.

Old:
> both seeded outside releases under their respective sessions

New:
> both seeded exposures under their respective sessions with their send states (W-120)

**Place.** Evidence C-12.6-22.

Old:
> outside releases by session | D2-status, BK-5, W-91

New:
> possible exposure by session and send state | D2-status, BK-5, W-91, W-120

## 7. Withheld bodies

**If it waits:** History overpromises. Expansion misreports refusals.

**Cost by reading.** 30–60 lines. D1 Definition 16.10 and annex T163 stand.

**Place.** D4 §10.8, expand return.

Old:
> at `full`, the whole revision; under current eligibility

New:
> at `full`, the whole revision; under current eligibility. For a readable rendering or another readable kind whose body is unserved here, return `unsupported_in_slice`. Apply §7.2 to absent or unreadable revisions.

**Place.** D4 §10.8, full history.

Old:
> | Whole revisions | `index` |

New:
> | Event and coordination bodies, whole. References to records are left out of every checkpoint, always with `refs: not_served_in_slice` (at `excerpt`, `old_refs` and `new_refs`), whether it has any or not. Every other readable kind has attribution and `body: not_served_in_slice`. Lifecycle restrictions apply. | `index` |

**Place.** D4 §18, unsupported_in_slice.

Old:
> | `unsupported_in_slice` | §5.3 |

New:
> | `unsupported_in_slice` | §§5.3, 10.8 |

## 8. Restore gaps

**If it waits:** Restore replies can misstate coverage.

**Cost by reading.** 85–175 lines. F-B78-07 · **SERIOUS CHALLENGE, D3**. Extends D-123.

**Place.** Core §12.4, gap wording.

Old:
> For an unproven interval, use the wording of §12.7 on both surfaces.

New:
> For an unproven interval, use the wording of §12.7 on both surfaces. Where the end of another gap is unknown, the line says so. Key offers and deletion status carry the line too.

**Place.** D4 §14.4, step 4.

Old:
> (core §12.4, D-123).

New:
> (core §12.4, D-123). If the evidence cannot place the end after the cut, say “records committed after ⟨t₁⟩ may be missing; gap end unknown (restore ⟨id⟩)”. The commit time of the restore record is no such end. Key offers and `deletion_status` carry the line too, in data and text, also when delivered again. Omit the line for `expand` or `get_history` of one direct capture whose first revision follows the restore and whose history has no recorded input references. Other listed replies carry it.

**Place.** Evidence §4.5, T13 oracle.

Old:
> Reject the unproven-interval sentence for that gap.

New:
> Reject the unproven-interval sentence for that gap. Exercise W-122’s ordinary gap and unproved upper bound.

**Place.** Evidence §4.13, BK-3 oracle.

Old:
> The read outside the affected interval carries neither sentence for that gap.

New:
> The read outside the affected interval carries neither sentence for that gap. Exercise W-122’s affected replies and independent control with the 6(a) words.

**Place.** Evidence C-14.4-17.

Old:
> | T13, BK-3 | specified pending exercise | Evidence 1.90 records T13 coverage under the prior interval oracle.

New:
> | T13, BK-3, W-122 | specified pending exercise | Evidence 1.90 records T13 coverage under the prior interval oracle.

## 9. Former secondary copies

**If it waits:** No harm before a real secondary exists. Build it before the first one.

**Cost by reading.** 150–300 lines. F-RP94-01 · **SERIOUS CHALLENGE, D3**.

**Place.** D4 §12.6, copy accounting.

Old:
> Removing a target from configuration does not change that accounting.

New:
> Removing a target from configuration does not change that accounting. After standby or mirror replacement, with or without a disable, list the former target for deletion of every unit it may have received. Keep it until purge is verified there or the owner attests. Proof applies to its target alone.

**Place.** Core §12.7, deletion accounting.

Old:
> and retention of already recorded completion.

New:
> and retention of already recorded completion. Keep custody bound to the former target under D4 §12.6.

**Place.** Core §15, T177.

Old:
> an unreachable copy leaves only on the owner's attestation.

New:
> an unreachable copy leaves only on the owner's attestation. After secondary replacement, exercise W-123’s former-target checks.

## 10. Cancelled deletion

**If it waits:** Cancellation can imply deletion.

**Cost by reading.** 5–15 lines.

**Place.** D4 §12.6, standing line.

Old:
> Until then, `deletion_status` carries the line "Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key.".

New:
> Until `complete` or `cancelled`, `deletion_status` carries the line "Backup material outside UPMS's accounting may still contain some or all of the deleted content or its wrapped data key.".

**Place.** Core §12.7, standing line.

Old:
> Until the deletion reaches `complete` under D4 §12.6, deletion status carries the standing line

New:
> Until the deletion reaches `complete` or `cancelled` under D4 §12.6, deletion status carries the standing line

## 11. Effect of an own tagged record

**If it waits:** Tagged previews leave effects ambiguous.

**Cost by reading.** 15–35 lines.

**Place.** Core §12.3, tagged preview.

Old:
> by identity and kind, and nothing else of them

New:
> by identity, kind and deletion effect, and nothing else of them

**Place.** D4 §12.6, own tagged records.

Old:
> by identity and kind with the words

New:
> by identity, kind and deletion effect with the words

**Place.** D4 §12.6, before Confirm.

Old:
> **Confirm.** `delete_confirm

New:
> Each such record has the same `effect` field as the other rows of the preview, and the text says how many of those named on the page go and how many stay. Status and receipts repeat it; the deletion's state says whether it has happened. Count only disclosed rows.
>
> **Confirm.** `delete_confirm

**Place.** Evidence X14.

Old:
> except the identity and kind that the owner's deletion by direct entry shows

New:
> except the identity, kind and deletion effect that the owner's deletion by direct entry shows

**Place.** Evidence X11.

Old:
> it stands by identity and kind (W-99)

New:
> it stands by identity, kind and deletion effect (W-99)

**Place.** Evidence W-99.

Old:
> by identity, kind and the fixed words, and no tag

New:
> by identity, kind, deletion effect and the fixed words, and no tag

**Place.** Evidence Appendix B, C-12.6-33.

Old:
> is shown identity and kind alone | W-99 | open

New:
> is shown identity, kind and deletion effect; counts use disclosed rows | W-99, W-125 | open

## 12. Expansion support

**If it waits:** Expanded support can look assessed.

**Cost by reading.** 5–20 lines.

**Place.** D4 §10.5, agent rendering.

Old:
> Hub text without citations is labeled "orientation" (RT6, T160).

New:
> Hub text without citations is labeled "orientation" (RT6, T160). In `expand` mark citations of served text `support: unassessed` in data and “support unassessed” in text.

**Place.** Evidence T160 trajectory.

Old:
> An agent receives search results and an overview through MCP

New:
> An agent receives search results, an overview and excerpt and full expansions through MCP

## 13. Short event quotations

**If it waits:** A cut can look whole.

**Cost by reading.** 0–10 lines.

**Place.** D4 §11.1, recent events.

Old:
> (core §10.5.1, T64);

New:
> (core §10.5.1, T64). Quote the longest start of at most 240 UTF-8 bytes that ends at a character boundary. Mark a cut in data and text with `value_truncated: true`;

## 14. Visible direction controls

**If it waits:** Invisible marks can reorder neighbours.

**Cost by reading.** 5–15 lines.

**Place.** D4 §10.5, before §10.6.

Old:
> ### 10.6 Budgets (Contract: the rule; values unset)

New:
> In rendered replies and terminal echo, escape authored C0, C1, DEL, U+2028, U+2029 and the bidirectional controls (U+061C, U+200E–U+200F, U+202A–U+202E and U+2066–U+2069) as visible JSON escapes. Terminal echo may display tabs and newlines as layout.
>
> ### 10.6 Budgets (Contract: the rule; values unset)

## Left out

| Finding | Reason |
| --- | --- |
| F-GB77-07, label waits and retry tuning | Finite retry. Defer breakdown. |
| Suppression and lift logging | Proactive only. Gap wording covers unlogged changes. |
| F-RP96-06, X27 | Amendment 2 vote 8c stands. `index_input` proves no text loss. |
| `incomplete_input` | §§8.2 and 18 already allow the CLI reason. |
| P90, 24-hour expiry | Needs a core §12.3/DL1 retention decision. Amendment 4's warning stands. |
| Q-P88-1, other invisible characters | Preserve shaping and joins. |
| F-I10AC3-01, rendering bodies | D1 requires original and insertion bases. |
| F-P92-02 to -04, access explanations | Explain the rules in use at evaluation. |

## New evidence

W-115–W-128 and Appendix B remain open.

**Place.** Evidence §4.10, before §4.11.

Old:
> ### 4.11 Cases for the context modes (core 6.34 T169 to T173, T169 as amended by Amendment 16)

New:
> | Witness | Obligation | Trajectory and oracle | Mutant |
> | --- | --- | --- | --- |
> | W-115 | Checkpoint routes | Compare hidden and absent lists. Test legacy indexes, rebuilt tiers, delta, extraction, similarity, `NOT`, zero eligible checkpoints, context, span expansion, evidence and revocation. | Use a legacy index or list bytes; join across lists; omit notice; expose stored offsets |
> | W-116 | Authority | Deliver readable, tagged, deleted, absent, outside and malformed legacy authorities. Retry; revoke before send. | Display raw authority or omit its release dependency |
> | W-117 | Decision basis | Same direction with readable, hidden or empty bases. Expand readable bases only. | Omit direction for an empty basis |
> | W-118 | Binding renewal | Replay a review and a later renewal; the review still clears containment. Only current approval restarts work. | the review replayed as a renewal |
> | W-119 | Task engine time | With no engine time left, an ordinary search and `discover` run and draw none; a request to escalate beyond the balance without approval gets `escalation_required`. | an ordinary call draws |
> | W-120 | Exposure | Compare sent, stopped and interrupted releases across surfaces. A decision after only a cancelled release is refused with `exposure_required`. A begun send passes for both caller types. | Accept cancelled as a view; omit the fenced exposure |
> | W-121 | Withheld bodies | Check readable, tagged and absent renderings and other unserved kinds. Mark checkpoint bodies and excerpt sides with empty and populated lists. | Mark only populated lists; distinguish hidden targets |
> | W-122 | Restore warnings | Test ordered, reversed, legacy and unproven gaps; empty and repeated offers/status; a late captured reply with missing predecessors; an independent direct capture. | Use replay commit time; omit offer warning; excuse a captured reply |
> | W-123 | Replaced secondary | Replace each secondary with and without disable. Delete before and after. On restart or restore require proof at the former target or attestation. | Credit proof from the replacement |
> | W-124 | Cancellation | Compare status and retries before and after cancellation. Remove the outside-copy line. | Keep the line after cancellation |
> | W-125 | Tagged effects | Preview, confirm and retry a tagged target and survivor. Check existing codes, visible counts and unauthorized callers. | Drop the role; count an unreadable row |
> | W-126 | Expansion support | Expand both text layers and a locator. Mark served text citations in both forms. | Omit the text mark |
> | W-127 | Quotation cut | Overview/context: exact or crossing boundary, longest valid prefix, mark actual cuts. | Return a shorter prefix |
> | W-128 | Direction controls | Echo and render named controls and joiners. Confirm escapes and joins. | Emit U+061C raw or escape a joiner |
>
> ### 4.11 Cases for the context modes (core 6.34 T169 to T173, T169 as amended by Amendment 16)

**Place.** Evidence Appendix B, before Appendix A.

Old:
> ## Appendix A. Independence and coverage

New:
> | Clause | Obligation | Case | Status | Mutant |
> | --- | --- | --- | --- | --- |
> | C-10.8-10 | Checkpoint matching, excerpts, qualifications, coordinates and fixed absence line | W-115 | open | Use a legacy index or list bytes |
> | C-12.1-27 | Authority form, visibility, fallback and release dependency | W-116 | open | Display raw authority or omit its release dependency |
> | C-10.8-11 | Fixed decision basis direction in evidence | W-117 | open | Omit direction for an empty basis |
> | C-14.6-9 | Binding renewal and distinct replay | W-118 | open | the review replayed as a renewal |
> | C-12.1-28 | Begun send for check 4 and stopped exposure accounting | W-120 | open | Accept cancelled as a view |
> | C-10.8-12 | Withheld bodies, fixed markers and expansion refusal | W-121 | open | Mark only populated lists |
> | C-14.4-36 | Unknown endpoints and affected replies | W-122 | open | Use replay commit time |
> | C-12.6-37 | Target-specific custody and exit | W-123 | open | Credit proof from the replacement |
> | C-12.6-38 | Outside-copy warning ends at cancellation or completion | W-124 | open | Keep the line after cancellation |
> | C-10.5-20 | Expanded text citations carry unassessed support | W-126 | open | Omit the text mark |
> | C-11.1-13 | Longest 240-byte prefix; mark cuts | W-127 | open | Return a shorter prefix |
> | C-10.5-21 | Visible escaping in answers and terminal echo | W-128 | open | Emit U+061C raw or escape a joiner |
>
> ## Appendix A. Independence and coverage

## Draft 3

Claude confirmed draft 2 (`350ca1870f9a861dcceff203c0ec3f0992a04fd11faa447a44e6688e1277af5e`) in `UPMS_D4_0_86_Amendment_7_Claude_Confirmation_2026-12-27.md` (`be228adaec9e74e8e312a00e06c877a30bc64df28369ae723d6bb3781a9bc196`): PASS with named words. This draft puts them in word for word: point 11 says "how many of those named on the page go and how many stay". Its title and this section are the only other changes.

## Answers to review 1

| Finding | Taken | Reason |
| --- | --- | --- |
| F-A7-01 | Yes | Per-build cap. |
| F-A7-02 | Part | Projected offsets only. Warn at zero eligibility. |
| F-A7-03 | Yes, with legacy rule | Reject legacy non-identities before lookup. |
| F-A7-04 | Yes | Preserve ordinary replay. |
| F-A7-05 | Part | A fence can prevent sending. Preserve status visibility. |
| F-A7-06 | Yes | Marker is independent of actual references. |
| F-A7-07 | Part | Captured turns can depend on lost inputs. |
| F-A7-08 | Yes | Build before a real secondary. |
| F-A7-09 | Yes, with visible counts | Existing role codes. |
| F-A7-10 | Yes | Both votes dropped. |
| F-A7-11 | Yes | Mutants and clause coverage added. |
| F-A7-12 | Yes | Sentence break, longest prefix and shared rendering. |
| F-A7-13 | Yes, with scope and totals | Discovery and context can escalate. |
