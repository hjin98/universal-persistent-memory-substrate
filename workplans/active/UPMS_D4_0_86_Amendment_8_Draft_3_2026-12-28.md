# D4 0.86 and evidence 1.90 · Amendment 8, draft 3

28 December 2026 · SSDP 7.2.1 · Author: Codex (AI, Sol) · **PROPOSED: not ratified**

D-242–D-249 govern (Amendment 1 choice 6(a), Amendment 6 marking first). Vote on 1, 2, 3 and 5. Evidence awaits exercise. D1, D2, annex and profile need no edits. Core edits are below.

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
| `UPMS_D4_0_86_Amendment_7_Draft_3_2026-12-27.md` | `cd4e96fbf4b1a41317bd9f95f0329fc31e7c466e9711eeda54fdd5ea4f3c8b21` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_D4_0_86_Amendment_8_Draft_1_2026-12-28.md` | `373cd46ef4afe4644a328cb2019e2a3e998a6a06d35f3dc02cdd3e7dc8e614ff` |
| `UPMS_D4_0_86_Amendment_8_Claude_Review_1_2026-12-28.md` | `4601a923d37bfd6b39f659180704529f615832e4e08f2a091c27f81ec642baea` |
| `UPMS_D4_0_86_Amendment_8_Draft_2_2026-12-28.md` | `e3f7b6b4d5910a3394d196cdf56fb7180cc6e64beea3c705b05c1cbcf3dc31a6` |
| `UPMS_D4_0_86_Amendment_8_Claude_Confirmation_2026-12-28.md` | `2bbb52590291d4911d7ccfd675c555d10beadfb4adffe1491031c5fc19a050dc` |

## 1. T145 exact agreement (F-B79-01, F-B81-06)

**SERIOUS CHALLENGE, evidence owner.** D-248 can leave a crossing undecided after either cut, even with a published sign. T145's blanket failure rule conflicts with D-248 at those cuts. D1 F-45/F-46, D2 §9.4 and annex T145 support honest coverage and exact agreement.

**If it waits:** Correct marking can fail T145. Estimate by reading: 0 product lines, 15–40 test lines.

**Place.** Evidence §4.3, T145, oracle.

Old:
> At both comparisons, production and the reference agree on every plan, for each route and in the exact groups.

New:
> At both comparisons, production and the reference agree for every plan on each route, the exact groups and the exact set of undecided spans.

**Place.** Evidence §4.3, T145, planted faults.

Old:
> a correct route hit that the exact groups lose |

New:
> a correct route hit that the exact groups lose; treat a fitting published sign as excluding; trust a stale, split or gap-crossing run; shorten either flank to three characters; count a lexical occurrence as a recorded E2 value; mark a decisive formula undecided or clear a possible crossing under `NOT` |

**Place.** Evidence §4.3, note T145, Agreement.

Old:
> Any skipped exact-route input, cut to exact execution or group assembly, or incomplete exact result fails.

New:
> At either comparison, allow only the spans the independent reference leaves undecided solely at a border under D4 §§9.1 and 10.4, for the same plan and route. Derive them by three-valued evaluation from fixture bytes, runs, gaps, signs built independently, checked publications, generations and comparison identities, and atom kinds. Require exact equality, the border reason and the notice where due. Other skips, cuts and incomplete results fail.

**Place.** Evidence §4.3, note T145, closure.

Old:
> Every incomplete exact comparison fails.

New:
> Apply only the exception in Agreement. While borders are only marked, require an undecided span in part (c) at each cut. Exercise fitting and excluding signs, stale and split runs, a redaction gap, both fourth characters, and recorded and unrecorded references. Check hits, uncertainty and the notice for the reference pairs.

## 2. Bound restore warnings (F-RP104-03)

**If it waits:** Many warnings can crowd out offers and overview pages. Estimate by reading: 20–45 product lines plus tests.

Core §12.4 changes below. Its §12.7 loss warning stands. D1 F-46/F-49 require the limitation in the reply.

**Place.** Core §12.4, gap warnings.

Old:
> Key offers and deletion status carry the line too.

New:
> Key offers and deletion status carry the line too. Applicable gaps of the same wording, that of §12.7 included, share one line with their number, earliest start, latest known end and latest restore (D4 §14.4). The owner's `upms status` lists each gap singly.

**Place.** D4 §14.4 step 4, affected replies.

Old:
> Other listed replies carry it.

New:
> Other listed replies carry it. In data and text, group only gaps that can affect this reply, by their three wordings before filling in dates and identities. A single gap keeps its line. For several known intervals say “records committed in ⟨n⟩ gaps between ⟨earliest start⟩ and ⟨latest end⟩ may be missing (latest restore ⟨id⟩)”. For either wording without a known end, use the earliest start, and "(⟨n⟩ gaps, latest restore ⟨id⟩)" in place of "(restore ⟨id⟩)". Latest means last committed among the gaps counted. The owner's `upms status` keeps each full line.

**Place.** Evidence §4.10, W-122.

Old:
> an independent direct capture. | Use replay commit time; omit offer warning; excuse a captured reply |

New:
> an independent direct capture. With 60 of each wording, check every affected reply, a read affected by only some gaps, and disjoint intervals. Require exact counts, bounds and latest restore. The first offer and overview pages fit, and owner status lists all singly. | Use replay commit time; omit offer warning; count an inapplicable gap; use the latest start; merge wordings; claim a continuous gap; shorten the owner's list |

**Place.** Evidence Appendix B, C-14.4-36.

Old:
> Unknown endpoints and affected replies | W-122 | open | Use replay commit time |

New:
> Unknown ends and grouped warnings on affected replies, individual warnings on owner status | W-122 | open | Merge wordings or shorten owner status |

## 3. Checkpoint span mark (F-RP103-06)

**SERIOUS CHALLENGE, D3.** Core §5.1 gives notation to LaTeX. Capture and correction use it for checkpoint roles.

**If it waits:** Two meanings share one field. Estimate by reading: 45–90 product lines plus the next schema step and tests.

**Place.** Core §5.1, Event spans.

Old:
> spans: [{range, source_class, language, script, notation?, origin_ref?}]   // notation: latex (H2)

New:
> spans: [{range, source_class, language, script, notation?, origin_ref?, checkpoint_part?}]   // notation: latex (H2)

**Place.** D4 §5.2, span row.

Old:
> `language_confidence`, `notation?`, `origin_ref?` | Spans of one revision are disjoint and cover the payload; `language` is BCP 47 or `und` |

New:
> `language_confidence`, `notation?`, `origin_ref?`, `checkpoint_part?` | Spans of one revision are disjoint and cover the payload; `language` is BCP 47 or `und`. Checkpoint spans are marked `retained` or `reference_list`. Only `retained` is searchable in a checkpoint. |

**Place.** Evidence §4.10, W-115.

Old:
> evidence and revocation. | Use a legacy index or list bytes; join across lists; omit notice; expose stored offsets |

New:
> evidence and revocation. Check marks after capture and correction, with empty notation in these checkpoints. | Use a legacy index or list bytes; join across lists; omit notice; expose stored offsets; put the checkpoint mark in notation |

## 4. Older checkpoints (F-RP103-04)

No text needed. D-249 requires retained fields. The rebuild still skips old unmarked checkpoints. A supported legacy upgrade must derive the marks from canonical fields and check recall by word and identity.

**If it waits:** No legacy store is in use. Estimate by reading: 0 lines now.

## 5. Scheduled deletions (F-B81-03, F-GB82-01)

**If it waits:** A bounded summary still has no explicit allowance. Estimate by reading: 0–20 product lines plus tests.

Tenant status can summarize. Core §12.3 and D1 F-53 still require the authorized set before confirmation. Beyond 10,000, a still-scheduled deletion can appear when enough earlier entries leave.

**Place.** D4 §12.6, own tagged records, tenant status.

Old:
> Apply this entitlement to tenant status, including scheduled-deletion listings, from first use.

New:
> Apply this entitlement to tenant status, including scheduled-deletion listings, from first use. Tenant status may, to fit one frame, list at most 10,000 scheduled deletions, 5,000 restricted names and 32 for each deletion (**initial defaults**), giving exact authorized totals for cuts and the direct-entry `deletion_status` call to page all restricted records of a listed deletion whose names were cut.

**Place.** Evidence Appendix B, C-20-6.

Old:
> | C-20-6 | `upms status` reports scheduled deletions, queue depth, coverage statistics, integration defects | X30 | covered | closed by X30 (§4.8); was: A (X30) |

New:
> | C-20-6 | Status reports scheduled deletions, queue depth, coverage statistics and integration defects | X30, W-129 | partial | Verify authorized totals and per-deletion paging. |

**Place.** Evidence §4.10, after W-128.

Old:
> Confirm escapes and joins. | Emit U+061C raw or escape a joiner |

New:
> Confirm escapes and joins. | Emit U+061C raw or escape a joiner |
> | W-129 | Scheduled-deletion status | Exceed the deletion cap and both name caps, including the current limits of 10,000, 32 per deletion and 5,000 overall. Check exact authorized totals, shown effects and frame fit. Follow one deletion larger than a frame through direct-entry status. Withdraw entitlement during the walk. | Count hidden rows; lose restricted details; return an oversized frame |

## 6a. Taking back a tag

Keep the rule. Core §§7.4 and 14.2 and D4 §7.1 give nobody that authority. The eligible owner can delete the record and save the text anew. A later D3 proposal needs an authorized actor, attributed trace and rules for derivation, release and restore.

**If it waits:** A mistaken tag still bars reading. Estimate by reading: 0 lines now.

## 6b. Clearing an unused proposed name

Keep confirmed deletion (core §§8.6, 12.3 and DL1). Automatic expiry would need a D3 exception specifying the deadline, concurrent use, trace and restore.

**If it waits:** Unused proposals can stay indefinitely. Estimate by reading: 0 lines now.

## Answers to review 1

| Finding | Taken | Why |
| --- | --- | --- |
| F-A8-01 | Yes | Fitting signs survive rebuild. Restore “every plan”. The small E2 case checks the open set alone, so require the recorded-hit and notice checks too. |
| F-A8-02 | Yes, with clearer bounds | Keep all three wordings and the owner's individual lines. A bounded date range may contain dates outside every counted gap. |
| F-A8-03 | Yes | Redaction refuses checkpoints. Correction creates their replacement spans. |
| F-A8-04 | Yes, with a qualification | Direct entry already fits each detail page to a frame. The scheduled summary owes totals. Omitted deletions need to remain scheduled to appear later. |
| F-A8-05 | Yes | Give costs, explain the cuts and include both facts about the current rules. |

## Confirmation

| Finding | Taken | Why |
| --- | --- | --- |
| F-A8-06 | Yes | §10.4 governs unevaluated spans. |
| F-A8-07 | Yes | Counted gaps delimit the warning. |
| F-A8-08 | Yes | Core binds group fields. |
| F-A8-09 | Yes | All caps match source. |
