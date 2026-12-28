# D4 0.86 and evidence 1.90 · Amendment 7, draft 1

27 December 2026 · SSDP 7.2.1 · Codex (AI, Sol) · **PROPOSED: not ratified**

Vote separately on each point and its checks. Costs estimate program lines by reading, excluding tests.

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

D-242–D-248 govern, with 6(a) of Amendment 1 and marking first under Amendment 6. `scratch/apply.py` checks anchors.

## 1. Checkpoint hits

P91 §8a, F-B78-03. Retrieval opens raw bytes.

**If it waits:** An excerpt, match or count can disclose a withheld identity.

**Cost by reading.** 150–280 lines, reindex checkpoints and version plans.

**Upstream.** Annex R2 below. D2 §§3–4 and D1 F-46 already govern admitted text and hidden inputs.

**Place.** D4 §10.8, before release.

Old:
> Every read operation's result is released only through §13.

New:
> **Checkpoint hits.** For checkpoint hits, search text independent of reference lists on every route. Excerpt the §12.2 projection within the usual bounds. Cite the whole revision. Give no raw span coordinates. Apply §13 to references shown.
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

## 2. Decision authority references

F-B78-09 · **SERIOUS CHALLENGE, D3.** Bare references blur local and outside rules.

**If it waits:** A decision can show a rule identity after access is withdrawn.

**Cost by reading.** 90–160 lines across validation, legacy handling and projection.

**Upstream.** Core §§5.4 and 6.9 below. D1 Definition 2.10 still requires an attributed rule reference.

**Place.** Core §5.4, decision fields.

Old:
> decider, authority_basis_ref                // a reference to the project's rule, never inferred from rights

New:
> decider, authority_basis_ref                // a reference to the project's rule, never inferred from rights; exact UPMS revision or declared external rule locator

**Place.** Core §6.9, decision rendering.

Old:
> Whether it is in force under the project's rules is the front end's determination.

New:
> Whether it is in force under the project's rules is the front end's determination. Check the UPMS rule’s current eligibility and include the displayed revision in release checks. For absent, unreadable and untyped references use “authority basis unavailable”.

**Place.** D4 §12.1, decision projection.

Old:
> this decision-status surface is built once D-123 is decided.

New:
> this decision-status surface is built once D-123 is decided. New `authority_basis_ref` values are `{revision_id}` (an exact UPMS rule revision readable by the writer) or `{system, identifier}` (an external rule locator). Reject a UPMS revision locator in either external field. Show external values as declared. Apply core §6.9 in data and text on every delivery.

## 3. Where to read a decision's basis

P91/P93. Specify the existing direction.

**If it waits:** A caller cannot rely on where to find the basis.

**Cost by reading.** 0–10 lines. Pin the existing words.

**Upstream.** Core §7.3.5 and D1 F-46 govern visibility.

**Place.** D4 §10.8, get_evidence return.

Old:
> shown as "private source" (core §7.3.5)

New:
> shown as "private source" (core §7.3.5) For every decision add “not listed here; upms_expand with detail excerpt or full lists those you may read” in data and text.

## 4. Renew a reviewed processor binding

SC-P97-01. Restore review refuses renewal after clearance.

**If it waits:** Deferred language work can stay held through an upgrade.

**Cost by reading.** 60–120 lines, including durable and stale-review checks.

**Upstream.** Core §§7.4 and 12.7 stand.

**Place.** D4 §14.6, after review.

Old:
> It then clears the scope's containment.

New:
> It then clears the scope's containment. By re-authenticated direct entry, the owner may renew the exact processor binding on a scope released from containment. Log renewal against the latest completed review. Recheck scope state and binding at commit. Change only the binding.

**Place.** D4 §14.1, restore review entry.

Old:
> | `restore_review` | Scope identity, restore identity, the revisions the review committed |

New:
> | `restore_review` | Scope, restore and committed revisions. Renewal also binds the latest completed review and exact binding. Replay leaves containment and permissions in place. |

## 5. Keep the task's engine allowance

F-CJ-03. Keep the shared 30 s cap on repeated work.

**If it waits:** Ordinary calls can keep drawing engine time after the task budget is spent.

**Cost by reading.** 80–160 lines for shared reservations and settlement, plus ordinary-call accounting.

**Upstream.** Annex R9 and D2 §§7.2–7.4 stand. Exercise annex T158 below.

**Place.** D4 §10.6, escalation.

Old:
> its returned-context component bounds the content UPMS releases for the task (§10.10).

New:
> its returned-context component bounds the content UPMS releases for the task (§10.10). Reserve and charge each build’s engine time to its task, including ordinary calls and continuations. Further work needs owner approval when the allowance runs out.

**Place.** Annex T158.

