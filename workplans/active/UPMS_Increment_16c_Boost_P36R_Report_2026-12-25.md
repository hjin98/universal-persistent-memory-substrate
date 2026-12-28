# Increment 16c, boost P36R: second round of the acceptance tests — 25 December 2026

Implementer's record. SSDP 7.2.1. Tree: a copy of the newest snapshot. In force: D4 0.85 and evidence 1.89 with Amendments 1 to 6, 8, 9 (draft 5) and 10 (draft 3). Amendment 11 is a candidate. No contract change, no migration. Independent review and owner acceptance remain open.

## 1. What needs a decision first

**SERIOUS CHALLENGE, SC-P36R-01 (D4 §14.2 and T16 (a) U4 disagree).** U4 has a branch "before the first start". In it, one operation has neither outcome nor decision. U4 expects that this operation is `restore_unresolved` and that its scope is closed.

- `upms restore` over a stopped instance must first write an archive of it (§14.4 step 1). To do so, it starts the instance (`restore_command._guard_stopped`).
- Amendment 8 says: "The next start whose schema check passes applies (a) to (d)". So this start decides the entry, here as `commit`.
- The replay then finds a recorded decision. Nothing is unresolved, no scope is closed, the correction has its effect and its text is listed as missing.

The two texts cannot both hold as the program is built. They do not say whether the command's own start may decide. I left the code alone. The test states U4 literally, in its own subtest, marked OPEN. **It fails today.** That is intended.

**Question 1.** May the start that only writes the archive decide an entry? If not, that start needs a mode that leaves entries undecided. If so, U4 needs another expectation for this branch.

**Question 2 (known, F-B11-05, Amendment 11).** Does the text of a replacement come back from the archive that the command wrote? U4 says yes. The program lists the text as missing. The test accepts either, marks it OPEN, and requires that the text is never both present and listed, nor neither. After the decision this must become one expectation.

## 2. Repairs

| Finding | What was wrong | What changed | What is checked now |
| --- | --- | --- | --- |
| F-B24-11 | A coordination record, a close and a key offer did not look for a waiting removal. They could go first | `coordination._write` makes the check of `capture.py` before it writes anything. If a removal waits, it rolls back, waits outside the lock and tries again | W-55's trajectory with two removals: a record, a close and a note have waited over a minute, and both removals still go first |
| F-B24-07 | The changed confirmation had already run before the race. A typed refusal could pass | Test only. Each allowance races a first confirmation and two repeats of an earlier one | At the ample allowance each producer must give its own answer: no refusal, its own identity, its own effects, its own result |
| F-B24-08 | **Product defect.** The rendering rows of `get_history` and `get_evidence` did not name the author | `history.py` names the author as the overview does | Author and status in JSON and in text. A private or a deleted rendering names no author |
| F-B24-09 | Outcome and manifest were not bound to the attempt | Test only | Busy: no manifest and no attempt. Late and killed: one new manifest each, of this input's size, with one failed attempt that names it |
| F-B24-10 | The U4 test took its expectation from the program's state | Test only, see section 3 | See section 3 |
| Mutant of a2 | `p36_reference_after_a_fork` failed by a missing import | The import is part of the mutant | It fails at the assertion on the source text |

No finding was wrong.

**One effect of the author.** The rows are longer. A continuation token of `get_history` or `get_evidence` that was issued before the upgrade is refused once with `history_changed`. The reader starts again at the first page.

## 3. U4

The expected entries, scopes and texts come from the fixture: the position of the redaction, the undecided entry, its scope, and the two new texts. They are fixed before the restore.

**In this process** (`U4RestoreAfterTheUpgrade`, runs here, passes). Both unresolved lists, the record's and the log's, are compared with the fixture's entry. So are the closed scope, its refusal, the missing texts, the notice in the history and the answer to the repeated request. The original and the deleted contents are gone from the store before the first start. "Unknown" keeps the instance closed, and contained after the acknowledgement.

**By the command** (`U4OverTheInstance`, needs Unix sockets). The branch before the first start now runs twice: with the archive that the command wrote, and with every copy of the replacement destroyed after that archive is written and before the replay. The branch after the decision expects both texts by position and identity.

**These two command tests have not run as they stand.** The sandbox refuses Unix sockets. I ran them with a scratch replacement of the connection: TCP on the loopback address, trust instead of peer login, and the restored instance in the test's own process instead of `upmsd`. The command itself ran as a real process. This is not evidence for the socket path.

**To run outside the sandbox:**

    python -W ignore -m unittest tests.test_upgrade_serving.U4OverTheInstance

Expected: `test_the_restore_command_over_the_upgraded_instance` passes. `test_the_restore_command_before_the_first_start` fails in exactly two subtests, both named "U4: the entry is unresolved and its scope is closed" (SC-P36R-01). Any other failure is new.

## 4. Runs

At most two test processes at once, nice 19.

