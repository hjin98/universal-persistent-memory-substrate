# UPMS Slice 1a-core migration and serving contract, proposal 0.17: Gate B allocations

16 December 2026 · Claude (Anthropic, AI, Opus 5.5) · D4 amendment proposal · SSDP 7.2.1 · **Proposed, pending cross-family review and owner ratification.** Nothing here qualifies a profile, admits a deployment or accepts an increment.

## Purpose, bindings and change map

Proposal 0.15 requires allocation identities, encrypted scratch, an enforced reservation or exclusive envelope, positive enrollment and restart reconciliation (M2, M3.1, M3.5), but leaves the mechanisms undefined. 0.16 proposed them; GPT-6.2 Sol's cross-family review gave NO-PASS with a possible SERIOUS CHALLENGE on scratch-key retirement and Highs on every clause. 0.17 replaces 0.16 entirely. It changes no D1, D2 or D3 meaning: §B4 keeps D3 0.3's retirement-before-release boundary, and the scope statement in §B0 restates D3's trusted-host boundary for this profile.

| Input | Binding |
|---|---|
| Proposal 0.15 | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` · `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| 0.15 review disposition (F15-01, F15-02) | `UPMS_Migration_Contract_0_15_Review_Disposition.md` |
| Ratified D3 supplement 0.3 | `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` · `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| Owner ratification, N3-01/N3-02 | `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` · `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| Superseded proposal and its review | 0.16 · `b695b207eba149e0ec3d941f19f91f8f56cb2bec30ffc0711e9b2c24c7ecb112`; `UPMS_Migration_Contract_0_16_Gate_B_Sol_Review_2026-12-16.md` |
| Accepted host check | D4 0.77 §16.1 (informational; reused for parsing rules, not as this gate) |
| Owner provisioning (not authority) | `.dev/ops/upms-luks.sh` revision 2 (digest bound in the Gate B evidence, not here, because owner revisions may follow) |

| 0.16 finding | 0.17 answer |
|---|---|
| SC/High G4 retirement | §B4: the attempt stays fenced, unsealed and unreleased until each scratch generation's retirement is observed; decision renamed OD-1 (0.16's "N3-03" collided with the D3 disposition's N3-03). |
| High G1 copies, renames, slots | §B0 trust boundary; §B1 role and slot per phase, nonce protocol, backing-object binding, mount observations only. |
| High G2 mapper correlation, shared keys | §B2 full device chain, mount-namespace checks, owner provisioning manifest, distinct-key statement, trust declaration. |
| High G3 plaintext sinks | §B3 enumerated sinks, host memory policy held through cleanup, child dump protection, forced-spill witnesses. |
| High G5 capacity | §B5 blocks and inodes, overhead, co-residency schedule, rechecks, exhaustion witnesses. |
| High G6 enrollment and rollback | §B6 hash-chained enrollment ledger in a separate rollback domain; full reconciliation set; ordering. |
| Medium identity consumers | §B1.6 versioned binding for every consumer. |
| Medium restart ordering | §B7 mount refusals, changed-device witness, unsettled startup. |
| Low bindings and scope | Table above; §B8 supplements, not replaces, 0.15's Gate B row. |

## B0. Scope and trust boundary of the first Gate B profile

1. One supervised Linux host. The host's root account and the owner who holds it are trusted; whatever root does (presenting a byte-copy of a container, restoring a block snapshot, editing the manifest) is outside what the supervisor can detect and is excluded by the D3 0.3 trusted-host boundary, not claimed.
2. Every process of the supervisor's UID is trusted not to act against custody. Hostile same-UID processes are out of scope for this profile; a deployment that needs them in scope requires an isolation boundary beyond mode 0700 and advisory locks, and a new profile.
3. Within that boundary the supervisor must detect: substitution, rename and copy of allocations by its own UID's file operations; any mismatch with the owner's provisioning manifest; missing, wrong, late or partial mounts; interrupted retirement; and partial rollback of its own records (§B6).

## B1. Allocation identity

