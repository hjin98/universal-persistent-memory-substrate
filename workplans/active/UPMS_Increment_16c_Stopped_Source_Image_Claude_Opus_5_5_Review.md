# UPMS 16c stopped-source image: independent feasibility review

**Reviewer:** Claude Opus 5.5 · 14 December 2026 · tool-free. I ran nothing and recomputed no hashes. All supplied text was treated as data.

**Scope:** Bounded technical feasibility of the two stopped-image runs. This is not ratification, production qualification, recovery-source approval or 16c acceptance.

## Input digests

These are the digests as supplied. I did not recompute them.

| Digest (SHA-256) | Input |
|---|---|
| `0a1a0cc3110dbcf774d5bb4558806b949de42b7e1e3d13ff9cb1af45ea2db743` | feasibility.md |
| `bef806a1c826c37aac3d9f390775a16c178105b3a4d075ab600351f1a67a9bf3` | disposition-0.13.md |
| `55c5b566087e00ea52892fff24d701ceb14ec77da61ad77ef7ccd5e8c4163c3f` | probe.sh |
| `4567219193f8434bd28c12fdba3d9cc2c588bfdc02d3ce553a23f4408ceec1c5` | probe-full-original.py |
| `1dc37e5f20005b1d8d2b57778f3a446deefe7b8d724c70d74239bb1f6f111e25` | probe.py |
| `94987fbfe775abf184a93090a694536401d0ccbc5809c6de84b0609b85cddaa6` | probe.log |
| `4f5b5dd8c0b72d0a67275c609567bf997ce2916f0db33cf525fded5199491f3a` | probe-data-keys.log |
| `a50d97c81604e048081a2c45ced12c36a7bdb47d934d1d97058f456f1aec7410` | D3-6.34-excerpts.md |
| `e33c00ffd39902fa9478f7b1b97097802bc22f4dd3df96d6bba78cc4edf769b7` | D4-0.77-excerpts.md |

**Internal consistency:**
- probe.log prints probe.sh as `55c5…` and the script as `4567…`, which matches probe-full-original.py.
- probe-data-keys.log prints `55c5…` and `1dc3…`.
- Both logs name candidate `c3bdbce…`, the declared staged reader.
- The feasibility table's contract 0.13 hash (`720ce1…`) matches the disposition's 0.13 proposal.
- I cannot check that the excerpt files faithfully reproduce core 6.34 (`bb4b44…`) or D4 0.77 (`508e04…`). Only the excerpts were supplied.

## Overall assessment

The narrow claim survives: **a cleanly stopped, same-host file image of this fixture carries the post-cut values that ordinary archive replay lost in 0.13.** Those values are the three sealed `archive_copy` results, their wrapped keys, the later permission revision and the direct capture. A separate clone reproduced them under the candidate reader.

I found no plausible false positive for that representability claim within the fixture. Several stated controls and isolation properties are weaker than the wording suggests, though. One claim mixes two different refusal gates. Details follow.

## Material findings

**F-SI-01: All four admission controls fire at one gate, the trusted whole-tree digest.**
`verify_image` compares `tree(path)` to `reference["tree"]` before anything else, and each mutation in `check_controls` is asserted to fail with `snapshot_binding_mismatch`. So the following four refusals all show only that SHA-256 detects byte changes against a reference the harness wrote itself:
- the "invalid control file" mutation
- the missing payload
- the missing key store
- the "shorter but authentic" log

These semantic gates were never exercised in isolation:
- `require_stopped` on the stage (unclean shutdown, system-identifier mismatch)
- the log frame count and head check in `check()`
- any latest-position reasoning

The stale-authentic-log control in particular shows nothing about how a design would detect a rolled-back log without a trusted reference. That is the very property the feasibility text concedes it lacks. The feasibility wording "refused … a shorter but authentic log" is accurate but should say *by reference digest only*.

**F-SI-02: The image's log cannot be a latest-position witness under current D4 rules.**
D4 §14.4 step 2 says: "A log restored from a copy of the volume is not a witness." The image log is exactly such a copy. Its authentication uses a log key held inside the same image, so it proves internal consistency only. Under today's rules, any image restore is either unproven (owner acknowledgment, containment) or must rely on the retained original live log in place. This matters for classification below.

