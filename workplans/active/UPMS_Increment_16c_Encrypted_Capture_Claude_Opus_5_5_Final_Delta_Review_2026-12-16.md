# Independent review: UPMS 16c staged capture, `1da942f` against `3b45d80`

**Identity reviewed:** `1da942f30a4c242e631e864f9ddd395e8bdb99b3` against base `3b45d8016f6f973e63042385add90e2b1eb55dd0`, as shown by the packet's delta (blobs `archive.py 05228c5..271de68`, plus `upgrade.py`, `upgrade_capture.py`, `upgrade_log.py`, the new `upgrade_roles.py` and `tests/test_upgrade_image.py`). The packet also mentions `4860c9d`. I make no statement about that commit.

**Reviewer:** Claude Opus 5.5, working from this packet only. I made no tool calls, ran no tests, recomputed none of the listed SHA-256 values and changed nothing. References use `file:function`.

## Staged-only disposition

**PASS for a narrowed staged claim. NO-PASS for two statements as currently worded.** This is not a whole-profile verdict.

- **N1 is resolved in code.**
- **N2 is resolved by the data-only reference anchor**, provided the caller builds that anchor.
- **N3 is resolved for the path the caller validated.**
- I found no new High.

Two statements in the claim are not established by the code and must be narrowed or repaired before they are cited:

- **C1:** "compares source against a trusted anchor" for role and database state.
- **C2:** "original inode/path".

Nothing here authorizes a started or released attempt, Gate A/B, host or KMS qualification, peer-reader qualification, a protected stage allocation, verified custody after reboot, a capacity budget, a writable migration or an exchange.

## Serious challenges and adversarial trajectories

### C1 (Medium; blocks the "trusted anchor" wording): the role/database reference has no independent derivation

The catalog anchor has a real independent source for its DDL: this code's migrations, digest-matched to the manifest, plus a data-only `pg_restore`. The role/database projection has no such source.

`upgrade_roles:role_database_digest` compares **all** cluster-wide roles, memberships and global settings, and the database's owner, ACL and locale, against whatever the anchor's cluster holds. Exact cluster-wide equality is required, including:

- the bootstrap superuser name;
- `rolvaliduntil`;
- every unrelated role;
- `datcollversion`;
- `datacl`.

In practice the easiest way for an operator to satisfy that is to copy the source's globals.

**Trajectory:**

1. The source carries the predecessor-witness drift: `ALTER ROLE upms_worker SET lock_timeout='500ms'`.
2. The operator provisions the anchor cluster with `pg_dumpall --globals-only` from the source, and the stage the same way.
3. `role_database == role_database_digest(anchor)` holds and is bound.
4. The stage equals the binding, and `verify_prepared` passes.

The witness defect comes back through provisioning, and no code path can tell. The same gap applies to the catalog anchor: "built by known migrations, then data-only" exists only in the docstring of `upgrade_capture:capture_prepared`. Nothing refuses an anchor that was fully restored from the archive, and a full restore would bring back the prior N2 trajectory.

**Repair:** pick one.

- Have `capture_prepared` build the anchor itself, by calling `test_restore` into a scratch database it creates. Pin the role/database reference as a code-held projection of the qualified schema-44 provisioning, with the bootstrap superuser name normalized.
- Narrow the claim to: "detects drift between source and a caller-supplied anchor cluster; anchor DDL provenance and global role state are caller obligations."

### C2 (Medium): `FileBinding` binds the validated path, not the inventoried archive

`archive:FileBinding.require_current` compares only `basename == os.path.basename(self.path)` and then re-measures `self.path`. Nothing ties `dirname(self.path)` to the configured archive location or to the inventory entry for `archive_name`.

The new test demonstrates this itself. `test_measured_archive_identity_must_survive_until_capture` validates a byte copy in a fresh temporary directory under the same basename. From reading the code, capture against an **unmodified** foreign copy succeeds.

**Trajectory:**

1. Copy the archive to `/elsewhere/<name>` and validate it.
2. Delete or replace the inventoried archive.
3. Capture re-proves the copy at launch, after stop and at verify, and binds `ordinary_archive_digest` and `ordinary_archive_name`.

D3's 0.13 table requires the bound archive to stay "independently restorable and under its normal custody". The binding proves custody of a copy outside the inventory. Whether `verify_starting_cut` resolves `archive_name` against `cfg` is not in the packet.

