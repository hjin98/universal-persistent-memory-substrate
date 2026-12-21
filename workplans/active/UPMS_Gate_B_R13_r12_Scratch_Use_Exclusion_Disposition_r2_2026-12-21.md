# UPMS Gate B R13 r12 · Scratch use exclusion and last-use proof before the seal · Disposition of SC-R13A-1, r2

21 December 2026 · SSDP 7.2.1 · Drafted by Claude (Opus 5.5) · D4 proposal. Not accepted until reviewed across model families. The product owner is asked to endorse the §2 reading.

This revision replaces r1 (SHA-256 `8543e7dfbe485b6f3f2b743e42a6e6a41689c2786b133b40d3e5494cdf81de76`) after the Sol review of r1 (`UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r1_Sol_Review_2026-12-21.md`, SHA-256 `4002a40fa430154653985b72a9a12aa6269ef693c94aa1c0cfb03975c192a5d5`, NO-PASS). §7 maps the changes.

## 1. The challenge

GPT-6.2 Sol stopped R13 r12 part A at `895ed53` with SC-R13A-1 (`UPMS_Gate_B_R13_r12_Implementation_Report_A_2026-12-21.md`, SHA-256 `317f0f01b63e652b7df83541e9c207d11caf5022769ac99654f7547d3cadb71b`). The facts were checked in the code and hold:

- r12 §§6.1, 7.2 and 8 require exclusive O "and the (existing) scratch use exclusion", and §§7.2 and 8 the "last-use census".
- The B-0d `use` lock scope exists only after the seal. Before it, `gateb_b0d_lock.acquire` refuses `b0d_mixed_lock_protocol`, and `gateb_lock.acquire` has no `use` scope.
- `setup`, `open` and `teardown` run only before the seal. `Tool.locked` refuses them afterwards.

So r12's phrase, read as "the B-0d use lock", cannot be met on the only route where it must be met. The challenge is upheld as an ambiguity in r12. It is not a fault in the B-0d locks or in the post-seal hold.

The review of r1 found a second fact, also checked and correct. On an unenrolled host `daemon.main` releases shared S when `route` returns no entry (`daemon.py` 2631–2633), then enters `.cutover` and `.lease` (2634–2635). `gateb_lock.acquire` creates the endpoint's parent directory and the lock file before it takes the endpoint lock (`gateb_lock.py` 118 and 127, before 133). With a socket path on scratch, those are scratch writes made while the owner may hold exclusive O. Nothing refuses that path today, because `route` classifies targets only on an enrolled host. So exclusive O alone does not exclude every service writer at HEAD. r12 I-1 already requires the refusal ("Before enrollment no default bind exists, so a scratch target refuses"); O-1 names one path that misses it, and its list is stated as non-exhaustive.

## 2. Reading

**R-1. The scratch use exclusion is the one the current route already has.**

| Route | Scratch use exclusion | Actions |
|---|---|---|
| Before the seal (legacy lock mode 0644) | Exclusive O on the legacy lifecycle lock, **together with the service-side rule R-1a**. One acquisition then meets both words of the clause. | `setup`, `open`, `teardown`, `status`, `authorize`, `activate` |
| After the seal (legacy lock mode 000) | Exclusive O on the B-0d lifecycle, and exclusive O `use` on every scratch allocation the check reads | `authorize`, `activate`. `status` keeps its present acquisition. It performs no adoption and starts no S6, `boot-settled` or S7. Its lawful journal recovery in `load` stays (F-SCR12-01). |

**R-1a. The service side of the exclusion (I-1 before the seal).**

1. Every service or workload operand, existing or to be created, is classified before the operation's first effect. The endpoint's parent directory and its `.cutover` and `.lease` files are operands, and creating them is an effect.
2. Before enrollment, a scratch target, or a possible scratch target that cannot be resolved, refuses before that effect. No exception exists for lock files. Unplaced writers stay held.
3. After enrollment and before the seal, a lawful scratch effect holds shared S, with its pins and gates, from classification through its last effect.
4. Shared S is held from classification until every endpoint lock the operation takes is held. The operation may then release it as it does today. A host with no lifecycle lock file has no S to hold. Its scratch targets refuse by path.
5. Admission outside scratch is unchanged.

