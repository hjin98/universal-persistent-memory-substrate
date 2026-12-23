# UPMS Slice 1a-core · search waiting spans · Claude recheck of repair R6

23 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · Reviewer: Claude (AI, Opus 5.6). Codex (GPT-6.2 Sol) wrote the code; the reviewer wrote none of it. Claude wrote the D4 text it is judged against and the dispositions, so this is outside review of the code only.

**Subject.** Commit `599c4a3`: `search.py`, `README.md` (I-207), `test_search_waiting_db.py` and the `sws_r6_*` entries of `review_mutants.py`, compared with the version before. Judged against D4 0.85 §§9.3 to 9.5, 10.3 to 10.5 and 10.10 with Amendments 1 and 2.

## Verdict: PASS

The round does what it set out to do. I found three new points. All are minor and none blocks.

**SERIOUS CHALLENGE:** I raise none against the search code. Codex's challenge about damaged parts and deletion is **confirmed as an observation**, but its reach is different from what the report says. A rebuild request frees the deletion. A *correction* that meets a damaged A part has no way out at all, and it also stops other work of the tenant. See question 5. This is older than R6 and belongs to the owner of D4.

## State of the old findings

| Finding | State | Evidence I saw |
|---|---|---|
| F-SWSR5-01, two entries for each phrasing in a key outage | **Closed** | One entry for each phrasing and scope. The room case gives a page at all seven sizes: 4,893 of 7,800 at 4 scopes, 16,851 of 17,400 at 20 |
| F-SWSR5-02, `exact` on a later or stopped window | **Closed for the cases named.** Other cases remain: F-SWSR6-01 and -02 | Each of the three conditions was removed in turn; each time a test failed |
| F-SWSR5-03, `evaluated` unknown on a later window | **Closed as a recorded limit** | The comment and the README sentence are true (question 3) |
| F-SWSR5-04, rules without a test | **Closed** | The author's logs show an assertion failure for each of the five edits. I did not run these five again |

## New findings

**F-SWSR6-01 · Minor, does not block · `unavailable_parts` says `exact` when a part of the count was not looked at.** `search.py`, `_memory_result`. Kind: a wrong label on a number. Older than R6, but R6 sets the rule for this label and leaves these cases out.
- *Case a, run: no query vector.* One of two A parts has lost its body. With a vector the answer says 1 `exact`. With `model_unbound`, `internal_tokens` or `embedding_timeout` it says 0 `exact`. The A parts were never looked at. With `work_budget` it says 0 `lower_bound`, which is right. The next window of a stopped first block can have the same gap (by reading).
- *Case b, run: several pages of one window.* The number also counts the unreadable sources of the items on *this* page. Six proposals, one note whose text cannot be read: the page that holds it says 1 `exact`, the other pages of the same window say 0 `exact`. No entry under `skipped` names the note, so a reader of another page is not told.
- *Rule.* The answer to the R5 recheck: the number is a lower bound where not everything was looked at. D4 §10.5 gives no definition of the number.
- *How likely.* Case a: whenever the model is missing or slow. It matters only if an A part is also damaged. Case b: a damaged note among the proposals and more than one page.
- *Smallest repair, tried.* Also say `lower_bound` when the similarity status is `unevaluated`, or when the page holds fewer items than the window. It gives the right label in all these cases. Two tests then need another expected label, because they run without a vector and expect `exact`: `test_whole_e1_outage_counts_all_spans_once_per_phrasing_and_scope` and `test_X24_known_match_with_unavailable_payload_retains_locator_only`. A healthy answer of several pages would then say 0 `lower_bound`. If that is not wanted, leave the sources out of the number: each item states its own `source_integrity`.

**F-SWSR6-02 · Minor, does not block · a complete run can hide an unreadable note behind another reason, and says 0 `exact`.** `index.py`, `with_coverage`, read by `search.py`, `_group_skipped`. Kind: a missing count. Old; the R5 recheck named it by reading, and I have now run it.
- *Case.* Query `서울`. A Korean note, to which this short word cannot be applied, and an English note that cannot be read, in one E1 part or both in the delta. The part gets the reason `atom_not_representable` for both notes. `evaluated` is right (one less). `unavailable_parts` stays 0 `exact`.
- *Rule and likelihood.* As in F-SWSR6-01. Rare.
- *Smallest repair.* Keep the unavailability reason beside the other one, or record this as a limit.

