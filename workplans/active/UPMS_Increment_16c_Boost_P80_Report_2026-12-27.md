# P80 · the last small points before the freeze · 2026-12-27

Author: Claude (Opus 5.6), as implementer. Codex reviews it. No text accepts itself: this is a report, not an acceptance.
Method: SSDP 7.2.1; no task version is assigned. The work began under D4 0.85 and evidence 1.89 with Amendments 1 to 23
and 25 to 28 (27: part A). On the same day D-242 put D4 0.86 and evidence 1.90 in their place. I looked up §13.1 and
§12.6 there again: the rules that this piece uses are the same. No contract, setting, migration or stored format changed.

**Size of `src/upms/*.py` with its packages:** 64,841 lines before, 64,841 after. The help lines add 14. All else together
takes 14 away.

## 1. Code that nothing needs

Removed. "Why safe" names what makes the same decision in every caller.

| Place | Why safe |
| --- | --- |
| `index.py`, inner check of the analyzer version | The loop that is the only caller checks it first. |
| `backup.py` `recover`, attempts left `staged` or `verified` | The only caller runs `_settle_attempts` just before; it has made them `failed`. The rule of F-I5W-02 stays there. |
| `overview.py`, `result.validate` in `compact` | The commit of the release asks the same clock last. |
| `overview.py`, `retry_query_cancel`; `restore_coverage.required`, its parameter | The scan turns its own time limit into `ScanExpired` before. |
| `overview.py`, `check` for `reads.fit_page`; `reads.py`, the parameter | The sizer of the page asks before and after each count. |
| `lifecycle.py` `_chinese_script`, `except OSError` | The reader of payloads and the key store name such an error already. |
| `delivery.envelope_only`, structure fields | Its only caller has none; a search handles that case itself. |
| `committer.unit_key`, one of two `cache.timed` | The row is now written inside the one timed step. |
| `coordination._offer`, `bool(semantic) or` (F-RP52-02) | Matches exist only with `compared`. |
| `daemon._dispatch`, `inst is not None` (F-GB71-07) | The line above it has used `inst`. |
| `discover._coordination`, the form without `narrowed` (F-GB70-11) | Only tests used it. They now use the form of the product. |

**A defect of the base, repaired here.** F-GB71-07 also names the unused parameter `request_id` of `logged._settle`. P79 took it
away and changed `_operation_lock`, but `restore.py` (`_deliver_reissue`) still passed it. So **every `restore resolve
--reissue` whose new entry was in the log ended with a `TypeError`.** I dropped the argument there. Three failures in
`test_contained_restore_db` showed it; none remains. The same leftover stands in the trees P79, M157, F166, F167, S90,
CA, CB and CC (read only, seen at 09:01).

**One small difference.** If an administrator cancels the statement that reads the restore gaps, the answer is now
`coverage_unavailable`, as in the four other callers. Before, the hub page passed the error on.

Left, with the reason:

- `search.py`, second loop over scopes, and the parameter of `logged._settle`: already gone in the base.
- `overview.py`, refusal of a late later page: it saves a second read.
- `lifecycle.finish`, the wait for senders: **not dead.** `restore resolve --reissue` of a correction comes here without
  `watch_fence`, so this is its only wait. T161 is wrong at this place.
- `purge.py`, branch for a part that is being built: a deletion committed by older code did not withdraw such a part.
- `replica.py`, confirmation before the transaction: the comment gives its purpose.
- `canonical.index_rotation`, unused columns: needs a migration.

## 2. Small true answers

- **F-RP41R-02, done.** After `archive_retry` the log names `part`, `key_kind` and `key_id` when the error has them. Nothing
  else of the error is logged. `README.md` says so.
- **F-RP41R-03 and -04, left.** The review itself asks for no code: the first errs on the safe side, the second ends by itself.
- **F-RP41R-05, done (test only).** A provider without digests and a final file of the right size with other bytes: the
  publication fails and the earlier copies stay, with and without a move.
- **F-RP62-06, done.** The owner's yes for a deletion that was not ready now gets `deletion_not_ready`. Before, it said
  that a question was missing. No text in force names either reason.
- **F-RP74-04, done.** D4 §13.1: "Every other reply needs a size-only entry". An operation that the code does not know, or a
  name that is no text, now has one under the name `unknown`. The sent name is not stored.
  Two effects follow, and Codex should look at them. Such a reply now comes in the usual envelope. While the instance is being replaced it is
  `release_unavailable`, as for all other operations of an agent.
  Two older tests asserted the bare reply: `test_CM4_reserved_mode…` (`reserve_context`) and `test_T62_translation_refused…`.
  I changed them to the envelope with the same code and the size-only entry. CM-4 and T62 ask for the code
  and that nothing is sent; both still hold.

## 3. Cost

