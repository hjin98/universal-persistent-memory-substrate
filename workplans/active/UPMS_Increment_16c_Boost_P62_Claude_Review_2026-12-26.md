# P62 (Amendment 22 in code) · cross-family review · 26 December 2026

Reviewer: Claude (Opus 5.6). Author: Codex (GPT). Object: merged state F130. Rule: Amendment 22, draft 14 (D-233).

**Verdict: NO-PASS, for one must with a repair of one statement.** I found no way to `complete` without the owner's yes to the shown question.

## Findings

**F-RP62-01, must. An answer that was accepted is reported as `refused`.** `deletion.outside_answers` gives every item with an `error` the status `refused`.
- Key service away after the append: `"status": "refused", "pending": true`. The retry, or the next start, then completes the deletion.
- Result closed after the commit: `"status": "refused", "outcome": "committed"`, while the deletion is `complete`.

One outage is enough. D4 §14.2 says that such a request is pending, or has its stored result, and the amendment wants each item's result under §14.2. An owner who reads "refused" can think that a wrong yes had no effect.
*See:* probe `test_e_labels_under_key_outage`. No test checks this status; the P47 test checks only `pending`.
*Repair:* status `pending` if `pending` is set, `attested` if `outcome` is `committed`, otherwise as now. Tried: the probe, the P47 test and 12 P62 tests pass.

**F-RP62-02, limit. Known work folders are not looked at while the work lock is taken.** In `custody(outside=True)`, `roots[root]` becomes true only after the lock, so a busy lock skips the whole scan. With a fragment in `archive-staging`, the answer is refused; with the same fragment and a producer running, it is accepted, and the deletion stays `complete`. It needs a fragment younger than the last sweep (60 s), a busy lock without a staging row, and a mistaken yes.
*See:* `test_a_busy_hides_fragment`.
*Repair:* the old order (`roots[root] = root == data or _former_work(root, data)`), one line less. Tried: the fragment is refused in both cases, and the P62 tests pass.

**F-RP62-03, limit. A sweep can void a good answer.** If the 60-second sweep meets the lock that the answer's own check holds, it marks the waiting deletions `backup_work_busy`, and the commit check decides `void`. The next sweep clears the mark, and a fresh question succeeds.
*See:* `test_b_sweep_during_check` (forced).

**F-RP62-04, limit. Folders behind a local rclone alias are known only in memory.** After a restart the question leaves such a folder out until the next backup run. An entry waiting over that restart is voided (`outside_coverage_changed`).
*See:* `test_d_alias_lost_by_restart`.
*Repair:* leave aliases out of the bound folder list, or store them.

**F-RP62-05, limit. The restore rule in `copy_state` has no test.** With the `records_completion` branch switched off, all P62 tests pass, but a restore to a cut before the purge asks the owner again. The code is right.
*See:* `test_k_replay_over_a_cut_before_the_purge`.
*Repair:* adopt this probe as a test.

**F-RP62-06, wish.** If the deletion is not ready when the yes arrives, the reason says `question_confirmation_required`, although the owner did confirm. `deletion_not_ready` would be true.

## Answers

1. **Completion.** The checks at receipt, before append and in the canonical transaction hold. A direct request, another word than `yes`, a second token, and a repeat after a refusal complete nothing. Two deletions give two entries. A restore leaves an undecided entry undecided and does not apply it. Void and older answers do not count.
2. **Open for ever.** None found. Asked again without cause: 03 and 04. Deletions completed by the older code stay `complete`, are not asked about, and still show their holds.
3. **The question.** Claim, key fragments and unknown folders are stated truthfully. The folder list is complete for what the service keeps on record, apart from 04. The log holds a digest and no folder name; the digest is unkeyed, so a guessed name could be tested against it.
4. **Merge.** The changed source lines from F129 to F130 equal the author's, apart from the import line, which correctly holds both names. All 3,910 mutant anchors are valid.
5. **Older tests.** The changed ones still prove their subject, now at `managed_complete`. Retiring `p53r_always_ask` is right: its fault is now the rule. W-91 without a full run: (c) starts from seeded rows and not from the older program, as the report says; (b) sends no real answer at `purged_live`, only a question and a direct request.
6. **Smaller form.** No much smaller one. The three checks, the per-item identity and the retry are all required.

## Scope

**Run:** 12 P62 tests, 15 archive-custody tests, the W11 identity test, the Gate B refusal test, and 11 probes. **Variants:** two, chosen from the findings: both repairs together, and the restore branch off. The repairs are in `scratch/rp62-probes/repairs.diff`.
**Not examined by a run:** whole modules, the author's 17 mutants, replica mode, a real archive restore, the interactive command in a terminal, the older program followed by adoption, large batches.

F-A22-63 and F-A22-64 stay open. No judgment relied on D1 or D2.
