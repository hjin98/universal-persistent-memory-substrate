# UPMS Gate B R13 r12 · Scratch use exclusion, disposition r7 · Erratum 1

21 December 2026 · SSDP 7.2.1 · Drafted by Claude (Opus 5.6) under delegated authority for D4 decisions (D-147) · Not yet reviewed

This changes three places of disposition r7 (SHA-256 `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3`): D-0a of §3, row U9 of §4, and what H-1 must prepare. Everything else in r7 stands. The owner's endorsement leaves §§3 to 5 to D4 review as long as the four endorsed points hold.

## 1. The defect

GPT-6.2 Sol raised **SC-R13A1-1** (`UPMS_Gate_B_R13_r12_Implementation_Report_A1_2026-12-21.md`), and it is upheld. X-2a says that no other mount would receive a mount made at the slot. D-0a tells the owner to prove this from its own mount table by following every propagation step, and says that a step in another mount namespace shows as `propagate_from`.

That is not so for a peer. If the mount that contains the slot is shared, a copy of it in another mount namespace is a member of the same group and receives the new mount. The owner's table shows nothing of it. The table is the same with and without that copy, so no way of reading it can tell a pass from a hold.

## 2. The rule

A mount sends new mounts to others only if it is shared. This is a property of the containing mount itself, and the owner's own table shows it.

**D-0a (replaces the text of r7).** Before `mount_intent`, find in the owner's mount table the row of the mount that contains the scratch slot, by the mount ID of the held slot directory. If that row has a `shared` tag, hold `scratch_slot_second_view`. A missing, unreadable or ambiguous row holds the same way. Nothing else of the table is followed.

With a containing mount that is private, or a slave and not shared, no other mount in any namespace receives the scratch mount. So X-2a holds as endorsed. The scratch mount itself is then private too.

**U9 (replaces the row of r7).** X-2a, on C1. Control: the containing mount is private, and `setup` mounts. A second control: it is a slave and not shared. Change only its tag to shared, and separately to slave and shared: `setup` holds before `mount_intent` and before the mount. This holds whether or not the table shows another member of the group. An unreadable table, and a table without the row, hold. Routing evidence only; real propagation belongs with T15.

**H-1 (adds one step).** Before the first owner operation, the administrator makes the mount that contains the scratch slots private, or gives the slots a private mount of their own. On most systems `/` is shared from boot, so a host that has not been prepared holds. The owner tool names this in its message and does not change the mount itself.

## 3. Effect on the endorsed points

| Endorsed text | Effect |
|---|---|
| X-2a, §2 | Unchanged. The new check proves it. The old one could not. |
| R-1 | Unchanged. |
| Which hosts pass | Fewer. r7 let a shared containing mount pass when no visible receiver covered the slot. That case now holds. No case that r7 held now passes. |

Not chosen:
- **Count only the owner's namespace.** X-3 keeps service processes in that namespace, so this could be argued. It would narrow the endorsed X-2a, and a copy of the mount elsewhere can keep the scratch device busy at teardown.
- **Read the mount tables of all processes.** A namespace can exist without a process, and another user's table may be unreadable.

## 4. X-2d and the same boundary

The owner's table also cannot show a mount of the scratch device in another namespace. X-2d does not depend on that before the mount: the owner creates the mapping in the same operation and refuses one that exists already, so nothing had the device to mount. Only an administrator could mount it elsewhere in between, which r7 §5 leaves outside.

After the mount, a mount namespace created later copies all mounts, the scratch mount included. A UPMS service process there is refused by the process check of X-3. Another program there can keep the device busy. This is a limit, added to r7 §5.

## 5. Evidence

By reading only: the challenge, the kernel's documentation of shared subtrees that it cites, and the owner tool (`make_mapping`, `mount_state`). Nothing was run and no real mount was examined.
