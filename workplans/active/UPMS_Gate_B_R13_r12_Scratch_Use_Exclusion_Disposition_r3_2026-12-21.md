# UPMS Gate B R13 r12 · Scratch use exclusion and last-use proof before the seal · Disposition of SC-R13A-1, r3

21 December 2026 · SSDP 7.2.1 · Drafted by Claude (Opus 5.5) · D4 proposal. Not accepted until reviewed across model families. The product owner is asked to endorse the §2 reading.

This revision replaces r2 (SHA-256 `43f51e4d8079f571856f4445a7a74602614e05c2b7302b8b6798588df3c19341`) after the Sol review of r2 (`UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r2_Sol_Review_2026-12-21.md`, SHA-256 `781b3363eb859537cf32b1a23c342ad6c4f17853a867ca5b82ddcc0119f5c2d2`, NO-PASS). Both High findings are accepted. The rule is restated as three conditions, because r1 and r2 each missed a case by naming paths. §7 maps the changes.

## 1. The question

r12 §§6.1, 7.2 and 8 require exclusive O "and the (existing) scratch use exclusion". The B-0d `use` locks exist only after the seal, and `setup`, `open` and `teardown` run only before it (SC-R13A-1, upheld as an ambiguity in r12). Before the seal the only lock is the legacy lifecycle lock. It excludes a service writer only while that writer holds shared S. At HEAD three kinds of entrant can act without S:

1. an unenrolled daemon, which releases S before it creates its endpoint directory and lock files (r1 review);
2. a process of earlier code that is paused in that gap when the new owner starts (F-R13AD2-01);
3. a service on a host with no lifecycle lock file yet, whose target the first owner mount then changes through a second mount view (F-R13AD2-02).

All three have one shape: an entrant without S reaches scratch. So the rule must be that no entrant without S can reach scratch, whatever the owner does next.

## 2. Reading

**R-1. Exclusion before the seal.** Exclusive O on the legacy lifecycle lock is the scratch use exclusion when X-1, X-2 and X-3 hold. Without any one of them, the owner operation that relies on it holds.

- **X-1. Admission.** Before its first effect, every service or workload operation falls in one of three classes, over every operand, existing or to be created. Endpoint directories, lock files, implicit sibling and temporary directories are operands.
  - *Stays off scratch.* No operand's given or resolved path is at or below a scratch slot, mounted or not, and no operand lies on a scratch allocation's device. Such an operation needs no S. It may release S, or have none to hold.
  - *Scratch effect.* It holds S, with its pins and every I-1 gate, from classification through its last effect. Before enrollment this class is empty, because I-1 refuses it.
  - *Anything else*, including an unresolved relation, refuses before the first effect.
- **X-2. One view.** The owner mounts a scratch allocation only when the slot has no second view through which the mount would appear at another path. It checks this before the mount, and before `mount_intent` is saved. The existing check after the mount stays.
- **X-3. Population.** Every service process that can still act on the host was started from code that satisfies X-1, in the owner's mount namespace. A process of earlier code must have ended. A released lock, an empty census, a commit identity or a file hash does not prove that, because a paused process may hold only a path name.

Together they close the shape in §1. An operation in the first class cannot reach scratch: its path is outside the fixed slots, and by X-2 a mount at a slot shows nowhere else. One in the second class is excluded by O. X-3 says there is no other kind of entrant. An owner child inherits the legacy descriptor (`upms-luks.sh` `cmd`), so a surviving child also keeps the next owner out.

**How X-3 is met.** *Fixtures:* a fresh tree, where the test starts every service process after creating it and from the candidate. The report states this. *Installed:* the handoff that stops every UPMS service process, verifies that each has ended, and only then allows the first owner operation of the new code is part of the installed authority. None exists, and installed `setup` and `open` stay held. This is a named prerequisite, **H-1**, of any later installed permit.

**After the seal** the exclusion is exclusive O on the B-0d lifecycle plus exclusive O `use` on every scratch allocation the check reads. It applies to `authorize` and `activate`. `status` keeps its present acquisition in both routes. It performs no adoption and starts no S6, `boot-settled` or S7. Its lawful journal recovery in `load` stays (F-SCR12-01).

**Names below a slot.** A given path below a scratch slot refuses even when it is a symbolic link that now resolves outside. A mount at the slot would cover that name and change its meaning. The enrolled classifier already treats it so (`gateb_entry.py` `_classify`). This is an explicit compatibility decision for an unenrolled host where someone placed a link inside a reserved slot. The owner is asked to endorse it with the reading.

