# Independent review: UPMS 16c recovery-image profile source verifier

**Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), tool-free, no repository or runtime access.
**Subject:** implementation commit `23b4ac269143a92882ce2265ce89ec93257b1da5` against baseline `17f74af3a93ff8f436b3b026789853ba951afb64`.
**Inputs, by the digests the packet supplied:**

| Input | SHA-256 |
|---|---|
| `exact-code.diff` | `861f5593…2dc` |
| `UPMS_Migration_Contract_0_15_Review_Disposition.md` | `32b225c2…39e` |
| `starting-cut-final.log` | `81069012…83a` |

I did not recompute these digests. I also could not confirm that the diff is the exact `17f74af..23b4ac2` range.

## Scoped verdict

**Provisional NO-PASS** for the claim of "exact old canonical rows plus an independently matched four-table delta."

- The overall design is sound. It uses a signed prefix, a keyed chain, exactly six suffix entries, full-row projection of every untouched table, an AEAD-verified result and payload, and a closed-world object inventory.
- F-1 and F-2 below are certain in mechanism. Whether they can be exploited depends on schema-44 DDL that I could not see.
- If the DDL shows that the named column lists are exhaustive and that `log_position` and `result_ref` are unique per tenant, both findings become robustness repairs. The verdict would then be PASS with the limits listed below.
- This verdict grants no qualification or write authority.

## Unsafe acceptance (conditional on schema)

**F-1 (High). The delta rows are validated against open-world column lists.**
`_projection` removes whole rows from four tables. `_suffix` and `_log_rows` then check only the columns they name:

- **`backup_inventory`:** 22 listed columns.
- **`result_record`:** operation, outcome, position, time, error, and the sealed content through `open_result`.
- **`idempotency`:** nine columns.
- **`key_inventory`:** `state`, `wrapped_key <> ''`, position and time, plus the fields `open_result` uses.

Any other column on those rows goes uncompared. Examples would be a retention, expiry, deletion, digest, request or audit field.

*Counterexample shape:* with writers excluded, set an unlisted column such as `key_inventory.retired_at` or `backup_inventory.<expiry>` on the copy's own rows. The authenticated log is untouched, every listed check holds, and the verifier returns PASS. This contradicts F15-02: "fields lacking an approved comparison refuse."

*Repair:* compare each excluded row's complete `to_jsonb(row)` to an expected object. Use an explicit allowlist for the derived keys and refuse on any key outside it. Add a fixture that mutates one unlisted column per table.

**F-2 (Medium). Duplicate log positions collapse, and the `idempotency` exclusion is not pairwise.**

- `_log_rows` builds `{row[0]: row[1:]}`, so two rows with the same `log_position` silently become one, and which one survives depends on row order.
- The `idempotency` exclusion is `result_ref = ANY(R) AND log_position = ANY(P)`, which removes every cross-pairing, not just the three true pairs.

*Counterexample, if there is no `UNIQUE(tenant_id, log_position)` and no uniqueness on `result_ref`:* insert an extra row X with `result_ref = R1` and `log_position = last+3`, keyed so it does not collide with the primary key.

- When the genuine `last+3` row wins the dict, `_log_rows` passes.
- The projection drops X because it matches the cross-product.
- The verifier returns PASS with an unauthenticated `idempotency` row present.

*Repair:* refuse duplicate keys while building the dict, and exclude on `(result_ref, log_position) IN (VALUES …)`.

**F-3 (Medium, role boundary). Row visibility is not pinned.**
`_snapshot` checks the isolation level, read-only mode and time zone, but not the role's row visibility.

- If any canonical table has RLS and the caller's role neither owns it nor has `BYPASSRLS`, policy-filtered rows disappear from both the projection and the payload scan. A forged row that the policy hides would then pass.
- `information_schema.tables` is also privilege-filtered. That case fails closed against the manifest table set, but only by accident.

Role topology belongs to the caller, but a PASS should not quietly depend on it.

*Repair:* run `SET LOCAL row_security = off` in `_snapshot`. PostgreSQL then raises an error instead of filtering. Use `pg_class`/`pg_namespace` for the table set.

## Robustness and valid-case defects

- **F-4 (Low).** The `key_inventory` exclusion `NOT (subject_ref = ANY(R) AND key_kind = 'unit_data')` is null-unsafe. A source row with a NULL `subject_ref` and `unit_data`, or a NULL `key_kind` with a subject in R, evaluates to NULL and is dropped from the source side only. The `idempotency` branch already uses `IS NOT TRUE`; use the same form here. This is harmless only if both columns are `NOT NULL`.
- **F-5 (Low).** Text rendering through `to_jsonb(...)::text` depends on unpinned session settings: `extra_float_digits`, `IntervalStyle` and `bytea_output`.
  - Mismatched settings between the two sessions cause false refusals.
  - A low `extra_float_digits` on both sessions can make different float values render identically.
  - *Repair:* pin these settings in `_snapshot`.
