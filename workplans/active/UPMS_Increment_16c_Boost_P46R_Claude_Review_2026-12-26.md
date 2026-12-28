# UPMS P46R · Claude review of Codex's piece · 26 December 2026

**PASS** for P46R. One test fails on the merged tree F74, because of another piece (F-RP46R-01); settle that before F74 is used further.

SSDP 7.2.1. D4 0.85 and evidence 1.89 with Amendments 1–10, 12 and 13; core 6.34 §12.7. Reviewer: a Claude agent, also the author of the P46 review; author of the code: Codex.

## Findings by weight

**F-RP46R-01 · medium · the merge, not P46R.** `test_BK4_contained_instance_serves_the_owner_only_purges_and_opens_one_reviewed_scope` fails on the merged tree. The deletion status now also lists `backup_work: unknown_custody`, which the test does not expect. That surface is new in `deletion.py` and is present in P45 and F74, absent in F72 and F73. The start log names the reason `backup_work_data_directory`. With only that expectation changed in a scratch copy, the whole test passed, so P46R's own checks after that point hold.
What it can mean for the owner: after the loss of a machine and a restore into a new directory, every deletion may keep naming an unknown custody. `backup_work.custody` also examines each earlier data directory recorded in the configuration, and one that is gone counts as a problem. The fixture deletes the old directory, as a lost machine would, so this fits; it is by reading, not proven by a run. P45 has to decide whether the answer is right; do not simply change the test.

**F-RP46R-02 · low · open before P46R.** `test_the_selected_archive_with_the_live_log` fails here too: `get_evidence` on an erased record in an unresolved scope answers `restore_unresolved`, where the test expects `not_found_or_unauthorized`. The report names this gap and saw the same failure on its baseline. I reproduced it on the merged tree only. It needs its own owner; until then the older mutant bound to that test cannot run.

## Answers

**Earlier findings.** F-RP46-01 and -03 are repaired, each with a mutant for its fault. F-RP46-05 is repaired. F-RP46-04 stays with the D4 owner.

**a. Same answers as before? Yes.** I compared the old single check of F72 with the new one over 1,728 combinations: four callers (tenant owner, second person, a service, an unknown principal); six kinds of entry (direct, a renewed session, a session without renewal, one ended by the restore, a missing one, an empty identity); three scopes (one absent); contained or not; with and without a human personal owner; and no review or one placed before, at and after each session's opening and the renewal. No difference. Over the 1,152 of these on real notes, `readable` and `readable_revisions` agreed each time (78 readable, 1,074 not). The states were set by SQL in transactions that were rolled back.

**b. The review. Yes, the texts say so.** Core 6.34 §12.7: "For each scope, the tenant owner confirms or changes its configuration". D4 §14.6 and R-25 agree. Nobody else can: the scope must be in the caller's tenant, and `_require_owner` then admits only the human tenant owner. A scope owner who is not the tenant owner is refused `forbidden` (by reading). The credential check before it is unchanged.

**c. F-RP46-02 as a limit: agreed.** D4 §6.1 puts authorization before the idempotency row, so a retry has to pass the rights of that moment. The first result is kept, nothing is written twice, and it needs two people. I-47 states it.

**Weakened or superfluous?** Nothing found. The opacity test again has an existing record in another scope. The new test asserts on state, not on time. `backup._owner` still holds the same rule once more in Python; acceptable, since the shared check is SQL.

## What was run, and what was not

- Realized results, all synthetic. Contained-restore module: 5 of 6 passed (F-RP46R-01 is the sixth). Offer class: 3 of 3 passed. The renewal test passed; the live-log test failed (F-RP46R-02). Mutants `p46r_batch_scope_owner` and `p46r_review_scope_owner` failed as intended.
- An application restart ended two runs; I repeated them in full. Two first attempts of my comparison failed for faults in the probe.
- Variants: two versions of the single check (F72 and P46R), compared by equal answers. No scores or parameters.
- Not checked: speed of the new query, Unix-socket runs, the mutant `p46r_offer_forgets_commit_gap`, the re-anchored older mutants, the anchors, the whole suite.
- D1 and D2: no judgment here rests on them; tensions not searched. No SERIOUS CHALLENGE.

## Hashes (SHA-256)

- `scratch/P46R.diff` `a0b8aa394be05d48b12eef50657d4762ea7383c53563ba8f08ab26ddd2d8746d`
- `workplans/active/UPMS_Increment_16c_Boost_P46R_Report_2026-12-26.md` `a4f0e3b0fcff3ca12eaa4ba656050b10979320f72dc8d7a0ca1549543fedb00d`
- `src/upms/README.md` `20e05f5c723eaf4d671724c6a29f8050b5a4dd46f939492047ddf346b16b2315`
- `src/upms/authz.py` `9a38675d1ae202f23e4f0006d8c494b4bac986160bff9250c4bbc235889e1c9e`
- `src/upms/restore.py` `fe7a7b29459c141b4aaf64ea2d3abeeb7184506e6d4cd2d1e2e8ac4493bc7f66`
- `tests/README.md` `5bd621ddc1751e0900234973083079c843a0fbe025a8ad7e0d13a79d36f4c70d`
- `tests/review_mutants.py` `97bbf8d9995e7583854a606274c3fa908876d8b963419f68c7b50cfe162864a7`
- `tests/test_contained_restore_db.py` `966de793c10c042073165127a349a756e8f26b156039652fd8e6c1736e488b05`
- `tests/test_increment10b_db.py` `3e7ce6aba84c439834983de86950b258a77c0b4c1f060a883df991cacdb82e35`
- `tests/test_session_capture.py` `2c3bcdaaad5614341df8e62659cb4312be24898899556ddbe9d07571bd76d8e9`

`restore.py`, `review_mutants.py`, `test_contained_restore_db.py` and `test_session_capture.py` differ from the report; this tree also holds other merged pieces.
