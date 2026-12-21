# Recheck of the A0 repairs and of disposition r5

**Claude check, not an independent review: the same model family wrote the code.**

21 December 2026. Subject: W at `4fe6184` (repairs `072bd36`, disposition r5 `4fe6184`), against `9d5af83`.
R and W are as in the brief. Probes: `R/runs/cA0rev/probes/*_recheck.py`, `mutants2.py`, `recheck1.log`, `recheck2.log`.

## Verdicts

- **Code: PASS with repairs.** All nine findings are closed. One new point, N-1, needs a decision before binding because it
  changes a recovery path on enrolled hosts. The rest are Low.
- **Disposition r5: PASS with repairs.** The argument now holds within its stated limits, and X-2c and X-2d describe what the
  owner tool does. Four statements need correcting. The conditions themselves need no change.

No SERIOUS CHALLENGE to ratified text.

## The nine findings

| # | Closed? | What I reran |
|---|---|---|
| F-1 | Yes | 2,000 admissions during 315 key-store writes: none refused. The real watch loop ran all 400 polls under constant writes. |
| F-2 | Yes | Two targets, both orders, real database: the good target gets its archive in every run and the bad one fails alone. |
| F-3 | Yes | `pg_wal`, a tablespace, `replica-backup` and `pg.log` linked to scratch all refuse. |
| F-4 | Yes | A scratch device mounted only away from its slot refuses. My old probe ends in an error there because it does not catch the refusal. |
| F-5 | Yes | By reading, and by the new test with direct, alias and local targets. |
| F-6 | Yes | The new input check refuses archive and key on scratch and passes a remote name. That `main` and `repair_payloads` call it is by reading. |
| F-7 | Yes | No lock file, slots or mappings: median 1.15 ms before, 0.66 ms now, on the same fixture. |
| F-8 | Yes | A relative `TMPDIR` becomes absolute and works with scratch mounted. |
| F-9 | Yes | Both cases now have a test. |

## New findings

| # | Severity | Where | Failing case | Reproduced | Smallest repair |
|---|---|---|---|---|---|
| N-1 | Medium, decide | `restore_command.py` `_archive_source`; r5 §5 | **Restoring an archive from a wrapper remote now refuses when scratch is mounted**, which is every ready enrolled host. Wrappers such as rclone `crypt` cannot be resolved, so the answer is unproved. The operator sees `target_unavailable`. The same applies to a remote with a relative local path. r5 §5 says such a remote is "outside the rule", so code and text disagree. | Yes: the new code refuses, the old code reached the transfer. The check does not depend on enrollment. The transfer was a stand-in. | Choose one. Either refuse only a remote that resolves to scratch in this read-only path, or keep the refusal and correct r5. If it is kept, tell the operator to copy the archive to local disk first. |
| N-2 | Low | `gateb_entry.py` `_scratch_reading` | **A path starting with two slashes skips the given-path test.** `os.path.abspath` keeps both, and `config.parse` accepts them. A link inside a slot that leads outside is refused with one slash and accepted with two. I missed this in the first check. | Yes, old and new code | Reduce leading slashes to one before comparing. X-2c closes the consequence. |
| N-3 | Low | `gateb_entry.py` `_scratch_devices` | An unsearchable `/dev/mapper` makes every unenrolled admission refuse, even with no slot. By reading, the old code did not look there. The normal mode allows it. | Yes, new code | Accept, or skip the mapping when no slot exists and the directory cannot be searched. |
| N-4 | Low | `gateb_entry.py` `_routed` | With scratch mounted, one looping link, or one link into an unsearchable directory, at the first level of the owner directory refuses every operation. A running daemon would then log `fenced` and stop. Ordinary dangling links pass. | Refusal yes; the stop by reading | Accept, since I-1 holds an unresolved target. The log should give the reason and not only `fenced`. |
| N-5 | Low, tests | `test_gateb_routing.py`, `test_backup.py` | Four of my mutants survive (below). | Yes | Add three short cases. |
| N-6 | Low | r5 E-3 | E-3 says both reasons are `schema_unsupported`. Backup targets now refuse as `archive_failed` with the reason in `detail`. The code is right. | By reading | Amend E-3. |

## The author's different choices

- **Recording the exact reason instead of `target_unavailable`:** better than my proposal. The operator learns what to change.
- **A first-level scan instead of a list of names:** better. It also covers mounts and names I did not list. It is stricter than
  I-1, as the report says, and that is acceptable.
- **`LocalTarget` refusing with `archive_failed`:** right. It makes every loop over targets fail one target at a time.
- **Direct checks on enrolled hosts too (F-A0R1-01):** I agree for places that resolve to scratch. For unresolved remotes, see N-1.

## The repair diff

- **No build when every target is refused:** correct. The attempt is recorded, so the daily slot counts as used; a pending
  deletion still retries it once a minute, by reading. If one
  target is refused and another is merely missing, the archive is still built, as before the change.