**R-2. The lock is not the stop proof.** A process that outlives its S acquisition, such as a detached postmaster, is not excluded by either lock. The last-use proof is separate and is always required where r12 names it (§§7.2 and 8):

| Part | Before the seal | After the seal |
|---|---|---|
| Work parent `upms-alloc` | If it exists, it must be readable and `populated 0`. If it is positively absent under a verified parent directory, this part is satisfied: only a workload launch populates it, and that needs the seal. The B-3 helper's own pre-fork check, which requires a present and empty parent (B-0d r8 §1), is unchanged. An unreadable, substituted or ambiguous one holds. | Unchanged: `last_use` requires the parent, present and empty |
| Process references | A stable census of the affected scratch devices. The only references allowed are the owner's own named pins. Anything else, or an unknown or changing sample, holds. | Unchanged: `last_use` |

**R-3. Fresh provisioning (r12 §6.1).** S1–S7 need the exclusion of R-1. A generation formatted by this owner process needs no census: the filesystem did not exist, X-1 admits no writer before readiness, and r12 §7.1 requires each scope to be empty with exactly the root charge. A resumed prefix follows the r12 §6.2 replay and prefix rules. A durable S7 takes adoption (§7.2).

**R-4. Nothing else moves.** No legacy `use` scope is added. No B-0d lock is taken, and no B-0d check relaxed, before the seal. `setup`, `open` and `teardown` stay refused after it. I-1 to I-6, the r12 §6.3 exits, the §20 holds, the ratified W12 witness and the installed holds are unchanged. This reading grants no installed authority.

## 3. D4 realization

**Order of work.** Round A0 implements X-1 on the service side, for unenrolled hosts and implicit operands. Part A (the owner side) builds on A0 and adds X-2. Neither is relied on without the other. Part B keeps the rest of the entry and launch side.

Round A0:
- **E-1.** One classifier decides whether an operand is off scratch, on scratch or unresolved, by the X-1 test. `route` applies it on an unenrolled host and on a host with no lifecycle lock file, before the unenrolled return. It needs no readiness. Hosts without the allocation mounts, and targets on the instance allocation, keep today's result unless a path is at or below a scratch slot.
- **E-2.** Implicit operands go through the same classifier at the parent actually chosen, before the first creation there. Known sites from the r2 review: the startup test-job sweep and its lock (`restore_command.py`), the archive and physical restore socket directories, the `refresh_continuity` temporary tree, and the external ledger's serialization and publication (`gateb_ledger.py`). The list is not exhaustive. Audit every caller of `runtime_acquisition`, `runtime_lock` and `endpoint_acquisitions` and every creation of a file or directory in the service entries, and list each with its class.
- **E-3.** A target on scratch refuses `schema_unsupported` with reason `scratch_target_unadmitted`. An unresolved one keeps `target_allocation_unproved`.
- The daemon's lock order does not change. S is released before the endpoint locks as today, because the endpoint is then known to stay off scratch.

Part A:

- **D-0. X-2.** Before `mount_intent`, read the owner's mount table. Hold `scratch_slot_second_view` if any other mount would receive or show a mount made at the slot: a member or a slave of the peer group of the mount that contains the slot, whose root covers the slot. An unreadable or ambiguous table holds.
- **D-1. One census.** `ProcView` (`gateb_b3_glue.py`) is the existing census. The owner tool uses that code, not a second copy. If loading it through the pinned loader would pull in the launch machinery, move `ProcView`, `Reference` and only what they need to a leaf module, keep the old import names, and rebind the hashes. Its verdict rules do not change.
- **D-2. One guard per route.** After the seal, call `gateb_b0d_close.last_use` as it is, with the borrowed lifecycle token and `use` tokens in sorted allocation order (the order of `owner_exclusion`). Before the seal, use one small guard that implements the R-2 column from the legacy acquisition. It must refuse on a sealed host. The callers choose by the route that `Tool.locked` already determined, never by trying one and falling back.
- **D-3. Order.** Exclusion (after the seal, before the first scratch observation the checker uses), work parent, census, then the walk (§7.2) or the checker (§8). Check the acquisition again after the walk or the checker, before its result is used. Take the owner's pins before the census and list them exactly.
- **D-4. Refusals.** A busy lock keeps its existing refusal. A failed last-use proof holds `scratch_last_use_unproved` before the seal and keeps the `b0d_*` codes after it. Both are the "live writer or unproved stop" kind of I-6: a lawful drain and a fresh check may clear them. Neither writes a record, withdraws readiness or changes a limit.
- **D-5. Fixture evidence.** The fixture owner is unprivileged and its scratch allocations share the device of the whole fixture tree. A STUB-only substitution may supply the device identity and the process rows, as the quota double does for quota. It must feed the real census code, be unreachable in the installed build, and be reported as control-flow evidence only. A real process census over a real mapping belongs with T15.

