# Confirming review of increment 16c-8a, round two

- **Reviewer:** Claude (Anthropic), Opus 5.5. The code is by GPT-6.2 Sol (OpenAI), so this review is cross-family to the author. I am the same family as the integrator, so it is not independent of the integration.
- **Subject:** branch `upms-increment-16c8a` at `41a0b3d2984203609be93acac263a5571c255c5c`. I reviewed the diff against `ef249e3194e614ce9153b24f7d1cca2d36796cfa`, which holds my first record. It touches 10 paths.
- **Protocol:** SSDP 7.2.1, the independent-review contract of `software-design`. My work was falsification only; I changed no code.
- **Verdict: PASS with recorded limits.**
  - Both blocking findings are repaired. F-16C8A-01 and -02 each have a test that fails on `3112691` and passes on `41a0b3d`, and each has killed mutants. My own round-one probes now pass.
  - The five Low findings are repaired or covered by killed mutants.
  - Three new Low findings remain (R2-01 to R2-03). None blocks.

## Inputs (SHA-256)

| Input | SHA-256 |
|---|---|
| `.dev/runs/s16c8a2/brief.md` | `231f977f37b5167b99c4f8eb378cd50742d9422013fe796c1e78f515dadc2f29` |
| `.dev/runs/s16c8a2/report.md` | `b2f6be04c783dade5409a000e1a2830d32427d3cf8052b1456f8fc0934fccf6c` |
| `.dev/wt8a/.dev/wip/s8a/r2-REPORT.md` | `0634af507682ea0df82865fb0ac65106f60d9e708254ccc4185b0f917c221538` |
| first record `UPMS_Slice_1a_Core_Increment_16c8a_Claude_Independent_Review.md` | `dafc78e0592c5d3553391d2085fac67ff786e3809ed51985735c44b66ae38805` |
| D4 0.77 / evidence 1.79 (main checkout, unchanged since round one) | `508e0426…2ae7` / `d1458627…1809`, both bound in full in the first record |
| `src/upms/worker.py` at `41a0b3d` | `f48f91ddd6998eacb939e0b8480a6f7a2259ccdada93e6982ca1f0f0e8bae3e9` |
| `src/upms/overview.py` at `41a0b3d` | `8734486fcdbfaec2220852e83efff4f7c1280a36aef3ff91bf178d47479dce7c` |
| `src/upms/db/migrate.py` at `41a0b3d` | `435f35a18a66a31d8b7b840b300351a0153a5164c159b10468fb0c95465e7c30` |
| `src/upms/db/migrations/0043_observed_time_precision.sql` at `41a0b3d` | `881daa2fd41a71e9a3ec4a332a18d02d61b6ca53c29bc266eadb5aa6582646c5` |
| `src/upms/README.md` at `41a0b3d` | `a565b60fb417b748abc5a34af731b595b699173b7b86efc8155f0bfea364a30c` |
| `tests/test_increment16c8a.py` at `41a0b3d` | `3030073af8cd453cdd2abf3da624473c57e04894cd6278c45dca6a12327c429e` |
| `tests/test_increment16c8a_db.py` at `41a0b3d` | `95d54c96d1ec7cb3ea79be5fb2ab68cf0895c9b5efc19227ea388ecf08f0821f` |
| `tests/test_index.py` at `41a0b3d` | `63a4072d096105c43ffa493e7c95c9e45c57e85f7e198c6c586a8e5a3dd02df6` |
| `tests/test_overview.py` at `41a0b3d` | `840ea55007d1d006d7b7894d0ad46fe2c5d924b864db102170122aa00c557591` |
| `tests/review_mutants.py` at `41a0b3d` | `fc3963ce821b5d6452ac6a77f2e991ec6f8d692fa7c7a894980a44d32f21519f` |
| reviewer `probe8a_db.py` / `probe8a2_migrate.py` | `a49d037c…a3ff` / `3db0c672a1b708b3a12c3f6cae128d393536247362311dcbdd2dfc251e20e3ec` |
| reviewer `long_e1.py` / `long_e1_margin.py` / `run_unit_mutants.py` | `674997c8…c747` / `64508ee010c914aaba944f53f621d36ea089538eda6a7ad37e60883dd66848f6` / `6f07333d…03db` |

