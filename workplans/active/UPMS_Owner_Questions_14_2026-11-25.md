# UPMS Owner Questions, Set 14: Increment 16b (25 November 2026)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

This set follows set 13 (`UPMS_Owner_Questions_13_2026-11-24.md`). Its questions stand. **One correction to set 13 §4:** the study machinery and the assembled closure did not go into 16b. Claude split the rest of increment 16 again under D-147:
- **16b, reported here:** the parts whose operations already exist;
- **16c:** the study machinery, the assembled closure with Appendix B's reconciliation, X6, and HC-1(c)'s whole-entry-point tracer. Like 16b's own closure, 16c needs 10b and 11.

## Where increment 16b stands

| Item | State |
| --- | --- |
| Scope | The command line (D4 §20) for built operations; resources and backpressure (§16) whose owners exist; the host check wired to `upmsd` (§16.1); and the egress-deny machinery (profile §3.1). No case closes at 16b (workplan §4.1). |
| Build | GPT-6.2 Sol in `.dev/wt16b`, then two repair rounds, the second in `.dev/wt16b2`. Also three test-fixture fix rounds after Claude's PostgreSQL runs. |
| Reviews | Round one: Astra NO-PASS (egress guard, startup disk margin, publication admission), independent Claude PASS conditional with 13 findings. Round two: Claude PASS conditional, Astra NO-PASS (stale archive sample, host-check collection). Round three: **both PASS**, conditional on the suite and mutants, at `5dcf8ef`. |
| Whole suite (Unix sockets, alone) | 829 tests, OK, 1 skipped, at `467510f`: `5dcf8ef` plus test-fixture fixes |
| Hand mutants (Unix) | **All 78 `c16b_`, `c16br1_` and `c16br2_` killed by their intended tests.** This includes the 9 egress-guard mutants, each run on its own copy of `tools/egress` and killed at a behavioral assertion. 26 were rerun after the fixture fixes. |
| Host checker's own campaign | Control 196 tests OK; **95 of 95 mutants caught** at `5dcf8ef` (`tools/hostcheck/mutants_result_5dcf8ef.md`) |
| Branch | `upms-increment-16b2` at `c93f4ae`. It carries everything from 10a to 16b. |

The reviewers' conditions are met.


## 1. Large deletions and the 1 MiB recovery-log entry (SC-I16B-02)

**The gap.**
- A deletion's barrier and schedule are each one recovery-log entry, and the implementation bounds an entry at 1 MiB.
- That holds about 4,000 to 4,700 units. So a whole-scope deletion of the pilot's personal scope at the corpus envelope (about 100,000 event revisions) is refused with `plan_invalid{deletion_manifest_limit}`, before its barrier.
- **Nothing is acknowledged or lost; the deletion simply cannot be made.** BULK-1's 1,000-revision fixture fits, so BULK-1 alone does not reveal this. A test now asserts the refusal just above 1 MiB.

**The reviewers:**
- **Both:** a limit of the implementation, not a defect in accepted authority. D4 §14.1 sets no entry size.
- **The independent Claude reviewer:** a larger per-kind bound for deletion entries is within D4's delegated space, subject to the 5 s off-site copy deadline. A chained, multi-entry representation needs a D4 reading, because D4 §14.2 has each decision decide exactly one operation entry.
- **Astra:** raising the bound only postpones the problem. The repair belongs in the D4 recovery representation. A permanent selection limit would change the public contract.

**The options:**
- **(a)** A per-kind entry bound for deletion entries, sized to the envelope (about 40 MB at 1 million records), as a D4 implementation choice. The off-site deadline must be rechecked.
- **(b)** A D4 0.52 reading for a chained representation: one logical operation across several bounded entries, with exact targets, authenticated completeness, and crash and replay behavior.
- **(c)** A stated maximum deletion population, as a public contract change.

**Recommendation:** (b) in D4 0.52, with (a) as an interim if a pilot-scale whole-scope deletion is needed sooner. BULK-1, X5 and T84 cannot close at the corpus envelope until one is chosen.

## 2. The age sweep's 20% share (SC-I16B-01, X6)

**The gap.**
- D4 §16 asks for at least 20% of processing capacity for the age sweep. X6 measures that in worker-seconds per ten-minute window under sustained higher-priority work.
- 16b reserves a lane, but cannot establish the share. Tier 1, the embeddings that the sweep chiefly serves, arrives with 10b. A purge-active scope also refuses indexing, which can give the sweep 0% in that window.

**The reviewers:** both find it a limit, not a defect in accepted authority. 16c owes bounded, resumable span batches and ten-minute worker-second accounting.

**The question, for the evidence owner:** what X6 counts when purge holds a scope (excluded from capacity, or excused), and whether lock-wait time counts as sweep service.

**Recommendation:** decide it in evidence 1.54 with D4 0.52. Neither result changes D2's reserved-share rule.

## 3. A new error code (`processing_deferred`)

`upms rebuild` at saturation returns `processing_deferred`, which D4 §18's table lacks (reading I-188).

**Recommendation:** add the row in D4 0.52.

## 4. Recorded limits and an observation (no decision needed unless you disagree)

- **Disk sampling (R1 and L-I16BR2-A01).** When one walk of the data directory takes more than about 2 s, ingestion is refused for a short window in each cycle, for example 1 s in 4 at 3 s. This fails closed, and `upms status` shows `walk_seconds`. Pilot-scale walk time is unmeasured.
- **On-demand host check after a respawn (R2 and L-I16BR2-A02).** The first on-demand check after a supervisor retirement can report every check `UNKNOWN` ("supervisor unavailable") if spawning and readiness take longer than about 0.5 s. This fails closed.
- **Archive writes after the snapshot (O1).** They are not charged to the shared disk sampler. Ingestion admitted in the next sampling lag may overrun the reserve by at most that lag's volume.
- **Terminal-only deletion confirmation is a property of the `upms` front end.** Any client holding the owner credential can call `delete_confirm` without a terminal. D4 requires only the preview, the token and re-evaluation.
- **The egress machinery's observation limits on this host.** Compat, x32, netlink, declared-role and filter-installation denials are observed here. Real packet enforcement, cgroup attachment and backup-role migration are for increment 20's qualification run.
- **Observation: overview latency.** Since 16b, a running daemon walks its data directory every second and runs the host check at start. In the final suite, three overview behavior tests ran out of the overview's 200 ms read budget when run alone. Their fixtures now inject a non-expiring scan clock; the dedicated deadline tests still use the real cutoff. Whether the background work materially delays real overviews should be measured with T168 at pilot scale.

## 5. What comes next, and the branches

- **16c and the assembled closure wait on 10b and 11,** which still wait on your permission to download the embedding model and the pinned tokenizer (set 10, question 4). Until then, no further Slice 1a-core increment can be built without them.
- **The branches.**
  - `upms-increment-16b2` carries everything from 10a to 16b, in one line.
  - `upms-increment-16b` holds 16b's first build and round-one repairs, which `-16b2` contains.
  - The 16a tip `upms-increment-16r` is an ancestor of both.

  Merging stays your decision (set 12, question 7). **If you merge, merge `upms-increment-16b2`.**
