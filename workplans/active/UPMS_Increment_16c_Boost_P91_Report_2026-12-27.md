# Piece P91: what is still cut or left behind without a word

**Author:** Claude (AI, Opus 5.6). This is a builder's report. It accepts nothing. The outside review is still to come.
**Texts:** D4 0.86 with Amendment 1, evidence 1.90, core 6.35, annex 6.33, profile 0.61.
**Sources:** P87 report §4, P90 report §7, F-A2d-14 of the second review of Amendment 2, and F-CJ-01 (added while I worked).
**SSDP version:** none is named, so 7.2.1. No contract change, no schema step.

I tested each finding on the unchanged tree first. All are right: my tests of points 1, 2, 3 and 6 fail there (40 failures, 12 errors), and the store of point 4 was made with the real older code. Point 5 shows in the code.

**Two things need the owner's words:** the search hit in section 8 (still shows hidden identities), and the clearing of older offers in section 4 (it can clear more than the deleted record used).

**Changed after the hand-over (lead, Claude, 27 December 2026).** Section 4 (stores of earlier code) is taken out of the program again, with its tests and 16 planted faults. Reason: no store of earlier code was ever deployed, the project gives such stores no special treatment, and the clearing removed more than the deleted record used, which needs the owner's words (F-A2d-14). Section 4, finding (c) of section 8, the speed figures and the numbers and hashes of sections 7 and 9 therefore describe the state before this change. If a store made before D4 0.86 is ever to be kept, section 4 is the starting point; its code is kept outside the repository.

## 1. Recent events that are cut (built)

**Was wrong.** The text of an event in the overview and the context ends after 240 bytes. Nothing said so.
**Now.** Such a line has `value_truncated: true`, in the data and in the text, as a coordination value has. The mark is computed when the line is read, from the size of the event that the store keeps. So lines that older code stored get it too, and the version of the stored lines does not change. Page limits hold.
**Limit.** D4 has no sentence on this cut or its mark.

## 2. The basis records of a decision (built, with one sentence to propose)

**Was wrong.** `expand`, `get_evidence` and `get_history` neither showed them nor said so.
**Now.** `expand` (`excerpt`, `full`) and `get_history` (`full`) list `basis_records` in the order of the decision. A deleted one reads "input deleted" (§12.6). A hidden one is in no list and no count (§11.2). A listed one stands in the release record. An agent gets at most 8 and `basis_records_omitted`, the number of the rest; it can walk to them through the sources. A person gets all. `get_evidence` says for every decision, in the same words, that it does not list them and which call does.
**Proposed for D4 §10.8, row `get_evidence`:** "For a decision, name its readable basis records, or say in fixed words which read lists them."

## 3. `expand` of a checkpoint (built; F-CJ-01 and the older finding)

**Was wrong.** `expand` showed the references as they were written: also the identities of records that the reader may not read, and of deleted ones. The release named the checkpoint alone.
**Which rule wins.** §§7.2, 11.2 and 12.6 speak of what a reader may see. No sentence exempts `expand`.
**Now.** `expand` uses the projection that overview and history use, on all three layers, for a whole and for a cut checkpoint. Every page releases the checkpoint and all readable cited records, since the words "claimed by" rest on all of them. `item.checkpoint` now also has the `status` text of a work entry, as the text part had before.
**One older expectation changed:** `test_checkpoint_expand_all_layers_attribution_and_opaque_watermark` asked that the release name the checkpoint alone. It now asks for the readable evidence too (§13.1).

**A second defect in the same place, repaired.** A release right covered only the scope that was shown. If a checkpoint cites a readable record of another scope, the whole L1 overview was refused with `release_unavailable`. This was so before my work. The same would have hit `expand` of a decision after point 2. The right now covers the reader's readable scopes in these two reads and in `expand` of a checkpoint, as in L0 and history. Price: a barrier in another readable scope can delay these reads.

## 4. Rests in stores of earlier code (built)

**Offers.** An offer that was used before P90 names no record. I made such a store with the older code itself (the coordination, purge and result code of the tree P88.base): after the deletion of record and key the status said `complete`, and the label was still there. With the new code the status says `pending`, the clearing runs, and then the status says `complete` and the label is gone.

