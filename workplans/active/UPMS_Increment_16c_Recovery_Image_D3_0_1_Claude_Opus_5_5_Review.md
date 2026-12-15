# Independent D3 review: UPMS 16c local pre-upgrade recovery image, proposal 0.1

**Reviewer:** Claude Opus 5.5, fresh context. I ran no tools, executed nothing and computed no digests.
**Date:** 14 December 2026
**Scope:** Whether the D3 design is ready for an owner decision. This review does not cover implementation readiness or increment acceptance.

## 0. Verdict

**Not ready for ratification as 0.1. It should be ready after a bounded 0.2 revision.**

The central choice holds up against the evidence supplied. A clean-stop, attempt-scoped capture is the only examined mechanism that keeps the results and key rows that ordinary archive replay lost. The custody split, the original-log authority and the idempotency-based reconciliation are also sound.

Four problems stop ratification:

- **One internal contradiction:** the stage encryption rule versus atomic exchange and publication (D3R-01).
- **Two under-specified trust and ordering anchors:** the manifest authentication root (D3R-02) and the custody-record anchoring across publication (D3R-03, D3R-04).
- **A physical-residue admission rule that is too narrow and probably empty in practice** (D3R-05). Which repair to adopt is a scope decision for the owner.

None of these defeats the architecture direction. Each has a concrete repair below.

## 1. Input binding

I received the six documents labeled with these SHA-256 values. I could not recompute them, so the binding is by label only.

| Label | Supplied SHA-256 | Notes |
|---|---|---|
| proposal.md | `3c69060b…6e061` | Codex, D3 0.1 |
| feasibility.md | `0a1a0cc3…3e8f9` | Matches the proposal's own binding for the feasibility record |
| disposition.md | `d30c8890…7e7106e` | **Not bound** in the proposal's authority table, although the proposal relies on it as "bounded historical intake" |
| core-6.34.md | `326ca217…a3e7b` | Excerpt only: §§9.6, 12.4 (partial), 12.7 (partial), 14.3. The proposal binds the full manuscript `bb4b44c8…`. The hashes differ as expected for an excerpt. I cannot confirm the excerpt is faithful to the full text. |
| d4-0.77.md | `308821ad…a16a20` | Excerpt only: §§5.4, 14.4, 14.7, 15, 16 (partial). The proposal binds the full `508e0426…`. **Not supplied:** §§6.2, 14.3, 14.5, 14.6. |
| migration-0.13.md | `9591664e…e6e8e` | Excerpt only: M2 tail, M3, M4, M7, M8. The proposal binds the full `720ce1cd…`. **Not supplied:** M1, M2 (head), M5, M6, M9. |

**Not supplied:** the earlier independent review (`485c75ad…`), its packet (`3ec4dbf2…`), core A.3 M4/U1–U3, the probe scripts and logs.

Any finding below that depends on unsupplied sections is marked as conditional.

## 2. Reconstructed accepted baseline (core 6.34 / D4 0.77 / 0.13)

**Migration (core §9.6, D4 §5.4)**
- Every durable schema has a READ/MIGRATE/REJECT rule for each older version.
- Migrations are staged, validated, published atomically and recoverable after interruption.
- They run one transaction per batch with a resumable record.
- Rollback never restores erased bytes or rolls back barriers.

**Deletion lifecycle (core §12.4)**
- `purged_live` lists the backups that still hold content.
- `managed_complete` means every copy UPMS wrote has left, with each departure named.
- `complete` means the last listed backup has rotated or been verifiably purged, and no untracked copy can hold the content.
- Per-unit cryptographic erasure is not claimed.

**Recovery log (core §12.4)**
- Restrictive controls, tombstones and dissent are written to the log in the same commit as the canonical store.
- Positions are monotone and authenticated.
- A restore applies the log before serving and writes a restore record.
- An unproven latest position opens only under the owner's acknowledgment and containment.

**Archives (core §12.7, D4 §15)**
- Archives are encrypted to the owner's X25519 recovery public key and signed by an Ed25519 archive signing key held by `upmsd` under the KMS. That key is carried in each archive, wrapped under its content key.
- The kit is the recovery private key, the signing public key and the instance identity.
- Local targets count as on-machine.
- Rotation of a local target is the accepted way a copy leaves.

