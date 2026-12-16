# Independent review: UPMS 16c staged capture second repairs, uncommitted delta over `bb6c9f9`

## Subject

- **Delta:** the uncommitted executable and test delta from `bb6c9f95dc89947909f8269abcb745cd6b4de11d`.
- **Worktree base:** `b6a897fddf64ee53f3469b6e18a78db7d8442fd4`.
- **Stated diff SHA-256:** `5decccb6…e769e37`.

| File | SHA-256 prefix |
|---|---|
| `src/upms/upgrade.py` | `5013d1e5…` |
| `src/upms/upgrade_capture.py` | `7c7443c1…` |
| `src/upms/upgrade_roles.py` | `e0028017…` |
| `src/upms/upgrade_source.py` | `f0883ba4…` |
| `tests/test_upgrade_image.py` | `93ca875a…` |
| `tests/test_upgrade_source.py` | `53c73bbf…` |

### Digest consistency checked by reading

These digests agree in three places:
- the evidence table;
- the source-context headers;
- the `image-final.log` and `affected-final.log` headers.

Each mutant log also agrees with them:
- It carries the same parent diff digest, `5decccb6…`.
- It differs from the control tree in exactly one file.

Other consistency points:
- The image test count rose from 29 to 36, which matches the seven new tests in the diff.
- The probe logs carry the pre-edit `upgrade.py` and `upgrade_roles.py` digests (`ba67fb65…`, `f983ab2c…`). That fits their stated run time, before the first edit.

### Reviewer and method

Claude Opus 5.5, working only from this packet.

- I made no tool calls.
- I ran no tests.
- I recomputed no SHA-256, including the diff, prior-review, disposition and evidence hashes.
- I changed nothing.

Statements about PostgreSQL 16 internals come from my recollection of its source behaviour. I checked them against the supplied 16.15 probes, but I did not run them.

## Staged-only verdict

**PASS for the narrowed staged claim. This now includes C5's file-settings statement, under the evidence's proposed reading plus two additions (N1, N3).**

- I found no High.
- S1–S4 are resolved.
- S5 is resolved for the two named classes, and its remaining omissions are correctly recorded as Gate A exclusions.
- The previous round's Lows are closed or properly bound.

This verdict does not authorize any of the following:
- a started or released attempt;
- Gate A, B, C or D;
- host, KMS, reader or peer qualification;
- protected stage allocation;
- custody after reboot;
- a capacity budget;
- a writable migration;
- an exchange.

Public pre-write refusal and the owner gates still govern production, migration and exchange.

## Serious challenges and counterexample trajectories

### N1 (Low-Medium; record before Gate B and the D4 operator procedure): file equality now carries the source's network, auth and path assignments into the anchor and stage

**Mechanism.** Before this repair, a source file assignment to an overridden postmaster parameter was masked and left out of the projection. A stage carrying the same assignment was therefore refused. The S1 repair projects every effective file assignment. The pre-load and post-load stage checks compare against the source-derived binding. So the stage's *files* must now carry the source's values for:
- `listen_addresses`, `port`, `unix_socket_directories`;
- `hba_file`, `ident_file`, `data_directory`, `external_pid_file`;
- `ssl*`;
- and similar parameters.

**Trajectory.**
1. The source is a Debian-style or operator-tuned cluster. Its `postgresql.conf` has `listen_addresses='*'` and `hba_file='/etc/postgresql/16/main/pg_hba.conf'`.
2. The operator provisions the verification stage by copying the source's configuration files, since that is the only way to pass `image_role_database`.
3. The operator starts the stage normally.
4. `verify_prepared` passes. The stage now holds the decrypted canonical rows, payloads and old credential HMACs, while listening on all interfaces under the production `pg_hba.conf`.

Nothing in `verify_prepared` reads the stage's *effective* listener or hba. The fixture avoids this only because `pgcluster` overrides these parameters on the command line. Those overrides don't touch the file projection.

**Repair (either):**
- **(a)** Before import, refuse a stage whose effective `current_setting('listen_addresses')` is not `''` or an explicitly qualified loopback value. Then add a negative for it.
- **(b)** Compare a named set of deployment-identity parameters as bound source values, without requiring equality on the stage.

**Minimum:** add to the narrowed claim and the D4 procedure that the anchor and stage must override these parameters on their own command lines.

### N2 (Low): the anchor is never refused for sharing the source's system identifier

**Trajectory.**
1. The operator builds the "anchor" cluster as a `pg_basebackup` or file copy of the source.
2. They create an empty database in it and load the archive through `archive.test_restore`.
3. The anchor *database* is honestly migrations-built.

But the anchor *cluster's* `pg_authid`, memberships, role-global settings and configuration files are the source's own. So the role/database and file-settings comparisons reduce to source against source. This is the C1 laundering trajectory in its cheapest form.

**What exists today.** `verify_prepared` refuses a *stage* with the source's identifier. Nothing refuses an *anchor* with it.

**Repair.** Refuse `anchor system_identifier == source system_identifier` both in `capture_prepared` and in `verify_prepared`. This catches only naive clones, so C1 stays a caller obligation.

