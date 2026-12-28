# P112 · Retrieval priority and overdue processing

28 December 2026 · SSDP 7.2.1 · Slice 1a-core, schema 51. D-208 and D-242–D-250 match the supplied authority
hashes, as does the D1 1.22 ratification. Authority for this change is D4 §16 and Amendment 2 draft 5, D2 §8 items
2 and 4, and W-103. [Authority check](../../scratch/logs/authority.log)

**Queue reading.** Today, `IndexJobs.lane` assigns scope/tier jobs and `IndexJobs.begin` selects spans. “Reached”
means an eligible exact hit or a similarity hit's eligible spans, including a chunk that matched an exact item. An
examined nonmatch generates no demand. The slice has explicit rebuild requests, retrieval demand, and the age sweep
for E1, E2 and local A. Decision-basis and review-obligation scheduling belong to a later slice. D4's purge,
capture and indexing gates still apply.

**Change.** Ordinary work takes hits ahead of age-ordered candidates for the same processing version, with explicit
requests ahead of hits. The sweep keeps its own lane and oldest-first selection. When the lanes need the same job,
a handoff to ordinary work uses measured sweep time and leaves time to earn the remaining window share. An
out-of-order batch advances no seek prefix. Current span generation, caller rights, tags, processor eligibility and
lifecycle gates govern selection and binding. The daemon keeps at most 1,024 deduplicated hints in memory and sends
no hint references, causes or counts in answers, status or logs. Restart drops the priority hints. Durable waiting
work stays on the sweep and a later hit can restore priority.

**Clock reading.** An open span obligation here is still-missing bound work on a surviving span, including work
waiting on a retry. Scope-wide requests retain their own request clocks. Owner `status.processing.due_work` marks
overdue when a proved waiting date exceeds 30 days. It uses the existing capture, analysis-change, restore and
embedding-eligibility clocks, with the existing model-observation limit. An uncertain cause cannot prove the
overdue flag.

**Diff and cost.** Source lines added/removed are `index_jobs.py` +115/−20, `resources.py` +24/−0 and `search.py`
+36/−3. The prior age-only ordinary selection and the two expected-failure marks were replaced. Six existing mutant
anchors moved with their source. Schema 51, the worker protocol and the protected paths are intact. The search adds
zero SQL and zero inference. An uncontended 250-run microbenchmark measured median collection and enqueue costs of
2.95 µs for one hit and 579 µs for 1,024 hits. [Cost log](../../scratch/logs/search-cost.log)

## Evidence and open findings

- The 34 selected P86 tests passed. W-103 covered E1/E2/A, explicit rebuilds, version isolation, lifecycle changes,
  private demand and the 30/31-day boundary. The shared-target simulation ran six ordinary and four sweep batches
  with a 20.0% sweep share. The 33 status tests and 72 waiting-coverage tests passed. Four sweep/order tests
  passed. Full X6 used 60 captures per simulated minute before the final hint version binding. The final-source
  rerun passed with that capture load omitted. [P86](../../scratch/logs/p86-final.log) ·
  [Status](../../scratch/logs/status-final.log) · [Waiting coverage](../../scratch/logs/search-waiting.log) ·
  [Full X6](../../scratch/logs/sweep-regression.log) · [Final sweep](../../scratch/logs/sweep-final.log)
- Four single-fault copies of P112 failed at their intended assertions.
  [Sweep first](../../scratch/logs/p112_sweep_first.log) · [Sweep starved](../../scratch/logs/p112_sweep_starved.log) ·
  [Overdue hidden](../../scratch/logs/p112_overdue_hidden.log) · [Search leaked](../../scratch/logs/p112_search_leak.log)
- W-106/C-9.3-10 still fails the two A-gap assertions on both baseline and P112. F-T111-01 and F-CI-02 remain
  outside P112. SC-I16B-01 remains open for D2 §13 lifecycle capacity and lock stalls beyond the lease allowance.
  [W-106 baseline](../../scratch/logs/w106-baseline.log) · [W-106 P112](../../scratch/logs/w106-final.log)

**SERIOUS CHALLENGE P112-01, D3/D4 privacy.** An observer who knows the competing work and observes normal
publication can infer a scheduling choice from which span becomes ready first. The private hints add no direct
disclosure. Ruling out the timing inference would require a shared publication or coverage rule.

**Realized results and null envelope.** Material findings were seek-prefix safety, shared-lane contention, version
isolation, mixed clock proof, the W-106 witness and the privacy inference above. The coverage fixture pins named
inputs across both selectors. No agents. The final evidence compares six source variants, comprising P112, four
independently planted descendants and the pre-P112 W-106 baseline. Results are synthetic PostgreSQL, local e5 and
injected-clock evidence. The full suite, T97 lifecycle scale, production and the P111 and reference-chunker suites
did not run. PostgreSQL used loopback TCP and the local Unix-socket fixtures used short paths. No selected test was
skipped for socket access.

**Tensions.** Searched the named authorities, local history, D-209, the Amendment 2 dispositions and T111 for
F-46.3, priority, overdue work and sweep coverage. Found the D-209 counts reading, F-CG-06/F-T111-02/03 and
SC-I16B-01. External trackers and private reviewer records were outside this search.
