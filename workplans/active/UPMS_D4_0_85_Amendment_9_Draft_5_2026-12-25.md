# D4 0.85 · Amendment 9, draft 5: corrections of the text

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED, not ratified.** Draft 4 passed its outside review (`UPMS_D4_0_85_Amendment_9_10_Sol_Review_3_2026-12-25.md`); since then only the row W-39 changed. It needs a check of that row and the owner's ratification.

It takes nothing from the owner and has no question. The questions are in `UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md`. Neither file needs the other.

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§3.1, 9.6, 10.3, 10.5, 10.7, 11.1, 14.6, 18, 24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T60, T155, T159, T168, BK-11, ENC-1, S-8, C-9.6-9, §§8, 8.1; new rows W-37, W-38, W-39, W-41, W-43 and W-44 in §4.10 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of T97 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its text of §10.8 and of CM-6 |

The two specifications are in force by D-209, with Amendments 1 to 6 and 8. No file is edited; this text is read with them. "Old" is the exact text, found once in the named file. The numbers are those of draft 3; A10, A14 and A16 are empty.

**Not built yet:** A17; the sizes of finished scopes (A4); the status beside the numbers (A5); the reason `log_copy_unavailable` (A9). The cases named there are not met until then.

## Corrections

**A1. Child processes that hold text or keys (§9.6, ENC-1 (f), C-9.6-9).**

Old (D4):
> before any key or memory content reaches them; a process that cannot do so exits.

New:
> before any key or memory content reaches them; a process that cannot do so exits. Every child process of theirs does the same before it receives a key or memory content in the clear, one that replaces another included.

Old (evidence):
> (f) the core-dump limit and dumpability of `upmsd`, each `upms-worker`, `upms-mcp` and `upms`, read before the first key or content reaches each;

New:
> (f) the core-dump limit and dumpability of `upmsd`, each `upms-worker`, `upms-mcp`, `upms` and every child process of theirs that receives a key or content, one started in place of another included, read before the first key or content reaches each;

Old (evidence):
> (f) for all four processes, `RLIMIT_CORE` is 0

New:
> (f) for each of these processes, `RLIMIT_CORE` is 0

Old (evidence):
> Crash dumps disabled and processes non-dumpable in all four UPMS processes before keys or content arrive

New:
> Crash dumps disabled and processes non-dumpable in all four UPMS processes, and in every child of theirs that receives a key or content, before it arrives

*Why:* the language identifier and the worker's lanes run in child processes, and no text named them. The rule for the four stays as it is.

**A2. A busy, late or failed language identifier (§18).**

Old (D4):
> | `payload_unavailable{reason}` | §8.2, §15 |

New:
> | `payload_unavailable{reason}` | §8.2, §15. Also a capture that the language identifier did not serve: `worker_saturated` (nothing was started), `language_identifier_timeout` or `language_identifier_failed` (the failed attempt stays recorded, without content). No event is saved. The refusal is not stored as the request's result (§6.2), so the same request may be sent again |

*Why:* no row named this case, and two reports chose two codes. Core §13 already asks for "retry with the same identity". These are the code and the reasons in the source. *Tests:* W-37.

**A3. The reasons why a search had no vector (§24, R-28).**

Old (D4):
> the cap's cut, a capture in progress, a saturated worker or a model error.

New:
> the cap's cut, a capture in progress, a saturated worker, a model error, or no part of tier A that the search could use, with each scope's own reason. A built tier A in which nothing passes the filters is no such reason.

*Why:* §10.3 step 7 already asks each page to repeat its window's reason; the closed list left one out. The last sentence follows §10.4: a false reason would withhold a true absence. *Tests:* a search over an unbuilt tier A, published between two pages; a filter that admits nothing in a built one.

**A4. Sizes when a count was stopped (§10.7, T159).**

Old (D4):
> the final answer's execution coverage lists unexplored parts with their sizes (R14 items 3, 4).

New:
> the final answer's execution coverage lists unexplored parts with their known sizes, each with its unit (R14 items 3, 4; D1 F-54). Where a cap stopped the count, a scope that was counted to its end keeps its exact sizes, 0 included; a scope in which the count stopped states `lower_bound` with the number counted so far; a scope that was not reached states `unknown` with `null`, never 0.

Old (evidence):
> the final answer lists unexplored parts with sizes |

