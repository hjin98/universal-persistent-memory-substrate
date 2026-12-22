<!-- Gemini Helium (high effort, Antigravity CLI) review of 5e0ee46, run on an export by Claude's brief, 21 December 2026. It rechecks the points of its own second review. Recorded unchanged below. -->

# Delta review: repairs to the sparse status-file code (R3)

**Verdict (sparse rule):** **PASS** — **R2-S1**, **R2-S3**, and **R2-S4** are closed, and **R2-S2** is closed for a sparse tree outside one coarse `st_ctime_ns` clock tick (its residual inside one tick matches R3 report §4). No High- or Medium-severity defect remains in the repaired sparse rule, nothing lawful is newly refused, and no code change is required before binding for test fixtures.

No **SERIOUS CHALLENGE** to ratified sparse amendment r5 §4 or §10, and none to R3 report §4. B-2 and B-5 were not re-reviewed.

All four "After" SHA-256 hashes in R3 report §6 match this export, `LAYOUT_SHA256` in `ops-draft/upms-luks.sh:76` matches `src/upms/instance_layout.py`, and r5 matches the hash bound by `workplans/active/UPMS_Owner_Ratification_Gate_B_Sparse_Transaction_Status_r5_2026-12-21.md`. `review-evidence/mutants.out` confirms 4 unmutated controls and 33 mutants, all `ok` (37 entries total plus `all as expected`).

---

## Answers to the review questions

### 1. Are R2-S1, R2-S2 and R2-S3 closed at enrollment (FIRST), at PREPARE and at the source launch?

All three callers still invoke the same `instance_layout.sparse_segments` and `instance_layout.resident_use` bracketed around `quota.check_descendants`, between positive stop checks on the held `pg` descriptor:
- **FIRST:** `ops-draft/upms-luks.sh:2010–2016` (using `self.owner` and pinned `LAYOUT_SHA256`).
- **PREPARE:** `src/upms/gateb_entry.py:561–574` via `check_live_project` (`src/upms/gateb_recovery.py:46–53`, using `os.geteuid()`).
- **Source launch:** `src/upms/gateb_b3_helper.py:240–254` via the same `check_live_project`.

Check by finding:
- **R2-S1 is closed.** `sparse_segments` (`src/upms/instance_layout.py:144–161`) now stores `(st_dev, st_ino, st_mode, st_size, st_blocks, st_ctime_ns)` per sparse segment, and when `found` is non-empty, also checks `not os.listdir(prepared)` and stores the same 6-tuple for `(pg, segments, prepared)` under `found["directories"]`. Writing a byte into a hole, truncating from 2 to 3 pages, and `chmod 0o666` were all **reproduced as refused** even inside the same `st_ctime_ns` tick; replacing `pg_subtrans` with a new directory holding the moved segment was refused in all 5 tries (new inode).
- **R2-S2 is closed for a sparse tree outside one coarse clock tick.** Renaming `live/pg` within the same parent updates `pg`'s `st_ctime_ns` (**reproduced**: `before != out`), so leaving a valid-tagged decoy at `live/pg` for `quota.check_descendants` makes the second `sparse_segments` reading differ (**reproduced**: `r2s2_swap_leave_decoy_outside_tick_eq: False`). Inside one tick (when `pg` also changed within that tick before reading #1), swapping `live/pg` out and restoring it before reading #2 still bypasses the quota walk (**reproduced**: `r2s2_swap_and_restore_same_tick_bypass: True`), which falls under report §4's disclosed one-tick exception.
- **R2-S3 is closed.** `resident_use` (`src/upms/instance_layout.py:175–176`) now exempts only `f"{path}/{name}" in sparse`. The sentinel key `"directories"` cannot match `f"{path}/{name}"` because `os.fwalk(".", ...)` always yields paths starting with `"."` containing `"/"`. Hardlinking a sparse segment to another name or moving it to the `live` root before `resident_use` were both **reproduced as refused** (`live_instance_inventory_unproved`).

