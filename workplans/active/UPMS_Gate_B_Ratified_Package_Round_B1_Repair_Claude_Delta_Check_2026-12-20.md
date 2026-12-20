# UPMS Gate B ratified package, round B1 repair: Claude delta check

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic, Opus 5.5), review subagent of the integrating session · **Subject** commit `66012cd` (parent `c87cec4`; B1 at `7223cac`) on `upms-increment-16c-merged`. The repair is by GPT-6.2 Sol (Codex).

**Independence.** Cross-family. I did not write the B1 code or the repair. I wrote the B1 review this repair answers, so this check is not independent of the B1 findings. I rebuilt each check from the code, the model and the ratified text, not from Codex's report. My mutants are new edits, not copies of Codex's catalogue. The integrating session (also Claude) recorded the ratification and made the commit.

**Inputs verified.**
- Ratification record `UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md`: `5f2190d4…`. Owner-tool r4: `737f8518…`. Both match.
- Export S (`R/.dev/wip/i16c/snap-impB1r2`). I extracted `66012cd` with `git archive` and compared it with S using `diff -r`. They are identical, apart from one empty runtime folder (`upms-host-*`) that the running suite created and later removed. I also checked 15 product and test files by SHA-256 against the commit, S and W. All match.
- Codex's `candidate.sha256` matches the committed bytes for every code and test row. Only the `workplans/README.md` row differs, because the integrating commit changed that file again (see F-RB1R2-04).
- W HEAD is `66012cd`. I made no writes in W or S, and no Git writes.

## Verdict

**PASS with repairs** for B1 as repaired at `66012cd`. SC-B1-1 is excluded and stays open.

The product changes are small and correct. F-RB1-01 (High) is closed. The preflight exposure test is now the model's `_policy_affected` rule, applied to the same row the snapshot uses. I reproduced the reviewer probe on both trees. F-RB1-02 is closed: `64bit` is back, and the closed set now equals the sampled profile plus `quota,project`. Every row the B1 review listed under F-RB1-03 now has a killing test.

The repairs needed are test-only. My fresh mutants show the same gap in sibling fields of the same guards. Of 25 fresh edits, 13 survive the module oracles, and 11 of those 13 are real gaps (F-RB1R2-01). Each needs one fixture switch or one record field. No product code has to change. A short delta check, or the integrator's own targeted run, can close this before binding.

## Closure of the B1 findings

| Finding | Status | Evidence |
|---|---|---|
| F-RB1-01 High | **Closed** | See check 1. Probe and witness reproduced on both trees. The rule is exact, and there is no over-reach. |
| F-RB1-02 Medium | **Closed** | `64bit` is in `FEATURES`, in `format_args` (`-O none,64bit,…`), in the shim's feature line and in the argv test. `missing-64bit-feature` holds before mount. |
| F-RB1-03 Medium | **Closed for the listed rows, class still open** | All listed rows now have a killing test. Codex's M01 and M25 claims hold. Fresh sibling edits still survive (F-RB1R2-01). |
| F-RB1-04 Low | Closed | `findings.md` dates the old status lines and records the current base. |
| F-RB1-05 Low | **Closed** | `test_prepare_consumes_owner_published_geometry` sets the injected geometry to `None`. PREPARE then reads the owner record through `bind_storage` and `ChainObservation`. One extra inode refuses, with stores unchanged. The test passed in Codex's integration log (33/33). Codex's R08 (geometry dropped in binding) is killed. |
| F-RB1-06 Low | **Closed, with residue** | The stub now raises `EBADF` for `ioctl` on any `O_PATH` descriptor, before it reads fixture xattrs. A direct test shows this. The residue is F-RB1R2-02. |
| F-RB1-07 Low | Closed for this run | `findings.md` names both escalated file operations by chunk ID. No test ran escalated. The B1 gap stays historical. |
| F-RB1-08 Info | Carried | Unchanged. It is harmless. |

## Checks

