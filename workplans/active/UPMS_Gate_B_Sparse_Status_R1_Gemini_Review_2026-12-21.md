<!-- Gemini Helium (high effort, Antigravity CLI) review of 55163ba, run on an export by Claude's brief, 21 December 2026, after OpenAI's filter stopped Codex on the same brief. Recorded unchanged below. -->

# Delta review: repairs to the sparse status-file code (R1)

**Verdict (sparse rule):** **NO-PASS** — S-02 is closed in code, and S-03 to S-05 are mostly answered or honestly narrowed, but **S-01 is still open** with three reproducible bypasses of the single-moment / held-descriptor claim. Repair R1-S1 through R1-S3 (and the sleeping test in `tests/test_gateb_recovery.py`) before binding this code for test fixtures. B-2 and B-5 were not re-reviewed.

**SERIOUS CHALLENGE** to `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R1_2026-12-21.md` §1 (line 13): the claim that *"all conditions of SP-3 held at the moment `pg_twophase` was read. A new link, size, allocation by a write, owner or project changes that time"* is false in practice on ordinary Linux filesystems and does not match r5 §10's held-descriptor requirement. **No challenge** to ratified sparse amendment r5 §4 or §10 itself.

All ten "After" file SHA-256 hashes in the R1 report match this folder, `LAYOUT_SHA256` in `ops-draft/upms-luks.sh` matches `src/upms/instance_layout.py`, and sparse r5 matches the hash bound by `workplans/active/UPMS_Owner_Ratification_Gate_B_Sparse_Transaction_Status_r5_2026-12-21.md`.

---

## Answers to the review questions

### 1. Are S-01 and S-02 closed at FIRST, PREPARE, and source launch?

- **S-02 is closed in code** at all three sites:
  - FIRST (`ops-draft/upms-luks.sh:1994–2016`) calls `stopped_source(pg, ...)` before and after `check_live_inventory`, `resident_use`, `quota.check_descendants`, and `confirm_sparse` on the same held `pg` descriptor.
  - PREPARE (`src/upms/gateb_entry.py:561–574`) calls `stopped_system_identifier(pg)` and `session.revalidate(self.lock)` before and after `check_live_inventory` and `check_live_project` on the same held `pg` pin.
  - Source launch (`src/upms/gateb_b3_helper.py:240–254`) calls `stopped_system_identifier(endpoint.data.fd)` before and after `check_live_inventory` and `check_live_project` on the same held `endpoint.data.fd` pin.
  - A server started manually after the closing stop read remains outside cooperating locks; the R1 report §5 states this honestly.
- **S-01 is NOT closed.** The repair still lets a changing tree break SP-3's single-moment requirement in three ways (R1-S1, R1-S2, R1-S3 below), all reproduced on temporary files.

### 2. Is each of S-03 to S-05 answered, or is what remains stated honestly?

- **S-03 (witnesses): mostly answered and honestly narrowed**, with remaining gaps before full binding (R1-S4):
  - `review-evidence/mutants.py` and `review-evidence/mutants.out` now supply the per-mutant record Codex asked for (25 mutants + 4 controls = 29 runs, all `ok`).
  - Witness 4 (`tests/test_gateb_b3_glue.py:2539–2545, 2570–2572`) verifies that `written` extents stay unchanged and a hole sits below the counter's page, and checks whole-`live` growth against the 1,024 MiB source-postmaster line. The R1 report §2 honestly notes it is one small query, not a real capture, though it does not compare against capacity r6 §4's 16 MiB non-WAL sub-budget or compute SP-4 demand.
  - Witness 5 and 7 are still asymmetric: FIRST injects `pid` and `prepared` (not `pg_control` state after the last walk); PREPARE injects `pid` and `state` (not `prepared`); source launch injects `state` with a sparse segment (not `pid` or `prepared`). R1 report §2 states honestly that the late cases do not run one for one and that FIRST refuses a group-writable `pg_control` while the service does not.
  - The full test suite is honestly marked still owed (R1 report §4).