- **F-6 (valid-case, unverified).** In `_log_rows`, `not 0 < row[6] <= last` raises `TypeError` if a void or disposition `idempotency` row carries a NULL `commit_position`. That surfaces as `log_decisions`, so a legitimate history containing a void would refuse. None of the nine tests puts a void or disposition in the prefix.
- **F-7 (valid-case limits).** Several legitimate shapes refuse, and these refusals are not documented as profile limits:
  - multipart `PART` entries inside the suffix (the alternating-kind check rejects them);
  - a copy publication that demotes a previous `current` copy, because an old row changes;
  - any payload owner other than `event`.

## Reliance beyond stated boundaries

- **The anchor's content is not bound to `selected`.** The verifier checks only the anchor's table set, per-table row counts, the tenant row's cut, and its decision rows against the signed prefix. Any other anchor content that keeps those counts is trusted as "the archive." The docstring should say plainly that the caller proves the anchor is `test_restore(selected)` and that this function does not.
- **`archive_name` is caller-supplied.** It is checked against the record but never against the archive's actual file name.
- **The suffix is authenticated only by the log key and the result key.** It is not signed by the archive signer. A holder of the log key plus KMS access could fabricate the three transitions, and `archive_id` and `name` come from a manifest the forger can also read. The verifier never observes the copy at its target. This is within "signature/custody" as a caller obligation, but the PASS proves record consistency, not that the copy was published.
- **Latest-position custody.** A truncated original log is caught only when the dropped entries have `idempotency` rows. Non-operation tail entries, such as typed erasure or maintenance entries, would vanish unnoticed. This is a stated caller obligation.
- **Cache freshness.** `cache=False` bypasses the cached unit-key unwrap. The diff does not show whether the scope key or KMS layer caches the KEK.
  - The test only flips wrapper bytes.
  - It does not cover a scope key that is retired or absent after an earlier cached use.
- **Filesystem.** The scan cannot be atomic with the DB snapshot. Interleavings fail closed for creations and deletions, but not for a same-name file swap, which writer exclusion is meant to prevent.
  - `recovery_inventory` inspects only `staging` and `objects`; the diff does not show what else lives under the store root.
  - `get()` reopens each file by path after the `lstat`.
  - Ownership and permissions are not checked (caller obligation).
- **Erasure residue is file-only.** `unit_data` keys left `live` for tombstoned units are not checked, and neither is sealed content tied to them. Such residue is accepted whenever the archive carries it too. "Typed log erasure" is the caller's, but key residue is a separate class and is not named.
- **Duplicate live keys.** In `_payloads`, `fetchone()` on a key query that may return several live keys picks one arbitrarily. This is bounded by anchor equality.
- **Non-canonical schemas.** Only `canonical` is projected, and the `upms_meta` tenant row is compared without its positions. If schema 44 has history or other `upms_meta` tables, F15-04's "canonical/history" scope is not met here.
- **`search_path`.** Unqualified `to_jsonb` and `lower` are mostly protected because `pg_catalog` is searched implicitly first. The verifier does not pin `search_path`.

## Evidence assessment

The nine passing tests show the intended refusals:

- an authentic older prefix;
- a wrong copy name;
- a changed old value with the head and counts intact;
- a missing decision row or retired result key;
- a cached wrapper;
- missing or altered payload bytes;
- an unowned or staged object;
- an unlogged capture;
- tombstone residue.

They use the real write owners on schema 44 with superuser connections.

**Gaps in the evidence:**

- The test log carries no commit, interpreter or PostgreSQL binding.
- Every test uses a single fixture shape with one copy, no void and no multipart.
- Only superuser connections are used, with no RLS or restricted role.
- None of the following is mutated or tested:
  - an unlisted delta column (F-1);
  - a duplicate or cross-paired `idempotency` row (F-2);
  - a substituted anchor;
  - middle-state `replayable_state` fields or the writer principal;
  - `backup_config`;
  - session settings;
  - the scope-key cache;
  - a mid-scan filesystem race.
- The "interrupted publication" test refuses as `payload_unverified`, which hides the distinct `unfinished_publication` cause.

**Examined:** the full diff, the D4 0.15 disposition (F15-01 to F15-05) and the test log.
**Not examined:**
- schema-44 DDL, including constraints, RLS and the full column sets;
- `restore._chain`, `archive.validate` and `test_restore`;
- `ArchiveCopy`;
- `unwrap_with_time` and the KMS cache;
- the `open_result` SQL;
- `parse_payload_ref`;
- the `ObjectStore` layout and `get`;
- the D3 text;
- the actual run.

## Required before PASS

1. Closed-world full-row comparison of all excluded delta rows, with a mutation test per table (F-1).
2. Refuse duplicate positions and use pairwise exclusion (F-2).
3. `row_security = off` and a catalog-based table set (F-3).
4. A null-safe `key_inventory` exclusion and pinned rendering settings (F-4, F-5).
5. A void or disposition fixture, or a documented refusal (F-6).
6. Document the anchor-binding and suffix-authentication limits in the docstring.