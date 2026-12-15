# Independent D3 re-review: UPMS 16c attempt-scoped local recovery image, proposal 0.2

**Reviewer:** Claude Opus 5.5, fresh tool-free context. I ran no tests, executed nothing and recomputed no digests.
**Date:** 14 December 2026
**Scope:** Whether exact D3 0.2 can go to owner ratification with the 0.13 pre-write refusal kept. This review does not cover implementation, D4 acceptance, increment acceptance or production use. Author approval and this review are not owner ratification.

## 0. Disposition

**Exact 0.2 is not presentable for ratification. A bounded 0.3 text revision would be presentable, and it needs no new evidence before ratification. Keep the pre-write refusal in all cases.**

Six of the seven 0.1 architecture blockers are closed at design level. The seventh, D3R-01, is closed only as the contradiction I reported. Its repair left a new ambiguity: the at-rest protection and steady-state unlock custody of the storage that becomes the live instance (R2-01).

The logical exact-cut choice closes physical PostgreSQL residue by construction. It does not close residue in payloads or in the copied log file. For those two, the text claims exclusion "by construction", but its only safe mechanism is enumeration plus refusal, and the fixture copied the whole payload tree (R2-02).

Both are text repairs. Neither reopens the direction of the design. Everything else is D4 qualification or a ratification disclosure.

## 1. Input binding

I bind by the supplied labels only, because I could not recompute any digest.

| Input | Supplied SHA-256 | Cross-check |
|---|---|---|
| proposal-0.2.md | `720831c5…4ba774a` | Under review |
| proposal-0.1-review.md | `33784d87…d141` | Equals the 0.2 authority-table binding |
| logical-cut.log | `254a102d…c22a9` | Equals the hash cited in 0.2 |
| logical-cut.py | `436dfdb3…7b112` | Equals the hash line in the log |
| logical-cut.sh | `2ac690d6…dea038` | Equals the hash line in the log |
| fixture-observation-helper.py | `1dc37e5f…3f491b` | Equals the log's `stopped_probe.py` and the feasibility record's parameterized `probe.py`, **not** the strengthened probe (`526146e2…`) |
| feasibility.md | `0a1a0cc3…ba774a`‑ending `…2db743` | Equals the 0.2 binding |
| disposition.md | `d30c8890…cf7106e` | Equals the 0.2 binding |
| core / D4 / 0.13 excerpts | `326ca217…`, `308821ad…`, `9591664e…` | Same prefixes as in 0.1. These are excerpts of the bound full texts, not the full texts. |

**Binding defect in the 0.1 review (minor, process).** The 0.1 review abbreviated its digests. Five of its six suffixes do not match the full digests now supplied:

| Input | 0.1 review wrote | Actual ending |
|---|---|---|
| feasibility | `…3e8f9` | `…2db743` |
| disposition | `…7e7106e` | `…cf7106e` |
| core | `…a3e7b` | `…43e7b` |
| D4 | `…a16a20` | `…d16a20` |
| 0.13 | `…e6e8e` | `…f6e3e8` |

Every prefix matches. The 0.1 statement that the feasibility hash "matches the proposal's own binding" was therefore unsupported as written. Bind by full digest from now on. I treat the 0.1 findings as questions, as instructed.

**Not supplied:**
- the 0.1 proposal (`3c69060b…`), so the change map can only be checked against 0.1 as my earlier review described it;
- the feasibility review (`485c75ad…`) and its packet;
- full core 6.34, including A.3 M4/U1–U3;
- D4 §§6.2, 14.3, 14.5 and 14.6;
- 0.13 M1, M2 (head), M5, M6 and M9;
- `RestoreCase` and its `archive_cls()` helper;
- the PostgreSQL build identity.

Findings that touch these items are conditional.

## 2. The seven 0.1 blockers, retested

