# Independent review: UPMS 16c staged source verifier and prepared custody

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`). Tool-free, with no repository or runtime access.
**Subject:** HEAD `7a2e3b3`, using the packet diff for `23b4ac2..HEAD`, the full `upgrade_source.py`, my prior review, the 0.15 disposition and two fixture logs.

I did not recompute any digest. I did not confirm that the diff covers the exact range. The two logs (4 tests and 12 tests) carry no commit, interpreter or PostgreSQL binding, so they are not a run of HEAD.

---

## Part 1: Source verifier

### Verdict

**Scoped PASS, conditional on one schema fact (R-1).**

- If `canonical.idempotency.result_ref` is `NOT NULL`, or `(tenant_id, log_position)` is unique, the verdict is PASS with the limits below.
- If neither holds, the verdict is NO-PASS on R-1. The repair is one line.
- This verdict grants no qualification or write authority.

### Retest of F-1 to F-7

**F-1: resolved.** All four delta tables are now checked against a closed world.

- `result_record`, `key_inventory` and `backup_inventory` are read with `SELECT *` into dicts and compared for exact equality, so an extra, missing or changed column refuses.
- `idempotency` uses `to_jsonb(i) - [named columns]` and must equal `{}`, which is also closed-world.
- There are self-referential slots: `sealed`, `wrapped_key` and `key_id`.
  - `sealed` and `wrapped_key` are bound through `open_result` in the same snapshot.
  - `key_id` gets only a shape check. Its role in the unwrap binds it in practice.
- I accept this repair.
- The mutation tests cover `backup_inventory`, `result_record` and `key_inventory` columns, plus an added `idempotency` column.

**F-2: mostly resolved, with one residual case (R-1).**

- `_log_rows` now refuses duplicate positions, and the exclusion is pairwise.
- Residual: the `NOT IN (VALUES …)` form is null-unsafe on `result_ref`.
  - Consider a row X with `result_ref IS NULL` and `log_position = last+1`.
  - X's row comparison against `(R1, last+1)` evaluates to NULL, so `NOT IN` yields NULL and the source query drops X.
  - `_log_rows` never sees X either, because it uses an inner `JOIN result_record`.
  - Result: an unauthenticated `idempotency` row at a suffix position survives both checks.
- Any non-NULL `result_ref` at the wrong position is kept by the exclusion and refused by the anchor comparison, so only the NULL case escapes.
- **Repair:**
  - Change the exclusion to `WHERE ((result_ref, log_position) IN (VALUES …)) IS NOT TRUE`.
  - Make `_log_rows` count every row with `log_position IS NOT NULL` without the join, or use a `LEFT JOIN` and refuse unmatched rows.
  - Add a fixture for this case.

**F-3: resolved.**

- `SET LOCAL row_security = off` makes a filtered read raise an error instead of returning fewer rows.
- The table set now comes from `pg_class`, which is not privilege-filtered.
- The RLS test covers a policy that is enabled but not forced.
- Superuser and `BYPASSRLS` roles still read everything, which is the intended behavior.
- Missing `SELECT` privileges fail closed.

**F-4: resolved.** The `key_inventory` exclusion now uses `IS NOT TRUE`.

**F-5: resolved for the types in use.** `extra_float_digits`, `IntervalStyle`, `bytea_output`, `search_path` and the time zone are pinned on both sessions. `to_jsonb` key order does not depend on column order.

**F-6: resolved for void, open for disposition.** `VoidPrefixCase` passes with a real interrupted operation and a void. Disposition remains untested.

**F-7: not resolved as documentation.** The following refusals of legitimate shapes are still undocumented as profile limits:

- multipart suffix entries;
- demotion of a prior `current` copy;
- any payload owner other than `event`.

These are safe refusals but must be written down as profile limits.

### Requested adversarial checks

**Hidden publication-row changes.**

- The four tables are closed-world on the excluded rows.
- Every other `canonical` table is compared in full against the anchor.
- Remaining dependency: the copy's `result_record` and `backup_inventory` rows are read with `fetchone()`, while the exclusion removes every row carrying that id. A second row with the same `result_id` or `backup_id` would be hidden. This is safe only if those ids are primary or unique keys; confirm in the DDL. `key_inventory` already enforces `len(keys) == 1`.

**Null or policy-filtered rows.** Covered, apart from R-1.

**Archive ancestry.**

- The prefix is checked by `startswith` on the bytes and by entry count.
- The suffix must be exactly six alternating entries, so any extra tail entry refuses.
- Truncation after a complete suffix remains the caller's latest-position obligation, which is now stated in the docstring.

**Tombstoned unit.**

- The new check refuses any `unit_data` key for a removed unit unless it is `destroyed` with an empty `wrapped_key`.
- The test that deletes the payload but leaves the key live refuses as it should.
- A removed unit with no key row passes, which is correct.
- Still unexamined: whether `archive.validate` binds `manifest["parts"]` to `payload_units`. An archive part for a removed unit would otherwise be residue in the anchor, outside this check.

**Object store.**

- `recovery_inventory` now requires the root to contain exactly `{objects, staging}` and matches both by inode against the held fds.
- `check_available` was removed. I cannot see whether it checked anything else, such as root ownership or a sentinel. **Confirm that nothing was dropped.**
- `get()` still reopens files by path, and a bind mount of the same directory would pass `samestat`. Both are covered by writer exclusion and custody.
- Failures are still reported as `payload_unverified`, not the distinct cause.

**`search_path = pg_catalog`.**

- The temporary schema is still searched first for relations when it is not listed. A temp table named `pg_class` in the caller's session would shadow the catalog.
- This is the caller's own session, so it is Low.
- Either set `search_path = pg_catalog, pg_temp` or qualify the name as `pg_catalog.pg_class`.

### Explicit later obligations, not blockers

- `history` schemas and `upms_meta` beyond the tenant row are not projected. F15-04 requires "canonical/history".
- Source and anchor origin, archive-name custody, the pinned writer, latest-position proof, the physical epoch, key export and complete log erasure remain unqualified, as the packet declares.

---

## Part 2: Prepared custody

### Verdict

**Scoped PASS for the fence claim.**

- Every interrupted or mismatched state I can construct leaves new-binary ordinary entry, `upgrade`, `--abandon-prepared` and worker startup refusing.
- Neither the presence nor the absence of a custody file grants start, capture or release authority.
- **This is not a PASS for closing gate B.** The blockers for gate B are listed below.

### Crash states I traced in `write_prepared` and `_prepare_image_attempt`

| State | Result |
|---|---|
| `.tmp` only (empty or partial) | `require_absent` refuses |
| `.tmp` and final both present | `require_absent` refuses |
| Final present, projection missing (test 1) | New binaries refuse |
| Projection present, authority missing (test 2) | `maintenance_journal_invalid`, record preserved |
| Duplicate attempt | `require_absent` refuses under the lease; without the lease, `O_EXCL` and the non-replacing `link` refuse |
| Unreadable file (EACCES, ENOTDIR, ELOOP) | Refuses, never treated as absent |

- `require_prepared` checks the file type, owner, mode `0600`, exact bytes using `read(len + 1)`, and that `.tmp` is absent. `O_NONBLOCK` with `O_NOFOLLOW` defeats FIFO and symlink substitution.
- Worker startup is now checked before `Guard`, and `require_no_launch_record` is a superset of the old `require_no_source_stage` check.

### Blockers for gate B

**B-1. The authority-only window is not fenced against the predecessor binary.**

- The old `require_no_launch_record`, the pre-diff version shown above, reads only the data-dir projection.
- `_prepare_image_attempt` writes the outside authority first. An interruption between the two writes therefore leaves the cluster startable by the old binary.
- Nothing has been captured at that point, so no data is unsafe. Two things follow, though:
  - F15-01's requirement to "prove both interruption placements" is met only for new binaries.
  - Any later step must never treat a surviving authority as a witness that the cluster stayed stopped.
- **Repair:**
  - Write the projection first. A projection without its authority is already defined as unresolved custody, which both binaries honor.
  - Alternatively, document and test this window.

**B-2. The outside authority's path and durability are assumed, not established.**

- `path = cfg.socket + ".upgrade-custody"`.
- If the socket directory is on tmpfs (for example `/run/user/UID`), the file and its `fsync` do not survive a reboot.
- If the binary or the supervisor resolves `cfg.socket` differently (environment or config drift), `require_absent` checks a different path and sees nothing.
- In either case the projection alone fences. The outside authority exists to survive projection loss, though, and it does not.
- **Counterexample:** a reboot clears tmpfs, and the data directory is replaced. The instance is then unfenced.
- **Repair:**
  - Pin the authority directory explicitly, require persistent storage, and record its path and identity in the projection.
  - Also `fsync` the parent's own entry if the helper creates the directory.

**B-3. Binding is incomplete against F15-01.**

- The record binds tenant, attempt, cluster, directory and profile.
- F15-01 also requires **enrollment**, which is absent.
- No reader yet cross-checks the projection against the authority. Every reader refuses on any presence, which is safe for now but not the required check.

### Implementation still owed (not defects)

- There is no retirement path. `abandon_prepared` refuses while the authority exists, so every interrupted attempt needs manual intervention. This fails closed.
- `_prepare_image_attempt` verifies neither that both runtime leases are held nor that the cluster is stopped. It relies on the caller, and `require_target` checks only identity.
- An `O_EXCL` collision raises a raw `OSError`, not `UpmsError`.
- The `write_prepared` parent check compares `realpath` with the opened fd's path after opening, which assumes a stable path.

### Admission boundary

- The helper is private, and only tests call it, with a dummy profile digest.
- No caller turns a v2 `prepared` record into capture or migration: `upgrade` and `--abandon-prepared` both refuse in each fixture state.
- I found no route by which a flag, helper or test double admits a migration.

---

## Evidence

**Examined:**
- the diff;
- the full `upgrade_source.py`;
- the two fixture logs;
- the 0.15 disposition;
- my prior review.

**Not examined:**
- schema-44 DDL: nullability, primary and unique keys, RLS;
- `daemon.write_launch_record` and `read_launch_record`, including how they handle version 2 and how the old binary parses it;
- `Server.admit` and `require_target`;
- the lease topology;
- the removed `check_available`;
- `archive.validate`'s parts binding;
- `open_result` and `unwrap_with_time`;
- the `cfg.socket` derivation;
- a full-suite run at HEAD.

**Untested cases:**
- a NULL `result_ref` at a suffix position;
- duplicate `result_record` or `backup_inventory` ids;
- disposition entries;
- predecessor-binary behavior in the authority-only state;
- reboot or tmpfs loss of the authority;
- a config drift that moves the socket path.

**Required before the source PASS is unconditional:** the R-1 repair plus a fixture, or a DDL citation; and the F-7 limits documented.

**Required before gate B:** B-1, B-2 and B-3.