# D4 0.86 and evidence 1.90 · Amendment 2, draft 1: search, tokens and small corrections

27 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED: not ratified, not reviewed.** An author cannot accept its own text.

The conformity reports CA to CE and the pieces after them found places where D4 0.86 says too little, or something that the program does otherwise with good reason. Each point can be decided alone. No point needs a change of D1, D2 or D3. Point 3 (b) would need one.

| File changed by reading, not edited | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_86.md` | `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb` | §9.1 item 4 (point 1); §9.1 item 1, §10.4 (3); §8.2 step 2 (4, 5b); §12.5 (4); §8.3 (5a); §10.1 (5c); §12.4 (6a); §9.5 (6b) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_90.md` | `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d` | §4.10: new rows W-94 to W-98, and W-56 (point 2); X31(h) (5b); SUPP-1 (6a); X27 (6b); new rows of Appendix B |

Each old text stands exactly once in its file (checked by script). New W rows go below W-93. New rows of Appendix B go after the last row of their section.

**Overlap with Amendment 1** (with the owner now): one row, W-56. Its point 5 replaces "Run with Amendment 12 vote 2 declined and with it adopted." Point 2 here changes two other sentences of that row. Either order works. Points 4 and 5b change different words of one sentence in D4 §8.2, and either can stand alone.

## 1. Exact references beside letters of other scripts (F-LEAD-E2-01)

**What is wrong.** D4 §9.1 item 4 names the forms of references and no condition on what stands beside them. The program finds `ABC-123` in "see ABC-123 now" and nothing in "请看ABC-123的说明". The same holds for `#42`, a date, a quantity and a URL. From "在src/a.py中" it records only the whole run `在src/a.py中`. A search for such a reference can so state absence although the note has it.

**Place.** D4 §9.1, item 4, beginning.