1. **Roles.** Every allocation has one role: `live` (the instance root), `stage` (the corrected stage), `custody` (the custody parent outside both exchanged directories), and `scratch:verify`, `scratch:decompress`, `scratch:diag`. Live, stage and custody share the `instance` filesystem; each scratch role has its own filesystem.
2. **Durable identity** of a directory allocation is the tuple: filesystem UUID, protection identity (§B2), the directory's inode number, and a registration nonce (32 random bytes in a reserved file at the directory root). Device and mount numbers are observations of the current mount, valid only for `samestat` checks on descriptors held open in the current session, never across a remount.
3. **Slots.** The authority records, for each exchange phase, which role is authorized at which path slot. An authorized exchange moves `live` and `stage` between slots and is recorded before it happens (0.15 M4/M7); any other placement — a renamed enrolled directory, a directory renamed into a slot, an extra nonce file — is custody uncertainty.
4. **Nonce protocol.** The authority first records the planned nonce digest for the role under both locks (synced, as part of `prepared` per F15-01, before reader launch or destination registration). The nonce file is then created with exclusive create, written, synced, and its directory synced. On restart: planned digest with no file → complete the write (still `prepared`); file with no planned digest → unexplained residue, refuse; digest mismatch → uncertainty.
5. **Backing object.** For each `luks2` allocation the identity also binds the owner manifest's container name, generation, LUKS UUID and backing-file path (§B2.3). A container at the expected path with the expected identity but made by root is excluded by §B0.1.
6. **Every identity consumer moves to one versioned binding (v2).** `cluster_identity`, the outside authority's custody-parent identity, per-attempt enrollment, the verifier's exact-record comparison and `checked_intent` all compare v2 tuples. Historical signed device observations stay in old records as data. A v1 record keeps the existing legacy refusal. The PostgreSQL system identifier remains part of `live` and `stage` identity.
7. **Witnesses.** Rename within and across filesystems; a directory renamed into a slot; a file-level copy to another filesystem; a reformatted container (new generation, new UUIDs); an interrupted nonce write on both sides; a correct allocation after a remount with a changed device number (§B7) and after one real restart.

## B2. Protection identity

