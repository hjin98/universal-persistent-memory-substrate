# Focused review: UPMS 16c guarded preparation and source verifier corrections

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`). This was a tool-free review with no repository or runtime access.

**Subject:** the exact delta `7a2e3b3..a578cf3` as given in the packet. The other inputs were the schema-44 excerpt, my prior review, the 0.15 disposition and two logs.

**Limits on what I did:**
- I did not recompute any digest.
- I did not run any test.
- No log in the packet is bound to `a578cf3`.

**Out of scope:** this review grants no profile approval, runtime qualification, started-transition authority or release authority.

---

## 0. Unsafe acceptance and compatibility regressions

**I found no concrete unsafe acceptance and no compatibility regression in the code shown.**

Each of the following conditions depends on code outside the delta. If any of them fails, it becomes one:

| # | What must hold in unseen code | If it does not hold |
|---|---|---|
| C-1 | `daemon.write_launch_record` fsyncs the file, renames it, and fsyncs `data_dir` before returning. | A power loss can persist the authority but not the projection rename. That brings back the B-1 window: the predecessor binary starts on an authority-only state. Nothing has been captured at that point, so it is not data-unsafe, but gate B's two-placement proof fails. |
| C-2 | `daemon.read_launch_record` raises `UpmsError` on unparseable or non-object content. It must not return `None` or a non-dict. | If it returns `None`, the worker starts beside an unidentifiable journal, violating the stated requirement. If it returns a list or string, `launch.get` raises `AttributeError`. That error is outside the `except UpmsError`, so the worker still does not reach `Guard`, but it exits with a traceback instead of `startup_refused`. |
| C-3 | `upgrade_custody.require_absent` is unchanged and only lstats `<path>` and `<path>.tmp`. It must not apply `_parent`'s owner and mode rules. | `path()` now resolves into the data directory's parent. That parent is commonly owned by root (for example `/var/lib/upms`). Ordinary and worker startup would then refuse on every healthy legacy deployment. |

---

## 1. Source verification: scoped PASS

The PASS has one condition, R-2 below, which is a new finding.

### R-1 retest against the schema-44 DDL

The excerpt gives three relevant facts:
- `idempotency.result_ref text NOT NULL REFERENCES canonical.result_record`.
- `idempotency_log_position` is a unique index on `(tenant_id, log_position) WHERE log_position IS NOT NULL`.
- `result_record.result_id` and `backup_inventory.backup_id` are primary keys.

**R-1 was already unreachable under schema 44.** My prior counterexample needed one of two things:
- a NULL `result_ref`, which `NOT NULL` forbids; or
- a second row at an excluded position, which the per-tenant unique index forbids.

A NULL row at any non-excluded position compares `false`, not `NULL`. It is therefore kept, and the anchor comparison refuses it.

**The defense-in-depth repair is correct:**
- `((result_ref, log_position) IN (VALUES …)) IS NOT TRUE` keeps:
  - every NULL-comparison row;
  - every row with `log_position IS NULL`, so the removed `OR log_position IS NULL` is subsumed.
- It removes only the exact pairs.
- `LEFT JOIN` means `_log_rows` sees every logged row. The join is tenant-pairwise but the foreign key is global, so the inner join could also drop a row whose `result_ref` names another tenant's result. The `LEFT JOIN` closes that case too.
- One caveat: I cannot see the rest of `_log_rows`. The `LEFT JOIN` only helps if that code refuses a row whose `r.*` columns are NULL.

**Duplicate-id dependency (from my prior review): closed by the DDL.** Both ids are primary keys, so `fetchone()` cannot hide a sibling row.

### F-7: closed as documentation

The docstring now states the limits:
- six inline frames, which excludes multipart entries;
- no demotion of a prior `current` copy;
- event payloads only.

### Catalog shadowing: closed for `_projection`'s table set

`pg_catalog.pg_class` and `pg_catalog.pg_namespace` are now qualified. Other catalog queries in the file are outside the delta and unchecked.

### Fixture strength (Low)

`test_schema_drift_with_nullable_logged_result_cannot_hide_a_row` nulls the `result_ref` of a **genuine** suffix row. Neither single-line revert would make it pass:
- **Reverting `LEFT JOIN` to `JOIN`:** `_log_rows` loses an expected row. It still refuses through the missing-row path.
- **Reverting the exclusion:** the refusal at `log_rows` happens before the projection runs.

So the fixture shows that the schema drift is caught. It does not show that either repaired predicate is needed. It also assumes the first `archive_copy` by position is the suffix row at `last+1`. That holds only if the fixture's log contains no earlier archive copy.

**Smallest repair:**
1. Under relaxed DDL, drop both `NOT NULL` and the unique index.
2. Insert an **extra** row with a fresh `principal`/`request_ref`, `result_ref NULL` and `log_position = last+1`.
3. Assert the exact refusal label.
4. Run the two single-line reverts as mutants. The exclusion mutant needs a projection-level assertion, or a fixture that reaches `_projection`.

### R-2 (new, Medium, conditional): the exclusions do not bind the tenant

My prior review missed this. It applies equally to `7a2e3b3`.

**Trajectory, all permitted by the schema-44 DDL:**
1. A second tenant B exists in `upms_meta.tenant`.
2. After the cut, a row is inserted into `canonical.idempotency` with `(tenant_id=B, result_ref=R1, log_position=last+1)`, where R1 is tenant A's copy result.
3. The global foreign key on `result_id` is satisfied, and the per-tenant unique index allows the row.
4. `_log_rows` filters `tenant_id = A`, so it never sees the row.
5. The exclusion matches `(R1, last+1)` and removes the row from the source stream.
6. The anchor lacks the row, so it is hidden.

`key_inventory`'s `subject_ref = ANY(...) AND key_kind = 'unit_data'` has the same cross-tenant reach. Whether `len(keys) == 1` catches this depends on whether that count is tenant-filtered.

**Condition:**
- If the verifier proves the source and anchor are single-tenant (`upms_meta.tenant` compared exactly, one row), PASS.
- Otherwise NO-PASS on R-2.

**Smallest repair:**
- `idempotency`: `WHERE ((tenant_id, result_ref, log_position) IN (VALUES (%s,%s,%s), …)) IS NOT TRUE`.
- `key_inventory`: add `tenant_id = %s AND` inside its `IS NOT TRUE` group.
- `result_record` and `backup_inventory` are already tenant-bound, because their rows are read in full and compared exactly.

---

## 2. Prepared and still-fenced behavior: scoped PASS for the fence claim

This PASS is conditional on C-1 to C-3. It is **not** a closure of gate B.

### Ordering (B-1)

The projection is now written first, then the authority, then `require_prepared` and the read-back. I traced each state:

| State | Modern daemon / `upgrade` / `--abandon-prepared` | Modern worker | Predecessor daemon/upgrade |
|---|---|---|---|
| Projection `.tmp` only, no authority | Nothing committed, nothing captured. Safe either way. | Starts, because it does not check `.tmp`. Safe for the same reason. | Same |
| Projection only (test 2) | Refuses (`maintenance`, `maintenance_journal_invalid`) | v2 with `attempt` → refuses | Refuses on any launch record, per my prior reading of the pre-diff `require_no_launch_record`. Not retested against the predecessor binary. |
| Both present | Refuses | `require_absent` → refuses | Refuses (projection) |
| Authority only (projection lost: test 1) | Refuses. A moved socket still refuses. | Refuses | **Unfenced.** Reachable only through projection loss, or through power-loss reordering if C-1 fails. |

**B-1 is closed for crash interruption, given C-1.** The authority-only state is no longer an interruption placement. It is a media or operator loss case, and it falls under the power-loss persistence gate you list.

### Location (B-2)

`<normpath(data_dir)>.upgrade-custody` is pinned under the data directory's parent. The parent is checked for owner and mode and for `samestat` against the path, and it must have the same `st_dev` as the cluster. Its identity is bound in the record and rechecked by fd in both `write_prepared` and `require_prepared`. This closes the tmpfs case and the socket-drift case.

Residuals. All fail closed or belong to later gates:
- `normpath` does not resolve symlinks. A different spelling of `data_dir` (a symlink, or a relative path) combined with projection loss reaches a different authority path. The projection itself is found under any spelling that reaches the directory.
- A data directory that is its own mount point always refuses prepare, because its parent is on a different device. Record this as a profile limit.
- `st_dev` is not stable across reboots on some stacks (device-mapper, re-enumeration). Later readers that recheck `custody_parent` after a reboot will refuse spuriously. Use a filesystem UUID before any post-reboot reader relies on it.
- Mode was relaxed from `== 0o700` to `& 0o022 == 0`. That is acceptable for integrity, since the authority itself is `0600`.

### Enrollment (B-3): not closed

`"enrollment": new_id()` is a fresh nonce created alongside `attempt`. F15-01 requires the projection to bind "the same instance, enrollment and attempt". The 0.15 disposition frames enrollment as a current enrolled authority, which already exists, so a nonce cannot be cross-checked against anything.

This is safe today, because every reader refuses on presence. It is a gate-B blocker.

**Smallest repair:** source the field from the instance's enrollment record. If this prepare is itself meant to be the enrollment act, define it that way in D4 and require later readers to cross-check the projection against the authority.

### Worker regression: closed by inspection, not demonstrated

The new worker gate is:
- `require_absent`;
- `require_no_source_stage`, which restores the pre-`7a2e3b3` check;
- accept `None`, or `version` that is exactly the `int` 1 with no `attempt` key.

Bools and floats are excluded. This restores startup on a valid legacy v1 journal. It refuses when:
- the record is v2;
- the record is v1 but carries `attempt`;
- the authority exists, whatever the journal says.

**The delta adds no worker fixture.** The closure currently rests on the follow-up run that is still in progress.

**Smallest repair:** a worker startup matrix with these cases:
1. No records → starts.
2. Valid v1 → starts.
3. v1 with `attempt` → refuses.
4. v2 without authority → refuses.
5. Malformed JSON → `startup_refused` (exercises C-2).
6. Valid v1 with authority present → refuses.

### Other notes

- If `write_prepared` refuses or raises after the projection is written (parent swapped, `EEXIST`), a projection-only state is left behind that needs manual retirement. This fails closed, and the retirement path is still owed.
- An `EEXIST` collision is still a raw `OSError`.
- The tests now exercise projection loss (test 1) and interruption before the authority (test 2). Under the new ordering, those are the right two placements.

---

## 3. Later gates (unchanged, unqualified)

- Power-loss media persistence: C-1 plus a real power-cut or `dm-flakey` run.
- Supervisor custody.
- Both actual writer-exclusion checks.
- Operator exclusion of old workers.
- Predecessor-binary behavior at the actual service surface.
- Full capture and release.
- A retirement path.
- Verification that both leases are held and the cluster is stopped.
- Projection and authority cross-checking by readers (B-3).

---

## 4. Evidence and limits

**Not examined:**
- `daemon.write_launch_record`, `read_launch_record` and `require_no_launch_record` (C-1, C-2);
- the body of `require_absent` (C-3);
- the rest of `_log_rows` after the join;
- `Server.cluster_identity()`, including which inode supplies `device`;
- `restore.require_no_source_stage`;
- the predecessor daemon and worker code;
- the broad run and the follow-up worker run;
- any run at `a578cf3`.

**About the logs:**
- `exact-predecessor-final.log` binds the verifier at `7a2e3b3`, not `a578cf3`.
- `counterfactuals.log` carries no commit binding, and none of its four mutants targets this delta's changes.

**Limits of the provided DDL:**
- It is an excerpt, not bound to a migration file or commit.
- `canonical.segment` is truncated mid-definition.
- It omits `upms_meta.tenant`, RLS policies, triggers, grants and the `history` schemas.
- It shows declared constraints, not a live catalog. The new fixture shows that drift is possible, which is why the defense-in-depth repairs matter.
- R-2's reachability depends on multi-tenant facts that the excerpt does not settle.

**Untested in this delta:**
- an extra-row R-1 case;
- the two single-line revert mutants;
- cross-tenant exclusion;
- the worker startup matrix;
- predecessor-binary behavior in the authority-only state;
- reordering under power loss.