- **S-04 (report wording): answered.** R1 report §3 correctly states that FIRST is the only allocated-bytes charger, ordinary archive/resource admission sums apparent size under its own contract, the two dense-tree behavior changes (live root owner check, late stop-state hold), and the r7 §8 citation. Carrying forward the READER hold (`src/upms/gateb_entry.py:468–472`) and installed write-demand qualification is not repeated in §3, though §2 notes the launch run is not a real capture.
- **S-05 (duplicate work): partially answered; remainder can wait.** `tests/gateb_sparse.py:94–95` now stats only the edited segment. `instance_layout.py:146–148` still stats every subdirectory twice (once from its parent and once as `parent` on entry — charging directories only requires `name is None`), `gateb_recovery.py:50` still builds and discards `residents`, and `tests/test_gateb_routing.py` was left alone as Codex allowed.

### 3. Did the repair open anything new, or refuse something lawful?

- It opened no new denial of lawful stable sparse files: `st_atime` reads and changes to other files in `pg_subtrans` do not disturb a sparse segment's `st_ctime_ns`, and when `sparse` is empty `pg_twophase` is still not required to be empty.
- It did introduce a new `confirm_sparse` path that follows an intermediate `pg_subtrans` symlink (R1-S1) and leans on coarse `st_ctime_ns` alone (R1-S2).
- Two minor inherited/latent points remain (R1-S6): `confirm_sparse` checks `pg_twophase` against `os.geteuid()` rather than an `owner` argument, and the closing `stopped_system_identifier(pg)` in `gateb_entry.py:572` sits outside the `try/except (OSError, ValueError)` block.

### 4. Is it the simplest sufficient repair?

It is **simple, but not sufficient** for S-01. Closing R1-S1 through R1-S3 needs only a small addition: bind `resident_use` to the held `pg` descriptor, open `pg_subtrans` with `O_NOFOLLOW | O_DIRECTORY`, hold descriptors on `pg_subtrans`, each sparse segment, and `pg_twophase` together, recheck the full `stat` fields (and `FSGETXATTR` project ID when a quota handle is provided) on the held segment descriptors, and re-stat the directory entries against those descriptors before closing.

---

## Findings

### Must repair before binding for test fixtures

#### R1-S1 · High · `confirm_sparse` follows an intermediate symlink at `pg_subtrans`

- **Where:** `src/upms/instance_layout.py:167–169`
  ```python
  for name, info in sparse.items():
      current = os.stat(name, dir_fd=pg, follow_symlinks=False)
      _require(os.path.samestat(current, info) and current.st_ctime_ns == info.st_ctime_ns)
  ```
- **Concrete case:** `name` is `"pg_subtrans/0000"`. `follow_symlinks=False` applies only to the final component (`0000`), not to `pg_subtrans`. If `pg/pg_subtrans` is renamed aside and replaced by a symlink to the moved directory after `quota.check_descendants` and before `confirm_sparse`, `0000` itself was not renamed, so its `st_ino`, `st_dev`, `st_nlink`, and `st_ctime_ns` stay unchanged. `confirm_sparse` passes with `live/pg/pg_subtrans` now a symlink pointing outside `live`.
- **Evidence:** **Reproduced** in a temporary-directory probe against `instance_layout.resident_use` and `instance_layout.confirm_sparse` (`CASE1_SYMLINK_SWAP: PASSED (BYPASS!) is_symlink= True`).
- **Smallest repair:** Open `pg_subtrans` relative to `pg` with `os.open("pg_subtrans", READ | os.O_DIRECTORY, dir_fd=pg)` (which enforces `O_NOFOLLOW | O_DIRECTORY`), check its identity against `os.stat("pg_subtrans", dir_fd=pg, follow_symlinks=False)` (and the directory seen during the walk), and inspect each segment by basename relative to that open descriptor.

#### R1-S2 · High · `confirm_sparse` trusts coarse `st_ctime_ns` alone and does not hold descriptors

