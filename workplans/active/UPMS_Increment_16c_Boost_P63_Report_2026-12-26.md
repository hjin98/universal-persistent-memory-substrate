# Report on piece P63 (small repairs after review B61)

26 December 2026 · SSDP 7.2.1 (no `protocol_version` assigned) · D4 · base F126 · by Claude (AI, Opus 5.6). Not independently reviewed.
Review: `UPMS_Increment_16c_Boost_T145W_P49U_P33R6_P57_Sol_Review_2026-12-26.md` (B61). Texts read: D4 0.85 and evidence 1.89 with their amendments, core 6.34 §7.3.

**Result:** F-B61-07, -10, -14 and the asked half of -08 are repaired. **F-B61-11 is stopped, as the order says: the accepted words forbid the narrow acknowledgement.** `logged.py` is unchanged. No migration.

## 1. F-B61-11: stopped. It needs the owner's word

**The sentences that forbid it.**
- D4 §14.2, "The refusal" (Amendment 14, D-226): "**Apply current authorization and the post-restore admission gate before disclosing any phase or result.**"
- Evidence W-66 (same amendment): "**Withdraw the operation right on a matching retry while retaining read access and require neither phase nor result disclosure.**"
- D4 §6.2 (Amendment 13, D-225): "A retry follows the same binding and delivers the recorded result if available and authorized [...]. Recheck authority before any new effect or disclosure."

**Why they cover this case.**
- The right for `set_permissions` is `manage` (core §7.3.3 and its table of operations). D4 §7.1 evaluates rights by the permission entries. An owner without `manage` keeps only `read` on own records.
- D4 §7.3 says who may ask ("from the owner by direct entry only"). It gives ownership alone no right to a reply.
- A keyword search of all 25 ratified files found the same rule in Amendments 13, 14 and 16.
- No text has an exception for a request that itself removed the right.