**1. F-RB1-01.**
- *Probe.* My own one-test probe ran setup, a simulated reboot, `|handler` as `core_pattern`, then installed `open`.
  - On S, `open` refuses with "core pattern". It records `policy_sample = [<id>, [[scratch:verify, 1], [scratch:decompress, 1], [scratch:diag, 1]]]` and `policy_guard = true`. The manifest shows the same incident and guard `(True, <id>)`. `ready` is absent.
  - On `7223cac`, the same refusal records no sample, and the manifest guard is `(False, '-')`.
- *Witness.* `test_reboot_policy_violation_records_all_current_scratch_generations` from S fails on a `7223cac` tree ("open refused without recording the policy incident"). It passes on S.
- *Exactness.* `check_exposure` now asks whether `ready` exists, or whether some scratch role's active row (last row, not retired) has step `current` or `opening`. The snapshot maps those rows into `model.Scratch`:
  - `current` → `slot.current`;
  - `opening` → `opening` with `open_intent` true;
  - `reserved` → `opening` with `open_intent` false.

  `_policy_affected` returns `slot.current` plus `opening` when `open_intent` holds. So the preflight is non-empty exactly when `_policy_affected` is non-empty. The `ready` term mirrors the locked `policy()` check. The prior state comes from the same published state file.
- *Over-reach.* None. The preflight only decides whether to enter the locked incident route. Under O, recording uses `model._policy_affected(self.snapshot(physical=False))`, as before B1. Reserved rows without intent, retired rows and the instance volume stay outside on both sides. `test_policy_violation_does_not_sample_reserved_generation` shows that a reserved-only prefix refuses with no state change.
- *Side note.* The old B1 predicate also read `mount_intent`. That field is written after formatting, so B1 also missed a same-boot `opening` row before mount. The repair covers it, and `test_policy_violation_records_opening_intent_before_mount` is the witness.

**2. F-RB1-02.** `/etc/mke2fs.conf` on this host has digest `def9e1d4…`, the profile owner-tool r4 §1 names. Its base features plus its ext4 features plus `quota,project` give exactly the 16 names in `FEATURES`. `64bit` sorts first, so the `sorted(features) == list(FEATURES)` check still holds. The missing-feature negative is `missing-64bit-feature` in `test_unapproved_superblock_holds_at_setup`.

**3. F-RB1-03.** See Mutants. Codex's two claims:
- *M01 equivalent.* True. In Codex's results, M01 has no before or after text, and its subject hash equals the candidate. The deleted conjunct no longer exists, so "not applicable" is the plainer word. The inverse edit R01 is killed by the reboot witness, and my own N01 (exposure reads the wrong state) is killed by three tests.
- *M25 redundant.* True for production: both readers gate on `ready` before they call `bind_storage`. The guard is now also killed directly, by a `booting` manifest negative. Keeping it with a direct test is fine.

**4. F-RB1-05 and F-RB1-06.**
- *F-RB1-05.* The new test uses no injection. `observe` patches geometry only when `self.mounted_geometry` is not `None`, and the test sets it to `None`. The other PREPARE tests still inject, as before.
- *F-RB1-06.* The stub's check is `fcntl(fd, F_GETFL) & O_PATH`. Linux reports `O_PATH` in `F_GETFL`, so this is a faithful test. The "." branch in `check_descendants` stays, and now always fails on adoption with a raw `EBADF`.

**5. Scope and ratified rules.** The product diff touches two files.
- `upms-luks.sh`: the exposure predicate, an optional `state=` argument on `active()`, and two pin digests (`STORAGE_SHA256` and `QUOTA_STUB_SHA256`).
- `gateb_storage.py`: `64bit` and a comment.

`gateb_host.py`, `gateb_policy.py`, `gateb_project_quota.py`, `gateb_owner_records.py`, `gateb_protocol.py` and `gateb_entry.py` keep their B1 bytes. No test oracle was weakened. One assertion moved from `splitlines()` membership to substring, which is stricter. Two integration fixtures moved the `pg` alias out of the live tree (F-RB1R2-02). No ratified rule is weakened. SC-B1-1 holds are kept: scratch project rows stay empty, and the comment now routes to the R13 successor.

**6. Tests.** See Tests run.

## New findings

