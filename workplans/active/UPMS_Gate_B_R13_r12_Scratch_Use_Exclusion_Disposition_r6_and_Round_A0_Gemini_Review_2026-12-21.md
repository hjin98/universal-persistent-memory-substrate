# Independent review: scratch use exclusion disposition r6 and round A0 code

Reviewer: Gemini Helium (cross-family review of Claude-authored subjects). Protocol: SSDP 7.2.1.

## Hash check

- `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r6_2026-12-21.md`
  SHA-256 recomputed: `a5a9767103495e2e6dd94d1d1bd827a4767481231ebf34179f4fd5d1e944a62f` — **matches** the brief.

## Verdicts

- **Subject A (disposition r6): PASS with repairs.**
  Within its stated limits, the structure (R-1 plus X-1, X-2a–d, X-3, and H-1) closes all five entrant classes from the Codex reviews of r1–r3 and the link-in-slot / elsewhere-mounted-device gaps from the Claude checks. One realization rule (D-0a) misses transitive mount propagation, and §6 understates what R-1 changes relative to r12. Repair A-1 and A-2 before relying on A; A-3 to A-7 can be repaired alongside Part A or before owner endorsement.
- **Subject B (round A0 code, `review-evidence/A0-code.diff`): PASS with repairs.**
  The service-side design is clean, leaves the daemon lock order and `_classify` untouched, and catches the configured operands, implicit temp/socket/sweep/ledger sites, data/owner/service/PGDATA/`pg_tblspc` first-level links and cross-device entries, and mapped scratch devices mounted away from their slots. No High defect was found. Repair B-1 (and consider B-2) before binding B for fixtures; B-3 to B-10 can wait or be noted as limits.

No `SERIOUS CHALLENGE` against ratified r12 itself. (SC-R13A-1 is an existing ambiguity in r12 §6.1 that r6 resolves structurally; see A-2 on the honest scope of that resolution.)

---

## Subject A: Disposition r6

### Answers to questions 1–6

1. **Completeness of the path-walk table and whether any entrant can still reach scratch without S.**
   For an absolute path on Linux (excluding the §5 limits), the kernel walk depends on the process root, the mount table in its mount namespace, per-directory name lookup, and symbolic links. The §2 table covers all four plus the two cross-cases where a mount hides a link (X-2c) or exposes a device already mounted elsewhere (X-2d). Current working directory does not affect an absolute path, and r6 forbids relative operands except from a held descriptor. Cross-device hard links are forbidden by Linux (`EXDEV`), and bind mounts of files or directories from scratch carry the same device number so X-2d catches them.
   However, the **D-0a realization of X-2a** is incomplete for multi-hop (transitive) mount propagation (A-1). Two other small gaps exist: X-2c omits permissions on the slot's ancestors (A-4), and X-3 assumes a shared PID namespace (A-5).

2. **Checkability by the assigned side at the stated moment.**
   - **X-1** (service, before first effect): checkable via `/proc/self/mountinfo` and `/dev/mapper/upms-*` (assuming `/dev/mapper` is searchable; see B-5).
   - **X-2a** (owner, before `mount_intent` and mount): checkable in the owner's mount namespace, once D-0a uses the full transitive propagation closure (A-1). Mounts in another mount namespace are invisible to `/proc/self/mountinfo`; X-3 covers service processes in another namespace.
   - **X-2b** (owner, before mount): checkable as specified **except** the claim "Every slot component contains letters" is not guaranteed for arbitrary path prefixes (A-3), and the admitted filesystem list that forbids enabling case-insensitive lookup on a non-empty directory is left unspecified.
   - **X-2c** (owner, before `mount_intent` and mount): checkable. Note that `ops-draft/upms-luks.sh` `directory(target, 0o755)` checks only the slot itself, not its parent/ancestors (A-4).
   - **X-2d** (owner, before and after mount): checkable via `mount_state` (already called both before and after the mount in `ops-draft/upms-luks.sh`).
   - **X-3** (handoff + owner process check): the root and mount-namespace checks are checkable by root in the same PID namespace (unreadable holds fail-closed). As r6 honestly notes, it cannot detect earlier code or processes started later; H-1 is required for installed use.

