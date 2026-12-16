# Independent review: UPMS 16c sealed private capture, `1eccc1c` against `b323a7c`

**Reviewer:** Claude Opus 5.5, with no tools or repository access. I read only the supplied diff, the D3 0.3 and D4 0.15 excerpts and the test log. I ran no tests or variants. Every counterexample below comes from reading the code.

## Scoped verdict

**NO-PASS for the capture and verification claim as stated.**

- The envelope layer, `upgrade_image.py`, looks sound for its stated contract.
- `upgrade_capture.py` and `upgrade_log.py` have three gaps that break claims the increment makes:
  - the typed log allowlist misses one field;
  - the source connection is not bound to the launched cluster, and the cluster is not checked for a clean shutdown before launch;
  - key export can pull in keys whose scope or inventory entry is no longer live.
- Each repair is small.
- Nothing here authorizes a started or released attempt, and the public upgrade command stays fail-closed.

## Material findings

### High

**H1. `request_binding` is not exact-keyed (`upgrade_log._operation`).**
- Only `body["request_binding"]["principal"]` is checked.
- Counterexample: an authenticated operation frame with `request_binding = {"principal": <id>, "note": "<erased objection text>"}` passes `verify_contents`. The bytes are then copied verbatim into the image as `log`.
- This defeats D4 M3.4 ("an unknown ... field ... refuses") and D3 rule 5 on log-held erased text.
- The new negative test changes only the outer body and `replayable_state`, so it misses this.
- **Repair:**
  - Require `set(request_binding) == {<enumerated fields>}`, with each value typed (id, or 64-hex digest).
  - Add the same edit to the test's `field` loop.
- **Related, unreviewed:** permission and archive-copy validation relies on `X.validate(args) == args`. That rejects unknown keys only if `validate` drops or rejects them, rather than passing them through. Please confirm, or add explicit key-set checks.

**H2. The source connection is not bound to the owned, cleanly stopped cluster.**
- Before launch, the code checks `record["cluster"] == server.cluster_identity()` and `_cluster_status() == "stopped"`. After launch, nothing ties `source` to that data directory.
- Three counterexamples:
  1. **Unclean source.** The source's `pg_control` says "in production" after a crash. `launch()` then runs WAL redo, which writes to the original allocation. That breaks the "replay-free" claim and D3 rule 1 ("qualified stopped observation"). A status check for "no postmaster running" does not exclude this.
  2. **Standby or recovery start.** If a `standby.signal` or recovery configuration is present, the server comes up in recovery. The read-only checks in `_snapshot` still pass. (`pg_export_snapshot` may fail there anyway, but nothing refuses explicitly.)
  3. **Wrong server answers.** If `server.connect` can reach any postmaster other than the child it launched, through a shared socket directory or a stale port, the oracle and cut are measured on that server. `pg_dump` is safe here because `--snapshot` ties it to whichever server `source` reached, but `source` itself is unbound.
- **Repair:**
  - Before launch, require the control file's state to be "shut down" (not "shut down in recovery").
  - Inside the snapshot transaction, require:
    - `pg_control_system().system_identifier` equals the record;
    - `NOT pg_is_in_recovery()`;
    - `current_setting('data_directory')` is the same file as `cfg.pg_data`;
    - `pg_postmaster_start_time()` and the postmaster PID match the child.
  - Bind the server version in `binding` (see M3).

**H3. Key export can revive keys that are no longer live (`refs` query).**
- `canonical.scope.scope_key_ref` is UNIONed in with no state filter, which bypasses the `key_inventory.state <> 'destroyed'` filter.
- Counterexample: inventory marks key K destroyed, but the local KMS still holds K (a lagged or failed physical delete). Then `export_scope_keys` returns K, `_keys` accepts it, and K is sealed into the image. This violates D3 rule 5 ("reject a ... key that could revive a completed deletion") and D4 M3.3 ("bind every exported key to a still-admitted purpose").
- In the consistent case, where the KMS has already deleted K, the code refuses forever. That is availability-only, but it is still a defect.
- **Repair:**
  - Derive `refs` only from live and retired admitted purposes.
  - Refuse capture if any scope references a ref whose inventory state is destroyed while the KMS still holds that key.

### Medium

**M1. The ordinary-archive digest and source build are caller assertions, not measurements.**
- `archive_digest` and `source_build` are only regex-checked and then bound as fact.
- **Repair:**
  - Compute or compare the digest from the archive file that was actually verified (`archive_name` / `selected`).
  - For `source_build`, either measure it here or rename the field to show the caller attests it. The second option is weaker.

**M2. The prepared record changed shape without a version bump; abandonment custody is unverified.**
- The record gains an `"image"` key but stays `"version": 2`. An older binary either rejects the record, which is acceptable, or ignores the key and has no image custody.
- `abandon_prepared` is unchanged in the diff. If it can clear the journal while `upgrade-<attempt>.upmsimg` or its `.partial` exists, the copy is orphaned. D3 requires "resolved temporary copy custody" before safe abandonment.
- **Repair:**
  - Bump the record version.
  - Make `abandon_prepared` refuse while either image name exists under the custody parent, unless removal has been verified and journaled.
  - I could not see whether this is already enforced.

**M3. The stage server version and the oracle rule version are not bound.**
- `verify_prepared` checks that the stage is a different cluster and has no UPMS schemas. It does not check that the stage runs the predecessor PostgreSQL version.
- `binding` carries no PostgreSQL identity and no oracle rule-set version or digest. D3 rule 2 and the D4 M3.3 "versioned rule set" require both.
- **Repair:**
  - Add the source `server_version_num` and an oracle version constant to `binding`.
  - Require the stage's version to equal the source's.

