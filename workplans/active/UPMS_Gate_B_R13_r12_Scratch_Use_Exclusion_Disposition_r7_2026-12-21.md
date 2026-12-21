# UPMS Gate B R13 r12 · Scratch use exclusion and last-use proof before the seal · Disposition of SC-R13A-1, r7

21 December 2026 · SSDP 7.2.1 · Drafted by Claude (Opus 5.6; r1 to r6 by Opus 5.5) · D4 proposal. The product owner is asked to endorse the four points of §6.

This revision replaces r6 (SHA-256 `a5a9767103495e2e6dd94d1d1bd827a4767481231ebf34179f4fd5d1e944a62f`). Gemini Helium reviewed r6 and the round A0 code across model families: **PASS with repairs** for each (`UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r6_and_Round_A0_Gemini_Review_2026-12-21.md`, SHA-256 `b3b44c05a3514613e71ecd6cae7a0b02723673fcd0b32a680b1da6c1da767e52`). r7 makes the repairs to the rule; the review did not see r7. §7 maps the changes, §8 answers the code findings.

## 1. The question

r12 §§6.1, 7.2 and 8 require exclusive O "and the (existing) scratch use exclusion". The B-0d `use` locks exist only after the seal, and `setup`, `open` and `teardown` run only before it (SC-R13A-1, upheld as an ambiguity in r12). Before the seal the only lock is the legacy lifecycle lock. It excludes a service writer only while that writer holds shared S. Five kinds of entrant can act without S, the first three at HEAD and the last two also under r3:

1. an unenrolled daemon, which releases S before it creates its endpoint directory and lock files (r1 review);
2. a process of earlier code that is paused in that gap when the new owner starts (F-R13AD2-01);
3. a service on a host with no lifecycle lock file yet, whose target the first owner mount then changes through a second mount view (F-R13AD2-02);
4. a service whose path spells the slot's name differently, on a directory with case-insensitive lookup (F-R13AD3-01);
5. a service whose root directory differs from the owner's in the same mount namespace, so the same mount has another absolute name (F-R13AD3-02).

All have one shape: an entrant without S reaches scratch. So the rule must be that no entrant without S can reach scratch, whatever the owner does next.

## 2. Reading

**R-1. Exclusion before the seal.** Exclusive O on the legacy lifecycle lock is the scratch use exclusion only while this rule holds. An owner operation that relies on it, and cannot establish it, holds.

> A service operation may proceed without shared S only while every actual or prospective operand is positively disjoint from every scratch allocation and reserved slot through its final effect, including during an owner mount. The relation is proved in a common pathname lookup root and mount namespace, and covers alternate spellings and symbolic links, for existing components and for names the owner can later create. An unproved relation refuses before the first effect. An effect bound to an off-scratch object by a held descriptor may rely on that identity only through operations that use the descriptor and cannot traverse into scratch. Every other scratch effect holds S, with its pins and every I-1 gate, from classification through its last effect. Before enrollment there is none, because I-1 refuses it.

Operands include endpoint directories, lock files, and implicit sibling and temporary directories. They also include every name inside the data directory that PostgreSQL or the service follows to another place, such as `pg_wal`, a tablespace link, the server log and the replica backup directory. Checking only the data directory does not cover them.

An operand is a place the operation writes, creates, renames, removes or starts a program on, or a local file it opens. A remote archive that a restore only reads is refused when it resolves to scratch. When its location cannot be resolved, for example behind an rclone `crypt` remote, it passes. Read strictly, I-1 of r12 ("An unresolved possible scratch target holds") would refuse it, so this is an exception that the owner must endorse (§6). The reason for it: the operation writes nothing there, its own destination is classified, and refusing would block recovery on every host with scratch mounted. An unresolved remote that the operation writes to is refused.

**How the rule is established.** The kernel's walk of an absolute path depends on four things only: the process's root directory, the mounts in its mount namespace, how each directory looks up a name, and the symbolic links on the way. Each is bound by the side that can see it. The first two also meet: a mount hides what the slot held before, and it shows a device that may already be mounted elsewhere. X-2c and X-2d bind those two cases.