Old:
> within the task budget it proceeds and records the escalation

New:
> within the task budget it proceeds and records the escalation; include a task exhausted by ordinary calls

**Place.** Evidence C-10.6-5.

Old:
> Task budget 30 s / 50,000 tokens per `task_ref` | T158, X31(m), V-50 | covered

New:
> Task budget 30 s / 50,000 tokens per `task_ref`, ordinary builds included for engine time | T158, X31(m), V-50, W-119 | open for revised oracle

## 6. Conservative exposure accounting

F-CJ-05 · **SERIOUS CHALLENGE, D4.** Unify exposure accounting.

**If it waits:** Deletion status can give a smaller account than notes, decisions and evidence.

**Cost by reading.** 30–60 lines in shared accounting and status.

**Upstream.** Core §§6.9, 8.2 and invariant D2 below. D1 F-10 still governs actual views.

**Place.** Core §8.2, exposure rule.

Old:
> Every later write from the same session (events, claims, objections, decisions, coordination records, checkpoints, corrections) is `exposed_to` everything released to the session before it.

New:
> Every later write from the same session (events, claims, objections, decisions, coordination records, checkpoints, corrections) is `exposed_to` everything released to the session before it. Use D4 §13.1 for conservative exposure accounting, including §6.9 check 4 and invariant F5.

**Place.** D4 §13.1, before reply coverage.

Old:
> This section covers replies to owner operations, agent sessions and captured turns.

New:
> This section covers replies to owner operations, agent sessions and captured turns. Count every committed item-bearing release as possible exposure, including cancelled and fenced sends. Deletion status shows the recorded send state.

**Place.** D4 §13.1, what a release proves.

Old:
> A committed release record proves that UPMS released the content, not that anyone received or read it.

New:
> A committed release record proves the reply was committed for release.

**Place.** D4 §12.6, Status.

Old:
> and the releases outside UPMS (D2, T84, T112).

New:
> and possible exposure under §13.1 (D2, T84, T112).

**Place.** D4 §24, R-6.

Old:
> a crash between commit and write counts the content as released

New:
> a crash between commit and write counts under §13.1

**Place.** Core §6.9, exposure statement.

Old:
> Exposure records what UPMS released to the decider's views, not what the decider read or understood (TE-R20).

New:
> Exposure names possible inputs under D4 §13.1 (TE-R20).

**Place.** D4 §13.3, ancestry.

Old:
> This is exactly "everything UPMS released to its session before it" under the per-session binding, and its conservative superset under the group binding (core §8.2).

New:
> Resolve its releases as possible exposure under §13.1.

**Place.** Evidence Appendix B, C-13.1-6.

Old:
> Committed-but-unsent release counts as released (exposure) | X30 | covered

New:
> Committed-but-unsent item-bearing release counts as possible exposure across the named surfaces | X30, W-120 | open for revised oracle

**Place.** Core §15, invariant D2.

Old:
> markers and content released outside UPMS | 12.3–12.4

New:
> markers and possible exposure under D4 §13.1 | 12.3–12.4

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

## 7. Withheld bodies in history and expansion

F-CJ-06. Unratified I-124 defers bodies. Preserve D1’s original and sourced insertion requirements.

**If it waits:** History promises bodies it withholds, and expansion gives the wrong refusal.

**Cost by reading.** 30–60 lines, checking access before the distinct refusal.

**Upstream.** D1 Definition 16.10 and annex R7.3/T163 stand.

**Place.** D4 §10.8, expand return.

Old:
> at `full`, the whole revision; under current eligibility

New:
> at `full`, the whole revision; under current eligibility. For a readable rendering or another readable kind whose body is unserved here, return `unsupported_in_slice`. Apply §7.2 to absent or unreadable revisions.

**Place.** D4 §10.8, full history.

Old:
> | Whole revisions | `index` |

New:
> | Readable event and coordination bodies. Mark withheld checkpoint record references `refs: not_served_in_slice`, or `old_refs` and `new_refs` in excerpts. Other readable kinds retain attribution and `body: not_served_in_slice`. Lifecycle restrictions apply. | `index` |

**Place.** D4 §18, unsupported_in_slice.

Old:
> | `unsupported_in_slice` | §5.3 |

New:
> | `unsupported_in_slice` | §§5.3, 10.8 |

## 8. Restore gaps with and without an end

F-B78-06 to -08, F-P92-02 to -04 · **SERIOUS CHALLENGE, D3.** Dates and affected replies need evidence.

**If it waits:** A reader can rely on a false date, incomplete offers or incomplete copy accounting.

**Cost by reading.** 110–220 lines including legacy replay, predecessors and bounded notices.

**Upstream.** Core §12.4 below. D1 §11's inspection scope stands.

