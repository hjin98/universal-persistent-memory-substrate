# Independent follow-up review: UPMS 16c capture repair, `3b45d80` against `1eccc1c`

**Reviewer:** Claude Opus 5.5. I worked from this packet only. I ran nothing, made no tool calls and made no repository changes.

**Line numbers:** the packet does not give them reliably, so references below are `file:function`.

## Scoped verdict

**NO-PASS** for the staged private encrypted image claim at `3b45d80` as stated.

The three prior Highs are resolved in the code. Two new serious challenges break claims the increment makes:

- **N1.** The log allowlist can still be bypassed through a state key that the validator overwrites.
- **N2.** The catalog check detects change since the anchor. It is not a positive allowlist, so the "unknown source function refuses" claim holds only for objects created after the ordinary archive.

There is also **no recorded run of the exact candidate**. The 13-test run predates the destroyed-wrapped-key check and its negative.

Each repair is small or is a narrowing of the claim. Nothing here authorizes a started or released attempt, Gate A/B, host or KMS qualification, or a writable migration.

## Serious challenges

### N1 (High): state keys that the validator overwrites bypass "unknown field refuses"

In `src/upms/upgrade_log.py:_operation`, `args` is derived from `replayable_state` and then a key is injected that **overwrites** any same-named key from the state. The exact-key validators then see only the injected value:

- **`permission_revision` and `backup_config`:** `args["expected_revision"] = previous` replaces `state["expected_revision"]`.
- **`archive_copy`:** `{**args, "prior_state": prior}` replaces `state["prior_state"]` on both sides of the equality.

`rl.frame` → `_validate` does not inspect `replayable_state`, so the reframe check does not catch it either. Any authenticated frame carrying `"expected_revision": "<erased objection text>"` or `"prior_state": "<text>"` in its state passes `verify_contents`, and its bytes are sealed verbatim as `log`. This breaks D4 M3.4 ("unknown ... field ... refuses") and D3 rule 5 (log-held erased text), the same claim as H1.

**Counterexample trajectory** (fixture of `test_authenticated_branch_with_unclassified_content_refuses`):

```python
shadow = {"permission_revision": "expected_revision", "backup_config": "expected_revision",
          "archive_copy": "prior_state"}
i = next(i for i, e in enumerate(entries) if e.body["kind"] in shadow)
# rebuild the chain; at entry i:
body["replayable_state"] = {**body["replayable_state"], shadow[body["kind"]]: "synthetic erased text"}
frame = recovery_log.frame(LOG_KEY, body)   # writer validator accepts it
# expected: log_content refusal; candidate code: verify_contents returns normally
```

**Repair:** before deriving `args`, require an exact `set(state)` per kind:

- permission: `{scope_id, revision_no, entries}`
- backup_config: `{revision_no, replica_enabled, targets, recovery_public_key, signing_public_key}`
- archive_copy: the writer's exact set, with `prior_state` absent

Add this edit to the negative loop.

### N2 (High against the stated claim): the catalog check detects change only since the anchor

`upgrade_capture:_catalog_digest` requires source == anchor, and later stage == binding. The anchor is the ordinary archive restored, which was itself dumped from the same instance. So any object that existed **before the archive cut** is present in both, compares equal, is sealed, restores into the stage and matches there too. Examples:

- a function or `SECURITY DEFINER` function;
- a trigger or event trigger;
- a view, which `logical_digest` does not inventory because relkind `v` is outside its filter;
- a policy, rule, publication, cast or domain.

Nothing compares the catalog to the qualified schema-44 catalog. D3 rule 2 says "Refuse unknown deployment objects ... or unsupported catalogs." An event trigger carried this way fires during a later corrected plan on the stage.

**Counterexample trajectory:**

1. Move the `CREATE FUNCTION public.unclassified()` (or a `CREATE EVENT TRIGGER`) from `test_unknown_source_function_refuses_before_creating_image` into `before_archive`.
2. Expected: `image_catalog`.
3. Candidate code: capture seals, `verify_prepared` passes, and the object exists in the verification database.

**Repair:** pick one.

- Compare against a pinned reference digest. Build it by migrating a fresh database with `restore._source_stage_registry()` and dumping it with the same pinned `pg_dump` and restrict key. Keep the anchor comparison as a second check.
- Narrow the claim and the test name to "no catalog change since the verified ordinary archive", and list full catalog qualification as owed.

Also outside the dump, so currently uncovered: roles, role attributes and `ALTER ROLE ... SET`, plus database-level `ALTER DATABASE ... SET`, ACLs and comments (not dumped without `--create`). These belong to the future reader and rebinding qualification, and the claim should say so.

