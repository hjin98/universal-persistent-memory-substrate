# UPMS Review Request: Slice 1a-core Increment 6, Restore from an Archive

19 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review increment 6 of the Slice 1a-core implementation and decide as stated in §3.** It realizes the archive restore of the accepted D4 0.48 (core 6.29 §12.7):
- §14.4 step 1's load into a fresh instance, after the validation increment 5 built;
- step 2's proof from a surviving local log in place, and `acknowledge-unproven`;
- step 3's replay in position order, with the `disposition` decision, the `restore_resolution` operation (`--set-aside`, `--reissue`) and `unresolved_entries`;
- step 4's restore record and §14.5's `open` unresolved-copy entry;
- §14.2 (d): start-up never decides a restore-unresolved entry;
- §14.6: containment and the restore review.

Restore is what the full Gate 0 probe P-13 needs. Its stage 1 passed at the envelope today without it (`UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md`).

**Not in this increment:**
- the online replica's branch (`attest-continuity`, disable markers), node and site loss, and the corruption branch;
- a restore over a live instance (refused);
- `upms backup reconcile` and the residuals;
- step 5's tiers, since the serving plane is not built;
- the command line.

They are listed in `src/upms/README.md`, readings I-39 to I-53 and "Not yet implemented". They are out of scope, except where this code forecloses or contradicts a later contract.

Everything here was written by Claude (Anthropic family), which cannot accept its own work; you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases. If a counterexample is better stated as a limit than repaired, please say so.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

**The author reports**, for your reading, not rerunning:
- `PYTHONPATH=src:. .dev/env/bin/python -m tests` against PostgreSQL 16.15: **287 tests, OK**, 18 of them new in `tests/test_restore.py`.
- The cluster listened on 127.0.0.1, because the author's sandbox forbids Unix sockets.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` | Ratification: core 6.29, D4 0.48, evidence 1.50 accepted-current |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§12.7) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted D4 0.48 (§14.1 to §14.6 govern) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` | Accepted evidence 1.50 (BK-1, BK-3, BK-4, BK-10, RETRY-1) |
| `src/upms/README.md` | `1ccb9f367b86fe34a76e1884011fccc62ce7436af14c7b3348b8d3f99c7b7651` | Implementation record: increment 6, readings I-39 to I-53, F-R6-01 |
| `src/upms/restore.py` | `7f60613c33867b0005552e8746c4caaba355d021c855247cec582f616de9b5ca` | Subject (new) |
| `src/upms/db/migrations/0003_restore.sql` | `04117b81545fc4d6df4e6eac76947c9671324d83d0c7ef16c9e91fae9b2f2848` | Subject (new): schema version 3 |
| `src/upms/db/migrate.py` | `34d1b4387435f03cc83e4b0b51245a62bec741bca05822881be034813815fbc9` | Subject (changed: version 3) |
| `src/upms/recovery_log.py` | `1827bfbfd15115e593986f7d929631cfc2f35f4680530f964bbdb61303afe83b` | Subject (changed: kinds) |
| `src/upms/logged.py` | `03ea49bae28d9667a3605080a843f8bda5551de10f26baa08f1cbf12ff6d3f99` | Subject (changed: start-up, dispositions, after-commit) |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` | Subject (changed: restore guard, receipts) |
| `src/upms/authz.py` | `e5394cd3a9c3b8fcd5c91801967275274708056a9902104179fcda5723102841` | Subject (changed: containment) |
| `src/upms/sessions.py` | `90695db035c5d95a707bfb885f0e8c9116f548f17f1d4c493c5e255a658feb77` | Subject (changed: ended sessions) |
| `src/upms/capture.py` | `f7a87f9311ae7e801f380b7e747dbbc851696ae7592e7f678c0aace060649882` | Subject (changed: deferred tagging) |
| `src/upms/errors.py` | `934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c` | Subject (changed: one code) |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Context: validation (unchanged) |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` | Context: writer, discovery (unchanged) |
| `tests/test_restore.py` | `babb481e15075a35efd6d695915060506d7d13109aa4a83728bf83bbbebc8bd3` | Subject (new): tests |
| `tests/base.py` | `9165a50e58b0e2f80620574ad44ebcfa98a13300b7874f3620cdfe2a51dc61d5` | Subject (changed: fixed request key) |
| `tests/test_migrate.py` | `16ffa562a9f8d46e889e32f79d777136751def26cbfb0c2dea2c649d4d75b8fc` | Subject (changed: table list) |
| `tests/README.md` | `a6d3c1ade85abf5d155b8d71d867a734096d40d0c69b567353a7acf8f88218a0` | Subject (changed: mapping) |

The predecessor of every changed file is in commit `e285fa8`, for a diff. Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Conformance to D4 0.48 §14.4 steps 1 to 4, §14.2 (d) and §14.6** within the stated scope. In particular:
   - can an instance be served before its restore completes, or opened as proven without the proof step 2 requires;
   - can replay decide `commit` or `void` for an entry whose outcome it cannot establish, apply a `void` or `disposition`, or recreate a result it cannot know;
   - can start-up, a retry or another operation decide or execute a restore-unresolved entry;
   - can a contained scope serve anyone but the owner's direct entry, or leak existence through `scope_contained`;
   - can a resolution or review record a historical outcome, or clear a `restore_unresolved` scope.
2. **The readings I-39 to I-53.** Does any of them change the specification rather than concretize it? If so, it goes back to D4.
3. **Finding F-R6-01**: the server key for credentials is not archived. Is it a D4 gap, as the author routes it?
4. **No regression** in increments 1 to 5: the log-first layer, authorization, sessions, capture, the backup writer and validation.
5. **Tests.** Does each claimed test establish what the mapping in `tests/README.md` says?

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 6 Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each reading I-39 to I-53, and for F-R6-01.

Then decide **PASS or NO-PASS for increment 6 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_6_Astra_Review.md`.
