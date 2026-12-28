# D4 0.86 and evidence 1.90 · Amendment 8, draft 1

28 December 2026 · SSDP 7.2.1 · Author: Codex (AI, Sol) · **PROPOSED: not ratified**

D-242–D-249 govern, with Amendment 1 choice 6(a) and Amendment 6 marking first. Vote on 1, 2, 3 and 5. Evidence awaits exercise. Core edits are in 2 and 3. D1, D2, annex and profile need no edits.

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

## 1. T145 exact agreement (F-B79-01, F-B81-06)

**SERIOUS CHALLENGE, evidence owner.** D-248 requires marking uncertainty. T145's blanket failure rule rejects it. Even a valid published sign can leave a crossing possible.

**If it waits:** A correct result can fail. Estimate by reading: 0 product lines, 30–80 test lines.

D1 F-45/F-46, D2 §9.4 and annex T145 already require honest coverage and independent agreement.

**Place.** Evidence §4.3, T145 row, oracle.

Old:
> At both comparisons, production and the reference agree on every plan, for each route and in the exact groups. The checks of note T145 on prunes, reads and publications hold

New:
> At both comparisons, require agreement on each exact route and group, including the exact set and reason of undecided spans under note T145. Its prune, read and publication checks hold

**Place.** Evidence §4.3, T145 row, planted faults.

Old:
> a correct route hit that the exact groups lose |

New:
> a correct route hit that the exact groups lose; treat a fitting published sign as excluding; trust a stale, split or gap-crossing run; shorten either flank to three characters; use a lexical occurrence as a recorded E2 value; mark a decisive formula undecided or clear a possible crossing under `NOT` |

**Place.** Evidence §4.3, note T145, Agreement.

Old:
> Any skipped exact-route input, cut to exact execution or group assembly, or incomplete exact result fails.

New:
> At the post-merge marking comparison alone, permit exactly the spans the reference leaves undecided under D4 §§9.1 and 10.2, for the same plan, route and border reason. Derive them by three-valued evaluation from fixture bytes, eligible runs, independently checked publication and generation facts, signs, gaps and atom kinds. Require the border notice where due. All other skips, cuts and incomplete results fail.

**Place.** Evidence §4.3, note T145, closure.

Old:
> Every incomplete exact comparison fails.

New:
> Apply only the exception in Agreement. Before comparing the product, require post-merge uncertainty in part (c), definite results after rebuild, and a complete control at both cuts. In separate border controls exercise fitting and excluding signs, stale and split runs, redaction gaps, the fourth character on either side, and recorded versus unrecorded E2 references.

## 2. Bound restore warnings (F-RP104-03)

**If it waits:** Repeated restores can crowd out offers and the first overview page. Estimate by reading: 130–250 product lines plus tests.

D1 F-46 and F-49 apply.

**Place.** Core §12.4, warning on an affected reply.

Old:
> every coverage line and every "as held then" read that the gap could affect says "records committed between ⟨t₁⟩ and ⟨t₂⟩ may be missing (restore ⟨id⟩)". For an unproven interval, use the wording of §12.7 on both surfaces. Where the end of another gap is unknown, the line says so. Key offers and deletion status carry the line too.

New:
> every affected coverage line and "as held then" read, key offer and deletion status shows the applicable gap warnings as D4 §14.4 specifies, with all intervals available by pages.

**Place.** Core §12.7, unproven interval after opening.

Old:
> Every coverage line and "as held then" read that the interval could affect says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)".

New:
> The full warning for the interval says "records committed after ⟨archive time⟩ may be missing, including deletions, restrictive controls and objections (restore ⟨id⟩)". Affected replies use §12.4.

**Place.** Core §15, T13.

Old:
> coverage and "as held then" reads name its interval

New:
> affected coverage and "as held then" reads account for its interval under §12.4

**Place.** Core §15, T176.

Old:
> coverage lines and "as held then" reads name it

New:
> affected coverage lines and "as held then" reads account for it under §12.4

**Place.** D4 §14.4, step 4, after the affected-reply rule.

Old:
> Other listed replies carry it.

New:
> Other listed replies carry it.
>
> On every reply carrying gap warnings, including restore status, group the full lines above by their three wordings before filling in times or identities, in data and text: the exact number of applicable gaps and the full line for the latest by restore commit position. Mark when there are earlier gaps. Give the caller a `restore_gaps{gap_ref, continuation_token?}` call to page all applicable full lines within reply bounds, newest first. Bind the reference to the caller, affected selection and cut. Recheck authority and reject a stale walk if its coverage changes. For a decision basis, page all affected full lines as part of the answer and mark the basis incomplete until those lines have been served. The detail pages, restore receipt and acknowledgment keep full wording.

**Place.** D4 §10.10, recall bounds.

Old:
> a key offer, a preview, `expand`, `get_evidence`, `get_history` and `deletion_status` count as recall

New:
> a key offer, a preview, `expand`, `get_evidence`, `get_history`, `restore_gaps` and `deletion_status` count as recall

**Place.** D4 §19, tool surface.

Old:
> | `upms_explain_access` | `explain_access` | §10.8 |

New:
> | `upms_explain_access` | `explain_access` | §10.8 |
> | `upms_restore_gaps` | `restore_gaps` | §14.4 |

**Place.** D4 §20, direct-entry restore commands.

