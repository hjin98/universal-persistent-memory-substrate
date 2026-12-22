<!-- Gemini Helium (high effort, Antigravity CLI) review of 916b458, run on an export by Claude's brief, 21 December 2026. It rechecks the points of its own first review, so Codex was not tried again. Recorded unchanged below. -->

# Delta review: repairs to the sparse status-file code (R2)

**Verdict (sparse rule):** **PASS with repairs** — **R1-S1** and **R1-S3** are closed in code (both verified by probe), **R1-S6**'s `owner` argument is fixed, **R1-S4** and **R1-S5** are stated honestly, and nothing lawful is newly refused. No High-severity bypass remains. Two Medium repairs (**R2-S1**, **R2-S2**) and a short report-wording correction (**R2-S4**) should land before binding this code for test fixtures. B-2 and B-5 were not re-reviewed.

**SERIOUS CHALLENGE** to `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R2_2026-12-21.md` §1 (*"If the readings are equal, no listed segment changed between them"*) and §3 (*"The change time already covers the mode"*): both statements are false inside a single coarse filesystem `st_ctime_ns` tick (and contradict §4's own clock-tick limit). **No challenge** to ratified sparse amendment r5 §4 or §10.

All seven "After" SHA-256 hashes in R2 report §6 match this folder, `LAYOUT_SHA256` in `ops-draft/upms-luks.sh` matches `src/upms/instance_layout.py`, and r5 matches the hash bound by `workplans/active/UPMS_Owner_Ratification_Gate_B_Sparse_Transaction_Status_r5_2026-12-21.md`. `review-evidence/mutants.out` confirms 4 unmutated controls and 26 mutants, all `ok`.

---

## Answers to the review questions

### 1. Are R1-S1, R1-S2 and R1-S3 closed at enrollment (FIRST), at PREPARE and at the source launch?

All three callers (`ops-draft/upms-luks.sh:1998–2016`, `src/upms/gateb_recovery.py:46–53` via `src/upms/gateb_entry.py:561–574` and `src/upms/gateb_b3_helper.py:240–254`) share `instance_layout.sparse_segments` and `instance_layout.resident_use`, bracketed by positive stop reads on the held `pg` descriptor.

- **R1-S1 is closed.** `sparse_segments` (`src/upms/instance_layout.py:145–148`) opens `pg_subtrans` and `pg_twophase` with `READ | os.O_DIRECTORY` (which includes `O_NOFOLLOW`) relative to the held `pg` descriptor and reads entries by basename. Replacing `pg_subtrans` with a symlink was **reproduced as refused** (`NotADirectoryError: [Errno 20] Not a directory: 'pg_subtrans'`).
- **R1-S3 is closed for `resident_use`, not for `quota.check_descendants`.** `resident_use` (`src/upms/instance_layout.py:166`) checks `path != "./pg" or os.path.samestat(os.fstat(parent), os.fstat(pg))`. Swapping `live/pg` to a dense decoy during `resident_use` was **reproduced as refused** (`live_instance_inventory_unproved`). However, `ProjectQuota.check_descendants` (`src/upms/gateb_project_quota.py:129–162`) still walks from `live` by name without binding `./pg` to the held `pg` descriptor (**R2-S2**).
- **R1-S2 is closed outside one coarse `st_ctime_ns` tick, not inside it.** Persistent changes that violate SP-3 directly (`st_nlink > 1`, `st_size > 32 * 8192` or non-page-multiple, bad name, non-empty `pg_twophase`, symlinked `pg_subtrans`, inode replacement) are now refused regardless of the clock. The report's argument that two equal readings bind all conditions of SP-3 to one moment breaks in three ways:
  1. **Same-tick in-place changes (`R2-S1`):** Because `found` stores only `(name, info.st_ctime_ns)` (`src/upms/instance_layout.py:154`), a change within the same coarse clock tick that leaves SP-3 satisfied produces two equal readings. Reproduced with `same_ctime=True`: writing a byte into a hole (FIRST charges `0` bytes for `4,096` allocated bytes), truncating from 2 pages to 3 pages, `chmod 0o666`, setting `user.project`, hardlinking and unlinking, renaming out and back, and replacing `pg_subtrans` with a new directory holding the moved segment.
  2. **Unbound `quota.check_descendants` (`R2-S2`):** Even *outside* one clock tick (e.g., on a cluster stopped long ago), swapping `live/pg` to a valid-tagged decoy after `resident_use` and before `quota.check_descendants` lets the decoy satisfy the project-tag check while both `sparse_segments` calls read the real held `pg` descriptor.
  3. **Transient `pg_twophase` entries:** A prepared-transaction file created and removed between the two readings is not seen (already disclosed honestly in R2 report §4; reproduced).

### 2. Report §2 holds the two directories, not each file, and says this meets r5 §10. Is that right?

**Only partly.**

- Holding `pg` across the whole check and holding `pg_subtrans` and `pg_twophase` open with `O_NOFOLLOW | O_DIRECTORY` inside each `sparse_segments` call closes the symlink and per-call directory-swap gaps. That matches the directory-pinning part of r5 §10.
- The claim *"That would not detect more here, because the second reading finds a replaced file by its identity and change time"* overstates what the code does:
  1. It is accurate for a **replaced inode** (new `st_ino`), not for **in-place changes** (`st_blocks`, `st_size`, `st_mode`, `st_mtime_ns`, project ID) or **same-tick** rename/link-and-revert, nor for a replaced `pg_subtrans` or `pg_twophase` directory (whose `(st_dev, st_ino)` are not compared across the two calls).
  2. Holding each sparse segment fd inside `sparse_segments` would let the check read `FSGETXATTR` (project ID) directly on the held inode and recheck `samestat` against `segments` while `pg_twophase` is open—removing the reliance on `quota.check_descendants`'s unbound walk from `live`. (It still would not stop an unexcluded writer from mutating the file in place, because `O_RDONLY` does not lock out writers; comparing the full `stat` tuple between the two readings is what catches same-tick changes to those fields.)

### 3. Is what remains of R1-S4 to R1-S6 stated honestly, and may it wait?

**Yes, stated honestly.**

- **R1-S4 (witnesses, mutants, suite):** Verified against `tests/test_gateb_owner.py:1008–1019` (FIRST now covers `pid`, `prepared`, and `control`), `tests/test_gateb_integration.py:1114–1124` (PREPARE now covers `pid`, `state`, and `prepared`), `tests/test_gateb_b3_glue.py:1890–1900` (source launch still covers only `state`), `tests/test_gateb_b3_glue.py:2539–2545, 2570–2572` (growth compared to `1,024 MiB`, not the `16 MiB` non-WAL sub-line, and not a real capture), and `review-evidence/mutants.py` (no mutant for `info.st_uid == owner` or `stat.S_ISREG(info.st_mode)`). Two minor omissions carried by reference from R1: `gateb_sparse.allocated` (`tests/gateb_sparse.py:77–78`) still uses `rglob("*")` with `lstat`, and `mutants.py` has no mutant for `O_NOFOLLOW` on `pg_subtrans`/`pg_twophase` or for dropping FIRST's equality comparison (analogous to `service-not-compared`). The full test suite is honestly marked still owed. The extra witness/mutant symmetry items may wait; the full test suite and Witness 4's real-capture / 16 MiB check stay in the binding checklist.
- **R1-S5 (duplicate work):** Accurate (`resident_use` stats subdirectories twice and `check_live_project` discards `residents`). Harmless; may wait.
- **R1-S6 (owner and error name):** Accurate. `sparse_segments` now takes `owner`; `gateb_entry.py:572` remains outside the `try/except (OSError, ValueError)` block (same as line 564) and still fails closed. May wait.

### 4. Did the repair open anything new, or refuse something lawful?

- **Nothing lawful is refused.** `sparse_segments` requires `pg_subtrans` and `pg_twophase` (already required by `check_live_inventory`), checks `pg_twophase` emptiness only when sparse files are found, ignores `st_atime`, admits all-hole and half-allocated-page segments, and leaves dense-cluster rules intact.
- **Two small regressions relative to the repair's own intent:**
  1. Dropping `st_mode` and the other `stat` fields after a single mutant survived (R2 report §3) reopened same-tick persistent changes to `st_blocks`, `st_size`, `st_mode`, and `st_mtime_ns` (**R2-S1**).
  2. `resident_use` (`src/upms/instance_layout.py:169–170`) now permits a sparse file anywhere in `live` as long as `(st_dev, st_ino) in sparse`, instead of checking `path == "./pg/pg_subtrans"` (**R2-S3**). Outside one clock tick, `sparse_segments` #2 catches a move or link; inside one tick, it does not.

### 5. Is it the simplest sufficient repair?

It is **simpler and cleaner** than R1's `resident_use` + `confirm_sparse` split—moving SP-3 into one `sparse_segments` function bracketed around the walk and quota check is a good design. It needs two small additions to be sufficient for binding: storing the full metadata tuple (and directory `(st_dev, st_ino)`) in `sparse_segments` (**R2-S1**), and binding the quota/project check to the held `pg` descriptor (**R2-S2**).

---

## Findings

### Must repair before binding for test fixtures

#### R2-S1 · Medium · `sparse_segments` omits `st_size`, `st_blocks`, `st_mode`, `st_mtime_ns`, and directory identity

- **Where:** `src/upms/instance_layout.py:143–156` (`found[info.st_dev, info.st_ino] = name, info.st_ctime_ns`); R2 report §§1, 3.
- **Concrete case:** When a file's `st_ctime_ns` has not moved to the next kernel tick yet (for example right after creation/stop or in a rapid fixture), an in-place change that still satisfies SP-3 yields identical dicts from both `sparse_segments` calls. Writing a byte into a hole between `resident_use` and `sparse_segments` #2 left FIRST charging `0` bytes while `4,096` bytes were actually allocated on disk. Truncating from 2 to 3 pages, `chmod 0o666`, setting `user.project`, hardlinking and unlinking, renaming out and back, and replacing `pg_subtrans` with a new directory holding the moved segment also passed.
- **Reproduced or reasoned:** **Reproduced** in a temporary-directory probe against `instance_layout.sparse_segments` and `instance_layout.resident_use`:
  - `write_byte_in_hole`: `BYPASS`, `same_ctime=True`, `blocks=0->8`, `charged=0`, `actual_alloc=4096`.
  - `truncate_2_to_3_pages`: `BYPASS`, `same_ctime=True`, `size=16384->24576`.
  - `chmod_0666`: `BYPASS`, `same_ctime=True`, `mode=0o100600->0o100666`.
  - `xattr_user_project`: `BYPASS`, `same_ctime=True`.
  - `hardlink_and_unlink`: `BYPASS`, `same_ctime=True`.
  - `rename_to_other_and_back`: `BYPASS`, `same_ctime=True`.
  - `replace_subtrans_dir_with_moved_seg`: `BYPASS`, `same_ctime=True`.
  - (`link_kept` was properly refused even with `same_ctime=True`.)
- **Smallest repair:** In `sparse_segments`, check `os.fstat(segments).st_dev == os.fstat(pg).st_dev` and `os.fstat(prepared).st_dev == os.fstat(pg).st_dev`, include the `(st_dev, st_ino)` of `segments` and `prepared` (or return them alongside `found`), and store `(name, info.st_mode, info.st_size, info.st_blocks, info.st_mtime_ns, info.st_ctime_ns)` per sparse segment instead of only `(name, info.st_ctime_ns)`. (If a mutant dropping one field survives under a coarse tick, test that field directly with a synthetic `stat` or same-tick loop rather than removing the check.)

#### R2-S2 · Medium · `quota.check_descendants` is not bound to the held `pg` descriptor (nor is project ID read on held segment descriptors)

- **Where:** `src/upms/gateb_project_quota.py:129–162`, `src/upms/gateb_recovery.py:50–53`, `ops-draft/upms-luks.sh:2010–2014`, `src/upms/instance_layout.py:143–156`.
- **Concrete case:** Suppose a cluster has been stopped long enough that `st_ctime_ns` will not collide, and `pg/pg_subtrans/0000` is sparse with a foreign project ID. Both `sparse_segments` calls read the held `pg` descriptor and pass. `resident_use` checks `samestat` for `./pg` and passes (while the real `pg` is in place). If `live/pg` is then swapped to a decoy directory with the valid project ID before `quota.check_descendants` visits `pg`, `quota.check_descendants` validates the decoy instead of the real cluster, and `sparse_segments` #2 re-reads the unchanged held `pg` descriptor and passes. This violates SP-3's *"every other entry rule holds for it"* in the same observation, even outside one clock tick.
- **Reproduced or reasoned:** **Reasoned** from reading the cited functions (not reproduced in the probe because `ProjectQuota` uses `FSGETXATTR`).
- **Smallest repair:** Either check `FSGETXATTR` on each held sparse segment descriptor inside `sparse_segments` (when a quota checker/project ID is passed), or verify `./pg` matches the held `pg` descriptor during `quota.check_descendants` (just as `resident_use` already does).

#### R2-S4 · Low · Report wording contradicts its own clock-tick limit

- **Where:** `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R2_2026-12-21.md` §§1, 2, 3 vs §4.
- **Concrete case:** §1 says equal readings prove *"no listed segment changed between them"*, §2 says holding segment fds *"would not detect more here, because the second reading finds a replaced file by its identity and change time"*, and §3 says *"The change time already covers the mode"*. All three overstate the guarantee inside a single coarse `ctime` tick (see **R2-S1**) and omit the project-tag binding benefit of holding segment descriptors (**R2-S2**).
- **Reproduced or reasoned:** **Reproduced** for the §1/§3 claims (via **R2-S1**); **reasoned** for §2.
- **Smallest repair:** Update the report text in the next revision to match the repaired checks and keep the residual limit exact (an unexcluded writer reverting an in-place change and restoring identical metadata within one tick).

---

### Can wait / follow-up checklist

#### R2-S3 · Low · `resident_use` drops the `path == "./pg/pg_subtrans"` restriction on sparse exemptions

- **Where:** `src/upms/instance_layout.py:169–170`.
- **Concrete case:** `resident_use` allows any `(st_dev, st_ino) in sparse` anywhere under `live`. Outside one clock tick, `sparse_segments` #2 catches any move or hardlink; inside one clock tick, a rename out and back or hardlink and unlink during the walk lets the sparse file be seen at another path during `resident_use` while both readings match.
- **Reproduced or reasoned:** **Reasoned** from source (`hardlink_during_walk_unlinked_before_r2` was refused when the tick rolled over; `rename_to_other_and_back` passed within one tick in the **R2-S1** probe).
- **Smallest repair:** Restore `path == "./pg/pg_subtrans"` alongside `(info.st_dev, info.st_ino) in sparse` (or check the `(path, name)` pair from `sparse`).

#### R2-S5 · Medium (checklist) · Carried items from R1-S4, R1-S5, R1-S6 and new mutant gaps

- **Where:** `review-evidence/mutants.py`, `tests/test_gateb_b3_glue.py:1890–1900, 2539–2545, 2570–2572`, `tests/gateb_sparse.py:77–78`, `src/upms/instance_layout.py:167–168`, `src/upms/gateb_recovery.py:51`, `src/upms/gateb_entry.py:572`.
- **Concrete cases:** Full test suite still owed; Witness 4 compares against `1,024 MiB` instead of the `16 MiB` non-WAL sub-budget and is one `SELECT 1` rather than a real capture (`gateb_sparse.allocated` still excludes `live` root and would double-count hardlinks if dense files had them); launch has no own `pid`/`prepared` mid-check tests; `mutants.py` has no mutants for `st_uid == owner`, `S_ISREG`, `O_NOFOLLOW` on `pg_subtrans`/`pg_twophase`, or `first-not-compared`; R1-S5 duplication remains; `gateb_entry.py:572` still raises raw `OSError` if `pg_control` vanishes at the closing read.
- **Reproduced or reasoned:** **Reasoned** by reading the cited files and `review-evidence/mutants.out`.
- **Smallest repair:** Carry in the binding checklist; run the full suite on the final repaired tree before binding; add mutants for any checks added in **R2-S1**/**R2-S2** and for `owner`, `S_ISREG`, `O_NOFOLLOW`, and `first-not-compared`.

---

## Files read, commands run, and what was not examined

- **Files read:** `review-evidence/change.diff`, `review-evidence/mutants.py`, `review-evidence/mutants.out`, `workplans/active/UPMS_Gate_B_Sparse_Status_R1_Gemini_Review_2026-12-21.md`, `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R2_2026-12-21.md`, `workplans/active/UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r5_2026-12-21.md`, `workplans/active/UPMS_Owner_Ratification_Gate_B_Sparse_Transaction_Status_r5_2026-12-21.md`, `src/upms/instance_layout.py`, `src/upms/gateb_project_quota.py`, `tests/gateb_sparse.py`, and the relevant sections of `src/upms/gateb_recovery.py`, `src/upms/gateb_entry.py`, `src/upms/gateb_b3_helper.py`, `src/upms/gateb_first_write.py`, `ops-draft/upms-luks.sh`, `tests/test_gateb_recovery.py`, `tests/test_gateb_owner.py`, `tests/test_gateb_integration.py`, `tests/test_gateb_b3_glue.py`, `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md` (§§4.1–4.4), and `workplans/active/UPMS_Gate_B_Sparse_Transaction_Status_Amendment_R4_Gemini_Review_2026-12-21.md` (`F-SP4-06`).
- **Commands run:** `ls` (workspace and `review-evidence/`), `sha256sum` (verifying hashes of the seven changed files and r5), `grep` (locating `stopped_source`, `stopped_system_identifier`, `F-SP4-06`, and recorded tensions in `workplans/README.md` and `history/SEMANTIC_EVOLUTION.md`), and two short single-threaded `python3` temporary-directory probes against `upms.instance_layout.sparse_segments` and `upms.instance_layout.resident_use`.
- **Not examined / not run:** B-2 and B-5 code or tests; any test module or suite; PostgreSQL; the owner tool; Git history; external run/mutant logs (`mutants.py`'s `wt16m`/`wip/sparsemut`); real ext4 project quotas, mounts, locks, or recovery runs.

---

## Closing answers

- **Material findings:** **R2-S1** (Medium, reproduced: dropped `st_size`/`st_blocks`/`st_mode`/`st_mtime_ns` and directory identity allow same-tick persistent changes, including FIRST charging `0` bytes for `4,096` allocated bytes), **R2-S2** (Medium, reasoned: `quota.check_descendants` is not bound to the held `pg` descriptor), **R2-S4** (Low, reproduced/reasoned: report §§1–3 overstate guarantees relative to §4 and **R2-S1**/**R2-S2**), **R2-S3** (Low, reasoned: `resident_use` omits `path == "./pg/pg_subtrans"`), and **R2-S5** (Medium checklist, reasoned: remaining witness, mutant, duplication, exception-mapping, and full-suite items). No agents were launched.
- **Realized results and null envelope:** This review ran two short temporary-directory probes of `instance_layout.sparse_segments` and `instance_layout.resident_use` and inspected source, test, diff, and mutant-output files; it produced no Gate B result. It did not run PostgreSQL, the owner tool, any test module or suite, real `FSGETXATTR`/project quotas, mounts, locks, or recovery operations (the probes ran on the host's temporary filesystem with no sockets or cooperating-writer context).
- **Variants:** One code candidate (the applied R2 diff) was reviewed with no repository edits. Two sequential Python probes checked R1-S1, R1-S3, and same-tick mutations against SP-3's single-moment requirement (the second probe repeated four mutations up to 5 times specifically to observe them inside a single `st_ctime_ns` tick after the first probe hit a tick rollover). All outcomes are reported above.
- **Recorded tensions against accepted authority:** Searched `workplans/README.md` and `history/SEMANTIC_EVOLUTION.md` for `sparse`, `SP-3`, `SP-4`, `F-L1-01`, `F-SP4-06`, `pg_subtrans`, and `SERIOUS CHALLENGE`, and read r5, its owner ratification, and `F-SP4-06` in the r4 Gemini review. F-L1-01 is resolved by ratified r5; F-SP4-06 is now partially met by the held directory descriptors in `sparse_segments`, with the remaining binding gaps noted in **R2-S1** and **R2-S2**. No contradiction was found in ratified r5 itself. Git history, external run logs, and prior raw PostgreSQL/mutant artifacts were outside this export and could not be reached.
