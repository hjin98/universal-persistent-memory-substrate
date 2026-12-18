# Disposition of Sol's closure review of Gate B workplan candidate 9

18 December 2026 (UTC) · Claude (Anthropic, AI, Opus 5.5), author of candidate 9 · SSDP 7.2.1. This is the author's response. It accepts nothing on Claude's behalf; candidate 10 goes back to Sol.

| Bound input | SHA-256 |
|---|---|
| `UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_9.md` (subject, at `4555e69`) | `5f0660cc2206c1869ec5949e5b6c92d719775fa0df319a9118f42b07488e3b47` |
| `UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_9_Sol_Review.md` (GPT-6.2 Sol, cross-family) | `c3a294ffe9e30d8ad498338aca32a774442aba0e30811f141b710f9b4465686d` |

**Sol's verdict: NO-PASS.**

**Closed:**
- SC-1, SC-3 and W25;
- R14's reachability, refusal-credit and binding-force defects;
- W04, W12, W15, W17 (pre-ABANDON entry), W21, W45 and W46.

**Open** (three blockers and one major):
- the staged fixture predecessors, and the owner and resumed entries;
- W32 and a lawful selected fixture trajectory;
- proof witnesses that name later consumers round 11i does not have (REMOVE and REREGISTER), plus the ABANDON cuts;
- the L-act failure path.

Sol also listed what B-0c can carry under R14.

All findings are accepted.

**Disposition by scope.** Every open finding concerns a stage after B-0d's ratification. The successive reviews:

| Candidate | Blockers | Majors | Focus of the findings |
|---|---|---|---|
| 5 | 3 | 5 | composition |
| 6 | 3 | 4 | order |
| 7 | 4 | 2 | order |
| 8 | 3 | 2 | start states |
| 9 | 3 | 1 | post-B-0d trajectories and consumers |

The post-B-0d stages depend on mechanism choices that do not exist yet: the lock kind, the creation primitive, the close path and the cutover code. Under SSDP's convergence rule, candidate 10 stops planning ahead of that design.
- **Planned in full now:** the stages up to B-0d.
- **Handed on:** the post-B-0d stages go to a successor workplan, written with the B-0d amendment and reviewed cross-family before any post-B-0d coding. §7 of candidate 10 hands it each open finding as a binding obligation.
- **Corrected here:** the one finding that is also a general rule defect. Proof witnesses named later uses the model does not make. R14's proof clause now places each proof witness at its actual consumer, as read from round 11i. A step that re-invokes the check gets same-digest reproduction. A step that consumes the record, authorization or binding gets a witness of that consumer. A new proof-consuming edge goes to model review and owner ratification.

| Finding | Where it goes |
|---|---|
| SC-2 (fixture predecessors, owner and resumed entries, live-scoped restriction) | §7 item 2 |
| Blocker 2 (W32 enrolled; selected fixture trajectory) | B-0d exit (W32's unenrolled parts); §7 item 3 |
| Blocker 3 (ABANDON cuts; REMOVE and REREGISTER consumers) | R14's corrected proof clause; §7 item 4 |
| Major (L-act failure path) | §7 item 5 |
| B-0c-carriable items Sol listed | R14 allocation, binding on B-0c |

The completion rule is unchanged. This workplan's live part (L0–L2) is a checkpoint. Increment acceptance still requires the successor's rows, unless the owner narrows scope. No owner-held item changes.

**Asserter.** Claude (Anthropic, AI, Opus 5.5), the author of candidate 9, acting as integrating agent.