Old:
> 4. **Rule-based E2 extraction, version 2** (the rules of version 1; the number changed once, so that E2 is rebuilt with analyzer version 2, D-221; from now on it changes only with the extraction's own rules):

New:
> 4. **Rule-based E2 extraction, version 3** (version 2 had the rules of version 1 under a new number, D-221; version 3 adds the two readings below; the number changes only with the extraction's own rules, and items 1 to 3 stay at analyzer version 2):

**Place.** The same item, end.

Old:
> each with its span and extractor version.

New:
> each with its span and extractor version. **Two readings.** Han, kana, Thai, Lao, Khmer and Myanmar text has no spaces between words, and Hangul attaches particles to the word before. So read each text twice: as written, and with every character of these scripts and every ideographic or full-width punctuation mark taken as a line break. Record what either reading finds, once, with its bytes in the original text. Read a request's text the same way (§10.2 item 3). A `path:` or `url:` atom whose value holds such a character can still be missed, since its beginning or end cannot be told from the words around it. If it has no confirmed match in a span, treat it as unknown for that span, as below for parts of Chinese words, but without their hint.

**Why.** The second reading finds every reference that spaces in place of the foreign letters would show, and it leaves text without such characters as it is. A line break and not a space: with a space "5请ms" would become the quantity "5 ms". Latin, Greek and Cyrillic neighbours hide a reference as before, so `sha-256abc`, `x_ABC-123` and `5 mΩx` give none. D2 §4 item 4 says that structural atoms "say nothing about what an extractor missed"; the last two sentences say it where it is known.

**Witness.** New row:
> | W-94 | §§9.1, 9.3, 10.2, 10.4; D1 F-46 | References beside scripts without spaces | **Hits.** One note each, in the delta and from the built tiers: "请看ABC-123的说明", "ABC-123を", "ABC-123을", "修复#42已完成", "见https://a.b/c的说明", "见https://a.b/c。", "在src/a.py中", "把src/a.py改成src/b.py" (both paths) and, as one span, "请看 docs/说明.md 的内容". Ask for each reference by `issue:`, `url:` or `path:`, by `NOT` of it, and by plain query text that holds it between Chinese characters. **Open.** "请看docs/说明.md的内容" with `path:docs/说明.md` and its negation. **Record.** Read the extraction of "截止2026-12-27前" and "共5 ms", which no atom can ask for. **None.** `sha-256abc`, `x_ABC-123`, `5 mΩx`, `5请ms`. **Version.** Open a store whose E2 has version 2 and search before, during and after its rebuild. Write the reference matcher from §9.1, apart from the program's expression. → Each reference hits at its original bytes; its negation does not return a note of one span that holds it. The open atom is `atom_not_representable`, with no absence, no hit by negation, an incomplete total and no hint on Chinese fragments. The date and the quantity are recorded; the four last texts give no reference. Until E2 of version 3 is published, its spans are reported as not evaluated and no structural absence is stated; the parts of E1 and A keep their identities. Mutants: The second reading dropped, for each kind; a space in place of the line break; the version left at 2; absence stated for the open atom |

Appendix B, §9.1: `| C-9.1-14 | References beside characters of scripts without spaces; paths and URLs that hold such characters | W-94 | open | |` and `| C-9.1-15 | A new extraction version rebuilds E2 alone and answers truly meanwhile | W-94 | open | |`

**Cost.** One rebuild of E2 in every scope; no rebuild of E1, A or stored text. Until it is done, structural searches say "not evaluated". A text with such characters is read twice. Some extra references are recorded: `a/b` from "a/b/说明.md", `https://a.b/` from "https://a.b/数据". A search for a path or URL that itself holds Chinese states no absence without a hit. The times were not measured.

**Open until the report of P85 is there** (it had no report when this was written):
- whether P85 chose this rule or another one for paths and URLs; its list of scripts; and whether its witness differs. If so, the next draft decides between the two;
- what the served search says today for each kind, in the delta and from the tiers;
- whether the splitter cuts such notes into several spans, and what "unknown" then costs in mixed notes;
- other patterns in the program with the same mistake.

**Found on the way, for D3, not decided here.** Annex 6.32 R7.5: "both versions serve until the new one covers the population it claims". D4 §9.3 and annex R6 item 4 let a plan use only parts of its own version, and the program reports the rest as not evaluated. That is honest, but known hits are missing during the rebuild. The rebuild for D-221 took the same way.

**Recommendation: yes, after P85's report and an outside review.**

## 2. A Chinese fragment with an underscore at its end (F-CE-04)

**No change of D4.** §9.1 already calls a run of two or more Han characters certain "ignoring punctuation and spaces at its ends", and the underscore is punctuation. The program did not ignore it. The merged tree has the repair and a test. W-56 has no such case, and the reference had the same fault, so the row must name both ways to miss: the underscore glued to its neighbour, and other word borders.

**Place.** Evidence §4.10, W-56, trajectory.

Old:
> Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range.

New:
> Check the original byte ranges of both positive hits, excluding the trailing full stop from the Han range. **Underscore.** On notes corrected to `zh-Hans`, and on copies tagged `zh`/`Hani`, first in the delta and then from the built tiers, require a hit for `_用户` in "请检查 id_用户 的值", for `变量_` in "请检查 变量__名 的值" and for `_数据` in "变量_数据库 已改名". Repeat the first with a full-width underscore in the note and, separately, in the query. Require an exact total, and in a note of one span that the negated fragment does not return it. In "用户名称 2026 已经改名" require `_用户` to hit and `_回滚` and `2026_` to be absent. Take the reference's rule from §9.1, not from the program.

**Place.** The same row, last mutant.

Old:
> the rule for one of the two tags only |

New:
> the rule for one of the two tags only; the outer underscore looked up as written; the outer underscore dropped from an atom without Han |

**Effect to know.** `_用户` also hits a note that has only "用户", as "部署。" hits "部署" in this row today.

**Cost.** Tests only. Nothing stored changes. **Recommendation: yes.**

## 3. Characters that only look the same (question under F-CE-04)

**Today.** A note holds "数据库" with an invisible character inside (a variation selector or zero-width space, as in text copied from web pages and PDF files), or "⽤户" with the radical U+2F64. A search for "数据" or "用户" can state absence with an exact total. §9.1 item 1 folds only NFC, case and width, and the program does just that.

**Choice (a), recommended: a stated limit.**

**Place.** D4 §9.1, item 1.

Old:
> half-width to full-width for katakana).

New:
> half-width to full-width for katakana). Nothing else is folded: an invisible character inside a word, or a radical or letter of another script in place of the usual character, can make a different text that looks the same.

