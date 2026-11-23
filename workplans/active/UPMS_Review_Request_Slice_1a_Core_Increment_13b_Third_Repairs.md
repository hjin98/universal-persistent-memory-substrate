# UPMS Review Request: Slice 1a-core Increment 13b, Third Repairs (Delta Review)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the fourth round of increment 13b's two reviews, read-only

**Please review the third repairs of increment 13b against your third review, and decide as stated in §4.** This is a delta review. The third-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Second_Repairs.md`.

## 1. What happened

**The third reviews:**
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Claude_Review.md`: **PASS**, conditional, with limits L-1 to L-3.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Astra_Review.md`: **NO-PASS**.
  - **F-I13B-R2-A01:** during a log-copy outage, pending corrections each passed the quota check against the same headroom, beyond the stated one-replacement bound.
  - **R2-A02, nonblocking:** the checkpoint marker named a route that does not return the lists.

SC-I13B-A01 and the D4 §16 reading stay with the owner.

**The repairs.** Sol made them from `.dev/runs/s13br3/brief.md`:
1. **R2-A01:**
   - correction stages reserve their payload bytes in the staging table (migration 0015);
   - the shared quota check, used by capture and by corrections, counts those reservations;
   - publication or expiry releases them;
   - redaction and retraction stay exempt.

   The outage fixture admits one of three replacements and checks usage after replay, with an intervening capture.
2. **R2-A02 and L-1:**
   - full history marks every kind without a body projection `not_served_in_slice`;
   - checkpoint reference omissions use the same value, at `full` and on each affected `excerpt` side;
   - the fixture covers registry, processing and release records.
3. **L-2:** the quota test covers rendering corrections.

Sol's report is `.dev/runs/s13br3/report.md`. Claude changed nothing.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. The subject is `.dev/wt13b`, branch `upms-increment-13b`, commit `07be746`, which follows `8829449`. Every `src/` and `tests/` path below is under `.dev/wt13b/`.

**Reported results:**
- **Run so far:** the seven modules plus `tests.test_capture` gave 219 tests, OK, 5 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:** 112 tests, and an anchor preflight: "550 mutant definitions, 0 invalid anchors".
- **Still to run:** the full suite, the Unix run and the mutants.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§6.2, §16) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§8.6) |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Second_Repairs.md` | `29111c698756c89ac6728ac3cd3520a08aeca3b175d709c0f7888330a5c2d160` | The third-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Claude_Review.md` | `9cdb3a94de4a2dc57f2fa1d04e915388954a525839389d2df3583c98d838beea` | Claude's third review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Astra_Review.md` | `2cf1861159fc55cb0e4ad8573caf9598b8e380b729c56024b23b5c36f843e174` | Astra's third review |
| `.dev/runs/s13br3/brief.md` | `1b44200e3e418a60560c61267ffb8c7112c41b2e01fd4095538a3b6c954dab6c` | Claude's repair brief (untracked) |
| `.dev/runs/s13br3/report.md` | `5c8bd1e6caecb822308fab5bbfc39017131d07376dd6ac303b050984270cee1e` | Sol's report (untracked) |
| `.dev/wt13b/src/upms/README.md` | `103d9a2583cf2e310e8da6d1c1e13bd479076f6a39da2a2129a719e11bbc03c4` | Subject (changed in the third repairs) |
| `.dev/wt13b/src/upms/capture.py` | `41fd691e2050f0b5c206b3ba407b4f707808913cdb07eaca43f180021fd3357c` | Subject (changed in the third repairs) |
| `.dev/wt13b/src/upms/db/migrate.py` | `f8739b19c81ca861d98cc2ddcd1c6cf17ffce72449e630dadf3f1e370ae7d45b` | Subject (changed in the third repairs) |
| `.dev/wt13b/src/upms/db/migrations/0015_lifecycle_quota.sql` | `8e9aa709b910076d468232c16dcde446771339819733d04203f209328b852b37` | Subject (changed in the third repairs) |
| `.dev/wt13b/src/upms/history.py` | `4b6acaa22ac334a9b705adaca4786e35dd2bc592a1fafa03da9622272d47e46d` | Subject (changed in the third repairs) |
| `.dev/wt13b/src/upms/lifecycle.py` | `469247acaff08a34402b4446fb278e6809126ac405d1ceb8c0c9ed781486c16d` | Subject (changed in the third repairs) |
| `.dev/wt13b/src/upms/logged.py` | `33ed2697504fa17796aa226f7c067045ce4411532efa15776ceedc88b789dc95` | Subject (changed in the third repairs) |
| `.dev/wt13b/tests/README.md` | `caec223330917934fd9f4e0f5e64ca419741a7bff021a0b38bb7dda8ce70dc84` | Subject (changed in the third repairs) |
| `.dev/wt13b/tests/review_mutants.py` | `f6d8d6fdebd60d017a7c9504dd0e923bb801f6c9b1a3e93932c0c1456c69b413` | Subject (changed in the third repairs) |
| `.dev/wt13b/tests/test_lifecycle.py` | `142fda34ed5467877e1b6dc6ad4b6b15d58b63aafe68c42fda98aff38b5cb951` | Subject (changed in the third repairs) |
| `.dev/wt13b/src/upms/capture.py` | `41fd691e2050f0b5c206b3ba407b4f707808913cdb07eaca43f180021fd3357c` | Context (unchanged since your third review) |
| `.dev/wt13b/src/upms/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` | Context (unchanged since your third review) |
| `.dev/wt13b/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` | Context (unchanged since your third review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **The reservation.**
   - Can pending replacements still exceed the stated bound?
   - Can a reservation leak, so that the quota stays consumed after its stage is published, expired or voided?
   - Does capture now refuse correctly against reservations, without double-counting a published replacement?
2. **Migration 0015.** Is it correct and bracketed, and in `tests/test_migrate.py`'s inventory if needed?
3. **The markers.** Is every withheld body or list now marked truthfully?
4. **Regression** in `capture.py`, `lifecycle.py`, `logged.py`, `history.py` and the tests.
5. **The owner's rulings.** Apart from SC-I13B-A01 and the §16 reading, does any implementation blocker remain? Please say explicitly.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 13b Third Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 13b Third Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your third review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 13b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so: the owner prefers scoping a claim to chasing narrow edge cases (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