| 0.1 item | Was the 0.1 claim right? | 0.2 status |
|---|---|---|
| **D3R-01** Encrypted stage vs. exchange | **Partly overstated.** Same-filesystem per-directory encryption (fscrypt-style) can be exchanged atomically inside an unencrypted parent. The real contradiction was "separately *disposable* keys" on an allocation that becomes live. | The contradiction is removed. It is **replaced by R2-01**: the stage is a "qualified encrypted allocation" whose "unlock material follows the allocation … to live storage". |
| **D3R-02** Signing root and envelope | Right | **Closed.** Domain-separated signature by the archive signing authority, pinned through the kit, the ordinary archive and configuration. Separate magic and purpose, rejection before import, no embedded archive. Minor gap: R2-07. |
| **D3R-03** Retire/publish crash window | Right | **Closed by a different but equivalent mechanism.** Durable, irrevocable active-instance selection precedes retirement, and restart can finish after the image is gone. This works as the sticky phase I proposed. Walked through in §4. |
| **D3R-04** Positive anchoring | Right | **Closed.** Enrollment in the custody namespace before any copy, journal binding, and a terminal mirror into the selected instance's canonical copy view before the fence is released. A resurrected or missing record refuses. The location of the "adoption epoch" goes to D4. |
| **D3R-05** Residue scope | Right | **Mostly closed** by the logical choice: no pages, WAL, TOAST, dead tuples or index remnants. Still open for payloads and the copied log (R2-02). |
| **D3R-06** Clause substitution | Right | **Closed for M3, M7.4, core §§12.4/12.7, D4 §§14.3–14.5/14.7/15.** Residual naming gaps (M7 row table, M7.2 used before the attempt, M8 envelope) go to D4 as R2-05. |
| **D3R-07** Sealed store and payload profile | Right | **Closed.** Co-snapshotted sealed store and local fenced payloads only; anything else refuses before the first write. |

## 3. What the logical fixture actually shows

I read the scripts, not only the claims.

**Supported**
- The `pg_dump` ran under a `pg_export_snapshot()` taken in a read-only repeatable-read transaction that also read `last_position = 15`.
- The restore went into a cluster whose system identifier was asserted different.
- These matched:
  - 72 non-system base-table digests (`inventory()`);
  - the 56 three-schema tables, the timestamp, 10 sealed result reads, 4 decrypted payloads and 1 sequence (`db_observations`);
  - the 12-frame log, by full SHA and by full authentication.
- Server and signing keys were absent from the key store.
- The later permission revision and capture were found by identity.

This is genuine representation evidence for the cut the ordinary-archive replay lost.

**Not supported, or weaker than the prose suggests**
- **"Ordinary archive verified"** is a printed line. `logical-cut.py` checks only `os.path.isfile(archive_path)`. Any verification sits in the unsupplied `archive_cls()`.
- **The oracle was not taken under the exported snapshot.** Both `observed` and `inventory()` ran in separate transactions before the export. Only `db_observations` was rechecked after the dump. Rule 1 requires oracle and capture at the same cut; the fixture approximates that only because the writers had closed.
- **No private pinned reader, no stop verification, no read-only cluster settings.** The capture ran as superuser on the live fixture cluster.
- **Payloads:** `shutil.copytree(objects)` copied the whole store, not the referenced set. See R2-02.
- **Comparison scope:** it compares stored values only. Physical-cluster counters that differ in a fresh cluster were neither compared nor screened: xid/epoch, LSN, OID counter and commit timestamps. "Only the physical cluster identifier was deliberately different" is true of what was compared, not of the cluster. The database name also differed (`logical_staged`).
- **Roles:** owners and ACLs were excluded, and everything was read as superuser, so RLS and role-path isolation were never exercised. Core §14.3's sealed store is reachable "only through the review-chair role path".
- **Unidentified tables:** the 16 non-three-schema tables are not named. The evidence cannot show whether a sealed store or any other protected store was among them.
- **Different readers:** source and stage observations used different builds' `Committer.open_result` (44 vs. 45). That is acceptable for this experiment, but the oracle is not yet a single versioned reader.
- **Unpinned toolchain:** the PostgreSQL and psycopg versions come from the shared `.dev/env` and are not recorded in the log.