**Place.** D4 §10.4.

Old:
> Similarity and hub routes never support absence (RT2).

New:
> Similarity and hub routes never support absence (RT2). Beside the statement, in data and text, the answer adds: "Characters that only look alike count as different."

**Witness.** New row:
> | W-95 | §§9.1, 10.4; D1 F-46 | Characters that only look the same | Three notes in separate scopes, tagged `zh`: "数据库" with U+FE00 after the first character, "数据库" with U+200B there, and "⽤户" with U+2F64. Ask for "数据", "数据" and "用户" in the delta and from the built tiers. Controls: the same notes in ordinary characters, and a mixed fragment that §9.1 leaves unknown. → Each of the three answers states absence and has the exact added sentence of §10.4 in data and text. The hits of the first control and the open answer of the second do not have it. Mutants: The sentence missing in data or in text; the sentence on an answer without absence |

Appendix B, §10.4: `| C-10.4-5 | The absence statement comes with the limit on characters that look alike | W-95 | open | |`

**Why (a).** The absence statement is true for the plan "at these versions" (D1 F-45). But D1 F-46.1 asks that "every material limitation along any dimension is stated", and F-49 that none is left out that could change the reader's use. A line in a manual does not reach the agent that reads the answer. One short sentence, only where absence is stated, does.

**Limit of (a).** `NOT 数据` still returns such a note as a hit without the sentence. The note's text is then in front of the reader.

**Choice (b): fold them in the analyzer.** The note would be found. It needs a decision of D3 first: core §5.9 names the normalization of the indexes as "NFC, locale-aware case folding and width folding". Then come analyzer version 3 and a rebuild of the tiers built with it in every scope. The folding also needs its own table: of the 115 characters of the block CJK Radicals Supplement, Unicode's compatibility mapping covers 2. Removing joiners changes words in some other scripts. Letters of other scripts that look Latin would stay different, so a limit would remain. No number shows how often such text occurs here.

**Cost.** (a) one sentence in each answer that states absence, a small change of the program, no rebuild. (b) as said. **Recommendation: (a).** Reopen (b) if real notes show the case.

## 4. Tokens beside other scripts, and after a redaction (F-RP83-08, F-RP83-01)

**What happened.** The program took a Chinese letter or an underscore beside a token for a part of the same word, so it would store "密钥是AKIA…". It is repaired in the merged tree; an outside review is still due. D4 says nothing on neighbours, so the fault broke no sentence that a test could cite.

**Place.** D4 §8.2, step 2, end.

Old:
> is shown by `upms explain-capture` (core §9.2: "not a claim that all sensitive content is recognizable").

New:
> is shown by `upms explain-capture` (core §9.2: "not a claim that all sensitive content is recognizable"). An ASCII letter or digit directly before a token hides it, and so does one directly after a token of fixed length. Nothing else beside it does: no letter of another script, no underscore and no mark. The check reads each text that a capture, a correction or a coordination record would store, declarations and labels included. For a rendering it reads each insertion by itself and the assembled text.

**Place.** D4 §12.5, first paragraph, end.

Old:
> removed bytes appear in no surviving store (D3, T04). No model is involved.

New:
> removed bytes appear in no surviving store (D3, T04). No model is involved. The never-store check (§8.2) is not run on the replacement: a redaction adds no text, and a refusal would keep the original. So a text with the form of a token is stored if it stood in the retained bytes before, or if it only arises where bytes were removed.

**Why.** An error of the check should fall on the side of refusal. So its rule is wider than the one of point 1, where a false reference is the harm: here a Cyrillic letter does not hide a token either. For the redaction, core §12.5 makes "retained-byte equality" an acceptance property.

