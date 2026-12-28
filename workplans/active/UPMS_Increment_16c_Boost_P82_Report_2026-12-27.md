# Increment 16c, piece P82: what recall and refusals tell their reader

Author: Claude (Opus 5.6), an implementer, on 27 December 2026. SSDP 7.2.1. This text is a proposal. Its author does not accept it.

**Task.** Repair the findings F-CB-01 to F-CB-07 of `UPMS_Increment_16c_D4_0_86_Conformity_CB_Claude_2026-12-27.md`. In force: D4 0.86 and evidence 1.90 (D-242), and core 6.34 as amended. No contract text and no database schema changes. All seven findings are right. Each was seen on the old program before the change.

## 1. What changed

**F-CB-01. A person reads a record whole.** §10.10 binds agent sessions by the class limit. `get_history`, `get_evidence`, `expand` of a coordination record and the key offer also bound the owner's command line, so a long record gave no answer at all.
- These four places now use the form that `expand` of an event already had: agents 4,000, direct entry no class limit.
- `expand` of a coordination record had a second stop, at 64 K characters. It no longer holds for direct entry.
- One reply frame holds 8 MiB. A direct page is now the longest one that a frame carries, found by halving. The rest follows by continuation. If not even one row fits a frame, history offers its index.

**F-CB-02. The text states its limits.** §10.5 asks every text of class `recall` or above for the execution status, skipped parts, capture gaps and the scope note.
- The line that `expand` wrote is now one function, `reads.limitations`. `expand`, history, evidence, the coordination `expand`, the key offer, the deletion preview and the deletion status use it.
- §10.10 counts "a key offer, a preview, `expand`, `get_evidence`, `get_history` and `deletion_status`" as recall. So the sentence binds all of them. The coordination `expand` was not in the finding and lacked the line too.
- Where a part was not read (a truncated ancestry, a bounded preview, a criterion not evaluated), the line says so. It never says "skipped: none" there.
- Each history row that the reader may read has its source classes and attribution, in the data and in the text, at every layer. Evidence names its record with both.

**F-CB-03. A refusal prints its fields.** `errors.refusal` now writes every refusal of the command line, at all seven places. A table in `errors.py` lists the fields that each code may print. A field outside the table is not printed. A listed field prints only if it is a code, a number, an identity or a list of these. Withheld on purpose: `position` and `reached` of `position_unsatisfied` (opaque tokens), and `fresh_preview` (it can hold a confirmation token). `init` and `upgrade` keep their own JSON form.

**F-CB-04. Session gaps.** They now cover every session with a record in the effective scopes, for direct entry too. A turn that names a turn UPMS does not hold is a third gap.
- A gap needs one turn that the reader may itself read. A hidden turn or session makes no gap and is not counted (D1 F-46.2, core Amendment 1 question 5).
- A named turn that exists but is hidden gives the same words as an absent one: "that UPMS does not hold or you may not read". Otherwise a turn could be used to ask whether a hidden record exists (§7.2). A corrected turn counts as held.
- One search looks up the turns named by at most 1,000 readable turns, and says when there are more. All of it runs under the search's own deadline.

**F-CB-05.** A page without items records the waiting revisions and spans that it names, from the same list as the ordinary page.

**F-CB-06.** While an exact item is left, one place of a page stays for it. A page of one then returns the item that the recovery measured. Pages of six places or more are unchanged. The ceiling of 5 for proposals stays.

**F-CB-07.** At `index` the short line and `starting_checkpoint` name the author of the start, also when its text cannot be read. The other layers keep the form of piece P49.

## 2. Readings and weak points

1. **The gap is one statement, not a list of sessions.** §10.5 says "for each session". The answer says that some session has the gap, not which one. Names would grow without a bound inside the structure limit. No text gives a bound. This is a question for the owner of D4.
2. **Filters are not applied to gaps.** A gap can be told for a session whose records a filter leaves out. That tells too much, never too little.
3. **X31(c)** asks that a plan over the third, complete session states neither gap. The slice has one personal scope and `search` has no session filter. So this holds only while that session's records are the only ones in reach. The test therefore captures the three sessions one after another and searches after each.
4. **Only `search` tells session gaps.** `expand`, history, evidence and `discover` state the gap of the profile alone, as `expand` and `discover` did before.
5. **The texts of the preview and of the status do not list their items.** They stand in the data only. §10.5 also says that the text "cites every item by record and span". The finding names only the limitation line, so I did not change this. It is open: the lists would make these answers much longer.
6. **Every history, evidence, offer, preview and status answer grew.** The new line costs about 40 tokens. Each history row grew by its two fields, in the data and in the text. Two tests used a limit of 620 for a first page of evidence. I raised it to 800. Their assertions are unchanged.
7. **A history continuation from before this change is refused** with `history_changed`, because the rows differ. The reader starts again. Continuations live one hour.
8. **A row larger than a frame** at `full` cannot be read whole by history. Its index can, and `expand` pages the text of an event.
9. **The command line now drops fields that no table lists.** Before, an exception printed all of its fields. A test reads the source and fails when a new field is neither listed nor withheld.

