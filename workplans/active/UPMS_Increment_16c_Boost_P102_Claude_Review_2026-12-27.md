# UPMS increment 16c · P102 Claude review · 27 December 2026

SSDP 7.2.1. Review of Codex's study-tool repairs against evidence 1.90 §6, D2 1.18 §§7.2, 10.6–10.8, bench plan 1.10 and profile 0.61. Probes: `scratch/rp102-probes`.

**Verdict: NO-PASS**, two musts. The six B79 repairs hold.

## Musts

**F-RP102-01 · One wrong field destroys a held-out bench.** `submit_bench` stores a packet unchecked in the only result slot. `compare-bench` then refuses it, retains `invalid_attempt`, and a corrected packet is refused. The slot is older; P102 adds four ways into it: a missing component time, a wrong `kind`, a missing absence field, latency for one configuration only. Seen in `bench.py`: one missing cold engine time among 240 queries loses the attempt. Repair (tried in a copy; all four then resubmit, and the 65 analysis and qualification tests pass):

```diff
 def submit_bench(...):
+    from .analysis import _bench_result
-    write(Path(root) / "results.json", {...})
+    slot = {"registration_digest": registration_digest, "units": units, "latency": latency}
+    _bench_result(record["settings"], slot, qualifying=True)
+    write(Path(root) / "results.json", slot)
```

`slot.diff` has the whole text, with the same line for `submit_comparison`.

**F-RP102-02 · A lost coordination episode raises the capture rate silently.** Two episodes, one with nothing captured, give 1/2. Without the failed one the report says 1/1 and names no gap. Report 2 claims a "coordination census"; nothing checks it. Repair (`coord.diff`, tried on one case; callers and tests must pass the roster):

```diff
-def coordination_report(episodes, *, versions):
+def coordination_report(episodes, *, roster, versions):
+    supplied = {row["episode"] for row in episodes}
+            "missing_episodes": sorted(set(roster) - supplied),
+            "unplanned_episodes": sorted(supplied - set(roster)),
```

## Limits and wishes

- **F-RP102-03, limit.** A slow incumbent alone (501 ms) makes the bench inconclusive, and the report does not say whose latency failed. Bench §5 item 7 says "every configuration"; item 1 tests only the variant. Name the reading; report `latency_pass` per configuration. Also, engine times of 5,000 ms beside a stated class p95 of 500 ms are confirmed.
- **F-RP102-04, limit.** Planning accepts one cohort under all three advantage labels. Print the mean observed advantage beside `pass_share`.
- **F-RP102-05, limit.** Context medians use known tasks only. With UPMS's costly task unknown, UPMS shows 30 and B1 45; complete data give 45 each. Only the counts show it.
- **F-RP102-06, limit.** Category sizes for validation may be any from 30 to 200 and are never compared with the drawn numbers. Rejections can only grow with `n`, so 200 covers every smaller size. "Rare" allows losses up to 50%. A two-point mixture of small gains and full loss is refused as "mixed", before sampling. The gate trusts the stored `max_log_k`.
- **F-RP102-07, wish.** The 28 conditions have three distinct margins, so three runs at 200 would say the same. One took 170 s and 27.6 MB. By extrapolation all need 80 minutes and 0.8 GB, reread at every later step.
- **F-RP102-08, limit.** Nine of my twelve faults survive the tests: overall size 200, rejection flag, upper bound above level, incomplete planning, extra-only context task, p95 as p90, shortcut stopping rule, audit coverage, two-point mixture. Seven of the builder's 75 kills only change the message.
- **F-RP102-09, wish.** A `k*` construction repeated after a transient error is not run again, so `k*` may stay unknown.

## Answers

1. **Nearby forms.** Duplicates, reordering and wrong labels were refused or harmless, except as above and when the two bench configurations' time records are exchanged (not noticed). A system without results and one seed too few give `inconclusive`.
2. **Good data.** Absence queries, abstentions, episodes without acts, failed tasks, unknown counts and an empty second review pass.

| New refusal | When | Data saved? |
| --- | --- | --- |
| Shapes, seeds, cohort inventory | Before calculation | Yes |
| Validation, shortcut and audit records | After them, before the held-out draw | Yes |
| Report identities, statement IDs, rosters | After the study | Yes, correct and rerun |
| Bench fields | After the held-out run | **No** (01) |

3. **Validation.** The overall 200, 20,000 draws, 99% bound and limits 0, 5 and 20 points are the texts'. Category sizes, shapes and B2 coverage are choices; report 1 names them, the README only the sizes. Seven bounds agree with 60-digit sums, 60,000 capitals with a separate float calculation (within 10⁻¹²). Rejection shares at the limits were at most 1.4%, against 2.5%.
4. **Replay.** Equal on a second run, after a move and in reverse copying order. Exchanged, repeated, missing or edited episodes: refused.
5. **Table.** Shortcut row: true. Bench row: true, see 03. Coordination: not true (02).
6. **Tests** take their expectations from the texts; gaps in 08. Less would do in 07.

## Closing statements

**Material findings:** F-RP102-01 and -02. **Realized results:** synthetic packets, 160 generated shortcut episodes, 360 generated episodes for form only, one full boundary condition, and the 144 study tests (pass). No shortcut score was read.

**Not examined:** the full gate with 28 conditions, a real adapter, process isolation, the leak detector, the phrase bank, a live bench. **Variants:** 12 bench packets, about 30 other packets, 12 one-edit faults and 2 repair trials, chosen for unchecked fields. One fault run was repeated after a shared-folder clash.

**Recorded tensions:** Searched local active records, owner records and semantic history for D1 F-45/F-46 and D2 §§7.2, 10.6–10.8. Found SC-D205-R3-01 (answered by D-207) and F-D207-R3-01 (open, editorial). Hosted issues were not reached.
