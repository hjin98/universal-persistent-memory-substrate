# P72S · The last gaps of the removal rules · 27 December 2026

Governing SSDP version: none (no `protocol_version` is assigned), so the method of 7.2.1 applies. D4 implementation on the merged state F155 with the lead's repaired `tests/test_p65.py`. Author: Claude (Opus 5.6). This is a proposal for Codex's review; the author accepts nothing. In force: Amendments 1 to 23 and 25 to 28 of D4 0.85 with evidence 1.89. Input: the Codex review B68 (`UPMS_Increment_16c_Boost_P65B_P72R_Join_Sol_Review_2026-12-27.md`), findings F-B68-04 to -10, as far as the brief gives them to P72S.

No finding was rejected. F-B68-04 to -07 were reproduced first: the new tests ran against the source of F155 and failed there at the assertion meant for them (`DEV/logs/boost/P72S/base-*.log`). For F-B68-08 I listed the statements of a repeated request, and for F-B68-09 the outcomes of each case of U11; both confirm the review. That the replay of a tag correction was fenced as a removal I read in the code; it is shown by the planted fault, not by a run on F155.

## What was wrong and what changed

| Finding | Was | Now |
| --- | --- | --- |
| F-B68-04, stored material | A stored key offer, deletion preview or search plan was opened before the delivery registered. A removal was confirmed while the daemon held it (six ways in, all six reproduced) | One registration around the whole operation, in `Connection._dispatch`: `record_coordination`, `delete_preview`, `deletion_status` with `fresh_preview`, and `search` with `plan_ref` or `continuation_token`. It ends after the reply is formed. From there the send right covers the bytes |
| F-B68-04, index worker | The reader ended when `index_jobs` returned the key or the opened fields. The daemon still held them for its reply | `Daemon.serve` registers around the operation and the writing of the reply, and drops the reply before the reader ends |
| F-B68-05 | Any removal in a page's scopes built the page again | An attempt notes each key that it uses and what the key belongs to. A removal notes what it withdrew. The page is built again only if the two meet |
| F-B68-06 | A language-tag correction waited for no reader | It waits for readers that used an index key of the scope. That key alone opens the entries of the older analysis. Readers of text and of vectors are not waited for. The replay of a decided correction uses the same rule; before, it was fenced as a removal |
| F-B68-07, only `_check_index_lease` | A wrong SQL statement was told as `index_lease` | Lost means: no session, or a session that this program closed. An outage keeps its own answer. Everything else is raised as it is |
| F-B68-08 | The cut "delivery" hit the first lookup of a repeated deletion | The repeats are cut at the read of the stored result, which comes after the proof of rights and the matched decision. The earlier cut stays as a case of its own: the repeated deletion must answer the database refusal without phase fields, and the test checks which statement was cut |
| F-B68-09 | U11 accepted a run without outcomes and did not watch keys | U11 requires the whole report of the check, the exact items it opened, the exact outcome per target (none where the time ends before a target is reached) and the named part. The same check on changed bytes must give the other verdict. No key and no text is alive between items or at the end |
| F-B68-10 | Two pieces without effect | Removed: the outer attempt in `overview.py` and the second `fresh_preview` test in `deletion.py` |

Items 2 and 3 share one mechanism: `Attempt.used` against `Barrier.touched`. `Committer.reading` is now `Committer.holding` (the registration) plus the key check for one snapshot. The registration of a whole operation must not carry that check: a control in the middle of the operation would then refuse later keys that it has no reason to refuse.

**One existing test had to change its expected answer.** `test_ENC_1_i_a_reply_held_across_the_barrier_is_neither_installed_nor_used` holds a key inside `upmsd`, on its way to a worker, and wanted the removal confirmed on the worker's word alone. That was right under Amendment 4. Amendment 21 says: "Clearance covers the holder's entire affected custody", and its table of cases names "Daemon thread as holder | Registered without a lease; clears by its own discard". The test now wants `barrier_deadline_failed` while the daemon holds the key, and confirmation after the reply is gone. Its other checks are unchanged. **Codex should look at this reading.**

`test_p72r_a_page_opened_before_a_removal_is_built_again` demanded a rebuild after a removal of nothing. It is replaced by `test_p72s_only_a_removal_of_what_a_page_used_builds_it_again`: pages without the shared key stand (one build); pages with event lines, which the scope's shared hub key opens, are built twice and the hub key is unwrapped anew.

## Open and weak points

1. **Three previews are not covered.** `delete_confirm`, `cancel_deletion` and the re-issue of a restore can answer with a fresh preview. Between the logged step and the delivery it is held without a reader. A registration around them would make the removal wait for itself. These previews hold record identities, scopes and kinds, no text.
2. **The whole-operation registration covers all scopes.** The scope of a stored document is known only after it is opened. So a reloaded search delays removals in every scope of the tenant until it ends, and a removal can answer `barrier_deadline_failed` and stay pending until its retry. An ordinary search already does this for each scope it reads.
3. **`used` never shrinks.** A search that has dropped its postings still counts as their holder until it ends. This is late, never early.
4. **A tag correction can now fail its deadline** when a search or an E1 or E2 worker reply holds an index key. That is what the finding asks for.
5. **A worker that does not read its reply** keeps the reader until the write ends. The reply is small, so this needs a full socket buffer.
6. The watchdog stays out, as the brief says.
7. **Base tree.** My runs against F155 used its `src` directly. Bytecode files in `F155/src/upms/__pycache__` carry the time of one of those runs and may be mine. I changed no source there and left them.
8. Not touched, owned by others: F-B68-01 to -03, and the rest of F-B68-07.

## Measurements