## 3. Checks

**New tests.** `tests/test_p82.py` has 14 tests. `test_overview` has one more. None of them needs a Unix socket. They cover each finding, and the reader who may not see a session, a turn or a named turn.

**Changed tests.** Each change follows from the text, not from the program.
- The T164 test said that direct entry hears of no session gap. It now asks for the gap for each reader whom the answer may show the records.
- `test_R16_2_a_partly_read_window_...` expected a page of one to give its place to a proposal. That is F-CB-06. It now looks for the proposals on any page of the first window.
- `test_TE_02_a_retried_fresh_preview_...` expected the same text on every page of a preview. A cut page now says that it is cut.
- Two first pages of evidence have a limit of 800 instead of 620 (section 2, point 6).

**Planted faults.** There are 46 with the prefix `p82_`. Each fails at an intended assertion. The first run of 9 of them was not good enough. Seven stopped at a missing key or line instead of an assertion. The two of F-CB-06 proved nothing, because their test failed without any fault when it ran alone: it built its vectors under a version that the store does not serve. I corrected the tests and ran those faults again. Twelve older faults had their anchor or test name moved. All twelve, and the older fault of the changed R16-2 test, still fail as intended. Anchor check: 4,527 definitions, 0 invalid.

**Runs** (Python 3.12, PostgreSQL over TCP, no Unix sockets, one or two test processes, and for about a minute three, against the rule of two):

| Module | Tests | Result |
|---|---|---|
| `test_p82` | 14 | pass |
| `test_overview` | 100 | pass |
| `test_increment11a_db` | 90 | pass |
| `test_increment11b_db` | 62 | pass |
| `test_increment11c_db` | 42 | pass |
| `test_increment11e_db`, `_repair_db`, `_repair2_db`, `_repair3_db` | 19, 19, 11, 6 | pass |
| `test_increment16b_db`, `16c6a_db`, `16c6b_db` | 25, 84, 22 | pass |
| `test_increment16c8b_db`, `16c8c_db`, `16c8f_db` | 93, 79, 18 | pass, 16, 2 and 17 skipped |
| `test_increment16c8d_db` | 30 | 29 pass; the TE_02 test passes after its correction, run with its class |
| `test_search_waiting_db`, `test_hidden_changes` | 71, 55 | pass, 1 skipped |
| `test_coordination`, `test_lifecycle`, `test_skeleton` | 24, 30, 41 | pass, 3 skipped |
| `test_session_capture`, `test_gateb_routing`, `test_release`, `test_backup_p51` | 55, 71, 23, 32 | pass, 1 skipped |
| `test_contained_restore_db` | 17 | pass |
| `test_deletion` | 99 | 97 pass, 2 fail (below). Run in three parts, because I stopped the first part by hand |
| `test_restore_assembly.RestoreLogic`, `test_increment16c8e_db` (one test) | 28, 1 | pass |
| `test_increment16c6c_db` | 85 | 60 pass, 23 skipped, 2 need a Unix socket |
| `test_p74` | 19 | 17 pass, 2 need a Unix socket |
| `test_cli` | 13 | pass, 8 skipped |

- **Two failures that are not from this piece.** `test_W66_archive_cut_restores_later_barrier_and_holds_earlier_cancellation` and `test_W66_barrier_can_pass_archive_copy_waiting_for_sealing` in `test_deletion`. They fail in the same way with the unchanged source. The second stops at `KeyError: 'deletion_cancel'` in `logged.py`. I left them failing and did not search for the cause.
- **Not run to the end:** `test_bulk_delay_db` (I stopped it after 3 passing tests, because it is slow and does not touch the changed code). The rest of `test_restore_assembly`, `test_upgrade_serving` and the whole suite were not run.
- **Need Unix sockets, so they must run elsewhere:** the 8 skipped tests of `test_cli`, `test_p74.CaptureCuts.test_BK6_...` and `test_W67_...`, `test_S6_T112_...` and `test_V29_...` in `test_increment16c6c_db.RoundTwoMirror` and the 23 skipped tests of that module, 16 in `test_increment16c8b_db`, 17 in `test_increment16c8f_db`, and the skipped ones in `test_skeleton`, `test_lifecycle`, `test_session_capture`, `test_search_waiting_db` and `test_increment16c8c_db`. The refusals are therefore checked through the command's own functions, not through a real daemon.

**Measurements** (one machine under other load; indications only).

