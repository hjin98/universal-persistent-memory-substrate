# Increment 16c: the program against D4 0.86, piece CE (what the first four pieces did not reach)

**Reviewer:** Claude (Opus 5.6). This is the same model family as the authors, so it is **not** an independent review.
**Program:** the copy with the repairs of F-CD-01, F-CD-02 and `restore.py:1712`. **Text:** D4 0.86, SHA-256 `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb`.
**Probes:** `tests/test_ce_probe.py` (SHA-256 `9670e0ab913f87229baff1484b501d98fcf738d007a0bd7f83e2cbb7959e67e4`): 5 tests, all pass, 112.5 s; and `tests/test_ce_underscore.py` for F-CE-04: 3 tests, all pass, 160 s. The product was not changed.

**Result:** one `must`, F-CE-04: a search states absence for a Chinese fragment that stands in the note, if the fragment begins or ends with an underscore. Three `should`: F-CE-01 and F-CE-02 are proven by probe, F-CE-03 by comparing texts and code.
**Second version of this report.** The first version set the underscore cases aside as artificial. That was wrong; F-CE-04 replaces it.

## Findings

### F-CE-01 · should · During a key-store outage the label job writes a new manifest and attempt every half second

- **Sentence.** §9.2: "each job commits a processing record with its input manifest before the processor receives input; … a crash leaves the attempt `uncertain` and a retry is a new attempt." §5.2 gives `failed` for an attempt that is known to have failed. §23 delegates the back-off.
- **Place.** `label_index.py`, `run_once`: `TERMINAL_REASONS` and `TRANSIENT_REASONS` do not hold `kms` or `key_deadline`, so the error is raised after `begin` has committed. `daemon.py`, `_embed_labels`: a fixed pause of 0.5 s.
- **What happens.** If one coordination label waits for its vector while the key store is away, each step commits an `input_manifest` row, a `processing` row and a commit position. Nothing records the failure, so nothing delays the next step. The attempts stay `uncertain` although no process ended. By calculation this is up to about 170,000 of each per day of outage, in canonical tables that are never shortened. The index jobs and the deferred language detection do wait longer after each failure.
- **Proof.** `LabelsInAnOutage`: ten steps with an unavailable key store give 10 manifests, 10 `uncertain` attempts, 10 positions and no `a_label` row. When the store is back, the label gets its vector, so no work is lost.
- **Smallest repair.** Treat `kms` and `key_deadline` as transient reasons: the existing `refuse` then records `failed` and sets `retry_after`.

### F-CE-02 · should · One lost text keeps an index-key rotation pending for good, and stops merging in that scope

- **Sentence.** §9.6: "A new index key version rebuilds E1 and E2 for its scope (§9.5); until then the plan uses the version the segment was built with." §15: "Withhold unproved parts. … Discard invalid parts and reoffer eligible survivors. … On rotation check both exact tiers, then switch atomically."
- **Place.** `index_jobs.py`, `publish`: `if tier != "A" and rotating: if partial: return "staged"`. An ordinary rebuild with the same hole is published a few lines below. Line 1025 refuses every merge while a rotation is open.
- **What happens.** If the payload of one span is missing or damaged for good, `upms keys rotate-index` stays `pending`. The old key version stays in use and never retires, a second rotation is refused (`index_rotation_pending`), and there is no command to give the first one up. Later texts are appended but never merged, so the number of index parts only grows. The command only says to repeat it; it does not name the lost text. Searches stay correct.
- **Reading.** §9.5 also says that the old segments serve "until the new set covers the population". Read strictly, that allows the wait, but then it also forbids the ordinary rebuild with a hole that the program makes. The two paths should follow one rule.
- **Proof.** `RotationWithALostText`. With both texts present: rotation `published`, 12 merges, 1 published E1 part. With one payload file removed: the ordinary rebuild publishes without that span; the rotation is still `pending` after 8 rounds on both tiers (`payload_integrity`, 8 attempts), 0 merges, 13 published E1 parts.
- **Smallest repair.** Let a rotation switch with a hole that passed the same `isolated` and `persistent` checks as in an ordinary rebuild; the span then stays in the delta as not evaluated.

### F-CE-03 · should · Readings in the program's README that D4 0.86 or the code has overtaken

An operator or reviewer who follows these lines is told something untrue, or that a settled question is open. The code follows D4 in each row, except as said for I-12.