- **Where:** `src/upms/instance_layout.py:159–169`; `tests/test_gateb_recovery.py:57`; R1 report §1 line 13.
- **Concrete case:** `confirm_sparse` checks only `os.path.samestat(current, info) and current.st_ctime_ns == info.st_ctime_ns`. It discards `st_nlink`, `st_size`, `st_blocks`, `st_mode`, `st_uid`, and `st_mtime_ns`, does not recheck the project ID via `FSGETXATTR`, and closes `pg_twophase` before inspecting the sparse segments rather than holding descriptors across the check as r5 §10 requires. On Linux, filesystem `st_ctime_ns` advances on a coarse timer tick (several milliseconds), whereas `resident_use`, `quota.check_descendants`, and `confirm_sparse` run back to back in microseconds. `SparseMoment.test_sparse_segment_and_no_prepared_transaction_share_a_moment` inserts `time.sleep(0.02)` at line 57 to wait past that tick.
- **Evidence:** **Reproduced** without sleep in a temporary-directory probe:
  - `CASE2_link`: passed (`same_ctime=True`, `st_nlink` changed `1 -> 2`).
  - `CASE2_chmod_0666`: passed (`same_ctime=True`, mode changed `0o100600 -> 0o100666`).
  - `CASE2_xattr`: passed (`same_ctime=True`, `user.project` set).
  - `CASE2_write_byte`: passed (`same_ctime=True`, byte written to hole).
  - `CASE2_grow_33pages`: refused only because the tick happened to advance (`same_ctime=False`).
  - In a loop of 100 rapid `chmod` calls on the same temporary file, 24 shared the initial `st_ctime_ns`.
- **Smallest repair:** Hold open descriptors for `pg_subtrans`, every sparse segment (opened with `READ` from `subtrans`), and `pg_twophase` (opened with `READ | os.O_DIRECTORY` from `pg`) simultaneously. Check `pg_twophase` is empty while the segment descriptors are held, check full `fstat` equality (`samestat`, `st_ctime_ns`, `st_mtime_ns`, `S_ISREG`, `st_uid`, `st_nlink == 1`, `st_size`, `st_blocks`, `st_mode`, and SP-3 size/sparseness) plus the project ID (`FSGETXATTR`) on the held segment descriptors, then recheck directory entries with `samestat` before closing. Drop the 20 ms sleep from the attribute-change checks in `tests/test_gateb_recovery.py` (or test the field comparisons directly). Note honestly in the report that an unexcluded writer reverting an in-place change within one tick remains the residual POSIX limit.

#### R1-S3 · Medium · `resident_use` is not bound to the held `pg` descriptor

- **Where:** `src/upms/instance_layout.py:135–156`, `src/upms/gateb_recovery.py:46–52`, `ops-draft/upms-luks.sh:2005–2011`.
- **Concrete case:** `resident_use` walks from `live` and records `./pg/pg_subtrans/<name>` without verifying that `./pg` is the same inode/device as the caller's held `pg` descriptor. If `live/pg` is swapped to a decoy directory with a dense `pg_subtrans/0000` during `resident_use` and swapped back to the real sparse `pg` before `confirm_sparse`, `resident_use` returns `sparse = {}` and `confirm_sparse` skips checking `pg_twophase` and the real sparse segment altogether.
- **Evidence:** **Reproduced** in a temporary-directory probe (`CASE4_PG_SWAP_DENSE_DECOY: PASSED (BYPASS!) sparse_returned= {} actual_pg_has_sparse= True`).
- **Smallest repair:** Pass `pg` (or its `fstat`) into `resident_use`, verify `os.path.samestat(os.fstat(parent), os.fstat(pg))` when `path == "./pg"`, and record the `pg_subtrans` directory's `stat` for R1-S1 to confirm.

---

### Can wait / follow-up before full Gate B binding

#### R1-S4 · Medium · Remaining witness, mutant, and suite gaps

