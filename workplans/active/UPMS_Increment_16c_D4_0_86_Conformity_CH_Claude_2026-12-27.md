# Increment 16c: the program against D4 0.86, piece CH (use in Chinese, Japanese, Korean, Russian, Arabic, Thai and mixed text)

**Reviewer:** Claude (Opus 5.6). This is the same model family as the authors, so it is **not** an independent review.
**Text:** D4 0.86, SHA-256 beginning `acb05a04`. **Program:** this copy; no product file was changed.
**Probes** (they print what the program answers; the judgment is in this report):

| File | SHA-256 | Run |
|---|---|---|
| `tests/test_ch_probe.py` | `1cf25cc7bad3999c56114824f37a45513a505295bdde0b7073d5306c1dca6967` | 7 tests, 68 s |
| `tests/test_ch_probe2.py` | `736c219c7a3e309a127d0adfcd1db171bdb395714ad5bc87c39189148168f617` | 4 tests, 29 s |
| `tests/test_ch_probe3.py` | `5da668d8b57fa0910afd90cb1dc15d888c29f99d49496eb1fcd3bc91e65bdb50` | 2 tests, 26 s |
| `tests/test_ch_probe4.py` | `87b9492feeb84471b0111723ab7725716cf1d1db9a05889335d018ceb52284cf` | 1 test, 26 s |
| `scratch/cli_probe.py`, `cli_probe2.py`, `cli_probe3.py` | `24fbea7e…`, `c377672a…`, `2e5de7fd…` | output encodings; terminal lines through a pseudo-terminal |
| `scratch/t1.py`, `t2.py`, `t3.py` | `516e9045…`, `4a75dcbb…`, `3db93b81…` | text rules without a service |

**Result:** four `must` (F-CH-01 to F-CH-04), three `should` (F-CH-05 to F-CH-07), one question to the owner of D4 (Q-CH-1) and five notes.

## Findings

### F-CH-01 · must · Text that crosses from one script to another is reported absent although it stands in the note

- **Sentences.** §9.1: "Coverage reports a span whose language has no analyzer of its own as `degraded: n-gram only`, never as not found". D1 F-46 item 1: no limitation "is … reported as 'none found'".
- **Code.** `lang.py`, `identify`: every script run becomes its own span. Japanese changes script inside almost every sentence. `lexical.py`: a phrase or a word must lie in one span. `search.py` then counts the plan as fully evaluated.
- **What happens.** The note "データベースの移行は金曜日に完了しました。" is stored as eight spans. The search `データベースの移行`, copied from it, gives "No item of the population satisfies the plan at these versions." and the exact total 0. `NOT "データベースの移行"` returns the note. The same happens for six of the seven Japanese pieces longer than two characters that I copied out of two notes; the one that found its note (`延期決定`) lies in one script. It also happens for `Docker контейнер` in a Russian note. Two words of one Japanese sentence with a space between them (`データベース 金曜日`) are reported absent too.
- **What softens it.** The same answer has the line `[degraded: n-gram only, 8 span(s), languages: ja]`, and similarity proposals show pieces of the note. The absence sentence and the exact 0 still stand.
- **Compare.** The same case with Chinese (`Docker部署`) answers "unknown", with a hint. That is honest.
- **Proof.** Test b of `test_ch_probe.py`; the whole answers in `test_ch_probe4.py`; the same before the note is in a segment in `test_ch_probe3.py`.
- **Routing.** Two sentences in force lead here together: §8.3 (split at script boundaries) and §9.2 ("phrases never cross span boundaries"). Read word for word, the plan is empty. So the owner of D4 must choose the repair.
- **Smallest repair.** Treat an atom that itself crosses a script boundary, and has no match, as unknown for records that have neighbouring spans in those scripts, as is done for Chinese fragments. This does not cover `データベース 金曜日`. Keeping a run of Han and kana as one span would cover both and make the text findable; it needs new spans or a new analyzer version.

### F-CH-02 · must · A long line typed or pasted at the `upms add` prompt is cut without a word, and the rest is lost

