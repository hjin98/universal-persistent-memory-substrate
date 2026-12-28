# D4 0.86 beside the program, piece CB: sections 10, 11, 13 and 16 to 22

**Date:** 27 December 2026. **By:** Claude (AI, Opus 5.6), the model family that wrote the text and most of the program. **This is not an independent review** and accepts nothing.

**Read:** D4 0.86 (SHA-256 `acb05a0423be59ddc8f17658aa0b5fc7684c03a09faa26a35b86f5d1e2faafeb`), sections 10, 11, 13 and 16 to 22; evidence 1.90 (SHA-256 `98f803a1c4763ffc1ba862d2ef782e89b208bd164ba9b4d1051c57b7771de54d`) where a sentence led there. **Program:** F167, in a copy. The product is unchanged; the copy adds only `tests/test_probe_cb.py` and this report.

**Proof.** The probes (10 test methods in `tests/test_probe_cb.py`) ran on a throwaway PostgreSQL with synthetic data. They print what the program answers and assert nothing about these findings. Run them with `python -m unittest -v tests.test_probe_cb` in an environment with the test database. "By reading" marks what no probe showed.

**Result:** three musts, four shoulds, one note. No loss of data and no leak was found.

## Findings

### F-CB-01 · must · The owner cannot read a long record whole through `history`, `evidence` or a coordination `expand`
- **Sentence.** §10.10, last bullet: "Direct entry through `upms` is read by a person and is not bound by this section."
- **Code.** `history.py` line 40 (`class_limit = CLASS_LIMITS["recall"]`, for every caller); `overview.py` line 631 (a coordination record by `expand`); `coordination.py` line 994 (offer of a coordination key). `search`, `discover`, `expand` of an event, the deletion preview and the deletion status lift the limit for direct entry.
- **What happens.** The owner asks for a record of more than 4,000 reference tokens and gets `budget_limited`, no content and only the call at `index`. An event is still readable by `expand`. A coordination record is not readable whole by either way. After a correction, the old wording of a long note is not either: `expand` of the old revision answers `not_found_or_unauthorized`, `history` at `full` answers `budget_limited`.
- **Proof.** Probes `test_history_direct_entry` and `test_long_texts_by_direct_entry`: `class_limit` 4000 in the four bound answers, 1073741824 in `expand` of the same event. The offer path is by reading.
- **Near to it, known.** Reading I-119 names the limit for a coordination value and does not distinguish direct entry. Nothing found names it for `history` and `evidence`.
- **Smallest repair.** Use `CLASS_LIMITS["recall"] if caller.session_id else 1 << 30` at the three places, as `reads.py` line 449 does.

### F-CB-02 · must · The text of `get_history` and `get_evidence` lacks what every recall text must carry
- **Sentence.** §10.5, "Rendering for the agent": the text "states each item's source class and attribution … and carries, in text, every limitation its consequence class requires (D1 F-49): for `recall` and above, the execution status, skipped parts, capture gaps and the scope note". §10.10 counts both operations as recall.
- **Code.** `history.py` line 127: the text is the data notice, restore and notice lines, and the rows.
- **What happens.** Neither text has the execution status, skipped parts, capture gaps or the scope note. The scope note stands only in the envelope. A history row of an event has no source class and no attribution, in the text or in the JSON. Evidence rows have the source class.
- **Proof.** Probe `test_history_and_evidence_text`. The existing test of evidence X31(l) covers only `search`. By reading, the texts of the deletion preview, the deletion status and the key offer lack the same limitation line.
- **Smallest repair.** Add source classes and attribution to each history row, and to both texts the limitation line that `expand` renders in `reads.py`.

### F-CB-03 · must · The command line drops the fields of a refusal
- **Sentence.** §13.1, on a refusal of direct entry: "Give its code and the applicable §18 fields". §18 gives `never_store_match` its `category` and `plan_invalid` its reason.
- **Code.** `cli.py`, `_print_released` line 237, and the same form at line 1014 and line 1112; the `add` path prints the code alone too.
- **What happens.** `upms add` of a text with a token prints only `upms: refused: never_store_match`. The service had sent the category. A wrong filter or class in `search` and `discover` prints only `plan_invalid`; the same `search` with `--json` shows `reason: consequence_class`. The owner is not told what to change. Refusals that arrive as an exception do print their fields.
- **Proof.** Probe `test_cli_refusals` (four commands and one `--json`) and `add_reply` in `test_long_texts_by_direct_entry`. For lines 1014 and 1112, by reading.
- **Smallest repair.** Print code and remaining fields through one helper at every place.

### F-CB-04 · should · Session capture gaps are told only to the session that has them
- **Sentence.** §10.5: "for each session whose records the answer may show, that some of its turns carry no declarations or refer to a preceding turn UPMS does not hold".
- **Code.** `search.py`, `_capture_gaps`, lines 2541 to 2565: the query takes only `e.session_id = caller.session_id`; direct entry returns before it; only the value `unknown` counts, not a named turn that UPMS lacks (evidence X31(c)).
- **What happens.** Another session that is shown the affected note reads "no additional session capture gaps recorded", which is untrue. The owner is told nothing about it. A turn that names an absent turn gives no gap.
- **Proof.** Probes `gaps_*` and `turn_*` in class `Search`. The existing test `test_T164_session_gap_is_rendered_and_other_session_does_not_inherit_it` asserts the opposite of the sentence.
- **Why not a must.** Only captured turns make such a gap, and no adapter that sends them is built.
- **Smallest repair.** Ask over the sessions of the readable records in the effective scopes, for direct entry too, and count named turns that are not held.

