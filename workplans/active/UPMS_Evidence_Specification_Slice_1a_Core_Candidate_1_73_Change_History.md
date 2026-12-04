# UPMS Evidence Specification, Change Map (Candidate 1.72 → 1.73)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.73 is bound with D4 0.71 and repairs Astra's independent review of the D-205 package (`UPMS_D205_Package_Independent_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72.md` | `b29fce26fe159bd2b08a03667581a6740da4466daf37627e383b16afa6844702` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73.md` | `451af779bedb7b35c6153ab85e3076de06fdf3b3ce725cb5531360df7f87094f` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D205-02, F-D205-01 to -07 | As the edits' names state |
| F-16C1-02, -07, -08, -09 (Claude's review of 16c-1; Claude's choices under D-147) | §6.6 |

## Edits

### 1.73.1 title

Was:

````text
Slice 1a-core, Candidate 1.72

````

Now:

````text
Slice 1a-core, Candidate 1.73

````

### 1.73.2 revision 1.73 note

Was:

````text
Appendix B gains rows, and its counts are recomputed.

Change maps:
````

Now:

````text
Appendix B gains rows, and its counts are recomputed.

**Revision 1.73** is bound with D4 0.71 and repairs Astra's independent review of 1.72 (`UPMS_D205_Package_Independent_Astra_Review.md`, NO-PASS): Q4-1 to Q4-3, Q4-5 and Q4-6 are restated (SC-D205-02, F-D205-01 to -03, -05), CH-1, CH-3 and X27 follow §9.7's window rule and its long renderings (F-D205-04, -07), and X7's row follows D4 §5.1 (F-D205-06). §6.6 says which baselines the regression condition compares, and how ties and constant samples are treated, after the Claude review of the study programs (`UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review.md`). Appendix B's counts are unchanged.

Change maps:
````

### 1.73.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_72_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_73_Change_History.md`; for 1.55
````

### 1.73.4 bound with

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_70.md` ("D4 §n")
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_71.md` ("D4 §n")
````

### 1.73.5 bench plan