- **Sentence.** §8.2 step 1: "inline UTF-8 text ≤ 1 MiB"; "an exceeded limit returns `capture_rejected{reason}` before anything is stored". The program saves less than the person entered, far below the limit, and refuses nothing.
- **Code.** `cli.py`, `_prompt_input`: the terminal stays in line mode. There Linux keeps at most 4,095 bytes of one line and drops the rest up to the line end.
- **What happens.** 4,095 bytes are 4,095 Latin letters but only about 1,360 Chinese characters: one long paragraph.

| Input | What the program got |
|---|---|
| typed, one Latin letter and 1,400 Chinese characters | 1,362 characters, no error |
| pasted, the same line and a short second line | 1,364 characters, no error: the end of the first line is missing |
| pasted, the same line alone | the end mark of the paste is lost too: the prompt waits until Ctrl-D, then 1,360 characters and two line ends |
| typed, 1,400 Chinese characters | the cut falls inside a character: refused as `invalid_utf8`, a wrong reason |
| typed, 5,000 Latin letters | 4,084 characters, no error |

- **Proof.** `cli_probe*.py` call `_prompt_input` through a pseudo-terminal. That the shortened text is then saved and only a revision identifier is printed is by reading (`cli.py`, the `add` branch). A cut `save-checkpoint` line fails loudly, because its JSON is broken.
- **Earlier record.** None found in the README or the code.
- **Smallest repair.** Turn line mode off while the prompt reads (and restore it after), or refuse a line that fills the terminal's buffer and name `--file`.

### F-CH-03 · must · A name or a record identifier next to Chinese punctuation is not recognized, and absence is stated

- **Sentence.** §10.2 item 2: mentions are resolved by "declared referents (§8.4); exact identifiers of records, keys, paths and issues".
- **Code.** `search.py`, `_mention` and `compile_request`; `capture.py`, `mention_words`. They split at white space and strip only the ASCII marks `. , ; : ! ?`.
- **What happens.** With 金丝雀计划 declared as a name for a note, `金丝雀计划` finds it. `金丝雀计划？`, `金丝雀计划。`, the name in Chinese quotation marks and `金丝雀计划的进展` do not: absence, exact total 0. `Canary plan?` works. A record identifier followed by `。` or `？`, or in `（…）`, gives absence as well; followed by an ASCII full stop it works. `请看<identifier>` gives "unknown".
- **Not only Chinese.** `(<identifier>)`, `[<identifier>]` and `"Canary plan"` in ASCII marks fail in the same way.
- **Two more forms.** A name declared with composed Korean letters is not found by the same name in decomposed letters, or the reverse; nor is `第2期計画` by `第２期計画`. Those answers say "unknown", not absence.
- **Proof.** Test d of `test_ch_probe.py`, test k of `test_ch_probe2.py`.
- **Smallest repair.** Apply the normalization of §9.1 to mentions and strip Unicode punctuation at both ends. Stored mention digests were made with the old rule, so look up both forms. `金丝雀计划的进展` needs more: see Q-CH-1.

### F-CH-04 · must · In text without spaces the search excerpt does not show the match

- **Sentence.** §10.8, `search` at `index`: "a short exact excerpt around the match … cut at a word boundary (at most 40 reference tokens)".
- **Code.** `search.py`, `read` inside the page's text step: it goes back from the match to the last space at least 40 characters earlier. Without one, it starts at the beginning of the span. `_cut` cuts back to the last space.
- **What happens.** A note of three sentences says near its end that the payment gateway is postponed. The search `支付网关` shows only its first 40 characters, about the agenda. The reader cannot see why the note was found. The English control shows the matching words. If the text has an early space it is worse: for a note that begins `请在 15 日前完成支付网关的…`, the excerpt is `请在 15`.
- **Proof.** Test a of `test_ch_probe.py`; test h of `test_ch_probe2.py`. `get_context` at `index` centres its excerpt but has the same `请在 15`.
- **Earlier record.** F-P85-02 repairs this for structural matches only.
- **Smallest repair.** Bound the text before the match by tokens for every match, as P85 does for structural ones, and let `_cut` go back to a space only if most of the excerpt remains.

### F-CH-05 · should · The language filter compares whole tags, so `zh`, `zh-Hans` and `zh-CN` exclude each other

