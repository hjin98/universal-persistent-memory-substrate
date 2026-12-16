# UPMS Slice 1a-core migration and serving contract, proposal 0.18: Gate B allocations

16 December 2026 · Claude (Anthropic, AI, Opus 5.5) · D4 amendment proposal · SSDP 7.2.1 · **Proposed, pending cross-family review and owner ratification.** Nothing here qualifies a profile, admits a deployment or accepts an increment.

## Purpose, bindings and change map

Proposal 0.15 requires allocation identities, encrypted scratch with disposable keys, an exclusive capacity envelope or reservation, positive enrollment and restart reconciliation (M2, M3.1, M3.5) without defining the mechanisms. 0.16 and 0.17 proposed them; GPT-6.2 Sol's cross-family reviews gave NO-PASS twice. The recurring defect was scratch-key retirement: persistent scratch keys need a privileged erase whose completion and interruption are hard to prove. **0.18 removes that mechanism.** Scratch allocations use ephemeral keys that are never written to disk; closing the mapping destroys the key. 0.18 replaces 0.17 entirely and changes no D1, D2 or D3 meaning; §B4.4 asks the owner for one D3 interpretation instead of assuming it.

| Input | Binding |
|---|---|
| Proposal 0.15 | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` · `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| 0.15 review disposition (F15-01, F15-02) | `UPMS_Migration_Contract_0_15_Review_Disposition.md` · `32b225c28720cc44780e9df11d153fca9889db0b50ae33b5573ff355f233939e` |
| Ratified D3 supplement 0.3 | `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` · `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| Owner ratification, N3-01/N3-02 | `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` · `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| Superseded 0.17 and its review | 0.17 · `63cb6d999e192c3fc5224200e31cab83b072d65344c35085300005163780c788`; `UPMS_Migration_Contract_0_17_Gate_B_Sol_Review_2026-12-16.md` |
| Superseded 0.16 and its review | 0.16 · `b695b207eba149e0ec3d941f19f91f8f56cb2bec30ffc0711e9b2c24c7ecb112`; `UPMS_Migration_Contract_0_16_Gate_B_Sol_Review_2026-12-16.md` |
| Accepted host check | D4 0.77 §16.1 (informational; its parsing rules reused, not this gate) |
| Owner provisioning tool (not authority) | `.dev/ops/upms-luks.sh` revision 3, digest bound in the Gate B evidence and the qualified topology |

| 0.17 finding | 0.18 answer |
|---|---|
| SC1 trust boundary too broad | §B0: only deliberate privileged fabrication, hostile same-UID interference and D3's joint restoration are excluded; operator error, interrupted privileged operations and accidental loss stay in the fault model. |
| SC2 recovery key could persist in scratch | §B3.1: a separate no-persistence rule for the owner recovery key, encrypted destinations included. |
| High G4 retirement proof and interruption | §B4: ephemeral scratch keys; retirement is closing a mapping, requested by the supervisor per exact generation; rerun never touches a successor; path removal stays the supervisor's verified duty. |
| High G1 nonce recovery | §B1.4: the nonce value is recorded in the prepared plan; partial and unsynced files have defined recovery. |
| High G2 bind mounts, key statement | §B2.2 binds the exact mountinfo row (mount ID, root `/`); the instance key is single; scratch keys are never stored. |
| High G3 transient policy, unbound sinks | §B3.3 owner-held policy for the whole secret-bearing interval; §B3.2 binds key and payload stores and the capture reader's outputs. |
| High G5 object counts | §B5: independent bounds for bytes and object count, failure amplification, ledger reserve, discriminating witnesses. |
| High G6 prefixes and successors | §B6.3 table of legal durable prefixes; §B6.4 successor adoption; §B6.6 discovery when only the ledger survives. |
| Medium identity versions | §B1.6: allocation-identity schema separate from record and image versions. |
| Medium restart realization | §B7: readiness marker per boot over the reconciled set; actual mapper, slave and mount checks; device-change witness must record the change. |
| Low scope and bindings | First profile admits only a LUKS2 instance (§B0.4); remanence points to D3's "Retire and account" row. |

## B0. Scope, trust and fault model of the first Gate B profile