- **Where:** `tests/test_gateb_b3_glue.py:1894–1896, 2539–2545, 2570–2572`; `tests/test_gateb_owner.py:1006–1016`; `tests/test_gateb_integration.py:1114–1124`; `review-evidence/mutants.py:24–27`; R1 report §§2, 4.
- **Concrete cases:**
  - Witness 4 checks whole-`live` growth against `1,024 MiB`, but capacity r6 §4 (line 177) budgets non-WAL growth inside a **16 MiB** sub-line (`960 + 16 + 32 + 16 = 1,024 MiB`). The run is a single `SELECT 1`, not a real capture, and does not compute SP-4 demand. (Also `gateb_sparse.allocated` uses `rglob("*")` with `lstat`, which excludes the `live` root itself and would double-count hardlinks if any dense file had them.)
  - Witness 5/7: FIRST lacks a final-walk `pg_control` state change; PREPARE lacks a mid-walk `prepared` entry; source launch lacks a post-walk `pid` or `prepared` entry. The older `pg_control` mode check difference remains.
  - `review-evidence/mutants.py` has no mutant that removes `os.path.samestat` while keeping `st_ctime_ns`, and none for `st_uid == owner` or `S_ISREG`. (`mutants.py` also hardcodes `wt16m` and `wip/sparsemut`, expected for an export.)
  - The full test suite has not yet been run on these final files.
- **Evidence:** By reading the cited files.
- **Smallest repair:** Carry these explicitly in the binding checklist. When repairing R1-S1 to R1-S3, add mutants for `pg_subtrans` symlink opening, the `pg` descriptor match, the `samestat` check, `st_nlink`/`st_size`/`st_blocks`/`st_mode`/`FSGETXATTR` rechecks, and a no-sleep same-tick test. Run the full suite on the final commit before binding.

#### R1-S5 · Low · Minor remaining duplication from S-05

- **Where:** `src/upms/instance_layout.py:146–148`, `src/upms/gateb_recovery.py:50`.
- **Concrete case:** `resident_use` stats every subdirectory twice (once from its parent in `directories` and again via `os.fstat(parent)` when `name is None`), and `check_live_project` still constructs and discards the `residents` dict. R1 report §1 explains this by saying FIRST charges directories too, which explains `name is None` for the root/visited dirs, not statting subdirectories twice.
- **Evidence:** By reading.
- **Smallest repair:** Optional cleanup when editing `resident_use`.

#### R1-S6 · Low · Inherited owner default in `confirm_sparse` and uncaught `OSError` in `gateb_entry.py`

- **Where:** `src/upms/instance_layout.py:166`, `ops-draft/upms-luks.sh:2005, 2010`, `src/upms/gateb_entry.py:572`.
- **Concrete case:** `confirm_sparse` calls `lookup(pg, "pg_twophase", directory=True, empty=True)` without an `owner` argument, so `lookup` requires `info.st_uid == os.geteuid()`. In `fixture_first_live`, `resident_use` receives `self.owner`. This is harmless in STUB mode (`self.owner == os.getuid()`) and mirrors `check_live_inventory`, so it is inherited rather than new, but a non-STUB root owner tool calling `confirm_sparse` would refuse a lawful service-owned `pg_twophase`. Separately, `gateb_entry.py:572` runs `stopped_system_identifier(pg)` outside the `try/except (OSError, ValueError)` block (same as line 564), so a missing `pg_control` raises raw `OSError` rather than `model.Refused("stopped_source_unproved")`; it still fails closed.
- **Evidence:** By reading.
- **Smallest repair:** Pass `owner` into `confirm_sparse` (and `lookup`), and optionally move `gateb_entry.py:572` inside a `try/except` mapping to `stopped_source_unproved`.

---

## Files read, commands run, and what was not examined

