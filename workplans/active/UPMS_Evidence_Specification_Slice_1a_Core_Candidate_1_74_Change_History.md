# UPMS Evidence Specification, Change Map (Candidate 1.73 → 1.74)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.74 is bound with D4 0.72 and repairs Astra's round two on the D-205 package (`UPMS_D205_Package_Independent_2_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73.md` | `451af779bedb7b35c6153ab85e3076de06fdf3b3ce725cb5531360df7f87094f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74.md` | `3d4eef43cbcf31c99978620e9c93a00a0bc6301a4666e33ea172ce4f81809a6b` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D205-R2-01, F-D205-R2-01 to -04 | As the edits' names state |

## Edits

### 1.74.1 title

Was:

````text
Slice 1a-core, Candidate 1.73

````

Now:

````text
Slice 1a-core, Candidate 1.74

````

### 1.74.2 revision 1.74 note

Was:

````text
(`UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md`). Appendix B's counts are unchanged.

Change maps:
````

Now:

````text
(`UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md`). Appendix B's counts are unchanged.

**Revision 1.74** is bound with D4 0.72 and repairs Astra's round two (`UPMS_D205_Package_Independent_2_Astra_Review.md`, NO-PASS for 1.73): §6.6 replaces 1.73's interval for a constant sample by a worst-case bound, and measures the gate's false-pass rate before the freeze (SC-D205-R2-01); Q4-1 gains the surviving void row, and Q4-2 the recoverable form of physical copies; Q4-5 gains stale producers and deferred detection; CH-1 pins the window rule's example; three summaries follow their clauses (F-D205-R2-01 to -04). Appendix B's counts are unchanged.

Change maps:
````

### 1.74.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_74_Change_History.md`; for 1.55
````

### 1.74.4 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_72.md` ("D4 §n")
````

### 1.74.5 bench plan

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_4.md` is part
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_5.md` is part
````

### 1.74.6 §6.6 constant samples (SC-D205-R2-01)

Was:

````text
and the interval of a constant sample is that constant, labeled degenerate. Results are read
````

Now:

````text
and which baselines cover a category is frozen before any result exists: a missing result of such a baseline is incomplete evidence, never a partial comparison. **A constant sample** (every paired difference equal to one value `c`) has no bias-corrected interval, and its bootstrap spread of zero is not its uncertainty. Its endpoints are the worst case that `n` equal episodes leave open: with `p = 1 − 0.025^(1/n)`, the upper endpoint is `c + p·(1 − c)` and the lower is `c − p·(1 + c)`, since differences lie in [−1, 1] and at most a share `p` of the population can differ from `c` at that confidence. The result is labeled `constant`. **False-pass rate.** Before the freeze, the whole decision rule is run on simulated populations at the planned episode numbers: a six-point regression in one category, once spread evenly and once concentrated in rare large losses, beside a strong improvement elsewhere; and no improvement at all. The share of samples that pass is reported for each. If any exceeds 5%, the episode numbers or the rule are changed in a reviewed revision before the freeze, never after results. Results are read
````

### 1.74.7 Q4-1 (F-D205-R2-03)

Was:

````text
| Q4-1 LOG-PARTS | D4 §14.2, §14.4, §14.5 (A1); core §12.4 | Over F-ENV, confirm a whole-scope deletion whose entry needs several parts, and let it reach `execute_at`. **Start-up:** crash `upmsd` (a) between two parts, (b) after the last part, (c) after the entry and before its canonical commit, with its preconditions still holding and, separately, with the deletion cancelled meanwhile by a fixture so that they fail, (d) after the canonical commit and before the decision, (e) after the decision; and (f) with the last part torn. **Restore** from a canonical cut before the deletion, with a log prefix that ends (g) between the parts, (h) after the entry, undecided, (i) after its `commit`, (j) after its `void`; and (k) as (i) with one part corrupted. In mode `replica`, (l) let the log copy lag behind the parts. Commit another operation between two parts throughout. Retry the request in each | One barrier covers every unit, or none does, in every branch. (a), (b), (f): the parts have no effect, and the retry writes new ones. (c): start-up commits it once where the preconditions hold, and voids it where they fail. (d): start-up appends `commit` from the surviving row. (e): nothing runs again. (g): nothing of it applies. (h): its scope is contained `restore_unresolved`, with neither commit nor void. (i): it applies whole. (j): it does not apply. (k): the restore is refused. (l): the entry is not appended before every part is durable in both copies. The other operation is unaffected, and no log record exceeds its bound | A barrier per part; parts applied without their entry; a missing part ignored; an undecided restored entry committed or voided; the entry appended before its parts are durable |