- **Second check after the build:** it works when the target directory itself is replaced. When the target is a link that is
  re-pointed, `storage_dir` still names the old place, so this check passes and `LocalTarget` refuses instead. Nothing reached
  scratch and the good target was served. For an rclone remote over a re-pointed link there is no second guard. r5 §5 excludes
  that change. `scratch_refusal(t, dump)` would match the comment better.
- **Directory scan cost:** 2 ms when empty, 5 ms at 1,000 entries, 29 ms at 10,000, 284 ms at 100,000. I did not
  measure a real owner or data directory. No repair needed unless one holds many thousands of first-level entries.
- **Unreadable or foreign entries:** an unreadable directory refuses only beside mounted scratch. An entry on another lawful device
  is classified and passes. On a layered root file system ordinary files can look like another device. That costs time only.
- **Unusual device trees:** no mapper directory, and a mapper name that is not a device, both pass. A looping node refuses.
- **Enrolled hosts:** `_classify` and `route`'s enrolled branch are unchanged. N-1 is the one lawful operation I found that now fails.

**Mutants.** Seven new single-edit mutants on the repair, plus a passing control. Three killed: second check removed, no-build on any
refusal, unread directory answered first. The first pass ran only the 25 U0 and A5 tests of `test_gateb_routing`, `test_backup` and
`test_archive_ops`. The four survivors then ran against all 206 tests of those modules and survived again
(`mutants2_full.log`); no other module was run on them:

| Mutant | Meaning |
|---|---|
| No-build only for `scratch_target_unadmitted` | Targets that are all unproved are untested. |
| Scan stops at the first vanished entry | A real gap: later links would be missed. |
| A mapper-node error counts as "no mapping" | A real gap: it fails open. |
| Preflight skips remote targets | The second check still catches them, at the price of a full build each run. |

## Disposition r5

**X-2c and X-2d match the tool.** `make_mapping` checks owner, type and mode 0755, then that the slot is empty, then records
`mount_intent`, then mounts. `mount_state` rejects any row for the device other than the slot, and is called on the new mapping
before the mount. After the mount, `mapping_observation` calls it again. r5 is right that neither refusal has a test today.

**Does the rule give R-1 now?** Yes, for one naming environment and the limits in §5. I tried these ways around it:

| Attempt | Result |
|---|---|
| Link through a link in the slot | Closed by X-2c. |
| Two leading slashes (N-2) | Works only with a non-empty slot, so closed by X-2c. |
| Device mounted elsewhere, before or after | Closed by X-2d and F-4. |
| Descriptor to the slot held from before the mount | Reaches the directory underneath, not scratch. Argued, not run. |
| **Operator empties a refused slot while an admitted operation runs** | **Works for a link to a file.** Admitted earlier through `a → slot/name`, it can create `slot/name` later. I reproduced the create in the slot, without a mount. r5 excludes this as an administrator change, but it is the expected response to the tool's own refusal. |
| A user-level pass-through file system over scratch | It reports its own device. r5 calls this an administrator action, but the service account may be able to mount one itself. Argued, not run. |
| A path through `/proc/<pid>/root` of a process with another root | The link text and the kernel's walk can differ. Argued, not run. |

**Corrections needed in r5:**
1. §5 against R-1: an unresolved remote is either refused or outside the rule. State one (N-1).
2. Emptying a slot: require that every service process is stopped first, in the refusal's guidance and in H-1.
3. R-1 says "every name inside the data directory" that is followed. A0 scans the first level of five directories. State that
   depth as the realization, and that deeper links are a limit.
4. §5: say "administrator or service account" for layered and pass-through file systems, and add process-root links under `/proc`.

Also amend E-3 (N-6).

## Examined and not examined

**Examined:** the whole repair diff, its report, r5 against r4, and the owner tool's mount path by reading.
**Run on a copy:** `test_gateb_routing` 62, `test_archive_ops` 32, `test_backup` 112 and `test_restore` 41, all passing. My earlier failing
cases, ten new probes, eight mutant runs including the control, and four reruns.

**Not examined or run:** a real mount, mapper or enrolled host; Unix-socket tests; the full suite; a real `crypt` remote; the owner tool;
the author's own 75 mutants; `test_gateb_owner`, `_integration`, `_enablement`, `_storage` and `_ledger`, for which I rely on the report.
X-2a, X-2b and X-3 are not built yet, so I judged them as text.

## Closing answers

- **Material findings, including any tool's:** N-1 to N-6 and the four r5 corrections. No agents or outside models were used.
- **Realized results or gate evidence:** I reviewed the round's fixture evidence for U0 and A5 (C1) and produced probe and mutant results
  on a copy. None is gate evidence. The areas not examined are listed above.
- **More than one variant:** yes. Seven mutants, chosen for guards the repair added. The source at cc6ec3f was compared for N-1, N-2 and F-7.
  No repair was tried. My old probes were adapted to renamed functions. All derive from `4fe6184` or `cc6ec3f`, and nothing was written into W.