| README line | It says | In force |
| --- | --- | --- |
| 293, I-12 | A capture that the identifier does not serve is refused as `processing_deferred` | §18: `payload_unavailable{language_identifier_failed, language_identifier_timeout}`. `capture.py:795` gives that |
| 293, I-12 | A third text above 64 KiB "waits up to 10 minutes" | It is refused at once (`language_worker.admission`, `acquire(blocking=False)`). D4 fixes no waiting time |
| 515, I-188 | `processing_deferred` is still to be added to §18, and covers the identifier's failures | §18 has the row, and gives the identifier's failures to `payload_unavailable` |
| 457, I-150; 542, SC-I15B-01 | A `destroy_pending` key's wrapped form is still copied into later archives; the question is open | §15 and reading R-45: it leaves the live store with the last live surface. `purge.py:266` does so. The comment at `archive.py:386` is overtaken too |
| 523, I-196; 530 and 811, SC-I10B-02 | Whether a caller's label needs a manifest is open | §9.2 "Request content" and reading R-43 settle it |
| 526, I-198; 532 and 811, SC-I10B-03 | An exact overlap of 32 tokens "needs a disposition" | §9.7 item 3, Windows, step 4 settles it, with the `㌕` example |
| 435, I-128 | The owner is asked whether §16 should state the quota rule for corrections | §16, row "Scope quota", states it |
| 439, I-132; 448, I-141; 544 | The visible-effects reading and the hidden rendering wait for ratification | §12.6 "Confirm" states both, the second as a stated limit (D-205 B8) |
| 434, I-127 | V-12 has a wording defect | Evidence 1.90 V-12 has the corrected wording |
| 456, I-149 | "A future rotation of the index key" must rekey the registry digests | It is built: `keys rotate-index`, `coordination.rekey_scope` |
| 338, I-52 | Credentials after a restore are an open finding (F-R6-01) | §14.7 settles it; I-54 and I-55 describe the code |

- **Proof.** Text against text, and the named code places read.
- **Smallest repair.** Correct or shorten these rows, and take SC-I10B-02, SC-I10B-03 and SC-I15B-01 off the list "Open with the owner of a text".

### F-CE-04 · must · A Chinese fragment with an underscore at its end or beginning is reported as absent although it is there

- **Sentences.** D4 §9.1: "a lexical atom containing Han that is anything other than one normalized run of at least two Han characters, ignoring punctuation and spaces at its ends, can miss text that is present. If the atom has no confirmed match and can still affect the answer, treat it as unknown for that span … state absence only for a fully evaluated plan". D1 F-46.1: no limitation "is turned into a finding". Evidence W-56 counts `"部署。"` as a positive hit on "完成，然后部署", so outer punctuation does not have to match. W-58 asks for "ordinary absence" only for a fragment that is not in the note (‘回滾計’).
- **Place.** `analyzer.fragments` strips the outer underscore, because it is punctuation (`\p{P}`), and calls `_用户` certain. `lexical.compile_plan` keeps the underscore, because it is also word content (`\p{Connector_Punctuation}`), and looks up `_` and `用户` as two words. `Atom.on` uses the form without outer punctuation only for corrected traditional spans. The class is exactly ten characters: `_`, `＿`, U+203F, U+2040, U+2054, U+FE33, U+FE34 and U+FE4D to U+FE4F.
- **Two ways to miss.** (a) The underscore is glued to its neighbour and is no longer a word of its own: `id_用户` gives `id_`, `变量__名` gives `__`. (b) With an underscore only the dictionary words are compared, not the character pairs, and the words are cut differently: `数据库` is one word, so `_数据` is not found in `变量_数据库`.
- **The program's own check has the same fault.** `index_reference.py` drops outer punctuation only for corrected traditional spans too. Program and reference agreed on all 23,616 comparisons, 57 untrue absences for each of the two Chinese tags among them. So W-56 and the comparison with the reference cannot show this fault.

**1. Shortest cases.** The first alphabet was run again (161,636 atoms). It gives 34 untrue absences and 4 more in which only the Han part stands in the text. Every one has an underscore at an end of the fragment. The combining marks, joiners and the radical play no part of their own: they only stand beside the underscore.