**F-RB1R2-01 · Medium (test witnesses) · `tests/test_gateb_owner.py` shims, `tests/test_gateb_storage.py`.**
*Evidence.* 13 of 25 fresh single edits survive their module oracles (table below). 11 are real gaps in guards B1 added:
- ext4 block size (N05);
- ext4 block count (N06);
- the closed feature set: N07 accepts extra features, and no test has an extra feature;
- `needs_recovery` tolerated before mount (N08);
- mapping sector size (N09);
- mapping length (N10);
- formatter binary path (N23);
- record-reader lower bounds: zero geometry value (N13), zero used inodes (N14), project root inode (N15) and record root inode (N16).

The owner shim prints fixed correct values for these fields and has no control switch for them.
*Rule.* The B1 brief: "every guard you add or change gets a test that fails when it is removed". Owner-tool r4 §1 binds a closed feature set and the mapping geometry checks.
*Consequence.* The code is correct today, but a regression in any of these guards would pass the suite. N07 matters most, because closedness is the ratified property.
*Fix.* Add shim switches: `extra-ext4-feature`, `wrong-block-size`, `wrong-block-count`, `needs-recovery-at-format`, `wrong-mapping-sector-size`, `wrong-mapping-length`, and a formatter manifest with another binary path. Add four record negatives: geometry 0, `used_inodes` 0, project `inode` 0 and `root_inode` 0. Each is one row in an existing loop.

**F-RB1R2-02 · Low · `src/upms/gateb_project_quota.py:137-138`; `tests/test_gateb_integration.py:84-92`.**
*Evidence.* With a faithful stub, any "." alias under a project scope fails adoption with `OSError(EBADF)`, not a `held:` refusal. The default enrolled-host layout still puts `pg -> .` inside the live tree. Two reboot witnesses now pass only because they move the alias outside live (`pg_alias_outside_live=True`).
*Consequence.* This fails closed, so it is safe. But the comment "Even this local alias needs project attribution" describes a path that cannot succeed on Linux. On a real kernel, a host laid out like the default fixture would hold at every reboot adoption. The PGDATA layout constraint is stated in the report only, not in code or authority.
*Fix.* Replace the branch with a `held:` refusal for any symlink. Record "PGDATA alias outside the live quota scope" as an installed-layout constraint for the owner-tool or host-configuration owner, before the installed route opens.

**F-RB1R2-03 · Info · `ops-draft/upms-luks.sh` `policy()`.** My edits N02 (drop the `ready` term in the locked check) and N03 (record an incident with an empty affected set) survive the owner oracle. Both need `ready` visible, no exposed scratch and no unresolved publication. I could not reach that state in the fixture: my probe with a cut at `setup-state` hit the publication fence first. So this is a defensive branch. Record it as such, or add a fixture state that reaches it.

**F-RB1R2-04 · Info · `R/.dev/runs/s16cimpB1r2/findings.md` binding table.** The proposed `workplans/README.md` row is `a8d069dd…`. The committed file is `38c6a601…`, because the integrating commit added rows. The binding record should use the committed hashes. The "prior at `afce68b`" README hash (`5ba085e2…`) is also not the B1 commit's (`7cad7a28…`).

## Mutants

*Method.* Each edit ran in a fresh copy of S, in a uniquely named temporary folder that was deleted afterwards. For an edit to a module the owner tool pins, the pin digest in the copy was refreshed. The first oracle is the full `tests.test_gateb_storage` module (46 tests). Survivors of owner-tool edits were rerun against the full `tests.test_gateb_owner` (72 tests). Survivors of record-reader edits were rerun against `tests.test_gateb_host` plus `tests.test_gateb_upgrade`. A first pass without `UPMS_PG_BIN` failed four PostgreSQL tests in every run. I discarded it and reran everything.