With R-1a, every service writer to scratch either refuses or holds S, and exclusive O excludes every S holder. An owner child inherits the legacy descriptor (`upms-luks.sh` `cmd`), so a surviving child also keeps the next owner out. **The owner may rely on R-1 before the seal only in a candidate that contains R-1a, witnessed on the actual entry paths.** §3 orders the work accordingly.

**R-2. The lock is not the stop proof.** A process that outlives its S acquisition, such as a detached postmaster, is not excluded by either lock. The last-use proof is separate and is always required where r12 names it (§§7.2 and 8):

| Part | Before the seal | After the seal |
|---|---|---|
| Work parent `upms-alloc` | If it exists, it must be readable and `populated 0`. If it is positively absent under a verified parent directory, this part is satisfied: only a workload launch populates it, and that needs the seal. The B-3 helper's own pre-fork check, which requires a present and empty parent (B-0d r8 §1), is unchanged. An unreadable, substituted or ambiguous one holds. | Unchanged: `last_use` requires the parent, present and empty |
| Process references | A stable census of the affected scratch devices. The only references allowed are the owner's own named pins. Anything else, or an unknown or changing sample, holds. | Unchanged: `last_use` |

**R-3. Fresh provisioning (r12 §6.1).** S1–S7 need the exclusion of R-1. A generation formatted by this owner process needs no census: the filesystem did not exist, R-1a admits no writer, and r12 §7.1 requires each scope to be empty with exactly the root charge. A resumed prefix follows the r12 §6.2 replay and prefix rules. A durable S7 takes adoption (§7.2).

**R-4. Nothing else moves.** No legacy `use` scope is added. No B-0d lock is taken, and no B-0d check relaxed, before the seal. `setup`, `open` and `teardown` stay refused after it. I-1 to I-6, the r12 §6.3 exits, the §20 holds and the installed `setup` and `open` holds are unchanged. This reading grants no installed authority.

## 3. D4 realization

**Order of work.** Round A0 implements R-1a, on the entry side only. Part A (the owner side) builds on A0 and does not start on a candidate without it. Part B keeps the rest of the entry and launch side.

Round A0:
- **E-1.** `route` classifies on every host, enrolled or not, before the unenrolled return. The unenrolled test covers scratch only. It takes a target as scratch when its given or resolved path is at or below a scratch mount path, mounted or not, or when its deepest existing ancestor lies on a mounted scratch allocation's device. It must not need readiness, because an unenrolled host may have none. A path or device relation that cannot be resolved holds. A host with no lifecycle lock file gets the same path test. Hosts without the allocation mounts, and instance-allocation targets, keep today's result.
- **E-2.** `daemon.main` keeps S until `.cutover` and `.lease` are both held, then releases it as now. Both endpoint acquisitions there are nonblocking, so S is never held across a wait on an endpoint lock.
- **E-3.** Audit every caller of `runtime_acquisition`, `runtime_lock` and `endpoint_acquisitions`, and every directory or file creation that can precede `route` (`upgrade.take_upgrade_lease`, `restore_command`, `cli`, `worker`, `backup_worker`, `gateb_ledger`). Each must have classified its operands, under S, before its first effect. List each with its disposition.
- **E-4.** A refusal on scratch uses one code, `scratch_target_unadmitted`; an unresolved one keeps `target_allocation_unproved`.

Part A:

- **D-1. One census.** `ProcView` (`gateb_b3_glue.py`) is the existing census. The owner tool uses that code, not a second copy. If loading it through the pinned loader would pull in the launch machinery, move `ProcView`, `Reference` and only what they need to a leaf module, keep the old import names, and rebind the hashes. Its verdict rules do not change.
- **D-2. One guard per route.** After the seal, call `gateb_b0d_close.last_use` as it is, with the borrowed lifecycle token and `use` tokens in sorted allocation order (the order of `owner_exclusion`). Before the seal, use one small guard that implements the R-2 column from the legacy acquisition. It must refuse on a sealed host. The callers choose by the route that `Tool.locked` already determined, never by trying one and falling back.
- **D-3. Order.** Exclusion (after the seal, before the first scratch observation the checker uses), work parent, census, then the walk (§7.2) or the checker (§8). Check the acquisition again after the walk or the checker, before its result is used. Take the owner's pins before the census and list them exactly.
- **D-4. Refusals.** A busy lock keeps its existing refusal. A failed last-use proof holds `scratch_last_use_unproved` before the seal and keeps the `b0d_*` codes after it. Both are the "live writer or unproved stop" kind of I-6: a lawful drain and a fresh check may clear them. Neither writes a record, withdraws readiness or changes a limit.
- **D-5. Fixture evidence.** The fixture owner is unprivileged and its scratch allocations share the device of the whole fixture tree. A STUB-only substitution may supply the device identity and the process rows, as the quota double does for quota. It must feed the real census code, be unreachable in the installed build, and be reported as control-flow evidence only. A real process census over a real mapping belongs with T15.

