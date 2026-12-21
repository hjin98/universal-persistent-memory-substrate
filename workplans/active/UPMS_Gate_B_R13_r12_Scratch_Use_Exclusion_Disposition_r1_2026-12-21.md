# UPMS Gate B R13 r12 · Scratch use exclusion and last-use proof before the seal · Disposition of SC-R13A-1, r1

21 December 2026 · SSDP 7.2.1 · Drafted by Claude (Opus 5.5) · D4 proposal. Not accepted until reviewed across model families. The product owner is asked to endorse the §2 reading.

## 1. The challenge

GPT-6.2 Sol stopped R13 r12 part A at `895ed53` with SC-R13A-1 (`UPMS_Gate_B_R13_r12_Implementation_Report_A_2026-12-21.md`, SHA-256 `317f0f01b63e652b7df83541e9c207d11caf5022769ac99654f7547d3cadb71b`). The facts were checked in the code and hold:

- r12 §§6.1, 7.2 and 8 require exclusive O "and the (existing) scratch use exclusion", and §§7.2 and 8 the "last-use census".
- The B-0d `use` lock scope exists only after the seal. Before it, `gateb_b0d_lock.acquire` refuses `b0d_mixed_lock_protocol`, and `gateb_lock.acquire` has no `use` scope.
- `setup`, `open` and `teardown` run only before the seal. `Tool.locked` refuses them afterwards.

So r12's phrase, read as "the B-0d use lock", cannot be met on the only route where it must be met. The challenge is upheld as an ambiguity in r12. It is not a fault in the B-0d locks or in the post-seal hold.

## 2. Reading

**R-1. The scratch use exclusion is the one the current route already has.**

| Route | Scratch use exclusion | Actions |
|---|---|---|
| Before the seal (legacy lock mode 0644) | Exclusive O on the legacy lifecycle lock. It is one acquisition that meets both words of the clause. | `setup`, `open`, `teardown`, `status`, `authorize`, `activate` |
| After the seal (legacy lock mode 000) | Exclusive O on the B-0d lifecycle, and exclusive O `use` on every scratch allocation the check reads | `authorize`, `activate`. `status` keeps its present acquisition: it adopts and changes nothing. |

Why exclusive O is sufficient as the lock before the seal: the legacy protocol has no narrower use scope. `route` holds shared S on this lock through the caller's effect, for enrolled and unenrolled callers (`gateb_entry.py` 717–768), and `lifecycle_acquisition` does the same for host readers (`gateb_host.py` 745–772). Exclusive O therefore excludes every current holder. An owner child inherits the legacy descriptor (`upms-luks.sh` `cmd`), so a surviving child also keeps the next owner out.

**R-2. The lock is not the stop proof.** A process that outlives its S acquisition, such as a detached postmaster, is not excluded by either lock. The last-use proof is separate and is always required where r12 names it (§§7.2 and 8):

| Part | Before the seal | After the seal |
|---|---|---|
| Work parent `upms-alloc` | If it exists, it must be readable and `populated 0`. If it is positively absent under a verified parent directory, this part is satisfied: B-0d launch, its only user, needs the seal. An unreadable, substituted or ambiguous one holds. | Unchanged: `last_use` requires the parent, present and empty |
| Process references | A stable census of the affected scratch devices. The only references allowed are the owner's own named pins. Anything else, or an unknown or changing sample, holds. | Unchanged: `last_use` |

**R-3. Fresh provisioning (r12 §6.1).** S1–S7 need the exclusion of R-1. They need no census: the filesystem did not exist, no writer is admitted (I-1), and r12 §7.1 already requires each scope to be empty with exactly the root charge.

**R-4. Nothing else moves.** No legacy `use` scope is added. No B-0d lock is taken, and no B-0d check relaxed, before the seal. `setup`, `open` and `teardown` stay refused after it. I-1 to I-6, the r12 §6.3 exits, the §20 holds and the installed `setup` and `open` holds are unchanged. This reading grants no installed authority.