Product lines (all lines of `src/upms/*.py`, against F155): +82 and −50, so **net +32**, comments, docstrings and blank lines included. This is above zero: the registration, the two notes of what was used and withdrawn, and the comparison are new. I found nothing more to remove without touching files of P55D or P68R.

## Runs

All runs used TCP on 127.0.0.1, nice 19, at most two processes, and the final product source. Logs: `DEV/logs/boost/P72S/full`.

| Module, run whole | Result |
| --- | --- |
| `test_deletion` | 89 OK |
| `test_lifecycle` | 28 OK, 2 skipped |
| `test_release` | 23 OK |
| `test_hidden_changes` | 50 OK |
| `test_overview` | 97 OK |
| `test_coordination` | 24 OK |
| `test_opening` | 29 OK, 1 skipped |
| `test_p65` | 12 OK |
| `test_backup` | 146 OK |
| `test_worker_leases_db` | 68 OK (second run; the first had the one failure described above) |
| `test_increment16c6b_db` | 22 OK |
| `test_increment16c_db` | 24 OK, 1 skipped |
| `test_daemon` | 36 OK, 4 skipped |
| `test_readers` | 12 OK (second run; in the first my new offer test had a wrong control) |
| `test_increment10b_db`, `test_increment11a_db` (not asked for) | 60 OK, 90 OK |
| `test_index` (not asked for) | 48, 3 failures, 1 skipped |

The three failures of `test_index` (`test_S1_...` in `Analyzer`) are older than this work: they fail in the same way on F155 (`missing "=" after "None" in connection info string`). I left them.

**To run outside the sandbox**, because they need Unix sockets or a bound process handle: the skipped classes of `test_daemon`, `test_lifecycle`, `test_opening` and `test_increment16c_db`. The serving loop changed, so those of `test_daemon` matter most.

## Planted faults

19 faults with the prefix `p72s_`; each one is found by its test at the intended assertion. 14 older faults whose lines or tests I touched were run again and are found too (log `mutants.log`). `join_a_closed_lease_ends_the_connection` fails with the raised database error instead of an assertion, as its description says. `c16c8b_overview_continuation_debit_lost` stops at a refused continuation, before the debit; without the fault the test passes.

`check-anchors`: 4215 definitions, 0 invalid. Re-anchored because their lines changed: `c13b_fence_unsent`, `c16c8b_overview_continuation_debit_lost`, `p66r_lost_lease_mislabeled`, `join_a_closed_lease_ends_the_connection`, `p72r_tag_correction_waits`, `p72r_page_used_again`, `p72r_every_barrier_rebuilds`. `p72r_offer_unregistered` is replaced by `p72s_offer_unregistered` (the registration) and `p72s_offer_key_unchecked` (the key check that the inner reader still gives).

## The four questions

- **Findings.** Those above. New ones of my own: the replay of a tag correction was fenced as a removal, and the ENC-1 test kept the reading of Amendment 4. No SERIOUS CHALLENGE.
- **Realized results.** Yes: synthetic test runs on local PostgreSQL clusters, listed above. Examined: the named modules and planted faults. Not examined: owner data, a production service, real providers, power loss, full-size performance, the full suite, the joined state with P74, P68R and P55D.
- **Variants.** One product design, in two forms with the same behaviour (a shorter second form after the first test run). The page test was changed twice after seeing results: its pages now have room for all rows, and its event line is an owner's entry, so that it does not depend on what the session read before. The late-reply test was changed after it failed, for the reason above. No held-out data exists; nothing was selected by a measured score.
- **Recorded tensions with D1 or D2.** I relied on no D1 or D2 text for a consequential judgment and made no search for tensions.

## Changed files (SHA-256)

| File | SHA-256 |
| --- | --- |
| `src/upms/committer.py` | `e8a55140c9b0733d6d93814ff36859e9622def1eb1a7254bd362076140d5db9b` |
| `src/upms/crypto.py` | `61df08a231c6209920c208a831e61221f6d6da935dae6c1b91fc46220c6cbef4` |
| `src/upms/daemon.py` | `ace719363bffe235f1b2a55bc443470690e2e214efc56228933337719661389a` |
| `src/upms/deletion.py` | `b0d458a584493561df54146af28bb85feb6cdc14f62519a5eec0f875bdc05732` |
| `src/upms/lifecycle.py` | `db0449ec335a0dd298797e517404cd2df7b1ccabdf2434cbb0ccad5317a151cd` |
| `src/upms/overview.py` | `339569472e9bbd058d2aedcc4e6a05c2ea6896bae9d1129f8b6b8a070f72870d` |
| `src/upms/release.py` | `76ee94ba12315f653f220dbf58cd3170bb9a0dc428fdbd02c753f1042c4d7cb6` |
| `src/upms/README.md` | `04287d1af9370c256b6ef26d1aa8a81c9d1c7c7692a31e7ac7b4e9d5fac3de54` |
| `tests/review_mutants.py` | `a37050c93d7e4894ce16bd41d28ff5c357fd495dfcc3030f744ac5ebf9283d19` |
| `tests/test_backup.py` | `4ba0ae3861c7c98fa3f5e907abbe4c32e731d0f4efb9874d00e57d5208caefb3` |
| `tests/test_hidden_changes.py` | `6f903ce3f4c12c75e3ca798ca470ce55eee3d7d40426d53ed5f12516c8e101e4` |
| `tests/test_p65.py` | `ced77f7f432ac0e3618e1869b5f9ed342b4bf6cb11d679abafc5d5bdf9911529` |
| `tests/test_readers.py` | `abc5eaff385ec34e8424cbcc3844166459d4efcf79c518746b3df0b3accce98e` |
| `tests/test_worker_leases_db.py` | `d4b17284fd31ba447abd2123c98f5ba599bc39f664f9949bf65a7d6ca1c606f1` |