**F-SWSR6-03 · Minor, does not block · no test for the partial outage.** `search.py`, `_skipped`. Kind: a rule without a test. The code is right.
- *Case.* The edit `whole = True` passes all 18 tests of `SkippedCoverage`, `SkippedParts`, `SkippedBoundaries` and `AvailabilityWindows`. With it, an answer whose renderings ran and whose originals did not says 0 evaluated where 3 of 21 is true. The author checked such a case only in a probe that is not in the test module.
- *Smallest repair.* One test in which the key fails for the originals only, and one for the renderings only.

## Answers to the questions

1. **Old findings.** Above. The partial cases of F-SWSR5-01:
   - *Method.* I compared 300 random answers with counts taken from the executions themselves. Each had two scopes, three phrasings, renderings in one scope, notes in parts and in the delta, key failures by single calls, and unreadable notes. `evaluated` and `unavailable_parts` were right in **all 300**. The mix held 444 executions where only the originals missed, 92 where only the renderings missed, and 265 where both did.
   - *Check of the method.* It caught the edit `whole = True`.
   - *E1 and E2.* An E1 or an E2 outage in a phrasing with a structural atom was counted once each, with the right spans.
   - *Lost detail.* In a whole E1 outage the entries for `atom_not_representable` and `pruning_disabled` are no longer written. Every span is already in the one entry, so no number changes.
2. **The status.**
   - *`exact` though parts may be uncounted.* Later windows, the cap, a budget stop and a stopped similarity route are right. A page replay repeats the label of its window. The gaps are F-SWSR6-01 and -02. A first window that reached the cap in its last block says `exact`, and that is true, by reading: every block ran.
   - *`lower_bound` in a complete run.* Possible, by reading: `work_budget` also marks a stop in the ranking statistics, in the capture gaps or in the declared names. The parts were then all looked at. This is cautious, not wrong.
3. **The recorded limit of F-SWSR5-03.** The text is true. The mark is set by every reason that is not a cap, outside similarity and ranking. The author's probe shows it: 3 of 3 in the first window, `unknown` in the next two. The text says "can" and "such as", which fits, since a pruning incident sets it too.
4. **Anything new.** Nothing found. The continuation token and the fingerprint did not change and do not hold the changed fields. The coverage fields are the same; one of them can now have the status `lower_bound`. The room is close to the trial repair of R5. All 274 mutant entries for `search.py` still find their text exactly once.
5. **Damaged parts and deletion.** Confirmed, with these limits. One byte was changed in a stored body in each case I ran.
   - *`_rewrite`, all three tiers, run.* The rewrite must open the old body. It fails on every tick, the deletion stays `purge_failed`, and no tier work is offered. D4 has no rule for this case.
   - *It is not for ever if somebody asks for a rebuild, run.* After a rebuild request for the tier, the deletion finished in E1, E2 and A. The deleted note was in no part, its neighbour was, and the old body was gone. §9.5 already allows this. So a D4 rule could simply say that the purge asks for a rebuild. The part need not be thrown away. In a contained scope A cannot be rebuilt before the restore review (§9.5), so there this way is closed.
   - *What waits behind it, run.* The controller takes one deletion at a time: first those that have not failed, then the oldest failed one. A second failed deletion (its state set by hand) did not move in 60 ticks. A new deletion that has not failed does pass. Queued corrections also wait while any deletion is open.
   - *`_corrected_vectors`, run: the worst place.* A correction queues the rewrite of an A part. If that part is damaged, the error leaves `tick` before key retirement and the outbox. In 30 ticks neither was called once. So for the whole tenant keys are not destroyed, deletions do not reach `complete`, and purge messages are not delivered, except in ticks where another deletion is open. A work in that scope is refused with `purge_priority`, and **so is the rebuild**. There is no way out by command that I could find.
   - *Merging, run.* E1 heals: a merge reads the notes again and drops the old body. E2 uses the same code (by reading). A does not: it copies the stored vectors, fails with `merge_input`, waits, and tries again without end, with a wait of up to 256 s (the wait by reading). Other pairs still merge. Nothing offers a rebuild, because `_work` looks for missing bodies, not damaged ones.
   - *Rotation, by reading.* `_publish_rotation` opens the scope's stored hub lines and its registry entries. One damaged row refuses the last step each time. While a rotation is open, that scope does not merge E1 or E2.
   - *A damaged wrapped key, by reading.* The report counts a failed unwrap as a case for retry. If the stored wrapped key itself is damaged, a retry never helps. `unbacked_parts` only asks that the key is present, so an A part with such a key blocks like a damaged body.