- **Files read:** `review-evidence/change.diff`, `review-evidence/mutants.py`, `review-evidence/mutants.out`, `workplans/active/UPMS_Gate_B_Sparse_Status_and_A0_Repairs_Codex_Review_2026-12-21.md`, `workplans/active/UPMS_Gate_B_Sparse_Status_Implementation_Report_R1_2026-12-21.md`, `workplans/active/UPMS_Gate_B_Sparse_Status_and_A0_Repairs_Implementation_Report_2026-12-21.md`, `workplans/active/UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r5_2026-12-21.md`, `workplans/active/UPMS_Owner_Ratification_Gate_B_Sparse_Transaction_Status_r5_2026-12-21.md`, `src/upms/instance_layout.py`, `src/upms/gateb_project_quota.py`, and the relevant sections of `ops-draft/upms-luks.sh`, `src/upms/gateb_recovery.py`, `src/upms/gateb_entry.py`, `src/upms/gateb_adapter.py`, `src/upms/gateb_b3_helper.py`, `src/upms/gateb_first_write.py`, `tests/gateb_sparse.py`, `tests/test_gateb_owner.py`, `tests/test_gateb_integration.py`, `tests/test_gateb_b3_glue.py`, `tests/test_gateb_recovery.py`, `workplans/active/UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md` (§§4.1–4.4), `workplans/active/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md` (matching lines), and matching lines from `workplans/README.md`, `history/SEMANTIC_EVOLUTION.md`, and the r4 Gemini review.
- **Commands run:** `find` (directory listing), `ls` (workplan names), `sha256sum` (verifying hashes), `grep` (callers, `self.owner`/`STUB`, capacity r6 `1,024`, test signatures, recorded tensions), and one short `python3` temporary-directory probe importing `upms.instance_layout` directly (a first attempt importing `upms.gateb_recovery` failed on Python 3.10's missing `hashlib.file_digest`).
- **Not examined / not run:** B-2 and B-5 code or tests (`src/upms/gateb_ledger.py`, `tests/test_gateb_routing.py`); the owner tool; PostgreSQL; any test module or suite; Git history; external run/mutant logs (`mutants.py`'s `wt16m`/`wip/sparsemut`); real quotas, mounts, locks, or recovery runs.

---

## Closing answers

- **Material findings:** R1-S1 (High, reproduced: `confirm_sparse` follows an intermediate `pg_subtrans` symlink), R1-S2 (High, reproduced: `confirm_sparse` relies on coarse `st_ctime_ns` alone and does not hold descriptors; 4 of 5 un-slept mutations bypassed it), R1-S3 (Medium, reproduced: `resident_use` is not bound to the held `pg` descriptor; dense-decoy swap skipped `confirm_sparse`), R1-S4 (Medium, reasoned: witness 4/5/7, mutant, and full-suite gaps), R1-S5 (Low, reasoned: remaining duplication), and R1-S6 (Low, reasoned: inherited `owner=None` default and `gateb_entry.py:572` exception mapping). No agents were launched.
- **Realized results and null envelope:** This review ran one temporary-filesystem probe of `instance_layout.resident_use` and `instance_layout.confirm_sparse` and inspected source/test/evidence files; it produced no Gate B result. It did not run PostgreSQL, the owner tool, any test module or suite, or real ext4/quota/mount/launch/recovery operations (the probe ran on the host's temp filesystem with no Unix sockets, locks, or cooperating-writer context).
- **Variants:** One code candidate (the applied R1 diff) was reviewed with no repository edits. The single Python probe executed seven checks on temporary trees (`CASE1_SYMLINK_SWAP`, five `CASE2_*` un-slept mutations, one 100-iteration `st_ctime_ns` tick check, and `CASE4_PG_SWAP_DENSE_DECOY`) against SP-3's single-moment and held-descriptor requirement. All outcomes are reported above.
- **Recorded tensions against accepted authority:** Searched `workplans/README.md`, `history/SEMANTIC_EVOLUTION.md`, sparse r5, the sparse r5 owner ratification, the r4 Gemini review, and the Codex review for `sparse`, `SP-3`, `SP-4`, `F-L1-01`, `F-SP4-06`, `pg_subtrans`, and `SERIOUS CHALLENGE`. F-L1-01 is resolved by ratified r5; F-SP4-06 recorded the single-observation/held-descriptor requirement now carried into r5 §10 and remains unsatisfied in this code. No new contradiction was found in ratified r5 itself. Git history, external run logs, and prior raw PostgreSQL/mutation artifacts were outside this export and could not be reached.
