# UPMS Retrieval Bench Plan, Change History (Candidate 1.1 → 1.2)

9 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.2 repairs SC-A40-01 and F-A40-01 of the Astra review `UPMS_D4_0_40_Retrieval_Repairs_Astra_Review.md`. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_1.md` | `3e6f915f9671d727b42128362741888e2e1d56d293e42056e661bf244fe5fe4f` |
| `UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` |

## Edits

### EB1.2.1 title

Was:

````text
# UPMS Retrieval Bench Plan, Candidate 1.1
````

Now:

````text
# UPMS Retrieval Bench Plan, Candidate 1.2
````

### EB1.2.2 Kind

Was:

````text
Change map: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md`.
````

Now:

````text
Revision 1.2 repairs the Astra review `UPMS_D4_0_40_Retrieval_Repairs_Astra_Review.md` (NO-PASS): admissibility on development data precedes any cost comparison, and the complete configuration is checked against the incumbent before the freeze (SC-A40-01); the latency limits are the pilot's targets, warm and cold, for every class (F-A40-01). Change maps: `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md`, `UPMS_Retrieval_Bench_Plan_Candidate_1_2_Change_History.md`.
````

### EB1.2.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_40.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_42.md` ("evidence §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_46.md`.
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` ("D4 §n"), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` ("evidence §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_47.md`.
````

### EB1.2.4 §2 O4

Was:

````text
measured both for every class and for `explanation` and `decision_basis` only | O1 |
````

Now:

````text
measured both for every class and for `explanation` and `decision_basis` only, under the same latency limits (§5 item 7) | O1 |
````

### EB1.2.5 §5 item 1

Was:

````text
1. **Within a stage**, on development data: a variant is preferred to the stage's current choice only if its mean unit `R1` is higher by at least the margin `δ` (proposed 2 percentage points), no language's `R1` falls by more than 3 points, and its p95 latency meets core §14.2's 500 ms warm for the classes it serves (2 s for a variant restricted to `explanation` and `decision_basis`). Otherwise the current choice stays. Where variants are within `δ` of each other, the cheaper one wins. In the removal step, a component whose removal lowers development `R1` by less than `δ` is removed.
````

Now:

````text
1. **Within a stage**, on development data. A variant is **admissible** against the stage's current choice only if its mean unit `R1` is higher by at least the margin `δ` (proposed 2 percentage points), no language's `R1` falls by more than 3 points, and it meets the latency limits of item 7. **If no variant is admissible, the current choice stays, whatever the costs.** Only among admissible variants does cost count: those within `δ` of the best admissible variant's `R1` are compared by cost, and the cheapest wins. In the removal step, components that differ from the incumbent are tried for removal one at a time in a fixed order recorded before the step; a component is removed only if the configuration without it loses less than `δ` of development `R1` **and** stays admissible against the incumbent. Before the freeze, the complete configuration is checked against the incumbent on development data under the same admissibility conditions; if it fails, the incumbent stays and nothing is frozen. The examples of item 8 are part of this rule.
````

### EB1.2.6 §5 items 6 to 8

Was:

````text
6. **Values.** `δ`, the language limit, the latency limits and the held-out minimum are the author's proposals; the owner sets them before the freeze (D-122).
````

Now:

````text
6. **Values.** `δ`, the language limit and the held-out minimum are the author's proposals; the owner sets them before the freeze (D-122).
7. **Latency limits.** Every configuration, for every class it serves, must meet core §14.2's pilot targets as profile §2 carries them: retrieval p95 at most 500 ms warm and at most 2 s cold, excluding remote inference and source fetch. Both are frozen with the configuration and checked warm and cold, on development data for admissibility and on the held-out run for confirmation. D2 §7.3's class engine caps are execution caps, not latency targets, and relax neither; a configuration restricted to `explanation` and `decision_basis` meets the same targets. Relaxing a target needs an owner decision and a profile revision first.
8. **Examples** (incumbent `R1` 60%, `δ` 2 points, every variant within the language and latency limits):

   | Case | Development results | Decision |
   | --- | --- | --- |
   | A cheaper nonwinner | Challenger 60%, cheaper than the incumbent | Not admissible: the incumbent stays |
   | An eligible cheaper winner | Challenger A 63%, costly; challenger B 62.5%, cheaper | Both admissible; B is within `δ` of A and cheaper, so B is chosen |
   | Removal that would destroy the margin | Configuration with components A and B at 62.5%; without A, 61.9%; without B, 62.1% | A is kept, since without it the configuration is not admissible; B is removed, leaving 62.1% with A alone (B's removal lost 0.4 points and the rest stays admissible); the final check passes at 62.1% |
   | A configuration that fails the final check | Stage choices leave a complete configuration at 61.5% against the incumbent | Not admissible: the incumbent stays and nothing is frozen |
````

### EB1.2.7 §9 question 3

Was:

````text
3. Do you accept the proposed margin of 2 points, the language limit of 3 points, core §14.2's latency targets and a held-out minimum of 60 independent units, or set others?
````

Now:

````text
3. Do you accept the proposed margin of 2 points, the language limit of 3 points and a held-out minimum of 60 independent units, or set others? The latency limits are core §14.2's, unchanged.
````

### EB1.2.8 Appendix A

Was:

````text
for revision 1.1, the Astra review of 1.0.
````

Now:

````text
for revision 1.1, the Astra review of 1.0; for revision 1.2, the Astra review of 1.1, core 6.26 §14.2 and profile §2.
````
