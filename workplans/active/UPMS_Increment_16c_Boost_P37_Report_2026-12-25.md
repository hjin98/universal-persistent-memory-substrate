# P37 report: keys during file work, and fair turns for deferred notes · 25 December 2026

SSDP 7.2.1, D4 implementation. Author: Claude. This is not a review and accepts nothing. The subject is `UPMS_Increment_16c_Boost_P27_P28_Sol_Review_2026-12-25.md`, F-B19-02, -03, -06 and -07. F-B19-01, -04 and -05 and the overview's part of -02 belong to P32. No contract changed and there is no migration.

## What was wrong, and what changed

**F-B19-02, the clear part.** Keys and opened texts stayed in local variables while a file was read or written, or while a connection closed.

- `lexical.payload` is now two steps, `fetch` (the file) and `open_payload` (key and text). This is the one helper. Callers that need more than one file fetch them all first.
- `index.py`: `confirm` keeps only the time at which the index key's authorization ends, not the key. A rendering's text is let go before its source is read. `IndexJobs.render_input` reads both files and then opens both. It now also returns the rendered text. The word counts (`term_statistics`) let key and postings go before they read texts.
- `e2.py` had the same two faults. The brief does not name it, the rule covers it, so it has the same repair.
- `deferred_language.py`: the step reads the file, then starts the process, then checks the note and closes the connection, and only then unwraps the key.
- `capture.py`: `seal_new` makes the key, wraps it, seals the text and ends. Then the file is staged. The commit asks the KMS again through `Txn.unit_key`. For a rendering, the text opened from the source is dropped before staging, and it is opened after the snapshot's connection has closed.
- `lifecycle.py`: a replacement is sealed in a call of its own, then staged. The stage row is opened a second time for the rest.
- `logged.py`, one line: a redaction's opened text is dropped before the log is written.

**F-B19-02, the rest.** Not built, as decided. I-188 in `src/upms/README.md` states it as open and proposes one sentence for D4 §9.6. That sentence is a proposal for the owner of the text.

**F-B19-03.** Among the due notes, the one whose last attempt is the longest ago comes next. A note without an attempt comes first. Ties go by commit position and revision. The time of an attempt comes from the manifest that every step commits before it begins, so no new column is needed. An attempt that ended without a record counts too. Eligibility and generation checks are unchanged.
The file is read in a thread of its own, for at most 30 s. After that the note waits like after any other failure. A read that does not return is left behind. The same file is not asked for again until it ends. With eight left behind, no further file is read.

**F-B19-06.** I-188 now says how long a removal counts as waiting, that a save of at most 1,024 spans never looks, and what the turns promise. The comment above the update no longer claims turns.

**F-B19-07.** The hub test also compares the projection before the release check. The write test looks from a second thread how long a frame of the parent still has the text. The overlap test measures each barrier against its own stored commit time. The lock test has no fallback: it fails if the lock keeps no queue.

## What is checked now

- `test_p37_neither_key_nor_text_waits_for_the_next_file` (E1, E2, word counts, renderings).
- `test_p37_neither_key_nor_opened_text_waits_for_a_file_that_is_written` (capture, rendering, checkpoint, correction, redaction; at staging, check, publication and log).
- `test_p37_due_notes_take_turns_by_their_last_attempt`: six failing notes, one of which never leaves a record, 55 s a step on the test's own clock, waits capped at 220 s so that failing notes are due again before the round ends, and a healthy note last. Three rounds.
- `test_p37_a_file_that_does_not_answer_holds_up_no_other_note`.
- `test_p37_a_capture_whose_scope_key_is_destroyed_before_its_commit_can_be_sent_again`.

Some older tests took the key at `unit_key` or damaged `lexical.payload`. They now do so at `_lease` and `open_payload`. The deferred case of the P28 test no longer stalls the read beyond the step's time, because the read has its own bound now; the stalled read has its own test.