| ID | File | Edit | Result |
|---|---|---|---|
| N01 | owner | exposure reads `self.state`, not the prior file | KILLED (3 policy tests) |
| N02 | owner | locked `policy()`: drop the `ready` term | SURVIVED (F-RB1R2-03) |
| N03 | owner | `if failures and affected` → `if failures` | SURVIVED (F-RB1R2-03) |
| N04 | owner | `setup` never takes the incident route | KILLED |
| N05 | owner | `Block size` check → true | SURVIVED |
| N06 | owner | block count → `blocks > 0` | SURVIVED |
| N07 | owner | closed feature set → superset accepted | SURVIVED |
| N08 | owner | `needs_recovery` stripped before mount too | SURVIVED |
| N09 | owner | mapping sector size → echo the observed value | SURVIVED |
| N10 | owner | mapping length → echo the observed value | SURVIVED |
| N11 | owner | adopted compare skips `geometry` | KILLED |
| N12 | owner | adopted role inode compare → pass | KILLED |
| N13 | storage | geometry `value <= 0` → `< 0` | SURVIVED |
| N14 | storage | `0 < used_inodes` → `0 <=` | SURVIVED |
| N15 | storage | drop project `inode <= 0` | SURVIVED |
| N16 | storage | drop `root_inode <= 0` | SURVIVED |
| N17 | quota | descendant directory inherit flag unchecked | KILLED |
| N18 | quota | links outside scope: `!=` → `>` | KILLED |
| N19 | quota | drop the inode usage bound | KILLED |
| N20 | quota | fresh root may be non-empty | KILLED |
| N21 | quota | drop the quota-stat version check | KILLED |
| N22 | quota | project root on another mount → accept | KILLED |
| N23 | owner | formatter binary path → true | SURVIVED |
| N24 | owner | formatter binary digest → true | KILLED |
| N25 | quota | `check_tag` ignores the inherit flag | KILLED |

Totals: 25 valid edits, 12 killed and 13 survived. Two survivors are defensive (N02, N03) and 11 are gaps (F-RB1R2-01). All nine owner-tool survivors also passed the full `tests.test_gateb_owner` module (72 tests each, about 1,690–1,770 s). All four reader survivors passed `tests.test_gateb_host` plus `tests.test_gateb_upgrade`.

## Binding changes

The B1 column is `7223cac`. The candidate column is `66012cd`. I recomputed every hash from the commits.