## 4. Findings

### R2-01 · D3 blocker · material · Publication-stage storage protection and live unlock custody are undefined

**Problem.** Rule 3 forbids an unencrypted temporary stage. It also puts PostgreSQL's writable files on "the qualified encrypted allocation prepared to become the active instance", whose "separately held unlock material follows the allocation … to live storage".

Read literally, a corrected recovery publishes a live instance on encrypted storage whose unlock material has no named steady-state holder. That has three consequences:
- Unattended restart after a reboot becomes undefined.
- The forward-success path (original allocation) and the corrected path end in different at-rest envelopes.
- This becomes a deployment-envelope change to core §14.3 and 0.13 M8 that is neither amended nor listed among the delegated owner choices.

**Second ambiguity.** The pre-`migration_started` verification clone is also a writable PostgreSQL cluster. The text does not say whether it uses disposable scratch keys or "the allocation prepared to become active".

**Repair (recommended):**
1. **Publication candidate.** The corrected stage carries exactly the live instance's existing at-rest protection on the instance-root filesystem, under the M7 private-stage marker. If it fails, it is a tracked plaintext residue copy until verified retirement. Amend the "unencrypted … temporary stage" sentence to carve it out.
2. **Everything never published** goes in a separately keyed, disposable scratch allocation: the verification clone, decompression spill and diagnostic readers.
3. **Whole-root encryption, if wanted instead.** State it as an M8 envelope precondition covering the original, stage, retained original and scratch together, with the host's existing unlock mechanism. That is a new owner decision, so the recommended option avoids it.

### R2-02 · D3 text correction (blocks the exact text) · moderate · Payload and log exclusion is not "by construction"

**Problem.** Rule 5 says the logical format excludes "unreferenced payloads by construction". Payloads are a file tree, the fixture copied all of it, and no selection rule is specified. The copied recovery log is a byte copy of a payload-bearing file (core §12.4 erasure of objection grounds).

Safety still holds if D4 implements rule 5's enumerate-and-refuse clause. But the ratified text would assert a property the design does not have.

**Repair:**
- Define the payload component as the objects named by referenced, untombstoned units with live keys at the snapshot cut. Bind each object by digest.
- An object in the store that the snapshot does not reference is never copied. If it belongs to a tombstoned or `destroyed` unit, or its ownership is unknown, refuse as live-store purge inconsistency.
- For the log: state that the copy is the authenticated file as erased in place, and add log-held erased text to the D4 erased-unit test.

### R2-03 · DG · moderate · The zero-effect invariant may refuse legitimate void/disposition histories

**Problem.** The exhaustive allowed-change list (restore record, its log entries, credentials, tombstone purge) does not include idempotency-row recreation. D4 §14.4 step 3 recreates rows for decided entries whose rows are absent at the cut, such as a `void` whose canonical transaction rolled back.

The effect is refusal, which is safe but may admit zero real profiles.

**Repair.** In D4, either:
- prove that every terminal decision has a row at a frozen cut, or
- add "recreation of an absent idempotency row from an authenticated terminal decision, with no canonical effect" to the allowed set, with a typed refusal otherwise.

### R2-04 · DG · moderate · Fresh-cluster semantics beyond the system identifier

`pg_dump` does not carry:
- role definitions;
- `ALTER DATABASE`/`ALTER ROLE … SET` settings without `--create`;
- extension `VERSION` (the destination installs its default);
- the original database name, unless chosen;
- cluster counters: xid epoch, LSN, commit timestamps.

Any persisted value that depends on them would compare equal and then misbehave:
- an xid8/`pg_lsn` column;
- outbox ordering by transaction id;
- the `track_commit_timestamp` setting.

Collation provider versions affect text uniqueness.

**Required in D4:**
- Enumerate and refuse or rebind each of these.
- Pin the PostgreSQL, extension and collation builds of source and stage.
- Provision roles without credentials under the stage's restore session and bind them into the rebinding profile.
- Exercise RLS and the sealed-store role path as non-superuser.

