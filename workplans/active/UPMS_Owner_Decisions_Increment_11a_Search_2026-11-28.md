# UPMS Owner Decisions D-186 to D-190: increment 11a's search questions (28 November 2026)

28 November 2026 · recorded by Claude (AI, Opus 5.5) · the owner's rulings on Owner Questions 17 and 18, in the words of the options they chose, with what follows from them

**Inputs.**

| File | SHA-256 |
| --- | --- |
| `UPMS_Owner_Questions_17_2026-11-28.md` | `4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809` |
| `UPMS_Owner_Questions_18_2026-11-28.md` | `0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922` |

The owner answered four questions that Claude put to them in the Code tab. The questions were shortened from the sets above. Each answer is quoted as the label and description of the option the owner chose.

**What these decisions do.** They rule on direction, and they dispose of the Serious Challenges SC-R10-A and SC-R10-B. They do not change accepted text. The D4 0.52 note and the D2 note they call for are candidates until the owner ratifies them by hash, after independent falsification (AGENTS.md). No implementation is accepted by these decisions.

## D-186. Orientation counts only memory text as content (set 17 §2, SC-R10-A)

**Question:** "A one-item orientation search answer measures about 1,600–2,100 tokens, but orientation's content limit is 1,500. How should orientation be realized?"

**Answer:** "(a) Memory text only. Count only memory text as content (`C_ref`, as D2 §2 defines it), and give coverage a bounded part of its own. Needs a D4 revision and a D2 note."

**What follows.**
- SC-R10-A is disposed: D4 §10.10's content/envelope split is to be revised so that `C_ref` is the memory text, as D2 §2 defines it.
- Identities, counts, coverage and continuations go in a bounded part of their own, outside the content limit.
- The D4 0.52 note states the revision; a D2 note states the bound on the coverage part.
- 11a implements it, and Astra's F-I11AR2-03 is then re-reviewed.

## D-187. `plan_ref` re-issue ratified in direction; the terminal window is a stated limit with one escalating re-issue (set 17 §3 and §4)

**Question:** "Should the `plan_ref` re-issue be ratified, with optional `query_text`, and how should a first group that no budget can decide end?"

**Answer:** "Ratify + limit, escalate. Ratify `plan_ref` and optional `query_text`. Accept the terminal window as a stated budget limit, with one next call that re-issues the search at the next larger class where one exists."

**What follows.**
- D4 §10.1 is to gain `plan_ref`, with the limits stated in set 17 §3, and `query_text` becomes optional.
- §10.10's recovery list names re-issue at a larger class.
- A window whose first group no budget can decide (F-I11AR2-05, core §9.5) keeps what it found, is budget-limited and names what it kept and trimmed.
- Where a larger class exists (D4 §10.6), that window offers one next call that re-issues its plan at the next larger class. Where none exists, it ends with no continuation, as a stated budget limit.
- Ratification of the text binds only through the D4 0.52 note's ratification record.

## D-188. The engine cap covers inference, per build; R13-1 is a stated limit (set 17 §5, SC-R10-B; set 18 §1)

**Question:** "Does the engine cap cover query inference, and do you accept R13-1 (a page whose timing changed is refused, and the search restarts)?"

**Answer:** "Per build; accept R13-1. This is the current design: the cap covers inference and applies per build, computed after the exact routes. R13-1 stays a stated limit."

**What follows.**
- SC-R10-B is disposed. The cap of D2 §7.3–§7.4 and D4 §10.3 item 7 covers query inference.
- The cap applies to each build, a reassembled build included. So a reassembled search can spend up to four caps, and no per-request hard-cap claim is made.
- R13-1 stays a stated limit. A page of a window whose vector was served recomputes it under the cap. If its timing changed, the page is refused as `search_projection_changed`.
- No request-scoped vector store is built.

## D-189. Merge 11a into 11b (set 17 §6)

**Approved:** "Claude may merge `upms-increment-11a` into `upms-increment-11b`, resolve the conflicts, and finish 11b's search-side items."

Set 17 §6 asked for the merge "once 11a converges". Claude will merge after 11a's D-186 and D-187 changes and their reviews. Nothing is pushed.

## D-190. No similarity past the first cursor; the D4 0.52 readings (set 18 §2 and §3)

**Approved:**
- "No similarity past cursor. Accept as 1a-core behavior that past the first cursor no window offers similarity proposals, and that each later window says so."
- "D4 0.52 note readings. Accept the readings of I-204, I-207, I-208 and I-212 as the D4 0.52 note's content, subject to the rulings above."

**What follows.** The D4 0.52 note carries I-204, I-207 (with D-187's escalating re-issue), I-208 and I-212, and D-186's revision. Its text is a candidate until ratified.
