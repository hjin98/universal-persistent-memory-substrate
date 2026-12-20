# UPMS Gate B: owner decision on the 0.42 §B3.2 source sort-spill challenge

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

## The challenge

GPT-6.2 Sol raised it in run `s16cb3d` while continuing the B-3 glue amendment r2. It is recorded in the r2 implementation report, which was uncommitted at the time of this decision:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r2_2026-12-19.md` (state at decision) | `4e7e6b9940ddabdf6622429f47fa49209d28b3dc5e34d17b564b464bf14eb8f5` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` (ratified 0.42) | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |

0.42 §B3.2, "Reachable allocations", says: "The source postmaster's working directory is the pinned source directory. Its `TMPDIR` and sort-spill locations point into `scratch:verify`." The §B3.4 witness says: "Forced sort spill lands only in `scratch:verify`."

The pinned PostgreSQL 16.15 does not use `TMPDIR` for sort spill. It writes temporary files to `temp_tablespaces` or, with none set, to `base/pgsql_tmp` under the default tablespace, which is the source data directory on the `instance` allocation. Sol's fixture run reproduced this: with `TMPDIR` inside verification scratch, a forced external sort wrote two files under the source's `base/pgsql_tmp`, and the scratch stayed empty. The only route into `scratch:verify` is a tablespace. That needs `CREATE TABLESPACE` on the source, which changes the source catalog, needs an absolute location and is refused by the installed source admission (non-empty `pg_tblspc`). As written, the rule cannot be met.

## Evidence for the chosen option

Claude reran Sol's fixture probe with one change: `temp_file_limit = 0` before the same forced sort (60,000 generated rows, `work_mem` 64 kB, no parallel workers, read-only). PostgreSQL 16.15 refused the query with `temporary file size exceeds temp_file_limit (0kB)`. Its log showed one temporary file name with size 0, which it removed. Nothing remained in `base/pgsql_tmp`, verification scratch stayed empty, and the fixture sentinel recorded no real-host probe. This is one fixture run of one query shape (a sort). It does not qualify other executor paths (hash joins, hash aggregation, materialisation) or a real workload; the qualification below does.

## Decision

The owner chose between two options:

- **A.** The source never spills: a spill refuses the capture.
- **B.** The source spills into its own data directory on the encrypted instance, with a size cap and a new instance capacity term.

The owner's words, in reply to "Change the rule so the live database is never allowed to spill (option A)?": **"Yes, option A"**.

## The amendment

This replaces only the quoted 0.42 sentence about the source postmaster's spill and narrows the §B3.4 witness accordingly. All other §B3 text stands, including the verification cluster's rule that its temporary files and spill stay inside `scratch:verify` with no `temp_tablespaces`.

1. **No source spill.** The supervisor starts the source postmaster with `temp_file_limit = 0` on its command line and no `temp_tablespaces`. Neither the supervisor nor any workload it starts may raise it. Any query that needs a temporary file then fails before writing temporary-file bytes, and that failure refuses the capture or verification step as an ordinary bounded refusal. A zero-length temporary file name that PostgreSQL creates and removes in its own `base/pgsql_tmp` during that refusal is not spill.
2. **Working directory and `TMPDIR`.** The source postmaster's working directory stays the pinned source directory. Its `TMPDIR` stays inside `scratch:verify`, as before.
3. **Qualification.** Gate B evidence shows, on fixtures at the profile's admitted instance object-count bound (§B5.3), that a full capture from the source completes with no temporary file. A capture that refuses under this rule at or below the admitted bound is a qualification failure, recorded distinctly from a fault.
4. **Witness.** §B3.4's "Forced sort spill lands only in `scratch:verify`" applies to the verification cluster. For the source it becomes: a forced sort on the source refuses with no temporary-file bytes written anywhere, and `scratch:verify` is unchanged by it.
5. **Capacity.** No capacity term is added. The source writes no spill to the `instance` allocation.

## Effect

- The B-3 glue amendment r2 implements this, with fixture tests for points 1, 2 and 4 and the point 3 qualification at the admitted bound, and binds this record by hash.
- The amendment becomes part of the ratified contract with the owner's ratification of B-3 r2 and B-0d r3.
- The next revision of the 0.42 text, or of the D4 witness table and R13, should carry this wording. Until then this record governs.