- **F-RP79-03, done.** The walk back asks for each reference in each of the two existing indexes. Before, PostgreSQL compared
  every link with every reference. Synthetic rows, one run on a shared computer, 100,000 other renderings:

  | Renderings of one text | Before | After |
  | --- | --- | --- |
  | 1 | 0.5 ms | 0.7 ms |
  | 100 | 3.0 ms | 1.2 ms |
  | 1,000 | 1,627 ms | 5.9 ms |
  | 10,000 | 18,040 ms | 55 ms |

  Both forms found the same renderings in every case. **Limit:** this needs planner statistics. On a table that was
  never analyzed the new form is as slow as the old one (1,000: 2.2 s against 1.8 s; 10,000: 22.6 s, the old form not
  measured). PostgreSQL's own background work makes the statistics after the first writes.
- **F-RP47F-04, left.** A lookup finds only a committed child. The scan stays for the rest, so this would be more code.

## 4. Help lines

Every command and subcommand of `upms`, and `--config` and `--quota-bytes` of `upmsd`, has one line. A test walks all parsers.

## 5. Tests

- **`test_p72s_only_a_removal…`: the test was unsteady, not the product, and the base already holds the repair.** T161 ran it with a
  page limit of 9,000. The rows that earlier tests of the class leave filled the page to about that size. Then the token
  count of random names decided whether the last row fitted: "one line more or less". The base has a limit of 90,000 and
  asserts that no row remains. I measured pages of 15,249 to 17,785 tokens in one run of the class. On the base, 14 of 14 runs of the class
  and 24 of 24 of the test alone passed. The cause is read from T161's logs, the two versions and these sizes; I did
  not provoke the old failure again. The scan's clock stands still in this class, so load is not the cause.
- **Renamed:** `test_BULK1_X5_T84_manifest_above_one_mib_is_accepted_in_several_entries`. No planted fault named the old one. An old
  result file does; it is history and stays.

## Runs

All on the final `src`, except where noted: TCP on 127.0.0.1, at most three test processes, load 13 to 20. Logs: `DEV/logs/boost/P80`.

First runs, whole modules, passed: `backup` 147, `deletion` 98, `overview` 99, `backup_p51s` 10, `lookup_plans_db` 18, `archive_ops` 42, `index` 50, `committer` 48,
`daemon` 37, `cli` 14, `lifecycle` 29, `hidden_changes` 54, `increment11a_db` 90, `increment11b_db` 62, `increment11c_db` 42, `increment11e_db` 18, `increment16b_db` 25,
`increment16c8a` 11, `p47` 99, `increment16c8d_db` 30, `keys` 26, `coordination` 24, `index_rebuild_db` 105, `backup_p51r` 12, `increment16c7_db` 20, `increment10b_db` 60.
These ran before the last two edits of `src`: the argument in `restore.py`, and a line break in `daemon.py` without effect.

Three first runs failed. `contained_restore_db` found the reissue defect. `increment16c6a_db` had the outdated bare reply (point 2).
`increment16c8a_db` (45 of 46 without error) needs a Unix socket for one test.

After the last edits: `contained_restore_db` 17, `increment16c6a_db` 84, `increment16c8b_db` 93, `serving_exclusion_db` 33, `backup_p51s` 10, `daemon` 37, `logged` 41, `restore` 62
and `increment16c5_round1` 20, all passed. `increment16c6c_db`: 83 of 85 without error, two need a Unix socket. `test_T62…` passed alone after its last edit.

**Planted faults.** `--check-anchors`: 4,468 definitions, 0 invalid. The eight new `p80_` faults and the 19 others whose anchor or test I changed
were all caught, one run each in the end state. Most fail at the assertion meant for them. By an error instead: `p80_reissue_names_a_dropped_argument`
(the fault is that error), `c14b_maintenance…`, `c11b_coordination_uncounted` and `p47f_resume…` (I did not change their tests).

**Not run**

- Tests that need Unix sockets: `test_S6_offsite_authenticated_log_excludes_names_from_purged_frame`,
  `test_S6_T112_authenticated_secondary_log_has_no_removed_text_or_plain_hash`, `test_V29_capture_waits_for_the_real_mirror_stage`, and the skipped ones of `cli` (8), `daemon` (4), `increment16c8a_db` (5), `increment16c6c_db` (23), `increment16c8b_db` (16),
  `lifecycle` (2), `increment16c5_round1` (2), `index` (1) as far as sockets are the reason. Please run these modules outside.
- The full suite; the whole catalog of faults; tests that need a standby or a second user; an upgrade from older code; the walk back on a real store.

## Weak points

- The proofs of point 1 are by reading the callers, with the modules above as a check. A test that never fails proves nothing about a branch without effect.
- The planner's choice for the walk back was seen on synthetic rows only.
- `p72s`: the cause is an inference, as said there.

## The four answers