3. **Does r6 keep r12 as ratified, or change it? Is "clarification" the honest word?**
   "Clarification" is understated (A-2). R-1 fills a real gap in r12 §6.1, adds new service-side refusals (links below unmounted slots; first-level scan E-2a that refuses unfollowed links), adds new owner holds (X-2a, X-2b, X-3, H-1), and **narrows r12 I-1** by exempting unresolved read-only remote archives from "An unresolved possible scratch target holds." R-6 is honest about asking the owner to endorse §2 and the link-below-slot compatibility rule, but the read-only remote carve-out and E-2a's extra strictness should be put to the owner explicitly alongside them.

4. **Is the read-only unresolved remote archive decision right?**
   **Practically yes, as a write-exclusion rule, with explicit owner endorsement.** Real backups commonly sit behind rclone `crypt` or wrapper remotes whose backing location cannot be resolved; refusing them whenever scratch is mounted would break restore on ready enrolled hosts. Because the operation is read-only and its local destination (`work`) is classified off-scratch, an unresolved remote cannot write to scratch. The residual risk is a failed read or `EBUSY` / census hold during mount or teardown if a `crypt` remote actually wrapped local scratch — which fails closed on teardown via R-2. That risk should be stated in §5, and the owner should explicitly endorse this narrowing of I-1.

5. **Limits (§5) and acceptance table (§4).**
   Most §5 limits are appropriate and clearly match the ratified entry matrix and B-0d census. A few minor omissions should be added (A-5). In §4, U1–U8, U11 are solid; U0, U9, U12, and U13 have small coverage gaps (A-6).

6. **Is this the simplest sufficient rule?**
   Yes, conceptually. Using the four inputs of the kernel pathname walk plus X-2c/X-2d is minimal and easy to reason about. The one simplification worth making is in D-0a: requiring the slot's mount to be `private`/`unbindable` (or, if shared, computing the full transitive propagation closure).

### Subject A findings