The reviewer scripts are in `.dev/logs/r16c8a/probe/`. The round-two logs are in `.dev/logs/r16c8a2/`.

## Status of round-one findings

| Finding | Repair | Fails on `3112691`? | Mutants I ran | Status |
|---|---|---|---|---|
| F-01 (High) | E1/E2 renew the index lease when less than `LEASE_RENEWAL_MARGIN` (15 s) is left: before each unit, before each span and before sealing. | Yes: E1, E2 and seal subtests fail. | `index_renews_at_expiry`, `seal_renews_at_expiry`, `renewal_drops_watch`: all killed. | Repaired |
| F-02 (Medium) | Projection admission, expiry and served recency use `committed_at`. Lines carry `time` and `time_precision`. | Yes | four overview/projection mutants: all killed | Repaired |
| F-03 (Low) | Migration 0043: `CHECK ((observed_at IS NULL) = (observed_precision = 'unknown'))` | Yes: both pairs are accepted on `3112691`. | `observed_pair_unchecked`: killed | Repaired; see R2-03 |
| F-04 (Low) | Tests for the lifecycle time semantics, the carry hold and the symlink refusal | No: this code was already correct at `3112691`. The tests guard it, and their mutants are killed. | `correction_copies_observation`, `redaction_resets_observation`, `carry_hold_removed`, `store_follow_symlinks`: all killed | Repaired |
| F-05 (Low) | The backup worker is started through `ArchiveOperations._transfer` with a real configuration and a real local KMS store. The test counts any open under the KMS directory and any KMS token variable in the environment. | No: behavior was already correct. | `backup_passes_kms_path`, `backup_inherits_kms_environment`: both killed | Repaired |
| F-06 (Low) | Weak mutants were replaced by claim-level ones, and the terminal-paste mutant was re-registered. | n/a | `projection_exposes_objection_delta`, `membership_overwritten_in_place`, `c16c6c_terminal_paste_authored`: all killed. `purge_leaks_before_crash` is a process test I could not run. | Repaired |
| F-07 (Low) | The write tap is bound in the README, and tests now carry content-free `r2_reason=` messages. | n/a | n/a | Partly repaired; see R2-02 |

My first-round probes, rerun at `41a0b3d`:
- `long_e1.py` (index lease 0.4 s; with the production 15 s margin every span renews): exit 0 in 3 of 3 runs, no failed spans, 34 `index_key` calls.
- `long_e1_margin.py` (margin scaled to 0.15 s): exit 0 in 3 of 3 runs, no failed spans, 5 `index_key` calls.
- `OverviewRecency`: all five turns are recent (now, unknown, omitted, ten days ago, future), and 5 hub lines are stored. In round one only 2 of 5 appeared.

## The specific checks requested

### F-01: can a key outlive its deadline, and is a blocked renewal bounded?

- **A key cannot outlive its deadline.** Renewal starts while at least the margin remains. Every use still goes through `Lease.use`, which refuses a use at or past the deadline. The watchdog exits at the earliest deadline it holds. So a span whose analysis runs longer than the remaining margin ends in exit 124, not in a late use. This is the intended bound; the README (I-97) records the absence of preemption.
- **A blocked renewal is bounded.** In each of the three renewal sites, the watchdog still holds the old index deadline while `_lease()` is called:
  - span loop: it holds the old index and unit leases from the previous `hold`;
  - unit loop and seal: it holds `hold(index_lease)` from the end of the previous unit or from the start.
  Round one's `del index_lease; watchdog.hold()` before the seal renewal is gone. Sol's `renew` and `carry` modes hang the renewal call forever and observe exit 124. Mutant `renewal_drops_watch` is killed.
- **A failed renewal stays bounded.** A renewal that raises inside the unit `try` marks that unit's spans failed and keeps the old lease, which stays watched.
- **The test edit is not a weakening.** `tests/test_index.py` patches the margin to 0.75 s in the cleanup test. Its fixture's index lease lasts 3 s, so at the default 15 s margin the worker would renew on every check. The extra lease would then break the fixture's own two-lease invariant. No assertion changed.

