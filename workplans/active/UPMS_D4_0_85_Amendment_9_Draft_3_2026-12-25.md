# D4 0.85 · Amendment 9, draft 3: corrections of the text

25 December 2026 · SSDP 7.2.1 · D4 and evidence · Written by Claude (AI, Opus 5.6) · **PROPOSED, not reviewed, not ratified.** It needs an outside review and the owner's ratification.

It takes nothing from the owner and has no question. The questions of draft 2 are now in `UPMS_D4_0_85_Amendment_10_Draft_1_2026-12-25.md`. Neither file needs the other.

**Changes:**

| File | SHA-256 | Where |
| --- | --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §§3.1, 9.6, 10.3, 10.5, 10.7, 11.1, 12.6, 14.4, 14.6, 18, 24 |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | T60, T155, T159, T168, BK-11, ENC-1, S-8, C-9.6-9, §§8, 8.1; new rows W-37 to W-44 in §4.10 |
| `UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md` | `790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485` | its text of T97 |
| `UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md` | `530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f` | its text of §10.8 and of CM-6 |

The two specifications are in force by D-209, with Amendments 1 to 6 and 8. No file is edited; this text is read with them. "Old" is the exact text, found once in the named file. The numbers are those of draft 2; A16 to A19 are new.

**Not built yet:** A16 (today the program always lists such a note as missing) and A17. The program also has to follow A4 (sizes of finished scopes) and A5 (the status beside the numbers). The cases named there are not met until then.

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
> the final answer lists unexplored parts with sizes, each equal to the reference's. In a second run a cap stops the count: a finished scope states its exact size, a finished scope with nothing unexplored states exactly 0, the scope that was cut states a lower bound that is not above the reference's size, and a scope that was not reached states `null` |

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
> | `replica_unavailable` | A capture whose payload mirror or synchronous standby cannot acknowledge (§8.2, §14.3). Also, after a restore with the online replica enabled, every read, capture and change of the memory, until the new secondary is ready: `replacement_standby_required` while there is no new standby, and otherwise `secondary_kms_unavailable` while its key service is not ready. A log copy that is missing or cannot be reached is reported first, as `recovery_log_unavailable` (§14.2). `status`, `hostcheck` and the backup's status, inventory and configuration still answer. The refusals end when the secondary is repaired or the replica is disabled (§14.5) |

*Why:* the program gives these reasons, and no text names them. *Tests:* W-39.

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

**A14. What "deletes a whole scope" means (§12.6, R-12).**

Old (D4):
> or when it deletes a whole scope (§24 reading R-12).

New:
> or when it deletes a whole scope: in at least one scope that it touches, it removes every record that the requester could read there immediately before the confirmation, and there was at least one (§24 reading R-12). What goes with a target counts as removed. Records that the deletion itself creates do not count.

In R-12, old (D4):
> "Bulk" means plan-selected targets, more than 100 units, or a whole scope |

New:
> "Bulk" means plan-selected targets, more than 100 units, or a whole scope. The 100 count the units named; a whole scope is judged by what the requester can read |

*Why:* the program once saw "something else left" where only a rendering of the deleted note remained, which goes with the note. The deletion then ran at once instead of waiting its hour. It is judged by what the requester can read, because a wait that depends on a hidden record would show that the record exists (§7.2). Some small deletions wait that did not wait before; none runs earlier. *Tests:* W-40. The program judges the scope in which the request is made; I did not find a check of a second one.

**A15. Work goes on after a worker has ended itself (§3.1).**

Old (D4):
> each a durable attempt submitted to `upmsd` |

New:
> each a durable attempt submitted to `upmsd`. When a worker process ends over its leases (§§9.6, 13.2), the open work goes on without the owner: after the confirmed exit, with new leases, and with every late result of the old attempt refused. Repeated ends lengthen the pause before the next start, up to 30 s (**initial default**), and never stop the starts. If `upms-worker` itself is gone, nothing of it goes on running, the work stays queued and goes on when `upms-worker` is started |

*Why:* §9.6 makes a worker exit that still holds a key past its time. Nothing said that the work then goes on, and indexing stood still. *Tests:* W-41.

**A16. After a restore: a cleaned text that only a later backup holds (§14.4 step 3; B2 of draft 2).** Core T04, X12, and U4 of Amendment 8 already say that such a text is used where a copy survives. §14.4 looked only in the restored state and in the log. **The code for this does not exist yet.**