**Witness.** New row:
> | W-96 | §§8.2, 12.5 | Tokens beside other text | For each category of `upms explain-capture` with a token format, put a synthetic token between Chinese, Japanese and Cyrillic letters, after `KEY_`, before `_old` and in brackets. Try it as the text of a note, as a declared term and mention, as a coordination label, as the replacement of a correction and as a rendering's insertion that stands directly after an ASCII letter. Controls: the token directly after an ASCII letter, and a token of fixed length directly before one. Then save a note whose halves of a token are parted by a word, and redact the word. → Each is refused with `never_store_match{category}`, and nothing is staged or stored. The controls are saved. The redaction succeeds, and its replacement has exactly the retained bytes. Mutants: A border that counts letters of every script; a border dropped; insertions read only in the assembled text; the redaction refused |

Appendix B: `| C-8.2-18 | What beside a token hides it, and which texts the check reads | W-96 | open | |` and `| C-12.5-11 | The replacement of a redaction is stored without the never-store check | W-96 | open | |`

**Limits.** A token written directly between ASCII letters is still stored. Notes saved before the repair are not searched for tokens. The text of a search is not covered: the plan keeps it encrypted, and no rule in force asks for a check there.

**Cost.** Words and tests; the program does this now. **Recommendation: yes.**

## 5. Three sentences that the program does not follow

### 5a. The mark on a deferred language (F-CA-05)

**Place.** D4 §8.3.

Old:
> new spans are tagged `und` with `language_processing: deferred` and analyzed

New:
> new spans are tagged `und` and recorded as deferred, the capture's result says `language_tags: deferred_contained`, and the spans are analyzed

**Why.** The state exists. The words `language_processing: deferred` appear in no answer, no core text and no test, so nobody can check them.

**Witness.** New row:
> | W-97 | §§8.3, 14.6 | Deferred language, visible | Save a note in a contained scope, read the capture's result and the owner's `upms status`; approve the identifier in the review, let detection run and read the status again. → The result says `language_tags: deferred_contained`; the status counts the note's spans as waiting for their language, and none after detection. Mutants: The result without the word; spans that wait and are not counted |

Appendix B, §8.3: `| C-8.3-7 | The deferral is stated in the capture's result and in the status | W-97 | open | |`

**Cost.** None in the program. **Recommendation: yes.**

### 5b. Where the token formats are listed (F-CA-06)

**Place.** D4 §8.2, step 2.

Old:
> credential-shaped tokens of the formats listed in configuration

New:
> credential-shaped tokens of the formats built into the program, whose categories `upms explain-capture` names

**Place.** Evidence §4.8, X31(h).

Old:
> (h) capture a token of each configured credential format

New:
> (h) capture a token of each credential format whose category `upms explain-capture` names

**Why.** A list in the configuration could be shortened or emptied by mistake, and a pattern that does not work would be found only when a token has been stored. In the program, each format has its test. The owner loses nothing that exists today: there never was such a setting. A new format needs a new version of the program.

**Cost.** None. **Recommendation: yes.**

### 5c. Other arguments beside a continuation (F-CB-08)

**Place.** D4 §10.1, first item.

Old:
> A continuation (`continuation_token`) and a re-issue (`plan_ref`) carry none (D-187).

New:
> A continuation (`continuation_token`) and a re-issue (`plan_ref`) carry none (D-187). A continuation serves the next page of its recorded plan. Of the other arguments only `min_position`, `request_id`, `task_ref`, `max_content` and `detail` have an effect on it. Every other one, an unknown one included, is ignored; `plan_ref`, `escalate` and `approval_ref` are refused with `plan_invalid`.

**Why.** D4 names no refusal and no permission. The program ignores them. An agent often repeats its query with the token; a refusal would cost a call and protect nothing, as the page names its plan.

**The other way.** Refuse them, as D4 does beside `plan_ref`. It would tell an agent that changed a filter that the change has no effect. It needs a change of the program and of several tests. If you prefer it, exact words come back.

