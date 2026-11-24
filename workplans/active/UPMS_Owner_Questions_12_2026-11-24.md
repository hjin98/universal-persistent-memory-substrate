# UPMS Owner Questions, Set 12: Increments 14b, 15a and 15b (24 November 2026)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

This set follows set 11 (`UPMS_Owner_Questions_11_2026-11-23.md`). Its eleven questions stand. In particular, question 9 (SC-I14AR-C01) is still the reason no deletion reaches `complete` while archiving continues. 14b keeps that behavior and localizes it, as the reviewers confirmed.

## Where the three increments stand

| Increment | Reviews (latest round) | Suite | Unix sockets | Hand mutants (Unix) |
| --- | --- | --- | --- | --- |
| 14b, deletion and key destruction remainder | Independent Claude PASS and Astra PASS (round three, `..._14b_Second_Repairs_*_Review.md`) | 663 tests (TCP) | 434 tests in the affected modules | 41 of 41 `c14b_` killed by their intended tests |
| 15a, the replica's core | Independent Claude PASS and Astra PASS at `6a8e975` (round two, `..._15a_Repairs_*_Review.md`) | 693 tests (TCP) | 255 tests in the affected modules | 27 of 27 `c15a_`: 25 at first, the other 2 after Sol strengthened their tests (`bc1bedc`) |
| 15b, the replica's other branches | Independent Claude PASS and Astra PASS at `2802065` (round five, `..._15b_Fourth_Repairs_*_Review.md`) | 729 tests, the whole suite over Unix sockets, as the mutant run's control at `a125ded` | 729 tests, OK with 1 skipped, at the final tip `b379a29`, which carries 15a's strengthened tests; both strengthened 15a mutants are killed there too (`621b508`) | 44 of 44 `c15b_` |

All three are conditional PASSes within their stated scopes, and their conditions are now met: the outstanding Unix runs and mutant kills are in the table. `a125ded` is Claude's fixture fix after the round-five reviews: two tests shared directories and collided under Unix sockets. It changes tests only.

No case closes at these increments (workplan §4.1): each review passes the implementation and the branches it exercised. Contract cases close at increment 16 on the assembled build.


## 1. When an outage disable of the replica may be accepted (SC-I15A-01, increment 15a)

**The question.**
- **Archive mode.** The replica is not the pilot's mode: profile §3.5 binds archive mode, so this question affects only the optional replica.
- **The rules in play.** D4 §14.5 accepts "disabling the replica … during an outage". D4 §14.2 decides a torn local log tail at start "before serving": the tail is discarded if the off-site log copy lacks that position, and is replaced from it otherwise.
- **The case.** If the local tail is torn or missing and the off-site copy is unreachable, the writer cannot tell whether the copy already holds the next position. That position might hold an acknowledged deletion. So it cannot safely append a disable.

Sol raised this as a SERIOUS CHALLENGE. The reviewers differ:
- **The independent Claude reviewer:** not a contradiction. §14.2's start-up rule governs, so failing closed is the only conforming behavior. The outage disable applies to a running instance whose chain head is known.
- **Astra:** a D4 ambiguity in the fault envelope, for the owner to settle.

