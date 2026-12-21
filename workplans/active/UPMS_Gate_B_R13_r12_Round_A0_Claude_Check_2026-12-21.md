# Check of R13 r12 round A0 at cc6ec3f

**Claude check, not an independent review: the same model family wrote the code.**

21 December 2026. Subject: `git -C W diff d6be4cc cc6ec3f`. Authority: r12 (SHA-256 `0358bb4c…33`, matches the owner
ratification), I-1, O-1, A5 (C1). Disposition r4 is a proposal and was checked as one.
R and W are as in the brief. Probes: `R/runs/cA0rev/probes/`, `mutants.py`, `probe*.log`.

## Verdict: PASS with repairs

The design is sound. Every configured operand is classified before its first effect, with and without a lifecycle lock
file. Repair F-1, F-2 and F-3 before this is bound. Each is a few lines and needs only a short second check. F-1 and F-2
are regressions this change causes. F-3 is a part of I-1 the round leaves open.

No SERIOUS CHALLENGE. The ratified text is not wrong. Disposition r4 needs two conditions made explicit (Q2).

## Findings

| # | Severity | Where | Failing case | Reproduced | Smallest repair |
|---|---|---|---|---|---|
| F-1 | Medium, repair | `gateb_entry.py` `_unenrolled_targets` with `_path_device`; effect in `daemon.py` `_watch_serving` | **A key-store write can stop the service.** The host is unenrolled with scratch mounted. The new operand list includes `kms.json` and the local log, and both are replaced by rename. If a rename lands between the classifier's open and its check, an off-scratch host gets `target_allocation_unproved`. `_watch_serving` admits once a second and treats any `schema_unsupported` as a lost session: it logs `fenced`, sets exit status 4 and shuts down. A request that meets the same race is refused. | Yes. 11 of 2,000 admissions refused during 336 key-store writes. The real watch loop shut down after 93 polls under constant writes. The old source ran all 400. With one poll a second I estimate about 1 in 10,000 writes would hit it, so it is rare but would be hard to diagnose. | In `require_off_scratch`, repeat an unresolved reading up to three times. On a copy this gave 0 of 2,000 refusals and no shutdown, and the U0 and A5 tests still passed. |
| F-2 | Medium, repair | `backup.py` `_build_and_publish`, `recover`, `LocalTarget.put` | **One backup target on scratch stops backups to the good targets.** The refusal has code `schema_unsupported`, but the per-target handler accepts only `archive_failed`, so the whole run aborts. The full archive is built first and no attempt is recorded, so the target stays due. By reading, `_maintenance` then repeats the build every 15 seconds. I-1 says admission outside scratch is unchanged. | Yes, with a real database. Bad target listed first: the good target gets no archive in two runs, with two full builds. Bad target last: the good one is served, then the run fails. The old source served both. The 15-second repeat was read, not run. | In `_preflight`, once `storage_dir` is known, append `(t, None, "target_unavailable")` when `scratch_refusal(storage_dir)` gives a reason. The bad target then fails alone and the attempt is recorded. |
| F-3 | Medium, repair | `gateb_entry.py` `_unenrolled_targets` | **Links inside the data directory are missed.** With `pg_wal` or a `pg_tblspc` entry linked to scratch, an unenrolled host admits the launch and PostgreSQL would write there. The same holds for `data_dir/replica-backup` and `data_dir/pg.log`. The report lists the first two as F-A0-03 and sends them to part B. I disagree: before enrollment only A0 enforces I-1. The report does not mention the last two. | Yes, at admission: all four admitted, while the classifier given the link itself refuses. No cluster was run. | Add `pg/pg_wal`, each existing `pg/pg_tblspc/*`, `pg.log` and `replica-backup` to the unenrolled operands. `upgrade.py` already refuses routed `pg_wal` and tablespaces. |
| F-4 | Low | `gateb_entry.py` `scratch_refusal` | **A scratch device mounted only somewhere else counts as off scratch.** The device list comes only from mounts exactly at a slot. If `upms-verify` is mounted at another path and its slot is empty, a target there is admitted. I-1 says "or lies on a scratch allocation's device". | Yes. Refused while the slot is mounted, admitted when only the other mount remains. | Also take rows whose source is the mapper name of a scratch allocation. |
| F-5 | Low | `archive_ops.py` `_publish_marker` | **A disable marker can be written to scratch through rclone.** The remote's backend is the local disk. The report's F-A0-04 calls rclone destinations opaque. They are not: `storage_dir` resolves them, and `Writer.recover` already passes that to `route`. Only the marker path skips it. | Yes, for `_put_marker` with real rclone and a local remote: the marker was written under the slot. The outer `_publish_marker` was read, not run. | Classify `storage_dir(settings, dump)` before `_put_marker`. Correct F-A0-04. |
| F-6 | Low | `restore_command.py` `configured_inputs` | `--archive` and `--recovery-key` on scratch are admitted, while `--kit` on scratch refuses. These are reads only, but they hold a scratch file open without the shared lock. | Yes | Add both. Add the archive only when it names an existing file. |
| F-7 | Low | `gateb_entry.py` `route` | Every admission now costs more, and nested admissions pay it again. No lock file and no slots: 0.05 ms before, 1.2 ms now. Scratch mounted: about 2.7 ms for the classifier. The machine was busy and the paths were fixture paths. | Measured | Optional. Resolve each slot and each shared parent once per call. |
| F-8 | Low | `gateb_entry.py` `temporary_parent` | A relative `TMPDIR` now refuses when scratch is mounted. Before, it was made absolute. | Yes | `os.path.abspath(candidate)` |
| F-9 | Low, tests | `tests/test_gateb_routing.py` | Two real guards have no witness: the device test under a linked mount root, and classification of a second temporary-directory candidate. See Q4. | Yes, by mutants | Add one case for each. |