**Witness.** New row:
> | W-98 | §10.1 | Arguments beside a continuation | Continue a search with its token alone; on a copy of the same state, with the token and another `query_text`, `filters`, `consequence_class`, `page_size` and an unknown argument; then with `plan_ref`, with `escalate` and with `approval_ref`. → The first two serve the same items of the same plan, at the plan's class and page size. The last three are refused with `plan_invalid`. Mutants: A page of the new query or filter; the class of the call used for the limits |

Appendix B, §10.1: `| C-10.1-14 | What a continuation takes, ignores and refuses | W-98 | open | |`

**Cost.** Words and one test. **Recommendation: yes.**

## 6. Two small sentences from pieces P81 and P84

Both pieces are built in their own trees and not merged; their reports are not finished. The words stand on their own.

### 6a. A suppression holds for the item (F-CC-02, P81 T-2)

**Place.** D4 §12.4, end.

Old:
> still return them with `status: suppressed` (core §6.6).

New:
> still return them with `status: suppressed` (core §6.6). A suppression holds for the item and not only for the revision that it names: it goes on through corrections and redactions until it is lifted.

**Why.** The operation takes a `target_revision`, so one can read that a new revision ends it. Then a note that was put away comes back when a secret is removed from it, and nobody lifted anything. Core §6.6 speaks of the item: "explicit authorized recall still returns the item with its status".

**Place.** Evidence §4.7, SUPP-1, trajectory.

Old:
> lift the suppression and repeat |

New:
> lift the suppression and repeat. Suppress a second event, correct it and query again, redact it and query again, then lift the suppression on its present revision |

**Place.** SUPP-1, oracle.

Old:
> after lifting, the proactive routes return it again |

New:
> after lifting, the proactive routes return it again. The second event stays suppressed after the correction and after the redaction, until it is lifted |

Appendix B, §12.4: `| C-12.4-6 | A suppression goes on through a correction and a redaction | SUPP-1 | open | |`

**Cost.** A change of the program, built in P81, without new stored data. **Recommendation: yes.**

### 6b. One lost text does not hold up a rebuild (F-CE-02, P84)

**Place.** D4 §9.5.

Old:
> the old segments serve until the new set covers the population.

New:
> the old segments serve until the new set covers the population. A span whose text failed to open at least twice, while another text of the scope could be read, does not hold back the switch, also when the index key is rotated (§9.6). It stays in the delta and is reported as not evaluated.

**Why.** An ordinary rebuild does this today; a rotation waits for ever. Then the old key never retires, parts are never merged, and the next rotation is refused. The old parts do not help with that text: a hit is confirmed on the text itself, which cannot be opened.

**Place.** Evidence §4.8, X27, mutant.

Old:
> switching to a partial new set |

New:
> switching to a new set that lacks a span for any reason but the one of §9.5; a rebuild or key rotation that waits for ever for one lost payload; the lost span not reported |

**Place.** X27, trajectory.

Old:
> a purge crash leaving merge temporaries |

New:
> a purge crash leaving merge temporaries; a rebuild and a rotation of the index key with one payload lost, with every payload shut for a time, and with the lost one put back |

**Place.** X27, oracle.

Old:
> temporaries are removed |

New:
> temporaries are removed; with one payload lost both switches complete and the span is reported as not evaluated; with every payload shut neither does, and both complete without a gap afterwards; the payload put back is found under the new key |

Appendix B, §9.5: `| C-9.5-3 | A lost text does not hold back a rebuild or a rotation and is reported | X27 | open | |`

**Cost.** Two lines of the program, built in P84. **Recommendation: yes.**

## Left out, with the reason

