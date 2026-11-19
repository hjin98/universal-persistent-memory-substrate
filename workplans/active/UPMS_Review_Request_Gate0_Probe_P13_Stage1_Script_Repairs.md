# UPMS Review Request: the Probe P-13 Stage 1 Script, Repairs

19 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repaired P-13 stage 1 script and its tests, and decide as stated in §3.** This revision repairs your review `UPMS_Gate0_Probe_P13_Stage1_Script_Astra_Review.md` (NO-PASS: F-P13S1-01 to F-P13S1-08). The scope, corpus and measurement steps are as the first request describes, `UPMS_Review_Request_Gate0_Probe_P13_Stage1_Script.md`. What changed is the control flow, the checks and the cleanup. `run()` is now `body()` followed by an independent `cleanup()`.

## Repairs

- **F-P13S1-01: the purge needs an established pass.**
  - A state record holds three flags:
    - `admitted`: set only after the first listing, through the probe's copy, saw the folder absent or empty;
    - `published`: set just before the writer runs;
    - `success`: set only at the very end of `body()`, when every check is true and there is no reason.
  - The purge runs only when `success`, `admitted` and not `--keep-remote` all hold. It also requires a fresh listing that shows nothing but this run's archive name; otherwise the folder is `kept_not_only_this_archive`.
  - Exceptions and interrupts never reach `success`. SIGTERM and SIGHUP now raise `SystemExit` and take the same path.
  - **Tests:**
    - a timeout in the first listing, with an owner file in the folder: the folder is untouched and the copy removed;
    - an interrupt after publication: the archive is kept;
    - a failed check: the archive is kept.
- **F-P13S1-02: each cleanup step stands alone.**
  - `cleanup()` attempts each step in its own guard and reports its outcome: committer closed, `cluster_stopped`, `remote`, `probe_kit_retained`, `work`, `config_copy_removed`. An outcome is a result or `error_<type>`, never assumed.
  - The configuration copy is removed last, whatever happened before.
  - A purge failure leaves the outcome `pass` with `cleanup.remote` saying so: measurement and cleanup are reported separately, as you allowed.
  - **Test:** a purge timeout. The copy and the work directory are still removed, and the remote reads `error_TimeoutExpired`.
- **F-P13S1-03: one configuration lineage.** The probe's checked copy is given to the writer as `rclone_config`, and the writer makes its own per-run copy of it. Discovery and the purge use the same copy.
  - **Test:** the original configuration is rewritten to an alias of a missing remote after generation. The run still passes and removes its folder.
- **F-P13S1-04: the table population is a check.**
  - `table_population` requires the manifest's table set to equal the live canonical table set, and that set to be non-empty.
  - `record_for_record` requires `table_population`.
  - The result lists tables in either set but not the other.
  - **Tests:** a manifest without `permission_revision`, and one with empty `row_counts`. Both fail.
- **F-P13S1-05: order is observed.** `Clock` keeps every hook occurrence in an append-only list. `publication_sequence` filters it in occurrence order, repeats included, and the check requires exact equality with the expected four.
  - **Test:** a reordered sequence and a repeated hook are rejected.
- **F-P13S1-06: a kept archive can be reopened.**
  - **The kit.** After any non-pass outcome once publication started, the synthetic probe kit is written to `<workdir>/retained/probe-kit.txt`, mode 0600 in a 0700 directory. The rest of the work directory is removed, unless `--keep-work`. The kit is never printed.
  - **The databases.** `--keep-work` now keeps the stopped databases: `stop_cluster` stops PostgreSQL with `pg_ctl` (fast, then immediate) and deletes nothing.
  - **Test:** after an interrupt, the retained kit verifies the kept archive's signature.
- **F-P13S1-07: resources are registered as they are acquired.**
  - `start_instance` puts the cluster and the committer into the resource record as soon as each exists, so a failure after the cluster starts still stops it.
  - `cluster_stopped` is true only when `pg_ctl` confirms the stop, or `pg_ctl status` reports no server.
  - The work directory is never removed while PostgreSQL is not confirmed stopped.
  - **Test:** a migration failure after the cluster started. The cluster is stopped and the work directory removed.
- **F-P13S1-08: two observations are now checks.**
  - `discovery_exactly_one` requires one candidate and no rejection.
  - `build_within_pin_bound` compares the measured build with `PIN_SECONDS`. This is the wrapper's measured duration, not the pin's exact lifetime; D-169's boundary checks are unchanged.
  - A new check, `only_the_archive_on_target`, requires the folder listing after publication to be exactly the archive.
  - **Tests:** an extra rejected candidate, and a pin bound below the build time.

**Limits carried into the evidence record, from your review's §4:**
- the result says "stage-1 archive round trip", never "P-13 passed";
- the scratch load is not §14.5's full test restore, nor §14.4 step 1's fresh instance with its unresolved-copy record;
- the digests are a multiset fingerprint under a quiescence assumption, not a concurrent-cut proof;
- serving-plane tables and `upms_meta.tenant` beyond `cut_matches` are not compared;
- the configuration row is a fixture, and the bulk is untagged;
- the writer runs without the pilot allocation, so stage 1 does not qualify the allocation policy;
- the 3600 s transfer timeout;
- exclusivity of the folder is assumed for the whole run;
- SIGKILL or a host failure leaves artifacts and no output;
- full P-13, operational restore, the 4 h target, Gate 0 and deployment stay unestablished.

**The author's results on 19 November 2026,** for your reading, not rerunning: `.dev/env/bin/python -I probes/gate0/test_p13_stage1.py` gave **14 tests, OK** in 179 s. It was rerun after one test was changed to close its file.

Everything here was written by Claude (Anthropic family); you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run the script, the tests or rclone.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` | Repository rules, authority |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` | Ratified profile 0.58 |
| `workplans/active/UPMS_Review_Request_Gate0_Probe_P13_Stage1_Script.md` | `f79c9817d36eb64969b6d15eaaf075026bb73c4eac28f6c0a0f554e6c40e407c` | The first request |
| `workplans/active/UPMS_Gate0_Probe_P13_Stage1_Script_Astra_Review.md` | `e113ebd8557553d3998dd3dcce4841f1d2a1d9d16e221af40a0aa1b658c846bf` | Your review (NO-PASS) |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` | Writer, targets, discovery |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Build, validation, test restore |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` | The throwaway cluster |
| `probes/gate0/p13_stage1_round_trip.py` | `46db8ec7e2d79058d9f8541eeb545fc8d95d3ad6d4bc3972e7b64117c952aa8a` | **Subject:** the repaired script |
| `probes/gate0/test_p13_stage1.py` | `f4fa18cf52bb7bbed15875ca782b09d24eb367ede58f881321b684cee622ba24` | **Subject:** its tests |

The previous versions of both subjects are in commit `8bc2bcd`, for a diff. Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is each counterexample of F-P13S1-01 to 08 removed without a new one? In particular:
   - can anything of the owner's on the remote be deleted;
   - can a credential-bearing copy be left without its removal being attempted;
   - can a check pass vacuously?
2. **No regression** in the measurement steps or the corpus.
3. **Overall.** Is the script fit for the author to run once against `upms-gdrive:` at the envelope? Name anything still open, at any severity, and the limits the evidence record must state.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Gate 0 Probe P-13 Stage 1 Script Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each of F-P13S1-01 to 08.

Then decide **PASS or NO-PASS for running the script once against the owner's remote at the envelope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Gate0_Probe_P13_Stage1_Script_Repairs_Astra_Review.md`.
