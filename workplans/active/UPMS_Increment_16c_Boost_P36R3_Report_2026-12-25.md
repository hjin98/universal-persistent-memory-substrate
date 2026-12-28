# Increment 16c, boost P36R3: second repair of the acceptance tests — 25 December 2026

Implementer's record. SSDP 7.2.1. Tree: a copy of snapshot F55, which holds P36R2. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 10. Amendment 11 is parked. Only tests and their mutants changed. **No product file changed.** Independent review and owner acceptance remain open.

## 1. What was repaired

The findings are those of the Sol review of P36R2. They were right in all four points.

**F-B30-03, U4** (`tests/test_upgrade_serving.py`)

- **A refusal is a refusal and nothing else.** Error and status are compared, and there is no result, no text, no listed content part and no right to send. This holds for every refused read of a cleaned, deleted or closed record, also in this process and for the contained agent. The old test did not see a text beside the error, and even acknowledged the right.
- **A served record is compared whole.** The full rendering is matched from first to last line: the record, its byte range, its writer, the exact text, the coverage. After a restore, the line on what may be missing must name this restore. The JSON body has this one record with the full range and no text. As a control, both new texts are read this way from the live instance before the restore. So the check for "served" has been seen to pass.
- **The history must agree.** The original's control names the new text, or says that it is missing since this restore. The rows of the rendering and of the JSON are the same.
- **The list of missing references is exact:** these entries, in this order, once each.
- **The closed scope follows the fixture and the log.** The test reads the log while the command waits, before the replay. An entry without a decision there must be the only unresolved one. Then exactly the fixture's scope and entry are listed, and a read and a history of its record are refused with that scope. Otherwise nothing is listed and the correction holds. `status` no longer decides what is expected.
- **"unknown".** The restore's identity comes from the stored restore state. The status, the refusals before the acknowledgement, the restore record, its log entry and the containment of every scope must all name it, and the record must say `unproven_acknowledged`. The agent cannot open a session before the acknowledgement. After it, its search is refused too.

**F-B30-04, W-37** (`tests/test_large_capture_db.py`). The single input object is compared as a whole: revision, size and source class together, and the covered bytes. The test supplies the revision's identity when the capture allocates it. A capture that succeeds is the control: it has that identity. The start row must stand before the failure row, both with this manifest.

**F-B30-05, TE-02** (`tests/test_increment16c8d_db.py`). The rows of the text are parsed. They must have the same identity, kind and status as the JSON row, no author, and be equal to it. The session and the inserted words appear nowhere in the answer. The evidence of the source and the test of the visible rendering are compared in the same way.

**F-B30-06, T17** (`tests/test_increment16c8c_db.py`). Every completed token is kept, also those from batches in which others were cut off, and those of the plain previews. At the end each one is used. The first token of a preview must delete exactly what that preview showed. Every further token of the same preview must be accepted and answer with that same deletion. Two changes of the fixture make this possible:

- Each plain preview has a target of its own, so that one deletion does not spoil another preview.
- The two equal requests in a batch are now new ones. Before, they had been answered alone first, so the race only repeated a stored answer.

## 2. The reviewer's probes on the new tests

| Probe | Result |
| --- | --- |
| Split input (now `p36r3_split_input`) | fails: the input object differs |
| A refusal with another text and a right | fails: the refusal carries a text and a right |
| An unusable token for one concurrent retry | fails: the confirmation is refused |
| A deleted rendering that reads active in the text | fails at all three details |

## 3. Which wrong answer would still pass?

I asked this of each repaired test. Closed on the way: the order of start and failure, the agent's search, the text in a history, the second closed read, the equality of all rows, the repeated references.

**Left, and named:**

- **U4.** The two times in the coverage line and the letters of the source classes are matched by form, not by value. In "unknown", only the list is compared for the text of the second scope (section 4).
- **W-37.** The other fields of the manifest (processor, versions, policy, position) and the manifest of the successful retry are not compared. The supplied identity goes to the first allocation; if the product allocates in another order, the control fails and the test needs a change.
- **TE-02.** A value that is wrong in the same way in both forms is seen only for identity, kind, status and author.
- **T17.** A second token of one preview is judged after the deletion. So its signature, holder, release and preview are proved, not that it alone would have deleted. The continuation of a cut page is not followed.

## 4. Findings

- **SC-P36R-01 and F-B11-05** are unchanged and with the owner. Their five subtests fail as before. What they compare is now stricter, so another fault can hide behind them less easily.
- **F-P36R3-01, new, low reach; not repaired.** As I read the code: D4 §14.6 says that the *tenant owner's* direct entry is served in a contained scope. The program asks for the owner of the *scope* (`authz.containment`). In the fixture the second scope belongs to a service. After an acknowledged "unknown", the tenant's owner gets `not_found_or_unauthorized` for the history of its record, which they can read in a proven restore. D4 has one personal scope per user, and I found no way of the product to such a scope. **Question:** should the program follow the word "tenant owner", or is the scope's owner meant?
- No test here saves a note from inside a hook of a deletion or correction, so `barrier_pending` is not patched.