- **Sentences.** §10.1 (filter `languages`) and §8.3 (tags are BCP 47). No sentence says how tags are compared.
- **Code.** `search.py`, `_filter_spans`: equality of the lower-cased tags.
- **What happens.** New Chinese notes carry `zh`, corrected ones `zh-Hans`. The filter `zh` misses the corrected note, `zh-Hans` misses the others, and `zh-CN` states absence with the exact total 0.
- **Proof.** Test e of `test_ch_probe.py`.
- **Smallest repair.** Let a filter tag match every tag that begins with it (RFC 4647, basic filtering), and refuse one that no stored span can carry. The rule belongs in D4.

### F-CH-06 · should · Full-width parentheses, colons and quotation marks silently change what a formula means

- **Sentence.** §10.2 item 4: "an invalid explicit formula returns `plan_invalid{position, reason}` and no repair is guessed".
- **Code.** `search.py`, `parse_formula` and `_WORD`: only the ASCII marks are signs; the full-width ones become part of a word and are dropped later.
- **What happens.** `（回滚 OR 部署） AND 测试` returns three notes, two of them without 测试; the ASCII form returns the right one. `path：src/a.py` states absence, `path:src/a.py` finds the note. Chinese quotation marks around two words search for the words, not the phrase. Nothing in the answer says so. A Chinese keyboard writes these marks by default.
- **Proof.** Test f of `test_ch_probe.py`.
- **Smallest repair.** Refuse an unquoted full-width sign in a formula with `plan_invalid{position}`, or read it as its ASCII form.

### F-CH-07 · should · On a terminal that does not use UTF-8, `upms` stops with a traceback in the middle of a released answer

- **Sentence.** §13.2: "A release crosses the controlled boundary only when its **send owner** writes it (§2)". Here the write begins and fails for a reason that no text names.
- **Code.** `cli.py`, `_print_released`: `begin_send`, then `print` in the terminal's encoding. `UnicodeEncodeError` is not caught, so `end_send` is not called.
- **What happens.** With GBK or Latin-1 output, a note with one character outside that set ends in `UnicodeEncodeError` after `begin_send`. In the other direction, UTF-8 bytes piped in under Latin-1 or GBK are accepted as wrong characters, without a word.
- **Proof.** `cli_probe.py`, with `PYTHONIOENCODING` as a stand-in and a stub in place of the service. No such locale is installed here; under `C` and the installed `en_*` locales Python used UTF-8 and all went well.
- **Smallest repair.** Set the output to replace what the terminal cannot show (`errors="backslashreplace"`), and read piped input as UTF-8 with refusal.

### Q-CH-1 · question to the owner of D4 · What is a "word" of a query in a language without spaces?

§10.3 step 10 says "The words of `query_text` … must all occur in one span". The note is `回滚计划在部署之后执行`. The English question `deployment rollback plan` finds its English form. `部署回滚计划`, without a space, is taken as one run of characters: absence, exact total 0, no hint. With a space it finds the note. The program follows the ratified text about Chinese fragments; a Chinese reader would call the answer untrue. The least change is the hint that already exists for unevaluated fragments: "put spaces between words".

### Notes

- **N-CH-1.** Any two labels of two characters are "similar" (edit distance at most 2): 45 of 45 pairs in each of my Chinese, Japanese and Korean lists. That is the literal rule of §12.1, but the offer then says nothing. Two-character labels are the normal case there.
- **N-CH-2.** `coordination.py` takes `[^\W_]+` as a word. Hindi vowel signs break words into letters, so 19 of 45 unrelated Hindi label pairs share a "token" (English: 1 of 45).
- **N-CH-3.** `add-restriction-tag` accepts only ASCII letters, digits and `_.-`; `机密` is refused with `plan_invalid`. D4 names no such limit. `coordination.py` accepts any string of up to 128 characters as a tag (by reading).
- **N-CH-4.** The owner can save a checkpoint whose `task_ref` is over the agent's bound of 32 tokens; the overview names the task, and the agent can neither read nor continue it. Shown with the test tokenizer. With the pinned one my 39-character Chinese name counts 27 tokens and would pass, so this needs a longer name in any script.
- **N-CH-5.** By reading and `t2.py`: text shown to a person keeps U+200E, U+200F, U+061C, zero-width and tag characters, while the overriding marks (U+202A to U+202E, U+2066 to U+2069) are escaped. Several status outputs of `upms` show Chinese as `\uXXXX`.

