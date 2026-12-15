# Independent D3 delta review: UPMS 16c recovery image, proposal 0.3

**Reviewer:** Claude Opus 5.5, fresh tool-free context. I ran nothing, recomputed no digests and reviewed only the supplied excerpts. That supports a delta review, not a re-review of the whole 0.2 packet.
**Candidate:** `UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md` · SHA-256 `024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661`. This is the supplied value; I did not recompute it.
**Scope:** Whether this exact text can be presented for owner D3 ratification while the 0.13 pre-write refusal stays in force. This review is not ratification, D4 acceptance or implementation acceptance.

## Disposition

**PASS: the exact 0.3 can be presented for ratification.** The pre-write refusal stays the default until D4 qualification.

- **R2-01 and R2-02 are closed at design level.**
- **R2-03 through R2-08 introduce no contradiction that weakens safety.**
- **Two literal-reading tensions remain (N3-01, N3-02).** Both fail closed. Each can be settled by a one-line interpretation note recorded with the ratification. Neither needs a new candidate.
- **Three items are D4 qualification or owner disclosure (N3-03 to N3-05).** None is a D3 blocker.

## R2-01 retest: live protection, unlock parity and scratch/copy accounting

**Closed.**

**Exchange-path parity holds.** The corrected publication allocation sits on the instance-root filesystem under the private-stage marker. It has the original instance's existing at-rest and filesystem protections from first data. It keeps the same host-managed unlock and restart behaviour after exchange, and the path refuses if that cannot be reproduced. So the forward and corrected paths now end in the same envelope. There is no new live-storage key or boot authority, which the M8 row confirms.

**The plausible counterexample is a refusal, not a hole.** Take per-directory filesystem encryption with mismatched policies: the exchange would fail with a cross-device error. The refusal clause and the Stage 1 "qualified supported filesystem/encryption" requirement cover this.

**Scratch is properly separated:**
- The verification clone, diagnostics and decompression spill use separately encrypted scratch with disposable keys.
- The image, recovery and scratch keys never unlock the live allocation.

**Accounting is consistent across the text:**
- registration before any recoverable bytes land, "including staging";
- subordinate custody entries for temporary, stage, forensic and retained copies;
- verified removal of scratch paths, with parent-directory durability;
- an explicit refusal to treat loss of a disposable key as disposal ("neither per-unit cryptographic erasure nor disposal from losing the DEK pointer").

A failed plaintext stage is registered before data and kept under copy custody, and this is disclosed to the owner.

## R2-02 retest: database, payload selection and log erasure boundaries

**Closed.** The "by construction" claim is gone.

- **Database exclusions** (pages, free space, physical indexes, TOAST remnants, WAL) are stated as format exclusions.
- **Payloads** are an explicit manifest derived from the frozen cut. It covers untombstoned references with live keys, binds each object by ID and digest, and enumerates the store against the manifest:
  - a missing, mismatched or ambiguous required object fails;
  - a proven unreferenced live-unit object is excluded;
  - a tombstoned, destroyed or unresolved object refuses capture.
- **The log** is the exact authenticated original, admitted only after its erasure state is verified, including log-held objection text. Substitute or redacted logs are forbidden, and the image never becomes the latest-position authority.

Stage 2 tests now exercise an orphan already-deleted payload, an unreferenced live object and erased log-held text. The fixture did not exercise any of these, and the proposal says so.

## R2-03 to R2-08: contradiction check

**Absent terminal-decision rows.** The refusal is applied consistently in four places:
- capture (rule 2, "unresolved log entry … blocks the first write");
- the pre-write coherence check;
- corrected recovery ("refuses a decision whose required row is absent, including a void");
- Stage 2 ("terminal void without a row").

Because the fence keeps the log head at the cut, no void without a row can arise between capture and recovery. Excluding row recreation therefore never forces a refusal mid-recovery: any refusal happens before the first write and falls back to 0.13. This is safe. Its cost is admission, which is N3-04.

**Binding the image before the first write is consistent.**
- The synced `migration_started` record pins one ciphertext/manifest pair, and other images are residue.
- Owner unlock and a disposable-stage re-proof of the oracle precede that record.
- On relaunch, the cut, timestamp and oracle are re-read read-only before the first write.
- A forward crash before selection goes to the M3 witness or M7, never to inference.

**Restart without the image after durable selection is consistent.**
1. Selection follows a verified exchange plus directory sync.
2. It is irrevocable and sealed before recovery bytes are removed or credentials published.
3. Restart revalidates from the durable proof and the selected allocation's own state, and can finish after retirement.
4. An unselected state cannot consume retirement as evidence of publication.

The 0.13 change table (M3/M4 gate, M7 publication-completion row) agrees.

**R2-05 to R2-08** are reflected in the text: clause substitutions, journal binding, signature-scope and recovery-key wording, and the owner disclosures.

## Residual items (not D3 blockers)

**N3-01 · editorial, fails closed.** The sentence "Only the admitted corrected stage may persist plaintext files" read literally covers too much. On a plaintext original it would also forbid:
- the forward migration's writes to the original allocation;
- the retained original.

The intent, new allocations created by this lifecycle, is clear from the surrounding text. The strict reading only causes refusal. **Smallest repair:** record the reading "among allocations created by this attempt" with the ratification, then fix the text in D4.

**N3-02 · editorial, fails closed.** "Recording custody must not advance the canonical or log cut" sits next to the post-selection canonical mirror, which is a canonical write. The text keeps these apart: no-write abandonment uses a read-only projection, and the mirror occurs after selection and retirement. Read as freeze-period scope, the two are consistent. A literal reading would hold the gate closed. **Smallest repair:** add the qualifier "during the freeze" in the same interpretation note.

**N3-03 · D4 and owner disclosure.** Payload residue of a tombstoned unit refuses capture, and erasure of log-held text must be verified complete. Purging is itself a writer that the freeze excludes. So any deletion still in `purging` or `purge_failed` that touches payloads or log text blocks the image path, and the fallback is the 0.13 refusal.

D4 should:
- make "no pending payload or log purge" an explicit pre-freeze admission check;
- assert that the allowed "qualified purge of tombstoned residue" is expected to be empty for payloads at recovery, and treat a non-empty purge as an admission inconsistency (refuse) rather than silently cleaning.

**N3-04 · D4 qualification.** The absent-row refusal may make zero real profiles admissible. Before the path is described as usable, D4 must measure the pilot instance's log against its rows.

**N3-05 · recommended owner disclosure.** After durable selection and image retirement, a post-release failure has only the ordinary archive as a fallback. That archive comes with its observed predecessor-replay losses, until a new verified ordinary archive exists at the new version. This is an availability and fidelity window, not a safety defect. Recommend disclosing it and taking a new archive promptly after release.

## Evidence limits preserved

- **Logical fixture:** representation evidence only. It ran one disposable fixture with ownership and ACLs excluded. It did not exercise payload object selection or log erasure checks, and had no large objects, deployed sealed store, custody protocol, serving or credential setup.
- **Unevidenced mechanisms:** the stopped-image and restricted-reader checks were local only. No evidence exists for exchange parity, scratch encryption, the custody record, selection or retirement crash behaviour, or the signer and recovery-key handling.
- **Still owed to D4:** everything in the prior §8 list and in R2-04, plus N3-01 to N3-04.
- **Author approval:** Codex's own approval is neither independent review nor ratification.

**Requested owner action, if accepted:** ratify the exact 0.3 design, with the N3-01/N3-02 interpretation note and, at the owner's discretion, the N3-03 and N3-05 disclosures. D4 reconcretization and increment acceptance remain separate.