- **Discovery beside the fixed restore warning** (P81 T-1, a possible SERIOUS CHALLENGE). With a folder, `restore` validates several archives, and then the warning says: "It has checked no other backup." The words of D4 §14.4 were chosen by the owner, and the sentence may mislead. This needs its own D4 decision before F-CC-04 is accepted. It is the most important point of this list.
- **`min_position` for overview and context** (F-CA-04, P83). D4 §6.4 names no exception, and core §9.5 says "Queries may request a minimum commit position". To narrow it is a D3 question. The field for the reached position has no name in D4; the program uses `reached`.
- **Session gaps** (P82): one statement for all sessions, and "or you may not read" for a hidden turn. P82 is not merged or reviewed, and the second part touches D1 F-46.2.
- **Lists in the text of a deletion preview and status** (P82). §10.5 asks the text to cite every item; the lists would be long. Needs a choice.
- **Retraction of a closed coordination record** (P81 T-3), for D4 §12.1.
- **An owner's correction of Chinese text to `en`** (CE): there `用户_` is absent in `用户_id`. The rule on parts of Chinese words covers only spans under the Chinese analyzer. Not seen on the served path.
- **A registry entry or hub line that cannot be opened stops a rotation; empty commits at the disk reserve** (P84). No text covers them; the first was only read, not proven.
- **`deletion_not_ready`** (P80): no text names the reason. **README lines** (F-CE-03): program documentation. **F-CC-04, F-CC-05, F-CD-01, F-CD-02**: the program is to follow D4 as it stands.

## Limits

- By reading, except one small local run of the present extraction on the example texts of point 1, and of the second reading in the simplest form (line breaks put in, same patterns). It gave the results stated in point 1. It is no test of the product.
- The rows of evidence are proposals. None has run in this form. A yes accepts no code and closes no evidence row.
- **Sources**, SHA-256:

| Report | SHA-256 |
| --- | --- |
| `UPMS_Increment_16c_D4_0_86_Conformity_CA_Claude_2026-12-27.md` | `84deb0b1da0d95add60483c6f6e46150f5cec6842f0c52c52d5c98934b508553` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CB_Claude_2026-12-27.md` | `f61e5021df33552dcce6056d5a2ba234c7955f2723e1fbb7359313aebb8fbd06` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CC_Claude_2026-12-27.md` | `f5a08a2d4ab629eb93de452c2879fb0e2327c6ed4dda444f049155f645d1ace2` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CD_Claude_2026-12-27.md` | `0aacbd40886c5fd1237e2f730b6d1669f0692cad78fe7d13afd561c6851e6817` |
| `UPMS_Increment_16c_D4_0_86_Conformity_CE_Claude_2026-12-27.md` | `f32a94b8c10fea8763f0832e90d7c70042d205fa8fa8a1868092a2d0d866da11` |
| `UPMS_Increment_16c_Boost_P80_Report_2026-12-27.md` | `2758f5c076ce94cc032635f30a7e099186ebeb398f382a8461f59e6d801cd6aa` |
| `UPMS_Increment_16c_Boost_P83_Report_2026-12-27.md` | `736a63a587d878387d204d7285dade6b68fb431a339e03ed49f6be404ae9c404` |
| `UPMS_Increment_16c_Boost_P83_Claude_Review_2026-12-27.md` | `ebab0552e2a9a79f9086589296fa7c6240d207d4e5a6b1d2948231a17c59b199` |
| `UPMS_Increment_16c_Boost_P83_Claude_Review_2_2026-12-27.md` | `52652b089efb653cda587c6c7e1e587f82bc8e9437a45d398b9aa4f44e8ab915` |
| `UPMS_Increment_16c_Boost_P81_Report_2026-12-27.md` (own tree, unfinished) | `3e8d6ef437fdc246a5c245e6a4fd5ae20113650434561716851d51b16f7c4a5d` |
| `UPMS_Increment_16c_Boost_P82_Report_2026-12-27.md` (own tree, unfinished) | `40f70d2f96ab7faef11f22dba08236c56ee834500abb3e6dc7d787b7132263df` |
| `UPMS_Increment_16c_Boost_P84_Report_2026-12-27.md` (own tree, unfinished) | `cb8db22b803ca3bbad5dbe5b96268542ad8bd46697c18b39f4bef7e7a5a5e759` |

- **Scientific record:** none material. No meaning of D1 and no method of D2 changes.