6. **The unsteady test.** The guess is **confirmed in part**. The bound in the test is wrong for two reasons.
   - *The next line.* `grow_hub` stops when the *next* line does not fit. The test uses the largest line that was *served*. The next one can be longer: I saw 163 served and 169 next.
   - *The trim.* The packer adds up row sizes without the separators in the page. If the measured page is then too large, it drops the last reused line. The space left can then be larger than even the next line: 203 left, next line 198. It also happens when the next line is shorter than the largest one served: 169 left, 165 next, 169 served.
   - *Numbers.* Three stores, 630 requests, 12 below the bound of the test. The trim had happened in **all 12**. A bound with the next line would fail in 7 requests, 6 of them among the 12, by at most 5 tokens.
   - *The failure of Codex.* The gap was 10 tokens. From my numbers the trim alone explains about 5, so the next line was probably also longer. The log does not show it.
   - *The packer is right.* It keeps the hits and gives the dropped line on the next page. Only the test needs a repair: compare with the size of the next waiting line and allow a small margin for separators. Using the next line alone is not enough.

## What I ran

Shared host, `nice 19`, PostgreSQL over TCP, at most three test processes at once.
- 300 random answers (seeds 7, 11, 12, 13), and directed cases for the vector, the pages, the hidden reason, E1 against E2, and room.
- Six cases with damaged bytes: deletion in each tier, correction, merge, and the queue. One more run checked what the rebuild left.
- Six runs of four test classes (18 tests each): five single edits and one control without an edit. Four edits were rejected, one passed: F-SWSR6-03.
- One trial repair of F-SWSR6-01 against the same 18 tests and the X24 case. The only failures were the expected labels named there.
- The packing sweep of question 6, three times.

All edits were taken back; `search.py` has its first hash again.

## Not examined

- The modules that the integrator ran, as whole modules; the author's other module runs and mutant runs, which I know from the logs only.
- Real key outages, a real restore, the running daemon, and two workers at once. I called the purge controller's tick directly.
- Real answers over more than two scopes. The further scopes in the room case are simulated in the entries.
- The other changes in the commit, which are not part of this subject.
- Rotation with damaged rows and a damaged wrapped key: by reading only.

## Files

| File | SHA-256 |
|---|---|
| `src/upms/search.py` | `a0b3f15f40419fbb4a475e8505f3d4f0fc3452e21a1140f904e51866793d583a` |
| `src/upms/README.md` | `0a577903eda9fb99e9b2a5ec3c14ea2f974f2453ae5b938c0f671700910c8bed` |
| `tests/test_search_waiting_db.py` | `53c379908c1ce7711f707f37c550f161d86102c1b60994de4d462d1a0d78bbba` |
| `tests/review_mutants.py` | `8597e4cf4c33f8887d483c62c653ccc937f524277d3407f9615634fc5100281f` |
| `src/upms/purge.py` | `862f1b0df80db100f51c915572e9f34acedac6e863eade08f42bb7a74eaead8d` |
| `src/upms/index_jobs.py` | `c0fda05c5210234340e834af309011a04b2eacab225a6c8ee6548dcd1cce11cd` |
| `src/upms/overview.py` | `b1c1e33d40722f85dda5d3429d5c52d59f782c9533d8fc57157ceabd13463374` |
| `tests/test_increment16c8c_db.py` | `171bc9618c899915e34bceaf88a7193efc970720971c8ea094f877d95ab5c239` |
| D4 0.85 | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` |
| Amendment 1 | `ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820` |
| Amendment 2, draft 4 | `2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c` |
| Author's report R6 | `0b993560485ef661ddb067763fb20b3a9fceb7b16edf45d0f52fb94b63226919` |

The `review_mutants.py` here also holds entries of other work, so its hash differs from the one in the author's report. The other three subject files have the hashes of that report.

## Disclosures

- **Material findings.** F-SWSR6-01 to -03, the blocking places under question 5, and the wrong bound of the test under question 6. I launched no agents.
- **Realized results.** I produced and reviewed test and probe results on synthetic stores. No study data and no gate evidence. Null envelope: apart from the findings I found nothing material in what "What I ran" lists. "Not examined" names the rest.
- **Variants.** One code state under review, five single edits as counterexamples, and one trial repair, the only one I tried. Nothing was selected among repairs. The same synthetic cases served to find and to check. After first runs I changed my own scripts, not the code: the damage cases were run in separate stores, because the correction case left the next ones blocked; the merge case failed for that reason and was run again; the packing sweep got finer steps; the hidden-reason case needed another language; the runner for the edits failed twice before it worked. All results of the final scripts are reported. The author reports two code states and five edits. Earlier rounds are in their own records, and I did not count them again.
- **Tensions with accepted D1/D2 authority.** The verdict rests on D4. I did not search for recorded tensions in this recheck; the R5 recheck reports its search.