| Input to the walk | Condition | Bound by |
|---|---|---|
| Symbolic links, and the path itself | **X-1.** The operand's given path and its resolved path are both outside every scratch slot, mounted or not, and its deepest existing ancestor is not on a scratch device. An unresolved relation refuses. | Service entry, before the first effect |
| Mounts | **X-2a.** The slot has one view: no other mount would receive or show a mount made there, directly or through further mounts. | Owner, before `mount_intent` and the mount. The check after the mount stays. |
| Links that a mount would hide | **X-2c.** The slot is a directory of the owner, not writable by the service account, and is empty. No directory above it lets the service account rename or replace a part of the slot's path. A slot that had entries may be emptied only after every UPMS service process has stopped. | Owner, before `mount_intent` and the mount |
| Other mounts of the same device | **X-2d.** The scratch device is mounted nowhere before the mount, and only at its slot after it. | Owner, before and after the mount |
| Name lookup | **X-2b.** The slot has one name: in every directory from the root to the slot, no other spelling reaches the same object. | Owner, before the mount |
| Root directory and mount namespace | **X-3.** Every service process that can still act has the owner's root directory and mount namespace, and was started from code that satisfies X-1. A process of earlier code has ended. | The handoff, plus the owner's process check |

Under X-2 and X-3 the slot has exactly one absolute name for every service process, before and after the mount, and its filesystem can be reached only through that name. X-1 excludes that name from the operand's given and resolved paths. X-2c excludes the remaining case: an outside link to `slot/name`, where `name` was itself a link leading outside. Both paths that X-1 tests are then outside, and only the mount changes where the operand leads. With an empty slot there is no such `name`. An operation admitted through such a link while it still existed could create `slot/name` after someone empties the slot, so emptying it needs the stop above. So an operand that passes X-1 cannot be moved onto scratch by an owner mount, and an operation that passed it needs no S. It may release S, or have none to hold. The W12 lock order therefore stays as ratified.

What remains is a change made by someone else while an operation runs: the service account re-pointing a link or renaming a directory, or an administrator adding a mount. §5 puts these outside the rule, as the ratified entry matrix does. A relative operand is allowed only from a held descriptor.

**How X-3 is met.** A released lock, an empty census, a commit identity or a file hash does not prove it, because a paused process may hold only a path name.
- *Fixtures:* a fresh tree. The test starts every service process after creating it, from the candidate, with the test's own root directory and mount namespace. The report states this.
- *Owner's process check:* before relying on O, every live service-account process must have the owner's root directory and mount namespace. A different or unreadable one holds. This finds a wrong environment. It does not find earlier code, and it is a single reading: a process started later in another environment is covered only by H-1.
- *Installed:* the handoff stops every UPMS service process, verifies that each has ended, checks that the service configuration sets no other root or mount namespace, empties any slot that holds entries only after that stop, and only then allows the first owner operation of the new code. It is part of the installed authority. None exists, and installed `setup` and `open` stay held. This is a named prerequisite, **H-1**, of any later installed permit.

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

**Order of work.** Round A0 implements X-1 on the service side, for unenrolled hosts and implicit operands. Part A (the owner side) builds on A0 and adds X-2 and the owner's process check of X-3. Neither is relied on without the other. Part B keeps the rest of the entry and launch side.

Round A0:
- **E-1.** One classifier decides whether an operand is off scratch, on scratch or unresolved, by the X-1 test. `route` applies it on an unenrolled host and on a host with no lifecycle lock file, before the unenrolled return. It needs no readiness. Hosts without the allocation mounts, and targets on the instance allocation, keep today's result unless a path is at or below a scratch slot.
- **E-2.** Implicit operands go through the same classifier at the parent actually chosen, before the first creation there. Known sites from the r2 review: the startup test-job sweep and its lock (`restore_command.py`), the archive and physical restore socket directories, the `refresh_continuity` temporary tree, and the external ledger's serialization and publication (`gateb_ledger.py`). The list is not exhaustive. Audit every caller of `runtime_acquisition`, `runtime_lock` and `endpoint_acquisitions` and every creation of a file or directory in the service entries, and list each with its class.
- **E-2a.** Before enrollment, the service scans the first level of the data, owner and service directories, the PostgreSQL directory and its `pg_tblspc`. Every link there, and every entry on another device, is an operand.
- **E-3.** Two reasons. The code is `schema_unsupported`, except for a backup target, which fails alone with `archive_failed` and carries the reason in its detail. `scratch_target_unadmitted`: the given path, the resolved path or the device is on a scratch slot, including a link below a slot that resolves outside. `target_allocation_unproved`: the relation cannot be resolved.
- The daemon's lock order does not change (§2).