New:
> the final answer lists unexplored parts with sizes, each equal to the reference's. In a second run over four readable scopes in a fixed order, a controllable cap cuts the count in the third after 17 unexplored records: the first states its exact positive size, the second exactly 0, the third exactly `lower_bound` 17, the fourth `unknown` with `null`, each with its unit |

*Why:* D1 F-54 and annex R14 ask for *known* sizes. D4 and T159 left out "known", so a stopped count could not pass. *Tests:* T159's second run. The program today marks every size as not exact once a cap stops the count.

**A5. Languages served by n-grams (§10.5, T60).**

Old (D4):
> and names the languages served by n-grams only. `scope_note`

New:
> and states for the spans whose language has no analyzer of its own the status `degraded: n-gram only` (§9.1), their number and the names of their languages. `scope_note`

Old (evidence):
> reported `degraded: n-gram only`, never as not found;

New:
> reported `degraded: n-gram only`, with the number of its spans and its language, never as not found;

*Why:* §9.1 asks for the status and §10.5 did not list it, so no answer has it. Core §5.9 requires that such a language is reported as degraded. §9.1 and C-9.1-11 stay as they are.

**A6. Quantities of things that are not built (§10.5).**

Old (D4):
> `availability` counts only records the reader may know exist (RT5).

New:
> `availability` counts only records the reader may know exist (RT5). A quantity of a surface that this slice does not build, such as deletion markers, is stated as not evaluated, never as a number.

*Why:* `expand` said 0 deletion markers, and `search` says "not evaluated". Nothing counts them. *Tests:* one assertion for `expand` (built in piece P22).

**A7. The layer of `explain_access` (§10.8 and CM-6, as Amendment 6 point 2 writes them).**

Old (Amendment 6):
> An answer that is the envelope alone, and an operation outside the layer table, states `detail: null`

New:
> An answer that is the envelope alone, and an operation outside the layer table, states `detail: null`. `explain_access` gives its answer inside the envelope and states its layer whenever that answer is there

Old (Amendment 6):
> where the answer is the envelope alone with `detail: null`.

New:
> where the answer is the envelope alone with `detail: null`; `explain_access` still states `index`.

*Why:* the two rules contradicted each other for this one read. *Tests:* CM-6 stops accepting either value at a zero allowance.

**A8. A scope with an undecided operation after a restore (§14.6).**

Old (D4):
> - It does not resolve any `restore_unresolved` scope of §14.4, which stays contained by that rule (D-150).

New:
> - It does not resolve any `restore_unresolved` scope of §14.4, which stays contained by that rule (D-150). From the end of §14.4 step 3 until its last unresolved entry is dispositioned, such a scope is closed to every ordinary read, capture and change, the owner's direct entry included. The commands of the restore, the new request of a `--reissue`, and the barriers, purges and restrictions already committed go on there. After the last disposition, a containment of this section stays until the scope's review.

*Why:* §14.4 says "closed" and §14.6 serves the owner in a contained scope. It was not said which holds when both apply. The program refuses the owner's read too. *Tests:* W-38.

**A9. A missing standby after a restore (§18).**

Old (D4):
> | `replica_unavailable` | A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3) |

New:
> | `replica_unavailable` | A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3). Also, after a restore with the online replica enabled, every read, capture and change of the memory until the new secondary is ready, with the first `reason` that applies: `log_copy_unavailable` (the off-site log copy is missing, unreachable or not yet level), `replacement_standby_required` (no new standby), `secondary_kms_unavailable` (its key service is not ready). Nothing is admitted, so nothing is pending. `status`, `hostcheck` and the backup's status, inventory and configuration still answer. The refusals end when the secondary is repaired or the replica is disabled (§14.5); from then on an outage of the log copy follows §14.2 |

*Why:* no text names these refusals. The program gives the last two reasons. For the log copy it answers `recovery_log_unavailable` with a pending request, though a refused read leaves nothing pending. *Tests:* W-39.

**A11. The simulated year (T97, as Amendment 4 point 6 writes it).**

Old (Amendment 4):
> 8,333 in each of months 5 to 12, spread evenly.

New:
> 8,333 in each of months 5 to 12, spread evenly over the days of each month. This slice offers no "delete suggested"; that part of core T97 has nothing to test here.

*Why:* "evenly" did not say within what, and no D4 rule makes that offer. *Tests:* the full-size setting follows the days as the small one does.

**A12. The store beside T155 and T168.**

Old (evidence):
> | T155 | RT11 | Delete a term-bearing span under sustained capture at 1 event/s |