### R2-05 · DG · moderate · Remaining clause substitutions

D4 must name the following:
- **0.13 M7 row table.** Add a row that precedes "stopped, valid `migration_started` … refuse": an enrolled attempt with a durable forward selection completes publication and never enters restore admission.
- **M7.2.** The isolated reader is now also used *before* `migration_started` for capture.
- **M8.** Owner presence at capture, the capacity reservation and the R2-01 outcome.
- **Forward path before selection.** A crash between forward validation and durable selection never selects by inference. It goes to the M3 interruption witness or image recovery.

### R2-06 · DG · minor · Binding the image to the journal

**Problem.** Rule 1 allows a capture retry within one attempt, so two validly signed images with the same attempt and cut could exist.

**Repair.** The synced `migration_started` record (not only the pre-exchange proof) must bind the admitted image ciphertext and manifest digests. Any other image of the same attempt is a residue copy and never a source.

### R2-07 · DG · minor · Trust and key-handling wording

- **Signature scope.** The domain-separated signature uses a key held on the same host. State that it authenticates origin against everyone outside the trusted-operator/KMS boundary, and nothing more.
- **Recovery private key.** Mirror D4 §14.4: the key is used for capture verification and restore only, is never persisted and never enters the journal or custody record.
- **Pre-migration recheck.** On the migration relaunch, re-read the bound position, timestamp and oracle read-only before the first write.

### R2-08 · Ratification disclosures (not blockers)

The owner's single ratification should explicitly cover the following. Several are already delegated and selected, but they deserve plain statement:
- **Recovery private key on the host.** The owner presents it on the host at every attempt, which exposes the ability to read every archive during that session (OP-5).
- **Indefinite unavailability is possible.** It follows from the held gate on uncertain image residue (OP-3).
- **Retained original blocks in-place replacement.** After a corrected recovery, the retained original blocks later in-place replacement until a separately authorized retirement. 0.13 M7 requires the owner to confirm this, and 0.2 states it without asking.
- **Supervised downtime** runs from the freeze through release.

## 5. Interruption, spoofing and missing-record walk

The table assumes R2-05 and R2-06 are applied.

| Point or attack | Outcome under 0.2 |
|---|---|
| Crash during capture or verification (`prepared`) | Residue counted conservatively. Abandonment retires the image under custody, then the journal. **Safe.** |
| Crash after `migration_started`, before first write | No forward reuse without the M7 interruption witness. Image recovery is exact. **Safe.** |
| Forward success, crash before selection | Must not select by inference (R2-05). Worst case is recovery from the image. **Safe but costly.** |
| Exchange syscall done, parent not synced | Both allocations fenced, the actual active allocation reconciled by bound inode identity, image still present. **Safe.** |
| Selection durable, before retirement | Retirement completes idempotently on restart (missing file is treated as removed, but the directory is still synced). **Safe.** |
| Retired, before the canonical mirror | Mirror completed from the terminal custody record. It must be idempotent per attempt (D4). **Safe.** |
| Pending credentials lost after selection with image gone | Bound in the pre-exchange proof, so loss is detected and readiness refused. The fallback is the ordinary archive. **Safe; the residual is availability.** |
| Stale custody record from an earlier attempt | Attempt ID mismatch refuses. |
| Resurrected non-terminal record after release | Contradicts the canonical terminal mirror and refuses. |
| Custody namespace deleted while the attempt is open | The journal (forward) or stage marker (recovery) still fences. Absence never settles an enrolled attempt. |
| Forged image without KMS access | Signature fails under the kit's public key. |
| Image presented to an older binary or ordinary intake | Rejected before import (separate magic and purpose; D4 test). |
| Operator rolls back custody and publication anchors together | Outside the trusted-operator boundary, which the proposal states, consistent with D4 §14.4. |

## 6. Negative acceptance cases to add in D4

Add these to the workplan, which already covers most of the 0.1 list:
- **Payload store contents:**
  - an orphan payload of a completed deletion → refuse;
  - an unreferenced live-unit object → not copied.