| Path | B1 (`7223cac`) | Candidate (`66012cd`) |
|---|---|---|
| `ops-draft/upms-luks.sh` | `cdf03138fef109ca196acf78da3668a58dd3736fda5ea542f962cfb4de31e7cf` | `1f343adecec75cb2261b3a67614e633e89d182aa46e77fe072b624747a1b5fd2` |
| `src/upms/gateb_storage.py` | `c6607ff51fd1bd426df28d922795e0aae11da5e3717b6469ac28565feedaac1d` | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` |
| `tests/gateb_quota_stub.py` | `f6728cb62960c9cf6939972da80ac5060311736a9afd5f5dadc40065dc0448eb` | `cdf4d7ecee452f35089ead5e7b1b3e9f1ded30cae7264838b836063b7b2db56c` |
| `tests/test_gateb_storage.py` | `efafa28a3f0b6999be6b262c97499dd2d9e76ed8a8bbdfc41fa975e6badba7f8` | `4f9179cc6cd1fe21e5d2c898574fbb0312c77fd49789c7516cd01537b46ea0e3` |
| `tests/test_gateb_owner.py` | `51c7d399e5b5e989967413b8b7dc26231f9a05d111f71ed714ca73c015a15849` | `1f86af39d8d81308e1abfc63c7842872906ced4ca350685c1043af78fa70c9d2` |
| `tests/test_gateb_integration.py` | `baa806c6d52500f821e658cb0a90202440c18e5133ca4fe31f43f34c6127a215` | `b3cdbf84efd00237e72dfc68832f74631a54eee46feee9f9287df64cd90fe3d3` |
| `workplans/README.md` | `7cad7a28d6ca67afd65d012a48d05070df7b092e4e05919419367b1e974b653c` | `38c6a601e576a8ffd1f4c40b5f07ebcece17f3c7f0bb672950c004114dfacaf9` |
| B1 r2 implementation report | absent | `1c064b4f0e11d4de767f878b6070440c83753672b3589811b0c443b39c382b65` |

Unchanged from B1: `gateb_host.py` `607599a9…`, `gateb_policy.py` `42137528…`, `gateb_project_quota.py` `5b0d0ecb…`, `gateb_owner_records.py` `f29877f4…`, `gateb_protocol.py` `7b1cad41…`, `gateb_entry.py` `591ca6ca…`, `test_gateb_l0_kit.py` `790a3b8a…`. The owner tool's two refreshed pins match the new `gateb_storage.py` and `gateb_quota_stub.py`. Against the round A owner binding, the changed rows are the owner tool (`7697bcc6…` → `1f343ade…`), `gateb_host.py` (`95da24d8…` → `607599a9…`), `test_gateb_integration.py` (`baa806c6…` → `b3cdbf84…`) and `test_gateb_owner.py` (`bc3f7cc2…` → `1f86af39…`). This matches Codex's table, except the README row (F-RB1R2-04).

## Tests run

| Module | Where | Ran | Result | Seconds |
|---|---|---:|---|---:|
| `tests.test_gateb_storage` | copy of S | 46 | OK | 74.6 |
| `tests.test_gateb_owner` | copy of S | 72 | OK | 1,670.8 |
| reboot witness, alone | copy of S | 1 | OK | 3.4 |
| reboot witness, alone | `7223cac` + S storage tests | 1 | FAIL (expected) | 3.4 |
| reviewer probe | S and `7223cac` | 1 each | see check 1 | 3.2 each |

The Unix-socket tests ran in this sandbox. Their only failure, in the first attempt, was the unset `UPMS_PG_BIN`, which I then set. The run used `nice -n 19` and `PYTHONPATH=src:.`, and there were no leftover `upmspg*` folders. I did not rerun `test_gateb_integration`, `test_gateb_l0_kit`, `test_gateb_host` alone or `test_gateb_upgrade` alone. Codex's logs show 33, 11, 56 and 52 passing on the same bytes. The integrating session's suite on S (`impB1r2-snap-suite.log`) had no `.DONE` and no result line when I finished, so I did not use it.

## Readiness

**Ready for an owner binding record after the F-RB1R2-01 negatives land**, scoped like round A: fixture-only, scratch rows empty, installed setup and open held. The repairs touch tests only, so a targeted run of `test_gateb_storage` and `test_gateb_owner` on the result is enough. The integrator can verify that each new negative kills its mutant (N05–N10, N13–N16, N23). The binding record should:
- use the committed hashes above (F-RB1R2-04);
- carry F-RB1R2-02 to the installed-layout owner;
- note F-RB1R2-03 as a defensive branch.

SC-B1-1 stays open. Quota-backed scratch writers stay held until an R13 successor and B-3 Rule 4 change are reviewed and ratified. This does not block binding the B1 fixture code.

Carried, unchanged: the custody aggregate project, installed formatter and dependency qualification, kernel-backed quota and geometry witnesses, later-root reuse, F-RB1-08, and the B2 items.

## Appendix

**Commands.**
- `sha256sum`, `git diff`, `git show` and `git archive` on W (read-only); `diff -r` against S.
- A two-tree reviewer probe, and the reboot witness on S and on `7223cac`.
- Two baseline modules.
- 25 mutants: 25 storage-oracle runs, 9 owner-oracle reruns and 4 host-plus-upgrade reruns.
- One reachability probe for the ready-only branch.

I ran no owner tool against the host, and no `sudo`, `mkfs`, `mount`, `losetup`, `cryptsetup`, `tune2fs`, `chattr` or `setquota`. I read `/etc/mke2fs.conf` (read-only) to confirm the feature set.

**Null envelope.** I examined:
- the full `7223cac..66012cd` product and test diff;
- the exposure predicate against `_policy_affected` and the snapshot mapping;
- the locked incident route;
- the formatter feature set against the sampled profile;
- the quota stub's `O_PATH` check;
- the new integration test's geometry path;
- Codex's mutant results for M01 and M25;
- Codex's module logs and candidate hashes;
- the binding hashes.

I did not examine:
- `test_gateb_integration`, `test_gateb_upgrade`, `test_gateb_host` or `test_gateb_l0_kit` in my own runs (I rely on Codex's logs for the same bytes);
- Codex's other 36 mutant logs beyond M01 and M25;
- real kernel or ext4 behaviour;
- installed paths;
- SC-B1-1 text, which is outside this round.

**Materiality basis.** Owner-tool r4 §§1, 3 and 5, D-OT-1, and the B1 brief's guard-test rule.