| What | Result |
|---|---|
| Direct entry, coordination record or event of 70,000 to 1,000,000 characters | whole, 0.06 to 0.14 s |
| Session gaps, 2,000 and 20,000 captured turns that each name a turn | 33 to 53 ms for both, five searches each, person and agent |

## 4. The four questions

- **Material findings.** I launched no agents. (1) `expand` of a coordination record lacked the limitation line too, beyond F-CB-02. (2) It had a second stop at 64 K characters for direct entry. (3) The two W66 failures above. (4) The texts of preview and status do not cite their items (section 2, point 5).
- **Realized results and null envelope.** The only realized results are test runs, planted faults and the timings above. I looked at limits, texts, refusals, session gaps, release records and paging. I did not look at retrieval quality, at a real daemon over its socket, at a store larger than 20,000 turns, or at a store with real data. Beyond the findings I saw nothing material there.
- **Variants.** One program was delivered. Two parts were changed after a run showed a fault: the cap of named turns first counted hidden turns, and a direct page first had no frame bound. The criterion was the contract text and the tests. No data were held out, and no variant was picked by a measured score.
- **Recorded tensions with D1 and D2.** The judgments on hidden sessions rest on D1 F-46.2 and F-49. I searched the review records and decisions in `workplans/active` for these numbers and for capture gaps. Found: SC-R2-01 (closed in round 3); D-110; D-205 A6 and A8; reading r2 of D-209; the F-46.3 debate in the reviews of D4 0.80 to 0.88; and F-B21-02 and F-P34R-1, both recorded as open losses of analyzer coverage. None concerns session capture gaps. Not reached: private or outside records, and D2 beyond what those reviews cite. No SERIOUS CHALLENGE is raised.

## 5. Questions for the owner of D4

1. Shall the gap name its sessions, and up to how many (section 2, point 1)?
2. Shall the texts of preview and status cite each item (point 5)?
3. Shall `expand`, history, evidence and `discover` also state the session gaps (point 4)?

## 6. Changed files

| File | SHA-256 |
|---|---|
| `src/upms/README.md` | `9a829c6439d1cca43a908f60aa056a3368aa31dc6e43e235958e33d4c61537a0` |
| `src/upms/cli.py` | `08ceecd244f014e390fb898c5598b39a9a512bc1e28ac047b0b3d31a7649740d` |
| `src/upms/coordination.py` | `529a86879db03a434fed5515761396132baac678bfa2526c98744432e5271303` |
| `src/upms/deletion.py` | `87f4437d2321b39d7b3b67b2071cbc3ccd9614fc4337a708125bb6c4d0743110` |
| `src/upms/errors.py` | `d8dedbabc36025a5ae238c891680adda7b97aae6314f78b38d1806cdce357dc1` |
| `src/upms/history.py` | `851197754a04745e0a4c6798ec79ef283190fa763717640fcc37085a9aa91ef1` |
| `src/upms/overview.py` | `36d1045799a57fc1db56972bf9ad270a006ab5dee79f6fb997ca1d6da6795773` |
| `src/upms/reads.py` | `7f0b1a485bc5b6b39f112583671a5b668902d8833d3c3129def2367283dd6baa` |
| `src/upms/search.py` | `6a168e63845c6e9611e4922d863f5be22ba7006b8cfc61e3b06ec85c356a3314` |
| `tests/README.md` | `5620fe64ca0a2375fea43a8a7a1a2a195a2ac53b4b1640f4d3568918219cad77` |
| `tests/review_mutants.py` | `47b8f28de8f9a70bc99b34cb05beb408b7741054a4a3058a69341957212b0a6e` |
| `tests/test_increment11a_db.py` | `71161c1d185c7eaf8e526214c6d5c661b081888a5fbc0a755627890035305ffc` |
| `tests/test_increment11c_db.py` | `98608a6f3ed81ca1d6043f0e6421211548e1c1825d436c10101e6ab5d630fe9c` |
| `tests/test_increment11e_db.py` | `c8d847f001e81409bb23320f0d07e6d19d857df4d2f5d1eecbd4b3c210e12947` |
| `tests/test_increment11e_repair_db.py` | `96838156d8289ef3bf15f5fa09df6c33e2f1f65819aaed4a97518a401c11d9ae` |
| `tests/test_increment16c8d_db.py` | `1e284e665f2c8e61dc49a08951f00409d3f8ba9296e7126e7dffcb4ff22d2625` |
| `tests/test_overview.py` | `902dcbb86533b2bbd4a4697678213f81f1d7bbf3b4b6feb4b11b970c58c9264d` |
| `tests/test_p82.py` | `1ac2c8972cfd5171f411e8397ef32955f7562266fafcf541a6b051d2274c06c9` |
