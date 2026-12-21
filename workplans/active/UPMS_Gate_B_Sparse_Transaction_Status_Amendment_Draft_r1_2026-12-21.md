# UPMS Gate B: sparse `pg_subtrans` files, amendment draft r1

**Unratified draft**
**Date** 21 December 2026 · **Protocol** SSDP 7.2.1 · **Domain** D3 (layout) and pilot profile capacity
**Author** Claude (Anthropic, Opus 5.5, the integrating session)

This answers the SERIOUS CHALLENGE F-L1-01 of `UPMS_Gate_B_Installed_Data_Dir_Layout_L1_Claude_Review_2026-12-21.md` (SHA-256 `e00f2c00f2fb7b34a154a78b42419c8fb8773b820fe1d5bb538bad558e9109c2`). It changes two ratified sentences and adds one charge rule. It needs a cross-family review and then the product owner.

## 1. The problem

Two ratified texts refuse every sparse file in the stopped `live` tree:

| Text | SHA-256 | Words |
|---|---|---|
| Layout r5 §4.1, line 83 | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` | "no file is sparse, and there are no aliases" |
| Capacity r6 §2, line 38 | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` | "Hold for a changing or unknown entry, sparse regular data, …" |

PostgreSQL 16 breaks that rule in ordinary use. `pg_subtrans` is not written to the WAL. At startup PostgreSQL clears only the pages for transactions that may still be active, so after a crash it writes the current page at its proper offset and leaves a hole before it.

Measured on PostgreSQL 16.15 with a checkpoint, *n* loop iterations with commits, SIGKILL, a normal start and a clean stop, looking at every file in the data directory:

| *n* | Sparse files after the clean stop | Size, allocated bytes | After one more clean run |
|---:|---|---|---|
| 0, 500 | none | | none |
| 3,000 | `pg_subtrans/0000` | 32,768, 16,384 | unchanged |
| 40,000 | `pg_subtrans/0001` | 65,536, 8,192 | unchanged |

No other file was sparse in these runs. The result: one crash can make a healthy database fail enrollment, PREPARE and the source launch, and no permitted action repairs it. It fails closed, so nothing unsafe follows; the rule is just impossible to keep.

## 2. Why the rule exists

- **Capacity.** A hole can fill later, or be written out in full by a copy, without the file's size changing. Counting allocated bytes alone would then understate the demand.
- **Damage.** A hole reads as zeros. In a table, index, commit-status or WAL file that can mean lost data.

Neither reason requires refusing `pg_subtrans`. Its contents matter only to transactions that are running, and a stopped cluster has none. The capacity reason is met by charging the full size.

## 3. Proposed text

**SP-1 (layout r5 §4.1, line 83).** Replace "no file is sparse, and there are no aliases" with:

> no file is sparse, except a `pg_subtrans` segment under SP-3, and there are no aliases

**SP-2 (capacity r6 §2, line 38).** Replace "sparse regular data" with:

> sparse regular data other than a `pg_subtrans` segment under layout rule SP-3

**SP-3 (new; layout §4.1, after the entry rules).**

> A `pg_subtrans` segment is a regular file directly in `live/pg/pg_subtrans` whose name is four to six uppercase hexadecimal digits and whose size is a multiple of 8,192 bytes, at most 262,144. Such a file may be sparse at a stopped observation. All other entry rules apply to it. A file there with another name, type or size holds.

**SP-4 (capacity r6 §2, line 32, end of the `L` definition).** Add:

> Charge a `pg_subtrans` segment at the larger of its allocated bytes and its size rounded up to 4 KiB.

The charge applies wherever `L` or a fit against the live limits is computed, including FIRST. A comparison with the kernel's project usage keeps using allocated bytes, because the kernel counts those.

## 4. What stays the same

- The dense rule for every other file: relation files counted by `H`, `pg_wal`, `pg_xact`, `pg_multixact`, keys, payloads and logs. A hole there still holds.
- All limits, counts, holds and the stopped proof. The extra charge is less than 256 KiB per segment.
- Images. A captured image is a logical dump and does not carry `pg_subtrans`.

## 5. Options considered

| Option | Verdict |
|---|---|
| (a) Exempt `pg_subtrans` only, charged at full size | **Proposed.** It covers the observed case and keeps the damage check everywhere else. |
| (b) Limit the dense rule to relation files | Rejected. It would accept a hole in `pg_xact` or `pg_wal`, where zeros can mean lost data. |
| (c) Rewrite the file densely before the check | Rejected. It writes into a stopped data directory that Gate B only reads. |
| (d) Keep the rule and restart until the file is dropped | Rejected. The hole survived another clean run, and PostgreSQL drops the file only after many more transactions. |

## 6. Limits

- The evidence is one PostgreSQL version on one ext4 filesystem and one kind of workload. It shows that `pg_subtrans` can be sparse; it does not prove that no other file ever can. Another case would hold, and would need its own evidence.
- A hash index can also leave holes in a relation file. UPMS has none, and such a file still holds.

## 7. Implementation and witnesses after ratification

Change `check_live_project` in the service and the resident walk in the owner tool, plus the fit at FIRST. Witnesses:
1. A real PostgreSQL directory after crash, recovery and clean stop passes FIRST and PREPARE.
2. The same hole in `pg_xact`, `pg_wal`, a relation file and a payload each holds.
3. In `pg_subtrans`: a wrong name, a wrong size, an oversized file and a link each hold.
4. A tree that fits by allocated bytes but not by the SP-4 charge holds.

## 8. Authority content

Material realized record: the size, allocated bytes and charge of the files, in the existing READER counters. No new record. Reader: the owner and later maintainers. Product inspectability surface: none.
