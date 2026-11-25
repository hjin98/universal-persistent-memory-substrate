# UPMS Slice 1a-core Increment 16b Repairs Review (Astra)

## 1. Reviewer, scope and method

**Reviewer:** GPT-6-based Codex, OpenAI family, in the requested Astra review role. The precise serving-model suffix is not exposed to me. **Harness:** Codex API and read-only shell tools. **Date:** 24 November 2026, America/Chicago. **Governing protocol:** SSDP 7.2.1, explicitly assigned by workplan candidate 4.

This is **additional same-family review**, not independent review outside implementation author Sol’s family. It is outside Claude’s family.

**Decision: NO-PASS within increment 16b’s stated scope.** Two repair-induced implementation defects remain: archive admission can disregard an observed allocation-reserve breach, and host-check timeout recovery can destroy the owner of pending child collection. Neither finding depends on closing X6, corpus-envelope deletion or qualification.

I inspected the subject diff, affected source and tests, mutant definitions and runners, accepted contracts, ratification records and available result records. I ran no tests, compiled nothing, executed no UPMS program, and created, modified, renamed or deleted no files. Counterexamples below are source-derived, not executed reproductions.

## 2. Checked identities

- **Baseline:** `1b2b91a52fb29e5bb9f270883d053c8bd8bdb42c`
- **Candidate:** `93ab241028a18168fcad6f4332659b1f7bd9b10d`
- **Subject:** `1b2b91a..93ab241`
- The worktree remained at the candidate, with no tracked differences.
- **All 37 supplied file hashes matched**, including a final recheck.

Path prefixes used below:

- **W/** = `workplans/active/`
- **S/** = `.dev/wt16b/src/upms/`
- **T/** = `.dev/wt16b/tests/`
- **E/** = `.dev/wt16b/tools/egress/`
- **H/** = `.dev/wt16b/tools/hostcheck/`

### Supplied files

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W/`UPMS_Review_Request_Slice_1a_Core_Increment_16b.md` | `306cc6c6e803eee91820453e94664294feb1c9494145610a663b9f7150530df6` |
| W/`UPMS_Slice_1a_Core_Increment_16b_Claude_Review.md` | `e326502f75d789d994ddd32f2bdbf76a0ef6fc5edfdcab736b5518c0d3619f67` |
| W/`UPMS_Slice_1a_Core_Increment_16b_Astra_Review.md` | `2b534aaf96d0d86f3ce03ec348f0304a62c463e2fcb5c32d8534bcc7fa277056` |
| W/`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W/`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| W/`UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `.dev/runs/s16br1/brief.md` | `d05e060e8fc500128afe98ea2e31879ccf9d52268fdbe0b912b8b34870919a17` |
| `.dev/runs/s16br1/report.md` | `dd01071d83843a0b23668ed0719e9c33e62b2d9e8044e5476fb24eec6381d9ed` |
| `.dev/wip/c16b/inplace.py` | `978b381276d18796dbb38393afd786f3d7cfdb07619afa666204821a3126ff16` |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` |
| S/`README.md` | `cedc5308bbe37e3a9154b7710c85472ffcbf6db50fb2b3550f354ab9eb439dbc` |
| S/`archive.py` | `09b4da3dd133ae7d25f08a31f16d18460d3fa160f1e903d97739327c12f2583c` |
| S/`capture.py` | `39f4fdaa2df4272868f33eeb90ef41cbaea2cb5dad25510850ae72d336889e1c` |
| S/`coordination.py` | `bd31d6690e6a62f5f6ac0ff92cea7cbeb10a8d75b1be9559c598734a20ee0157` |
| S/`daemon.py` | `5a9075dbeb3429ec50d34356d274c90a5fc7fcfc7ac1532c29900d2264496d07` |
| S/`deletion.py` | `3e836fa1b2c3c0149bcf0f76eeafeeda872170bb991c786270657f62f52e7afe` |
| S/`errors.py` | `80bbb40a017bffcae647d6f6e4f8d3fff9914413b53b56e0351de7c5bed5d50d` |
| S/`hostcheck.py` | `6d13bf2bffd8f2106bc99885c0dc6b6fd3fe84785f88070eea86912c1bbe1de4` |
| S/`index_jobs.py` | `5fb2b51d3533b53c05139b9279160908eb3550e67b2d70e8d9d4e2667813567c` |
| S/`replica_backup.py` | `1730cb7c0d1298e64b6cd8442eb00eff88f84b1203c61a1c4155c5968cd8e871` |
| S/`resources.py` | `df0c0f9b75875decd6395b0c08499449292bb90d9b6a893cf6cf765477157e53` |
| T/`README.md` | `63ed0ba3321c137b56d5797ac83198e6ccabb98267d8a21502d0f23d0075f70f` |
| T/`review_mutants.py` | `e9f169511e1bc71c9ca3a61c03fe8d01236f2b868e2d6ff82dc0f6e08ef8d3b8` |
| T/`test_daemon.py` | `ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1` |
| T/`test_increment16b.py` | `ffb5ab426b41b08f4687de639d34c73852c18d3a1514b4ae7e906ae72bd5bec0` |
| T/`test_increment16b_db.py` | `040025d63ff82452f4fb6d0f9b6a80b80c107b26ae10cfac423e2297b02e7d8c` |
| T/`test_replica.py` | `40935e9bfad8eb604d6894390a09aff20a7689e64bb4727663db25070e64d934` |
| T/`test_restore_assembly.py` | `f9026c55351c191d62c6c9d9e8cf1f795b1e2471d37b495cd87c73d02e880d84` |
| T/`test_session_capture.py` | `f221e371ca0a50cc483e1ed4c879e8f0223cff044fa857418400f9df92211d54` |
| E/`README.md` | `1118b7ce4771ea2c37b9f9d7865d7884386628460781ab3816e6aaec3df3e0d1` |
| E/`guard.c` | `e7cec1432e20c5283787860bc41b9dfaf953c87fc8f6fb7df7dadcd68a478417` |
| H/`README.md` | `65c3faaafe7fcd5ffa8cb0ac630abc2e0fffc865437ad4ecc9c0d7edb53065fd` |
| S/`committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` |
| S/`worker.py` | `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef` |
| S/`recovery_log.py` | `1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4` |
| T/`base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |

### Additional bindings and evidence checked

| File | SHA-256 |
|---|---|
| W/`UPMS_Review_Request_Slice_1a_Core_Increment_16b_Repairs.md` | `4ae28d34423c8a17de0cd04c874a7f2f42f6168b16d0202e6e99d9e2c44fef60` |
| W/`UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| W/`UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| W/`UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| W/`UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| W/`UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| W/`UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| W/`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| W/`UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c3?` |

**Correction to the preceding row:** the full checked hash is `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46`.

| File | SHA-256 |
|---|---|
| W/`UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| W/`UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| W/`UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| W/`UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| H/`upms_hostcheck.py` | `2abb5be648bfbfbf7e1ed512c3cd3b8acae05e514b992ec6027d72e2386a5c18` |
| T/`review_mutants_result_increment_16b_rerun.md` | `3da8b03c959466f19347ed304aa7635aa6a2e3085c94c0b87c469c6f6a19bc5f` |
| T/`review_mutants_result_increment_16b_inplace.md` | `f3386f1f35ba1298cad2202a94120fb2c2b4661fd9041ad1858f290fd45ae011` |
| `.dev/logs/wt16b_unix2.log` | `4473c3db4f0b01a1bd17cb9427eb482236c8ecc01fe6a9ab42bf42bd7c1e71e9` |

## 3. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE against accepted D1–D3 authority.** The new findings below violate coherent implementation contracts and route to D4.

**SC-I16B-01 — sustained as an implementation and evidence limit.** The reserved lane still does not establish X6’s ten-minute worker-second share. The revised reading truthfully assigns bounded resumable batches and window accounting to 16c, with purge-window and lock-wait treatment requiring evidence-owner clarification. This does not establish that D2 §8 or the architecture is unrealizable.

**SC-I16B-02 / C04 — sustained as a deletion implementation limit.** The single-frame ceiling still refuses valid large selections before installing a barrier or schedule. The new fixture establishes the refusal branch using an injected oversized manifest; it does not establish construction or successful execution of a corpus-envelope deletion. The README correctly leaves BULK-1, X5 and T84 open at that envelope. The representation decision remains with D4 and the owner.

Neither disclosed limit is the basis of this NO-PASS. This review neither accepts a permanent deletion-population limit nor changes X6’s required share.

## 4. Disposition of every round-one finding

“Repaired” below means the identified mechanism is repaired on static inspection; current-candidate execution evidence remains subject to §6.

| Finding | Disposition |
|---|---|
| **A01** | **Targeted defect repaired.** Compat and x32 paths notify the supervisor before denial. A workload parent reaping its child no longer removes an already-counted notification. The new fixture exercises that parent behavior. This is not universal egress qualification. |
| **A02** | **Repaired.** `_run_instance` refreshes and checks startup admission before constructing/binding the daemon. The comparison is unused allocation plus reserve; equality is permitted. Unavailable measurement yields a typed refusal. |
| **A03** | **Repaired.** `publish_()` checks disk admission before publication mutations. The worker’s typed-refusal path deletes staged body rows and aborts; the new test asserts refusal, cleanup and retry. |
| **A04** | **Partially repaired.** Each native run uses its own tools copy and an unchanged control precedes mutations. Assertion attribution remains defective: F-I16BR-A03 below. |
| **C01** | **Partially repaired, with a regression.** Live admission no longer walks the tree under the commit lock or transaction. Active/completed charges and stale/unavailable refusal are present. Backup snapshot admission, however, can ignore other writers and a newer observed breach: F-I16BR-A01. |
| **C02** | **Repaired.** Vanished paths are ignored; other walk errors propagate. |
| **C03** | **Repaired**, as A02. |
| **C04** | **Limit retained and more clearly inventoried**, as SC-I16B-02. The refusal fixture does not close the large-deletion requirement. |
| **C05** | **Repaired for the stated content-free disclosure.** Every preview says unreached derivatives are treated as affected. Only the visible projection signals an actual cut; no new private-dependent signal is introduced. |
| **C06** | **Repaired for restart deduplication.** Attention-finding digests are persisted privately and loaded on restart. This is not an exactly-once delivery guarantee across every crash or persistence failure. |
| **C07** | **Repaired.** Scheduling uses `CLOCK_BOOTTIME`; the bounded condition wait rechecks it after resume. |
| **C08** | **Partially repaired, with a regression.** Validation and bounded waits are present; malformed/stalled reports produce UNKNOWN and a fresh supervisor is selected. Killing the old supervisor can discard pending child collection: F-I16BR-A02. |
| **C09** | **Repaired within the built branches.** Tests now cover permission routing, context’s explicit `not_evaluated` retrieval field, log-writing narrowing, a non-bulk barrier at reserve, and a genuine authored dependent rendering `input deleted`. Context retrieval remains unbuilt. |
| **C10** | **Routing omission repaired.** I-188 explicitly proposes the §18 addition and names its reasons. The reading does not itself amend the ratified error table. |
| **C11** | **Targeted repairs present.** Local mode marks descriptors ≥3 close-on-exec; endpoint mode preserves the declared Unix role socket; standard socket streams are checked. Native netlink denials have a separate counter and deliberately do not fail the egress case. Privileged role migration and packet enforcement remain qualification obligations. |
| **C12** | **Partially repaired.** Copy isolation and control are present. The old X23 rerun record now correctly identifies its control. Native assertion retention remains defective; the checker’s retained 95-mutant run was not established by the inspected package. |
| **C13** | **Implementation inventories repaired.** HC-1(c), studies and assembled reconciliation are assigned to 16c. Owner Questions 13 remains the older frozen record; the next owner-facing record still needs to communicate the split. |

## 5. New findings

### F-I16BR-A01 — Medium, blocking: archive snapshot admission ignores allocation growth observed after its private sample

**Owner:** D4 implementation, under D4 §§14.5 and 16.

**Locations:** S/`archive.py:291–315`, `:493`, `:511–540`; related use in S/`replica_backup.py:397–445`; reading I-189. Test gap: T/`test_increment16b.py:229`.

`Admission.sampled()` creates a private directory-size snapshot. Its `charge()` adds only that writer’s bytes. Subsequent checks read current host-volume space but continue using that private allocation total. They neither consult the daemon’s newer sample nor expire the private sample.

**Concrete counterexample:**

1. An archive is exporting its snapshot. At a payload boundary, its private estimate leaves 2 MiB above the allocation reserve.
2. Another writer adds 3 MiB under the data directory. Restrictive/log writes are explicitly allowed to continue at the reserve.
3. The daemon monitor completes a new scan and observes the allocation below reserve. Host-volume free space remains plentiful.
4. The archive reaches `snapshot_admission.require(1 MiB)`.
5. The check still sees its old 2 MiB of headroom and permits `_write_file()`.

This can persist across subsequent payloads until their own charges exhaust the stale margin. A later unsampled check may abort the archive, but it cannot undo the period in which archive staging consumed protected reserve.

The initial build estimate is an admission check, not a reservation against concurrent writers. I-189’s “next off-transaction sample” does not update the already-created `snapshot_admission`. Consequently this is more than the unavoidable interval between a current measurement and a write.

**Why the tests miss it:** the new snapshot fixture checks its own charges and changing host free space. It does not introduce allocation growth by another writer while host space remains ample.

**Bounded repair:** make snapshot writers consume the current shared off-lock allocation measurement and applicable outstanding charges, with stale/unavailable refusal, while retaining their local staging accounting. Preserve the removal of directory walks from transactions. Add an archive-path fixture that introduces other-writer growth, publishes the newer sample, and asserts refusal before the next payload write.

This is a repairable regression in the requested archive-mode scope, not a proposed upstream limit.

### F-I16BR-A02 — Medium, blocking: timeout recovery destroys pending host-check collection ownership

**Owner:** D4 implementation, under §16.1’s retained child-collection duty.

**Locations:** S/`hostcheck.py:231–236`, `:175–184`; H/`upms_hostcheck.py:807–840`, `:946–959`. Test gap: T/`test_increment16b.py:411–436`.

On a transport timeout, the daemon calls `process.kill()` on the checker supervisor. `_collect()` then waits only for that supervisor. The actual check process, and any pending collection duty from earlier reports, belong to the supervisor being killed.

**Concrete counterexample:**

1. A check process remains in an uninterruptible wait. The checker reports it pending and retains its `waitpid` thread or `UNCOLLECTED` entry.
2. During a subsequent check, the same supervisor is delayed beyond the daemon’s transport deadline—for example, a deterministic stop of that supervisor while the daemon continues.
3. The daemon kills the supervisor, destroying its collector thread and pending-child bookkeeping.
4. `_collect()` waits for the killed supervisor only. A new supervisor knows none of the old check-process identities.
5. The old check process survives until its wait ends, without the promised UPMS collection owner. The replacement UNKNOWN report does not preserve that pending-child account.

Ordinary operating-system orphan handling does not implement the explicitly retained supervisor duty. The contract also permits report lateness caused by supervisor scheduling; this watchdog turns such lateness into loss of collection ownership.

**Why the test misses it:** its stalled substitute process has no check child and no collection duty from a previous report. Successful replacement therefore cannot discriminate this failure.

**Bounded repair:** separate bounded caller/report waiting from collector lifetime. Retire a stalled report channel without destroying the existing collection owner, or explicitly transfer child identities and collection responsibility before terminating it. Preserve the pending-child disclosure. Add a fixture with a real pending child across supervisor retirement and verify eventual collection.

The bounded UNKNOWN response and respawn behavior are useful; they do not justify losing an existing lifecycle obligation.

### F-I16BR-A03 — Medium, evidence limitation: the revised runner can discard the failing assertion

**Owner:** evidence tooling; residual A04/C12.

**Location:** `.dev/wip/c16b/inplace.py:40–46`, `:59–62`, `:67–71`.

`attribution()` splits output at unittest’s equals-sign separators, filters some lines, then records `body[-1]`. For the last failure block, that body includes unittest’s trailing run summary.

**Concrete counterexample:** an intended test is the only failure. Its output contains:

```text
AssertionError: 0 != 126
----------------------------------------------------------------------
Ran ... tests in ...s

FAILED (failures=1)
```

The recorded attribution ends with `FAILED (failures=1)`, not `AssertionError: 0 != 126`. The same loss occurs for a final setup/compiler error. Classification still treats a nonzero run with an intended test name as a kill.

Thus an unchanged control can pass, a later compilation failure can occur inside the intended test, and the row can report “killed” without preserving the exception needed to reject that attribution. I found no evidence that such a compilation failure actually occurred.

The result also hashes `src`, but not the copied guard or test bytes whose identity matters to these native runs.

**Bounded repair:** retain the complete intended failure block or parse its traceback/exception before the unittest summary; distinguish setup/compilation failures from behavioral assertion failures; bind guard and test bytes. Review any existing rows against raw output, rerunning only where attribution cannot be recovered.

Copy isolation and the unchanged control close substantial parts of A04/C12. They do not yet establish the promised assertion-bearing record.

## 6. Evidence and regression assessment

The static inventory contains **68 relevant mutants: 42 `c16b_` and 26 `c16br1_`**, split into **61 Python mutations and seven `guard.c` mutations**, matching the request.

The retained earlier suite log reports **805 tests, OK, one skipped**, with exit zero. That is evidence for the earlier candidate, not the repaired candidate.

At my last inspection, `.dev/logs/wt16b_unix3.log` had no terminal suite result. I did not establish completed current-candidate records for the 61-plus-seven mutant run. The request’s execution conditions therefore remain **unverified**, independently of the source-derived blockers.

The repair report records focused offline checks, builds, targeted mutation results and capability exclusions. I reviewed those statements as author-reported evidence; I did not reproduce them.

The changed tests improve several real boundaries:

- startup refusal before daemon creation;
- index publication refusal followed by staging cleanup and retry;
- capture/index admission without an admission-time directory walk;
- restrictive operations at reserve;
- malformed host reports and bounded caller waiting;
- descendant ABI notification and inherited-descriptor handling.

Their material remaining gaps include concurrent archive allocation growth, retained child collection across supervisor retirement, and reliable native kill attribution. The no-monitor fixture clock is deliberately frozen; those fixtures cannot establish production sampling cadence or expiry.

The manifest refusal fixture patches `_fresh` to supply an oversized manifest. It supports the size-refusal claim, not full-scale selection or replayability. The documentation’s continued limits are appropriate.

## 7. Decision

**NO-PASS for increment 16b within its stated scope at `93ab241028a18168fcad6f4332659b1f7bd9b10d`.**

The decision rests on the concrete trajectories in **F-I16BR-A01 and F-I16BR-A02**. They concern changed, implemented machinery. Both can be repaired within D4 without changing accepted authority.

A01, A02 and A03’s original targeted defects are repaired on static inspection. That progress does not close the regressions introduced by the broader repair.

Re-review needs the two implementation defects addressed and discriminating evidence, plus fulfillment of the requested whole-suite and intended-mutant-kill conditions with attributable records. X6, the manifest representation, pending owner rulings and qualification retain their stated boundaries. This review grants no owner acceptance, case closure, merge or deployment authority.

## 8. Closing disclosures

**Material findings.** F-I16BR-A01 through A03 above; the residual dispositions in §4; and the retained X6 and manifest limits. I launched no agents. No additional scientific result was produced. This final message is the requested review record; filesystem persistence remains with the receiving custodian.

**Realized results and null envelope.** I produced and ran no product results. I reviewed the repair report, the earlier suite’s terminal outcome, earlier native/X23 mutant records, and the unfinished current suite’s available tail. Materiality was assessed against resource-reserve protection, retained process ownership, truthful evidence and the scoped D4 contracts.

I did not inspect every raw historical log, execute PostgreSQL trajectories, measure pilot-scale timing, exercise privileged egress, verify the checker’s full mutant campaign, or establish current-suite completion. Within that bounded inspection, I found no further material result anomaly. This is implementation-review evidence, not qualification evidence.

**Variants.** I compared two source states—the baseline and repaired candidate—and inspected the repair and mutant alternatives statically. I executed no runtime, model, parameter or analysis variant and used no held-out data. The author reports seven local test snapshots, an instrumented guard diagnostic and 24 distinct exercised mutant variants; those are reported lineage, not my executions or a verified total search history. The 68-definition inventory counts each named mutation once and does not count reruns as new variants.

**Recorded tensions against D1/D2.** The blocking conclusions rely on D4, not a new interpretation of D1. D2 1.11 §8 and annex R15 inform the retained X6 limit.

I searched current and predecessor D1/D2 identities and relevant anchors in local semantic history, ratification/decision records, the earlier workplan review, the two first-round 16b reviews, implementation readings, evidence X6/C-16-14, owner questions and the language-tagging finding. I also checked the current D1/D2 file-history entries. This was a bounded search, not a reconstruction of the entire historical ledger.

The inspected records retain these distinct entries:

- **Sweep:** Sol’s SC-I16B-01, both first-round reviewer dispositions and I-186–I-189 leave implementation/accounting work open. I found no additional recorded tension establishing D2 §8 impossible.
- **Capture cost:** Claude’s 19 November language-tagging finding remains **Open**, bound to its recorded capture hash, D4 0.48 §§8.2–8.3 and core 6.29 latency targets. Its single-host synthetic observations constrain performance claims; this review does not close it.
- **Editorial debts:** Astra’s F-D122-01 and F625-01 remain recorded as editorial debts in owner ratification/decision records.
- **Historical semantic obligations:** the earlier Astra workplan review records D1 propagation obligations, deferred exchange work and SC-P6-01’s remaining operational evidence. I did not independently requalify those historical dispositions or use them as closure evidence here.

Asserter identities above are those stated in the records. External native issues and original owner conversations were not searched in this turn; no external issue connector was used. No new D1/D2 contradiction was established within the searched scope.

Memory supplied review-boundary guidance only; current findings and authority bindings were checked against repository files.