## 4. Acceptance added to r12 §17

These are additions to A5, A8, A10 and T8. U0 belongs to round A0; the rest belong to part A. Each starts from a passing control and changes one condition.

| # | Evidence |
|---|---|
| U0 | R-1a on an unenrolled host with a mounted scratch allocation. Control: an endpoint outside scratch starts as today. Change only the endpoint's placement to scratch, once with a missing and once with a present parent: the daemon refuses, and no parent directory, `.cutover` or `.lease` exists afterwards. The same for a data directory on scratch, a symbolic link resolving to scratch, an unmounted scratch path, an unresolved relation, and `cli.init` and restore. The owner cannot take exclusive O between classification and the second endpoint lock, and can after it. W12's off-scratch assertion that O may enter in that interval is replaced by this one; its other assertions stay. |
| U1 | A10 positive on C6 before the seal: `open` adopts with exclusive legacy O, no work parent and an empty census apart from the owner's pins. Also with a present, empty work parent. |
| U2 | A live legacy S holder: `open` cannot pass while S is held (the existing acquisition is blocking, so assert that it waits and has no effect) and re-checks after release. |
| U3 | No S holder, and a reference to one scratch device of each kind that the census reports (descriptor, cwd, root, executable, mapping): `open` holds, all records survive, and it passes after the drain. |
| U4 | A populated, an unreadable and a substituted work parent each hold. |
| U5 | An owner descriptor into a scratch device that is not a named pin holds. |
| U6 | After the seal: `open` refuses as today, before any lock on `use` or any census. `authorize` and `activate` take the `use` tokens; a busy token (held by a separate fixture process without lifecycle S), a reference and a non-empty parent each hold before `validate` and before any enrollment write. |
| U7 | Teardown before the seal: a reference holds before `withdraw`. |
| U8 | The unsealed guard refuses on a sealed host. No B-0d lock is acquired on an unsealed one. |

## 5. Limits

- The census sees processes of the service account and the owner tool itself, as it does today. A root process other than the owner tool, and a service-account process in another mount namespace (which holds as unknown), keep their present treatment. This is the ratified B-0d census, not extended here.
- R-1a rests on the E-3 audit. A service writer that avoids every UPMS entry, or a configuration path that the service account changes between classification and use, is outside it, as it is for the ratified entry matrix.
- Until part B is bound, A0 and part A may be bound for fixtures only.
- Nothing here has been run. The counterexample and the reading are derived from the source.

## 6. Authority

r12 §§7 and 8 are D4 text, which changes by D4 review. R-1 also fixes the meaning of a phrase in §6.1, whose content is normative. It selects the mechanism that exists, conditions it on I-1 as ratified, and takes nothing away. This draft treats it as a clarification and asks the owner to endorse it. R-1a adds no rule to I-1; it states I-1's consequence for endpoint files and orders the work. Implementation may proceed on this reading as an unbound fixture candidate after the cross-family review. If the owner declines R-1, the candidate is not bound.

**Reopen** if a legacy route is found that writes scratch without S, if the seal can be undone within a boot, or if `upms-alloc` gains a user that does not need the seal.

## 7. Changes from r1

| Finding in the r1 review | Change |
|---|---|
| SC-R13A-1 counterexample (daemon endpoint files) | R-1a, E-1 to E-4, U0; R-1 is conditional on them; round A0 precedes part A |
| F-R13AD1-02 | `status` row in R-1 |
| F-R13AD1-03 | Work-parent row in R-2 |
| R-3 resumed prefixes | R-3 |
| D-2 to D-4 order; U6 busy case | D-3, U6 |

The review's input table gives `gateb_lock.py` a hash that is short by five characters. The pinned and recomputed value is `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9`. This does not affect the finding.