1. **Excluded, not detected:** deliberate fabrication by root (presenting a byte-copy or a block snapshot of a container as current, or writing a false manifest); hostile interference by a process of the supervisor's UID; and joint restoration of ledger, custody authority and allocations outside the supported operator procedure, which D3 0.3 already places outside the coordinator.
2. **In the fault model, and detected or held:** operator error (wrong command, wrong order, a restored container or file without its peers), interrupted privileged operations (the provisioning tool killed or the host restarted at any step), accidental record loss, crashes and sync failures of the supervisor. Each leads to refusal, a held fence or a defined continuation, never to release on stale facts.
3. Root and the owner are trusted as provisioning authority; processes of the supervisor's UID are trusted not to act against custody. A deployment that needs hostile same-UID processes in scope needs an isolation boundary beyond mode 0700 and a new profile.
4. The first profile admits only a LUKS2-protected instance. A plaintext instance under N3-01 is not qualified by it.

## B1. Allocation identity

1. **Roles.** `live` (the instance root), `stage` (the corrected stage), `custody` (the custody parent outside both exchanged directories), and `scratch:verify`, `scratch:decompress`, `scratch:diag`. Live, stage and custody share the `instance` filesystem; each scratch role has its own.
2. **Durable identity** of a directory allocation: filesystem UUID, protection identity (§B2), directory inode number and registration nonce. Device numbers and mount IDs are observations of the current mount, used only within one session on descriptors held open.
3. **Slots.** For each exchange phase the authority records which role is authorized at which path slot. An authorized exchange is recorded before it happens (0.15 M4/M7). Any other placement is custody uncertainty.
4. **Nonce protocol.** The nonce (32 random bytes, not secret) is generated and recorded by value in the prepared plan, which is synced with the `prepared` pair (F15-01) before reader launch or destination registration. The file is then written to a temporary name, synced, renamed into place and the directory synced. On restart, under both locks: plan without file, or a temporary or partial file → remove the temporary and redo the publication from the recorded value; a published file whose bytes equal the plan → settled; a published file that differs, or a file with no plan → uncertainty. Witnesses: absent, temporary, partial, fully written but unsynced, mismatched.
5. **Backing object.** For each allocation the identity also binds the owner manifest's name, generation and filesystem UUID, and for `instance` its LUKS UUID and backing path.
6. **Identity schema.** Allocation identity has its own schema identifier (`aid-1`), independent of journal, authority and image record versions. Every consumer — `cluster_identity`, the authority's custody-parent identity, per-attempt enrollment, the verifier's exact-record comparison and `checked_intent` — compares `aid-1` durable fields and treats device numbers as current-session observations. Signed historical device observations remain as data. Existing staged records (fixtures only; no enrolled attempt exists) stay held; legacy entry points keep the existing refusal. The PostgreSQL system identifier remains part of `live` and `stage` identity.
7. **Witnesses.** Rename within and across filesystems; a directory renamed into a slot; a file-level copy to another filesystem; a new scratch generation; the nonce cases above; a remount whose device number is recorded to have changed, through every consumer (§B7); one real restart.

## B2. Protection identity

1. Protection classes: `luks2` for `instance`, `plain-ephemeral` for scratch. Plaintext is not admitted in this profile.
2. **Runtime chain, unprivileged**, from a descriptor on the allocation root: `st_dev` → `/sys/dev/block/M:m`; `dm/name` = `upms-<name>`; `dm/uuid` begins `CRYPT-LUKS2-` with the manifest's LUKS UUID (instance) or `CRYPT-PLAIN-` (scratch); exactly one slave, a loop device whose `loop/backing_file` equals the manifest's backing path; the descriptor's exact `/proc/self/mountinfo` row (matched by mount ID from `statx` or `/proc/self/fdinfo`) with root `/`, that device as source, the expected mount point and no mount below it; and the filesystem UUID read from the device by a qualified unprivileged route (udev properties or `/dev/disk/by-uuid`, whichever the qualification shows is current for that device) equal to the manifest's. An unreadable, stale or ambiguous step is `UNKNOWN` and refuses (D4 0.77 §16.1 rules).
3. **Owner manifest.** A root-owned, world-readable manifest lists the current generation of each allocation and every retired scratch generation with its reason. The supervisor reads it and never writes it.
4. **Keys.** `instance` has one random key file readable only by root. Scratch keys come from the kernel's random source at open and are never written to disk, so no scratch key is shared, stored or backed up; the manifest's `plain-ephemeral` type and the `CRYPT-PLAIN-` mapping evidence this, together with the tool revision bound in the evidence.
5. Live, stage and custody share the instance protection identity (D3 0.3 rule 3); scratch roles each have their own mapping.

## B3. Encrypted scratch, plaintext sinks and the recovery key