| Kind | Shortest text → query | Who is wrong |
| --- | --- | --- |
| Underscore glued to a letter, kana, mark, joiner or second underscore | `a_划完` → `_划完`; `滚後__` → `滚後_`; `カ_署續` → `_署續` | Program |
| Words cut differently | `_成完成` → `_成完`; `计成然_` → `成然_` | Program |
| Only the Han part is there | `完后` → `完后_` (4 cases) | Both can be defended. The literal text is absent; by the reading of W-56 (`"部署。"`) it is a hit. The repair makes it a hit |
| Hit although only the Han part is there | `署` → `署。` (485) | Oracle: W-56 wants the hit |
| Hit although a mark, joiner or radical of the query is missing in the text | `回` → `回` + U+0301; `然` → `然⼀` (731) | Not an absence. The analyzer keeps only letters, digits and underscores as words. A radical has no letter property, so it is dropped. Not followed further |

**2. The served path.** Notes saved, tagged by the real splitter and, on a copy, corrected to `zh-Hans`; asked once in the delta and once from the built tiers. The two gave the same answers.

| Note | Query | Answer | Completeness fields |
| --- | --- | --- | --- |
| `变量_数据库 已改名` | `_数据` | no hit, "No item of the population satisfies the plan at these versions." | total `exact`, nothing skipped, no hint |
| `把用户名_id改成空` | `户名_` | the same | the same |
| `请检查 变量__名 的值` | `变量_` | the same | the same |
| `请检查 id_用户 的值`, also with `＿` in the note or in the query | `_用户` | the same | the same |
| the same notes | `NOT` of the fragment | the note is returned as a hit | total `exact` |
| `变量_名`, `用户_id` (the two examples of the request) | `变量_`, `变量_名`, `用户_` | hit | total `exact` |
| `用户_id`, `id_用户` | the whole identifier | not evaluated (`atom_not_representable`), since the splitter cuts it into two spans | total `unknown`, with the hint: honest |

It makes no difference whether the fragment is typed as plain query text, as an unquoted formula or in quotes. With the splitter's own tags `id_用户` is cut after the underscore, so there the fragment also crosses a span border; the first three rows, and the copies corrected to `zh-Hans`, are the clean cases. Similarity can still propose the note below the statement of absence.

**3. Realistic neighbours.** Every fragment of up to 9 characters with Han, from identifiers built of 11 ordinary words, mostly in four sentence frames. Counts for a span tagged `zh`/`Hans`; `Hani` gives the same.

| Group | Hit | Not evaluated | Absent | Of these untrue |
| --- | --- | --- | --- | --- |
| Identifiers with underscores next to Han | 8,180 | 9,864 | 1,408 | **1,408** |
| Full-width underscore in the text only; in the query only | 8,180 each | 9,864 each | 1,408 each | **1,408 each** |
| Digits and Latin directly next to Han | 8,432 | 10,584 | 0 | 0 |
| Hyphen, dot, slash, colon between them | 14,240 | 14,752 | 0 | 0 |
| Variation selector in text and query | 1,168 | 400 | 0 | 0 |
| Compatibility ideographs (U+F900 on, U+2F800 on): same, text only, query only | 18,206 | 45 | 0 | 0 |
| Radicals (U+2E80 to U+2FDF), the same in text and query | 1,974 | 0 | 0 | 0 |
| Text in NFD, query in NFC, and the reverse (6 texts) | 64 | 109 | 2 | **2**, both `据库_` in `数据库_é名` |
| *Variation selector in the text only* | 1,128 | 360 | 80 | 80 to the eye |
| *Zero-width space, joiner or soft hyphen in the text only* | 1,800 | 312 | 240 | 240 to the eye |
| *Radical in the text only; in the query only* | 432; 856 | 216; 220 | 648; 220 | 648; 220 to the eye |

Spans with the fallback rule (`und`, traditional, corrected traditional) have no untrue absence in the underscore groups.

**A question for the owner of D4, not a fault of the program.** The rows in italics look the same on the screen but are other characters. §9.1 item 1 names only NFC, case folding and width folding, and the program does just that. Still, the served answer for a note with `数`+U+FE00+`据库`, `数`+U+200B+`据库` or `⽤户` (U+2F64) states absence for `数据` or `用户`, with total `exact`. Such text can come from copied web pages and PDF files. Folding it would change the analyzer version and rebuild E1 and E2; the cheaper way is a stated limit. The Chinese rule also does not cover spans tagged `en`: there `用户_` is "absent" in `用户_id` (6,824 fragments of the first group). I did not meet this through the served path, because the splitter gave the Han part of an English sentence its own `zh` span; an owner's correction to `en` would bring it about.