- The store does not say which write used an older offer. So a deletion clears each older offer that the **same person** got for the **same scope** **before** the deleted record was written, and each one that lists a record of a deleted key.
- At its start the new build does this for all earlier deletions: at most 1,024 offers at each tick. It goes on after a stop. It waits for an archive that is being made. It starts again after a restore of an old archive (tested with a real archive).
- `result_records` is `pending` as long as such an offer is left.

**This clears too much, on purpose.** An older offer of the same person and scope that another record used goes too. Lost is only the stored copy of an old reply. The key, its label and all records stay. An older offer that is still unused must be asked for again. The review (F-A2d-14) says for search plans that such clearing needs authority. **Proposed for D4 §6.2:** "If a key offer of an earlier build does not say which write used it, a deletion clears every such offer that the same person received for the same scope before the deleted record." If the owner refuses this, only the word `pending` is honest, and it would stay for good.

**Plain task names.** Release rows are never changed (no such right in the database), so they cannot be cleared. The status of a deletion now lists "task names in the clear in release and allowance rows of an earlier build" among its retained exceptions, if the store has any. The names themselves are not shown. **Proposed, if they shall go:** a schema step that replaces `task:…` in both tables by the keyed form, and in D4 §12.6: "Plain task names of an earlier build are replaced by their keyed form at the upgrade."

**Weak points.** An archive that was cut between an old deletion and the clearing still holds the label; the status of that old deletion does not know it. An offer that no write used and no deletion reaches keeps its text (P90, finding a). For some seconds after a start the surface can be `pending` while the state above it is `complete`.

## 5. The protection statement before a restore from a base backup (built)

**Was wrong.** The archive restore shows it since P90. The physical one did not (core §12.7: "before every restore").
**Now.** Before a base backup replaces an instance, the command prints `{"protection": …}` for that instance, or says that it cannot be read, and goes on. It starts only the database of the stopped instance, reads, and stops it. It does not start the instance, because that would settle its log, and the restore asks the owner about this log. The database sends no WAL to the archive meanwhile and keeps what waits there. If the database does not stop again, the restore is refused.
**Not shown:** in a promotion after the loss of a node or a site, and in a restore to a new place. No instance is there whose statement could be read.
**Weak points.** The start of a damaged database replays its WAL, so it writes to the old files, as the archive restore does already. A start that does not end costs up to a minute. The real path needs Unix sockets and has **not** run (section 7).

## 6. The key in a hit of `get_context` (built)

**Was wrong.** A hit on a coordination record did not say what the record is about.
**Now.** It has the public `key`, in data and text, as search has since P90. The key's revision stands in the release. The page keeps its 1,500 tokens: 1,360 to 1,373 with the longest key of Chinese characters. A hit that no page holds with its key names it by `key_id`, as the short form of a line does.

## 7. Tests, planted faults, runs

`tests/test_p91.py` is new: 29 tests that take their expected results from the texts. 28 pass. One **fails on purpose**: `test_p91_open_a_search_hit_shows_no_such_identity` (section 8, a).

**Planted faults.** 49 new ones (`p91_`), each caught by an assertion of its test. The first run left 4 of them alive and 8 more ended in an error instead of an assertion. I tightened the tests and ran these 12 again. The new test text was wrong once too: the text of `get_history` is JSON, not a sentence. The product was right. Seven older faults got a new anchor with the same meaning, because the line that they change has moved: `c12_checkpoint_public_raw_watermark`, `c16c6c_r2_h1_anc_purge_deletes_edge`, `c16c8b_ignore_live_archive_pin`, `c8b_cut_reported_complete`, `p18_no_locator`, `p32r3_cached_again_until_it_expires`, `p45r_status_takes_work_lock`. These and three checkpoint faults of P87 are caught. Anchor check: 4,741 definitions, 0 invalid.

**Suites in the sandbox**, last run of each, with the final product code unless a remark says otherwise:

| Module (`tests.`) | Result |
|---|---|
| `test_archive_ops` | 43 tests: OK |
| `test_backup` | 148 tests: OK |
| `test_backup_work` | 72 tests: OK, 1 skipped |
| `test_bulk_delay_db` | 15 tests: OK |
| `test_cli` | 14 tests: OK, 8 skipped (*) |
| `test_contained_restore_db` | 17 tests: OK |
| `test_coordination` | 24 tests: OK |
| `test_daemon` | 37 tests: OK, 4 skipped |
| `test_deletion` | 99 tests: OK |
| `test_gateb_routing` | 71 tests: OK (*) |
| `test_hidden_changes` | 55 tests: OK |
| `test_increment10b_db` | 61 tests: OK (*) |
| `test_increment11a_db` | 91 tests: 1 failure, the test below |
| `test_increment11c_db` | 42 tests: OK (*) |
| `test_increment11e_db` | 19 tests: OK |
| `test_increment11e_repair2_db` | 11 tests: OK (*) |
| `test_increment11e_repair3_db` | 6 tests: OK (*) |
| `test_increment11e_repair_db` | 19 tests: OK |
| `test_increment16b_db` | 25 tests: OK |
| `test_increment16c6a_db` | 84 tests: OK |
| `test_increment16c6c_db` | 85 tests: 2 errors (Unix sockets), 23 skipped |
| `test_increment16c7_db` | 22 tests: OK |
| `test_increment16c8c_db` | 79 tests: OK, 2 skipped |
| `test_increment16c8d_db` | 30 tests: OK |
| `test_increment16c8e_db` | 21 tests: OK, 8 skipped |
| `test_lifecycle` | 35 tests: OK, 2 skipped |
| `test_long_text_index_db` | 41 tests: OK, 2 skipped (*) |
| `test_overview` | 100 tests: OK |
| `test_overview_replay_db` | 2 tests: OK |
| `test_p87` | 15 tests: OK, 1 skipped |
| `test_p90` | 16 tests: OK |
| `test_p91` | 29 tests: 1 failure, on purpose |
| `test_replica` | 97 tests: OK, 54 skipped |
| `test_restore` | 63 tests: OK (*) |
| `test_restore_assembly` | 72 tests: OK, 34 skipped |
| `test_search_waiting_db` | 72 tests: OK, 1 skipped |
| `test_session_capture` | 55 tests: OK, 1 skipped |
| `test_skeleton` | 41 tests: OK, 1 skipped |
| `test_upgrade_serving` | 17 tests: OK, 5 skipped |

(*) Ran, or began, before the last product change, one condition in `deletion.py` (which recorded surface the status looks at). Not repeated.

**One test fails now and then, also without my change:** `OwnerD187.test_D187R_2_only_a_terminal_windows_last_page_offers_the_reissue` in `test_increment11a_db`. In 12 runs in turn it failed 7 times on the unchanged tree and 6 times on mine. The test freezes one clock, but a part of the search still has its real time limit of at most 0.2 s, and its first search after the build can miss it. That is my reading of the output, not proved. I left the test alone. An earlier run of the module on this tree, before the last changes, passed.

**Found by a run and repaired:** `test_replica` failed at first, because the new status code read a field that a test row does not have. The status now looks at the recorded surface.

**Must run outside the sandbox (Unix sockets):**

- `tests.test_restore_assembly`, above all `PhysicalCorruptionCut` (its test `test_T13d_g_X18…` now also asks for the statement before the question about the log), the `PhysicalCut…` classes, `RetainedPhysicalRestore`, `PhysicalAppendWindow` and `TerminalPhysical`;
- `tests.test_replica`, `tests.test_cli.OwnerCLI`, `tests.test_increment16c6c_db.RoundTwoMirror`, and the skipped tests of the modules in the table.

Until `PhysicalCorruptionCut` has run, point 5 is checked with stand-ins for the start and stop of the database only.

## 8. Findings, limits and open points

**Material findings.**