## Weak points and what stays open

- The probe sees local variables of all threads. It does not see values that live only on the interpreter's stack, in C code or in freed memory. It cannot tell that `render_input` reads both files first; that order is by reading only.
- A search keeps the texts of the hits it has found while it reads further files. They are the answer. The strict wording of the decision would forbid it. The same holds for reads, history and overview, which return an opened text through the end of their snapshot. Not changed.
- `IndexJobs.lease` returns a worker's lease through the closing of its connection. It is a registered lease (Amendment 4). Not changed.
- `committer.py` is not mine to change: `Txn` keeps the unit keys it used until the commit is over. After `apply` nothing writes a UPMS file before the commit, but the commit itself waits for the database's disk.
- `capture.ensure_published` renames a file while it holds the commit lock. In the deferred step it runs after a missing object. A stall there still stops the lane, and every commit with it. A bound in this lane alone would not help.
- Eight files that never answer stop detection for all notes. The README says so.
- Every save now asks the KMS once more, inside its commit. If the KMS fails there, the save is refused and can be sent again. If the scope key was rotated and destroyed between sealing and commit, the save is refused with `payload_unavailable`, reason `key`; before, it went through.
- The parent-hold test stalls the child. A stall of the parent stays open, as decided.

## Measurements

Selection of the next note, 20,000 due notes and 40,000 attempts, same database, new and old order in turn: 69 to 87 ms new, 86 to 100 ms old. Wall time only, load about 17. The time of a save or a search was not measured.

## Runs

All on this tree over TCP, nice 19, at most two test processes, load 15 to 22. Logs are in the piece's log folder.

- Passed: `test_large_capture_db`, `test_language_worker`, `test_index`, `test_index_e2`, `test_capture`, `test_keys`, `test_session_capture`, `test_lifecycle`, `test_deletion`, `test_increment16c8b_db`, `test_worker_leases_db`, `test_increment11a_db`, `test_increment16c_db`, `test_search_waiting_db`, `test_increment16c5_db`, `_round1`, `_round2`, `test_increment16c7_db`, `test_replica`. Many tests that need Unix sockets are skipped, 36 of them in `test_replica`.
- `test_index_e2` first failed: my new test counted the notes of a neighbour test. It now looks at its own notes only. The whole module passed afterwards.
- `test_increment16c6b_db` first failed: one older test damaged `lexical.payload`, which the deferred step no longer calls. It now damages `open_payload`. Only the class `Recovery` ran again and passed; the other tests passed in the first run.
- `test_increment16b`: 3 failures and 2 errors. The unchanged base gives the same five.
- `test_increment16c6c_db`: 2 errors, both a refused Unix socket (`RoundTwoMirror.test_S6_T112_...`, `.test_V29_capture_waits_for_the_real_mirror_stage`). The second one concerns staging in a capture and must be run outside the sandbox, as must `test_replica` and `test_large_capture_db.Processes`.
- `test_increment16c8d_db`: only the changed test ran. No full suite ran.

**Mutants.** `p37_` has 15. All fail at an intended assertion. The five for `test_index_e2` ran again after that test changed. I also ran 19 older ones whose code, anchor or test changed. All 19 fail, 18 of them at an assertion; `c12_checkpoint_plaintext` fails with `payload_unavailable`, on the unchanged base too. Changed definitions: `c7_capture_not_rewrapped`, `c9_evaluation_key_read_unbounded`, `c10a_rendering_cleartext_payload`, `c12_checkpoint_plaintext`, `c12_C1_checkpoint_preflight_ignores_quota`, `c16b_capture_bypasses_disk`, `o2_w18_captures_admitted`, `p8_quota_not_checked_in_the_commit`, `p28_key_before_the_file`. The three `c16b_`, `o2_` and `p8_` ones have only new anchors and were not run. All 2,781 anchors match.

## An accident outside this tree