Old (D4):
> A redaction whose replacement is in neither still applies: the original's barrier is established and its payload purged before serving, and the replacement is listed as missing, so removed text never returns and the retained text is stated as lost (D-205 A3).

New:
> A redaction with a `commit` decision whose replacement is in neither still applies: the original and everything derived from it are blocked, and their payloads purged, before serving, whatever becomes of the replacement, so the removed text does not return. The replacement is first sought in the surviving copies ("Replacement from a surviving copy", below), and `missing_references` and the notices of missing results are drawn up only after that. A replacement of which no copy survives is listed as missing, and the retained text is stated as lost (D-205 A3).

Old (D4):
> The cut is bound to log decisions by the idempotency rows it contains, not by comparing canonical and log positions, which count different things.

New:
> The cut is bound to log decisions by the idempotency rows it contains, not by comparing canonical and log positions, which count different things.
>
>    **Replacement from a surviving copy.**
>    - **Which copy.** First the archive that step 1 wrote of the live instance. If there is none, or it does not serve, every other archive that the logs, the live instance's inventory or the owner names, the latest cut first.
>    - **What binds it.** The archive passes step 1's complete validation at the time it is read. Its log and the applied log are equal up to the end of the shorter one, and it holds the redaction's `commit`. Only the replacement that the redaction names is taken: its revision, its spans, its offset map, its ancestry edge and its payload, which must authenticate under its own key and identity. No decision, permission, configuration, grant, credential, tag or index is taken from the archive.
>    - **Whose keys.** The kit of the restore opens the archive if the recovery key is still the same. If it was renewed (§15), the command asks for the present kit before it replaces the live instance (`--live-recovery-key`, `--live-kit`). No recovery key is stored. The replacement's data key is wrapped anew under the restored instance's scope key.
>    - **Order.** The command reads the copies before the restored instance takes the place of the live one. The replay puts the replacement at the redaction's position, in the original's scope and with its tags of that position. Every later entry then acts on it, and what a later redaction or deletion removes is purged before serving. The outcome of each replacement is recorded with the restore, and a restart ends with the same one.
>    - **No usable copy.** A copy that fails the validation is named as damaged and is not used. While another copy cannot be read, because its kit or its target is missing, the replacement is `inaccessible`, not lost: the event reads `payload_unavailable{reason: replacement_inaccessible}`, coverage names it, and no absence is stated through it. The rest of its scope is served as the other rules allow. Once no copy is left that could be read later, it is listed as missing. In either state `upms restore repair-payloads` (§8.2 step 7), given an archive and its kit, puts it back under these same rules, its records included.
>    - **Limits.** This is for redactions that the applied log decides `commit`. One without a decision keeps its scope closed. After an unproven restore the log may lack a redaction altogether, and the warning of step 2 stands.

*What the owner sees:* the cleaned note is there after such a restore. If the recovery key was renewed since the older backup, the restore asks for the present kit too; without it the note is shown as not readable for now. *Tests:* U4 and X12 as they stand, and W-42. The tests of piece P12b that expect "missing" in every branch change.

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