### F-CB-05 · should · A search page without items names waiting spans that its release record does not hold
- **Sentence.** §10.5, Release: "The record holds every span named in the JSON or in the text", for "a page with or without items or names".
- **Code.** `search.py` lines 3143 to 3151: the notice page is built with the names of `opening` only, without the spans of `unprocessed`.
- **What happens.** The JSON names three waiting spans; the record holds no revision and no span. The ordinary page of the same search holds all three. By reading, a later deletion's list of releases, which is made from these records, then misses this answer.
- **Proof.** Probe `notice` in class `Waiting` (`max_content: 1`, a coordination record as first hit).
- **Smallest repair.** Pass the named waiting spans and their revisions to that page as for an ordinary page.

### F-CB-06 · should · The recovery call for one item returns a proposal, not the item it measured
- **Sentence.** §10.10: recovery "re-issues the plan by `plan_ref` with `page_size: 1`" and "states the one-item page's `C_ref` as `estimated_content_ref`".
- **Code.** `search.py` line 3030 (up to `min(page_size, 5)` places go to proposals first) against `_recovery`, line 3234, which measures the first exact item.
- **What happens.** The estimate was 82. The call as given returned no exact item and one proposal of 20, although two exact items existed. The words of §10.3 step 8 allow the places; the estimate is then for another page.
- **Proof.** Probes `one_first` and `one_followed` in class `Search`. A page of five also gave five proposals and no exact item.
- **Smallest repair.** Keep one place for an exact item while one is left and the page has fewer than six places.

### F-CB-07 · should · At `index`, the short line that names the starting checkpoint has no author
- **Sentence.** §10.8: "At `index`, a checkpoint row and any line naming a checkpoint as the start include that checkpoint's recorded author".
- **Code.** `overview.py` lines 1302 to 1305: `starting_checkpoint` has `revision_id`, and the text is "Changes since checkpoint … .".
- **What happens.** When the start's row does not fit on page one, the line at `index` names the start without its author. The full row has it.
- **Proof.** Probe `start_index_bound` in class `Start`: `get_context` at `index` with `max_content` from 650 to 1,300.
- **Near to it.** The author was in this line and piece P49 took it out, on F-RP44R-02, to save room. The review asked for that at `excerpt`; the sentence speaks of `index`.
- **Why not a must.** In the probe the start is not the leading checkpoint. That needs a second author, and this slice has one human whose sessions share one principal.
- **Smallest repair.** Add the author to the short form when the layer is `index`.

### F-CB-08 · note · A `search` continuation ignores other arguments without a word
§10.1 says that a continuation carries none (D-187) and names no refusal. A continuation with a new `query_text`, a `page_size` and an unknown argument returned the old plan's page with no error (probe `continuation_args`). An existing test passes such an argument on purpose. The text could say "ignored" or "refused".

## State per subsection

"Read" means the code was read against each binding sentence. "Probe" means that a probe also ran it.

| Section | State | How checked |
| --- | --- | --- |
| 10.1 request | conforms; F-CB-08 | read, probe |
| 10.2 scopes and filters | conforms | read |
| 10.3 execution | conforms; see F-CB-06 | read, probe of the page places |
| 10.4 | conforms | read |
| 10.5 response, release, rendering | F-CB-02, F-CB-04, F-CB-05 | read, probe |
| 10.6 escalation | conforms | read |
| 10.7 | conforms | read |
| 10.8 layers | F-CB-07; the rest conforms | read, probe of the start line |
| 10.9 continuations | conforms | read |
| 10.10 bounds, envelope, recovery | F-CB-01, F-CB-06; the rest conforms | read, probe |
| 11.1 to 11.3 overview | conforms | read; time and work caps not run |
| 13.1 release records | F-CB-03, F-CB-05; the rest conforms | read, probe |
| 13.2 barrier | conforms | read only: unhappy paths, deadlines and worker leases not run |
| 13.3 | conforms | read |
| 16 resources | conforms | read; limits under load not run |
| 16.1 host check | conforms in the service part | read; the checker's body not read, only its hash compared with the repository's tool (same) |
| 17 configuration | conforms | read |
| 18 errors | codes conform; fields on the command line F-CB-03 | read, probe |
| 19 MCP tools | conforms | read |
| 20 command line, status, times of the work lines | F-CB-01, F-CB-03; the rest conforms | read; the work-line rules by reading only, the causes' dates in the scheduler in part |
| 21 inspection surfaces | conforms | read |
| 22 initial defaults | conforms | values compared by reading |

**Not reached:** `barrier_times.py`, `outbox.py`, `checkpoint.py`, `refsize.py` beyond its start and most of `tokens.py`; the README readings at lines 276 to 387 and 433 to 545; real `upmsd` and `upms` processes over Unix sockets (the sandbox refuses them); a send owner's exit; restore and upgrade runs; barriers under real concurrency; large stores.

## The four answers

1. **Material findings:** F-CB-01, F-CB-02 and F-CB-03 are musts; F-CB-04 to F-CB-07 are shoulds.
2. **Realized results:** the probes above, and no product suite. **Null envelope:** examined were direct entry and agent answers of `search`, `discover`, `get_history`, `get_evidence`, `expand`, `get_context` and `add`, on small synthetic stores over TCP. Material areas not examined are the list "Not reached". "Conforms" with "read" means that reading found no difference, not that the behavior was shown.
3. **Variants:** none evaluated.
4. **Recorded tensions with accepted D1 or D2 authority.** Searched: the active workplans and part of the README for the ordering baseline (SC-I11A-01), the engine cap and embedding (SC-R10-B), absence and waiting (SC-I11A-02, D-209) and SC-I11A-03, and for D1 F-49, on which F-CB-02 rests. Found: these four; none contradicts a finding, and none about F-49 for history or evidence. Not reached: archived workplans, other branches and the README lines above.