| ID | Severity | Where | Issue and concrete case | Basis | Smallest repair |
|---|---|---|---|---|---|
| A-1 | Medium (before relying on A) | r6 §3 `D-0a. X-2a`, §4 `U9` | **Transitive mount propagation is missed.** D-0a holds only on "a member or a slave of the peer group of the mount that contains the slot, whose root covers the slot." If the slot's mount is `shared:1`, mount B is `master:1 shared:2`, and mount C is `master:2` (or `shared:2`), a mount at the slot propagates A → B → C. C is neither a peer nor a direct slave of group 1. | Reasoned | State in D-0a that the check follows peer and slave links transitively from the slot mount's `shared` group (or simply hold unless the slot's mount is `private` or `unbindable`), and add a two-hop case to U9. |
| A-2 | Medium (before relying on A) | r6 §2, §6 | **"Clarification" understates changes to r12.** R-1 narrows r12 I-1 ("An unresolved possible scratch target holds") for unresolved read-only remote archives, and E-2a is stricter than I-1 ("every affected target") by refusing any first-level link/cross-device entry even when unfollowed. Only the link-below-slot rule is flagged for explicit compatibility endorsement. | Reasoned | Replace "clarification" with "completion/interpretation with explicit compatibility decisions", and list the read-only unresolved remote carve-out and E-2a's scan behaviour in the owner endorsement request. |
| A-3 | Low (can wait / Part A) | r6 §3 `D-0b. X-2b` | **"Every slot component contains letters" is not guaranteed.** If an ancestor component has no cased letters (for example `1234` or `2026-12-21` in a fixture or custom root), `name.swapcase() == name`, so looking up the swapped name finds the same object and falsely holds `scratch_slot_second_name`. Also, the verified filesystem set for the non-empty-directory rule is not named. | Reproduced (stdlib `swapcase` probe) | Check `swapcase` only on components that change under it (or require ASCII letters in the configured path grammar and fail clearly), and name the verified filesystems (e.g. ext4, xfs, tmpfs) with a hold on any other. |
| A-4 | Low (can wait / Part A) | r6 §2 `X-2c`, §3 `D-0d`; `ops-draft/upms-luks.sh:104-109, 1348` | **Ancestor directory ownership/permissions are not required by X-2c.** X-2c binds the slot itself as owner-owned and not writable by the service account. If the slot's parent (`mounts`) or an ancestor were writable by the service account, it could rename the slot away and replace it with a directory holding a link. `directory(target, 0o755)` checks only `target`. | Reasoned | Add to X-2c (or §5) that the slot's parent/ancestors are not writable by the service account, or have Part A check the ancestor chain as `trusted_dir` does. |
| A-5 | Low (can wait) | r6 §5 | **Minor omissions in §5 limits:** (1) magic links besides `/proc/*/root` (`/proc/*/cwd`, `/proc/*/fd/*`, `/proc/*/exe`, `/dev/fd/*`); (2) PID-namespace visibility for X-3's owner process check (root sees only its own PID namespace); (3) read failure / `EBUSY` / census hold if an unresolved read-only remote actually wraps scratch; (4) which filesystems X-2b admits. | Reasoned | Add one short phrase for each to §5. |
| A-6 | Low (can wait) | r6 §4 (`U0`, `U9`, `U12`, `U13`) | **Acceptance row gaps.** U0 does not mention E-3's `archive_failed` code for backup targets, the unresolved read-only remote pass, cross-device entries under E-2a, or `replica_backup`/`replica_log`. U9 omits transitive propagation. U12 tests only a non-empty slot (not a writable/wrong-owner slot). U13 tests only the pre-mount extra mount, not the post-mount X-2d check. | Reasoned | Add those sub-cases to U0, U9, U12, and U13 when Part A is written. |
| A-7 | Low (can wait) | r6 §3 `E-2a` vs `A0-R1` §3 | **Minor doc drift.** r6 §3 E-2a lists data, owner, service, PGDATA, and `pg_tblspc`. `UPMS_Gate_B_R13_r12_Implementation_Report_A0_R1_2026-12-21.md` §3 also claims coverage of "the object store", which holds only when `objects` sits inside `data_dir` (see B-1). | Reasoned | Align the report and E-2a (and repair B-1 if `cfg.objects` may sit outside `data_dir`). |

---

## Subject B: Round A0 code (`review-evidence/A0-code.diff`)

### Answers to questions 1–4

1. **Does the code apply X-1, E-1, E-2, E-2a, and E-3 before the first effect at every service entry?**
   Yes for configured operands and the E-2 implicit sites: `daemon.main` (`route` and `args.test_replica*` before `.cutover`/`.lease`), `cli.init` (`admit_direct` before `_new_dir`), `restore_command.main` and `repair_payloads`, `sweep_test_jobs`, `temporary_parent` (for archive/physical restore socket dirs and `refresh_continuity`), `backup.LocalTarget` (`put`, `move`, `delete`), `backup.Writer._preflight` and post-build check, `backup.Writer.verify_returns`, `archive_ops._publish_marker`, `replica_backup.main`, `replica_log.main`, and `gateb_ledger.LedgerStore` (before `.lease` and `publish`).
   Exceptions / edge cases found: `cfg.objects` is not scanned in `followed` (B-1); `LedgerStore` reads the ledger before checking off-scratch and `confirm_durable` has no check (B-2); `alias` over a local scratch path with `.`/`..` passes when `read=True` (B-3); `require_inputs_off_scratch` uses `os.path.isfile`, skipping loops/dirs/absent files under scratch (B-4); `daemon.main` skips `args.test_replica[0..1]` sockets (B-6).
   Other `tempfile` sites checked across `src/upms/`: `backup.py:381` (covered via `Writer.run` passing `rclone_config`), `archive_ops.py:236` (under `cfg.data_dir`), `restore_command.py:374` (under `cfg.data_dir`), `restore_command.py:852` (covered by `_restore_work` `extra`), `restore_command.py:900` (covered by `data.parent`), `replica_backup.py:88` (covered at `main`), `hostcheck.py:134` (under `cfg.data_dir`), `egress.py:216-218` (admin cgroup/BPF tool), `gateb_b0d_lock.py:166` (B-0d fixture helper).

2. **Does it refuse anything on ordinary hosts without scratch volumes that worked before?**
   - With no scratch slot directories and a searchable `/dev/mapper`: **no** for normal paths (`mountinfo` is not even read).
   - **Yes** if `/dev/mapper` exists and is unsearchable (e.g. `0700` owned by root): every unenrolled admission refuses `target_allocation_unproved`, even with no slots or mounts (B-5, known limit N-3).
   - **Yes** if an unmounted slot directory exists and `/proc/self/mountinfo` is unreadable/malformed (intended: the slot is reserved).
   - **Yes** if a relative path (including `data_dir == ""` via `@guarded`) or a symlink loop/unreadable dir in a scanned directory is present **while a scratch allocation is mounted** (intended fail-closed behaviour).
   - On an enrolled host with scratch mounted, the direct checks also run (noted as F-A0R1-01/F-A0R1-02); unresolved read-only remotes now pass (N-1 repaired).

3. **Do the tests really show what the reports claim? Is anything overstated?**
   The added tests in `tests/test_gateb_routing.py`, `tests/test_backup.py`, and `tests/test_archive_ops.py` look well-structured and test the right refusal codes and absence of side effects (including missing vs present endpoint parent, retries on rename, linked mount root, second `TEMP` candidate, vanished scan entry, unreadable mapper loop, and remote read vs write).
   Two small overstatements:
   - `A0-R1` §3 states the scan covers "the object store", which is false when `cfg.objects` is configured outside `cfg.data_dir` (B-1).
   - `A0-R1` and `A0-R2` cite 75 and 93 killed mutants referencing "the round's `findings.md`", which is not present in this export, so those mutant tables cannot be audited here.
   Also, no test covers B-1, B-4, or a dangling `/dev/mapper/upms-*` symlink (B-5).

4. **Is there needless or duplicated machinery?**
   No major bloat. `_scratch_unmapped` (`gateb_entry.py:249-268`) and `_scratch_devices` (`gateb_entry.py:301-318`) both inspect `dev/mapper` and `mountinfo`, which is justified because they answer different questions (total absence of even unmounted dm devices vs devices currently mounted). `temporary_parent` uses private `tempfile._candidate_tempdir_list()`; acceptable for pinned Python 3.12 with a brief comment noting that dependency.

### Subject B findings

| ID | Severity | Where | Issue and concrete case | Basis | Smallest repair |
|---|---|---|---|---|---|
| B-1 | Medium (before binding) | `src/upms/gateb_entry.py:425-435` (`_require_unenrolled`); `A0-R1` §3 | **`cfg.objects` is not in `followed`.** If `cfg.objects` is configured outside `cfg.data_dir` and holds a first-level symlink or cross-device mount to scratch (e.g. `objects/ab -> <slot>/ab`), `_require_unenrolled` passes it. `A0-R1` §3 claims the scan covers the object store. | Reasoned | Include `*fields("objects")` in `followed=(...)` (or narrow the report statement if object-store subdirectories are intended to be out of scope). |
| B-2 | Medium (can wait, or before binding for strictness) | `src/upms/gateb_ledger.py:242-258, 289` | **`LedgerStore` opens/reads before `_require_off_scratch`, and `confirm_durable` has no check.** In `serialize()`, `with self._document()` and `document.read()` run before `self._require_off_scratch()` (which precedes `.lease` creation). No write happens before the check, but r6 §2 counts "a local file it opens" as an operand. `confirm_durable` calls `os.fsync` without checking. | Reasoned | Call `self._require_off_scratch()` before `with self._document()` in `serialize`, `compare_and_append`, and `confirm_durable`. |
| B-3 | Low (can wait) | `src/upms/backup.py:834-842` (`scratch_refusal`) | **Alias over a local scratch path containing `.` or `..` passes when `read=True`.** Example: remote `dot_alias` with `remote = "<slot>/../verify/copies"`. `_resolve` returns `None` because of `_dotted`, so `_local_path` returns `None`, and `if path is None and (read or place[0] == "remote"): return None` allows a read-only restore even though the alias explicitly names the slot. (Read-only; consistent with "cannot be resolved", and `read=False` refuses `target_allocation_unproved`.) | Reasoned | Note as an expected consequence of `_dotted` returning `None`, or check `os.path.normpath` lexically for a slot prefix on `alias` chains before returning `None`. |
| B-4 | Low (can wait) | `src/upms/restore_command.py:910-914` (`require_inputs_off_scratch`) | **`os.path.isfile(name)` skips loops, directories, and absent paths under scratch.** Verified with stdlib: `os.path.isfile` returns `False` for a symlink loop, a directory, and an absent file. An `--archive` pointing to a loop or directory on scratch therefore skips the early check (read-only; fails later when opened). | Reproduced (stdlib `os.path.isfile` probe) | Check `name` whenever `os.path.lexists(name)` or `os.path.isabs(name)` (still skipping `remote:path` names unless they exist as local paths), or accept and note the limit. |
| B-5 | Low (can wait) | `src/upms/gateb_entry.py:306-310` (`_scratch_devices`) | **Dangling mapper symlink treated as absent; unsearchable `/dev/mapper` refuses all unenrolled hosts.** `resolve(strict=True)` raises `FileNotFoundError` for a dangling symlink `/dev/mapper/upms-verify -> /dev/dm-99`, treating it as `mapping = None`, whereas a looping symlink refuses `target_allocation_unproved`. And if `/dev/mapper` is `0700` root, every unenrolled host with no slots refuses (known limit N-3). | Reasoned | Use `lstat` first so a dangling mapper symlink is treated as unproved, or document alongside N-3. |
| B-6 | Low (can wait) | `src/upms/daemon.py:2634-2635` | **`args.test_replica[0..1]` (`PG_SOCKET`, `LOG_SOCKET`) are skipped by `[2:]`.** Test-only flag; those sockets are only connected to, and `replica_log.py` checks its own `--socket` and `--log` at startup. Still, r6 §2 counts local opens as operands. | Reasoned | Either drop `[2:]` (checking all three args) or document why connection-only test sockets are excluded. |
| B-7 | Low (can wait) | `src/upms/backup.py:1639` (`_run_with`) | **Mixed unusable targets still build an archive.** `if all(why in gateb_entry.SCRATCH_REFUSALS ...)` skips the build only when *every* due target is a scratch refusal. If one target is refused as scratch and another is `target_alias` or `target_unavailable`, a full archive is still built before both fail. | Reasoned | Check `all(tgt is None for _, tgt, _ in checked)` when at least one `why` is in `SCRATCH_REFUSALS` (only if avoiding the wasted build matters). |
| B-8 | Low (can wait) | `src/upms/daemon.py:2082` (`_watch_serving`) | **`_log("fenced", reason=None)` possible.** If a `schema_unsupported` error lacks `fields["reason"]`, it logs `reason=None`. Harmless. | Reasoned | Pass `refused = {"reason": r} if (r := error.fields.get("reason")) else {}`. |
| B-9 | Low (tests/reports) | `tests/test_gateb_routing.py`, `A0-R1`, `A0-R2` | **Unverified mutant claims and untested edge cases.** `findings.md` (with the 75/93 mutant table) is absent from this export. No test covers `cfg.objects` outside `data_dir` (B-1), `require_inputs_off_scratch` on loops/dirs (B-4), or dangling `/dev/mapper/upms-*` (B-5). | Reasoned | Add a test for B-1 once repaired; retain/cite the mutant table in the binding package when binding. |
| B-10 | Low (note) | `src/upms/gateb_entry.py:336-338` | **Leading-slash normalization verified.** On Python stdlib, `os.path.abspath(p).replace("//", "/")` collapses `/`, `//`, `///`, `////`, and internal `//` cleanly for scratch slot prefix matching. No defect. | Reproduced (stdlib probe) | Optional: add a one-line comment in `temporary_parent` noting the pinned Python 3.12 dependency on `tempfile._candidate_tempdir_list`. |

---

## Summary of repair priority

- **Before relying on A:** A-1 (transitive propagation in D-0a/U9), A-2 (explicitly put the read-only remote carve-out and E-2a strictness to the owner instead of calling them "clarification").
- **Before binding B for fixtures:** B-1 (`cfg.objects` in `followed`, or align the report claim). Consider B-2 (check off-scratch before opening/fsyncing the ledger).
- **Can wait / document:** A-3 through A-7, B-3 through B-10.

## Files read, commands run, and what was not examined

**Read (all inside the disposable export):**
- `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r6_2026-12-21.md` (full)
- `workplans/active/UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r5_2026-12-21.md` (full)
- `workplans/active/UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md` (full)
- `workplans/active/UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md` (full)
- `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A0_2026-12-21.md` (full)
- `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A0_R1_2026-12-21.md` (full)
- `workplans/active/UPMS_Gate_B_R13_r12_Implementation_Report_A0_R2_2026-12-21.md` (full)
- `review-evidence/A0-code.diff` (full)
- `src/upms/gateb_entry.py` (full), `src/upms/gateb_ledger.py` (full)
- Relevant sections of `src/upms/backup.py`, `src/upms/backup_worker.py`, `src/upms/archive_ops.py`, `src/upms/restore_command.py`, `src/upms/cli.py`, `src/upms/daemon.py`, `src/upms/config.py`, `src/upms/gateb_host.py`, `src/upms/replica_backup.py`, `src/upms/hostcheck.py`, `src/upms/egress.py`, `src/upms/upgrade.py`, `ops-draft/upms-luks.sh`
- Read **after** forming my own view: `…_Disposition_r1_Sol_Review_…`, `…_r2_Sol_Review_…`, `…_r3_Sol_Review_…`, `…_Round_A0_Claude_Check_…`, `…_Round_A0_R1_Claude_Recheck_…`.

**Ran:**
- `sha256sum` on disposition r6.
- Focused `ls` and `grep` searches inside `workplans/active/`, `review-evidence/`, `src/upms/`, `ops-draft/`, `tests/`.
- Short stdlib `python3` probes (leading-slash normalization, `swapcase` on numeric components, `os.path.isfile` on loop/dir/absent path, `Path('//mnt/upms/verify/x').parent`). The disposable export contains no virtualenv, and system `python3` lacks `psycopg` and `tomllib`, so `upms` modules could not be imported in a probe.

**Not examined or run:**
- No test modules or suites, no mutants, no owner tool execution, no real mounts/devices/mappers, no Unix-socket tests, no network, no external paths.
- `UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r1`–`r4` were not read in full (their evolution was reviewed through the three Codex reviews, r5, and r6 §7).
- `UPMS_Gate_B_R13_r12_Implementation_Report_A0_r2`, `…_A0_r3`, `…_A_`, and the unbundled `findings.md` mutant tables were not read / not present.

## Required closing answers

- **Material findings, including from any tools or agents launched:** A-1 to A-7 and B-1 to B-10 above. No other agents were launched.
- **Realized results or gate evidence:** Reviewed the round A0 reports and `review-evidence/A0-code.diff` (fixture evidence claims for U0 and A5 C1) and ran only short stdlib probes. Produced no gate evidence. Null envelope: examined the files and paths listed above; did **not** examine or execute any `upms` test suite, `upms` module imports (no `psycopg`/`tomllib` in system `python3` inside the export), real mounts/propagation/casefold filesystems, real `crypt`/rclone remotes, owner tool execution, Part A or Part B code, crash durability, or installed behaviour.
- **More than one variant:** No. Reviewed one rule revision (disposition r6) and one applied code diff (`review-evidence/A0-code.diff`); no product or mutant variants were built, edited, or selected.
- **Judgment on accepted authority:** Checked the ratified r12 text and its owner ratification record in `workplans/active/`, the three Codex reviews of r1–r3, and the two Claude checks for recorded tensions against r12. Found the already-recorded SC-R13A-1 ambiguity in r12 §6.1 and the tension noted in A-2 between r12 I-1 ("An unresolved possible scratch target holds") and r6 §2's carve-out for unresolved read-only remote archives (and E-2a's unfollowed-link refusal). Could not reach Git history, the `findings.md` mutant tables, any installed host state, or any files outside this disposable export.