### N3 (Low): the anchor/stage branch of the parser check is untested and adds a locality obligation

When `data_fd is None`, `_file_settings` works as follows:
- It opens `current_setting('data_directory')` by path with `O_NOFOLLOW`.
- It runs `postgres -C` against that path.

**New obligation.** Whenever an anchor or stage has a restart-pending postmaster assignment, that cluster must be local and readable by the supervisor's UID. Otherwise the check refuses, which is fail-closed. This obligation belongs in the C1 wording.

**Not pinned.** The opened descriptor isn't used to pin anything. The parser re-resolves the path, so it can parse a directory other than the one the server runs on. That matters little, since the anchor is caller-trusted.

**Coverage gap.** `ImageFileSettingsCase` reaches this branch only through negatives. No test shows a valid restart-pending anchor or stage assignment being accepted.

**Repair.** Add `max_connections = 101` to the focused test, and expect a digest that is computed, error-free and different from the baseline.

### N4 (Low): the forged-locator test is confounded

`_change_anchor_target` writes `{**self.target, "locator": …}`. That shape lacks the `schedule` and `retention` keys that `_check_target` normalization adds to the source row. So `archive_projection` would refuse on shape alone. The test does not show that the locator difference by itself reaches the projection refusal.

From reading `_projection`, I believe the locator difference is enough, because it compares exact rows with `to_jsonb(t)::text`.

**Repair.** Read `backup.current_config(anchor)` and replace only `locator.path`. Apply the same change to the target-ID negative for hygiene.

### N5 (Low): limits on discriminating restart-pending values from errors

Each item is fail-closed or already disclosed, and each should be named in Gate A:

- **Parse scope only.** Cross-parameter checks that run after the `-C` exit are not exercised. For example, `wal_level=minimal` with `max_wal_senders>0` passes the parser but would stop a real start. The evidence discloses this.
- **Context clause untested.** `context != "postmaster"` is the only guard against values that a backend check hook rejects but startup takes on trust. One example: `default_text_search_config` naming a configuration that is missing from the current database.
  - Neither that clause nor the message clause has a counterfactual. Removing either would still pass every current subtest, because the parser rejects those inputs too.
  - Such values also cause refusals of legitimate configurations, so they are an availability matter.
- **Mixed-case canonical names.** The join `s.name = lower(f.name)` misses canonical names such as `DateStyle`, `IntervalStyle` and `TimeZone`. Context then comes back NULL, so the row refuses. None of these is postmaster-context, so this is fail-closed only.
- **Coarse mutant.** The `file-settings` mutant replaces the whole projection with `{}`. It does not restore the old `WHERE applied` filter. From reading the code, the `listen_addresses` negative would also catch that regression: the row was `applied=false` and was dropped, which the first-run failure trace corroborates. A precise "skip error rows" mutant would pin it.
- **Probe and code differ slightly.** `pg-config-check.py` omits `-c data_directory=…`, which `config_value` passes. The image tests cover the real command line.
- **Transaction assumption.** `SET LOCAL lc_messages` assumes an open transaction. Outside one it is a no-op. On an NLS build with a non-English session, the generic-message match then fails closed.
- **Files read twice.** The view and the parser read the files at different moments. Under the source fence this has no effect.

## Reassessment of S1–S5 and the Lows

### S1 — resolved

**Why the generic error is ambiguous only for postmaster rows.** `pg_file_settings` re-parses with `applySettings=false`. In that mode:
- A *non*-postmaster value that parses returns −1 from `set_config_option` and shows `applied=true`.
- So the generic error on such a row always means invalid in this backend.
- A postmaster value that parses but differs from the running value returns 0. So does an unparseable one.

The 16.15 probes confirm both behaviours.

**Why parser success covers every ambiguous row.**
- Shadowed duplicates carry no error, so every generic-error row is an effective assignment.
- `postgres -C`, run without the maintenance overrides, validates every effective assignment.
- So parser success means each ambiguous row parses.

**The parser is a quality gate; the drift guard is inclusion.** Every effective row is now in the projection. Parser leniency cannot cause false acceptance against an honest anchor.

**Discrimination.**
- The first variant failed with `image_capture`, and the final run reached `image_role_database`. This shows the negative needs the parser to accept and the digest to differ.
- The positive shows a masked source value, 0 at runtime with 4 in the file, matching a stage that runs at 4.
- The case folding, last-assignment precedence and maintenance exclusion are tested.
- The four refusal subtests are tested.

**Code comments.** Both comments are now accurate.

### S2 — resolved as a narrowing

**Code.** The docstring names DDL, global roles, server configuration files and the pre-launch locator as caller obligations.

**Test.** The forged-locator path is shown:
- capture launches;
- it refuses at `archive_projection`;
- the source is left clean;
- the launch record is intact;
- no image is produced.

**Still to add:**
- N3's locality obligation in the claim wording;
- N2's identifier guard;
- N4's cleaner test.

### S3 — resolved

**Code.** `archive_target` is now a required keyword-only argument, and the `None` bypass has been removed.