**Place.** Core §12.4, gap wording.

Old:
> For an unproven interval, use the wording of §12.7 on both surfaces.

New:
> For an unproven interval, use the wording of §12.7 on both surfaces. Apply D4 §14.4 step 4 for other gaps and for deciding which replies carry the line.

**Place.** D4 §14.4, step 4.

Old:
> (core §12.4, D-123).

New:
> (core §12.4, D-123). If the evidence cannot place the end after the cut, say “records committed after ⟨t₁⟩ may be missing; gap end unknown (restore ⟨id⟩)”. A later restore commit proves no endpoint. Give the line on coverage, history, authorized key offers and deletion status, including re-delivery, unless commit order and dependencies rule out an effect. Captured replies with uncertain predecessors qualify. Carry it in data and text within reply bounds. Where a gap could affect `explain_access`, label its evaluation “rights evaluated on restored state” in data and text.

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

## 9. Custody stays with the old standby or mirror

F-CK-01b, F-RP94-01 · **SERIOUS CHALLENGE, D3.** Replacement misattributes custody.

**If it waits:** Deletion can show managed completion while the former target holds the bytes.

**Cost by reading.** 150–300 lines plus durable target identities, legacy reconciliation and replay.

**Upstream.** Core §12.7 and T177 below. Profile follows that rule.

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

## 10. Cancelled deletions

F-RP93-04. A cancellation deletes nothing.

**If it waits:** Status can speak of deleted content after cancellation.

**Cost by reading.** 5–15 lines in status and re-delivery.

**Upstream.** Core §12.7 has the same exception below.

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

## 11. Visible effect of an own tagged record

F-RP96-04. Show targets and surviving dependents distinctly.

**If it waits:** The owner can confirm an ambiguous preview.

**Cost by reading.** 15–35 lines in projection and confirmation binding.

**Upstream.** Core §12.3 below. AC1 already refers to that exception. D1 F-46.2 stands.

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
> Show `effect: removed` or `effect: retained` for each disclosed tagged record. Bind it at confirmation. Status and receipts distinguish proposed, committed and cancelled effects.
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

**Place.** Evidence C-12.6-33.

Old:
> is shown identity and kind alone

New:
> is shown identity, kind and deletion effect alone

## 12. A label waiting for retry

F-GB77-07. Status omits label retries.

**If it waits:** An idle queue can conceal pending label work.

**Cost by reading.** 20–45 lines for an owner-only aggregate.

**Upstream.** Core and D2 processing rules stand.

**Place.** D4 §21, unprocessed owner status.

Old:
> A read whose cancellation has completed has ended.

New:
> A read whose cancellation has completed has ended. Owner status counts readable labels awaiting embedding retry by reason and gives the earliest retry time for each.

## 13. Support on expansion

T160 misses expansion. Its data already count unassessed support.

**If it waits:** An expanded passage can appear assessed.

**Cost by reading.** 5–20 lines across expansion renderers.

**Upstream.** Annex T160 and D1 F-49 stand.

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

## 14. A short event quotation

P91. Specify the existing 240-byte cut marker.

**If it waits:** A later build can silently show part as whole.

**Cost by reading.** 0–10 lines to align rendering.

**Upstream.** D1 F-49 and D2 §2 stand.

**Place.** D4 §11.1, recent events.

Old:
> (core §10.5.1, T64);

New:
> (core §10.5.1, T64). Quote at most 240 UTF-8 bytes, ending at a character boundary. Mark a cut in data and text with `value_truncated: true`;

## 15. Recover suppression and its lift

The current log omits suppression and lift.

**If it waits:** A suppressed note can surface after restore.

**Cost by reading.** 100–200 lines for log-first handling, replay and old-archive warnings. Replica log availability now matters for these writes.

**Upstream.** Core §12.4 below. D1 meaning stands.

**Place.** Core §12.4, recovery log.

Old:
> and **dissent**: objections

New:
> suppression and its lift (D4 §14.1), and **dissent**: objections

**Place.** D4 §14.1, after restriction_tag.

Old:
> | `restriction_tag` | Target identity, tag |

New:
> | `restriction_tag` | Target identity, tag |
> | `suppression` | Logical item, target revision, control identity and state (`active` or `lifted`). Replay in log order under §12.4. Where the selected cut and surviving evidence leave a possibly unlogged pre-adoption change, affected coverage and history say “suppression changes may be missing (restore ⟨id⟩)”. |

## 16. Direction controls in displayed text

Q-P88-1. Escape remaining directional marks.

**If it waits:** Three invisible marks can still reorder displayed neighbours.

**Cost by reading.** 5–15 lines in shared escaping.

**Upstream.** D1 F-49 stands. Display escaping preserves original text.