1. Each allocation records a protection class, `luks2` or `plaintext`. N3-01 governs plaintext: only where the admitted original is plaintext, never for scratch.
2. **Runtime chain, unprivileged.** From a descriptor on the allocation root: `st_dev` → `/sys/dev/block/M:m`; require `dm/uuid` = `CRYPT-LUKS2-<uuid without dashes>-upms-<name>` and `dm/name` = `upms-<name>`; require exactly one slave, a loop device whose `loop/backing_file` equals the manifest's backing path; require `/proc/self/mountinfo` to show the allocation root's mount with that device as source, no submount below it, and the filesystem UUID (from the mount's device via `/dev/disk/by-uuid`) equal to the recorded one. Any unreadable or ambiguous step is `UNKNOWN` and refuses, following D4 0.77 §16.1's "nothing assumed" rules.
3. **Owner provisioning manifest.** The owner's provisioning tool writes a root-owned, world-readable manifest listing, per container: name, generation, LUKS UUID, backing path, size, creation time, and the retirement record of each earlier generation. The supervisor binds to it but can never write it.
4. **Key separation is an owner statement, checked by the owner's tool.** Each container generation gets an independent random unlock key and a fresh LUKS volume key (`luksFormat`); the tool's status command reports whether all current unlock keys are distinct, without printing them. The supervisor cannot observe keys and does not claim to; it requires distinct LUKS UUIDs across roles, and the manifest's distinct-key statement. A distinct-UUID shared-key case is therefore a provisioning witness, not a runtime one.
5. Live, stage and custody share the `instance` protection identity (D3 0.3 rule 3); scratch roles each differ from it and from one another.

## B3. Encrypted scratch and plaintext sinks

1. **Rule.** Decrypted image content and the owner recovery key may exist only in: the scratch allocation of their class, the corrected stage, or the memory of a qualified process under the host memory policy (§B3.3). Every other persistent sink is forbidden.
2. **Bound sinks.**
   - Verification PostgreSQL: the whole cluster — data directory, `pg_wal`, temporary files and spill (no `temp_tablespaces`), statistics — inside `scratch:verify`; logging to stderr captured by the supervisor, `logging_collector` off; no tablespaces.
   - `pg_dump`/`pg_restore` and other children: data only through pipes; stdout and stderr captured by the supervisor; `TMPDIR`, `PGTEMP`-style variables and the working directory set inside the class's scratch allocation; the supervisor refuses if `tempfile.gettempdir()` resolves elsewhere.
   - Decompression spill in `scratch:decompress`; diagnostic copies in `scratch:diag`; error and failure output kept in memory or written to `scratch:diag`, never to the journal, home directory or `/tmp`.
   - Inherited descriptors are closed on spawn except the pipes.
3. **Host memory policy**, checked before unlock, after each child exits and at session cleanup; any change ends the session, scrubs it and refuses:
   - `/proc/swaps` lists no active swap (owner decision of 16 December 2026: swap disabled), which also rules out hibernation to swap;
   - `/sys/kernel/kexec_crash_loaded` is `0`;
   - `kernel.core_pattern` is not a pipe, and the supervisor sets `RLIMIT_CORE` to 0 before spawning, which every child inherits across `exec`; a pipe handler (Ubuntu's apport today) refuses, because a pipe handler decides for itself what to write (apport can write crash reports to `/var/crash` on the root filesystem), so `RLIMIT_CORE = 0` alone does not bound it.
   With no swap, no hibernation and no dumps, page-cache pages of bound sinks reach only their own encrypted filesystems.
4. **Witnesses.** Forced sort spill during the verification load (small `work_mem`) lands only in `scratch:verify`; a failing `pg_restore` leaves no output outside scratch and memory; each host-policy violation (active swap, pipe core handler, loaded crash kernel) refuses before unlock; a policy change mid-session ends it.

## B4. Scratch-key retirement (answers the SERIOUS CHALLENGE)

1. A scratch generation is bound to one attempt in the authority at registration.
2. **The attempt cannot seal its terminal phase, release the fence or start a new attempt** until, for every scratch role, the supervisor observes in the owner manifest that the bound generation is retired and a later generation is current, with a different LUKS UUID, and the §B2.2 chain resolves to the new generation. Until then the attempt stays fenced with the scratch generation listed as unretired custody. This keeps D3 0.3's retire-before-release order; the service stays down until retirement, within the ratified supervised downtime.
3. **What retirement means.** Close the mapping (so no kernel copy of the old volume key remains), destroy every keyslot of the old header (`luksErase`), delete the only unlock credential, record the retirement in the manifest, then reformat with a fresh key. The owner's tool creates no header backups; the manifest states that no copies of the container exist. Remanence on the device stays disclosed under rule 5. Root-made copies are excluded by §B0.1.
4. **Interruption.** If retirement is interrupted, the old generation can be neither opened nor counted as retired; the boot unlock fails for that container and the supervisor sees a missing mount (§B7) and keeps the fence. The owner's tool is idempotent: rerunning retirement completes it.
5. **OD-1 (owner decision).** The owner runs the retirement after each attempt (no privileged component in the trusted boundary), or a root-owned helper does it on the supervisor's request (automatic, but a new privileged component with its own qualification). This proposal assumes the first.

## B5. Capacity

1. The first profile admits only exclusive allocations (D3 0.3 rule 6 and 0.15 M2 allow a qualified exclusive envelope). Shared filesystems are excluded.
2. **Envelope.** Per allocation: preallocated backing (owner statement: `fallocate`, recorded in the manifest), filesystem size, ext4 overhead and zero reserved blocks, measured as available blocks and available inodes from `statvfs`.
3. **Co-residency schedule.** For the `instance` filesystem, the worst-case simultaneous footprint over the attempt: live original, stage, image and its working copy in custody, forensic guard if a committed failure state arises, retained original, and the ordinary archive if resident — each actual footprint counted once — plus the §16 reserve. For each scratch filesystem, its class's peak. Measured on the fixtures, scaled by the profile's declared instance-size bound, for blocks and for inodes.
4. **Rechecks.** Before each allocation and each write phase, compare the remaining worst-case demand (not the current write alone) with the observed availability. Refuse without deleting anything unrelated.
5. **Witnesses.** Block exhaustion and inode exhaustion at the real writers (`pg_restore` into the verification cluster; stage build; image seal), each refusing with the fence and every unrelated copy preserved.

## B6. Enrollment ledger and rollback

1. **Location.** A per-instance enrollment ledger in a supervisor state directory on a different filesystem from the `instance` allocation and outside both exchanged directories (the host's root filesystem in the first profile). It is a separate rollback domain: restoring the `instance` container or the custody namespace does not restore it, and the reverse. The instance configuration is not used (its parser rejects unknown settings, and a configuration revision would conflict with N3-02's cut-preserving custody registration).
2. **Records.** Append-only, numbered, each hash-chained to the previous one and written with the M3.1 discipline. A record carries instance identity, enrollment identity, attempt identity, phase, active-allocation selection, the v2 identities of every role, scratch generations and copy/key facts.
3. **Order.** For every phase transition: ledger record, then authority, then journal (0.15's authority-before-journal order is kept). On restart, the only tolerated lag is the ledger ahead of the authority by exactly one record, resolved by the transition's own 0.15 rule (for `prepared`, complete or abandon without writes; from `migration_started` on, the existing uncertainty rules). Every other disagreement among ledger, authority, journal, stage marker, active allocation, scratch generations and copy facts is uncertainty: the fence stays closed.
4. **Replay.** A stale record with the same attempt but an earlier phase, selection or generation never authorizes selection or release, because the ledger head binds the latest phase.
5. **Enrollment and de-enrollment.** Enrolling writes the first record after verified settled absence of authority and residue in every registered allocation and with every scratch generation current and unbound. De-enrollment is a terminal record after verified terminal disposition.
6. **Not detected, by design.** Joint restoration of ledger, authority and allocations (whole host, or root restoring all three) is excluded by D3 0.3 and §B0.1. Deletion of ledger and authority together by the supervisor's UID is excluded by §B0.2.
7. **Witnesses.** Missing ledger with authority; missing authority with ledger; same-attempt replay of an earlier authority record; rolled-back ledger; mismatched scratch generation; both interruption placements of F15-01's synced `prepared` pair.

## B7. Restart and mounts

1. Host-managed unlock is the owner's boot unit; it opens a container only after verifying that any existing mapping and mount are the expected ones, and fails otherwise.
2. The supervisor refuses before any write or cleanup when an allocation is missing, late, mounted from the wrong device, partially available, or when its mount path resolves to the parent filesystem (an unmounted mount point). An ordinary startup while mounts or custody are unsettled refuses.
3. **Witnesses.** The owner closes the containers and reopens them in reverse order, so device numbers change, with a fenced attempt in place: the supervisor reconciles and continues. The owner unmounts one scratch container: the supervisor refuses. Then one real host restart with a fenced attempt, reconciled afterwards. Process kills and injected file and directory sync failures cover the persistence paths between these.

## B8. Relation to 0.15's Gate B row

The witnesses above supplement 0.15's Gate B row; they do not replace it. That row still requires the real signer and owner kit, copy owners, key non-persistence, key-rotation refusal under the fence, wrong recipient on restart, corrupt and second-image refusals, partial-stage custody and sync faults. Exchange and publication obligations stay in Gate C.

## Owner decisions

- **Recorded 16 December 2026:** swap disabled on the Gate B host (§B3.3).
- **OD-1:** scratch-key retirement by the owner after each attempt (assumed here) or by a privileged helper (§B4.5).
- **OD-2:** core dumps through a pipe handler refuse admission (§B3.3). On this host that means disabling apport while Gate B runs, a host setting change for the owner.
- **OD-3:** after review, ratify 0.17, including the §B0 trust boundary, as the basis for Gate B implementation.