**Attempting to break report §4:**
- The core claim holds for the compared fields and `st_ctime_ns` (when at least one sparse segment was found). Overwriting an already-allocated byte, setting `user.project`, hardlinking and unlinking, renaming out and back, and creating/unlinking a `pg_twophase` entry were all **reproduced** as slipping through inside one `st_ctime_ns` tick, matching §4's stated exception.
- Two narrow wording caveats in §4 are recorded as **R3-S1** (Low): *"A cluster stopped for longer than that has no such file"* assumes nothing touched metadata/xattrs/entries since stop (and no backward clock jump), and *"the three directories"* applies only when at least one sparse segment was found.

### 2. Are the report's two declined suggestions right?

1. **Declining `st_mtime_ns`:** **Mostly right, with one narrow edge case (R3-S1, Low).** For ordinary writes, `truncate`, and metadata changes, `mtime` and `ctime` come from the same coarse tick, so inside one tick both stay unchanged (**reproduced**: `overwrite_allocated_byte: mtime_changed=False, same_ctime=True`) and outside one tick `ctime` already moves. The one exception is an explicit `utimensat` setting `mtime` to a timestamp outside the current tick while `ctime` stays in the same coarse tick (**reproduced**: `utimensat_past_mtime: eq=True same_ctime=True mtime_changed=True`). Because SP-3 places no rule on `mtime` and an unexcluded writer could restore it anyway, leaving `st_mtime_ns` out does not violate SP-3; only *"adds nothing"* is slightly overstated.
2. **Declining to change `ProjectQuota.check_descendants`:** **Sound for the scope of the sparse rule.** On a sparse tree outside one tick, swapping `live/pg` is caught by `state(pg)`. On a dense tree (`found == {}`), swapping `live/pg` to a valid-tagged decoy still succeeds even outside one tick (**reproduced**: `r2s2_dense_swap_leave_decoy_outside_tick: eq=True s1={} s2={}`), and on a sparse tree a depth-2 non-sparse entry such as `live/pg/base/1/16384` can be swapped without moving `pg`, `pg_subtrans`, or `pg_twophase`'s `ctime` (**reproduced**: `sparse_tree_depth2_base_swap_outside_tick: eq=True`). Both are pre-existing quota-walk exposures outside SP-3 (which leaves dense-file rules unchanged), and report §2 states the dense-tree exposure plainly. Recorded as **R3-S4** (Low) so it stays visible.

### 3. Did the repair open anything new, or refuse something lawful?

- **Nothing new opened.** `sparse_segments` only adds fields and directory checks; `resident_use` only narrows the exemption from inode to exact path. No caller iterates over `sparse_segments`'s keys (confirmed by `grep`).
- **Nothing lawful refused.** `resident_use` and `quota.check_descendants` are read-only and update at most `st_atime`, which is not in `state(info)`. All-hole and half-allocated-page segments remain admitted, and dense clusters skip `found["directories"]`.
- One behavioral shift on an *unlawful* case: when a `postmaster.pid` appears during FIRST's walk on a sparse tree, the second `sparse_segments` reading now sees `pg`'s changed `ctime` first and raises `"held: A5 resident type or charge unproved"` instead of the closing stop check's `postmaster.pid` message (`tests/test_gateb_owner.py:1014–1015`). It still fails closed before enrollment, and the closing `stopped_source` check remains exercised by the `state` case and the `first-no-last-stop` mutant.

### 4. Is what remains open stated honestly, and may it wait?

**Yes.** R3 report §§2–3 honestly state that:
- the **full test suite** on this state is still owed (**must run before binding**);
- `S_ISREG` and `O_NOFOLLOW` have no mutants (both pre-checked by `check_live_inventory`);
- the carried open items remain open: source launch's own mid-check `pid`/`prepared` cases (`tests/test_gateb_b3_glue.py:1890–1900`), Witness 4's `1,024 MiB` vs `16 MiB` non-WAL comparison and real capture (`tests/test_gateb_b3_glue.py:2539–2545, 2570–2572`), duplicate reads, and the raw `OSError` at `src/upms/gateb_entry.py:572`.

Per R2, Witness 4's `16 MiB` / real-capture check and the full test suite belong in the binding checklist; the remaining witness symmetry, duplicate-read, and error-name items **may wait**. Note one small cross-reference typo (**R3-S2**): R3 §2 writes `"R2 §2"` where those items appear in **R2 §3** (and **R2-S5**).

---

## Findings