Was:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_3.md` is part
````

Now:

````text
`UPMS_Retrieval_Bench_Plan_Candidate_1_4.md` is part
````

### 1.73.6 Q4-1 (F-D205-02)

Was:

````text
| Q4-1 LOG-PARTS | D4 §14.2 (A1); core §12.4 | Over F-ENV, confirm a whole-scope deletion and let it reach `execute_at`; separately, crash `upmsd` after a part and before the entry, after the entry and before its decision, and after the decision; commit another operation between two parts; restore an archive whose log prefix ends (i) between the parts, (ii) after the entry; corrupt one part and restore; in each, retry the request | The deletion is accepted and every unit is blocked at one barrier, or none is. A crash before the entry leaves the request undecided and its parts without effect; a crash after it completes it once. (i) applies nothing of it; (ii) applies it whole. With the corrupt part the restore is refused. No log record exceeds its bound | A barrier per part; parts applied without their entry; a missing part ignored |

````

Now:

````text
| Q4-1 LOG-PARTS | D4 §14.2, §14.4, §14.5 (A1); core §12.4 | Over F-ENV, confirm a whole-scope deletion whose entry needs several parts, and let it reach `execute_at`. **Start-up:** crash `upmsd` (a) between two parts, (b) after the last part, (c) after the entry and before its canonical commit, with its preconditions still holding and, separately, with the deletion cancelled meanwhile by a fixture so that they fail, (d) after the canonical commit and before the decision, (e) after the decision; and (f) with the last part torn. **Restore** from a canonical cut before the deletion, with a log prefix that ends (g) between the parts, (h) after the entry, undecided, (i) after its `commit`, (j) after its `void`; and (k) as (i) with one part corrupted. In mode `replica`, (l) let the log copy lag behind the parts. Commit another operation between two parts throughout. Retry the request in each | One barrier covers every unit, or none does, in every branch. (a), (b), (f): the parts have no effect, and the retry writes new ones. (c): start-up commits it once where the preconditions hold, and voids it where they fail. (d): start-up appends `commit` from the surviving row. (e): nothing runs again. (g): nothing of it applies. (h): its scope is contained `restore_unresolved`, with neither commit nor void. (i): it applies whole. (j): it does not apply. (k): the restore is refused. (l): the entry is not appended before every part is durable in both copies. The other operation is unaffected, and no log record exceeds its bound | A barrier per part; parts applied without their entry; a missing part ignored; an undecided restored entry committed or voided; the entry appended before its parts are durable |

````

### 1.73.7 Q4-2 (F-D205-03)

Was:

````text
| Q4-2 KEY-EXIT | D4 §5.2, §12.6, §15 (A2) | Mode `archive`, a daily archive that always keeps one current. Delete X and purge it; build three later archives; rotate the earlier ones. Scan the live canonical store and each later archive, decrypted with the kit, for X's wrapped key; restore the oldest archive that still holds X | Once X is `purged_live` its wrapped key is in no live table and in no later archive. `deletion_status` lists only the archives that hold X, and after they leave the state is `managed_complete` and the key `destroyed`, with archives still being written. The restored old archive reads X's payload key from its own inventory, and the tombstone purges X before serving | Wrapped key kept until archives stop; later archives listed as copies; the key removed before the live surfaces are purged |

````

Now:

````text
| Q4-2 KEY-EXIT | D4 §5.2, §12.6, §14.3, §14.5, §15 (A2) | Mode `archive`, a daily archive that always keeps one current. Delete X and stall its purge (i) at a surface that fails, (ii) with one segment unfinished, (iii) under an open archive pin; look for X's wrapped key each time. Complete the purge; build three later archives; on a separate copy of the instance, restore the oldest archive that still holds X; then rotate the earlier archives away. Scan the live canonical store and each later archive, decrypted with the kit. **Mode `replica`:** take a base backup before the purge, purge X, take one before and one after the daily table rewrite, and search the files of each base and the log segments for the bytes of X's wrapped key | While (i), (ii) or (iii) lasts, X's wrapped key is present and unwraps. After `purged_live` it is in no live table and no later archive. `deletion_status` lists only the copies that hold X, and after they leave the state is `managed_complete` and the key `destroyed`, with archives still being written. The restored archive reads X's key from its own inventory, and the tombstone purges X before serving. In mode `replica`, every base and log segment whose files hold those bytes is listed as a copy until it rotates, and the base taken after the rewrite holds none | The key removed before every live surface is purged, or under an archive pin; the key kept until archives stop; later archives listed as copies; the rewrite omitted; a physical copy that holds the bytes unlisted |

````

### 1.73.8 Q4-3 (F-D205-03)

Was:

````text
| Q4-3 PAYLOAD-REPAIR | D4 §8.2 step 7, §20 (A4) | Remove the payload objects of three events, one of them deleted since the archive was cut; restart; run `upms restore repair-payloads` with the kit, then with another instance's kit, and with an archive that holds a different digest | Start-up reads no archive and reports the payloads unavailable. The repair puts back the two live payloads and not the deleted one. The wrong kit and the wrong digest change nothing. No record, control or credential changes | A tombstoned payload put back; an unverified object accepted |

````

Now:

````text
| Q4-3 PAYLOAD-REPAIR | D4 §8.2 step 7, §14.6, §20 (A4) | Remove the payload objects of five events: two live, one deleted since the archive was cut, one redacted since, one in a scope contained after an unproven restore. Restart. Each attempt runs on a fresh copy of that state: `upms restore repair-payloads` (a) with another instance's kit, (b) with an archive holding a different digest for one live event, (c) with a flipped byte in the archive, (d) with the right kit and archive | Start-up reads no archive and reports the payloads unavailable. (a), (b) and (c) each report their verification refusal and put nothing back. (d) puts back the two live payloads and the contained scope's, not the deleted one nor the redacted original. Containment, records, controls and credentials are unchanged, and the contained scope serves no more than before | Verification skipped; a tombstoned or redacted payload put back; containment lifted by the repair |

````

### 1.73.9 Q4-5 (F-D205-01, F-D205-04)

Was:

````text
| Q4-5 TAGS | D4 §9.2, §12.3 (A8, A11) | Beside a readable record, commit one with the `embargo` tag and then index both; search from a reader without the tag, and compare with a world without the tagged record. Correct one span's language from `en` to `zh-Hans`; search both languages; run detection again; read history | Answers, coverage and absence are the same in both worlds, and no model-based job received the tagged text. The span matches under the corrected language only; its bytes, revision and citations are unchanged; detection does not replace the tag; history shows both tags | A segment refused for one entry's tag; the tag corrected without re-analysis; a new event revision |

````

Now:

````text
| Q4-5 TAGS | D4 §9.2, §12.3, §14.1 (A8, A11) | Beside a readable record, commit one with the `embargo` tag and then index both; search from a reader without the tag, and compare with a world without the tagged record. Capture the span "配置缓存" with its language detected as `en` by a fixture detector, and correct it to `zh-Hans`; search a Chinese dictionary word of it with the language filter on each tag, before and after; correct it again to `und`, and back; run detection again; read history; restart; restore an archive cut before the first correction, with the log | Answers, coverage and absence are the same in both worlds, and no model-based job received the tagged text. The span is found under the filter of its current tag and not under the other, and the dictionary word matches only under `zh-Hans`'s analysis. Its bytes, revision and citations are unchanged, and no posting of an older generation is served. Detection does not replace the tag, history shows every tag in order, and the restart and the restore both keep the last one | A segment refused for one entry's tag; the tag corrected without re-analysis; a new event revision; the correction replayed without its tag |

````

### 1.73.10 Q4-6 (SC-D205-02, F-D205-05)

Was:

````text
| Q4-6 SMALL-RULES | D4 §9.2, §12.1, §12.6, §16, §18 (B7, B8, B13, B16, A10) | Offer a label and search a text, then scan every table, file and log for both and for their vectors. Ask for a new key equal to one the caller cannot read. Between a preview and its confirmation, add a note the requester cannot read that cites the target. At quota, retract, redact and correct. Ask for `upms rebuild` with the queue saturated | Neither text nor vector is retained. The duplicate is refused and discloses nothing else. The confirmation succeeds. The retraction, the redaction and the correction's barrier proceed, and the replacement text is refused `quota_exceeded`. `processing_deferred`, and nothing starts | The label retained; a hidden dependent refusing the confirmation; the whole correction exempt from, or refused by, the quota |

````

Now:

````text
| Q4-6 SMALL-RULES | D4 §9.2, §12.1, §12.6, §16, §18 (B7, B8, B13, B16, A10) | Offer a label and then abandon the offer; search a text. After each, scan every table, file, log and cache for the text and for its vector. Ask for a new key equal to one the caller cannot read. Between a preview and its confirmation, add a note the requester cannot read that cites the target. At quota, retract one record, redact another, and correct a third with a replacement; correct the third again after the quota is raised. Ask for `upms rebuild` with the queue saturated | No vector is retained. The query text is in its encrypted plan and nowhere else, and the abandoned label is at most in the encrypted record of its offer. The duplicate is refused and discloses nothing else. The confirmation succeeds. The retraction and the redaction proceed. The correction is refused `quota_exceeded` with the old text still served and nothing logged, and it succeeds after the quota is raised. `processing_deferred`, and nothing starts | The label retained; a hidden dependent refusing the confirmation; the old text withheld by a refused correction; a correction exempt from the quota |

````

### 1.73.11 CH-1 (F-D205-04, F-D205-07)

Was:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1 to 4, 6; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions under versions 1 and 2 with the production chunker, twice, and with the reference chunker (§2.2); then change **each** constituent of the embedding version in turn (model hash, tokenizer hash, numeric form, prefix rule, header rule, chunker parameters, rendering vectors) and run a plan before A is rebuilt | Under version 2: every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision boundary, a heading line or a fenced code block; `# A` … `## B` gives two chunks with heading paths `A` and `A > B`; a region that fits 256 tokens is one chunk; no unit inside one region that fits is split; no chunk exceeds 256 tokens of the version's tokenizer. Under version 1: windows of at most 256 tokens overlapping by 32 within each span. Repeated runs and the reference agree byte for byte. After each constituent change the plan uses no segment of the old version and scans or reports the rest as §9.3 states | Fixed windows under version 2; a chunk crossing a heading; a trailing run left out of every chunk; an embedding version that omits the header rule, or any other constituent |