- **(a) Must, not repaired: a search hit on a checkpoint shows hidden and deleted identities.** The excerpt is cut from the stored document. A search for the identity of a checkpoint returned `{"artifact_refs":["…","…` with the identity of a record that the reader may not read (agent and owner). The same excerpt code serves the hits of `get_context`. Its place in the stored bytes is cited and released, so the words cannot simply be taken out. Read only, not tested: once a checkpoint is indexed, a search for a hidden identity could also find the checkpoint that cites it. **Proposed for D4 §10.8:** "A search or context hit on a checkpoint gives its excerpt from the projection of §12.2 and cites the whole revision. Identities in its reference lists that the reader may not read take no part in the match." The test `test_p91_open_a_search_hit_shows_no_such_identity` **fails on purpose**.
- (b) The L1 overview was refused because of a cited record of another scope (repaired, section 3).
- (c) Older offers and plain task names (section 4). The words for both are the owner's.
- (d) Should: `authority_basis_ref` of a decision is shown as its author wrote it. If the author put the identity of a record there, a reader without rights to that record sees it. The README calls the field an opaque reference; D4 gives no rule. I did not touch it.
- (e) Small: history says "claimed by" from the readable evidence but does not name that evidence in its release.
- (f) `checkpoint.latest` shows a checkpoint without the projection. Only tests call it.

Discover, both overviews, context lines, evidence and history show no such identity (tested). I judge none of these to be a SERIOUS CHALLENGE; (a) needs a sentence of D4 before it is built.

**Null envelope.** Examined: the seven points above, for an agent and the owner, with hidden, deleted and readable records, one and two scopes, one real archive with its restore, one store of the older code. Not examined: a store with a live replica, the real restore from a base backup, a search over indexed checkpoints, large real stores, the effect of longer answers on agents. No scientific result was produced.

**Speed.** With 20,001 offers of one person the search for older offers takes 88 to 92 ms, and 76 to 80 ms when all are cleared (three runs each, one machine under load, no processor time taken). It runs at each status of a finished deletion.

**Variants.** The bound of the basis list: 2 (16 as a value of its own, then the existing 8), criterion: the token size of the page and no new constant. The match of older offers: 3 (by session, by the scope of the release row, by the scope of the offer's key), criterion: tests derived from §12.6 and DL1; the first two cleared wrongly or unevenly. Lineage: all mine, one after the other; no earlier search is known to me. One variant for the rest.

**Accepted D1/D2 authority.** No judgment here rests on it. The size of the context page follows D4 §10.10. I made no search for recorded tensions of D1 or D2.

## 9. Changed files

| File | SHA-256 |
|---|---|
| `src/upms/README.md` | `c943d54dc7031a18b376ea0e5a94d9690ca05b99c467c0eb43fc4fdac7eae640` |
| `src/upms/coordination.py` | `82f4ef48a6e00b287b74d60351b3fd309eff688edc36809bfad2ac06cc8a3751` |
| `src/upms/deletion.py` | `066f8cc52c9a056a8da060239583bcb1f2588f504cab1138983fe0576a3ce6f2` |
| `src/upms/history.py` | `374a0cd5b1d2a55ce73f153f5e2e90f72a8796367c72065ee2169a97237d5a86` |
| `src/upms/overview.py` | `ecac34845308b92f819f90de248c4cef0f87f173b8966fd0357e203cba9612df` |
| `src/upms/physical_restore.py` | `08fca8d8c81b784cda34fc8b178ec00a3e911afb369a56603b241ba3c2f20306` |
| `src/upms/purge.py` | `ac85b23715769730acd471b976c22acff9bade782b7b1f98f95e93419925e579` |
| `src/upms/reads.py` | `8ef0befd6d1d07b4398ce768fc3f5cb11d76b72e0ed92acc4c9e870bdffcfb56` |
| `src/upms/search.py` | `a073703cf0b2a37b37306126a46653191266fb4282bf568b130ddcf359eb4afb` |
| `tests/review_mutants.py` | `72cbae560f2adaecab57bf9c05fdd7276dc69f81ab17425a840c985a890cf365` |
| `tests/test_p91.py` | `6ea492e22da4dbdcf982816ee3e0f77670f087f5d3dbfacad22f3c86b80fc0d5` |
| `tests/test_restore_assembly.py` | `6d6ba2c3ebdb911a8d4e6b3eca5d3c2e383eb27de26a648bbbd7eb1ea6394d91` |
| `tests/test_session_capture.py` | `0d30bba499a2eb99b3c38c8eb5e29550846d81da0b4f78b05e7f9c44b420dfd3` |