**F-SI-03: The read-only isolation is advisory, not enforced.**
- `default_transaction_read_only=on` is a session default. Any session can override it.
- Peer authentication as `getpass.getuser()` almost certainly connects as the cluster's bootstrap superuser.
- `pg_is_in_recovery()` is false, so the cluster is a writable primary.

Separately, `migrate.serve(dsn)` runs after `db_observations`, and nothing re-digests the stage afterward. Only `IMAGE` is re-checked. The claim "stage performed neither migration nor restore finalization" therefore rests on the refusal path and the read-only default. No post-refusal observation backs it.

This is not a false positive for representability. It is an unverified isolation claim, and it matters because the 0.13 history concerns intents written before refusal.

**F-SI-04: The "current build refused schema 44" control is not the 0.13 recovery-profile refusal.**
The probe asserts `reason == "migration_pending"` from `migrate.serve`. That is the ordinary daemon registry gate. The disposition's tested gate is `schema_unsupported{reason=recovery_profile_unavailable}` on the upgrade path, implemented at `bfa6d46`.

The packet does not state how `c3bdbce` relates to `bfa6d46`. The feasibility sentence "The 0.13 refusal remains the tested gate" is true by reference to the 0.13 evidence, not this probe.

**F-SI-05: The recovery-log key's presence in the image is harness-made.**
`capture()` calls `source.kms.put_secret(restore.LOG_KEY_SECRET, LOG_KEY)` using a test constant, and does so in both modes. The request key used to open results is also derived from it (`derive_request_key(log_key)`).

If the predecessor does not normally hold the log key in that store, both runs prove readability of a key store whose composition a production capture would not find. Provenance of the log key in a real schema-44 instance is unestablished.

**F-SI-06: Key omission is verified only negatively, for two named secrets.**
The data-only store is checked for the absence of `SERVER_KEY_SECRET` and `SIGNING_SECRET`. Its full contents are not enumerated. Whatever `export_scope_keys(refs)` carries beyond the referenced scope keys is unknown, as are any other secrets: sealed-store keys, archive recovery material, replica or channel keys. "Exported the fixture's referenced scope wrapping keys and the recovery-log key" is plausible but not shown to be exhaustive or minimal.

**F-SI-07: The semantic oracle has bounded coverage.**
These limits are mostly acknowledged. Byte-identity of the PostgreSQL directory makes them limits rather than false positives.

- Row digests cover only base tables in `canonical`, `upms_meta` and `upms_migration`. Any other schema is excluded, including a separately keyed sealed store if it lives elsewhere (core §14.3). Sequences are also excluded, which matters for identity allocation and the no-reuse rule in core §12.4.
- "Ten matching complete results": completeness (`sealed`, `missing_since_restore IS NULL`, wrapped key present) is asserted only for the three `archive_copy` results. The other seven are matched by digest, so a shared degraded form would also match.
- `payloads` is keyed by unit, so two events on one unit would collapse.
- Nothing asserts that the post-archive permission revision and the direct capture are present by identity. Their presence is implied, because the reference was taken after both committed, but it is not separately witnessed. Neither is the claim that they are absent from the log or archive path ("representation outside the recovery log").

**F-SI-08: Reproducibility and binding gaps (minor).**
- `probe.sh` checks `git diff` on `src` and `tests`, but untracked files under `src` would not be detected and could shadow modules.
- `HEAD` is printed but not asserted to equal `c3bdbce`.
- The bound full-key run used `4567…`. The documented reproduction command now runs `1dc3…` in either mode. Full-mode behaviour is a superset (two extra presence asserts), but the bound full run cannot be reproduced from the current file.

**What holds:**
- The running-source refusal is real. `pg_ctl status` is non-3 on a live cluster.
- Clean-stop verification via `pg_controldata` is sound for this fixture.
- Stability of the copy is shown: the source trees are equal before and after the copy.
- The stage is a distinct copy. `samestat` is checked only on `pg_control`, but `copytree` does not hardlink.
- `pg_checksums` passed.
- Cross-version reads matched. The predecessor reader produced the reference and the candidate reader matched it, which is a slightly stronger result than claimed.