Old:
> `restore` (with `--archive`, `test`,

New:
> `restore` (with `--archive`, `test`, `gaps`,

**Place.** Evidence §4.10, W-122.

Old:
> | W-122 | Restore warnings | Test ordered, reversed, legacy and unproven gaps; empty and repeated offers/status; a late captured reply with missing predecessors; an independent direct capture. | Use replay commit time; omit offer warning; excuse a captured reply |

New:
> | W-122 | Restore warnings | Test ordered, reversed, legacy and unproven gaps, empty and repeated offers and status, a late captured reply with missing predecessors, and an independent direct capture. Repeat each kind 60 times. Check counts, latest warnings and the full walk across affected surfaces and retries. Require first overview and offer pages at ordinary allowances. Check decision-basis pages and revocation mid-walk. | Hide a gap; merge wordings; use replay commit time; excuse a captured reply; omit an affected read; serve stale continuation |

**Place.** Evidence Appendix B, C-14.4-36.

Old:
> | C-14.4-36 | Unknown endpoints and affected replies | W-122 | open | Use replay commit time |

New:
> | C-14.4-36 | Unknown ends, exact grouped warnings on affected replies and bounded full walk | W-122 | open | Hide an earlier gap |

## 3. Checkpoint span mark (F-RP103-06)

**SERIOUS CHALLENGE, D3.** Core §5.1 gives notation to LaTeX. Capture, redaction and retrieval use it for checkpoint roles.

**If it waits:** Two meanings share one field. Estimate by reading: 45–90 product lines plus the schema step and tests.

Add a column at the next schema step (annex R2 points to D4).

**Place.** Core §5.1, Event spans.

Old:
> spans: [{range, source_class, language, script, notation?, origin_ref?}]   // notation: latex (H2)

New:
> spans: [{range, source_class, language, script, notation?, origin_ref?, checkpoint_part?}]   // notation: latex (H2)

**Place.** D4 §5.2, span row.

Old:
> `language_confidence`, `notation?`, `origin_ref?` | Spans of one revision are disjoint and cover the payload; `language` is BCP 47 or `und` |

New:
> `language_confidence`, `notation?`, `origin_ref?`, `checkpoint_part?` | Spans of one revision are disjoint and cover the payload; `language` is BCP 47 or `und`. For checkpoints only, mark each span `retained` or `reference_list`, including in an opening plan. Only `retained` is searchable. Reserve `notation` for LaTeX. |

**Place.** Evidence §4.10, W-115.

Old:
> evidence and revocation. | Use a legacy index or list bytes; join across lists; omit notice; expose stored offsets |

New:
> evidence and revocation. Check the separate mark after capture and redaction, beside a LaTeX span. | Use a legacy index or list bytes; join across lists; omit notice; expose stored offsets; put checkpoint marks in notation |

## 4. Older checkpoints (F-RP103-04)

No text needed. D-249 already requires retained fields. Unmarked old spans fail the filter after rebuild, and the reference-list warning misses this loss. Before supporting old stores, derive marks from canonical fields and verify recall by word and identity.

**If it waits:** No legacy store is in use. Estimate by reading: 0 lines now.

## 5. Scheduled-deletion listing (F-B81-03, F-GB82-01)

**If it waits:** Some deletions cannot be found from status, and a named follow-up can exceed one frame (F-GB82-02). Estimate by reading: 75–150 product lines plus tests.

Core §12.3 and D1 F-53 still require the whole authorized preview before confirmation.

**Place.** D4 §12.6, own tagged records, tenant status.

Old:
> Apply this entitlement to tenant status, including scheduled-deletion listings, from first use.

New:
> Tenant status applies the same entitlement from first use and may cut the list at 10,000 deletions, 5,000 restricted names overall or 32 per deletion, or earlier to fit one frame, provided each cut gives its exact authorized total and a direct-entry call to page the remaining deletions or all authorized records of the named deletion within frame bounds and under current rights.

**Place.** Evidence Appendix B, C-20-6.

Old:
> | C-20-6 | `upms status` reports scheduled deletions, queue depth, coverage statistics, integration defects | X30 | covered | closed by X30 (§4.8); was: A (X30) |

New:
> | C-20-6 | Status reports scheduled deletions, queue depth, coverage statistics and integration defects | X30, W-129 | partial | X30 covers the earlier rule. Verify authorized totals and both walks under frame limits. |

**Place.** Evidence §4.10, after W-128.

Old:
> Confirm escapes and joins. | Emit U+061C raw or escape a joiner |

New:
> Confirm escapes and joins. | Emit U+061C raw or escape a joiner |
> | W-129 | Scheduled-deletion status | Exceed each cap separately. Follow both direct-entry walks past the cuts, check exact authorized totals and shown effects, and withdraw entitlement during a walk. Check actual encoded frames. | Hide the last deletion; count hidden rows; return an oversized detail page |

## 6a. Taking back a tag

Keep the rule. Core §§7.4 and 14.2 bar declassification and D4 §7.1 warns the tag is permanent. A later D3 draft needs authority for the exact revision, an attributed trace, and rules for derived material, release and restore.

**If it waits:** A mistaken tag bars reading. Estimate by reading: 0 lines now.

## 6b. Clearing an unused proposed name

Keep explicit deletion (core §§8.6, 12.3 and DL1). Names may stay indefinitely (D4 §12.6). If the owner wants expiry, D3 must specify the deadline, concurrent use, the retained trace and restore.

**If it waits:** Unused names accumulate. Estimate by reading: 0 lines now.

No edits for 6a or 6b.