### Must repair before binding for test fixtures

**None** in the sparse-rule code. (The full test suite and Witness 4's `16 MiB` / real-capture check stay owed in the binding checklist, as already noted in R3 §3 and R2.)

### Can wait (Low notes)

#### R3-S1 · Low · Minor wording overstatements in report §§2 and 4

- **Where:** `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R3_2026-12-21.md` §2 (*"every write and every call that sets it also moves the change time, so it adds nothing"*) and §4 (*"the three directories"*, *"A cluster stopped for longer than that has no such file"*).
- **Concrete case:** Inside one coarse `st_ctime_ns` tick, calling `utimensat` to set `mtime` to a past timestamp changes `st_mtime_ns` while `st_ctime_ns` stays identical. Separately, a cluster stopped hours ago can still have a file or directory with a fresh `ctime` if an operator, copy step, or unexcluded writer touched metadata/xattrs right before the check (or if the wall clock stepped backward); and `found["directories"]` is recorded only when at least one sparse segment is found.
- **Reproduced or reasoned:** **Reproduced** for `utimensat_past_mtime` (`eq=True same_ctime=True mtime_changed=True`); **reasoned** for §4's two caveats.
- **Smallest repair:** In the next revision of the report, qualify §2 for explicit `utimensat` calls inside one tick, and clarify in §4 that the three-directory check applies when a sparse segment is listed and that *"stopped for longer"* means untouched since stop with a monotonic wall clock.

#### R3-S2 · Low · Wrong section reference in report §2

- **Where:** `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R3_2026-12-21.md` §2 (*"The other items of R2 §2 stay open"*).
- **Concrete case:** R2 §2 discusses holding directories versus segment descriptors; the listed open items (launch's own late cases, 16 MiB line and real capture, duplicate reads, raw error name at PREPARE) are in **R2 §3** (and **R2-S5**).
- **Reproduced or reasoned:** **Reasoned** by comparing R3 §2 to R2 §§2–3.
- **Smallest repair:** Change `"R2 §2"` to `"R2 §3"` in the next report revision.

#### R3-S3 · Low · Minor mutant-coverage omissions

- **Where:** `review-evidence/mutants.py`.
- **Concrete case:** There is no mutant isolating `segments` inside `(pg, segments, prepared)` (e.g., creating and unlinking a dense file in `pg_subtrans` after a tick rollover so `pg`'s `ctime` does not move), nor isolating `st_dev` / `st_ino` inside `state(info)`. `S_ISREG` and `O_NOFOLLOW` are already honestly noted as uncovered in R3 §2.
- **Reproduced or reasoned:** **Reasoned** by reading `review-evidence/mutants.py` and `review-evidence/mutants.out`.
- **Smallest repair:** Optional follow-up: add a test/mutant for a non-sparse file added and removed inside `pg_subtrans` without touching `pg`, and mutants dropping `st_dev` or `st_ino` from `state(info)`.

#### R3-S4 · Low (pre-existing, outside SP-3) · `ProjectQuota.check_descendants` remains unbound to held `pg`

- **Where:** `src/upms/gateb_project_quota.py:129–162`, `src/upms/gateb_recovery.py:50–53`, `ops-draft/upms-luks.sh:2010–2014`.
- **Concrete case:** On a dense tree (`found == {}`), swapping `live/pg` to a valid-tagged decoy before `quota.check_descendants` is not caught even outside one tick. On a sparse tree, swapping a depth-2 non-sparse entry (such as `live/pg/base/1/16384`) does not move `pg`, `pg_subtrans`, or `pg_twophase`'s `ctime` even outside one tick.
- **Reproduced or reasoned:** **Reproduced** (`r2s2_dense_swap_leave_decoy_outside_tick: eq=True s1={} s2={}` and `sparse_tree_depth2_base_swap_outside_tick: eq=True`).
- **Smallest repair:** None required for the sparse-rule delta. If the owner later wants to close the pre-existing quota-walk race for dense trees and non-sparse entries, bind `./pg` (and traversed subdirectories) in `ProjectQuota.check_descendants` to the held descriptors.

---

## Files read, commands run, and what was not examined

- **Files read:** `review-evidence/change.diff`, `review-evidence/mutants.py`, `review-evidence/mutants.out`, `workplans/active/UPMS_Gate_B_Sparse_Status_R2_Gemini_Review_2026-12-21.md`, `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R3_2026-12-21.md`, `workplans/active/UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r5_2026-12-21.md`, `workplans/active/UPMS_Owner_Ratification_Gate_B_Sparse_Transaction_Status_r5_2026-12-21.md`, `src/upms/instance_layout.py`, `src/upms/gateb_recovery.py`, `src/upms/gateb_project_quota.py`, `tests/gateb_sparse.py`, and the cited sections of `src/upms/gateb_entry.py`, `src/upms/gateb_b3_helper.py`, `ops-draft/upms-luks.sh`, `tests/test_gateb_owner.py`, `tests/test_gateb_recovery.py`, `tests/test_gateb_integration.py`, and `tests/test_gateb_b3_glue.py`.
- **Commands run:** `ls` (workspace and `review-evidence/`), `sha256sum` (the four changed files in R3 §6 and r5), `grep` (recorded tensions in `workplans/README.md` and `history/SEMANTIC_EVOLUTION.md`; `stopped_source` / `stopped_system_identifier` definitions; `sparse_segments` and `LAYOUT_SHA256` references), and two short single-threaded `python3` temporary-directory probes against `upms.instance_layout.sparse_segments` and `upms.instance_layout.resident_use`.
- **Not examined / not run:** Skill files outside this export (excluded by the export's isolation limit); B-2 and B-5 code or tests; any test module or suite; PostgreSQL; the owner tool; Git history; external run/mutant logs; real ext4 project quotas (`FSGETXATTR`/`FSSETXATTR`), mounts, locks, or recovery runs. No files were edited and no agents were started.

---

## Closing answers

- **Material findings:** No High- or Medium-severity findings in the repaired sparse rule. Four Low notes: **R3-S1** (report §§2 and 4 wording caveats; `utimensat_past_mtime` reproduced, §4 caveats reasoned), **R3-S2** (R3 §2 cites `R2 §2` instead of `R2 §3`, reasoned), **R3-S3** (minor mutant omissions for `segments` alone and `st_dev`/`st_ino`, reasoned), and **R3-S4** (pre-existing unbound `ProjectQuota.check_descendants` on dense trees and depth-2 non-sparse entries, reproduced). No agents were launched.
- **Realized results and null envelope:** This review ran two short single-threaded temporary-directory probes of `instance_layout.sparse_segments` and `instance_layout.resident_use` and inspected source, test, diff, and mutant-output files; it produced no Gate B result and prepared no gate evidence. It did not examine or run PostgreSQL, the owner tool, any test module or suite, real `FSGETXATTR`/`FSSETXATTR`/project quotas, mounts, locks, or recovery runs; the probes ran on the host's temporary filesystem without sockets or a cooperating-writer context.
- **Variants:** One code candidate (the applied R3 diff) was reviewed with no repository edits. Two sequential Python probes ran: the first checked same-parent directory rename, R2-S2 outside and inside one tick, and R2-S1 mutations (stopping with a helper typo on the last two cases); the second finished `overwrite_allocated_byte` and `utimensat_past_mtime`, confirmed `same_ctime=True` explicitly for `write_byte_in_hole`, `xattr_user_project`, `hardlink_and_unlink`, `truncate_2_to_3`, and `chmod_0666`, and probed R2-S3, dense-tree R2-S2, and a depth-2 non-sparse swap. All outcomes are reported above.
- **Recorded tensions against accepted authority:** Searched `workplans/README.md` and `history/SEMANTIC_EVOLUTION.md` for `sparse`, `SP-3`, `SP-4`, `F-L1-01`, `F-SP4-06`, `pg_subtrans`, and `SERIOUS CHALLENGE`, and read r5 and its owner ratification record. F-L1-01 is resolved by ratified r5, and F-SP4-06 is met by the held directory descriptors and full state comparison in `sparse_segments` (with the stated one-tick residual in R3 §4 and pre-existing quota-walk scope noted in **R3-S4**). No contradiction was found in ratified r5 itself. Git history, external run logs, and prior raw PostgreSQL/mutant artifacts were outside this export and could not be reached.