**Restore (D4 §14.4)**
- Proof of the latest position:
  - A surviving local log proves it only as the live writer's log in place, with a head at least every other head.
  - A log restored from a volume copy is never a witness.
  - An archive's log alone never proves it.
- Replay binds the cut to log decisions **through idempotency rows, not positions**.
- A `commit` whose idempotency row is present at the cut only re-asserts restrictions.
- An entry with no decision and no row contains its scope.
- A restore record names the source, cut, applied log position and proof.

**Credentials (D4 §14.7)**
- The server key never leaves the instance.
- Every archive restore replaces credentials, authorized by the kit: archive signature verification plus decryption with the recovery private key.
- Pending files carry the restore identity and are renamed at load completion. Startup completes outstanding renames.

**Keys (D4 §15)**
- The key inventory lists every recoverable copy of each data key.
- A purged unit's wrapped key is removed from the live store, and the key is marked `destroyed` when its last listed copy leaves.
- Physical backups can hold removed rows in pages and log segments. The key table is therefore rewritten before each base backup, and earlier segments count as copies until they rotate.

**Resources (D4 §16)** Disk reserve is max(2 GiB, 20%). Records are never deleted to make room.

**0.13**
- M3:
  - A journal `prepared → migration_started` transition is synced before the first write.
  - A starting-state witness from the ordinary archive is required. It fails for the tested predecessor, so zero profiles are admitted.
  - Publication is the unlink of the intent.
- M4: admission checks the journal under the runtime lock before anything else.
- M7:
  - A qualified isolated reader.
  - A forensic-only guard with distinct envelope and purpose.
  - Load-at-source of the exact source schema.
  - Stage-local finalization with a private-stage marker.
  - Exchange under two locks with `retain`.
  - A retained original that blocks later in-place replacement.
- M8: a supervised single-host pilot with operator attestation.

## 3. Findings

**Classes**
- **AB:** architecture blocker for ratification
- **OP:** owner policy decision
- **DG:** D4 design or evidence gap that should not block D3

**Severities:** material / moderate / minor.

### D3R-01 · AB · material · Contradiction: encrypted temporary stage vs. atomic exchange and publication

**Problem.** Cut rule 3 places "temporary stage" persistence outside admission unless it is on a "qualified encrypted private allocation with separately disposable keys". The Corrected recovery row builds the corrected stage in "a separate private allocation". The Exchange row then publishes that same stage through 0.13's same-host atomic directory exchange, and the "Retire and account" row requires disposition of "all recoverability created by the attempt".

These cannot all hold together:
- An atomic exchange needs the stage on the same filesystem and directory as the live instance.
- A stage on a separately keyed allocation cannot be exchanged atomically.
- The keys of the allocation that becomes the live instance cannot be "disposed".
- If the stage sits on the instance's own filesystem, it is unencrypted persistence of the stage, which rule 3 forbids.

This is contradictory as written, not merely unimplemented.

**Repair.** Split the copy classes explicitly:
- **(a) Scratch copies** that are never published: decompression spill, the pre-write verification clone and diagnostic readers. These must use the encrypted, separately keyed allocation and be disposed.
- **(b) The publication stage.** It lives inside the instance root's filesystem with exactly the at-rest protection of the live instance, which already holds the same plaintext. It is governed by the M7 private-stage marker, and it becomes the live instance on exchange, or is accounted as a failed stage if never published.

Alternatively, require the whole instance root to be on a qualified encrypted volume. That is a larger envelope change and an owner decision.

### D3R-02 · AB · material · Manifest authentication has no defined signing root, and envelope separation is missing

**Problem.** Rule 3 authenticates the manifest "through the protected local custody record and a verified owner-bound recovery key".

An X25519 recovery *public* key gives confidentiality, not authenticity. Anyone holding `backup_config` can produce a validly wrapped image. The archive signing key is deliberately excluded from the image, and the proposal names no other signer. A custody record on the same host only gives integrity within the trusted-operator boundary of core §14.3.

The proposal also says no ordinary restore, discovery or test restore "opens it". However, unlike M7.3 it does not require a distinct envelope magic, a domain-separated purpose or rejection before import. If the image ever reused the archive container or signing key, an older binary could treat it as an archive.

