# UPMS Slice 1a-core Increment 13b Second Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), Opus 5.5, as the independent "(Claude)" reviewer of `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Second_Repairs.md`. That request's SHA-256, `29111c698756c89ac6728ac3cd3520a08aeca3b175d709c0f7888330a5c2d160`, is verified.
- **Harness:** Claude Code, read-only subagent.
  - I wrote, created, renamed and deleted no file, and ran no test or program that writes.
  - Tools used: `sha256sum`, `grep`, `sed`, and read-only `git -C .dev/wt13b log/status/diff`.
  - I read Astra's second review, as the coordinator permitted.
- **Date:** 23 November 2026.
- **Subject:** `.dev/wt13b`, branch `upms-increment-13b`, commit `8829449`, which follows `c5a1010`. The worktree is clean. The delta is 6 files, +116/−29.

## 2. Files and hashes checked

Every hash matches the request's table.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Repairs.md` | `db7a65ee573bc5cc4972e15e1304f071dd0afaf5869495494ba050fc414dfedf` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Repairs_Claude_Review.md` | `e8e7f79c19d222faa35ffe52814080d49a5de50736030c6303fbcdce289f5795` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Repairs_Astra_Review.md` | `ee527923e7f1ca2c39b9b445e881137adba3774ec393d065164517328eaf786a` |
| `.dev/runs/s13br2/brief.md` | `d2377dc1990386f459dfbf69d57b61d0034eaf3071da0679f96f7ccf173b5f79` |
| `.dev/runs/s13br2/report.md` | `93afc673b3acae7c23cc61d957aeb22db7a2278d16976791e4d8515a6ff2a3e1` |
| `.dev/runs/s13br2b/brief.md` | `0f40d4ed108cb8209921ddcc6e8a25d226c06fd1e9527d19cddb305507727382` |
| `.dev/runs/s13br2b/report.md` | `cc0c6ba01dac2d3c697ffac17390d6f78b5aa4ffe86ce5553d782e17ec0c4d30` |
| `.dev/wt13b/src/upms/README.md` | `e62ee856fc74c3339ef5dd2208e0f7d85788e5933867ccb3bee84ce1ccc44c90` |
| `.dev/wt13b/src/upms/history.py` | `456e725fc66525b71f33440d740f5929cc6ce429d99f1d06bc03e13e051d4bc2` |
| `.dev/wt13b/src/upms/lifecycle.py` | `601ea643d9384c7fac052f734b5cbb1f219f88e990cf61a38b0b96cfe27671ab` |
| `.dev/wt13b/tests/README.md` | `d6c572550074f94ff579b8239be17172c58cbdd4689501deb0e85916df3a096e` |
| `.dev/wt13b/tests/review_mutants.py` | `e67118f59cd954623e40e63a4eb5b1c8d26d045eac31309c0c1c1055b1c6b147` |
| `.dev/wt13b/tests/test_lifecycle.py` | `6872f3b185cc15f74d284c98c69635cdcc023ff3b332d9cb63dffc1cb9c9300a` |
| `.dev/wt13b/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |
| `.dev/wt13b/src/upms/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| `.dev/wt13b/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |

## 3. SERIOUS CHALLENGE

**I raise none.** SC-I13B-A01, V-12's restart oracle, stays with the owner.
- My disposition is unchanged: it is an evidence wording defect, not an implementation blocker.
- The fixture keeps both observation points:
  - before replay, neither half is committed and the stage survives;
  - after an ordinary restart, both halves are committed together and the stage is consumed.
- `c13b_redaction_split_transaction` supplies the genuine split-transaction negative case.

## 4. Disposition of my second-review findings

### N-1: repaired

**The code.** `lifecycle.py`, `Barrier.prepare`, adds `capture._quota(conn, scope, payload_bytes)` on the replacement branch only.
- **When it runs:** at step 1, inside the read-only validation transaction, after `_authorized` and `_current`. V-18's authorization-first order is therefore kept, and the check precedes staging and log admission.
- **How a refusal is kept:** `quota_exceeded` is in `committer.TERMINAL`, so the refusal is stored unlogged under its request identity (D4 §6.2).

**Does any write that adds bytes still escape the quota?** I traced every path that adds payload bytes:
- **Event replacement:** it counts `len(payload)`, which equals step 3's `raw`.
- **Rendering replacement:** it counts the rendered payload, as capture does for `add_rendering`.
- **Coordination replacement:** it counts `canonical.dumps` of the full document. That is exactly step 3's `payload_bytes`, now shared through `_coordination_document`.
- **Checkpoint replacement:** it counts prefix + suffix at the maximum bigint watermark, an upper bound on step 3's bytes.
- **Writes outside the quota:**
  - Retraction, suppression and the controls add no payload bytes, consistent with capture's own quota accounting.
  - Redaction copies are never larger than their originals.
  - Concurrent capture between step 1 and step 3 can overshoot by at most one admitted replacement. Logged operations are serialized by the operations lock. I-128 records this bound.
- **Entries completed at start-up:** step 3 runs without a new check, but those requests were already admitted at step 1.

**Can a barrier, a redaction or a retraction be refused at quota?**
- A redaction or a retraction cannot. The test applies both at full quota.
- A correction with a replacement can be refused. Under the reading Claude took, the correction barrier is still available through retraction.

**The test.** `test_C01_replacement_refused_unlogged_but_restrictions_apply_at_quota` checks, for an event, a coordination record and a checkpoint:
- `quota_exceeded`, returned again on an identical retry;
- `idempotency_conflict` when the arguments change;
- the log unchanged;
- three stored `void` results with no log position;
- redaction and retraction applied.

`c13b_barrier_quota` removes the step-1 check and would be killed.

The rendering-correction branch shares the same code path but is not exercised at quota. That is a limit, not a gap.

### N-2: repaired as stated

**The code.** `lifecycle.py`, `_publish`:
- For redaction, the copy inherits the original's `exposed_to_session_releases` edges.
- The redactor's exposure stays on the control, through `_control`.
- Corrections keep the corrector's edge.

**The test.** `test_T04_X23_…` redacts through the CLI an original written by a session, and asserts that the two exposure-edge sets are equal.
- Before the repair the copy had no edge at all. The test would have failed then, and `c13b_redaction_drops_original_exposure` would be killed now.
- The case in which a *session* redacts is not tested directly, but no code path adds the redactor's edge to a copy.

**The obligation for increment 14.** The ingestion-identity limit is recorded in I-131: a re-delivered source message must not re-capture removed bytes after the original's identity row is purged.

### N-3: repaired as stated, with a residual limit

**The code.** `history.py`, `_revisions` and `_body`:
- At `full`, rendering and control revisions carry `body: not_served_in_slice`.
- Checkpoints carry `refs: see get_evidence` beside their stripped document.

**The test.** `test_N3_full_history_marks_withheld_bodies_and_checkpoint_refs` checks both markers. It also checks that no `text` or `availability` appears for the withheld kinds, and that the reference lists are stripped. The two `c13b_history_omits_*` mutants would be killed.

**The residual** is stated as limit L-3 in §5.

## 5. New findings

**I have no blocking findings.** Three limits remain.

### L-1 (Low, limit): residual unmarked bodies in history

**Location:** `history.py`, `_revisions` and `_comparison`.
- At `full`, revisions of kinds `key_registry_entry`, `processing` and `release` carry no text and no marker. These are kinds from `0001_canonical.sql:215-217` that the owner can read, for example `get_history{logical_id: <a release id>, detail: "full"}`.
- At `excerpt`, a checkpoint correction's comparison strips the reference lists without a marker.
- Neither releases unqualified content. Both are silent omissions of the same class as N-3.

**Repair:** mark every kind other than event and coordination with `body: not_served_in_slice`, and add `refs: see get_evidence` to checkpoint comparison sides. Alternatively, scope HIST-1's `full` claim to events, checkpoints, coordination records, renderings and controls.

### L-2 (Low, limit): correction of a rendering is not exercised at quota

**Location:** `tests/test_lifecycle.py`, the `QuotaBarrier` test.

The branch shares the single step-1 check that the other three cases kill. Adding a rendering case would complete the coverage.

### L-3 (limit, already recorded): the step-1-to-step-3 overshoot

The overshoot is at most one replacement, and the test leaves it unmeasured. The bound and its referral to D4 §16 are stated correctly in I-128.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-124 | **Accepted.** It should add L-1's residual kinds, or the scoped claim. |
| I-128 | **Accepted.** The step-1 admission, the exemptions, the overshoot bound, the `capture_rejected → schema` step-3 mapping and the §16 referral are all stated correctly. |
| I-131 | **Accepted.** It states the exposure inheritance and the ingestion-identity obligation for increment 14. |
| I-122, I-123, I-125 to I-127, I-129, I-130 | **Unchanged since round two, and accepted as dispositioned there.** I-127 accurately records that SC-I13B-A01 is with the owner. |

## Decision: **PASS** for increment 13b within its stated scope

**Conditions:** the full suite, the Unix run (`SocketBarrier`'s T02 (c) and (d)) and every `c13b_` mutant being killed by its intended test.

**What I checked:**
1. **N-1's admission paths.**
   - The four replacement kinds are each sized to their step-3 bytes, or bounded above them.
   - The check is ordered after authorization and revision checks and before staging and the log.
   - Refusal is terminal, stored and unlogged.
   - Redaction and retraction proceed at quota.
2. **N-2:** the edge inheritance and its test discriminate.
3. **N-3:** the markers and their tests.
4. **Regression.**
   - `_replacement` now returns a pair, and its only caller, `prepare`, uses it.
   - Coordination document construction is shared between step 1 and step 3.
   - The checkpoint validation at step 1 still runs.
   - In history, decision fields still attach only where text is released, and their support is still accounted.
   - The quota test's fix round changed only the test's operation name, `correction`. That matches the committer's stored operation.
5. **The mutant definitions.** The four changed or added `c13b_` mutants each target their intended assertion.

### For the owner: what your rulings alone decide

**No implementation blocker remains other than SC-I13B-A01 and the D4 §16 reading.**
- **SC-I13B-A01:** an evidence-wording ruling on V-12. It needs no code change.
- **The §16 reading:** if you rule, as Astra reads core §8.6, that correction replacement bytes are exempt from the scope quota, two things are needed:
  - removing the step-1 check, a one-line code change with its test and mutant;
  - a D4 §16 bound on barrier content. Without one, repeated corrections are unbounded, as in round two's N-1 counterexample.

  If you rule as Claude did, nothing further is needed.

## Closing answers

1. **Material findings.** None blocking. N-1, N-2 and N-3 are repaired. L-1 to L-3 are limits.
2. **Realized results.** I produced, ran and reproduced none. I reviewed the reported results as documents only:
   - 194 PostgreSQL tests, OK, 5 skipped;
   - 112 offline tests;
   - the anchor preflight, "547 mutant definitions, 0 invalid anchors".

   **Null envelope:** a static review of the `c5a1010..8829449` delta and its context, against core 6.29 §8.6 and D4 §§6.2, 10.8, 13.3 and 16. Not examined:
   - live PostgreSQL behavior;
   - concurrent-capture overshoot;
   - the Unix branches;
   - the full suite;
   - mutant execution;
   - the disk reserve, which is unbuilt.
3. **Variants.** I evaluated none. The two readings of core §8.6 are the owner's to decide, and I selected nothing on results.
4. **Recorded tensions against D1 and D2.** This round relies on no new D1 or D2 authority. The searches of rounds one and two stand:
   - D1 1.22 for F-3b, F-31 and lifecycle terms;
   - D2 1.11 for lifecycle terms;
   - Astra's D1 1.22 tension table;
   - `history/SEMANTIC_EVOLUTION.md`, including D-83.

   I found no recorded tension defeating these uses. GitHub issues and owner conversations were not reached.