| Module | Result |
| --- | --- |
| `test_coordination`, `test_lifecycle` | 20 and 24 (2 skipped), pass |
| `test_large_capture_db` | 37 (2 skipped), pass, at 1 MiB and not at the full 10 MiB |
| `test_increment16c8d_db`, `test_session_capture` | 30 and 39 (1 skipped), pass |
| `test_deletion`, `test_increment11e_db`, `test_increment16b_db`, `test_capture` | 51, 17, 24 and 27, pass |
| `test_increment10b_db` | 53, pass |
| `test_upgrade_serving` | 13 (4 skipped for want of Unix sockets), pass |
| `test_increment16c8c_db` | 36 (2 skipped), **1 failure**, F-P36R-01 below |
| `test_contained_restore_db` | 5, **1 failure**, the known F-P36-03 / F-B24-12, owned by another piece |
| U4 command tests over TCP (scratch) | 2 tests, the two expected subtest failures |

`review_mutants.py --check-anchors`: 2,858 definitions, 0 invalid.

**Mutants.** All 12 new `p36r_` mutants and the repaired one fail at the intended assertion: a record first, a close first, a first confirmation refused, no author in the history, none in the evidence, the author of a deleted and of a private rendering, a failure recorded for an earlier input, saturation recorded as an attempt, the original kept until a start, a missing text not listed, and a missing result not said. `p36_other_producers_overspend` still fails as intended. The last three also fail in the command test over TCP.

## 5. Findings

- **F-P36R-01, not repaired, outside this piece.** `test_T159_discover_over_the_seeded_environment_prefix_then_narrow_twice` fails: after indexing has caught up, `discover` counts 206 spans of unknown structure and the test expects 275. It fails with the same numbers when `coordination.py` and `history.py` are the ones of the snapshot. So this piece did not cause it. I did not look for the cause or decide whether test or product is wrong.
- **SC-P36R-01**, section 1.
- **The missing author** (F-B24-08) was a real defect. It is repaired.
- **Observation.** Rows of `get_history` for coordination records and events name no author. The brief covers rendering rows only.
- **Observation.** Suppression, session opening, a configuration change and a deletion preview do not look for a waiting removal either. W-55 speaks of saves. **Question 3:** does "removals always go before saves" include these?

## 6. Weak points

- The U4 command tests are untested over Unix sockets and with a real `upmsd`.
- "Unknown" and the undecided entry's closed scope are checked in this process only, not by the command.
- A coordination write has no promised end while removals keep coming. Amendment 10 says the same of a long save.
- W-37 checks the size that the manifest names, not a digest of the input.
- The original is checked as gone after the first start in the command test, and before it in the test in this process.

## 7. The four questions

- **Material findings,** also from tools: section 5. No other agents took part.
- **Realized results.** I produced and reviewed development test results on synthetic fixtures. Examined: the modules and mutants of section 4. Not examined: Unix sockets, a real `upmsd` after the command, full sizes (10 MiB, 100,000 records), the pilot corpus, production instances and the rest of the suite. Materiality: whether a result bears on a brief item or shows a wrong product state. No gate evidence was prepared.
- **Variants.** One product form of each repair. The mutants are deliberate defects, not candidates. Tests were changed after seeing results: about four earlier forms of the T17 fixture, one rewritten W-37 mutant and a moved W-37 subtest, and at least four forms of the U4 command test. One of those accepted either state of the undecided entry and passed. I withdrew it as sole check, because it hid SC-P36R-01. Selection was by the texts, not by a pass. Work before this piece is known only from its reports.
- **Recorded tensions with D1 and D2.** I made no judgment that relies on D1 or D2 authority and made no search of my own for such tensions. I read the search in the Sol review of P32 and P36, which reports no new conflict and names F-W26-01 (D1 §11, deletion markers) as open. I did not check it. External issues and other branches were not reached.

## 8. Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/coordination.py` | `d658d0b9033cf13fe2e35cd35017d0e7a244babbceff93d2c0dab833beaeb7e0` |
| `src/upms/history.py` | `5e491dae708ed0738f417a5608e5a3aaf06eb009006f35ae7c85d370b4786719` |
| `tests/README.md` | `1c2b1313326f8c5db64d4064c688aaf0a311f8411f1dac98a5fe265e9dc9d3d2` |
| `tests/review_mutants.py` | `d18c2f46aa7e1c0ecc63e5128b7f99ba21789de638049d1210bcc1b82da5e0f6` |
| `tests/test_increment16c8c_db.py` | `dbb19d470da41534f5014a6048b87443739c03d0f00c9f32a75e13f331917aa1` |
| `tests/test_increment16c8d_db.py` | `fd3852ab5c7ca9227d923330784aa59859d45c8348dfce8e64eefba66de75017` |
| `tests/test_large_capture_db.py` | `b19c7e9456322d83d1d88417173e0dffbc4ea9982c3bf6da168c02b7bd99b3f7` |
| `tests/test_upgrade_serving.py` | `de820320b3dbf6a6260a2503f60ca63c4fbbfd83711a35e8ddfdf9e93f13aff8` |
