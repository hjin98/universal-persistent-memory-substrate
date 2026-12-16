# UPMS Slice 1a-core migration and serving contract, proposal 0.19: Gate B allocations

16 December 2026 · Claude (Anthropic, AI, Opus 5.5) · D4 amendment proposal · SSDP 7.2.1 · **Proposed, pending cross-family review and owner ratification.** Nothing here qualifies a profile, admits a deployment or accepts an increment.

## Purpose, bindings and change map

Proposal 0.15 requires allocation identities, encrypted scratch with disposable keys, an exclusive capacity envelope or reservation, positive enrollment and restart reconciliation (M2, M3.1, M3.5) without defining the mechanisms. 0.16 to 0.18 proposed them; GPT-6.2 Sol's cross-family reviews gave NO-PASS each time. 0.18's ephemeral scratch keys were accepted as resolving the key-erase problem; the remaining blockers were positive enrollment after loss, the retirement handoff, the durable prefix table, the secret-bearing host interval and nonce replay. 0.19 replaces 0.18 and changes no D1, D2 or D3 meaning. Mechanisms the review classed as implementation and qualification obligations (exact shell locking, record formats, the provisioning tool's fault handling) are left to the Gate B implementation and its evidence, under the semantics fixed here.

| Input | Binding |
|---|---|
| Proposal 0.15 | `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md` · `e73755e849c827b628f19f00ba6fed65e803897701620d0c2078d33c2560f417` |
| 0.15 review disposition (F15-01, F15-02) | `UPMS_Migration_Contract_0_15_Review_Disposition.md` · `32b225c28720cc44780e9df11d153fca9889db0b50ae33b5573ff355f233939e` |
| Ratified D3 supplement 0.3 | `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` · `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661` |
| Owner ratification, N3-01/N3-02 | `UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md` · `474e869aa5eb8b6a03a7eb52fd651d3ee458462bf4e07a2f0514322af0f96209` |
| Superseded 0.18 and its review | 0.18 · `acfef70a6ad9fdde4401c20fbecf4ebecc3bb0e18d89a2828064c81a0d3c4eab`; review `UPMS_Migration_Contract_0_18_Gate_B_Sol_Review_2026-12-16.md` · `d55c3592a3d79d379c3688cc30cae5ce108592f698fbdacb4fd715c50b6936fb` |
| Earlier rounds | 0.16, 0.17 and their Sol reviews (README index) |
| Accepted host check | D4 0.77 §16.1 (informational; parsing rules reused, not this gate) |
| Owner provisioning tool (not authority) | `.dev/ops/upms-luks.sh`; the revision realizing 0.19 is bound in the Gate B evidence |

| 0.18 finding | 0.19 answer |
|---|---|
| SC1 restart-lost scratch as automatic resolution | §B4.4: the manifest row evidences key disposition only; each case needs an explicit attempt-specific owner disposition. OD-1 withdrawn. |
| SC2 accidental loss resembling first enrollment | §B6.1: the enrollment expectation lives in the owner manifest (root domain, outside the instance and ledger restore domains); first enrollment needs a positive owner authorization record. |
| High G6 prefixes | §B6.3: per-transition write orders matching the staged code; tables by record set, with rescission, sealed versus released, and scratch succession. |
| High G4 retirement handoff | §B4.2–3: durable request bound to enrollment, attempt, role, generation and the authorizing ledger record; serialized owner operations; completion bound to the request and kept until acknowledged. |
| High G3 host interval | §B3.3: policy held for each secret's full lifetime (scratch keys from creation to retirement; recovery key from acceptance to scrub), hibernation included; process protection before accepting the key; violations taint the affected generation. |
| High G1 nonce replay | §B1.4: replay only while registration is in progress; after settlement a missing nonce is uncertainty; settlement requires the supervisor's own successful syncs. |
| Revision 3 tool defects | Implementation obligations listed in §B7.4 for the next tool revision. |
| Medium G2, G5, identity schema, G7 | Accepted by the review as implementation and qualification obligations; unchanged here except where noted. |

## B0. Scope, trust and fault model of the first Gate B profile

1. **Excluded, not detected:** deliberate fabrication by root (presenting a byte-copy or a block snapshot of a container as current, or writing a false manifest); hostile interference by a process of the supervisor's UID; and joint restoration of ledger, custody authority and allocations outside the supported operator procedure, which D3 0.3 already places outside the coordinator.
2. **In the fault model, and detected or held:** operator error (wrong command, wrong order, a restored container or file without its peers), interrupted privileged operations (the provisioning tool killed or the host restarted at any step), accidental record loss, crashes and sync failures of the supervisor. Each leads to refusal, a held fence or a defined continuation, never to release on stale facts.
3. Root and the owner are trusted as provisioning authority; processes of the supervisor's UID are trusted not to act against custody. A deployment that needs hostile same-UID processes in scope needs an isolation boundary beyond mode 0700 and a new profile.
4. The first profile admits only a LUKS2-protected instance. A plaintext instance under N3-01 is not qualified by it.


## B1. Allocation identity

1. **Roles.** `live` (the instance root), `stage` (the corrected stage), `custody` (the custody parent outside both exchanged directories), and `scratch:verify`, `scratch:decompress`, `scratch:diag`. Live, stage and custody share the `instance` filesystem; each scratch role has its own.
2. **Durable identity** of a directory allocation: filesystem UUID, protection identity (§B2), directory inode number and registration nonce. Device numbers and mount IDs are observations of the current mount, used only within one session on descriptors held open.
3. **Slots.** For each exchange phase the authority records which role is authorized at which path slot. An authorized exchange is recorded before it happens (0.15 M4/M7). Any other placement is custody uncertainty.
4. **Nonce protocol.** The nonce (32 random bytes, not secret) is generated and recorded by value in the prepared plan, together with a per-role registration state `registering`, synced with the `prepared` records (F15-01, §B6.3) before reader launch or destination registration. The file is written to a temporary name, synced, renamed into place and the directory synced; the supervisor then records the role `registered`. On restart, under both locks, with the role still `registering`: revalidate the pinned destination (filesystem UUID, protection identity, inode) first; then a missing file, a temporary or a partial file → remove the temporary and redo the publication from the recorded value; a visible file with equal bytes → the supervisor syncs the file and its directory itself and records `registered` only when both syncs succeed. With the role `registered`, a missing, different or extra nonce file is uncertainty and is never replayed. Witnesses: absent, temporary, partial and visible-but-unsynced files while registering; a deleted nonce after registration; an enrolled directory removed and recreated (inode reuse) with the plan still present.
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
3. **Host memory policy, held by the owner** for the full lifetime of each secret: for a scratch key, from the creation of its generation until its retirement or explicit disposition; for the owner recovery key, from acceptance until scrub. The policy: no active swap and no resume device (owner decision of 16 December 2026), hibernation disabled, no crash kernel loaded, `kernel.core_pattern` not a pipe (OD-2), and no change to these during any such lifetime. The supervisor makes itself non-dumpable and sets `RLIMIT_CORE` to 0 before accepting the recovery key and before spawning, inherited by every child. It samples the policy before unlock, after each child exits, at cleanup and at each retirement. A sampled violation ends any session, refuses, and marks every generation alive at the time as tainted: its key disposition is no longer evidenced and §B4.4's explicit disposition applies. Continuity between samples rests on the owner's operating statement for the Gate B host, qualified separately from the sampled refusal tests and recorded in the evidence.
4. **Witnesses.** Forced sort spill lands only in `scratch:verify`; key and payload stores only there; a failing `pg_restore` leaves output only in scratch or memory; each sampled policy violation refuses before unlock; a violation mid-session ends it; the recovery key is absent from every file written during a full capture and verification run.

## B4. Scratch retirement with ephemeral keys

1. A scratch generation (filesystem UUID) is bound to one attempt in the authority when registered.
2. **Supervisor's part (D3 0.3 "Retire and account").** After durable active-instance selection or verified no-write abandonment, with every child reaped, the supervisor removes every known path in the bound generation, syncs the parent directories and appends a ledger record of the verified removal. It then writes a durable retirement request (temporary, sync, rename, directory sync) carrying a request identifier, enrollment, attempt, role, the exact generation and the digest of that authorizing ledger record.
3. **Owner's part, serialized.** The owner's tool holds one host-wide lock for every lifecycle operation (boot open, close, retirement). Under it, the tool validates the request against the manifest: the named generation is current or already retired by this request. If current, it closes the mapping, which destroys the only copy of the key, and publishes in the manifest a completion record bound to the request identifier, then a fresh generation. A retry names the request identifier, not the role, and on an already completed request only re-reports the completion. A request for an unknown generation, or one whose generation was retired by something else, is refused. The supervisor acknowledges a completion by appending a ledger record naming the request, the retired generation and the successor it adopts; only then may it delete the request file.
4. **Restart during an attempt.** A host restart closes every scratch mapping, so a bound generation becomes unreadable before verified path removal. The manifest records the mapping as absent and the key as never persisted; this evidences key disposition only, conditional on §B3.3 continuity for that generation. Path and copy disposition stay uncertain: the inventory is kept and the release gate stays closed until the owner records an explicit disposition for that attempt and generation (D3 0.3 uncertain cleanup). No automatic resolution.
5. **Release.** The attempt cannot seal its terminal phase, release the fence or start a new attempt until every bound scratch generation is either retired after verified path removal (§B4.2–3) or explicitly disposed of under §B4.4. Ciphertext remanence on the backing device stays disclosed under D3 0.3's "Retire and account" row; no per-unit erasure is claimed.
6. **Witnesses.** Retirement after verified removal; a kill of the tool and of the supervisor after each durable step, with retries by request identifier; overlapping owner operations; a request for a successor or unknown generation; a restart with a bound generation, held until the explicit disposition.

## B5. Capacity

1. Only exclusive allocations (D3 0.3 rule 6; 0.15 M2). Shared filesystems are excluded.
2. **Envelope per allocation:** preallocated backing (owner statement, recorded in the manifest), filesystem size, ext4 overhead, zero reserved blocks; available blocks and available inodes from `statvfs`. The ledger filesystem keeps a reserve for every remaining ledger record of the attempt.
3. **Bounds.** The profile states independent admission bounds on instance bytes and instance object count (payload files, relations), and a measured failure-state amplification (forensic guard, retained original). The worst-case co-resident footprint on `instance` — live, stage, image and working copy, forensic guard, retained original, ordinary archive if resident, custody records, each counted once — and each scratch class's peak are measured on the fixtures for both blocks and inodes and scaled by those bounds.
4. **Rechecks.** Before each allocation and each write phase, compare remaining worst-case demand (blocks and inodes) with availability; refuse without deleting anything unrelated. An admitted bound that a real writer then exceeds is a qualification failure, recorded distinctly from an injected write failure.
5. **Witnesses.** Byte exhaustion and inode exhaustion at the real writers (verification `pg_restore`, stage build, image seal), each refusing with the fence and unrelated copies preserved; an instance exceeding the object-count bound refused at admission; an injected `ENOSPC` reported as a write fault, not a bound failure.

## B6. Enrollment ledger, prefixes and rollback

1. **Enrollment expectation and discovery.** The owner manifest (root domain, outside both the `instance` and ledger restore domains) holds, per instance identity, an enrollment line: the stable instance identity, the ledger path, and the owner's authorization. First enrollment requires a positive owner authorization record for that instance stating that no prior enrollment exists or that every prior one has a recorded terminal disposition; the supervisor cannot create it. Ordinary startup and every upgrade entry point discover the ledger from the manifest by the instance's stable identity, never from the allocation being examined. An enrolled instance whose ledger is missing, or a ledger with no manifest line, is uncertainty and needs supervised resolution.
2. **Ledger.** Per instance, append-only, hash-chained, in a supervisor state directory on a different filesystem from `instance`. Each record carries instance, enrollment and attempt identity, phase, selection, `aid-1` identities of every role, bound scratch generations and requests, copy facts and the previous record's digest, written with the M3.1 discipline. A **rescission** record names the index it cancels; the effective head is the last record not cancelled. Physical dispositions (path removal, scratch retirement) and the irrevocable selection are never rescinded. The instance configuration is not used.
3. **Write orders and legal durable states.** L, A, J denote the effective ledger, authority and journal states for one transition; a missing record counts as not written.

| Transition | Order | Legal partial states on restart | Continuation |
|---|---|---|---|
| `prepared` | L, J, A (journal before authority, as the staged code does, so older binaries fence on the journal) | L only; L+J | Fence held. With no residue, registration or reader launch (none can precede the complete triple), either complete the missing records with the same values or rescind; both placements of F15-01 are exercised, the A-only placement by injected loss. |
| `migration_started` and later phases | L, A, J (0.15 M3.5) | L only; L+A | L only: rescind or complete after rechecking preconditions. L+A: authority ahead of journal, fence closed until exact reconciliation of attempt, phase, allocation and image bindings rewrites the journal projection. |
| Terminal seal (S) | L, A, J | as above | Sealed is not released; the fence stays. |
| Positive release (R) | L, A, then remove journal and stage marker, syncing each | R recorded with both, either or neither fence present | Revalidate the released decision and selected allocation, then finish removing the remaining fence. A missing fence without a durable R is uncertainty. |
| Scratch succession | ledger request record, request file, owner completion, ledger acknowledgement | manifest ahead of the ledger: completion for a known request, successor not yet adopted; or successor replaced by boot before adoption | Adopt when every generation between the bound one and the current one is recorded retired in the manifest (by this request or by restart); an unadopted successor bound nothing, so its loss is harmless. A current generation recorded retired, or a retirement with no matching request or restart record, is uncertainty. |

   Every other combination — journal ahead of authority after `prepared`, authority without ledger, a ledger more than one effective record ahead, a chain break or digest mismatch — is rollback or loss: fence closed, nothing deleted. Reconciliation is itself idempotent and is exercised with crashes during it.
4. **Replay.** A stale record with the same attempt and an earlier phase, selection or generation never authorizes selection or release; the effective ledger head binds the latest.
5. **Partial survival.** Ledger without authority, authority without ledger, or a restored `instance` container behind the ledger → uncertainty; ordinary entry refuses. Loss of every record including the manifest line → first enrollment is impossible without a new owner authorization, which must account for the earlier enrollment.
6. **De-enrollment** is a terminal ledger record after verified terminal disposition, followed by the owner updating the manifest line.
7. **Witnesses.** Every row of the table, both F15-01 placements, rescission interrupted after its append, release with each fence combination, scratch succession with reboot before adoption, same-attempt replay, a restored `instance` container with the ledger ahead, each single lost record, a missing manifest line, a first enrollment without owner authorization.

## B7. Restart and mounts

1. The owner's boot unit takes the host-wide lock, opens the instance and fresh scratch generations, verifies for each the actual mapper, its slave and backing file, the visible mount (root `/`) and the filesystem UUID of the actual device, and publishes a readiness marker in `/run` listing the boot identifier and every current generation only after the whole set is reconciled with the manifest.
2. The supervisor refuses before any write or cleanup without a readiness marker for the current boot whose generations match the manifest and its own §B2.2 chain, and when any allocation is missing, late, wrongly mounted or partial. Ordinary startup refuses while mounts or custody are unsettled.
3. **Witnesses.** The owner closes and reopens the set so that device numbers change for a surviving allocation, and the evidence records the before and after numbers (an unchanged number does not satisfy the witness); missed, delayed, partial and wrong mounts through ordinary entry; one real host restart with a fenced attempt, reconciled afterwards with its scratch generations explicitly disposed of under §B4.4. Process kills and injected file and directory sync failures cover the persistence paths between these.
4. **Provisioning tool obligations** (from the 0.18 review of revision 3): interrupted successor creation (open but unmounted, mounted but unrecorded) is completed or rolled forward under the lock, never reported ready; retries carry the request identifier; every operation validates the actual mounted generation before acting on a name; the manifest records preallocation; setup is resumable or refuses with a clean path; readiness is published last.

## B8. Relation to 0.15's Gate B row

These witnesses supplement 0.15's Gate B row: real signer and owner kit, copy owners, key non-persistence and rotation refusal under the fence, wrong recipient on restart, corrupt and second-image refusals, partial-stage custody and sync faults all remain. Exchange and publication stay in Gate C.

## Owner decisions

- **Recorded 16 December 2026:** swap disabled on the Gate B host.
- **OD-2:** disable the apport crash handler and hibernation on the Gate B host while Gate B runs (§B3.3).
- **OD-3:** after review, ratify 0.19, including §B0 and the owner's roles in §B4 and §B6.1, as the basis for Gate B implementation.
- OD-1 of 0.18 is withdrawn: restart-lost scratch always needs an explicit owner disposition (§B4.4).