**4. Smallest repair (not applied).** On a span of the Chinese rule, look up an atom with Han without its outer punctuation, as is already done on corrected traditional spans. The reference must change with it; with `lexical.py` alone the two differ in 373 of 3,936 comparisons for each Chinese tag.

```diff
--- a/src/upms/index_reference.py
+++ b/src/upms/index_reference.py
@@ -209,11 +209,13 @@
         streams = {lane for lane, _ in paths}
         return paths, {mode for mode, forms in by_mode.items() if any(lane in streams for lane, _ in forms)}
 
-    # Amendment 13, Text 4: a corrected traditional span is asked without the outer punctuation and spaces.
+    # Amendment 13, Text 4: a corrected traditional span is asked without the outer punctuation and spaces. So is a
+    # span of the Chinese rule for an atom with Han (D4 §9.1).
+    asked_bare = {"corrected-Hant"} | ({"zh"} if regex.search(r"\p{Han}", tree.text) else set())
     as_written, bare = forms_of(tree.text), forms_of(_without_outer(tree.text) or tree.text)
 
     def atom(mode, tokens):
-        paths, applicable = bare if mode == "corrected-Hant" else as_written
+        paths, applicable = bare if mode in asked_bare else as_written
         if (mode if mode != "corrected-Hant" else "fallback") not in applicable:
             return None
         hits = _atom(paths, tokens)
--- a/src/upms/lexical.py
+++ b/src/upms/lexical.py
@@ -63,11 +63,13 @@
     applicable_rules: frozenset[str]
     fragments: frozenset[str] = frozenset()    # the kinds of span where a missing match proves nothing
     bare: Atom | None = None                   # the atom without its outer punctuation and spaces, if it has any
+    han: bool = False                          # it has Han
 
     def on(self, kind: str | None) -> Atom:
         """The atom as a span of this kind is asked for it: a corrected traditional one ignores outer punctuation
-        and spaces (D4 §12.3)."""
-        return self.bare if kind == "Hant" and self.bare is not None else self
+        and spaces (D4 §12.3), and so does one of the Chinese rule for an atom with Han (§9.1): the underscore is
+        punctuation that the analyzer keeps as a word."""
+        return self.bare if self.bare is not None and (kind == "Hant" or kind == "zh" and self.han) else self
 
 
 @dataclass(frozen=True)
@@ -110,7 +112,8 @@
         streams = {path.stream for path in paths}
         applicable = frozenset(rule for rule, forms in by_rule.items()
                                if any(form.stream in streams for form in forms))
-        return Atom(paths, negated, applicable, analyzer.fragments(text))
+        return Atom(paths, negated, applicable, analyzer.fragments(text),
+                    han=analyzer._HAN.search(analyzer.core(text)) is not None)
 
     def compile_(part, negated=False, strict=False):
         if isinstance(part, Not):
```

- **Stored data.** None is affected. Only the query is compiled differently; postings, dictionaries, vectors and the analyzer version stay, and nothing is rebuilt. Not tested: a search page begun before the change and continued after it.
- **Effect.** `_用户` then also hits a note that has only `用户`, as `"部署。"` does today, and `NOT _用户` no longer returns that note.
- **Tried on a copy.** In the underscore and NFC/NFD groups and in the first alphabet no untrue absence is left, all six served cases become hits, and program and reference agree in all 23,616 comparisons. With both files changed, 74 existing tests (W-56, W-58, `test_index`, `test_increment11a` and two more classes of `test_increment16c8a_db`; one skipped) and the served test of F-CE-04 passed in 274 s. The full suite was not run.
- **Missing test.** W-56 needs a fragment with an outer underscore, for both ways to miss. 72 of these existing tests also passed when only `lexical.py` was changed and program and reference differed, so none of them covers it.

## Sections

"Conforms, by reading" means that I found no deviation in the code named here. It does not mean that each sentence was tested.