### F-02: Sol's proposed reading

The reading is to use commit time for recency and expiry, and to show observed time with its precision. **I judge it sound and recommend it be adopted as proposed.**
- It restores the behavior that existed before 16c-8a, when `observed_at` always equalled `committed_at`.
- It matches the commit axis that V-3 makes the only time filter.
- It keeps the observation visible and honest, including `null`/`unknown`.

Two limits remain.
- A future-dated adapter time is displayed without qualification. That is an observation, not a recency decision.
- D4 §11.1 still does not define "recent". The reading should go to the D4 owner together with the V-3 reading.

The read path also changed: `Projection.events` now builds its fields from the canonical row and takes only the excerpt from the stored line. This removes stale `time` values in stored lines and introduced no regression in `test_overview`.

### Migration 0043

- **Upgraded database with a violating row** (reviewer probe `probe8a2_migrate`): migrated through 41, one raw row `(observed_at = now(), 'unknown')` inserted, then migrated.
  - Outcome: `CheckViolation` on `event_observed_time_precision`.
  - The DDL transaction rolled back: version still 41, the row is unchanged, the constraint is absent.
  - It **fails; it does not fix**. Repairing the row would invent or discard an observation, so failing is the right choice. The failure is untyped and leaves the instance unable to start (R2-03).
  - No product path before 0043 writes a violating pair. Before 0041 the column was `NOT NULL`, and every writer used `exact`. At `3112691` capture and lifecycle write consistent pairs. So such a row can only come from manual tampering.
- **Does D4 §§5.1–5.2 allow another valid combination?** D4 lists the four precision values but does not say what the time column holds for `unknown`. The constraint excludes `(timestamp, unknown)`, read as "a time of unknown precision". That reading is defensible: V-3 says an event "observed at an `unknown` time", which supports Sol's reading. But it is a reading, and it belongs with the D4 owner (Sol marks it proposed).
  - `interval` with a single timestamp has no bounds column in §5.2. No writer of this slice produces it.
  - Nothing else is excluded.

### W-23 under the single-tag reading

`test_W23_r2_both_single_tag_spans_each_hold_both_query_words` runs through the real owners:
- real `capture_text`;
- real E1 build;
- real `search`.

The only patch is `lang.tag`, so each captured span is tagged wholly `en` or wholly `zh`. Both spans holding both words match. Records whose words lie in separate spans or separate records do not.
- `lexical.compile_plan` compiles this query as `und` and unions the `en`, `zh` and fallback rules. The `query_first_language_only` mutant keeps only the first (`en`) rule, so the `zh` span is no longer matched. It is killed, so the test discriminates the "first language only" defect W-23 names.
- The test passes on `3112691`, as expected: it is new coverage, not a repair.
- The wording question stays with the evidence owner.

### Repairs to inherited mutant definitions

- **`c16c6c_release_mutable`: strengthened.** The original dropped `upms_core` from 0038's `REVOKE`, but 0033 had already revoked `UPDATE, DELETE` from `upms_core`, so the original mutation was equivalent. The new definition keeps the `REVOKE` and adds `GRANT UPDATE ... TO upms_core`, which is exactly the claim of `test_X23_committed_release_is_immutable_to_each_service_role`. Killed.
- **`c16c6c_r2_bk7_archive_on_restart_after_kill`: not weakened.** It now runs archives on restart only when targets are configured. The test's first instance is in archive mode with a target, so the mutation is live exactly where the claim applies (no new archive after a kill). The mode-`none` instance cannot archive under any version. I could not run this test: it needs Unix sockets.

## New findings

### F-16C8A-R2-01 (Low): round two broke an inherited mutant's anchor

- **Where:** `tests/review_mutants.py:5567-5569`, `c16c_r2_no_unit_key_renewal`.
- **What:** its anchor `... - self.clock() < 15:` was replaced by `< LEASE_RENEWAL_MARGIN:` in `_embedding_inputs.check`.
- **Evidence:** the whole-registry anchor check now finds 16 invalid anchors, up from 15. Sol's check covered only the selected prefixes, so it did not see this.
- **Repair:** re-anchor it to the new line.