**Repair.**
1. State the trust model honestly. Either:
   - **(i)** integrity against accident and non-operator tampering only, anchored by the custody record digest bound in the synced `migration_started` journal; or
   - **(ii)** owner-rooted authenticity: an Ed25519 signature under a domain-separated label (`upms/attempt-image/v1`) with a key whose public half is in the kit. This can be the archive signing key used only under that distinct domain, or a new attempt-image key.

   Choosing between them is OP-2.
2. Adopt M7.3's pattern verbatim:
   - separate envelope magic;
   - a signed `attempt_recovery_image` purpose covering the original identities and manifest;
   - rejection by every ordinary logical, physical, in-place, distinct-target, discovery and test-restore entry point before any content is imported;
   - no embedded ordinary archive.

### D3R-03 · AB · material · Retiring the image vs. publication ordering leaves a crash window with no recovery route

**Problem.** The "Forward migration succeeds" row requires all image dispositions to be resolved before releasing into ordinary writing. Under M3 the single visibility transition is the unlink of the intent.

If the image is retired first and the process crashes before the unlink:
- the journal remains `migration_started`;
- M7 then requires restore admission;
- the only qualified source (the image) is gone.

The instance is validated and correct but permanently fenced. If instead publication happens first, ordinary startup sees settled absence and serves with an unretired image whose existence only the custody record knows (see D3R-04).

**Repair.** Add a sticky, synced journal phase `validated_pending_publication`. It is written after registry validation and the target recheck, and before any image retirement. From that phase:
- Restart may re-verify the registry and target and complete publication without recovery.
- Image retirement may proceed.
- Recovery from the image remains permitted until retirement starts.

Retirement then precedes the unlink. Alternatively, publish first and make M4 admission refuse while the attempt's custody record is non-terminal. Either is acceptable. The proposal must pick one and amend M3/M4 to match.

### D3R-04 · AB · moderate · "No success from a missing record" conflicts with ordinary settled-absence admission

**Problem.** The proposal forbids inferring success "from expiry, unlink alone, or a missing record". It also has ordinary service "consult … recoverable-copy custody".

Ordinary startup on an instance that never had an attempt must treat absence as settled. As specified, a lost or rolled-back custody record is indistinguishable from "never existed".

**Repair.** Anchor the record's existence positively in two places:
- The synced `migration_started` (or `prepared`) journal binds the custody-record identity and digest.
- Before the intent is unlinked, the terminal custody disposition (`retired_verified` / `retained_inventoried`) is written as a copy-inventory fact into the canonical store of the instance being published.

After publication, absence of a non-terminal record is settled only because the canonical inventory records the terminal state. A record that reappears is then detectable as stale.

The same mechanism resolves the apparent conflict with D4 §15 ("the key inventory lists every recoverable copy"). During the fenced attempt the custody record is authoritative and nothing consumes the inventory. From publication onward the canonical inventory carries the fact. Amend §15 to state this time split.

### D3R-05 · AB/OP · material · Physical-residue admission is too narrow and, as specified, probably admits nothing

**Problem.** Rule 5 focuses on erased **key** material and asks for a "previously erased-key test". A cleanly stopped PostgreSQL copy captures much more.

- **Wrapped data keys.** Dead tuples in the key table, its indexes and TOAST, and WAL records and full-page images in `pg_wal` can hold wrapped data keys of units marked `destroyed`. The image also carries the **scope wrapping keys that unwrap them**.
- **Recycled WAL segments.** These keep stale bytes past their write point.
- **Plaintext columns.** Searchable plaintext columns, derived index rows and metadata of erased content in any table can survive the same way (core §14.3 calls these sensitive).

D4 §15 handles this only for base backups, by rewriting before them. The live cluster already holds such residue, which is a pre-existing baseline gap that this proposal surfaces but does not cause. Under "reject if creating the image could reintroduce material covered by an existing completion", almost every real instance that has ever completed a deletion would be refused.

**Repair.** The owner chooses one of three paths (OP-1):
- **(a) Pre-capture scrub protocol under the fence**, before the clean stop:
  - rewrite every table and index that can hold erased content (D4 §15 precedent, extended beyond the key table);
  - `wal_recycle=off`, `wal_init_zero=on`;
  - forced segment switch and checkpoint;
  - after the clean stop, copy only the WAL needed for the shutdown checkpoint, in fresh segments.

  Admission proves this by a residue scan against tombstone and `destroyed` identities (a positive accounting, not a sample).