- **Snapshot:** an oracle computed outside the exported snapshot → refuse.
- **Fresh-cluster semantics:**
  - an xid8/LSN/commit-timestamp-dependent column → refuse;
  - an extension default version that differs on the stage → refuse;
  - a database- or role-level setting → captured or refuse.
- **Decisions without rows:** a void or disposition decision with no row at the cut → typed refusal, or an allowed recreation (R2-03).
- **Reader writes:** a superuser `transaction_read_only=off` write attempt during capture → detected by the oracle.
- **Second image** of the same attempt and cut → not admissible (R2-06).
- **Exchange placement:** stage on a different filesystem → refuse before the marker.
- **RLS and sealed-store role path** read as non-superuser on the stage.
- **Forward crash before selection** → no selection without revalidation through M3/M7.
- **Recovery private key** absent from the filesystem and the journal after capture.

## 7. Authority assumptions accepted

- Trusted-operator boundary over the host, KMS, custody namespace and journal (D4 §14.4).
- The kit public key as the signing root.
- Supervisor custody excludes older binaries (M8).
- The archives-only profile: no replica, WAL archiving or off-site log.
- The ordinary archive remains the sole source of the signing key.
- The original-in-place log is the sole latest-position authority.

None is widened beyond 0.13 except through the R2-01 choice.

## 8. Still owed to D4 qualification

- **Export completeness and rebinding:** R2-04, plus an enumeration of the 16 unidentified tables.
- **Capture mechanics:**
  - an oracle under the exported snapshot through the pinned private reader;
  - stop verification;
  - deployed KMS key export (F-SI-05);
  - sealed-store key coverage;
  - encryption-at-rest pipeline without spill;
  - signer helper access.
- **Interrupted states:** a forensic reader for every committed intermediate state (unchanged requirement).
- **Restore invariants:** zero-effect invariant and decision/row bijection (R2-03); mirror idempotency; the location of the adoption epoch.
- **Capacity:** reservation under §16.
- **Exchange and retirement:** two-sided exchange and retirement crash matrix.
- **Erased-unit test:** keys, payload references, plaintext columns, index entries and log-held text.
- **End to end:** real failed and corrected measured builds through publication.

## 9. Variants reasoned about

| Variant | Assessment |
|---|---|
| Publication stage under live protection + disposable scratch (R2-01 i) | **Recommended.** No new envelope or owner decision. |
| Per-allocation encryption of the live instance (0.2 as literally read) | Requires a steady-state unlock custodian and boot-time availability rules, and diverges from the forward path. Reject for the pilot. |
| Whole-root encrypted volume | Workable, but an M8 owner decision. |
| Verify the image by hashing the dump without loading it | Insufficient: does not prove loadability or result readability. 0.2's full load is correct. |
| Reuse the verification clone as the corrected stage | Extends scratch residency and mixes key classes. Reject. |
| `SERIALIZABLE READ ONLY DEFERRABLE` instead of repeatable read | Unnecessary under the writer fence. |
| Physical image + pre-capture scrub | Dominated by the logical choice for this profile. Keep it out. |

## 10. Realized evidence and limits

**Realized:** one disposable fixture (predecessor `314044e…`, reader `c3bdbce…`) shows logical representability of cut 15 with exact rows, sequence, timestamp, results, payloads and log.

**Not exercised:** encryption, signing, custody, roles/ACLs, private reader, stop verification, migration, restore record, credentials, exchange, retirement or crash durability.

**Not independently reviewed:** the 0.2 follow-up results and the F-SI-0x checks.

**My limits:** I ran nothing, verified no digests and saw excerpts only (§1). Findings touching D4 §§14.5/14.6, core A.3 and 0.13 M5/M6 are conditional.

**Requested disposition.** Revise to 0.3 by fixing R2-01 and R2-02. Fold in R2-05 through R2-07 as text clarifications and add the R2-08 disclosures. Then present it for the owner's single ratification with the 0.13 pre-write refusal maintained. No further pre-ratification evidence is needed.