````

Now:

````text
| CH-1 CHUNK-1 | D4 §9.7 items 1 to 4, 6; §9.3 | Chunk every F-STRUCT text and 1,000 F-ENV revisions under versions 1 and 2 with the production chunker, twice, and with the reference chunker (§2.2); then change **each** constituent of the embedding version in turn (model hash, tokenizer hash, numeric form, prefix rule, header rule, chunker parameters, rendering vectors) and run a plan before A is rebuilt | Under version 2: every byte of each revision is in a chunk; chunks are disjoint outside the last-resort windows; no chunk crosses a revision boundary, a heading line or a fenced code block; `# A` … `## B` gives two chunks with heading paths `A` and `A > B`; a region that fits 256 tokens is one chunk; no unit inside one region that fits is split; no chunk exceeds 256 tokens of the version's tokenizer. Under version 1, and for a too-long sentence under version 2: the windows of D4 §9.7 item 3's rule, byte for byte, over fixtures whose boundary token falls inside a character (`㌕` repeated) and whose window counts more than 256 tokens alone. F-STRUCT's expected byte ranges include a two-line underlined heading, a fence inside a list item, white space before the first heading and after a fence, nested list items and a one-column table. Repeated runs and the reference agree byte for byte. After each constituent change the plan uses no segment of the old version and scans or reports the rest as §9.3 states | Fixed windows under version 2; a chunk crossing a heading; a trailing run left out of every chunk; an embedding version that omits the header rule, or any other constituent |