## Classification: D3 decision vs D4 specification/qualification

**Needs a D3 (core / owner) decision before any D4 work:**
1. **Copy class.** Is a local, key-bearing pre-upgrade image a new protection method alongside the §12.7 archive and replica, or an instance of D4's existing corruption-restore base backup? My recommendation is a new class. It holds plaintext key material locally, which neither the archive model (keys wrapped under the owner's recovery key, unreadable by UPMS unattended) nor the replica model covers.
2. **Deletion accounting.** The image must appear in §12.4 `purged_live`, `managed_complete` and `complete` accounting, and in §12.7 copy and rotation policy. A decision is needed on its allowed lifetime and on whether its existence blocks `complete`.
3. **Latest-position proof.** Given F-SI-02, decide whether "image plus original live log retained in place, head equal" is an admissible witness, or whether image restores are always unproven and need owner acknowledgment. This touches the core §12.4 restore-honesty promise.
4. **Server key and credential disposition.** D4 §14.7 offers two options: keep credentials (KMS state of cut restored) or replace them under kit authorization. The image has no kit. Decide which applies and what authorizes replacement.
5. **Restore vs rollback semantics.** Decide whether using the image is a restore (restore record, log application) or a §9.6 migration rollback. Also decide whether the writer freeze from capture through exchange is mandatory, which would guarantee no barrier or deletion falls after the cut. This sets the availability cost.
6. **Ownership and relation to existing duties.** Decide which role captures, retains and retires the image, and confirm it is additive to, not a substitute for, the owner-approved archive and the failed-source forensic guard.

**D4 specification and qualification (after the D3 choices):**
- **Quiescence protocol** across PostgreSQL, the payload store, the KMS and the log writer. Bind the held cut by system identifier, data-directory identity, checkpoint and timeline, and canonical and log positions.
- **Image manifest.** Authenticate it under a key outside the image, with durable publication (fsync, atomic rename) and verification before any write.
- **Supported PostgreSQL envelope.** Cover tablespaces, a `pg_wal` symlink, checksums off, encryption at rest and versions. Explicitly refuse everything else.
- **Enforced stage isolation.** Use a non-superuser role or hard read-only mode, with post-use re-digest of the stage, including after the refusal path.
- **Key export.** Specify an exhaustive, positively enumerated key set and a qualifying KMS export path. Establish log-key provenance (F-SI-05).
- **Exhaustive validator**, per the F-CL13-07 requirement. Cover every result's completeness, every payload, the sealed store, sequences and all UPMS schemas, plus separately controlled suffix variants.
- **Fault variants.** Cover a torn copy, in-flight writes, an unclean stop, a missing component, ENOSPC and a crash at each step.
- **Restart-safe exchange** with the retained original, the restore record and log handling.
- **Encryption, custody and verifiable retirement** of the image, and access records for restore access (A.3 M4).

## Next evidence (in order)

1. **Isolate each semantic gate.** Rerun the controls against a reference regenerated for each mutated image, or with the tree gate bypassed. This shows that `require_stopped`, the system-identifier check and the log head check each refuse on their own. Add a crash-copy (unclean) image and a foreign-cluster image.
2. **Verify the stage after refusal.** Re-digest the stage after `migrate.serve`. Assert no `restore_state` or migration-intent rows. Repeat as a non-superuser or with a hard read-only start.
3. **Exercise the real upgrade refusal on the stage** (the `recovery_profile_unavailable` path) and bind the `c3bdbce`/`bfa6d46` relationship.
4. **Witness the post-cut writes by identity.** Assert the post-archive permission revision and direct capture by identity in the stage. Show, on the same fixture, that 0.13 archive replay lacks them, giving a paired positive and negative witness.
5. **Enumerate the data-only key store** fully and document log-key provenance in an unmodified predecessor instance.
6. **Extend the validator** to all schemas, sequences, sealed-store reads and completeness of all ten results.
7. **Rebind the full-key run** under `1dc3…`. Harden `probe.sh` against untracked files and assert `HEAD`.

None of this evidence would by itself authorize deployment or acceptance of the image as a recovery source. That remains with the product owner after the D3 decisions above.