````

Now:

````text
| Q4-1 LOG-PARTS | D4 §14.2, §14.4, §14.5 (A1); core §12.4 | Over F-ENV, confirm a whole-scope deletion whose entry needs several parts, and let it reach `execute_at`. **Start-up:** crash `upmsd` (a) between two parts, (b) after the last part, (c) after the entry and before its canonical commit, with its preconditions still holding and, separately, with the requester's right withdrawn meanwhile so that they fail, (d) after the canonical commit and before the decision, (e) after the decision, (f) with the last part torn, and (m) after a failed precondition's void row is committed and before its `void` decision. **Restore** from a canonical cut before the deletion, with a log prefix that ends (g) between the parts, (h) after the entry, undecided, (i) after its `commit`, (j) after its `void`; and (k) as (i) with one part corrupted. In mode `replica`, (l) let the log copy lag behind the parts. Commit another operation between two parts throughout. Retry the request in each | One barrier covers every unit, or none does, in every branch. (a), (b), (f): the parts have no effect, and the retry writes new ones. (c): start-up commits it once where the preconditions hold, and voids it where they fail. (d): start-up appends `commit` from the surviving row. (e): nothing runs again. (m): start-up appends `void` from the surviving row, applies nothing, and the retry gets the original receipt. (g): nothing of it applies. (h): its scope is contained `restore_unresolved`, with neither commit nor void. (i): it applies whole. (j): it does not apply. (k): the restore is refused. (l): the entry is not appended before every part is durable in both copies. The other operation is unaffected, and no log record exceeds its bound | A barrier per part; parts applied without their entry; a missing part ignored; an undecided restored entry committed or voided; a surviving void row ignored or decided anew; the entry appended before its parts are durable |

````

### 1.74.8 Q4-2 physical copies

Was:

````text
| Q4-2 KEY-EXIT | D4 §5.2, §12.6, §14.3, §14.5, §15 (A2) | Mode `archive`, a daily archive that always keeps one current. Delete X and stall its purge (i) at a surface that fails, (ii) with one segment unfinished, (iii) under an open archive pin; look for X's wrapped key each time. Complete the purge; build three later archives; on a separate copy of the instance, restore the oldest archive that still holds X; then rotate the earlier archives away. Scan the live canonical store and each later archive, decrypted with the kit. **Mode `replica`:** take a base backup before the purge, purge X, take one before and one after the daily table rewrite, and search the files of each base and the log segments for the bytes of X's wrapped key | While (i), (ii) or (iii) lasts, X's wrapped key is present and unwraps. After `purged_live` it is in no live table and no later archive. `deletion_status` lists only the copies that hold X, and after they leave the state is `managed_complete` and the key `destroyed`, with archives still being written. The restored archive reads X's key from its own inventory, and the tombstone purges X before serving. In mode `replica`, every base and log segment whose files hold those bytes is listed as a copy until it rotates, and the base taken after the rewrite holds none | The key removed before every live surface is purged, or under an archive pin; the key kept until archives stop; later archives listed as copies; the rewrite omitted; a physical copy that holds the bytes unlisted |

````

Now:

````text
| Q4-2 KEY-EXIT | D4 §5.2, §12.6, §14.3, §14.5, §15 (A2) | Mode `archive`, a daily archive that always keeps one current. Delete X and stall its purge (i) at a surface that fails, (ii) with one segment unfinished, (iii) under an open archive pin; look for X's wrapped key each time. Complete the purge; build three later archives; on a separate copy of the instance, restore the oldest archive that still holds X; then rotate the earlier archives away. Scan the live canonical store and each later archive, decrypted with the kit. **Mode `replica`:** take a base backup before the purge, purge X, take one before and one after the daily table rewrite, and decrypt each base and log segment and search its pages and records for the bytes of X's wrapped key, with the base taken before the purge as the known positive | While (i), (ii) or (iii) lasts, X's wrapped key is present and unwraps. After `purged_live` it is in no live table and no later archive. `deletion_status` lists only the copies that hold X, and after they leave the state is `managed_complete` and the key `destroyed`, with archives still being written. The restored archive reads X's key from its own inventory, and the tombstone purges X before serving. In mode `replica`, every base and log segment that holds those bytes is listed as a copy until it rotates, and the base taken after the rewrite holds none | The key removed before every live surface is purged, or under an archive pin; the key kept until archives stop; later archives listed as copies; the rewrite omitted; a physical copy that holds the bytes unlisted |