1. **Findings.** The reissue defect (repaired here; it stands in other trees). T161's list is wrong about `lifecycle.finish`. No SERIOUS CHALLENGE.
2. **Realized results.** Only software tests and timings on synthetic data; no scientific result and no gate evidence. Examined: the places named here,
   their callers, the logs of the runs. Not examined: anything under "Not run", real stores, retrieval quality.
3. **Variants.** For F-RP79-03 one new statement against the old one, chosen because it uses the existing indexes; no other form was timed. For the
   unsteady test four shorter time caps (0.05, 0.1, 0.02 and 0.01 s) were tried as a probe; they had no effect, since the class stops that clock. Nothing was selected from them.
4. **Recorded tensions.** This piece makes no judgment that rests on D1 or D2. I searched `workplans/active` and `history` of this tree by word for recorded tensions with D1 or D2, and read
   the hits in part. None touches this piece. Hosted issues, private notes and other trees were not searched.

## Changed files (SHA-256)

- `src/upms/backup.py` `b0fd5a376650da6dc9dd10d1cb848204dc40cd7292340deb23561da8c90b6b9b`
- `src/upms/cli.py` `bb6742498e6ac79ef98c982db6bcb2c4c83696b752442ec9b5e0fd9d5b46bf95`
- `src/upms/committer.py` `4663ff0ac88aa0cfeb40e1a41436d4a837e2fbf11247056eb8682864aa88a204`
- `src/upms/coordination.py` `e131ec958f5d915d0db4ce5ff2048cee659aa95fdcf47c38d103d055ea41ca7e`
- `src/upms/daemon.py` `b521884cf07a2b64efd409108b1f8ccdf14f271173df983d221bcef1f00dc232`
- `src/upms/deletion.py` `4f63e2a4bba604cf35272572f966a01fddb46e270f16c19558fcf6dffee7e984`
- `src/upms/delivery.py` `b6a904c702750213a3bfb3616710848366ee7e2a58ddfdf6668448b078b17889`
- `src/upms/discover.py` `91915d622c27eb1584791c1684c508c06fba9d3ecb195be7c8b80c966bfa2574`
- `src/upms/index.py` `4cf8dddabc41ecd4f4297a911232a18d554902d0756a60bb47921dbc0b83c3f3`
- `src/upms/lifecycle.py` `dab901c2ff23967099ad23525a0d6da8abc952cc4fb89f9d0976256c2626e76c`
- `src/upms/overview.py` `3322b9c4c7ae896057faf6155214b5895c4350c634d660457a2d36c40cf4a995`
- `src/upms/README.md` `92c0d871c76c62386bf62a037248cebf5645c0d9973ddc5b660818e0d0192a39`
- `src/upms/reads.py` `8ca34e483204c276d827219e401618b0deecd548794c9a98568f25b3e31a673c`
- `src/upms/rendering.py` `380dbce1c81bc8abd62b8916a99a454894cda87003c10b621bac30f3b99f82c2`
- `src/upms/restore_coverage.py` `5feffab49b36188a7deaf1b88fb939687fe2c6eab471c6ce9da8a6f5629ac358`
- `src/upms/restore.py` `96c73c37dac835b9c243150459f61262860cd33fe5035d13a7550bc7d0b34252`
- `tests/mutants_p74.py` `36126fd18ca173cc9cae649e1f6c5a38041d3d14f37d72a28a0963f57645782b`
- `tests/review_mutants.py` `a1a8b49647e381b0e0d25461c1e44777652677c9569b51c239a3b8a43f202c49`
- `tests/test_backup_p51s.py` `9aed3aaf4ec39cb29657a5f7876a02f511f637d9f575c06ec0747ab9da0ace01`
- `tests/test_backup.py` `1f5317c1a8fc8c0f46048c0b7c96091053097c730b9f8e331095b8a524a9a92c`
- `tests/test_cli.py` `648f686fecd7d819d10327df3d9d367bce52b59696d46927b1c24591143d3e39`
- `tests/test_daemon.py` `64a805d680602898a59186dc484fd338af55a62867ca2c30ef451c10a9a7b502`
- `tests/test_deletion.py` `1760dddf78b82b28c75b6769166bbdda9d03fb32dc76062f446b466f4baf6caf`
- `tests/test_increment16b_db.py` `68bb9f97208ce802bc9c9976a552b172e73dccef99ff55624b021d0bc0897728`
- `tests/test_increment16c6a_db.py` `d0aaaab01feb0e0d4a52639309417ce2d744052fd89ace84c495ebe9c25a9283`
- `tests/test_increment16c8b_db.py` `141bd92d805cf5e09235504a936d509330f32517f9cf3f6cef4a5ed57a6cc2cb`
- `tests/test_lookup_plans_db.py` `2fc204c586cf31f2986d08016f8af7b7c4ea76633a205d7da1214d45b8317407`
