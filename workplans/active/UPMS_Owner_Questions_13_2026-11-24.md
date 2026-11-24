# UPMS Owner Questions, Set 13: Increment 16a (24 November 2026)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

This set follows set 12 (`UPMS_Owner_Questions_12_2026-11-24.md`). Its questions stand.

## Where increment 16a stands

| Item | State |
| --- | --- |
| Scope | The remaining restore branches that need neither embeddings nor retrieval (Owner Questions 12 §9). No case closes at 16a (workplan §4.1). |
| Build | GPT-6.2 Sol in `.dev/wt16`, then five fix rounds against PostgreSQL. Two were product defects: a physical bundle's cut could lie beyond its archived WAL, a 15b writer defect; and restore migrated before PostgreSQL finished recovery. |
| Reviews | Round one: both NO-PASS (independent Claude F1 to F9; Astra A01 to A04). Round two: independent Claude PASS, Astra NO-PASS (crashed test-restore custody, a masked mutant). Round three: **both PASS**, conditional on the suite and mutants, at `b3fe206`. |
| Whole suite (Unix sockets) | 770 tests, OK, 1 skipped, at `84a2287`: `b3fe206` plus a test-fixture fix for the crashed test-restore custody test |
| Hand mutants (Unix) | **44 of 44 `c16a_` killed by their intended tests.** One kill was re-established after its fixture fix. |
| Branch | `upms-increment-16r` at `8e05a79`. It carries everything from 10a to 16a. |

The reviewers' conditions are met. The reviews, like those of 8 to 15, pass the implementation and the branches it exercises, not whole cases.


## 1. Restoring a backup taken before a redaction (SC-I16A-01)

**The case.**
1. Archive A holds an original record O.
2. Later, a redaction commits a replacement R that keeps some of O's bytes. The redaction's operation and decision survive in the recovery log.
3. Every newer copy of R is lost.
4. A is restored with a proven log.

**What the implementation does now (Claude's decision under D-147).**
- It reinstates O's deletion barrier from the log and purges O's payload before the instance opens, so **no redacted content is served**.
- It lists R as "missing since restore".
- The bytes R kept from O are therefore not available after the restore, although A held them inside O.

A test and a mutant now cover this branch.

**Why it needs you.** The accepted documents point different ways:
- core 6.29's T04: "retained spans survive only via the replacement";
- evidence BK-1 expects a missing post-cut replacement to be listed as missing;
- evidence X12 expects "the redaction's replacement and barrier are re-established";
- D4 §§14.1 and 14.4 keep only offsets for a redaction, and do not say how R's payload, key, language tags and provenance would be rebuilt from O.

Sol raised it as a SERIOUS CHALLENGE. Both reviewers sustained it:
- **Astra:** as a D3/D4 conflict;
- **the independent Claude reviewer:** as a D4/evidence clarification, between BK-1 and X12. It reads evidence Appendix B row C-14.1-7 as placing this trajectory under X12, not T04.

**The options:**
- **(a)** For a pre-redaction cut, the replacement is re-established as an identity listed missing since restore. D4 0.52 and evidence 1.54 reconcile BK-1 and X12 to say so. This is what the implementation does.
- **(b)** Deterministic re-derivation of R from O is required. D4 must then specify R's identity, frame, key, language tagging and provenance, and the implementation follows.

**Recommendation:** (a), recorded in D4 0.52 and evidence 1.54. It keeps the removed content safe and states the loss truthfully; (b) is a substantial new mechanism for a rare trajectory.

## 2. A replica disable while a restore waits for the off-site log (F9, increment 16a)

**The gap.** A restored instance that is closed pending the owner's continuity attestation cannot open while the off-site log endpoint is unreachable. D4 §14.2 lets the owner disable the replica during an outage, but the restore gate admits only `status`, `restore_acknowledge` and `restore_attest_continuity`. So the disable is not available.

**What the implementation does now.** It stays closed: safe, but the owner may wait for the endpoint to return. This is recorded as a limit.

**The question.** May a replica disable precede the attestation?

**Recommendation:** decide it in D4 0.52 together with set 12 question 1 (SC-I15A-01). Both concern what a disable presupposes about the local log.

## 3. Limits recorded in 16a (no decision needed unless you disagree)

- **One answer per continuity candidate (L-I16A-A04).** After `unknown`, a later `yes` for the same candidate is refused. The owner must move or remove the closed restored instance and restore into an empty destination. The moved directory holds decrypted keys and payloads and is **custody held by the owner**, outside UPMS's tracking.
- **Containment from a conflicting outcome has no exit (F8).** A scope contained because a stored outcome contradicts a logged decision stays contained. Its exit belongs with the manual log-conflict recovery of set 12 question 1.
- **The physical corruption route keeps the original (F2).** A physical restore over an instance that was not archived keeps the original directory as local custody, reported in status. Further replacements are refused until the owner removes it.
- **Startup fails closed on unsafe restore residue.** `upmsd` refuses to start if an abandoned staging or scratch directory cannot be removed safely, or if the scratch root's mode or owner is wrong. The operator must intervene (O1 of the round-three review).

## 4. What comes next (no decision needed)

- **16b** builds the rest of increment 16:
  - the command line;
  - resources;
  - the host check wired to `upmsd`;
  - the study machinery;
  - the egress-deny machinery;
  - the assembled closure, with Appendix B's reconciliation.
- **Its closure needs increments 10b and 11,** which still wait on your permission to download the embedding model and the pinned tokenizer (set 10, question 4).
- **The 16a branch is `upms-increment-16r`.** It carries everything from 10a to 16a; `upms-increment-16` holds 16a's first build and fixes, which `-16r` contains. Merging stays your decision (set 12, question 7). If you merge, merge `upms-increment-16r`.
