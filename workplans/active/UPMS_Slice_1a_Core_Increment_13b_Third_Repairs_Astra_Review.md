# UPMS Slice 1a-core Increment 13b Third Repairs Review (Astra)

## 1. Reviewer and binding

**Reviewer:** Astra, OpenAI GPT-6 family, through the Codex harness.  
**Date:** 23 November 2026, America/Chicago.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4. Software-design skill applied.

This is the **additional, same-family review**: Sol and I share the OpenAI family. It does not supply independent, outside-family corroboration. I read the preceding reviews and repair account; this review is not blind.

**Subject:** `.dev/wt13b`, branch `upms-increment-13b`.

- Candidate: `07be74635eaee1bcf8498c4967e4adb11d65ecf7`
- Parent: `88294491752529c9584b3557e2e3f939efb2d296`

The worktree was clean, and all ten changed files matched the candidate commit. No files were written, created, renamed or deleted. No application tests, database operations or mutants were executed. No agents were launched.

## 2. Files and hashes checked

All **20 distinct supplied file hashes matched**, including on the completion recheck. The request lists `capture.py` twice; it changed in this delta, despite its second row saying “unchanged.”

Abbreviations:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt13b/src/upms/`
- `T/` = `.dev/wt13b/tests/`

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Second_Repairs.md` | `29111c698756c89ac6728ac3cd3520a08aeca3b175d709c0f7888330a5c2d160` |
| `W/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Claude_Review.md` | `9cdb3a94de4a2dc57f2fa1d04e915388954a525839389d2df3583c98d838beea` |
| `W/UPMS_Slice_1a_Core_Increment_13b_Second_Repairs_Astra_Review.md` | `2cf1861159fc55cb0e4ad8573caf9598b8e380b729c56024b23b5c36f843e174` |
| `.dev/runs/s13br3/brief.md` | `1b44200e3e418a60560c61267ffb8c7112c41b2e01fd4095538a3b6c954dab6c` |
| `.dev/runs/s13br3/report.md` | `5c8bd1e6caecb822308fab5bbfc39017131d07376dd6ac303b050984270cee1e` |
| `S/README.md` | `103d9a2583cf2e310e8da6d1c1e13bd479076f6a39da2a2129a719e11bbc03c4` |
| `S/capture.py` | `41fd691e2050f0b5c206b3ba407b4f707808913cdb07eaca43f180021fd3357c` |
| `S/db/migrate.py` | `f8739b19c81ca861d98cc2ddcd1c6cf17ffce72449e630dadf3f1e370ae7d45b` |
| `S/db/migrations/0015_lifecycle_quota.sql` | `8e9aa709b910076d468232c16dcde446771339819733d04203f209328b852b37` |
| `S/history.py` | `4b6acaa22ac334a9b705adaca4786e35dd2bc592a1fafa03da9622272d47e46d` |
| `S/lifecycle.py` | `469247acaff08a34402b4446fb278e6809126ac405d1ceb8c0c9ed781486c16d` |
| `S/logged.py` | `33ed2697504fa17796aa226f7c067045ce4411532efa15776ceedc88b789dc95` |
| `T/README.md` | `caec223330917934fd9f4e0f5e64ca419741a7bff021a0b38bb7dda8ce70dc84` |
| `T/review_mutants.py` | `f6d8d6fdebd60d017a7c9504dd0e923bb801f6c9b1a3e93932c0c1456c69b413` |
| `T/test_lifecycle.py` | `142fda34ed5467877e1b6dc6ad4b6b15d58b63aafe68c42fda98aff38b5cb951` |
| `S/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| `S/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |

Additional supporting files hashed and inspected, with inspection bounded to the relevant provisions or paths:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_13b_Third_Repairs.md` | `17c7c46cdc9b34be78d3103edd556ea2326a7d715205c376fd1114f980aebc3d` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |
| `S/daemon.py` | `53dc7cfe6073e92b2aa05940fc37f2c9a2672ed67598d569cd018e26fe723146` |
| `S/objectstore.py` | `dde6c8fc999f59fb2bbacb70f4378b925783c0ca6b1a9c6d37ad0e264992c855` |
| `S/db/migrations/0014_lifecycle.sql` | `9c0d5c4088ef594d254e6ee8eb52beb1f0e919ce64e883be3b8312b53b298780` |
| `T/test_migrate.py` | `a71a312e58dfa954d9f9a43759932322e51e1cbac3980d5787654f1d11cd90e3` |

## 3. SERIOUS CHALLENGE

### SC-I13B-A01 — Sustained; no new Serious Challenge

**Owner:** D4 evidence specification, reconciled with D4 recovery semantics.

**Locations:** evidence 1.53 V-12, line 237, and C-12.5-4, line 1004; D4 0.51 §14.2; `T/test_lifecycle.py:548–571`; I-127.

The concrete contradiction remains:

1. The protected stage and authenticated operation entry survive.
2. Interruption between replacement insertion and barrier insertion rolls back the canonical transaction.
3. Neither half is canonical before replay.
4. Ordinary startup finds no outcome row and unchanged preconditions.
5. D4 §14.2 requires executing and deciding the operation, installing both halves together.
6. V-12 instead requires neither half **after restart**.

The fixture retains both observation points and expects both halves after ordinary recovery. That follows the recovery contract. Referral to the owner does not itself reconcile the conflicting oracle.

**Bounded resolution:** distinguish pre-replay rollback from completed ordinary recovery in a separately reviewed evidence revision, retaining the split-transaction negative case. This review neither edits nor ratifies that resolution.

## 4. Disposition of the third review’s findings

| Finding | Disposition |
| --- | --- |
| **F-I13B-R2-A01 — Pending corrections reuse quota headroom** | **Repaired at source level.** Durable reservations now participate in the shared quota calculation. The supplied outage trajectory no longer survives. Runtime qualification remains conditional. |
| **F-I13B-R2-A02 — Misleading checkpoint reference route** | **Repaired.** The marker now says `not_served_in_slice`, with no unsupported route promise. |
| **SC-I13B-A01** | **Sustained**, as above. |
| **F-I13B-A01 — Unqualified decision history** | Prior source repair retained: decision projections and their support accounting remain in full history and comparison sides. |
| **F-I13B-A02 — Silent unavailable payloads** | Prior source repair retained: per-revision and comparison-side availability markers remain. |
| **F-I13B-A03 — Proxy mutants** | Prior source-level disposition retained. Actual intended kills remain required. |
| **Claude N-1** | The pending-admission defect is repaired under the conservative quota reading. That reading remains for the owner. |
| **Claude N-2** | Exposure inheritance remains intact. The ingestion-identity obligation remains deferred to increment 14. |
| **Claude N-3 / L-1** | Full-detail omitted kinds and checkpoint comparison-side omissions are now marked. |
| **Claude L-2** | The full-quota fixture now includes rendering corrections. |
| **Claude L-3** | The remaining pre-stage race is a stated limit, narrowed by durable reservation accounting; it was not measured here. |

### Reservation and capture

`S/lifecycle.py:185–197` sizes the replacement, checks quota and carries its byte count into `Prepared`. `stage()` writes that reservation alongside the protected stage at lines 242–258. `S/capture.py:171–184` adds reservations to canonical usage.

The previous outage counterexample is now discriminated: after the first replacement reserves the available headroom, the next replacement and an ordinary capture encounter that reservation. `T/test_lifecycle.py:413–459` checks both refusals, explicitly increases quota for the intervening capture, completes replay and checks that the stage reservation is gone.

Publication deletes the stage at `S/lifecycle.py:340–341` inside the transaction that inserts canonical replacement usage. Readers therefore do not see a committed replacement counted alongside its consumed reservation. Transaction rollback retains the reservation.

The shared calculation also reaches capture’s canonical admission check at `S/capture.py:628`. Redaction stages have null reservation fields; retractions have no stage. Their quota exemptions remain intact.

The one-replacement race bound is supported **within the implemented single `LoggedOperations` admission owner**: its lock spans preparation and stage creation. Capture may commit between those steps, but another logged replacement cannot enter that same window. This is source reasoning, not measured concurrency evidence.

### Migration 0015

No migration defect was established:

- It is registered as migration 15 and advances `CODE_VERSION`.
- `SET LOCAL ROLE upms_owner` and `RESET ROLE` bracket the SQL.
- The migration runner executes DDL and its migration record in one transaction.
- Positive reservation bytes, paired nullability and the tenant-bound scope foreign key are coherent with the preparation paths.
- Existing stages receive null reservations. Ordinary startup resolves pending operations and then expires abandoned stages before serving.
- Existing core privileges on the stage table remain applicable.

**No addition to `test_migrate.py`’s table inventory is needed:** migration 0015 adds columns and an index to an existing `upms_meta` table. The inventory enumerates canonical tables; the local stage already has a separate check.

Migration execution and upgrade with pre-existing stages were not reproduced.

### Markers

`S/history.py:141–147` now marks every full-history kind without an event or coordination body projection. `S/history.py:218–226` marks omitted checkpoint references, and `_comparison()` propagates the marker to each affected side at lines 183–192.

The expanded fixture covers rendering, control, registry, processing and release records, plus full checkpoint and two-sided checkpoint comparison omissions. It also checks that unavailable-payload markers are not substituted for intentional withholding.

These markers truthfully disclose omission. They do not implement the omitted bodies or reference lists.

## 5. New finding

### L-I13B-R3-A01 — Low, nonblocking limit: voided reservations await cleanup

**Locations:** `S/logged.py:324–340`; `S/lifecycle.py:452–468`; `S/daemon.py:1040–1046`; `S/objectstore.py:40`; I-128.

**Concrete counterexample to immediate reclamation:**

1. Set quota to canonical usage `U + 2B`.
2. During a log-copy outage, admit two distinct requests correcting the same current target, each reserving `B`.
3. Restore the copy and resolve them. The first publishes; the second becomes `void` because its expected revision is stale.
4. Canonical usage is now `U + B`, but the second stage still reserves `B`.
5. A new small capture is refused until stage cleanup removes the voided operation’s stage. That capture’s terminal refusal remains stored under its request identity.

There is no immediate stage cleanup in the void-resolution path. `expire_stages()` removes decided or abandoned stages at startup or through the daemon’s periodic cleanup. Its nominal polling interval is **300 seconds**, plus scheduling, lock waits and any cleanup failures.

**Disposition:** this is delayed reclamation, not an established permanent leak or quota overshoot. I-128 already ties release to consumption or cleanup, so it is better recorded as an operational limit than another implementation blocker.

**Bounded repair:** clarify that voided reservations remain charged until cleanup. A focused correction-void cleanup case would discriminate reclamation; the current interruption fixture uses unreserved redaction stages. Immediate reclamation would be a separate implementation choice if the owner requires it.

No other new material implementation finding was established.

## 6. Disposition of revised readings

| Reading | Disposition |
| --- | --- |
| **I-124** | Supported as a description of the implemented projections and visible omissions. The unsupported `get_evidence` promise is removed. |
| **I-128** | Supported under the conservative quota policy, with the cleanup-delay limit above. The narrow pre-stage race remains unmeasured. The §16 policy question stays with the owner. |
| **I-127** | Accurately records the unresolved restart-oracle disagreement; it does not close SC-I13B-A01. |
| **I-131** | Prior disposition retained: exposure copying is implemented; ingestion identity remains an increment-14 obligation. |
| **I-122, I-123, I-125, I-126, I-129, I-130** | Prior bounded dispositions retained. This delta supplies no new closure of their deferred obligations. |

I do not ratify the quota policy through implementation review. The reservation repair realizes the proposed conservative distinction between new replacement content and restriction capacity.

## 7. Evidence and decision

My read-only mechanical checks found:

- **550 mutant definitions**, including **40 `c13b_` definitions**;
- **zero invalid sequential replacement anchors**;
- all 40 `c13b_` transformed sources compiled **in memory**.

These checks executed no mutant. I inspected the changed reservation and marker mutations against their intended assertions.

The reported **219 PostgreSQL tests, OK, five skipped**, and **112 offline tests** remain supplied evidence. I did not reproduce those runs or verify their raw execution logs. The full suite, Unix run and intended mutant kills remain outstanding.

**Decision: NO-PASS for increment 13b within its stated scope, because SC-I13B-A01 remains unresolved.**

The decisive counterexample is the surviving-stage restart trajectory in §3: ordinary recovery requires both halves while the accepted evidence oracle requires neither.

**Apart from SC-I13B-A01 and the D4 §16 reading, I found no remaining blocking implementation defect in this delta.** F-I13B-R2-A01 is repaired at source level; the void-cleanup delay is a nonblocking limit.

Favorable owner rulings would remove the identified authority obstacle, but would not supply the missing execution evidence. A subsequent PASS remains conditional on the required full-suite and Unix runs and every required mutant being killed by its intended test on a passing control run.

This record grants no implementation acceptance, integration or deployment authority.

## 8. Closing disclosures

**Material findings.** SC-I13B-A01 is sustained. The previous quota and marker findings are repaired at source level. L-I13B-R3-A01 records delayed reclamation after voiding. No empirical scientific finding was produced.

**Realized results and null envelope.** I produced hash, commit-comparison and in-memory mutation-anchor/compilation results; reviewed supplied software-test summaries; and prepared this review evidence. I ran no application, database test, scientific workload or mutant.

The examined envelope covers the ten-file delta, quota admission and publication, stage cleanup and startup, migration structure, history markers, relevant fixtures and mutations, and the governing quota/recovery provisions. It excludes live PostgreSQL behavior, migration upgrades, outage and concurrency execution, Unix transport, full regression, physical crash durability, disk-reserve enforcement, purge and real-client qualification. Materiality was judged against bounded admission, recoverability, truthful projection and retained provenance.

**Variants.** Yes, statically: I compared the parent and repaired candidate and considered publication, void, expiry, outage and pre-stage race trajectories. The anchor check applied all 550 mutation definitions separately in memory; 40 lifecycle variants were compiled without execution. I selected no implementation survivor, tuned no parameters and used no held-out data. Earlier development trials are known only through supplied records; no complete historical trial count is claimed.

**Recorded tensions against D1/D2.** I checked the ratified D1 1.22 and D2 1.11 bindings, D1 F-3b/F-31, D2 lifecycle-related provisions, the D1 review, core 6.25 closure ledger and D-182. Searches covered local active/archived workplans and semantic history using finding identifiers, current and recorded predecessor identities, history, withdrawal, correction, recovery and quota terms.

Relevant recorded entries include:

| Binding | Recorded entries inspected |
| --- | --- |
| **R64-03 / S62-1**, D1 F-3b | Astra’s ledger records closure through withdrawn-basis qualification and preservation of unresolved objections. |
| **TE-R20 / R-03**, D1 F-31 | Astra’s ledger records closure subject to retained reconstruction evidence, historical projection versions and explicit unavailability. |
| **F-D122-01**, D1 1.22 metadata | Astra’s review records nonblocking predecessor-label debt; ratification carries it; D-182 retains it. |
| **F625-01**, D2 1.11 §2 | Astra’s ledger records owner-decided unit-cell editorial debt; D-135 retains the correct definition and schedules correction; D-182 carries the debt. |
| **SC-P6-01**, D2/core context accounting | The ledger and ratification record authority-level owner disposition with operational evidence still owed; D-182 schedules that evidence at Gate 1a-core. |

These are the records’ dispositions, not new closures by me. Review/ledger asserters identify themselves as Astra/Codex AI; ratification and decision records identify owner decisions recorded by Claude. Original owner conversations were not authenticated.

The native GitHub issue query failed with `error connecting to api.github.com`. Native issues, unmatched terminology and uninspected historical records remain coverage limits. No additional tension defeating the narrow retained history judgment was established. This delta makes no new numerical-method judgment.

**Persistence:** this final message is the requested review record. No repository artifact was written; filing remains with the coordinator.