**What the implementation does now (D-147, Claude's decision).**
- **Fail closed.** With a missing or torn local tail and the copy unreachable, `upmsd` does not start until the copy returns or a §14.4 restore.
- **Limit.** A local log cut cleanly after an entry held only off-site can pass the start guard, and the conflict then stops service on re-enable.
  - **Operator volume rollback:** outside the trust assumption of §14.4 step 2.
  - **The same cut from accidental media damage:** not covered by that exclusion, as Astra notes (F-15AR2-A01). It remains a declared combined-fault limit, since the guard cannot prove the cut absent.

  This is the fault envelope the question asks you to settle.

**Recommendation:** a D4 0.52 sentence in §14.5: "the outage disable presupposes a complete local log, with no missing or torn tail; reconciliation with the log copy is not required while the writer's own log is intact. Otherwise the instance stays closed until the log copy returns or a §14.4 restore." (The first wording, "complete, reconciled", would have forbidden the control-only disable the implementation and its test accept; corrected after the 15a round-two review, N-2.)

## 2. Key destruction and completion under continuous physical backups (SC-I15B-01, increment 15b; extends set 11 question 9)

**The gap.** This is set 11 question 9 (SC-I14AR-C01) in its physical-backup form. In `replica` mode D4 §14.3 requires daily base backups and continuous WAL archiving. Every base and WAL segment taken while a key is `destroy_pending` copies its wrapped form, so under §15's "destroyed when the last backup holding it rotates" the key is never destroyed while backups continue. Both reviewers sustain it as a D4 tension.

**What the implementation does now (D-147, Claude's decision).** The copy inventory lists conservatively every copy that may hold a unit's bytes or wrapped key. A physical base or WAL segment can carry historical tuple bytes, not yet vacuumed, from before its cut (Astra, F-15B-A04). It is therefore treated as holding everything created before it. The consequences in `replica` mode with physical backups:
- no key is destroyed;
- no deletion reaches `complete`;
- a completed deletion is shown as `purged_live` again after the next base.

This is safe, and no erasure is claimed. The pilot's archive mode is unaffected beyond set 11 question 9.

**What a resolution needs** (the independent reviewer's points):
- **Where pending wraps live.** Set 11 question 9's option (a) resolves the physical form only if pending wrapped forms live outside the PostgreSQL cluster whose bases and WAL are shipped.
- **A real bound.** Any resolution needs a real bound on what bytes a physical copy, and indeed the live cluster before vacuum, can contain.

**Recommendation:** decide both forms together in D4 0.52. Pending wrapped keys live in a store that is neither archived nor in the shipped cluster. The destruction predicate concerns copies of that store plus a stated containment bound for physical copies, with the live-cluster residue recorded as a limit ("erasure not claimed").

## 3. The scope-key rotation interval (increment 14b)

**The gap.** No ratified document gives a cadence for scope-key rotation.

**The default.** 14b uses 365 days, as an implementer's default (reading I-149).

**Recommendation:** propose it as a D4 §22 initial default in D4 0.52.

## 4. Restore-wide holds (increment 14b)

**The gap.** Core 6.29 blocks deletion completion and key destruction only "for content that existed before the restore". The implementation instead holds every later deletion, and all key destruction, while any restore residual or unresolved copy is open. This is conservative: it delays, and never claims an erasure falsely.

**What the implementation does now.** The hold is stated as a limit (I-154), with filtering by unit creation owed.

**Recommendation:** accept as a limit for the pilot. Filtering is to be built before Gate 1a-core's deletion evidence closes.

## 5. An attested failed copy and a stated retention (increment 14b, N-3)

**The gap.** The owner may attest a `failed` archive copy that may still exist, which is core §12.7's exit for a copy UPMS cannot verify. On a reachable remote target with a stated retention, that attestation bypasses the retention-based exit the copy would otherwise reach.

**Recommendation:** accept as a limit. The attestation is the owner's own act, and no erasure is claimed without it.

## 6. The replica's commit-lock cost before any deployment (increment 15b, F-I15B-C02)

**The gap.** In `replica` mode, work proportional to the store runs under the commit lock, which blocks every commit while it runs:
- the mirror currency check, every second;
- WAL shipment;
- the daily base and payload snapshots.

At pilot size that would exceed core §14.2's 2 s acknowledgement target, which P-10 measures.

**What the implementation does now.** It is stated as a limit that must be repaired before P-10 or any replica deployment. The pilot binds archive mode, so it is unaffected.

**A second limit of the same kind (R5-1, Low, liveness only).** When a deletion's purge retires the keys of result records that cite the deleted unit, a residual attestation for that deletion releases the unit's key but not those result keys. They stay held while the lost secondary cannot be rescanned. Nothing unsafe follows, since inventory and destruction agree by both holding. While WAL archiving continues, SC-I15B-01 holds these keys anyway. Claude recorded it as a limit under D-147, to be repaired with C02.

**Recommendation:** none needed now. If you later choose to deploy the replica, its increment must repair both first.

## 7. Merging the increment branches (extends set 11 question 10)

**The state.** `upms-increment-15b` now carries the content of every increment from 10a to 15b, in one line of history:
- 10a's round-three test;
- 12;
- 13a and 13b;
- 14a, with its mutant-closure tests carried forward as cherry-picks;
- 14b;
- 15a and 15b.

The branch tips `upms-increment-12`, `-14a`, `-14b` and `-15` (15a) hold a few later commits, mutant records and test fixes, whose content is carried into 15b as cherry-picks, so those tips are not ancestors of 15b.

Nothing has been merged into the working branch `upms-candidate-6-d1-formulation`. That stays your decision.

**Recommendation:** when you are ready, merge `upms-increment-15b` into the working branch. A merge, not a rebase, keeps each increment's reviewed commits. The individual branches can then be retired.

## 8. An evidence note: two 13b barrier tests had never run on this host (no decision needed)

The SocketBarrier tests, 13b's T02 (c) and (d) for X15, required `os.pidfd_open` to run. This host's Python lacks it, although the product uses the kernel-bound `SO_PEERPIDFD`, which works here. So they had never executed until Claude fixed the skip probe on 24 November (`afd13bd`).

Once running, T02 (c) showed a race in its own polling. Sol repaired it (`75a14a5`), and both tests now pass.

13b's PASSes rested in part on this unexecuted evidence. Its mutants `c13b_wait_for_sending` and `c13b_uncertain_nonblocking` are now killed over Unix sockets.

## 9. What comes next (no decision needed)

- **Increment 16a,** started on 24 November: the remaining restore branches that need neither embeddings nor retrieval. Claude split increment 16 under D-147:
  - **16a:** the assembled restore paths, BK-3's owner continuity command, site and node loss (T13 (d), (f), (g), X18), a physical recovery cut as a restore source, restore over a live instance, step 4's coverage lines and step 5's tiers, the corruption branch, §14.7 over a live instance, and the restore-scoped holds (I-154, I-155);
  - **16b:** the command line, resources, the host check wired to `upmsd`, the study machinery, the egress-deny machinery, and the assembled closure with Appendix B's reconciliation.
- **No case closes at 16a.** Contract cases close at 16b, on the assembled build.
- **10b and 11 still wait on your permission to download** the embedding model and the pinned tokenizer (set 10). 16b's closure needs them.
