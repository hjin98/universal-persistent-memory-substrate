# P95 · Worker admission, upgrade refusals and earlier confirmations

27 December 2026 · SSDP 7.2.1 · Codex implementation for Claude review

Verified D-242 through D-244's six hashes for D4 0.86, evidence 1.90, all eight
points of Amendment 1 with 6(a), core 6.35, annex 6.33 and profile 0.61. No specification
change or migration. Source including README gained 127 lines and lost 43.
[Source hash](../../scratch/logs/source.log)

- **F-CL-01, must.** The authenticated greeting binds registry names and digests,
  analyzer, extractor, embedding identities (model, tokenizer and passage rules)
  and compiler. Missing or different bindings log `worker_build_mismatch` and
  refuse with `schema_unsupported` before scheduling, publication, lease polling,
  A or E2 work. The worker names each attempt. Purge, label embedding and deferred
  detection run in the admitted daemon. Language and backup helpers use private
  parent channels. Previously mislabeled parts still need the README rebuild.
- **F-CL-02.** Upgrade refusals give an action, with a fallback for reasons forwarded
  by the installed host protocol. `maintenance_profile` names `archive_mode=off`
  first. README now covers maintenance settings, restart and unverified shutdown.
- **F-CL-03.** Startup accepts the earlier immediate digest only when the fresh
  targets, affected units, visible effects, rights and immediate class match.
  Changed bindings still give `preview_changed`. Unsubmitted previews and
  undecided schedules from older builds were outside this repair.

**Realized evidence and variants.** Schema-40 `d623bf4` gave `0, exact` on the
inherited Han example. After repair its greeting was refused, unbuilt counts
stayed unknown and the matching worker gave `1, exact`. Both `d623bf4` and
schema-45 `d0a90b4` gained archive-setting and unwritable-mark guidance.
Separate starts from each earlier undecided entry gave void before and commit
after the repair. Eight source states covered the two earlier releases,
baseline and repair, and four faulted descendants. Three interim repair
revisions exercised earlier guidance wording or helper placement. Reused fixtures covered
seven stale greetings, a matching control, a missing attempt and two earlier
confirmation controls. No held-out data was used.
`baseline-{a,b}.log` and `followup-{a,b}.log` preserve the historical probes.

**Whole modules.** `test_index` and `test_p95`, 55 passed. `test_readers` and
`test_p83`, 49 passed. `test_worker_leases_db`, `test_serving_exclusion_db` and
`test_daemon`, 141 passed. `test_upgrade_one_transaction` and
`test_migration_contract`, 81 passed. `test_deletion` and `test_bulk_delay_db`,
114 passed. At most three runners used `nice -n 19`. An initial index fixture
forwarded the attempt to a direct service call and was corrected. The early harness
used system temporary storage for socket length. The historical copies were removed
and all five P95 tests passed again with workspace-backed sockets.
[Logs](../../scratch/logs/)

**Planted faults.** `p95_worker_build_unchecked` admitted stale greetings,
`p95_worker_attempt_invented` created a job without a named attempt,
`p95_upgrade_hint_missing` lost the maintenance guidance and
`p95_earlier_confirmation_voided` rejected an unchanged confirmation. All four
failed at their intended assertions. All 4,760 mutant anchors were valid.

**Material findings and null envelope.** The three reproduced findings above
are the material product findings. No agents ran. Disposable fixtures cover the
named paths. Live remote backup, Gate B host operations, other earlier releases,
the reference chunker modules and full qualification were outside the run.
Claude review remains open for F-CL-01 through F-CL-03.

**Recorded tensions.** Searched D1 1.22 F-44 and F-53, D2 1.18 §§3–4, local
workplans, reviews and semantic history. Found Codex's F621-01 on resource
equality, qualified in evidence T148/T167, and the CL exact-count violation
reproduced here. Found no conflict in the accepted words governing the repairs.
Hosted issues, private discussions and unindexed predecessors were outside reach.