## 3. D4 realization

- **D-1. One census.** `ProcView` (`gateb_b3_glue.py`) is the existing census. The owner tool uses that code, not a second copy. If loading it through the pinned loader would pull in the launch machinery, move `ProcView`, `Reference` and only what they need to a leaf module, keep the old import names, and rebind the hashes. Its verdict rules do not change.
- **D-2. One guard per route.** After the seal, call `gateb_b0d_close.last_use` as it is, with the borrowed lifecycle token and `use` tokens in sorted allocation order (the order of `owner_exclusion`). Before the seal, use one small guard that implements the R-2 column from the legacy acquisition. It must refuse on a sealed host. The callers choose by the route that `Tool.locked` already determined, never by trying one and falling back.
- **D-3. Order.** Exclusion, work parent, census, then the walk (§7.2) or the checker (§8). Check the acquisition again after the walk or the checker, before its result is used. Take the owner's pins before the census and list them exactly.
- **D-4. Refusals.** A busy lock keeps its existing refusal. A failed last-use proof holds `scratch_last_use_unproved` before the seal and keeps the `b0d_*` codes after it. Both are the "live writer or unproved stop" kind of I-6: a lawful drain and a fresh check may clear them. Neither writes a record, withdraws readiness or changes a limit.
- **D-5. Fixture evidence.** The fixture owner is unprivileged and its scratch allocations share the device of the whole fixture tree. A STUB-only substitution may supply the device identity and the process rows, as the quota double does for quota. It must feed the real census code, be unreachable in the installed build, and be reported as control-flow evidence only. A real process census over a real mapping belongs with T15.

## 4. Acceptance added to r12 §17

These are additions to A8, A10 and T8. Each starts from a passing control and changes one condition.

| # | Evidence |
|---|---|
| U1 | A10 positive on C6 before the seal: `open` adopts with exclusive legacy O, no work parent and an empty census apart from the owner's pins. Also with a present, empty work parent. |
| U2 | A live legacy S holder: `open` cannot pass while S is held (the existing acquisition is blocking, so assert that it waits and has no effect) and re-checks after release. |
| U3 | No S holder, and a reference to one scratch device of each kind that the census reports (descriptor, cwd, root, executable, mapping): `open` holds, all records survive, and it passes after the drain. |
| U4 | A populated, an unreadable and a substituted work parent each hold. |
| U5 | An owner descriptor into a scratch device that is not a named pin holds. |
| U6 | After the seal: `open` refuses as today, before any lock on `use` or any census. `authorize` and `activate` take the `use` tokens; a busy token, a reference and a non-empty parent each hold before `validate` and before any enrollment write. |
| U7 | Teardown before the seal: a reference holds before `withdraw`. |
| U8 | The unsealed guard refuses on a sealed host. No B-0d lock is acquired on an unsealed one. |

## 5. Limits

- The census sees processes of the service account and the owner tool itself, as it does today. A root process other than the owner tool, and a service-account process in another mount namespace (which holds as unknown), keep their present treatment. This is the ratified B-0d census, not extended here.
- The claim that S is held through every effect rests on the routes named in R-1. O-1 to O-3 and O-8 (part B) close the direct-admission paths. Until part B is bound, part A may be bound for fixtures only, with this limit stated.

## 6. Authority

r12 §§7 and 8 are D4 text, which changes by D4 review. R-1 also fixes the meaning of a phrase in §6.1, whose content is normative. It selects the mechanism that exists and takes nothing away, so this draft treats it as a clarification and asks the owner to endorse it. Implementation may proceed on this reading as an unbound fixture candidate after the cross-family review. If the owner declines R-1, the candidate is not bound.

**Reopen** if a legacy route is found that writes scratch without S, if the seal can be undone within a boot, or if `upms-alloc` gains a user that does not need the seal.