1. **Owner recovery key.** Held only in the memory of the qualified process for the session, never written anywhere — no scratch, stage, custody, journal, ledger, log, diagnostic output or child process input other than the bound unwrap call — and scrubbed at session end (D3 0.3 rule 3; 0.15 M2). Gate B witnesses it at the actual input and use boundary.
2. **Decrypted image content** may exist only in the scratch allocation of its class, the corrected stage, or qualified process memory (§B3.3). Bound sinks:
   - capture reader outputs: the sealed image and its working copy under `custody`; any staging of uncompressed content in `scratch:decompress`;
   - verification: the whole verification cluster (data directory, `pg_wal`, temporary files and spill, no `temp_tablespaces`), its key store and payload store, all inside `scratch:verify`; logging to stderr captured by the supervisor; no tablespaces;
   - children: data through pipes; stdout and stderr captured; `TMPDIR` and working directory inside the class's scratch; inherited descriptors closed except the pipes; the supervisor refuses if `tempfile.gettempdir()` resolves elsewhere;
   - diagnostic copies and failure output: `scratch:diag` or memory, never the journal, home directory or `/tmp`.
3. **Host memory policy, held by the owner** for the whole secret-bearing interval, from unlock through child reaping and session cleanup: no active swap (owner decision of 16 December 2026), no crash kernel loaded, `kernel.core_pattern` not a pipe (decision OD-2), and no change to these during the interval. The supervisor samples it before unlock, after each child exits and at cleanup, and sets `RLIMIT_CORE` to 0 before spawning, inherited by every child. A sampled violation ends the session and refuses; because sampling cannot prove continuity, continuity rests on the owner's operating statement for the Gate B host, recorded in the evidence.
4. **Witnesses.** Forced sort spill lands only in `scratch:verify`; key and payload stores only there; a failing `pg_restore` leaves output only in scratch or memory; each sampled policy violation refuses before unlock; a violation mid-session ends it; the recovery key is absent from every file written during a full capture and verification run.

## B4. Scratch retirement with ephemeral keys

1. A scratch generation (filesystem UUID) is bound to one attempt in the authority when registered.
2. **Supervisor's part (D3 0.3 "Retire and account").** After durable active-instance selection or verified no-write abandonment, the supervisor removes every known path in the bound generation, syncs the parent directories and records the verified removal. It then writes a retirement request naming the exact generation (`retire-requests/<name>.<fs-uuid>`).
3. **Owner's part.** The owner's tool retires only the requested generation, and only while it is current: it closes the mapping, which destroys the only copy of the key, records the retirement in the manifest and opens a fresh generation. A rerun for a generation already retired leaves the successor untouched; a request for an unknown generation is refused. An interruption leaves either the old mapping open (rerun retires it) or no mapping (the next open records the retirement and creates a fresh generation).
4. **Restart during an attempt.** A host restart closes every scratch mapping, so each bound generation becomes unreadable without verified path removal. Under D3 0.3 this is uncertain cleanup: the inventory is kept and the release gate stays closed pending operator custody resolution. **OD-1 (owner decision):** whether the manifest's root-written record that the generation's mapping is absent and its key was never persisted is that operator resolution, or a separate explicit owner act is required each time.
5. **Release.** The attempt cannot seal its terminal phase, release the fence or start a new attempt until every bound scratch generation is either retired after verified path removal (§B4.2–3) or resolved under §B4.4. Remanence of ciphertext on the backing device stays disclosed under D3 0.3's "Retire and account" row; no per-unit erasure is claimed.
6. **Witnesses.** Retirement after verified removal; a rerun after each step; a kill of the tool after close and after manifest publication; a request for a successor or unknown generation; a restart with a bound generation, held until resolution.

## B5. Capacity

1. Only exclusive allocations (D3 0.3 rule 6; 0.15 M2). Shared filesystems are excluded.
2. **Envelope per allocation:** preallocated backing (owner statement, recorded in the manifest), filesystem size, ext4 overhead, zero reserved blocks; available blocks and available inodes from `statvfs`. The ledger filesystem keeps a reserve for every remaining ledger record of the attempt.
3. **Bounds.** The profile states independent admission bounds on instance bytes and instance object count (payload files, relations), and a measured failure-state amplification (forensic guard, retained original). The worst-case co-resident footprint on `instance` — live, stage, image and working copy, forensic guard, retained original, ordinary archive if resident, custody records, each counted once — and each scratch class's peak are measured on the fixtures for both blocks and inodes and scaled by those bounds.
4. **Rechecks.** Before each allocation and each write phase, compare remaining worst-case demand (blocks and inodes) with availability; refuse without deleting anything unrelated. An admitted bound that a real writer then exceeds is a qualification failure, recorded distinctly from an injected write failure.
5. **Witnesses.** Byte exhaustion and inode exhaustion at the real writers (verification `pg_restore`, stage build, image seal), each refusing with the fence and unrelated copies preserved; an instance exceeding the object-count bound refused at admission; an injected `ENOSPC` reported as a write fault, not a bound failure.