## Answers

### 1. Is everything classified before the first effect?

Yes for configured operands. The exceptions are F-3, F-5 and F-6. I traced each entry from its `main`:

| Entry | Result |
|---|---|
| `cli.init` | `admit_direct` classifies all three roots before `_new_dir`. |
| `cli` restore, `daemon --restore-job` | Classified in the parent process and again in the child, before locks, sweep and work directory. |
| `upmsd` | `route`, then the replica arguments, then `.cutover` and `.lease`. The lock order is unchanged. |
| `--bootstrap` | The same path as `upmsd`. |
| Upgrade, enroll, reconcile | `route` runs before `take_upgrade_lease`. |
| Worker | `admit` runs before the guard session and the object store. |
| Backup worker | Classified in the parent and again in the child, before the private rclone copy. |
| WAL archive command, log-copy server | Direct check at `main`. |
| `mcp`, host check child | They create no files. Host-check notices go into the data directory. |
| `egress` | Administrator tool. It writes only to cgroup and BPF directories. |
| Ledger | Checked before the lease and again before publication. |

For a stored backup target the refusal comes before any write to that target, but after the archive build (F-2).

### 2. Can the classifier answer "off scratch" wrongly?

**This code must stop:** F-3, F-4, F-5.

**The owner side must stop:**
- A link that passes through a link inside an unmounted slot. I confirmed the report's F-A0-01: before the mount the answer
  is off scratch, after it the same path is on scratch. The owner tool closes this today, because `make_mapping` refuses
  a non-empty slot.
- Letter-case spellings (X-2b), second views (X-2a), and another root or namespace (X-3).

**Outside the rule, as r4 §5 says:** links re-pointed by the service account during an operation, and later administrator
mounts. A layered file system whose upper directory is on scratch reports its own device, so it is also missed. r4 should
list that limit.

**Do X-1, X-2a, X-2b, X-3 and H-1 together give R-1?** Not as written. Two more conditions are needed:
1. The slot is empty immediately before the mount (F-A0-01).
2. The scratch device is mounted nowhere else before the mount. X-2a looks only at copies of the mount that contains the
   slot, and X-1's device test sees nothing while the slot is unmounted (F-4).