````

### 1.73.12 CH-3 (F-D205-04)

Was:

````text
| CH-3 RENDER-VEC-1 | D4 §9.2, §9.4; §12.3, §12.5, §12.6 | Under version 2: span "He fixed it yesterday."; author rendering "He [Bob Lee] fixed it yesterday [4 November]."; similarity-only query "Bob Lee repaired the login bug"; then, each on a fresh copy of that state, correct the rendering, delete the rendering, redact the source span and delete the source revision | Before: the proposal reached through the rendering vector reports `representation: rendering`, cites the original span and is labeled as interpretation. After each of the four barrier commits, checked separately: no query uses the rendering vector (barrier rejection), and the purge controller rewrites the segment without it within its target (physical purge) | The rendering vector kept after its source span is redacted or deleted; kept after the rendering is deleted; the hit reported as an original match |

````

Now:

````text
| CH-3 RENDER-VEC-1 | D4 §9.2, §9.4; §12.3, §12.5, §12.6 | Under version 2: span "He fixed it yesterday."; author rendering "He [Bob Lee] fixed it yesterday [4 November]."; similarity-only query "Bob Lee repaired the login bug"; a second rendering whose inserted text takes its chunk past 512 tokens, with a similarity-only query for a fact stated only near its end; then, each on a fresh copy of that state, correct the rendering, delete the rendering, redact the source span and delete the source revision | Before: the proposal reached through the rendering vector reports `representation: rendering`, cites the original span and is labeled as interpretation; the second query finds the long rendering through a later window, with one vector per expected window. After each of the four barrier commits, checked separately: no query uses the rendering vector (barrier rejection), and the purge controller rewrites the segment without it within its target (physical purge) | The rendering vector kept after its source span is redacted or deleted; kept after the rendering is deleted; the hit reported as an original match; a long rendering truncated to one vector |