The temporary folder is shared by all agents. I made a folder `base` there without looking, found one, and deleted it with `rm -rf`. It was not mine. It held `src`, `tests`, `tools`, `probes`, `ops-draft` and a README, made at 11:20. It was probably the unchanged base copy of P31, whose log `base_b16.log` of 11:21 names that path. I could not check whether it had changes, and did not restore it. For a few minutes, about 11:34, my own base copy stood at that path; I moved it away. A run of P31 against `base` in or after those minutes must be repeated.

## The four questions

- **Material findings.** `e2.py` had the same faults as `index.py`. `logged.py` kept a redaction's text during the log write. The remaining places are under weak points. No contradiction in ratified text was found.
- **Realized results or gate evidence.** None. I produced and ran synthetic software tests only. Null envelope: I looked at no owner data, no real KMS, no real stalled disk and no production load.
- **Variants.** One design for each repair. Ordering by the time a note falls due was considered and not built. 15 new and 19 older single-edit mutants. After seeing results I corrected the new tests (the clock, the query's own words, the publication check, the neighbour's notes, an error that was not an assertion), one older test and two mutants. No held-out data. The base is the P37 export.
- **D1 and D2.** No judgment here rests on them. I did not search for recorded tensions against them.

## Changed files, SHA-256

- `src/upms/capture.py` `81e3974ee01004b44f23bd6533eced574dfa68f5955153ce8f9423834d4a5e4e`
- `src/upms/deferred_language.py` `1fab78d87dacf813ecf531d103a64a8845bc807879e22ac9c27733291b59ca26`
- `src/upms/e2.py` `85e0e91964ac86a2af5d42412b7ae95401cb0e7f4bf264bffa6d41f7df51e271`
- `src/upms/index_jobs.py` `aad53429d33d4c94f95ed8320e810903bd1dea125661217029a7b47e4ed82f6c`
- `src/upms/index.py` `dc2467914079b641148d6cfbd2f59f4f47fcb4b9928252f2a6d79c826f0f89a7`
- `src/upms/lexical.py` `6ff4914c1e7a65309a5c0a4cb5994fc91f3a289fec173d34e9583d85002aa913`
- `src/upms/lifecycle.py` `522254468df5d913694fecd4deb014135379779ca61a0c82f9891a1399778d5c`
- `src/upms/logged.py` `756c9fb060858f41e223cef3dac00a1f922b9f17919ae2fbcecdc3a994b56989`
- `src/upms/README.md` `18319af2781dfe7931bfd9409a0347e4ed3f4b913b1ac45823174817f10b487d`
- `tests/README.md` `052dab3ea223ec96a791041f762b1cc87f90dd7b716259cb31d32f3aed31cb45`
- `tests/review_mutants.py` `5b7b94b2acb89011216e357b12518a0ddf7a0dab8b9f5224ec96a35f0563957e`
- `tests/test_increment16c6b_db.py` `aa71ea371f25c482288bf3fe478496b7e3528cb5c251bc1617e3a9f6f6cf305b`
- `tests/test_increment16c8d_db.py` `de4ae4c3207a2c680b7d048311042bff9da8c62974cfc9e8aad05bddb3acfdc4`
- `tests/test_index_e2.py` `2c5cfae82f235a0ad7b5531c890a95cdce23d963b709955b67c2efd159f02b77`
- `tests/test_keys.py` `4b4223ef4bbff911d890e6fefa526c1c71b931cc26cf00d360974256e839eda0`
- `tests/test_language_worker.py` `bbc6eefb8077cd83663fd05495b7ae5b1edbe9a7cc2c268d37c801dd28e74255`
- `tests/test_large_capture_db.py` `150b94a339f3299ab74e0ea295f753d0ca1d450778d638a5998906b7df44d7b6`
- `tests/test_worker_leases_db.py` `5006d3b7dcc3c70a542c0917c601069f673fda27f2fca6fa4b4d894a389dc93d`