## B6. Enrollment ledger, prefixes and rollback

1. **Location and discovery.** A per-instance, append-only, hash-chained ledger in a supervisor state directory on a different filesystem from `instance`, at a path derived from the instance's stable identity. Ordinary startup and every upgrade entry point look there for the instance before anything else.
2. **Records.** Each carries instance, enrollment and attempt identity, phase, selection, `aid-1` identities of every role, bound scratch generations and copy facts, the previous record's digest, and is written with the M3.1 discipline. The instance configuration is not used (its parser rejects unknown settings; a configuration revision would conflict with N3-02).
3. **Write order per transition:** ledger, then authority, then journal. Legal durable states on restart (L, A, J = last durable record index of ledger, authority, journal; T = terminal):

| State | Meaning | Continuation |
|---|---|---|
| L = A = J | settled | proceed per phase |
| L = A + 1, A = J | crash before authority | `prepared`, retirement and abandonment records: recheck preconditions, then complete or append a rescinding record; any other record: append rescinding record, stay fenced at A |
| L = A = J + 1 | authority ahead of journal | 0.15 M3.5: fence closed until exact reconciliation rewrites the journal projection |
| L = A = T, journal and stage marker absent | released per 0.15's release sequence | ordinary service |
| anything else (J ahead, L ahead by more than one, chain break, digest mismatch) | rollback or loss | uncertainty: fence closed, nothing deleted |

4. **Successors.** A scratch retirement or restart resolution (§B4) is itself a ledger record naming the retired generation and its successor; after it, the successor is expected and the retired generation is not.
5. **Replay.** A stale record with the same attempt and an earlier phase, selection or generation never authorizes selection or release; the ledger head binds the latest.
6. **Partial survival.** Only the ledger survives (authority lost or rolled back) → uncertainty, ordinary entry refuses. Only the authority survives → uncertainty. Both lost by accident → first enrollment's residue check (registered allocations, nonce files, stage, image) finds what remains and refuses; with no residue at all there is nothing left to protect.
7. **Enrollment and de-enrollment.** Enrolling writes the first record after verified settled absence and current, unbound scratch generations. De-enrollment is a terminal record after verified terminal disposition.
8. **Witnesses.** Every row of the table, both F15-01 placements, same-attempt replay, a restored `instance` container with the ledger ahead, each single lost record, successor adoption.

## B7. Restart and mounts

1. The owner's boot unit opens the instance and fresh scratch generations, verifying the actual mapper, its slave and the mount (root `/`), and publishes a readiness marker in `/run` listing the boot identifier and every current generation only after the whole set is reconciled.
2. The supervisor refuses before any write or cleanup without a readiness marker for the current boot whose generations match the manifest and the §B2.2 chain, and when any allocation is missing, late, wrongly mounted or partial. Ordinary startup refuses while mounts or custody are unsettled.
3. **Witnesses.** The owner closes and reopens the set so that device numbers change, and the evidence records the before and after numbers (an unchanged number does not satisfy the witness); one unmounted scratch allocation refuses; one real host restart with a fenced attempt, reconciled afterwards with its scratch generations resolved under §B4.4. Process kills and injected file and directory sync failures cover the persistence paths between these.

## B8. Relation to 0.15's Gate B row

These witnesses supplement 0.15's Gate B row: real signer and owner kit, copy owners, key non-persistence and rotation refusal under the fence, wrong recipient on restart, corrupt and second-image refusals, partial-stage custody and sync faults all remain. Exchange and publication stay in Gate C.

## Owner decisions

- **Recorded 16 December 2026:** swap disabled on the Gate B host.
- **OD-1:** does the manifest's record of a scratch generation lost at restart (mapping absent, key never persisted) count as the operator custody resolution under D3 0.3, or must the owner resolve each case explicitly (§B4.4)?
- **OD-2:** disable the apport crash handler on the Gate B host while Gate B runs (§B3.3).
- **OD-3:** after review, ratify 0.18, including §B0, as the basis for Gate B implementation.