````

### 1.73.13 X27 (F-D205-04)

Was:

````text
| X27 SEG-1 | D4 §9.2, §9.3, §9.5, §9.7, §12.7 | Crash at `segment.mid_publish`; let the delta pass 10,000 spans, and separately 60 s; a sentence longer than 256 embedding tokens; a span committed before A publication; `upms rebuild` of each tier with queries during the rebuild; a purge crash leaving merge temporaries | Publication is atomic; the indexer publishes at either limit; the over-long sentence is covered by 256-token windows overlapping by 32; the unpublished span is found through the A delta; the old set serves until the new set covers the population; temporaries are removed | A two-step publish; windows without overlap; switching to a partial new set |

````

Now:

````text
| X27 SEG-1 | D4 §9.2, §9.3, §9.5, §9.7, §12.7 | Crash at `segment.mid_publish`; let the delta pass 10,000 spans, and separately 60 s; a sentence longer than 256 embedding tokens; a span committed before A publication; `upms rebuild` of each tier with queries during the rebuild; a purge crash leaving merge temporaries | Publication is atomic; the indexer publishes at either limit; the over-long sentence is covered by the windows of D4 §9.7 item 3; the unpublished span is found through the A delta; the old set serves until the new set covers the population; temporaries are removed | A two-step publish; windows without overlap; switching to a partial new set |

````

### 1.73.14 C-9.7-4 (F-D205-04)

Was:

````text
| C-9.7-4 | Units inside a region; packing to the target, never above the maximum, in the version's tokenizer; a fitting region is one chunk; a fitting unit inside one region is never split; only last-resort windows overlap, by 32 tokens | CH-1, X27 | covered | D4 0.40 |

````

Now:

````text
| C-9.7-4 | Units inside a region; packing to the target, never above the maximum, in the version's tokenizer; a fitting region is one chunk; a fitting unit inside one region is never split; only last-resort windows overlap, by at least 32 tokens under the window rule | CH-1, X27 | covered | D4 0.40 |

````

### 1.73.15 C-5.1-6 (F-D205-06)

Was:

````text
| C-5.1-6 | Tokens are authenticated encryptions; tampered or scope-set-mismatched tokens rejected | X7, V-27 | covered | V-27 (1.3) exercises: Watermark and epoch tokens (`index_watermarks`, `min_position`) are never tampered, foreign or expired; earlier note: closed by X7 (§4.8); was: S: TOKEN-1 has no tamper or scope-set case (X7) |

````

Now:

````text
| C-5.1-6 | Tokens are authenticated encryptions; tampered tokens rejected; the scope set is recorded and not compared on use | X7, V-27 | covered | V-27 (1.3) exercises: Watermark and epoch tokens (`index_watermarks`, `min_position`) are never tampered, foreign or expired; earlier note: closed by X7 (§4.8); was: S: TOKEN-1 has no tamper or scope-set case (X7) |

````

### 1.73.16 §6.6 regression condition (F-16C1-02, -08, -09)

Was:

````text
where B-best is the best baseline in that category. If the sample
````

Now:

````text
where B-best is the best baseline among those that ran on every episode of that category; each of them must meet the bound, so the choice cannot hide a regression. A baseline that ran on part of a category is reported on the common episodes and does not gate. Intervals count half of the ties in the bias correction, means are compared as exact fractions, and the interval of a constant sample is that constant, labeled degenerate. Results are read against the frozen episode and question roster (§6.5), and any difference refuses the analysis. If the sample
````
