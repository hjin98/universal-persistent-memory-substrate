# Independent review: UPMS 16c staged capture review repairs, uncommitted delta over `1da942f`

**Subject:** the uncommitted executable and test delta from `1da942f30a4c242e631e864f9ddd395e8bdb99b3`, in a worktree based at `e38f6b464d2d9d867b3f0db25a9c311036148586`. The stated diff SHA-256 is `7bbd435e…8d65`.

The five changed-file digests in the evidence table match the header of `image-final.log`:

| File | SHA-256 prefix |
|---|---|
| `upgrade_capture.py` | `377be154…` |
| `upgrade_roles.py` | `f983ab2c…` |
| `upgrade_source.py` | `c8c16ae7…` |
| `test_upgrade_image.py` | `d8c099fb…` |
| `test_upgrade_source.py` | `2536a65e…` |

**Reviewer:** Claude Opus 5.5, working only from this packet.

- I made no tool calls.
- I ran no tests.
- I recomputed no SHA-256 values, including the diff, prior review, disposition and evidence hashes.
- I changed nothing.

References use `file:function`.

## Staged-only verdict

**PASS for a narrowed staged claim. NO-PASS for the C5 file-settings statement as worded.**

- I found no High.
- C2, C3, C4 and C7 are resolved, within the residuals listed below.
- C1's narrowing is accepted, but it now understates what the anchor supplies (S2).
- C6 is correctly recorded as a limit.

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

### S1 (Medium; blocks the C5 wording): `applied` makes the file projection depend on runtime overrides

The comment in `upgrade_roles:role_database_digest` and the C5 reading both say file assignments are compared "independently of … the private postmaster's command-line overrides". The `WHERE applied` filter does the opposite for postmaster-context parameters.

PostgreSQL builds `pg_file_settings` by re-parsing the files with `applySettings=false`. For a `PGC_POSTMASTER` parameter whose file value differs from the running value, it reports `applied = false` ("setting could not be applied"). It does this even when the running value came from `-c`. I am working from PostgreSQL 16 source behaviour as I recall it, and did not run it here.

`upgrade:Server.launch` overrides these parameters on the command line:

- `listen_addresses`
- `unix_socket_directories`
- `hba_file`
- `data_directory`
- `wal_level`
- `max_logical_replication_workers`
- `port`, which is equal to the file value by construction

Any source file assignment to one of these that differs from the override is silently dropped from the source projection.

**False-acceptance trajectory:**

1. On the source, run `ALTER SYSTEM SET listen_addresses = '*'`, or `ALTER SYSTEM SET hba_file = '/elsewhere/hba.conf'`.
2. The private launch forces `listen_addresses=''` (and a private `hba_file`). The file row is `applied = false` and is excluded.
3. The anchor and stage lack the row, so the digests are equal. Capture and `verify_prepared` both pass.
4. The image binding certifies a role, database and file projection. Meanwhile the source's `postgresql.auto.conf` carries network or authentication drift that takes effect at the next ordinary start.

`wal_level = minimal` behaves the same way, since admission refuses only `logical`.

**False-refusal direction (fail-closed, but it bounds the positive claim):**

- Suppose both files carry `max_logical_replication_workers = 4` or `listen_addresses = 'localhost'`.
- At the source the private override makes the row `applied = false`. At a normally started anchor it is `applied = true`.
- The digests differ.

So the positive path is shown only for initdb-default files, where these lines are commented out on both sides.

**Discrimination:** the new negative, `ALTER SYSTEM SET lock_timeout`, uses a user-context parameter, where `applied` is trivially true. It cannot detect this gap.

**Repair (pick one):**

- Project the last assignment per case-folded name by `seqno`, with no `applied` filter. Refuse rows whose `error` is anything other than restart-pending. Then add a negative using an overridden postmaster parameter, such as `listen_addresses`.
- Narrow the claim to "user/sighup-context file assignments". List the overridden postmaster parameters as excluded alongside `pg_hba.conf`, and correct the code comment.