### N3 (Medium): the archive digest is measured at validation, not at the cut, and is not bound to the name

`archive.validate(bind_file=True)` measures well:

- stat before and after;
- `samestat`, `ctime`, size;
- a second hash.

But `capture_prepared` binds `selected.file_digest` from whenever `validate` ran (`setUpClass` in the test). It never re-proves that the file at the registered path still has those bytes under the fence. `Validated` keeps no path, device or inode, so `archive_name` (passed to `verify_starting_cut`) is not tied to the measured file in this code. `verify_prepared`'s comparison is against the same in-memory object, so it is tautological.

**Trajectory:**

1. Validate with `bind_file=True`.
2. Truncate or replace the archive at its path.
3. Capture and verify both succeed, binding a digest of bytes that no longer exist at that location.

**Repair:**

- Record `(dev, ino, size, ctime_ns)` and the path or basename in `Validated`.
- Require `basename == archive_name`.
- Re-stat and re-hash under the fence inside `capture_prepared`, before export and again in `stopped()`.

## Resolution of the prior findings

### H1: resolved

- `rl.check_binding` enforces exactly `{principal, request_ref, request_digest}`, with 64-character lowercase hex digests, and is now called first in `_operation`.
- `verify_contents` independently re-frames every entry with `rl.frame`, whose `_validate` already calls `check_binding` on operations. So the prior H1 counterexample was in fact already refused by the reframe check.
- The manual authenticated negative bypasses `frame` and reaches the reader as intended.

Two caveats:

- **N1 is the residual of the same class.**
- **Test discrimination (Low).** Every internal failure, including MAC or chain failure, is mapped to `check="log_content"`. If the manual framing (`len(data).to_bytes(4,"big") + data + _mac(...)`) ever diverged from `rl._LEN`, the negative would pass for the wrong reason. Add a positive control: manually frame the unedited bodies and assert the bytes equal `raw`.

### H2: resolved for the stated points, with one cheap residual

- **Pre-launch:** `require_clean_image_source` requires:
  - `pg_ctl` status stopped;
  - exactly one `Database cluster state` line equal to `shut down` (under `LC_ALL=C`), which excludes `shut down in recovery` and `in production`;
  - the control-file system identifier equal to the pinned one;
  - no `standby.signal` or `recovery.signal`.

  It runs before launch and again in `stopped()` after the verified stop. `test_unrecovered_crash_state_refuses_before_launch` covers the crash case.
- **Server identity:** `Server.connect` checks `SO_PEERCRED` pid == the postmaster child pid. The socket is in the private directory and `listen_addresses=""`. It also checks the `pg_control_system()` identifier against the recorded one.
- **Inside the RR snapshot:** the code checks `NOT pg_is_in_recovery()` and `require_target(current_setting('data_directory'))`.
- **`pg_dump` targets:** the `pg_dump` runs use the source DSN with `PG*` stripped and `--snapshot`, so they are tied to the same server.
- **Stop before publish:** `before_publish=stopped` runs after the ciphertext is written and before any manifest, signature or link. The test's hit hook re-asserts a clean state after the ciphertext sync.

**Residual (Low/Medium):**

- `backup_label` and `tablespace_map` are not refused. With a clean control file and a planted `backup_label`, PostgreSQL performs recovery from the label's checkpoint and writes to the original allocation. Recovery has finished before `pg_is_in_recovery()` is read, so that check cannot see it. **Repair:** add both names to the refused set.
- **Evidence gap:** `_MAINTENANCE_SETTINGS` is not in the packet. I cannot confirm that `archive_mode=off` and an empty `shared_preload_libraries` are pinned at launch. If they are not, the archiver could export historical `.ready` WAL segments, which hold physical residue, during the capture window. `connect` checks neither setting.

### H3: resolved in design, but the test evidence is incomplete

This section distinguishes wrapping-key life from a destroyed unit key.

- **Wrapping keys (`scope_key_version`).** `_key_refs` exports exactly the refs that are:
  - current for a scope, where the version must be `live` and in the same scope; or
  - referenced by a non-destroyed `key_inventory` row, where the version must be `live` or `retired`.

  Unreferenced retired versions are excluded. Pending versions and `destroy_pending` inventory refuse. A `destroyed` or `abandoned` version whose secret is still in the KMS refuses before export and again after stop.
- **Destroyed unit keys under a still-live wrapping ref.** A `key_inventory` row in state `destroyed` with `octet_length(wrapped_key) <> 0` refuses with `image_destroyed_key`. Without this, exporting the live wrapping key together with the dumped wrapped bytes would revive the unit key. The NULL `wrapped_key` case passes as empty, which is acceptable if the schema defines NULL as erased.
- **Stage cross-check.** The stage recomputes `_key_refs` on the loaded database and requires equality with the image's key set.