## Sections

| Section | State | How checked |
|---|---|---|
| 8.1, 8.2 | F-CH-02, F-CH-07; otherwise conforms | pseudo-terminal, encodings; the refusal of invalid UTF-8 by reading |
| 8.3 | conforms word for word; leads to F-CH-01 | samples in six languages |
| 8.4 | F-CH-03 | declared names, served |
| 9.1, 9.2 | F-CH-01 | served search, from segments and before |
| 9.3 to 9.8 | not reached | extraction is P85's subject |
| 10.1, 10.2 | F-CH-03, F-CH-05, F-CH-06; time filter with full-width digits is refused with its reason | served |
| 10.3 | Q-CH-1 | served |
| 10.4 | F-CH-01, F-CH-03 | served |
| 10.8 | F-CH-04 | `search` and `get_context`, `index` and `excerpt` |
| 10.5 to 10.7, 10.9, 10.10 | not reached, except bounds of 1, 7, 30 and 60 on `expand` of Hebrew text: no broken character | served |
| 11 | event excerpts cut at a character edge | by reading; `get_overview` L0 with Chinese text was read once |
| 12.1 | N-CH-1, N-CH-2; a due date with full-width digits is refused, but only at the write, not at the key offer | served, `t2.py` |
| 12.3 | redaction inside a character is refused (`redaction_boundary`); at the edges it works; tag correction: F-CH-05; a correction to `zh-CN` is analyzed by the fallback rule | served; the last by reading |
| 12.2, 12.4 to 12.7 | not reached | — |
| 13, 14 | F-CH-07, N-CH-3; the rest not reached | — |
| 19, 20 | not reached beyond the command lines named above | — |

Korean, Thai, Arabic and Russian text within one script gave true answers in every search I ran. A two-character Japanese or Korean word gives "unknown", without a hint how to go on.

## Required answers

- **Material findings.** F-CH-01 to F-CH-07 and Q-CH-1. No agents were launched.
- **Realized results.** 14 probe tests on throw-away databases, all finished. They print and assert nothing, so a pass proves nothing by itself; the printed answers do. Null envelope: apart from the findings, nothing else was seen in the parts named above. **Not examined:** `get_history` (my calls had wrong arguments, and I did not repair them), `get_evidence`, `discover`, renderings, deletion and its preview texts, file names in Chinese on `upms add --file`, restore and backup dialogs, the full `upms add` command in a terminal, a real GBK or Latin-1 locale, line lengths on systems other than Linux, large data, and the existing test suite. The served tests size text with the test tokenizer, not the pinned one, so the places where excerpts are cut may shift by a few characters; the choice of their start does not depend on it.
- **Variants.** One form of each probe, no selection. Exceptions: the first run of `test_ch_probe3.py` had wrong arguments and was corrected; `test_ch_probe4.py` first failed on a table name of mine. Nine terminal inputs were tried in three rounds, the later ones after I saw the first results. Five are in the table of F-CH-02. Three went well: 1,300 Chinese characters, 2,000 Latin letters, and one Latin letter with 1,361 Chinese characters. The ninth, 1,400 pasted Chinese characters, waited for Ctrl-D and then failed as invalid UTF-8.
- **D1 and D2 authority.** F-CH-01 relies on D1 1.22 F-45 and F-46. D2 1.18 §4 item 2 says positions cover a span's whole text, and §9.4 asks for tests of phrases across span boundaries. **Searched** for recorded tensions by keyword (Japanese, kana, script boundary, span boundary, two spans, unspaced) in the active and archived workplans of the main and the merged tree, the program's README, D4 §24 and the project history. **Found:** the review of core 6.18 asked for a stated rule on phrases that cross two spans; §9.2 answers it, but no record names the effect on Japanese. The drafts of Amendment 12 name the span boundary as a limit for Chinese. I found no recorded finding of F-CH-01. **Not reached:** issue homes outside the repository and the other pieces' unmerged copies, apart from CE and P85.