Part A:

- **D-0a. X-2a.** Before `mount_intent`, read the owner's mount table. Hold `scratch_slot_second_view` if any other mount would receive or show a mount made at the slot: any mount that propagation reaches from the mount that contains the slot, and whose root covers the slot. Follow it through every step: the members of the peer group, their slaves, and, where a slave is itself shared, the members and slaves of its group. A mount on the way counts as a step even when its own root does not cover the slot. A step in another mount namespace shows only as `propagate_from`, so follow that field as well as `master`. An unreadable or ambiguous table holds.
- **D-0b. X-2b.** Test lookup by behaviour, not by filesystem type. For each component from the root to the slot, once it exists and before the mount, look up the same name with the case of its letters swapped in the held parent. It must be absent or a different object, else hold `scratch_slot_second_name`. A component that swapping does not change, such as `2026-12-21`, cannot be probed this way: its parent must be shown to use ordinary lookup by another test, else hold. Alternate spellings beyond letter case exist only where case-insensitive lookup is on, so the one probe detects them. A directory cannot be switched to case-insensitive lookup while it has entries, so the result stays valid once the slot exists. The implementer verifies that kernel rule for the filesystems it admits, and holds on any other. The report names them.
- **D-0c. X-3.** In the census of D-1, require each service-account process's root and mount-namespace identity to equal the owner's. The mount-namespace part exists in `ProcView`. Add the root part as an owner-side condition without changing the sealed route's verdicts.
- **D-0d. X-2c.** `make_mapping`, the only mount site, already creates or checks the slot as the owner's directory and refuses a slot that is not empty (`ops-draft/upms-luks.sh`, "nonempty mount slot"). That refusal is now a required condition of R-1. Keep it between the last change to the slot and `mount_intent`, and add its witness (U12). Its message must tell the operator to stop the service before emptying the slot. None exists today. Today only the slot itself is checked for owner and mode; add the check of the directories above it.
- **D-0e. X-2d.** `mount_state` already refuses a mount of the device anywhere but the slot, and `make_mapping` calls it on the new mapping before the mount. That is now a required condition of R-1, with its witness (U13).
- **D-1. One census.** `ProcView` (`gateb_b3_glue.py`) is the existing census. The owner tool uses that code, not a second copy. If loading it through the pinned loader would pull in the launch machinery, move `ProcView`, `Reference` and only what they need to a leaf module, keep the old import names, and rebind the hashes. Its verdict rules do not change.
- **D-2. One guard per route.** After the seal, call `gateb_b0d_close.last_use` as it is, with the borrowed lifecycle token and `use` tokens in sorted allocation order (the order of `owner_exclusion`). Before the seal, use one small guard that implements the R-2 column from the legacy acquisition. It must refuse on a sealed host. The callers choose by the route that `Tool.locked` already determined, never by trying one and falling back.
- **D-3. Order.** Exclusion (after the seal, before the first scratch observation the checker uses), work parent, census, then the walk (§7.2) or the checker (§8). Check the acquisition again after the walk or the checker, before its result is used. Take the owner's pins before the census and list them exactly.
- **D-4. Refusals.** A busy lock keeps its existing refusal. A failed last-use proof holds `scratch_last_use_unproved` before the seal and keeps the `b0d_*` codes after it. Both are the "live writer or unproved stop" kind of I-6: a lawful drain and a fresh check may clear them. Neither writes a record, withdraws readiness or changes a limit.
- **D-5. Fixture evidence.** The fixture owner is unprivileged and its scratch allocations share the device of the whole fixture tree. A STUB-only substitution may supply the device identity and the process rows, as the quota double does for quota. It must feed the real census code, be unreachable in the installed build, and be reported as control-flow evidence only. A real process census over a real mapping belongs with T15.