**Test.** The verify-side negative refuses with `image_verification_binding`, with:
- zero scratch bytes;
- no key file;
- an empty store;
- no schema.

**Mutant.** Without the guard, 268,500 scratch bytes appear before the late refusal. This pins pre-import ordering.

### S4 — resolved

**Three-cluster path.**

| Role | Cluster |
|---|---|
| Source | Private child on the moved base cluster |
| Anchor | The `staged` cluster |
| Stage | Fresh initdb, schema-44 roles provisioned in `postgres`, empty `verification` |

**Identifier checks.**
- The test asserts stage ≠ anchor, and the code refuses it.
- The code refuses stage = source.

**New coverage.** File settings under different runtime overrides are now shown (0 against 4).

**Still not discriminated:**
- a different bootstrap-superuser name;
- a non-C `datcollversion`.

The evidence discloses both. The stage-side parser branch is N3.

**Pre-import ordering in `verify_prepared` (by reading).** These checks all come before the first scratch, key, payload or database write:
1. binding;
2. target re-proof;
3. file currency;
4. empty store;
5. stage identity, including the anchor identifier;
6. read-only role and settings digest.

### S5 — resolved for the named classes

**Default privileges and event trigger.** Both refuse with `image_catalog` and leave no image names. `shared_ddl` isolates the trigger from its function.

There is no positive control showing that the shared function alone still captures. That is a Low; by reading, the dump output is the same on both sides.

**Exclusions.** The `pg_catalog` objects, extension members and the `_snapshot` resolution path are properly recorded as Gate A exclusions.

### Lows

- **Counterfactuals.** Eight one-change mutants are bound to the subject diff and the control manifest, `3144820d…`. Each produced its intended assertion. N5 records the coarse `file-settings` mutant and the untested context and message clauses.
- **Restored assertion.** The foreign-copy launch-record assertion is back.
- **Header.** The affected-log header is supplied in full.
- **Case folding.** The case-insensitive exclusion is now tested.

### Guard removals and changes

| Change | Effect |
|---|---|
| `WHERE applied AND name <> ALL(…)` | Replaced. Error rows now refuse instead of being dropped. |
| `archive_target is not None and …`, and its default | Removed. |
| Round-trip ad hoc scratch/key asserts | Replaced by the stronger `_assert_no_import`. |
| `config_value(config_file=None)` | Command unchanged, so public admission and `upgrade()` are unaffected. The pending-predecessor refusal test passed (reported). |

Every change strengthens a guard. None weakens one.

## C1–C7

| Finding | Status | Basis and residual |
|---|---|---|
| **C1** | **Narrowed, accepted.** | Add the N3 locality obligation; N2 is a cheap guard. Gate A still owes a code-held anchor and an independent role, database and configuration reference. |
| **C2** | **Resolved.** | The verify-side re-proof is now tested pre-import, with a required argument. Residuals as before: an honest pre-launch anchor, a byte-identical replacement at the configured path, lexical paths with parent symlinks followed. |
| **C3** | **Settled and tested** for grant, owner, schema, default privileges and event trigger. | The `pg_catalog` objects and extension members are Gate A exclusions. |
| **C4** | **Resolved.** | Two new pre-import refusal points are pinned (target change, stage in the anchor cluster), and the new guards are mutant-killed. |
| **C5** | **PASS as narrowed.** | Reading: a value comparison of the last effective file assignment per case-folded name, with parse-level validity only, within the pinned PG16 profile. It excludes provenance, runtime-only sources, `pg_hba.conf` contents, shared comments and labels, and tablespaces. Add: anchor and stage file values must equal the source's, including network, auth and path parameters, which the command line must override (N1). |
| **C6** | **Recorded limit**, unchanged. | |
| **C7** | **Resolved where cheap.** | The lifecycle-stage guard is now mutant-killed. `_time`, the `ORACLE` label and older-binary handling of v4 remain limits. |

## What I examined and did not execute

**Examined:**
- the full delta;
- the full current `upgrade`, `upgrade_capture`, `upgrade_roles`, `upgrade_source`, `upgrade_custody`, `upgrade_image`, `upgrade_log` and `canonical` sources;
- the excerpts from `archive`, `backup`, `crypto`, `daemon`, `restore`, `objectstore` and the test fixtures;
- the D3 0.3 ratification, disposition and proposal excerpts;
- the D4 0.15 excerpt and F15-02;
- the evidence record;
- all probe, image, affected and mutant log headers and outputs;
- the probe and runner sources.

**Accepted as reported, not verified:**
- 36/36 image tests and 117/117 affected tests passing on Python 3.12.16 and PostgreSQL 16.15;
- the three probe outputs;
- the eight mutant results;
- the two failed variants;
- every digest.

**Not executed, owed:**
- the N1 effective-listener check or parameter split;
- the N2 anchor-identifier guard;
- the N3 positive restart-pending test on the anchor or stage;
- the N4 cleanly forged locator;
- precise mutants for the `WHERE applied` filter and the context and message clauses;
- the event-trigger positive control.

The F15-02 writer-evidence criterion is carried forward unchanged to Gate A.