| Section | State | How checked |
| --- | --- | --- |
| 9.1 Parts of Chinese words | F-CE-04; the rest conforms | `analyzer.py`, `lexical.py`, `index.py` read in full. Random texts of two alphabets and 16 built groups against a substring oracle; the served path for 15 pairs of note and fragment. In ordinary text without underscores (161,367 atoms, 29,541 certain absences) no absence was untrue; 17 of 57,027 formulas differ from the oracle, in those I looked at because the index ignores punctuation or a space between two Han characters. The sentence for the answer has the words of §9.1 |
| 9.3, 9.5 Publication, atomic switch, rebuild | F-CE-02; the rest conforms, by reading | `index.py`, `index_jobs.py`, `worker.py` read in full. The 10,000 spans and 60 s are only reported (`cadence_target_missed`); that the pace meets them at the bound workload was not measured |
| 9.4 Rendering vectors | conforms, by reading | `similarity.vector_inputs`, `chunks.byte_windows` |
| 9.6 Numbers, cache, refresh | conforms, by reading | `segment_cache.py` in full (4 GiB, 10 minutes), `refresh_segments` |
| 9.7 Chunks, windows, header, 512 positions, A records | conforms | `chunks.py`, `embedding.py`, `similarity.py` read in full; `chunk_markdown.py` not read, only run through its tests; `test_reference_chunker`, `test_chunk_structure`, `test_increment10b`: 129 tests pass |
| 3.1 Worker that ends over its leases | conforms, by reading | `worker.py`: new child, pause 1 s doubling to 30 s, starts never stop. A child that ends for another cause (for example, killed for lack of memory) ends `upms-worker` itself; §3.1 does not speak of that case |
| 13.2 Unhappy paths, deadlines, leases, send owner's exit | conforms, by reading | `release.py`, `delivery.py`, `barrier_times.py` in full; `committer.py` from line 60. No process was killed for this |
| 14.2, 14.3 Callers of the log copy | conforms, by reading | `daemon.py`: `_record_mirror`, `retry_replica`, `_check_replica`, `protection` |
| 14.5 step 4, decision-closed prefix | conforms, by reading | `archive.decision_closed_prefix` |
| 5.4 Upgrade | conforms, by reading | `upgrade.py`, `upgrade_capture.py`, `upgrade_image.py` in full. The last two serve Gate B only; `installed_reader` always refuses, so no command reaches them |
| 15 Clock and removals: labels, identifier, renderings, hubs, stored plans | F-CE-01; the rest conforms, by reading | `label_index.py`, `language_worker.py`, `rendering.py`, `hub_storage.py` in full; `search.load_plan`; `deferred_language.py` to line 130 |
| 6.3 Outbox; 12.2 checkpoints; 5.1 tokens; 22 token counter | conforms, by reading | `outbox.py`, `checkpoint.py`, `tokens.py`, `refsize.py` in full. `checkpoint.latest` has no caller in the program |
| README lines 276 to 387 and 433 to 545 | F-CE-03 | Read in full. Rows about Gate 0 and Gate B texts, and rows whose basis is only a fixture, were not compared further |

## Required answers

- **Material findings.** F-CE-04 (`must`), F-CE-01, F-CE-02, F-CE-03, and the question to the owner of D4 under F-CE-04. No agents were launched.
- **Realized results.** Eight local probe tests (some on throw-away databases) and 129 existing tests, all passed; for the findings a pass confirms the deviation. On the repaired copy, the F-CE-04 tests and the regressions named there. Null envelope: apart from the findings, nothing else was seen in the parts named above. Not examined: behavior at the bound workload, real process kills, a real secondary node, `chunk_markdown.py` line by line, and every existing test module other than the three named.
- **Variants.** Random input alphabets: **two in total**, in three kinds of run. The first (with combining marks, joiners, a radical, kana and the underscore) was run at the start and again for F-CE-04; the second (ordinary characters) was run in between, with the same seed. After the first run I judged its untrue absences artificial, took the underscore out and reported only the second. That was a selection after seeing the result, and it hid F-CE-04. The first report also said "at least 4" untrue absences; I had looked at only the rows printed, and the run had recorded at least 32. In addition, 16 built groups of neighbours, all reported (some rows are joined). No held-out data. Of the repair, one form was tried by patching and did not take effect in the index path; the form shown was then tried first without and then with the change of the reference. The rotation and label probes were run first with printed results and then with assertions of the same results.
- **D1 and D2 authority.** F-CE-04 relies on D1 F-46.1 and D4 §9.1. D2 §10.5 is related: it calls an exact-route disagreement and a limitation reported as a finding defects. Searched for recorded tensions by keyword (underscore, connector punctuation, variation selector, zero-width, radical, outer punctuation): the README, D4 §24, the active workplans of the three trees at hand and the project history. Found: none on this fault; SC-I11A-02 (README I-205: whether "no tier unavailable" in §10.4 includes tier A) is still listed as open and does not touch it. Not reached: the archived workplans and outside issue homes.