- **(b) The logical exact-cut variant V1 (§5).** It captures live rows only and avoids physical residue by construction.
- **(c) Accept and inventory the residue.** Bounded physical residue is accounted as a listed copy, which holds `complete` and `destroyed` back until retirement. This contradicts "a deletion already reported complete stays complete" for deletions completed earlier, so (c) only works when combined with refusal for those deletions.

Whichever path is chosen, widen the D4 test from "erased key" to "erased unit": key, payload reference, plaintext columns and index entries.

### D3R-06 · AB · moderate · M3/M7.4 clauses that the image supersedes are not named

**Problem.** As written, 0.13 still requires:
- that the ordinary archive reconstruct the starting state (M3), which is the condition that yields zero profiles;
- that the corrected build "load the verified ordinary archive and replay the exact original log boundary" (M7.4);
- that no uninventoried archive be created (M3).

The proposal says source-specific proof "moves to this image only for the new qualified path" and cites "0.13 M1–M9" in general terms. Without clause-level substitution, the accepted contract and D3 give conflicting instructions on the image path.

**Repair.** Add a substitution table naming each superseded clause and its replacement rule on the image path. Also state that the ordinary archive's remaining duties are:
- independent restorability;
- the source of the signing key and identity match;
- the ordinary `restore_remote` and unproven route.

### D3R-07 · AB · moderate · The sealed store and external payload storage are not explicitly in the cut

**Problem.** Core §12.4 requires the sealed store to restore to the same consistent point as the canonical store. Core §14.3 places payloads in object storage. Disposition F-SI-07 lists "a separate sealed review-store deployment" as outside the fixture. The proposal's profile does not state that both are inside the image or else refused.

**Repair.** Add to rule 2:
- The first profile admits only a deployment whose sealed store is in the same captured cluster and whose payload store is a local durable directory inside the fenced envelope.
- Any separate sealed-store deployment or remote object store refuses before the first write.

### D3R-08 · DG · moderate · Reference for the pre-write witness and ordering of original reads

**Problem.** "Positive reconciliation and an independently readable verified stage" does not say what the stage is compared *against*. Comparing the image with a clone of itself is circular.

Reading the original requires starting it, which per the feasibility report writes housekeeping state. Autovacuum and hint bits can also change pages without changing logical state.

**Repair.**
- Compute the M3 versioned starting-state digest from the original under the M7.2 isolated reader (read-only, autovacuum off, exported snapshot) before the clean stop for capture, or after it with the physical identity re-bound.
- Compare the digest from a scratch stage built from the decrypted image against it.
- Bind both digests and the rule-set digest into `migration_started`.
- Physical byte identity is bound only at the capture moment.

### D3R-09 · DG · moderate · Honest log comparison and a checkable no-double-application invariant

The proposal's rules are correct in substance. They become falsifiable once these exact comparisons are stated:

1. **Original head equals cut binding.** The head of the original log in place (position and final frame hash) equals the value bound at the cut. It must also be at least the archive's head and every marker.
2. **Copied log is identical.** The image's copied log is byte-identical to the original through that head. The stage's log is taken from the original-in-place bytes that were verified equal, not from the image's copy alone.
3. **Decision-to-row bijection.** Every authenticated `commit`, `void` or `disposition` decision corresponds to an idempotency row present at the cut, with matching binding, outcome and result identity. F-SI-02 checked this in the fixture. An entry with no decision was already refused at capture.
4. **Zero-effect invariant.** In a proven image restore, the replay must take the "already contains" branch for **every** logged operation:
   - the count of effect applications is 0;
   - the stage's state digest after replay equals the pre-replay digest, apart from the restore record, its log entry, the credential replacement and the specified purge of tombstoned residue.

   Any effect application or unexpected difference refuses. This is a cheap and strong guard against double application.
5. **Single replay.** A stage rebuilt after a crash gets a fresh restore identity. Before replay begins, the earlier stage's pending credential files and marker are removed under D4 §14.7. An exchanged stage never replays again (M7).

### D3R-10 · DG · moderate · Credentials and the signing key on the image path

The design choice is coherent:
- Exclude the server key and signing key.
- Take the signing key only from the ordinary archive, verified by the kit.
- Generate a new server key and pending credentials in the stage.