### S2 (Medium-Low): the C1 narrowing omits two things the anchor now supplies

The narrowing names "DDL provenance and global role state" as caller obligations. Two more items now come from the caller-supplied anchor.

**1. The file-settings reference.**

- Production anchors and stages will match only if the operator copies the source's `postgresql.conf` and `postgresql.auto.conf` to them.
- That is the C1 laundering trajectory again. If source `ALTER SYSTEM SET lock_timeout='500ms'` is copied into the anchor, the new C5 negative is defeated.
- The narrowed claim must say: "…and its server configuration files are caller obligations."

**2. The pre-launch archive locator.**

- `upgrade_capture:_selected_archive_target` reads `backup.current_config(anchor, …)` before launch.
- A forged anchor locator moves the foreign-copy refusal from "before launch" to the post-launch `_projection` refusal. `backup_config` is not in `_projection`'s exclusions, so source and anchor rows must be equal.
- That cross-check is implicit and untested.
- The "refuses before launch" claim therefore depends on an honest anchor.

### S3 (Low-Medium): the verify-side target re-proof is untested, and the API default disables the source-side check

- **No negative for the verify-side comparison.** `verify_prepared` compares the rederived target with `binding["ordinary_archive_target"]`, and no test exercises it. Without the comparison, the stage's `_suffix` would still refuse a different target, but only after import. The explicit check is what makes the refusal pre-import, and that is what needs pinning: change the anchor's locator or target and assert zero scratch bytes.
- **Default disables the check.** `upgrade_source:verify_starting_cut(..., archive_target=None)` skips the target check when the argument is omitted. Both production callers pass it, but any future caller can omit it and lose the check. Make it a required keyword argument.

### S4 (Low): the verification stage shares the anchor's cluster in the fixture, and nothing refuses that

- **What the fixture does.** `_verification_stage` creates `verification` inside the same `staged` cluster as `anchor`.
- **What is not checked.** `verify_prepared` checks only that the stage's system identifier differs from the source's.
- **Effect on the pre-load role check.** In the fixture, the role, global and file-settings parts of that check re-read the anchor's cluster. The stage-drift test also drifts the anchor. It passes only because the comparison is against the signed binding.
- **Not demonstrated.** A separately provisioned stage is never exercised. That leaves the following unshown:
  - the bootstrap-superuser name;
  - `datcollversion`;
  - file settings under different runtime overrides (see S1).
- **Repair.** Consider refusing a stage whose system identifier equals the anchor's, and run the positive path once against a separate cluster.

### S5 (Low): catalog coverage residuals

`_catalog_digest` is now shown: `pg_dump --schema-only` without `--no-owner` or `--no-privileges`, plus extension names and versions. The grant, owner and schema negatives discriminate, since the only other `image_catalog` path is a `pg_dump` failure.

Still open:

- **Untested pre-archive objects.** `ALTER DEFAULT PRIVILEGES` and an event trigger. Both appear in the dump, so coverage is likely, but it is not demonstrated.
- **Objects the dump omits.** `pg_dump` omits objects in `pg_catalog` and extension members. As far as I know, a superuser can create functions in `pg_catalog`; I have not verified that here. Separately, `upgrade_source:_snapshot` sets `search_path = pg_catalog`, so such objects sit on the oracle's own resolution path.

The evidence's "other classes outside that output excluded" covers this. Gate A's positive catalog coverage should name it.

### Lows

- **No counterfactuals for the new guards.** None were run for:
  - the path-equality clause in `_selected_archive_target`;
  - the `_suffix` target clause;
  - the verify-side target comparison;
  - the `file_settings` field;
  - the `rolpassword IS NOT NULL` column;
  - the `lifecycle_stage` clause.

  Reading each paired test, I expect each to discriminate. That expectation is from inspection, not measurement.