````

### 1.74.9 Q4-5 (F-D205-R2-02)

Was:

````text
| Q4-5 TAGS | D4 §9.2, §12.3, §14.1 (A8, A11) | Beside a readable record, commit one with the `embargo` tag and then index both; search from a reader without the tag, and compare with a world without the tagged record. Capture the span "配置缓存" with its language detected as `en` by a fixture detector, and correct it to `zh-Hans`; search a Chinese dictionary word of it with the language filter on each tag, before and after; correct it again to `und`, and back; run detection again; read history; restart; restore an archive cut before the first correction, with the log | Answers, coverage and absence are the same in both worlds, and no model-based job received the tagged text. The span is found under the filter of its current tag and not under the other, and the dictionary word matches only under `zh-Hans`'s analysis. Its bytes, revision and citations are unchanged, and no posting of an older generation is served. Detection does not replace the tag, history shows every tag in order, and the restart and the restore both keep the last one | A segment refused for one entry's tag; the tag corrected without re-analysis; a new event revision; the correction replayed without its tag |

````

Now:

````text
| Q4-5 TAGS | D4 §9.2, §12.3, §14.1 (A8, A11) | Beside a readable record, commit one with the `embargo` tag and then index both; search from a reader without the tag, and compare with a world without the tagged record. Capture the span "配置缓存" with its language detected as `en` by a fixture detector, and correct it to `zh-Hans`; search a Chinese dictionary word of it with the language filter on each tag, before and after; correct it again to `und`, and back; run detection again; read history. **Stale producers:** pause (i) an E1 and an E2 build, (ii) a merge, (iii) a rebuild, each after it read the span; correct the tag; resume it; query before and after the new analysis, with pruning on. **Deferred detection:** capture a span under containment, pause its fallback build, complete the review so that detection changes the tag, and resume the build; query in the same way. Then restart; restore an archive cut before the first correction, with the log | Answers, coverage and absence are the same in both worlds, and no model-based job received the tagged text. The span is found under the filter of its current tag and not under the other, and the dictionary word matches only under `zh-Hans`'s analysis. Its bytes, revision and citations are unchanged, and no posting of an older generation is served: until the new analysis is published the span is found through the delta or reported unevaluated, and no pruned segment hides it. Detection does not replace the tag, history shows every tag in order, and the restart and the restore both keep the last one | A segment refused for one entry's tag; the tag corrected without re-analysis; a new event revision; the correction replayed without its tag; stale output stamped with the current generation; a merge that loses the generation; detection that keeps the fallback's generation |

````

### 1.74.10 Q4-6 mutant (F-D205-R2-04)

Was:

````text
| Q4-6 SMALL-RULES | D4 §9.2, §12.1, §12.6, §16, §18 (B7, B8, B13, B16, A10) | Offer a label and then abandon the offer; search a text. After each, scan every table, file, log and cache for the text and for its vector. Ask for a new key equal to one the caller cannot read. Between a preview and its confirmation, add a note the requester cannot read that cites the target. At quota, retract one record, redact another, and correct a third with a replacement; correct the third again after the quota is raised. Ask for `upms rebuild` with the queue saturated | No vector is retained. The query text is in its encrypted plan and nowhere else, and the abandoned label is at most in the encrypted record of its offer. The duplicate is refused and discloses nothing else. The confirmation succeeds. The retraction and the redaction proceed. The correction is refused `quota_exceeded` with the old text still served and nothing logged, and it succeeds after the quota is raised. `processing_deferred`, and nothing starts | The label retained; a hidden dependent refusing the confirmation; the old text withheld by a refused correction; a correction exempt from the quota |

````

Now:

````text
| Q4-6 SMALL-RULES | D4 §9.2, §12.1, §12.6, §16, §18 (B7, B8, B13, B16, A10) | Offer a label and then abandon the offer; search a text. After each, scan every table, file, log and cache for the text and for its vector. Ask for a new key equal to one the caller cannot read. Between a preview and its confirmation, add a note the requester cannot read that cites the target. At quota, retract one record, redact another, and correct a third with a replacement; correct the third again after the quota is raised. Ask for `upms rebuild` with the queue saturated | No vector is retained. The query text is in its encrypted plan and nowhere else, and the abandoned label is at most in the encrypted record of its offer. The duplicate is refused and discloses nothing else. The confirmation succeeds. The retraction and the redaction proceed. The correction is refused `quota_exceeded` with the old text still served and nothing logged, and it succeeds after the quota is raised. `processing_deferred`, and nothing starts | The label's vector retained, or its text outside its offer's record; a hidden dependent refusing the confirmation; the old text withheld by a refused correction; a correction exempt from the quota |

````

### 1.74.11 CH-1 (F-D205-R2-01)

Was:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1 to 4, 6; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions under versions 1 and 2 with the production chunker, twice, and with the reference chunker (§2.2); then change **each** constituent of the embedding version in turn (model hash, tokenizer hash, numeric form, prefix rule, header rule, chunker parameters, rendering vectors) and run a plan before A is rebuilt | Under version 2: every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision boundary, a heading line or a fenced code block; `# A` … `## B` gives two chunks with heading paths `A` and `A > B`; a region that fits 256 tokens is one chunk; no unit inside one region that fits is split; no chunk exceeds 256 tokens of the version's tokenizer. Under version 1, and for a too-long sentence under version 2: the windows of D4 §9.7 item 3's rule, byte for byte, over fixtures whose boundary token falls inside a character (`㌕` repeated) and whose window counts more than 256 tokens alone. F-STRUCT's expected byte ranges include a two-line underlined heading, a fence inside a list item, white space before the first heading and after a fence, nested list items and a one-column table. Repeated runs and the reference agree byte for byte. After each constituent change the plan uses no segment of the old version and scans or reports the rest as §9.3 states | Fixed windows under version 2; a chunk crossing a heading; a trailing run left out of every chunk; an embedding version that omits the header rule, or any other constituent |

````

Now:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1 to 4, 6; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions under versions 1 and 2 with the production chunker, twice, and with the reference chunker (§2.2); then change **each** constituent of the embedding version in turn (model hash, tokenizer hash, numeric form, prefix rule, header rule, chunker parameters, rendering vectors) and run a plan before A is rebuilt | Under version 2: every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision boundary, a heading line or a fenced code block; `# A` … `## B` gives two chunks with heading paths `A` and `A > B`; a region that fits 256 tokens is one chunk; no unit inside one region that fits is split; no chunk exceeds 256 tokens of the version's tokenizer. Under version 1, and for a too-long sentence under version 2: the windows of D4 §9.7 item 3's rule, byte for byte, over fixtures whose boundary token falls inside a character (300 `㌕`, whose first three windows are the characters [0, 85), [74, 159) and [148, 233)) and whose window counts more than 256 tokens alone. F-STRUCT's expected byte ranges include a two-line underlined heading, a fence inside a list item, white space before the first heading and after a fence, nested list items and a one-column table. Repeated runs and the reference agree byte for byte. After each constituent change the plan uses no segment of the old version and scans or reports the rest as §9.3 states | Fixed windows under version 2; a chunk crossing a heading; a trailing run left out of every chunk; an embedding version that omits the header rule, or any other constituent |

````

### 1.74.12 C-9.2-13

Was:

````text
| C-9.2-13 | Request text and offered labels are embedded without a manifest for that request only, and not retained | Q4-6 | covered | added for D4 0.70 (D-205) |

````

Now:

````text
| C-9.2-13 | Request text and offered labels are embedded without a manifest for that request only, and their vectors are not retained | Q4-6 | covered | added for D4 0.70 (D-205) |

````

### 1.74.13 C-16-23

Was:

````text
| C-16-23 | At quota, barriers proceed and a correction's replacement text is refused | Q4-6 | covered | added for D4 0.70 (D-205) |

````

Now:

````text
| C-16-23 | At quota, operations that add no text proceed, and a correction with a replacement is refused whole | Q4-6 | covered | added for D4 0.70 (D-205) |

````