**What the code does today** (`probe-rights.txt`, F126's `logged.py`):

| Request of the owner | Reply | Under the words above |
| --- | --- | --- |
| Pending; `manage` then withdrawn separately; retry | `recovery_log_unavailable` with `pending` and the request ID | **Discloses a phase. Not allowed** |
| The request that removes `manage`, first reply | `committed` | Not allowed either, if read strictly |
| The same, identical retry | `forbidden` (`not_found_or_unauthorized` if no right is left) | Allowed |
| A new request that takes `manage` back | `void` | The owner cannot undo the change this way |

The first two rows come from the lead's repair in F121 (`authorize_reply`). They stay open in this tree. I did not narrow them: the narrow form is the exception that the words forbid.

**The last row matters for the decision.** RETRY-1 (e) expects "Restore that right. Require the original result". An owner who gave up `manage` has no ordinary command for that, so a lost first reply stays lost.

**Proposed sentence for the owner (not ratified):** "The authenticated and committed `set_permissions` request that itself removed the owner's `manage` right is still acknowledged to that owner, on its first reply and on an identical retry, after the same fence and restore checks. Every other phase and request needs the current right."

**If yes,** one check serves both paths, `_authorize_reply` and `_stored`. It passes without `manage` only if all of these hold: the caller owns the scope; the row of this binding is `committed`; the entry is authenticated; the entry's own list gives the owner no `manage`; and its revision is still the current one. The four tests that the order names belong to it.
**If no,** take `authorize_reply` out again. `test_W18_two_gib_allocation_refuses_nonessential_ingestion_at_once` then needs another expectation, since it asks for `committed` on such a first reply.

## 2. What changed

- **F-B61-07, the exit that won** (`worker.py`). The supervisor read the first line in the child's pipe, sometimes before the child had ended. It now waits for the exit first, then takes the first line that fits the exit status: a deadline line for 124, a revocation line for 125. The time comes from the same line. This also covers the reverse case.
- **F-B61-14, a foreign archive's wrapper** (`keys.py`). `inventory_copies` names a wrapper only for an archive of the present history, now for every kind of key. Otherwise the wrapper is `null`.
- **F-B61-08, the asked half** (`restore.py`, `_reissued_fence`). The row under the allocated identity counts only if its operation is the old request's. For a deletion, either deletion operation counts, as in `LoggedOperations._reissued`.
- **F-B61-10, tests only.** W-57 now compares, for all three notes, the selected bytes, the span and the exact-route facts that the real search returns.
- `src/upms/README.md`, I-50: one sentence on the limit of -08.

**An older test changed its expectation.** `test_p33r4_W54_the_supervisor_takes_one_true_report_from_each_child` asked for the revocation reason after an exit with 124. That was the defect. It now asks for the deadline and its time. Its damaged lines carry a revocation reason, so that the damage is what rejects them. One fixture in `test_p33r5_W54_a_child_ends_in_its_own_time` now exits with 124, which fits the line it writes.

## 3. What stays open

- **-08, a receipt that does not name its child.** A repair would add `reissue_request` from the resolution's log entry to the receipt that `restore._recreate_row` writes for a committed `restore_resolution`. `open_result` returns the receipt's fields, so `_reissued_fence` would find it without more code. §14.4 step 3 lets a receipt hold "the identities it names". No migration is needed, but receipts written before stay without it. An intact result can still take longer to open than the deadline allows. Only a copy of the identity outside the sealed result would close that.
- **-08, the ordinary path.** `_reissue_entry` also finds the child by principal and identity alone, not by its kind. I read this and did not run it. It was not in the order.
- **-08, deletions.** The branch for the two deletion operations has no test of its own.
- **-07, two revocation threads.** Both end the child with 125 and can name different reasons. The first line is told. Nothing in the exit says which thread won.
- **-07, an exit with 125 and no readable line** is still told as `lease_deadline`, with an unknown time. This is older behavior, and an existing test asks for it.

## 4. Runs (at most two processes, `nice -n 19`, PostgreSQL over TCP)

| Run | Result |
| --- | --- |
| Changed tests against F126's code | -07, -08 and -14 fail at the intended assertion. W-57 passes, as expected: only the test was too weak |
| `test_logged`, `test_p47`, `test_keys`, `test_archive_custody`, `test_restore`, `test_worker_leases_db` | Pass |
| `test_increment16c5_round1` (changed here) | Passes, 2 skipped |
| `test_increment16c8a_db` | 46 tests: 1 error, 5 skipped. The error is the sandbox: it refuses the Unix socket of `RetiredNamesMirror.test_S6_offsite_authenticated_log_excludes_names_from_purged_frame` |
| `test_increment16c8c_db` (exit reports in the status) | 78 tests: **1 failure**, 2 skipped. See below |

**The failure is in `test_X21_reused_hub_lines_yield_before_any_hit_when_the_measured_page_overflows`.** Its fixture uses random words, and its precondition has no margin ("379 not greater than 379"). Alone, it failed in 5 of 14 runs here and in 2 of 14 runs with F126's code, with the same message on both. Two of the five failures here had another form (line 869, sizes `[1379]` and `[1375]`), which F126 did not show in its 14 runs. In three passing runs with counters, the test called none of the three changed functions. I conclude that it is an older, random failure of the test, and left it alone. The counts are too small to compare the two rates.

**To run outside the sandbox (Unix sockets):** the test named above; `DaemonFencing` and `CrashStorage` in `test_increment16c8a_db`; `QueueProcesses` and `StoppedDaemon` in `test_increment16c8c_db`; `PhysicalCustody` and `PhysicalRetry` in `test_increment16c5_round1`.

Logs: `.dev/logs/boost/P63`.

**Mutants.** Nine new ones (`p63_`), each run, each fails at an intended assertion. Eight older ones that touch the same lines were run again and fail too. The anchor of `p33r4_two_reports_none` follows the new line. Anchor check: 3,840 definitions, 0 invalid.

## 5. The four questions

- **Findings.** Section 1: the accepted text forbids the acknowledgement, the code already discloses a phase that it should not, and the owner cannot take `manage` back. Section 3 has the smaller ones. No SERIOUS CHALLENGE: the text is clear, but the owner may want the exception. No agents ran.
- **Realized results.** Only synthetic engineering tests; no scientific result and no gate evidence. Examined: the modules above on disposable databases. Not examined: the full suite, tests that need Unix sockets, a real two-thread race in a live worker, a real second restore for -08, real data and timing.
- **Variants.** One product design for each repair. The random test of section 4 was run 15 times here and 14 times with F126's code, and three more times with counters; all are reported. Two forms of the operation check in `_reissued_fence` differ only in how the identity is passed. Expectations of two tests were completed after a first run: the reasons of two damaged reports, and the field names of the search facts. The selection criterion was the texts and the review. No held-out data. Earlier history of F126 is not counted.
- **D1/D2 authority.** None was relied on for a consequential judgment. For -11, I searched D4 0.85, evidence 1.89, Amendments 13 and 14 and core §7.3, and by keyword all 25 ratified files of D4, evidence and the core's amendment. No exception and no recorded tension with D1 or D2 turned up. I did not read the other amendments in full, or any private decision.

## 6. Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/keys.py` | `4f9ec784a0f0cf99b6f06467bcfd490a781a242584e9c48fe8c818755eac99bf` |
| `src/upms/README.md` | `92b319b0ee9125856ce972dbce809c9f139c62ccc1a59f4863bc9426909f7b45` |
| `src/upms/restore.py` | `2cf2c72e9a2466261d193454fe2f0b450ec42836e48338fb7c3706a5547913f2` |
| `src/upms/worker.py` | `7140c2994cda2706fe97013939cf1c798f6f751ca15f30ae7a8fc497f1d9f743` |
| `tests/review_mutants.py` | `6c552c8dda9c84e7395749fdfbd23e55da0e943439f6c2c113f4f9ed1bd75fe6` |
| `tests/test_archive_custody.py` | `a6a65eef55acf8b9e6a3c1f8c77a883c0dc130eaa94b13973f377ca288862488` |
| `tests/test_increment16c5_round1.py` | `f679443bc51cf00397089c5b9ee277317a34b66a76858e9238cea75fec874c1c` |
| `tests/test_increment16c8a_db.py` | `cd98c6d3b144f7f3ffb562dc6057de9c2ab89fe3025d41406d3cce320662d407` |
| `tests/test_worker_leases_db.py` | `efb82f6bad90d9e4b7a9152721edda085dcd711f7dda420656ee98b29988ec96` |