> | W-37 | §18, §6.2 | The three refusals of the language identifier | A large capture while the identifier is saturated, one whose identifier passes its time, one whose identifier is killed → `payload_unavailable` with the reason of A2, no event, no stored result; a recorded failed attempt in the last two only; the same `request_id` then saves once. Mutant: the refusal stored as the result |
> | W-38 | §14.4, §14.6 | A scope that is unresolved and contained at once | After an unproven restore, two undecided entries in one scope, and a purge that the log had committed. The owner's read, capture and correction → `restore_unresolved`; the purge completes. Disposition one entry, once with `--reissue` → accepted, the scope still closed. Disposition the other → the owner is served, an agent session gets `scope_contained` until the review. Mutants: the owner's read served early; the disposition refused; the scope opened after the first |
> | W-39 | §18, §14.2 | The refusals after a restore with the replica enabled | No new standby; a standby without its key service; both missing; the log copy unreachable besides → `replacement_standby_required`, `secondary_kms_unavailable`, `replacement_standby_required`, `recovery_log_unavailable`, for a read and a capture; `status` and the backup's status answer. Repair, and on a copy disable → both served. Mutant: a capture accepted without the standby |
> | W-40 | §12.6, R-12 | The boundary of a whole scope | Explicit deletions of (a) the only event of a scope that also holds an applied rendering of it; (b) the same with one independent note beside it; (c) by an agent session, all it can read, beside a record it cannot; (d) targets in two scopes, all of one and part of the other, if a request can name both; (e) as (b), with the note deleted between preview and confirmation → (a), (c), (d) `scheduled`; (b) proceeds at confirmation; (c) answers as it does without the hidden record; (e) `preview_changed`, and the fresh confirmation is `scheduled`. Mutants: a rendering counted as left; the deletion's own records counted as left; the hidden record counted |
> | W-41 | §§3.1, 9.6, 13.2 | Work after a worker's end | A worker process that ends at its lease's deadline, one that ends at a barrier, three ends in a row, and `upms-worker` killed → open work completes by a new process with new leases, under the checks of ENC-1 (f) and (i); a late result of the old attempt is refused; the pause never exceeds 30 s; after the kill no process of it is left, and the work completes after the next start. Mutants: no new start; a new process that uses the old leases |
> | W-42 | §14.4 step 3 | A replacement that only a later copy holds | A redaction committed after the selected archive's cut. Branches: the recovery key renewed, with and without the present kit; step 1's archive never written, and damaged after its verification, each with and without another archive on a target; that target unreachable; an archive with another log history; a stop between reading the copy and serving; the replacement redacted again, and deleted, later in the log; an unproven restore → served, byte-identical, where a readable copy exists; `inaccessible` without the kit or the target, and served after the repair; missing where no copy is left. A replacement that was later removed never appears. In every branch the original and its derived forms are blocked and purged before the first answer, and permissions, grants and credentials are those of the replay. Mutants: the replacement rebuilt from the original; a grant taken from the archive; `inaccessible` listed as missing; serving before the purge |
> | W-43 | §10.3 step 7 | `get_context` across a publication | Page one with tier A unbuilt; publish A; continue → the next page, the same reason, no inference, every hit once. Separately change a right, and save a new checkpoint, before continuing → refused or left out as without A17. Mutant: the page skips the check of rights |
> | W-44 | §11.1 | An event with several classes | One event with A and R text, one with M and X text → a locator each, no quotation, at L0 and L1. Mutant: the A part quoted |

## Sent to another owner

| Point | Where |
| --- | --- |
| F-W26-01: is the status `deleted` one of the "deletion and withdrawal markers" of D1 §11? | The owner of D1's text |
| If the answer is yes, A6 needs an exception: that status is then a marker which this slice builds. Until then A6 speaks only of quantities that nothing counts | D4, after D1's answer |
| §14.3 does not say what the archive command does with PostgreSQL's timeline history file after a promotion | D4, after a test of whether archiving goes on |

## Changes from draft 2

| Point | Change | Finding |
| --- | --- | --- |
| A1 | The four processes keep their rule; children and their successors are added; C-9.6-9 too | F-A9-04 |
| A2, A9 | Reasons, what is stored, retry; operations refused, order, the way back; tests | F-A9-05 |
| A3, A6, A7, A11, A12, A13 | Unchanged | PASS |
| A4 | Finished, cut and unreached scopes are kept apart | F-A9-06 |
| A5 | The status stays, and §10.5 now lists it with the numbers | F-A9-04 |
| A8 | What still runs in a closed scope; the containment that stays | F-A9-07 |
| A14 | Judged by the requester's readable records, for each scope; new records do not count | F-A9-08 |
| A15 | The duty instead of the design; loss of the whole worker; repeated ends | F-A9-09 |
| A16 | Was B2. No longer a question; the exact rule | F-A9-01 |
| A17 | Was B5, limited to the replay of a window without a vector | F-A9-12 |
| A18 | Was B9. Old secrets too, at every point | F-A9-15 |
| A19 | Was a line of B6. The core already answers it | F-A9-13 |
| B3, B4, the rest of B6, B7, B8 | In Amendment 10 | |

**One difference from the review (F-A9-01).** It wants the scope closed while a replacement cannot be read. A16 withholds only that one note. §8.2 step 7 already treats an unreadable payload so, the original is blocked either way, and closing the scope would take every other note there from the owner.

## Limits

- Written from the ratified text, the reports and a reading of the merged source. I ran no product test and changed no code.
- A16 is a design on paper. The time it adds to a restore is not known; it reads a whole archive once more only when a replacement is missing.
- A16 is for redactions. A correction whose new text only a later copy holds is still listed as missing, as today.
- For A8 I did not check that a `--reissue` passes in a scope that has another open entry.

## What would reopen it

A copy that passes every check of A16 and is still the wrong text; a parent text that forbids one of the refusals in A2 or A9; an answer of D1's owner on the status `deleted` (A6).
