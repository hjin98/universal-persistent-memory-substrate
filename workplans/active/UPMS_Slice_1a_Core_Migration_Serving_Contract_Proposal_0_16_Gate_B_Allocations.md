# UPMS Slice 1a-core migration and serving contract, proposal 0.16: Gate B allocations

16 December 2026 · Claude (Anthropic, AI, Opus 5.5) · D4 amendment proposal · SSDP 7.2.1 · **Proposed, pending cross-family review and owner ratification.** Nothing here qualifies a profile, admits a deployment or accepts an increment.

## Purpose and bindings

Proposal 0.15 (scoped independent PASS; staged-implementation basis) requires allocation identities, encrypted scratch, an enforced reservation and positive enrollment (M2, M3.1), but leaves four points undefined that block Gate B on a real host. This amendment defines them. It changes no D1, D2 or D3 meaning; one reading of ratified D3 0.3 rule 3 is offered to the owner as a proposed interpretation (§G4), not adopted.

| Input | Binding |
|---|---|
| Proposal 0.15 | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` (M2, M3.1, M3.5; D4 work rows 1–2) |
| Ratified D3 supplement 0.3 and N3-01/N3-02 | `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md`, `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` (rules 3, 5, 6; lifecycle) |
| Research note (not authority) | `.dev/wip/i16c/gateb-research-2026-12-16.md` |
| Host provisioning (owner-run, not authority) | `.dev/ops/upms-luks.sh`: four LUKS2 container files, fixed size, separate random keys, host-managed unlock at boot |

All clauses below apply to positively enrolled image-profile instances only. Every other instance keeps the 0.15 refusal before the first migration write.

## G1. Allocation identity that survives a restart

0.15 M3.1 registers "allocation identities"; the staged code binds raw `st_dev`/`st_ino`. Device numbers of loop and device-mapper devices are assigned at attach time, so a correct allocation could be refused after a real restart, and a substituted one could in principle receive the old number.

1. An **allocation** is a directory root on an exclusive filesystem (§G5). Its durable identity is the tuple: filesystem UUID; protection identity (§G2); the root directory's inode number; and a registration nonce — 32 random bytes written once, under both locks and with the M3.1 write discipline, to a reserved file in the allocation root, its digest recorded in the attempt authority.
2. `st_dev` is an **observation within one boot**, never a durable identity. Within a boot, `samestat` checks on open descriptors continue to guard against path substitution exactly as now.
3. On every open and after restart, the custodian recomputes the tuple and requires equality with the authority. A mismatch in any field, a missing or extra nonce file, or an unreadable field is custody uncertainty: the fence stays closed and nothing is deleted.
4. Consequences tested at Gate B: substitution by rename within or across filesystems, a byte-copy of the allocation (same nonce, different filesystem UUID or inode), a reformatted container (new UUIDs), and a correct allocation after real restart with a different `st_dev`.

## G2. Protection identity and its evidence

1. Each allocation has a recorded protection class: `luks2` or `plaintext`. N3-01 governs when `plaintext` is admissible (only where the admitted original is plaintext, never for scratch).
2. For `luks2`, the runtime check maps the allocation's device (`st_dev` → `/sys/dev/block/M:m`) to a device-mapper node whose `dm/uuid` begins `CRYPT-LUKS2-`, reads the LUKS UUID from it, and requires it to equal the recorded one. This needs no root privilege.
3. Cipher and key-slot facts need root. The profile binds an owner-captured header summary (`upms-luks status`: LUKS version, UUID, label, cipher, PBKDF) by digest; the runtime check binds to it through the LUKS UUID. An agent never reads keys or key files.
4. The corrected stage and the live instance share the `instance` allocation's filesystem and protection identity (D3 0.3 rule 3: same at-rest and restart behaviour). Each scratch class (`verify`, `decompress`, `diag`) has a distinct LUKS UUID different from the instance's; equal protection identities between any two classes refuse.

## G3. What counts as encrypted scratch

D3 0.3 rule 3 and 0.15 M2 require verification, decompression and diagnostic scratch on separate encrypted allocations. Process memory is not an allocation, but it reaches disk through swap and core dumps.

1. Any byte of decrypted image content may exist only (a) in an admitted scratch allocation, (b) in the corrected stage, or (c) in the memory of a qualified process whose memory cannot reach persistent storage.
2. (c) holds only when every active swap device in `/proc/swaps` is a dm-crypt mapping or no swap is active, and the qualified processes run with core dumps disabled (`RLIMIT_CORE = 0`, not dumpable). Otherwise admission refuses before unlock. Temporary files, PostgreSQL temporary relations and sort spill of the verification load are directed into the `verify` allocation.
3. **This host today** has an unencrypted swap file (`/swapfile`, 64 GiB). Until the owner encrypts or disables it, the positive encrypted path refuses at this check; refusal and measurement evidence can still be produced.

## G4. Disposable scratch keys — proposed interpretation N3-03 (owner decision)

D3 0.3 rule 3 says scratch uses "separate encrypted scratch and disposable keys". Re-keying a LUKS container needs root, which the supervisor does not hold.

- **Proposed reading N3-03:** a scratch key is *disposable* when it is (a) distinct from every key that can unlock the live or stage allocation, (b) used for no other purpose, and (c) retired at the attempt's terminal disposition by the host operator reformatting the scratch container (`luksFormat` with a fresh key) before the next attempt is admitted. Until (c) is verified, the scratch container is listed as unretired custody and the next attempt refuses. Device remanence stays disclosed as in rule 5.
- **Alternative:** a root-owned helper re-keys scratch containers per attempt under the supervisor's request. More automatic, but adds a privileged component to the trusted boundary.
- The amendment proceeds on N3-03 only if the owner ratifies it.

## G5. Capacity: exclusive allocations instead of reservations on a shared filesystem

1. The first profile admits only **exclusive** allocations: a filesystem that holds nothing but the UPMS instance (or one scratch class), such as a fixed-size LUKS container or a dedicated partition. A shared root filesystem is excluded from the first profile; its free space is not a reservation (0.15 M2).
2. The qualified capacity envelope is the filesystem size from `statvfs` with zero reserved blocks, bound by identity (§G1). The admitted peak for each allocation (image, stage, retained original, forensic guard, ordinary archive where resident; scratch per class) is measured on the test fixtures and the profile scales it by the declared instance size bound; admission refuses unless the peak plus the measured headroom fits.
3. Because the allocation is exclusive and owned by the supervisor's UID with mode 0700, a `statvfs` observation under the fence is a valid recheck before each write. A foreign file found in an exclusive allocation is custody uncertainty.

## G6. Enrollment expectation and rollback

0.15 M3.1 refuses on "missing expected enrollment", which needs an expectation outside the attempt authority.

1. Enrolling an instance writes an **enrollment entry** in the instance configuration (profile identifier, enrollment identifier, monotonic attempt counter) under both locks, with the M3.1 write discipline. The attempt authority repeats the same three values.
2. Restart reconciliation compares the two. Configuration expects an enrollment and the authority is missing → fence closed. Authority present and configuration not enrolled → uncertainty. Counters differ → partial rollback, uncertainty. A new enrollment requires settled absence in both places and no unexplained residue in any registered allocation.
3. Rolling back the whole host (configuration, authority and allocations together) is not detectable by design; D3 0.3 places it outside the trust boundary. Gate B witnesses cover partial rollback only, and the evidence says so.

## G7. Restart behaviour and the owner's operational part

1. Host-managed unlock is the boot unit installed by the owner's provisioning script. A real host restart is an owner action under separate operational authorization; Gate B needs it once, after the refusal and crash witnesses pass, with the attempt left in a fenced state across the reboot.
2. Between real restarts, agents simulate process loss with killed supervisors and injected fsync failures on the same allocations; they never close, open, reformat or remove a container.

## Gate B evidence this amendment adds

Allocation identity tuple recorded and rechecked; each §G1.4 substitution refused; protection identity check refusing a plaintext or shared-key scratch; swap/core-dump admission check refusing on this host until swap is resolved; measured per-allocation peaks and the fit check; enrollment entry and authority, with missing, reused, partially rolled-back and mismatched cases; one owner-run real restart with the fenced attempt reconciled afterwards.

## Owner decisions requested

1. Swap: encrypt it (dm-crypt swap) or disable it, so the positive encrypted path can pass §G3.
2. Ratify N3-03 (operator-retired scratch keys) or choose the privileged re-keying helper.
3. After review: ratify this amendment as the basis for Gate B implementation.