D4 still needs four things:
- **(a)** A §14.7 "When" and authorization clause for the image source. Authorization combines kit verification of the ordinary archive, decryption of the image (owner key) and live-owner reauthentication through M7.2.
- **(b)** Proof that the archive's signing key equals the key in force at the cut, by public-key match to the kit and `backup_config`, with refusal otherwise.
- **(c)** Treatment of the old credential HMACs as protected residue in the image, the stage (until replaced) and the retained original.
- **(d)** A restore-record source class `attempt_image` (D4 §14.4 step 4).

### D3R-11 · DG · moderate · Worst-case capacity must be reserved before the first write

**Problem.** After a migration write, recovery can need several copies at once:
- the image;
- the scratch verify clone;
- the corrected stage;
- the forensic guard;
- the retained original;
- the PostgreSQL writable allocation;
- a local ordinary archive, if one exists.

The total is roughly 4–6× the instance size on one host. D4 §16 forbids freeing space by deleting records, and the proposal forbids deleting other recovery copies. If space runs out after `migration_started`, the instance is stuck with no route out.

**Repair.**
- Make worst-case recovery capacity, on top of the §16 reserve, an admission predicate checked before `migration_started`.
- Keep the reservation for the attempt.
- Re-check it before stage construction.
- Define whether maintenance writes are subject to `disk_reserve`.

### D3R-12 · DG · moderate · Retirement evidence must match accepted local-target rotation

**Problem.** "No success inferred from … unlink alone" combined with "verify physical/key disposition" is stricter than core's accepted treatment of a local archive target, where rotation is unlink. Applied literally, no image could ever reach a terminal disposition, because filesystem remanence cannot be verified.

**Repair.** Define retirement as all of the following:
- a verified unlink of every image file, with the directory fsynced;
- destruction of the attempt image key and every wrapped copy of it;
- the terminal custody fact from D3R-04.

Filesystem and device remanence is stated as the existing core §14.3 residual. Treat this as equivalent to rotation for `complete`, subject to OP-4.

### D3R-13 · OP · moderate · Release gate when cleanup is uncertain

"Keep the final release gate closed pending operator custody resolution" could leave a validated, published instance unavailable indefinitely because a redundant copy's cleanup is uncertain.

The alternative is to serve while listing the residual copy, as `purged_live` already does for backups, while holding `managed_complete`, `complete` and `destroyed`. That alternative is consistent with core §12.4.

The owner should choose which (OP-3).

### D3R-14 · DG · minor · Coverage of key export, key inventory and rotation jobs

- Key export from a deployed local key store is unqualified (F-SI-05).
- After publication, the merged view must make key retirement and destruction (D4 §15, "destroyed when last backup … rotates") count the image while it exists.
- D4 should add a mutant case where a key is rotated during the window between publication and retirement.

### D3R-15 · minor · Wording

- "Never retry an old image after the active state has advanced" can be read as forbidding use of the image after migration writes, which is its purpose. Reword to: "after publication or any non-migration write".
- Bind `disposition.md` in the authority table.
- State that the copy is on-machine and changes no row of the protection statement.

## 4. Separating the findings

**Architecture blockers for 0.2**
- D3R-01: contradiction
- D3R-02: trust root and envelope
- D3R-03: crash window between retirement and publication
- D3R-04: anchoring
- D3R-05: residue scope and mechanism
- D3R-06: clause substitution
- D3R-07: sealed store and payload profile

**Owner policy decisions**

| ID | Decision |
|---|---|
| OP-1 | Residue path: scrub protocol, logical variant, or inventoried residue with refusal (D3R-05) |
| OP-2 | Integrity-only trust within the operator boundary, or a signature rooted in the owner's kit; and whether the image key is wrapped under the existing recovery key or a new one (D3R-02) |
| OP-3 | On uncertain cleanup: fence service or serve with the residue listed (D3R-13) |
| OP-4 | Whether verified unlink plus key destruction counts as "left" for `managed_complete`/`complete`, like local-target rotation (D3R-12) |
| OP-5 | Whether the owner's recovery private key must be present at capture to prove independent readability, or only at recovery (D3R-08). The alternative is a sender-side check of the wrap. |
| OP-6 | Whether the image is retained as forensic evidence after a corrected recovery. If it is, it becomes a purpose-separated forensic copy under M7.3, not this class. |
| OP-7 | Acceptance of the roughly 4–6× capacity requirement for the pilot (D3R-11) |