**M4. No link-count check on the sealed image.**
- `open_verified` rejects a sibling `.partial` but not `st_nlink > 1`. A hard link elsewhere on the same filesystem is an untracked copy.
- **Repair:** require `st_nlink == 1` after `fstat`. In `seal`, the same check is optional after the unlink.

**M5. Database errors escape unredacted.**
- `psycopg.Error` is in neither function's exception list. A constraint or cast error raised during the stage load or the cut and oracle queries can carry `DETAIL` text containing row values to the caller.
- **Repair:** map `psycopg.Error` to the existing refusal codes with `from None`.

### Low

- **Oracle fidelity settings are not pinned.** `to_jsonb` output depends on `extra_float_digits` and `IntervalStyle`. A differing setting usually causes a false refusal. A low `extra_float_digits` could collapse distinct float values into the same digest. **Repair:** set both explicitly (`SET LOCAL`) on both the source and stage snapshots.
- **Sequence definitions are not digested.** Increment, bounds and cycle settings are left out.
- **Seal and verify disagree on empty components.** `seal` accepts a zero-length component, but `_manifest` rejects `size <= 0`. The result is an unverifiable image, which fails closed. Refuse at seal time instead.
- **Plaintext can reach scratch before an in-place change is detected.** In `open_verified`, a same-inode rewrite between the digest pass and the decrypt pass is caught only after plaintext is written to scratch (`image_changed`). Integrity holds, and scratch is the caller's protected allocation. The test named "refuses before plaintext write" covers only an edit made before the call.
- **Deadlines are fixed.** The 120 s limits on dump and load, and 10 s on `pg_dump` exit, will refuse large instances. Derive them from the capacity budget.

## What I found enforced by this code

- **Envelope.**
  - Distinct magic.
  - Domain-separated Ed25519 signature over the binding, recipient, manifest digest and ciphertext digest.
  - Signer match against the kit.
  - Bounded, canonical manifest parsing: exact key set, typed sizes, expected names and an exact component tiling.
  - Ciphertext and manifest are pinned to the in-memory `Seal`, so a second validly signed image cannot be admitted (tested).
  - The test shows ordinary `verify_signature` rejects the envelope.
- **Interruption and custody.**
  - The `.partial` is created with `O_EXCL` and kept on failure, which blocks a reseal (tested).
  - The seal publishes by `link`, so it never replaces an existing file, and syncs the directory.
  - A crash after the link leaves both names present, which blocks open (tested).
  - The custody-parent identity is rechecked at seal and at open.
  - The prepared fence is rechecked before capture, after the stop and after verification.
- **Same cut.**
  - The exported repeatable-read snapshot is shared by the cut check, `logical_digest` and `pg_dump --snapshot`.
  - The log, KMS secrets, key export and payload inventory are re-measured after a verified stop and before the trailer is written. `pg_dump` exit status is checked before publication.
- **Exclusion.**
  - The image's keys component holds only scope keys and the log key. The test confirms the stage keystore has no server key and no signing key.
  - Log content is allowlisted to three operation kinds plus commit and void, with every operation decided. Multipart and unknown kinds refuse (subject to H1).
- **Verification.**
  - Requires an empty scratch, an empty stage store, an unpopulated stage and a different system identifier.
  - Compares log, payload and cut digests and the logical digest on a fresh load, with no replay.
  - A second verification against a used stage refuses (tested).
- **Liveness.**
  - Dump reads go through `select` with a deadline.
  - Restore writes are non-blocking with a deadline.
  - Children are killed in `finally`, and `server.stop()` runs in `finally`.

## Still owed: host and later qualifications, not defects of this diff

- Real persistent, fsync and reboot durability of the custody parent and the image.
- Reserved capacity (D3 rule 6).
- Protected or encrypted verification scratch and stage. The test uses `BytesIO`, and `LocalKeyStore.create_new` writes scope keys to the caller's path.
- Ownership, grants and role rebinding. `pg_dump` runs without `--no-owner` and `--no-privileges`, so a restore depends on matching roles.
- Full catalog qualification. Functions, triggers, extensions, views and event triggers are loaded by `pg_restore` but are not covered by the oracle.
- Original-writer custody and external-writer exclusion beyond the lease.
- Latest-position coverage of other head observations. Only `cfg.local_log` is read, so this depends on `verify_starting_cut`.
- Durable persistence of `Captured`: the seal, binding and oracle digests in `migration_started`. Today a restart leaves the image as residue only, which is the correct conservative outcome.
- The production KMS exporter.
- The corrected migration and the exchange.

## Reviewed and unreviewed input

- **Reviewed:** the full diff (`01a3026…`), the D3 and D4 excerpts (`b86b041…`) and the test log (`a3437db…`, 8/8 OK).
- **Not reviewed:**
  - `verify_starting_cut` and `_chain`;
  - `Server.launch`, `connect` and `stop`, and `upgrade_custody`;
  - `abandon_prepared`;
  - `archive`'s signing message format (needed to rule out a cross-domain prefix collision);
  - the `PermissionRevision`, `BackupConfig` and `ArchiveCopy` validators;
  - `crypto.export_scope_keys`;
  - pyrage's handling of Python read exceptions and short reads.
- **Tests not shown or not present:**
  - H1 edit (extra field in `request_binding`);
  - unclean or recovery-mode source;
  - destroyed key still in the KMS;
  - `pg_dump` failure or timeout;
  - stop failure;
  - log append or key change between capture and stop;
  - stage version mismatch;
  - hard-linked image;
  - abandonment with an image present.