### F-16C8A-R2-02 (Low): the README's write-tap binding is wrong and points at an untracked file

- **Where:** `src/upms/README.md`, "S-9 recorded write tap".
- **What:** the bound value `0a021f8a9741728a9ae2e8f53f0d03378942181f36e7e3e5735de7d3b70589` has 62 hex digits. The file's SHA-256 is `0a021f8a9741728a9ae2e8f53f0d03378942181f36e7e3e3e5735de7d3b70589`; the bound value is missing an `e3`. The path `.dev/wip/s8a/write_tap.py` is not tracked by git (`git ls-files .dev` is empty), so product documentation binds evidence that does not travel with the branch.
- **Repair:** correct the digest, and keep the tap as a tracked tool or a hashed evidence record rather than an implementation-README claim.

### F-16C8A-R2-03 (Low): 0043 fails untyped on a violating row

- **What:** a database holding a row 0043 rejects stops at version 41 with a raw `CheckViolation`. The daemon then refuses to start with no message naming the row's condition.
- **Severity:** Low, because no product path wrote such a row.
- **Repair:** refuse with a typed `schema_unsupported{reason: observed_precision}` that names the count of rows, or record the limit in the README beside I-107.

## Limits

- **Integration:** migrations go 41 then 43; 0042 belongs to 16c-8b. `migrate_connection` applies any unrecorded known version, so after the merge 0042 will run after 43 on a database this branch has migrated. The integrator should check that 0042 does not assume 43 is absent.
- **F-01 timing:** confirmed at a scaled lease on a real clock. The 15 s margin at the 60 s scale is inferred from the code.
- **Not run:**
  - tests that need Unix sockets: S-9 crash, T10(e), V-2, the S-6 mirror (a sandbox socket error), the S1 live worker, and the T02c/d socket barriers;
  - the BK7 and purge-leak mutants;
  - HC-1(c);
  - the write tap;
  - the whole suite;
  - 34 of the 53 `c16c8a_` mutants and 81 of the 83 `c16c6c_` mutants.

## What I ran

All runs were from `.dev/wt8a` at `41a0b3d` with a clean tree, `nice -n 19`, one process at a time, PostgreSQL over TCP (`UPMS_PG_TCP=1`; the sandbox refuses Unix sockets).

| Run | Result |
|---|---|
| `test_increment16c8a test_increment16c8a_db test_overview test_index test_migrate test_capture test_lifecycle` (`modules.log`) | 193 ran: 186 passed, 6 skipped (Unix sockets), 1 error (S-6 mirror: `socket()` `Operation not permitted`) |
| The 11 round-two tests on `3112691` source (`baseline-3112691.log`) | 6 failures: S-7 E1, S-7 E2, seal and renew, the two V-3 constraint pairs, overview recency. The other 5 pass, as expected for coverage-only additions. |
| `long_e1.py` and `long_e1_margin.py` (`long-e1-41a0b3d.log`) | exit 0 in 6 of 6 runs, no failed spans |
| `probe8a_db` (`overview-probe-41a0b3d.log`) | all five turns present, 5 hub lines |
| `probe8a2_migrate` (`migrate-probe.log`) | `CheckViolation`, version 41, row unchanged |
| 19 mutants, each in a copied tree with its intended test against an unmutated control (`mutants.log`) | 19 of 19 killed: 17 `c16c8a_r2_` plus `c16c6c_terminal_paste_authored` and `c16c6c_release_mutable` |
| Anchor check | 1,485 definitions; 16 invalid (R2-01); `c16c8a_` 53 and `c16c6c_` 83 all valid |

## Declarations

- **Realized results:** development checks on synthetic fixtures. The null envelope is the list above. Not examined: the socket-bound process tests, the whole suite, pilot timing, Sol's write-tap trace and timings.
- **Variants:** one candidate commit, compared with `3112691` for the baseline failures. I used two lease-margin settings in my long-build probe (the production margin and one scaled to the lease). No probe was changed after its result was seen.
- **D1/D2:** no judgment here relies on D1 or D2 authority.