- **Lost assertion.** `test_foreign_byte_identical_archive_refuses_before_launch` dropped its unchanged-launch-record assertion. It now appears to belong to the after-capture test.
- **Case-sensitive exclusion.** The `_MAINTENANCE_SETTINGS` exclusion matches names case-sensitively against names as written in the file. A hand-written `Archive_Mode = off` would be included. This fails closed.
- **Accepted on procedure, not digest.**
  - The excerpt of `affected-final.log` omits the digest header.
  - The counterfactual tree (`/tmp/upms-r18-counterfactual.*`) is not digest-bound to the subject.

## Reassessment of C1–C7

| Finding | Status | Basis and residual |
|---|---|---|
| **C1** | **Narrowed, accepted with extension.** | Wording must add the anchor's server configuration files and the pre-launch locator (S2). Gate A still owes the code-held anchor and role reference. |
| **C2** | **Resolved for configured path and authenticated target.** | The selected absolute path must equal `locator/<name>` for exactly one local target in the anchor configuration, with `NAME` validated. That target must equal the log-authenticated `target_id` in `_suffix`, which is also checked against the signed manifest's targets, the source's latest `backup_config` and the inventory row (`location`/`target`/`name`). Source configuration equals anchor configuration through `_projection`. The target is signed into the binding and rederived at verify. Residuals: S2's reliance on the anchor before launch; S3; a byte-identical replacement at the configured path (bytes are signed; inode set at validation); lexical match with parent symlinks followed. |
| **C3** | **Settled and tested** for grant, owner and schema. | S5 residuals remain. |
| **C4** | **Resolved.** | The four new negatives pin their refusal points: `_launch_attempted` false; `postmaster.pid` present at the hook, and `.partial` retained; zero scratch bytes, keys, payloads and schemas on the stage; post-load `image_oracle` with the load complete. The eight one-change counterfactuals each produced the intended assertion failure. The new guards lack counterfactuals (Lows). |
| **C5** | **Partly resolved. NO-PASS as worded.** | Password presence is observed from `pg_authid` without credentials, and its negative discriminates against the old `pg_roles` mask. File settings: S1. The exclusions are listed honestly: `pg_hba.conf`, shared comments and labels, tablespaces. |
| **C6** | **Recorded limit**, unchanged. | Acceptable while same-UID actors are out of scope. |
| **C7** | **Resolved where cheap.** | `lifecycle_stage` negative: reached through `_key_refs`, because `_projection` does not cover `upms_meta`. Destroyed-key positive control: the same row passes once the secret is absent. `ArchiveCopy.validate`, now shown, types every free-form and optional field, and the exact-state check closes `attempt`. `_time`, the `ORACLE` label and older-binary v3 handling remain limits. |

**Settings the role/database projection now compares:**

- `pg_authid` attributes, plus password presence;
- memberships;
- role and database settings;
- `applied` file assignments outside `_MAINTENANCE_SETTINGS` (S1);
- database owner, ACL and locale fields.

**Not compared:**

- runtime-only sources: command line, `PGOPTIONS`, environment;
- overridden postmaster parameters (S1);
- `pg_hba.conf`;
- shared comments and labels;
- tablespaces.

## What I examined and did not execute

**Examined:**

- the full diff;
- source excerpts of `upgrade_capture`, `upgrade_source`, `archive`, `backup`, `upgrade`, `upgrade_image`, `crypto`, `upgrade_log`, and the test fixtures in `test_restore`, `test_upgrade_source` and `pgcluster`;
- the D3 0.3 and D4 0.15 excerpts;
- the evidence record;
- the selected raw logs.

**Accepted as reported, not verified:**

- 29/29 image tests and 117/117 affected tests passing on Python 3.12.16 and PostgreSQL 16.15;
- the eight counterfactual results;
- the first-variant failure;
- all digests.

**Not executed, owed:**

- S1's overridden-parameter negative;
- the S3 verify-side negative;
- a separate-cluster stage (S4);
- default-privilege and event-trigger pre-archive negatives;
- counterfactuals for the new guards.