**D4 design and evidence gaps (do not block D3)**
- D3R-08 through D3R-12 and D3R-14.
- The proposal's own stage 1–4 workplan, which is adequate once extended with:
  - the zero-effect invariant;
  - the erased-unit residue scan;
  - the crash point at `validated_pending_publication`;
  - capacity exhaustion after `migration_started`;
  - substitution of a stale or rolled-back custody record;
  - a signing-key mismatch between the archive and the cut;
  - a sealed-store or remote-payload profile refusal.

**Not contradictory on examination**
- Using the copied log for checking while authority comes from the original in place. This matches D4 §14.4, since the volume-copy log is no witness.
- The custody record outside the canonical store, given the D3R-04 time split.
- Corrected-build-only for a suspect failure.
- Refusing unrepresentable intermediate states.
- The forensic guard's coexistence with the image. The guard holds the failed state and the image holds the pre-attempt cut.
- Interaction with M3 resume. The image stays valid because writers are fenced.

## 5. Variants evaluated (analytically only)

**V1. Logical exact-cut capture instead of a physical image.**
- **Mechanism:**
  - capture all schemas, sequences, the sealed store, payloads and the selected keys using the 0.13 M7.2 `pg_dump` helper under the isolated reader's exported snapshot;
  - record custody outside the canonical store (D3R-04);
  - load through M7.4 load-at-source.
- **Strengths:**
  - It removes the self-reference that broke the ordinary archive: the archive's own inventory transitions fall after its cut, whereas this capture's custody is not in the canonical store.
  - It removes the physical residue of D3R-05 by construction.
  - It reuses mechanisms 0.13 already requires.
  - The feasibility comparisons were logical digests, which suggests the logical content is what matters.
- **Limits:**
  - Untested.
  - The stage gets a new cluster system identifier, so M4 re-admission binds the new identity.
  - It needs proof that the dump captures every value used by history, temporal queries and authorization, including identity sequences and exact timestamps.
  - It loses the physical-identity proof of the cut.
  - Large objects and extension state must be enumerated.
- **Recommendation:** evaluate it as the OP-1(b) alternative before committing to physical capture.

**V2. Retire the image before publication, or publish first with M4 consulting custody (D3R-03).** Both are sound.
- Retire-first needs the new sticky phase and keeps the recovery source until validation.
- Publish-first needs M4 changes and a canonical inventory fact.
- **Recommendation:** retire-first with `validated_pending_publication`. It keeps ordinary admission unchanged.

**V3. Stage on the instance filesystem, or the whole root on an encrypted volume (D3R-01).**
- The first keeps the existing exchange.
- The second widens the deployment envelope and is outside the demonstrated profile.
- **Recommendation:** the first.

**V4. Manifest signer (D3R-02).**
- Archive signing key under a distinct domain: no new key, but its use widens beyond archives.
- A new attempt-image key in the kit: cleaner separation, but the kit changes and the owner must re-save it.
- Custody digest only: simplest, with no protection beyond the trusted-operator boundary.

## 6. Evidence reviewed and limits

**Realized evidence considered:**
- Feasibility record: one disposable PostgreSQL 16 fixture of predecessor `314044e…`; clean stop at canonical position 15, with 12 log frames and last decision 13; 56 table digests, 10 results and 4 payloads matched; reduced-key run; refusal controls.
- Codex's follow-up checks F-SI-01 to F-SI-08, which the disposition states were **not independently reviewed**.

None of this exercises:
- migration, restore record, exchange or credential issuance;
- encryption at rest or retirement;
- residue;
- deployed KMS export;
- a sealed store as a separate deployment;
- crash durability.

The proposal acknowledges this correctly.

**My limits:**
- I ran no tests and verified no hashes.
- I saw excerpts only, missing D4 §§6.2, 14.3, 14.5, 14.6, core A.3 and 0.13 M1/M2/M5/M6/M9.
- Findings that touch §14.5 unresolved-copy entries, §14.6 containment, and M5/M6 post-admission registry checks are conditional on those sections not already covering the point.
- I did not see the prior review, so I cannot confirm that the disposition reflects it faithfully.

**Not assessed:** implementation, D4 reconcretization, increment 16c acceptance, or any production qualification. Author approval and this review do not constitute owner ratification. The single requested owner decision remains ratification of the exact D3 text, which I recommend deferring to a 0.2 revision that addresses D3R-01 through D3R-07 and records OP-1 through OP-7.