New:
> | T155 | RT11 | Delete a term-bearing span under sustained capture at 1 event/s: at increment 16 without a background store, at increment 20 beside 100,000 records (D-217) |

Old (evidence):
> many deletions across segments during ingestion and a rebuild;

New:
> many deletions across segments during ingestion and a rebuild (the burst of D-128: at increment 16 from an empty store, at increment 20 beside 100,000 records, D-217);

*Why:* the owner decided this in D-217; the rows do not say it.

**A13. Lists and citations in the evidence.** Add to §8, before the row "T174 to T179 (core 6.29)":

> | T169 (core 6.25) | CM-1, CM-5, T17 |
> | T170 (core 6.25) | CM-2, T149 |
> | T171 (core 6.25) | CM-3 |
> | T172 (core 6.25) | CM-4 |
> | T173 (core 6.25) | CM-5, I-6 |

Old (evidence):
> Of the product surfaces D1 1.20 §11 marks

New:
> Of the product surfaces D1 1.22 §11 marks

Old (evidence):
> Every contract section of the D4 specification 0.41 and the cases that stimulate it.

New:
> Every contract section of the D4 specification and the cases that stimulate it.

*Why:* the rows were missing, and the citations are out of date. The paragraph of D1 is the same in 1.20 and 1.22. A row in this map says where to look, not that a case has passed.

**A15. Work goes on after a worker has ended itself (§3.1).**

Old (D4):
> each a durable attempt submitted to `upmsd` |

New:
> each a durable attempt submitted to `upmsd`. When a worker process ends over its leases (§§9.6, 13.2), the open work goes on without the owner: after the confirmed exit, with new leases, and with every late result of the old attempt refused. Repeated ends lengthen the pause before the next start, up to 30 s (**initial default**), and never stop the starts. If `upms-worker` itself is gone, nothing of it goes on running, the work stays queued and goes on when `upms-worker` is started |

*Why:* §9.6 makes a worker exit that still holds a key past its time. Nothing said that the work then goes on, and indexing stood still. *Tests:* W-41.

**A17. Further pages of `get_context` while the index is being built (§10.3 step 7; B5 of draft 2).**

Old (D4):
> A page of a window that had no vector states that window's reason again, without a new inference (reading R-28).

New:
> A page of a window that had no vector states that window's reason again, without a new inference (reading R-28). This holds for the retrieval hits of `get_context` too: a publication of tier A alone does not refuse its next page. Everything else on that page is judged as before: rights, the hub, the checkpoint, coverage and the shares of the page.

*Why:* today the agent must start again and spends part of its allowance twice. Nothing stored changes. *Tests:* W-43.

**A18. Secrets of services that open no connection (BK-11; B9 of draft 2).**

Old (evidence):
> After each serving branch's restore opens, connect with O₁, each S₁, an absent credential, O₂ and each new service secret;

New:
> After each serving branch's restore opens, connect with O₁, each S₁, an absent credential, O₂ and each new service secret; for a service from which the program accepts no connection, present its old and its new secret, here and at every other point of this case where secrets are tried, (f) and (g) included, to the authenticator that judges the connections, over the installed state;

*Why:* the program accepts no connection from purge, projection and recovery, so a connection cannot show whether their secret is right: old and new are refused alike. The authenticator shows both. The expected results stay: every old secret fails, every new one authenticates. *Tests:* BK-11.

**A19. An event with own and imported text in the overview (§11.1; one of the six places of B6).**

Old (D4):
> R- and X-class events appear only as locators (time, source, author) (core §10.5.1, T64);

New:
> an event with an R or X class, alone or beside others, appears only as a locator (time, source, author) (core §10.5.1, T64);

*Why:* core §10.5.1 already says that such text is never quoted there. The program does this. *Tests:* W-44.

## New rows of evidence §4.10

After the row W-36, add:

> | W-37 | §18, §6.2 | The three refusals of the language identifier | Three captures with an identity each: one while the identifier is saturated, one whose identifier passes its time, one whose identifier is killed → `payload_unavailable` with the reason of A2, no event, no stored result; a recorded failed attempt in the last two only. Each is sent again with its own `request_id` and saved once. Mutant: the refusal stored as the result |
> | W-38 | §14.4, §14.6 | A scope that is unresolved and contained at once | After an unproven restore that the owner has acknowledged: two undecided entries in one scope, each with a target of its own that is still there, and a purge that the log had committed. The owner's read, capture and correction → `restore_unresolved`; the purge completes. `--reissue` the first → the new request takes effect, and the scope stays closed. Set the second aside → the owner is served; an agent session that may otherwise read gets `scope_contained`. After the review a session is served under a grant issued since. Mutants: the owner served early; the scope opened after the first |
> | W-39 | §18, §14.2 | The refusals after a restore with the replica enabled | No new standby; a standby without its key service; both missing; the log copy unreachable besides → `replacement_standby_required`, `secondary_kms_unavailable`, `replacement_standby_required`, `log_copy_unavailable`, each for a read, a capture and a change, none with a pending request; each of the five operations that A9 excepts answers. Repair → all served. After proof and replay, with a complete local log, disable on a copy → all served; separately withhold the attestation → the disable is refused (§14.5). On another copy take the log copy down as soon as the secondary is ready, keep it down, and search at once → served (§14.3); a correction gets `recovery_log_unavailable{pending, request_id}`. Mutants: a capture accepted without the standby; a lasting gate that asks for all three services |
> | W-41 | §§3.1, 9.6, 13.2 | Work after a worker's end | With a controlled clock: one process ends at its lease's deadline, one at a barrier, then ends repeat → a new process each time, after a pause that grows by the configured steps to 30 s and no further; the open work completes. After the work is assigned again, inject a result of the old attempt → refused. Kill `upms-worker` → none of its processes is left; the work completes after the next start. Mutants: no new start; no pause; the late result accepted |
> | W-43 | §10.3 step 7 | `get_context` across a publication | Tier A unbuilt, fixed hits for at least three pages. On copies, after page one: (a) publish A and change nothing else → every remaining hit once, the same reason, no inference; (b) revoke the right to a hit known to come next → it is left out, or the page is refused; (c) save a new checkpoint → the hub, checkpoint and retrieval shares are those that §10.8 gives for the reader, or the page is refused where the window cannot be reproduced. Mutant: the page skips the check of rights |
> | W-44 | §11.1 | An event with several classes | One event with A and R text, one with M and X text, each part nonempty and different → at L0 and at L1 one locator each, with time, source and author, and none of the four texts. Mutants: the A part quoted; the M part quoted |

## Sent to another owner

| Point | Where |
| --- | --- |
| F-W26-01: is the status `deleted` one of the "deletion and withdrawal markers" of D1 §11? | The owner of D1's text |
| If the answer is yes, A6 needs an exception: that status is then a marker which this slice builds. Until then A6 speaks only of quantities that nothing counts | D4, after D1's answer |
| §14.3 does not say what the archive command does with PostgreSQL's timeline history file after a promotion | D4, after a test of whether archiving goes on |

## Open

A cleaned text that only a later backup holds (B2 of draft 2, F-A9-01): core T04, X12 and U4 of Amendment 8 demand that it is used, the program always lists it as missing, and **U4 stays unmet** until a piece builds it. The working notes are in `UPMS_D4_0_85_Amendment_11_Notes_2026-12-25.md`.

## Changes from draft 3

| Point | Change | Finding |
| --- | --- | --- |
| A1 to A3, A5 to A8, A11 to A13, A15, A17 to A19 | Wording unchanged | |
| A4 | T159 checks the exact number, 0, the cut count and `null` in one run | F-A9-21 |
| A9 | One code with three reasons and nothing pending; §14.2 applies again after the repair | F-A9-22 |
| A14 | To Amendment 10, with W-40 | F-A9-20 |
| A16 | To the working notes, with W-42 | F-A9-17 to -19 |
| W-37, W-44 | An identity for each fault; different texts, both levels, the locator's fields | F-A9-24 |
| W-38, W-39 | Acknowledgement first, targets that are still there, the grant after the review; changes, exceptions and the outage of the log copy alone | F-A9-22 |
| W-41, W-43 | Growing pauses and a late result; the three causes apart, each with its own expected result | F-A9-23 |

**From draft 4 to draft 5 (F-A9-34).** Changed is only this in W-39: "Repair, and on a copy disable → all served. After the repair stop only the log copy → a search is served, and a correction gets …" and its mutant. It is now the text from "Repair → all served." to the end of the row. Besides that, the title, the status line and the name of the file of Amendment 10.

## Limits

- Written from the ratified text, the reports and a reading of the merged source. I ran no product test and changed no code.
- For A8 I did not check that a `--reissue` passes in a scope that has another open entry.

## What would reopen it

A parent text that forbids one of the refusals in A2 or A9; an answer of D1's owner on the status `deleted` (A6).