**Repair:** in `capture_prepared`, require `os.path.samefile(os.path.dirname(selected_file.path), <cfg archive dir>)` and an identity match with the inventory record for `archive_name`. Alternatively, construct the path from `cfg` and never accept it from the caller.

### C3 (Medium): object-level ownership and privileges have no demonstrated coverage

The role projection deliberately excludes object ACLs and ownership. They are covered only if `_catalog_digest`'s `pg_dump` runs without `--no-owner`/`--no-privileges`, and `_catalog_digest` is not in the packet. The pre-archive negative covers only a `canonical`-schema function.

**Trajectory:**

1. Before the archive cut, run `GRANT SELECT ON canonical.key_inventory TO upms_reader`, or `ALTER DEFAULT PRIVILEGES ...`, or `ALTER TABLE canonical.x OWNER TO ...`.
2. The data-only anchor lacks the change. The source has it.
3. Capture refuses only if the dump includes ACLs.

Also untested pre-archive:

- a function in `public` or in a new schema;
- an event trigger;
- a view;
- an extension member.

**Repair:** add a pre-archive `GRANT` negative, plus one negative for an event trigger or a non-`canonical` schema, to `ImagePreArchiveCatalogCase`.

### C4 (Medium-Low): several new re-proofs have no discriminating evidence

**N3 pre-launch.** The test asserts `server.child is None` and an unchanged launch record. If the pre-launch `require_current` were deleted, the `stopped()` re-proof would still refuse with `part="selection"`. If `stop` also clears `child`, the test would pass either way. So "before the actual process launch" is not pinned. Asserting a launch counter or the absence of `postmaster.pid` would pin it.

**No negative at all for:**

- the `stopped()` archive re-proof (mutate the archive via the `hit` hook after launch);
- the `verify_prepared` archive re-proof (mutate after capture);
- the post-load role recheck in the `image_oracle` condition (drift the stage during load via a hook).

**Counterfactuals.** The log records only two role kills. There is none for:

- removing the `set(state)` check (N1);
- removing each of the three `require_current` calls (N3);
- removing the `backup_label`/`tablespace_map` names from the refused set.

**Correction to the prior review.** The delta does not change `archive.test_restore` or anchor construction in the fixture. So the anchor was probably already built data-only at `3b45d80`, and the prior N2 counterexample for a function in a dumped schema would probably have refused there too. The new pre-archive test documents existing behavior. It is not evidence of a code repair. The prior N2 should be read as a claim-scoping finding plus the anchor-provenance issue in C1.

### C5 (Low-Medium): sibling channels to the predecessor witness are outside the projection

These are not observed, and the limitations do not list them:

- **Server-level settings:** `ALTER SYSTEM` / `postgresql.auto.conf` and `postgresql.conf`. For example, `ALTER SYSTEM SET lock_timeout` is the same effective drift as the witness, reached through a different store.
- **`pg_hba.conf`.**
- **Password presence.** This can be observed without credentials as `rolpassword IS NOT NULL` from `pg_authid`; `pg_roles` always shows `********`.
- **Shared comments and security labels** (`pg_shdescription`, `pg_shseclabel`).
- **Non-default tablespaces:** their owner, ACL and options.

**Repair:** either add file-sourced `pg_settings` rows (`source IN ('configuration file')`, excluding `_MAINTENANCE_SETTINGS` keys) and password presence, or list these channels explicitly as excluded.

### C6 (Low): a `backup_label` planted after the check is consumed and becomes invisible

`require_clean_image_source` runs before launch. A label planted between that check and launch causes recovery to run, and the file is renamed `backup_label.old`, which the post-stop check does not refuse. Refusing `.old` would falsely refuse clusters seeded by `pg_basebackup`.

This requires a same-uid actor inside the fence, so it is Low. A cheap detector: compare the pre-launch `pg_controldata` latest checkpoint location with `pg_control_checkpoint()` inside the snapshot. Recovery writes an end-of-recovery checkpoint.

### C7 (Low)

- **`lifecycle_stage` refusal.** The new `EXISTS (SELECT FROM upms_meta.lifecycle_stage)` refusal is not tenant-scoped and has no negative test.
- **`ImageDestroyedKeyCase` lacks a paired positive control.** The same row with its secret removed from the KMS should pass. Without that, the test cannot distinguish "refuse a destroyed version whose secret is present" from "refuse any destroyed version".
- **`archive_copy` field validation.** The optional `attempt` key and the free-form fields (`name`, `cut`, `target_id`) depend on `backup.ArchiveCopy.validate` normalizing them strictly. That function is not in the packet.
- **`_time` canonical round-trip.** It refuses non-canonical historical timestamps, such as a `Z` suffix. This fails closed for older writers.
- **`FileBinding` details:**
  - `ctime` granularity is coarse within the same tick;
  - `abspath` is used rather than `realpath`, and parent symlinks are followed;
  - the refusal shape is `archive_failed`/`part`, while sibling capture refusals use `check`.