The owner tool already enforces both, in `make_mapping` and `mount_state`. r4 names neither, so a later edit could drop
them. With both named and tested, and F-3 repaired, I found no further way around the rule. X-1 speaks only of the operand's
own path, so r4 should also say that links PostgreSQL follows inside its data directory are operands. X-3's process check
is a single reading. A process started later in another namespace is covered only by H-1.

### 3. Does it change anything that worked before?

- **No scratch slots:** results are unchanged in every case I tried. Admissions are slower (F-7).
- **Unenrolled with scratch mounted:** F-1, F-2 and F-8 are changes for off-scratch work.
- **Enrolled:** `_classify` is untouched. The direct checks also run there, and refuse writers that no §4.1 scope admits.
  That agrees with r12 §13.
- **Mount table:** not read when no slot directory exists. Unrelated odd rows are skipped.
- **Temporary directory:** the search order is the same as before.

### 4. Do the tests prove what they claim?

Mostly. The controls are real and the first-effect checks are sound. I wrote 12 single-edit mutants. Eight were killed:
guard only with a lock file, guard only without one, one of two stacked mounts, one target only, wrong reason, daemon check
after the locks, dropped `init` operand, unusable temporary directory accepted.

Four survived the U0, A5, E19 and ledger tests:

| Mutant | Meaning |
|---|---|
| Device test uses only the configured slot name | A real gap. With a linked mount root the mutant admits another view of scratch, and the real code refuses it. |
| Only the first temporary candidate is classified | A real gap. An unusable `TMPDIR` followed by `TEMP` on scratch is untested. |
| First ledger check skipped after the seal | Close to equivalent. That lease is not beside the ledger, and publication has its own check. |
| Test-restore root dropped from the operands | Older code. It matters only if that directory is itself another view of scratch. |

No test covers the races in F-1 or the multi-target run in F-2. The report's "40 mutants, all killed" is true of its own list only.

### 5. Do the four changed fixtures hide a behaviour change?

No. Each used a `Mock` or a partial configuration without `data_dir`. A real `Config` always has one, and every production
path that reaches these guards supplies it. The three repaired review-mutant anchors change only the quoted call. The two
BK-7 mutants the report left open are now shown killed in the lead's run outside the sandbox (`R/logs/cA0/anchor3-host.txt`).

### 6. Is it the simplest code that meets the rule?

Nearly. One classifier, one slot list and direct calls at the sites are right. `temporary_parent` relies on a private
`tempfile` function. That is acceptable because the public one writes before anyone can check, and the Python version is
pinned to 3.12. I would not add structure. The repairs fit in the existing functions.

## Examined and not examined

**Examined:** the whole source diff, all entry points above, r12 I-1, O-1 and A5, r4, the round brief, the report (read after
the code), and the owner tool's mount code by reading.

**Run on a copy:** `test_gateb_routing` 56 pass, `test_replica` 62 (33 skipped), `test_archive_ops` 31 pass, twelve probes, 13
mutant runs including the control.

**Not examined or run:** a real mount, mapper or enrolled host; Unix-socket tests; the full suite, which was running
separately; a real cluster with `pg_wal` on scratch; the owner tool; the parts of r12 outside A0. The three earlier Sol
reviews of the disposition were not read, only r4's account of them.

## Closing answers

- **Material findings, including any tool's:** F-1 to F-9 above. No agents or outside models were used.
- **Realized results or gate evidence:** I reviewed the round's fixture evidence for U0 and A5 (C1), and produced probe and
  mutant results on a copy. None of it is gate evidence. What I did not examine is listed above.
- **More than one variant:** yes. 12 mutants, chosen to cover guards the report's list did not. One trial repair for F-1,
  tried once and judged by zero false refusals with the U0 and A5 tests still passing. One probe was rerun after I
  corrected its mount table (F-2) and one after I corrected a secret's name (F-1). The old source was compared for F-1 and F-2.
  All derive from cc6ec3f or d6be4cc, and none was written into W.