## 5. Runs

At most three test processes at once, nice 19. Logs: `.dev/logs/boost/P36R3`.

| Run | Result |
| --- | --- |
| `test_upgrade_serving`, over the stand-in below | 14 tests, exactly the five parked subtests fail |
| `test_large_capture_db` | 39 (2 skipped), pass; at 1 MiB, not at the full 10 MiB |
| `test_increment16c8d_db` | 30, pass |
| `test_increment16c8c_db.AccountingCases` | 7, pass; the rest of this module did not change and was not run |

**To run outside the sandbox,** which has no Unix sockets, from the tree, with `UPMS_PG_BIN` set, `UPMS_PG_TCP` unset and a short `TMPDIR`:

    PYTHONPATH=src:. python -W ignore -m unittest -v tests.test_upgrade_serving

Expected: exactly the five failed subtests of the P36R2 report, no other failure, no skip for want of sockets. My run of it used the scratch stand-in that the P36R2 report describes: the real command and `upmsd`, with the sockets carried over TCP. That is not evidence for the socket path.

## 6. Mutants

`review_mutants.py --check-anchors`: 2,945 definitions, 0 invalid. All fail at an intended assertion.

| New mutant | Test | What the test sees |
| --- | --- | --- |
| `p36r3_split_input` (reviewer's) | W-37 | two input objects |
| `p36r3_input_of_the_attempt` | W-37 | another identity than the supplied one |
| `p36r3_deleted_reads_active_in_text` (after the reviewer's probe) | TE-02 | `active` in the row of the text |
| `p36r3_repeated_token_unusable` (after the reviewer's probe) | T17 | the confirmation is refused |
| `p36r3_refusal_with_a_text` (after the reviewer's probe) | U4 in this process | a text beside the error |
| `p36r3_more_than_the_record` | U4 in this process | a line too many |
| `p36r3_closed_scope_says_not_found` | U4 in this process | not the reason of the closed scope |
| `p36r3_missing_text_listed_twice` | U4 by the command | a longer list |
| `p36r3_pending_restore_misnamed` | "unknown" by the command | another restore's identity |

A tenth one, which called an acknowledged restore proven, never reached the test: the program and the database refuse such a record. I took it out.

The `p36_`, `p36r_` and `p36r2_` mutants of the changed tests were run again and also fail there: seven for TE-02, four for T17, four for W-37, four for U4 in this process, and by the command `p36r2_open_before_the_purge`, `p36r2_purged_after_the_opening`, `p36r2_agent_served_while_contained` and `p36_owner_served_early`. The mutants of W-55 were not run again, because that test did not change. For the mutants whose test holds an OPEN subtest I read the assertion, since that test fails without them too. Everything by the command ran over the stand-in.

## 7. The four questions

- **Material findings,** also from tools: F-P36R3-01. No other agents took part.
- **Realized results.** I produced and reviewed development test results on synthetic fixtures. **Null envelope:** real Unix sockets, full sizes, the pilot corpus, production instances, the rest of `test_increment16c8c_db` and of the suite were not examined. Materiality: whether a result bears on a point of the review or shows a wrong product state. No gate evidence was prepared.
- **Variants.** No product variant. Nine new mutants, one more that was taken out, and four probes, all deliberate defects. Tests changed after I saw results: the coverage line after a restore (I had not expected it, and D4 §14.4 step 4 asks for it), an ambiguous column in W-37, and the history of the second scope in "unknown", where I dropped a check and report the finding instead.
- **Recorded tensions with D1 and D2.** The expectations rest on D4 0.85 and evidence 1.89. I made no new search. I rely on my search for P36R2 and on the one in the Sol review of P36R2, which I read and did not check again. It found no further tension on these points; F-W26-01 (`deleted` as a marker of D1 §11) is open and touches TE-02. Not reached: issues outside the repository, private deliberation, predecessors.

## 8. Changed files

| File | SHA-256 |
| --- | --- |
| `tests/test_upgrade_serving.py` | `e41bad1baa3dae5cadf1031744ce27fd74610b5a8a315148fd37c16919bd6e56` |
| `tests/test_large_capture_db.py` | `abf15902cde22ea028768555f802e7b21b5c2b90310acd4cbbcd5cc0df6f2436` |
| `tests/test_increment16c8c_db.py` | `53a80629caf061b45687d8f3812fa763d4989d43a5ce3514dde61349f68b2bc7` |
| `tests/test_increment16c8d_db.py` | `731a966073370c54dd744a47efea9463bf10b21d1d148eef8146da0037649aab` |
| `tests/review_mutants.py` | `fea5bd3fbab64463466ed5c884b0a07372a4111986da9ec15b94f32a06bc0a9f` |