**Place.** D4 §20, heading.

Old:
> ## 20. Command line (Contract)

New:
> ## 20. Command line (Contract)
>
> In rendered replies and terminal echo, escape authored C0, C1, DEL, U+2028, U+2029 and the bidirectional controls (U+061C, U+200E–U+200F, U+202A–U+202E and U+2066–U+2069) as visible JSON escapes. Terminal echo may display tabs and newlines as layout.

## Matters left out

| Finding | Disposition |
| --- | --- |
| F-RP96-06, X27 | Vote 8c stands. `index_input` proves no text loss. |
| F-GB77-07, retry tuning | Show waits first. |
| `capture_rejected{incomplete_input}` | §§8.2 and 18 allow the CLI’s reason. Unmarked pastes remain uncertain. |
| P90, 24-hour expiry | Keep Amendment 4’s warning or commission a core §12.3/DL1 exception. Resolve reuse and restore first. |
| Q-P88-1, every invisible character | Preserve shaping and emoji joins. |
| F-I10AC3-01, body alone | D1 Definition 16.10 requires original and insertion bases. |

## Evidence rows

W-115 to W-130 are open, one per point in order. Changed oracles need a new exercise.

**Place.** Evidence §4.10, new witness table before §4.11.

Old:
> ### 4.11 Cases for the context modes (core 6.34 T169 to T173, T169 as amended by Amendment 16)

New:
> | Witness | Sources | Obligation | Trajectory, oracle and fault |
> | --- | --- | --- | --- |
> | W-115 | §§10.8, 12.2, 13; R2 | Checkpoint hits | Search/context match on text only. Compare hidden and absent references, and test a query matching only a readable list entry. Require projected excerpt, whole citation and removal before send. |
> | W-116 | §12.1; core §§5.4, 6.9 | Authority reference | Readable, tagged, absent, legacy and external references across projections and retries. Hidden equals absent. Fence a change before send. |
> | W-117 | D4 §10.8 | Decision basis direction | Readable, hidden and empty bases yield one direction on every page. Expansion returns readable bases only. |
> | W-118 | D4 §§8.3, 14.6 | Renewal after review | Approve, change the binding, renew and restart. Only current approval permits deferred work. Reject stale review and contained scope. |
> | W-119 | D4 §10.6; T158, T166 | Ordinary engine draws | Exhaust one task with ordinary builds and continuations. Check concurrent reservations, independent tasks and owner approval beyond the balance. |
> | W-120 | D4 §§12.6, 13.1–13.3; core §8.2 | Exposure bound | Compare notes, decisions, evidence and deletion status after sent, cancelled, fenced and interrupted sends. Require possible exposure and actual recorded state. |
> | W-121 | D4 §§7.2, 10.8, 18; D1 Definition 16.10 | Withheld bodies | Test readable, tagged and absent renderings, other withheld bodies and both checkpoint excerpt sides. Require accurate markers and indistinguishable refusals. |
> | W-122 | D4 §14.4; core §12.4; T13, BK-3 | Gap endpoints and affected replies | Ordered, reversed-clock, legacy and unproven gaps. Check affected replies, empty offers, retries and a later dependent capture versus an independent one. |
> | W-123 | D4 §12.6; core §12.7 | Secondary replacement | Replace each secondary with and without disabling. Delete before and after replacement. Restart or restore. Only old-target proof or attestation releases its hold. |
> | W-124 | D4 §12.6; core §12.7 | Cancelled status | Read before cancellation, after cancellation and on retry. Require the standing sentence only before cancellation. |
> | W-125 | D4 §12.6; core §12.3, AC1; W-99 | Restricted effect | Preview, confirm and retry a tagged target and survivor. Only entitled direct entry sees their distinct effects. |
> | W-126 | D4 §21 | Label wait | Show current pending retries by reason and earliest time. Clear them and reject obsolete counts. No label identities. |
> | W-127 | D4 §§10.5, 10.8; T160 | Support label | Serve both text layers and a locator. Require support marks on citations of served text, in both forms. |
> | W-128 | D4 §11.1 | Truncated event | Test 240 bytes exactly, a crossing character and a locator in overview and context. Mark actual cuts only. |
> | W-129 | D4 §§12.4, 14.1; core §§6.6, 12.4 | Replay suppression | Restore cuts before suppression and lift. Check replay, retries, log outage and the unlogged legacy warning. |
> | W-130 | D4 §20 | Direction marks | Echo and render all direction marks plus joiners. Require visible escapes and text round trip with joins preserved. |
>
> ### 4.11 Cases for the context modes (core 6.34 T169 to T173, T169 as amended by Amendment 16)

## Limits

Source inspection only. Claude review and owner votes are due.
