# UPMS Slice 1a-core Increment 16b Second Repairs Review (Astra)

## 1. Reviewer and scope

**Reviewer:** GPT-6-based Codex, OpenAI family, in the requested Astra review role. The precise serving-model suffix is not exposed to me. **Harness:** Codex API with read-only shell tools. **Date:** 24 November 2026, America/Chicago. **Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.

This is outside Claude’s family but **same-family review of Sol’s implementation**, not independent-family corroboration of that implementation. Prior reviews were available; this review was not blind.

**Decision: PASS, conditional, within increment 16b’s stated partial scope.** The two blocking runtime counterexamples from the preceding Astra review are repaired on source inspection. Three residual limits remain below. The whole-suite and intended-mutant-kill conditions were **not established during this review**.

I inspected the repair diff, affected execution paths, tests, mutant definitions, runners, authority bindings and available evidence records. I ran no tests, compiled nothing, executed no UPMS program, and created, modified, renamed or deleted no files. All counterexamples below are source-derived, not executed reproductions.

## 2. Checked identities

- **Baseline:** `93ab241028a18168fcad6f4332659b1f7bd9b10d`
- **Candidate:** `5dcf8ef88b60693b092e5942133a3d118d162392`
- **Subject diff:** `93ab241..5dcf8ef`
- No tracked differences from `HEAD` were reported under the candidate’s `src`, `tests` or `tools`.
- **All 33 supplied hashes matched**, including a final recheck.

Prefixes below:

- **W/** = `workplans/active/`
- **S/** = `.dev/wt16b2/src/upms/`
- **T/** = `.dev/wt16b2/tests/`
- **E/** = `.dev/wt16b2/tools/egress/`
- **H/** = `.dev/wt16b2/tools/hostcheck/`

Hash verification establishes identity; it does not imply exhaustive inspection of every line.

### Supplied files

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W/`UPMS_Review_Request_Slice_1a_Core_Increment_16b.md` | `306cc6c6e803eee91820453e94664294feb1c9494145610a663b9f7150530df6` |
| W/`UPMS_Slice_1a_Core_Increment_16b_Claude_Review.md` | `e326502f75d789d994ddd32f2bdbf76a0ef6fc5edfdcab736b5518c0d3619f67` |
| W/`UPMS_Slice_1a_Core_Increment_16b_Astra_Review.md` | `2b534aaf96d0d86f3ce03ec348f0304a62c463e2fcb5c32d8534bcc7fa277056` |
| W/`UPMS_Review_Request_Slice_1a_Core_Increment_16b_Repairs.md` | `4ae28d34423c8a17de0cd04c874a7f2f42f6168b16d0202e6e99d9e2c44fef60` |
| W/`UPMS_Slice_1a_Core_Increment_16b_Repairs_Claude_Review.md` | `a74b584c9d37a1f565c186ad5ed766ead23962c9d3677fcd5ec48f98ded33a7d` |
| W/`UPMS_Slice_1a_Core_Increment_16b_Repairs_Astra_Review.md` | `59434e12625c042469e9261686d71012374efa9446972a7458b561b043ffdcb6` |
| W/`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W/`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| W/`UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s16br2/brief.md` | `7ee733e443bfcdb4ffe48828992d9a90f743b6df15bbc1ffa585e84eb4ffbc40` |
| `.dev/runs/s16br2/report.md` | `2e2e82de99e12f5d3befc1f15406500a64909fbfb4ccc7a68ef2eba97eb78523` |
| `.dev/wip/c16b/inplace.py` | `acae88ea51b073deea71bd25f85afa2d9fc4ef30a43b93e6b9d6223430cf32c7` |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` |
| S/`README.md` | `5a2ab9ea149ff5f18e8b6a46985382c38c62caf3f7943e81b381a86ebf7ff5a8` |
| S/`archive.py` | `71a4c2eee6120bca99ca740a04d50451bb59095e53f758d3c847cf1044609067` |
| S/`backup.py` | `35e938460443dc542be2bbca05ea453680c8e2530a2e7524a988e2c4b5f87b3a` |
| S/`hostcheck.py` | `2702e18cd58b332bb6431167b8a17d4a92678baef555083143d5ec1a48147966` |
| S/`replica_backup.py` | `e3ac42c0471f033a3f3d8c93f06cb11e58459979dea37d6c03d463b06364b167` |
| S/`resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` |
| S/`restore_command.py` | `ece4116daa4fba62bd292bf366e0ed0eb2f7b239c151974764bcf0d58ebae0c5` |
| T/`README.md` | `218005a7c885787b93657a9c188f91a9cf4324f5aed4930634b3c2710395e13c` |
| T/`review_mutants.py` | `3f34dcd9367255b060f0af2328e6d223c75c2a4a9253b09e663029d0979e9aba` |
| T/`test_increment16b.py` | `9b4704e13aa05d3e8c1f28d326a0daf72652388961663e37d2d786cd0e6216d5` |
| T/`test_increment16b_db.py` | `7ccaf99949796321e2a3bb27aa83d484092ee7c321fed1c1617effc89f5d0ebc` |
| E/`README.md` | `6e618e6bbfd2cba169ef91bbd3d2290ad71339376c69c8ab87359090b0d73310` |
| E/`guard.c` | `6733497b89888104941e6b94d607c95a128b7101d1ef9244254291e691cbb795` |
| H/`README.md` | `e161e65201d3c4486f7c33b7fc30dec23d9a7ab40d0e4123d1cfa8b3a25adc52` |
| H/`upms_hostcheck.py` | `efea55a61ead7821ec57c959d47816205445de2198b5dcbb2bfe6a561e42d6e2` |
| S/`committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` |
| S/`worker.py` | `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef` |
| S/`recovery_log.py` | `1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4` |
| T/`base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

### Additional checked bindings

| File | SHA-256 |
|---|---|
| W/`UPMS_Review_Request_Slice_1a_Core_Increment_16b_Second_Repairs.md` | `c41b2b0129b108e5be1742c27d106ff2a334f0477bd557014dc95b986c626c86` |
| W/`UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| W/`UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| W/`UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| W/`UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| W/`UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| W/`UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| W/`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| W/`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| W/`UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| W/`UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| W/`UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| W/`UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| W/`UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| S/`daemon.py` | `5a9075dbeb3429ec50d34356d274c90a5fc7fcfc7ac1532c29900d2264496d07` |
| `.dev/logs/wt16b2_unix1.log` — inspected 10,223-byte snapshot | `277f18fadf5326eee281b3f089b1601ef2f751084052511403d9111273f05e39` |

The log was live; that hash identifies only the inspected snapshot.

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE against accepted D1–D3 authority.**

The inherited limits remain:

- **SC-I16B-01:** reserving a worker lane does not establish X6’s ten-minute worker-second share. Bounded work units and window accounting remain owed to 16c; the evidence owner still owns treatment of lock waits and purge-active windows.
- **SC-I16B-02 / C04:** the single-frame deletion ceiling still refuses valid large selections before installing a barrier. The oversized-manifest fixture establishes refusal, not successful corpus-envelope deletion. BULK-1, X5 and T84 remain open at that envelope.
- The pending restore and backup owner rulings are not resolved by these repairs.

These remain implementation/evidence limits in this partial review. I do not infer that the parent architecture is unrealizable, accept a permanent deletion-population limit, or weaken X6.

## 4. Disposition of round-two findings

“Repaired” means the identified counterexample is repaired on source inspection, subject to current-candidate execution evidence.

| Finding | Disposition |
|---|---|
| **Astra F-I16BR-A01 — private archive sample** | **Repaired for snapshot admission.** `Admission.sampled()` uses the supplied shared `Disk`; the archive writer supplies the committer’s instance. `require()` and `staging()` consult its current measurement and charges. Missing or expired samples refuse staging. Physical-base snapshot staging uses the same mechanism. The new archive-path fixture publishes other-writer growth and reaches refusal before the payload write. |
| **Astra F-I16BR-A02 — destroyed collection owner** | **Repaired for retirement.** The daemon closes the channel without killing the supervisor. The checker’s `serve()` retains non-daemon reapers and waits for `UNCOLLECTED` children on exit. The fixture includes a real child and observes collection after retirement. A previously received pending-child note is carried into the fallback. This does not guarantee progress while the supervisor itself remains stopped indefinitely. |
| **Astra F-I16BR-A03 — summary substituted for assertion** | **The specific parsing defect is repaired.** Attribution cuts off unittest’s summary and retains the intended failure’s exception line. Guard and test hashes are recorded. **Setup classification remains incomplete:** L-I16BR2-A03 below. |
| **Claude N1 — age measured from walk start** | **Immediate post-walk freshness and startup repaired; sustained availability only partly repaired.** Completion timestamps and `walk_seconds` are present, while completed-charge retirement still uses the walk-start boundary. A periodic stale interval remains for sufficiently slow walks: L-I16BR2-A01. |
| **Claude N2 — host-check bounds** | **Both requested mechanisms are present:** readiness precedes the exchange deadline, and a request during a run receives two report intervals. **The caller’s wait still excludes readiness time:** L-I16BR2-A02. |
| **Claude N3 — descendant filter installation** | **Repaired for both named APIs.** `SYS_seccomp` and `prctl(PR_SET_SECCOMP)` notify before refusal; their notifications increment the attempt counter. The descendant fixture covers both APIs. Outer-filter masking and privileged endpoint qualification remain separate limits. |

The earlier repair dispositions otherwise remain undisturbed within the inspected surface. In particular, these changes do not remove publication-time admission, restrictive-operation bypasses, typed worker cleanup, notice persistence or the `CLOCK_BOOTTIME` schedule.

The replica payload tar still runs under `_commit_lock`; that is the existing F-I15B-C02 limit, not a newly introduced repair.

## 5. Residual findings

### L-I16BR2-A01 — Medium, availability limit: slow walks still produce recurring admission outages

**Owner:** D4 implementation/qualification.  
**Locations:** S/`resources.py:48–50`, `:71–75`; S/`daemon.py:1699–1707`; T/`test_increment16b.py:256–274`.

The monitor waits one second **after** each walk. Completion-based timestamps eliminate samples born stale, but successive completions remain `walk duration + 1 s` apart.

**Concrete counterexample, ample disk space throughout:**

1. A 2.5-second walk finishes at `t=2.5`; its sample is fresh.
2. The monitor waits until `t=3.5`, then begins another 2.5-second walk.
3. The old sample expires after `t=5.5`.
4. At `t=5.75`, admission returns `disk_reserve{measurement_unavailable}`.
5. The next sample arrives at `t=6`, restoring admission.

Thus the proposed 2.5-second example still produces a half-second refusal interval every 3.5 seconds. The new test checks one sample only 0.75 seconds after completion and misses this cycle.

**Freshness qualification:** the three-second threshold now bounds time since publication, not the age of every file observation. An uncharged write behind the walk’s cursor can remain unobserved for the walk duration plus subsequent sample age. Known-charge accounting does not bound arbitrary PostgreSQL or other-writer growth.

**Bounded repair:** exercise two successive walks and admissions between them. Remove avoidable post-walk delay when a slow walk already consumed the sampling interval; retain fail-closed behavior when freshness genuinely cannot be maintained. Measure walk duration at the envelope before claiming sustained availability or bounded observation lag.

**Disposition:** retained as a fail-closed availability/measurement limit under D-147, not a new reserve-bypass finding or a blocker for this partial increment.

### L-I16BR2-A02 — Low, reporting limit: an owner request can expire during allowed readiness

**Owner:** D4 implementation.  
**Locations:** S/`hostcheck.py:83–93`, `:241–248`; T/`test_increment16b.py:681–706`.

The supervisor receives up to ten seconds to signal readiness, but `check()` waits only one or two `REPORT_TIMEOUT` intervals.

**Concrete counterexample:**

1. A previous channel has been retired; no replacement process exists.
2. An idle owner request starts its 5.7-second wait.
3. The replacement signals readiness after eight seconds, within `READY_TIMEOUT`.
4. Its check finishes normally within its separate report budget.
5. The owner already received all-`UNKNOWN` “supervisor unavailable” at 5.7 seconds.

The exchange deadline is now correct, but the caller still excludes legitimate initialization time. The readiness test invokes `_serve()` directly and does not exercise this combined wait.

**Bounded repair:** include the possible readiness phase in the bounded caller wait, accounting for a replacement between the two requested generations. Add a fixture that delays readiness while an actual `check()` call waits.

**Disposition:** fail-closed reporting limit, not a false-safe host assessment or service-start gate.

### L-I16BR2-A03 — Medium, evidence limit: some setup failures still count as kills

**Owner:** evidence tooling.  
**Locations:** `.dev/wip/c16b/inplace.py:57–78`; T/`test_increment16b.py:737–741` (`compile_guard`).

The setup classifier recognizes a short list of substrings. Everything else with an intended failing test name falls through to **killed**.

**Concrete counterexample:**

1. The unchanged control passes.
2. During a mutant run, launching `cc` fails because process creation returns `EAGAIN`.
3. The intended test errors before compiling or executing the guard, with an exception such as `BlockingIOError: [Errno 11] Resource temporarily unavailable`.
4. Attribution correctly retains that exception.
5. It contains none of the `SETUP` strings, so the runner labels the mutant **killed**.

This is a setup failure, not behavioral discrimination of the mutation. I found no evidence that this happened in a completed current-candidate run.

**Bounded repair:** distinguish setup/compilation from guard execution explicitly, retain the failure block or phase, and classify uncertain attribution as unverified. Do not infer a behavioral kill solely from an intended test’s name and absence from a string blacklist.

**Disposition:** an evidence-strength limit. Unlike the old summary-loss defect, the exception is now visible, so individual rows can be checked. A row retaining a genuine intended behavioral assertion remains usable; the word **killed** alone is insufficient.

## 6. Evidence, regression and decision

The inspected changes support these bounded conclusions:

- Snapshot admission no longer retains the private stale allocation view identified by A01.
- Shared accounting preserves active charges and conservatively retains completed writes that a scan may have missed.
- Standalone snapshot work has an off-transaction sampler; stopped-instance guard-archive work enables monitoring.
- Retirement preserves the old supervisor’s child-collection duty.
- Both filter-installation APIs enter the guard’s authoritative notification path.
- Native assertion attribution no longer substitutes unittest’s final summary.

The static inventory contains **78 relevant mutants: 42 `c16b_`, 26 `c16br1_`, and 10 `c16br2_`**, comprising **69 source mutations and nine guard mutations**.

Sol’s report states that focused tests, standalone checker tests and selected mutants passed. Those remain author-reported results. The inspected current whole-suite log had **no completion marker**. Existing inherited result files do not establish the new candidate’s complete campaign. I did not establish a retained current run of the checker’s full 95-mutant campaign.

**PASS, conditional, for increment 16b within its stated scope.** This is a source-review disposition, with the residual limits above. Its execution conditions remain:

1. The whole suite passes on the bound candidate.
2. Every required mutant is killed by its intended behavioral test.
3. Skipped, setup-only, incidental or unattributable outcomes remain unverified and do not satisfy condition 2.

Condition 2 requires checking the retained attribution, given L-I16BR2-A03. A completed report containing that counterexample cannot satisfy it merely by printing “killed.”

This review closes no whole evidence case, does not qualify egress or pilot-scale behavior, and does not constitute owner acceptance, ratification or deployment authorization.

## 7. Reviewer disclosures

**Material findings.** My material findings are L-I16BR2-A01 through A03. I found no new scientific or numerical result and no new Serious Challenge. No agents were launched. This response is the requested review record; persistence elsewhere remains with the authorized custodian.

**Realized results and null envelope.** I produced no runtime results and ran no candidate tests. I reviewed reported development results, historical review evidence and an incomplete live suite-log snapshot. I examined source-level resource accounting, snapshot admission, collection ownership, report timing, filter-installation denial and mutant attribution. I did **not** establish PostgreSQL integration success at this candidate, complete mutant success, pilot-scale walk performance, privileged cgroup/BPF behavior, cloud behavior or assembled Gate 1a-core closure. Materiality was judged against reserve protection, lifecycle duties, truthful reporting and evidence attribution.

**Variants.** My source comparison covered two implementation states, `93ab241` and `5dcf8ef`, plus the ten new named mutant definitions. These were documentary comparisons, not executed trials or selected experimental survivors. Sol reports four repair/fixture states and fifteen distinct executed mutants; I did not reconstruct or independently verify their complete execution lineage. No held-out data was used by me.

**Recorded tensions against D1/D2.** I searched local finding records, owner-question records, the findings-closure ledger, `history/SEMANTIC_EVOLUTION.md`, and implementation readings for the current D1/D2 names and revisions, predecessor references, resource scheduling and retained findings. I inspected the ratifications and relevant D1/D2 clauses.

The records include:

- **SC-I16B-01:** Sol’s implementation concern, carried by both reviews as an open implementation/evidence limit against D2 1.11 §8 and X6. I retain those statuses.
- **F625-01:** the D2 unit-cell omission; the owner’s D-135 record calls it editorial debt, and Astra’s closure ledger retains that owner-decided status.
- **F-D122-01:** the D1 predecessor-label debt, carried by its ratification to a later revision.
- **TE-R11, TE-R17, V4-12 and V4-15:** Astra’s historical closure ledger retains open propagation, terminal-warrant and exchange-vocabulary obligations against its bound D1 1.20/core 6.25 package. I do not independently close or reclassify them.
- **Language-tagging cost:** Claude’s 19 November finding remains recorded **open**, based on single-host synthetic timings, against capture behavior and latency qualification. I did not rerun it or establish resolution.

I found no additional recorded tension in the searched local material that overturns this narrow repair disposition. External/native issue services and original owner conversations were not searched; this is not a repository-wide tension-closure judgment. No retrieval, scientific-validity or full D1/D2 acceptance claim follows from this review.