**Gaps:**

- **No negative for the KMS-presence path.** The second half of `test_scope_key_projection...` raises `image_key_scope` inside `_key_refs`. It never reaches `kms.has_scope_key(ref) for ref in destroyed` in `capture_prepared`. Add a capture-level negative: an unreferenced `destroyed` version whose secret is still in the KMS should give `image_destroyed_key`.
- **(Medium) Wrapped key bytes outside `key_inventory`.** Only current `key_inventory.wrapped_key` is checked. If any other canonical table holds wrapped key bytes (history or transition rows), D3 rule 5 "prior wrapper history" is not covered. Inventory rows that are live while their unit is tombstoned are also not cross-checked here. They may be caught in `verify_starting_cut`, which is not in the packet.

### M1: resolved, subject to N3

- The archive digest is now measured from the file.
- `source_build` is renamed `attested_source_build`, which is honest. Measuring it is a declared future admission obligation.

### M2: partly verifiable

- The record is bumped to version 3, and `_require_image_prepared` refuses any other version.
- **Outside fence, verified:** `take_upgrade_lease` calls `upgrade_custody.require_absent`, so `abandon_prepared` refuses while the outside custody file exists.
- `remove_attempt_files(cfg, intent["directory"])` touches only the private runtime directory. The image lives beside `data_dir`, in the custody parent, so registered image paths are not removed.
- **Unverifiable from the packet:**
  - the local fence in `checked_intent` refusing a v3 record when the outside file is missing;
  - older binaries refusing an unknown launch-record version.

  Both are needed so that "mere absence does not settle an enrolled attempt".

### M3: resolved

- `server_version_num` is bound and the stage must equal it. The check now runs before decryption, and the test confirms no keys file is created and the scratch stays empty.
- The catalog dump header also implicitly pins anchor, source and stage to the same server and `pg_dump` versions.
- **Low:** `ORACLE` is a label, not a digest of the rule code. This is fail-closed across binaries because the digest recomputation would mismatch. Binding a rule-source digest would meet D3's "rule-set digest" literally.

### M4: resolved

- `st_nlink == 1` is checked before reading and after decryption.
- There are tests for a stray hard link and for the post-link crash path.
- A reflink or byte copy is undetectable in principle and stays disclosed custody.

### M5: resolved

- `psycopg.Error` is mapped `from None` in both functions.
- The stage identity query has moved inside the `try`.
- **Low:** `stage_store.recovery_inventory()` in the pre-`try` binding check can still raise a raw `OSError`. `__context__` is retained on the exception object even though it is suppressed in tracebacks.

### Prior Lows

- **Format pinning:** `extra_float_digits`, `IntervalStyle` and `DateStyle` are pinned. `bytea_output` is not, which can only cause a false refusal.
- **Sequence definitions:** now covered by the schema-only dump.
- **Empty component:** refused at seal time.
- **Fixed deadlines:** unchanged, and the two catalog dumps add up to 2 × 120 s.
- **Catalog digest framing (hygiene):** the dump stream and the extension JSON are concatenated without length framing. This is not exploitable given `pg_dump`'s fixed trailer.

## Test evidence

- **No run of `3b45d80` is in the packet.** The 13-test OK run predates the destroyed-wrapped-key check and its new negative. I do not count that negative as passing.
- **The empty-component test relies on an assumption.** It assumes pyrage converts a Python exception raised in `read()` into `EncryptError`. If that is wrong, the test fails visibly rather than hiding anything.

Missing negatives:

- N1 (shadowed state keys);
- N2 (object created before the archive);
- N3 (archive changed after validation);
- signal file or `backup_label` present;
- destroyed version secret still in the KMS, at capture level;
- `checked_intent` with a v3 record and the outside file missing;
- older-binary parsing of v3;
- `pg_dump` failure or timeout;
- stop failure;
- log append or key change between export and stop.

## Evidence not in the packet

- `verify_starting_cut`: whether it binds the anchor and `archive_name` to `selected`. This also decides whether the anchor in N2 is truly independent.
- `checked_intent`.
- `_MAINTENANCE_SETTINGS` and `Server.admit`.
- `_check_target`.
- `crypto.export_scope_keys` and `has_scope_key`.
- `rl._LEN` and `_chain`.
- pyrage's exception propagation.

## Still owed: future obligations, not defects of this diff

- Named stage allocation.
- Measured source build.
- Caller protection of scratch and stage.
- Durable `migration_started` persistence of `Captured`.
- Reader and role rebinding.
- Capacity reservation.
- Production KMS exporter.
- Corrected migration and the exchange.