## 4. Acceptance added to r12 §17

These are additions to A1, A5, A8, A10 and T8. U0 belongs to round A0; the rest belong to part A. Each starts from a passing control and changes one condition. No row claims X-3 as a product guard. The harness provides it, and the report says how.

| # | Evidence |
|---|---|
| U0 | X-1 on an unenrolled host with a mounted scratch allocation. Control: an endpoint outside scratch starts as today, with the W12 witness unchanged. Change only the endpoint's placement to scratch. With a missing parent, no parent directory, `.cutover` or `.lease` exists after the refusal. With a present parent, the parent is unchanged and neither file exists. The same refusal for: a data directory on scratch; a link resolving to scratch; a link below a slot resolving outside; an unmounted slot path; an unresolved relation; a host with no lifecycle lock file; `cli.init`; restore; and each implicit operand of E-2 placed on scratch while the configured paths stay off it. |
| U9 | X-2, on C1. Control: a slot with one view mounts. A second member of the peer group, and separately a slave, covering the slot: `setup` holds before `mount_intent` and before the mount. A peer whose root does not cover the slot passes. An unreadable table holds. This is routing evidence only; real propagation belongs with T15. |
| U1 | A10 positive on C6 before the seal: `open` adopts with exclusive legacy O, no work parent and an empty census apart from the owner's pins. Also with a present, empty work parent. |
| U2 | A live legacy S holder: `open` cannot pass while S is held (the existing acquisition is blocking, so assert that it waits and has no effect) and re-checks after release. |
| U3 | No S holder, and a reference to one scratch device of each kind that the census reports (descriptor, cwd, root, executable, mapping): `open` holds, all records survive, and it passes after the drain. |
| U4 | A populated, an unreadable and a substituted work parent each hold. |
| U5 | An owner descriptor into a scratch device that is not a named pin holds. |
| U6 | After the seal: `open` refuses as today, before any lock on `use` or any census. `authorize` and `activate` take the `use` tokens; a busy token (held by a separate fixture process without lifecycle S), a reference and a non-empty parent each hold before `validate` and before any enrollment write. |
| U7 | Teardown before the seal: a reference holds before `withdraw`. |
| U8 | The unsealed guard refuses on a sealed host. No B-0d lock is acquired on an unsealed one. |

## 5. Limits

- The census sees processes of the service account and the owner tool itself, as it does today. A service-account process in another mount namespace holds as unknown. This is the ratified B-0d census, not extended here.
- X-1 rests on the E-2 audit. A service writer that avoids every UPMS entry, a configured path that the service account re-points between classification and use, and a mount made by the administrator after the X-2 check are outside it, as they are for the ratified entry matrix.
- Until part B is bound, A0 and part A may be bound for fixtures only. H-1 stands before any installed use.
- Nothing here has been run. The counterexamples and the reading are derived from the source.

## 6. Authority

r12 §§7 and 8 are D4 text, which changes by D4 review. R-1 also fixes the meaning of a phrase in §6.1, whose content is normative. It selects the lock that exists, conditions it on I-1 as ratified, and adds two holds (X-2, X-3). It removes nothing. This draft treats it as a clarification and asks the owner to endorse it. Implementation may proceed on this reading as an unbound fixture candidate after the cross-family review. If the owner declines R-1, the candidate is not bound.

**Reopen** if an entrant without S is found that can reach scratch under X-1 to X-3, if the seal can be undone within a boot, or if a workload can populate `upms-alloc` without the seal.

## 7. Changes from r2

| Finding in the r2 review | Change |
|---|---|
| F-R13AD2-01 (paused earlier code) | X-3 and H-1. The census and candidate identity are stated as insufficient. |
| F-R13AD2-02 (second mount view) | X-1's path test over the fixed slots with X-2's check before the mount; D-0, U9 |
| F-R13AD2-03 (outward link below a slot) | Refused, as an explicit compatibility decision put to the owner |
| F-R13AD2-04, -05 (implicit operands) | E-2 with the named sites; U0 |
| E-2 of r2 (S held through the endpoint locks) | Withdrawn. X-1 makes it unnecessary, and W12 stays as ratified. |
| E-4 and U0 wording | E-3 and U0 |