## 4. Acceptance added to r12 §17

These are additions to A1, A5, A8, A10 and T8. U0 belongs to round A0, and also covers each data-directory link of R-1; the rest belong to part A. Each starts from a passing control and changes one condition. No row claims X-3 as a product guard. The harness provides it, and the report says how.

| # | Evidence |
|---|---|
| U0 | X-1 on an unenrolled host with a mounted scratch allocation. Control: an endpoint outside scratch starts as today, with the W12 witness unchanged. Change only the endpoint's placement to scratch. With a missing parent, no parent directory, `.cutover` or `.lease` exists after the refusal. With a present parent, the parent is unchanged and neither file exists. The same refusal for: a data directory on scratch; a link resolving to scratch; a link below a slot resolving outside; an unmounted slot path; the same endpoint placement on a host with no lifecycle lock file, with its own control on that branch; `cli.init`; restore; and each implicit operand of E-2 placed on scratch while the configured paths stay off it. All of these give `scratch_target_unadmitted`. An unresolved relation gives `target_allocation_unproved`. Also: a backup target alone gives `archive_failed` with the reason; a restore from an unresolved remote passes; an entry on another device in a scanned directory; the replica backup and log commands. |
| U10 | X-2b, on C1. Control: ordinary lookup. A modelled directory where the swapped spelling reaches the slot, and separately one of its ancestors: `setup` holds before `mount_intent`. Routing evidence only; real case-insensitive lookup belongs with T15. |
| U11 | X-3, on C1 and C6. Control: a service process with the owner's root and namespace passes. Change only its root, and separately only its mount namespace, and separately make each unreadable: the owner holds before any scratch effect. |
| U9 | X-2a, on C1. Control: a slot with one view mounts. A second member of the peer group, and separately a slave, covering the slot: `setup` holds before `mount_intent` and before the mount. A slave of a slave's own group, reached in two steps, also holds, and so does one reached through a mount that does not cover the slot. A peer whose root does not cover the slot passes. An unreadable table holds. This is routing evidence only; real propagation belongs with T15. |
| U12 | X-2c, on C1. Control: an empty slot mounts. Put one link into the slot that leads outside, with an outside link pointing to it: `setup` holds before `mount_intent` and before the mount. The same for a slot, or a directory above it, that the service account can write. |
| U13 | X-2d, on C1. Control: a device mounted nowhere else mounts at its slot. Add a mount of the same device at another place: `setup` holds before `mount_intent` and before the mount. Add one after the first check: the check after the mount holds. |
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
- X-1 rests on the E-2 audit. A service writer that avoids every UPMS entry, a link or directory that the service account changes between classification and use, and a mount or a changed directory made by the administrator after the X-2 check are outside it, as they are for the ratified entry matrix.
- A layered or pass-through filesystem over scratch reports its own device, so X-1's device test does not see it. Building one is an action of the administrator or of the service account, outside the UPMS entries.
- A path through a process link under `/proc` (`root`, `cwd`, `exe`, `fd`) or `/dev/fd` can lead elsewhere than its text says. No configured path should use one, and the service does not detect it.
- The owner's process check sees only its own process namespace. A service process that the owner's namespace does not show is covered only by H-1.
- If an unresolved remote that a restore reads does lie on scratch, the read can fail when the volume goes, and the open file makes the last-use proof hold. Nothing on scratch is written.
- Links deeper than the first level of the scanned directories, and places named only in PostgreSQL configuration, are not classified.
- Until part B is bound, A0 and part A may be bound for fixtures only. H-1 stands before any installed use.
- The case that X-2c closes was shown by a probe of the classifier on fixture paths. Nothing else here has been run. No condition was tested with a real mount.

## 6. Authority

r12 §§7 and 8 are D4 text, which changes by D4 review. R-1 goes further. It completes the meaning of a phrase in §6.1, whose content is normative, and it touches I-1. r6 called this a clarification; the review showed that the word is too weak. The owner is therefore asked to endorse four points:

| # | Point | Effect on ratified r12 |
|---|---|---|
| 1 | **R-1 with X-1, X-2a to X-2d, X-3 and H-1** is what "the (existing) scratch use exclusion" means before the seal. | Completes §6.1. It selects the lock that exists, and adds holds. X-2c and X-2d are mostly applied by the owner tool already. |
| 2 | **A path below a scratch slot is refused** even when it is a link that leads outside. | Stricter than before on an unenrolled host. |
| 3 | **A restore may read from a remote whose location cannot be resolved.** It is refused only when the remote resolves to scratch. | An exception to I-1. Claude had decided this under its delegated authority; because it narrows ratified text, it is the owner's to decide. |
| 4 | **E-2a:** the service refuses on a scratch link in the first level of its scanned directories, even if the operation would not follow it. | Stricter than I-1, which speaks of affected targets. |

If the owner declines point 3, a restore from such a remote is refused while scratch is mounted, and the A0 code changes to match. If the owner declines R-1, the candidate is not bound. Once the points are answered, part A may be built on this reading as an unbound fixture candidate.

**Reopen** if an entrant without S is found that can reach scratch while X-1 to X-3 hold, if the path walk depends on an input not in the §2 table, if the seal can be undone within a boot, or if a workload can populate `upms-alloc` without the seal.

## 7. Changes since r3

| Revision | Finding | Change |
|---|---|---|
| r4 | F-R13AD3-01 to -04 (Sol review of r3) | The review's rule adopted; X-2b, X-3 with the root directory, E-3, D-0b, D-0c, U10, U11 |
| r5 | F-A0-01 (a link inside an unmounted slot) | X-2c, D-0d, U12 |
| r5 | Check, answer 2 (the device mounted elsewhere) | X-2d, D-0e, U13 |
| r5 | Check F-3 (links inside the data directory) | They are operands of R-1; U0 |
| r6 | Recheck N-1 (restore from an unresolved remote) | §2 says what an operand is. A read-only remote source is refused only when it resolves to scratch. |
| r6 | Recheck, correction 2 (emptying a slot during an operation) | X-2c, D-0d and H-1 require the service to be stopped first |
| r6 | Recheck, correction 3 (scan depth) | E-2a, §5 |
| r6 | Recheck, correction 4 (layered filesystems, `/proc` root links) | §5 |
| r6 | Recheck N-6 (refusal code of a backup target) | E-3 |
| r7 | Gemini A-1 (mounts reached in several steps) | X-2a, D-0a, U9 |
| r7 | Gemini A-2 ("clarification" understates) | §2 on remotes, §6 with four owner points |
| r7 | Gemini A-3 (names without letters, filesystem list) | D-0b |
| r7 | Gemini A-4 (directories above the slot) | X-2c, D-0d, U12 |
| r7 | Gemini A-5, A-6 (limits, acceptance rows) | §5; U0, U12, U13 |

Gemini A-7 needs no change. It assumed that the object store can lie outside the data directory. It cannot (§8, B-1).

## 8. Round A0 code: answers to the review

The code reviewed is `1c382bd`. None of this is repaired yet.

| Finding | Answer |
|---|---|
| B-1, object store not scanned (Medium) | Declined. `cfg.objects` is not a setting; `config.py` 130–131 always derives it as `data_dir/objects`, so the scan of the data directory sees a link or another device there. Links deeper inside it are the stated limit of §5. |
| B-2, the ledger is read before its place is checked (Medium) | Accepted, before binding: check first in `serialize`, `compare_and_append` and `confirm_durable`. No write happens before the check today. |
| B-5, a dangling mapper link counts as absent (Low) | Accepted, with B-2: treat it as unresolved. The unsearchable directory stays limit N-3. |
| B-9, the mutant tables were not in the review copy (Low) | Accepted: the binding package includes them. |
| B-3, B-4, B-6 (Low) | Stated limits. B-3 and B-4 concern only reading. The B-6 sockets are test-only and the service only connects to them. |
| B-7, B-8, B-10 (Low) | No change. B-7 costs an unneeded build, B-8 a log field with no value, and B-10 found no defect. |