- **`ORACLE`** is still a label, not a digest of the rule source.

## Resolution of prior findings

| Prior | Status at `1da942f` |
|---|---|
| **N1** | **Resolved.** Exact `set(state)` is checked before `args` is derived for both revision kinds. `archive_copy` requires `_COPY ⊆ state ⊆ _COPY ∪ {attempt}`, so `prior_state` and `expected_revision` refuse. The test covers all three shadow cases, and its framing positive control (`raw == join(auth(...))`, using `_LEN`) closes the prior discrimination Low. |
| **N2** | **Resolved for objects in dumped schemas**, given caller anchor construction. Both pre-archive and post-archive function negatives passed per the run. Residuals are C1 (anchor provenance) and C3 (ACL and other object classes). |
| **N3** | **Resolved for the validated path.** The name and digest are signed into the binding and re-proved before launch, in `stopped()` and before import, with a full re-hash plus `(dev, ino, size, ctime_ns)`. Residuals are C2 and C4. |
| **H2 residual** | **Resolved:** `backup_label` and `tablespace_map` are refused, and tested directly against `Server`. The `_MAINTENANCE_SETTINGS` text shown pins `archive_mode=off` and empty preload settings, which closes that evidence gap. Whether `Server.admit`/`connect` re-checks them is still unseen. C6 remains. |
| **H3 gaps** | **KMS-presence capture negative added.** The `_payloads` code now shown refuses a non-destroyed or non-empty inventory row for event-referenced tombstoned units. **Still open:** wrapped bytes outside `key_inventory`, and live `unit_data` inventory rows whose subject has no `canonical.event` row. Such a row keeps its wrapping key exported. |
| **M2** | `checked_intent` as shown refuses any record with `version != 1` as `maintenance_journal_invalid`, so the ordinary path closes on a v3 record. How older binaries parse v3 is still unseen. |
| **M5 Low** | **Resolved:** `recovery_inventory()` has moved inside the `try`. |
| **Format** | **Resolved:** `bytea_output` is pinned. |

## Assessment of the stated limitations

The exclusions are honest:

- no role provisioning;
- no production peer readers;
- no protected stage allocation;
- no custody after reboot (the kill and EIO witnesses are fresh-process witnesses, not power-loss witnesses);
- no capacity budget.

They match D3 rule 2 ("permissions, ownership, role security ... are part of the qualified reader and rebinding profile") and rule 6. The role/database projection is a **drift detector against a supplied reference**, not qualification. The claim should say so (C1) and add the C5 channels to its exclusion list.

## Test evidence

**Accepted as reported, not verified:**

- 123 tests OK at `1da942f` on Python 3.12.16 and PostgreSQL 16.15;
- the nine exact-witness summaries;
- the two killed counterfactuals.

**Limits of that evidence:**

- The packet does not say which hashed log holds the 123-test output.
- There is no clean-tree attestation.
- `gate-b-sync-witness.py` (`4c7087…`) is not in the packet.

**Not run, and owed as negatives or counterfactuals:**

- removal of the N1 `set(state)` check;
- removal of each `require_current` call;
- removal of the marker names;
- pre-archive `GRANT`, `OWNER`, default-privilege, event-trigger and `public`-schema objects;
- archive mutation after launch and after capture;
- stage role drift during load;
- an unmodified foreign-directory archive copy (expected to pass today, per C2);
- `ALTER SYSTEM` drift;
- a destroyed version with its secret removed (positive control);
- a `lifecycle_stage` row;
- an older binary reading a v3 record;
- a demonstration of anchor laundering through `--globals-only` provisioning.

## Evidence not in the packet

- `_catalog_digest`, including its `pg_dump` flags (decides C3);
- `verify_starting_cut`, including how it resolves `archive_name` (decides C2);
- `backup.ArchiveCopy.validate`;
- the fixture's anchor and stage cluster construction, including whether anchor and stage share a cluster;
- `Server.admit`/`connect` setting checks;
- `crypto.export_scope_keys`/`has_scope_key`;
- whether `_snapshot_format` sets `TimeZone` (this affects the rendering of `rolvaliduntil::text`, which can cause false refusals only).