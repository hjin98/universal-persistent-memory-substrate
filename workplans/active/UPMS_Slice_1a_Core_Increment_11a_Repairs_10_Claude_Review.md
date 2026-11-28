# UPMS Slice 1a-core Increment 11a Repairs Review, Round Ten (Claude, not independent)

*Recorded by the implementing session from the reviewer subagent's final report, unedited in substance. The reviewer was a fresh Claude (Opus 5.5) subagent with a read-only brief; it is the implementer's model family, so this review is **not independent** (AGENTS.md).*

**Recommendation: NO-PASS for commit 649e6b9 within its stated scope.** The repairs for F-I11AR2-01 and -02 hold. F-I11AR2-04's repair creates a new High-severity dead end (R10-1). F-I11AR2-03 and -05 are only partly repaired, and what remains violates the contract without owner ratification.

- **Reviewer:** Claude (Opus 5.5). This is the same model family as the implementer, so the review is **not independent**.
- **Method:** SSDP 7.2.1. Read-only: code reading and git inspection only. No tests, mutants or probes were run, and nothing was written to the repository.
- **Subject:** worktree `.dev/wt11a`, branch `upms-increment-11a`.
  - Commit under review: `649e6b9d7a9c1063e2a67f4b187ee09542481d7a`
  - Base: `acce18d1ae2b0a236667adc28ffc1cf5a458f949`
  - The worktree HEAD equals 649e6b9. Only `.claude/` and `.mcp.json` are untracked.

## SERIOUS CHALLENGES

**SC-R10-A: orientation cannot be realized under the current C/E partition (D4, with D2).**
- D4 §10.5 requires every field of `MemoryResult` to be present.
- D4 §10.10 defines the control envelope as {status, sizes, bounds, next_calls} at ≤256 reference tokens, and makes everything else content.
- D2 §7.3 gives orientation C ≤ 1,500.
- D2 §2 instead puts "identities, counts and coverage, … continuations" into E.
- Under the implementation's reading (D4: coverage is content), the commit's own measurement (I-212) and test (`AstraTwoOther.test_F_I11AR2_03…`, which asserts `estimated_content_ref > 1500`) show that an orientation search finding anything can never return an item.
- Under D2 §2's reading, the same material overflows the 256-token envelope.
- Either way, the authorities together cannot be met for orientation.
- The commit files this as an "owner question" in a README reading. Under AGENTS.md it should be raised as a SERIOUS CHALLENGE to D4 (the §10.5/§10.10 partition and field set) and D2 (§2 E, §7.3 orientation C).
- Until then, the recovery call in effect turns every orientation search with a hit into a recall search.

**SC-R10-B: does the engine cap cover query inference? (D2)**
- For the cap: D2 §7.3/§7.4 cap "elapsed engine time", and D4 §10.3 item 7 caps execution. Astra's F-I11AR2-04 and this repair read these as covering query inference.
- Against: D2 §2 defines t(π) as "§12's engine component". D2 §12 lists the engine (segment probes, postings, checks) separately from "similarity search" and "remote inference". D4 §10.6 accounts the query embedding under T (tokens).
- No owner ruling binds either reading. The choice is material: the stricter reading, as implemented, causes R10-1.
- Route to D2 for a ruling. R10-1 is a defect under either reading.

## Findings

### R10-1: High, blocking. The shared deadline lets the query embedding consume the whole cap; the exact route then runs with zero budget and the answer has no continuation

- **Owner:** D4 (core §9.5, D2 §7.4, D4 §16).
- **Locations:**
  - `src/upms/search.py:1533` (deadline), `:1536` (query vector), `:1543` (`budget=max(0.0, deadline - now)`), `:663/:667` (`work_budget` mapping), `:849` (scope loop skips every scope), `:1030–1057` (no `budget_block` on an empty stream), `:1793–1813` (no token).
  - `src/upms/embedding.py:215`.
  - `src/upms/delivery.py:235–276` (the reassembly loop calls `build` again).

**Trajectory:**
1. Orientation (cap 0.2 s): a query inference taking ≥0.2 s, or any embedding timeout at recall (cap 1.0 s equals `FOREGROUND_SECONDS`, so `limit = remaining`, and a timeout maps to `work_budget`).
2. `execute` gets `budget = 0`, so `deadline == started`.
3. Every scope is skipped before eligibility (`:849`). The coordination population stops at its first check and returns `[]`. `items = []`, `blocks = []`.
4. The block loop never runs, so `budget_block` stays `None`. There is no `shrink`, no `resume` and no `next_cursor`.
5. In `_content`, `extra = None`, so no continuation token and `next_calls = []`.
6. The result: `budget_limited`, no items, total `0 lower_bound`, no next call, although a matching record exists.
7. Repeating the request is again a first window, so it recomputes the embedding and reproduces the outcome.
8. The same applies to a reassembled build (`release.Reassemble`), which now gets only what is left of the deadline.

Before the repair, an embedding timeout at recall left the exact route its full 1 s, with similarity named unevaluated. This is therefore a regression on the default class.

`AstraTwoOther.test_F_I11AR2_04…` executes exactly this path in both subtests (0.8 s inference, and a cut inference). It asserts only the events and status, so it enshrines the dead end.

**Bounded repair:**
- Do not let the similarity prerequisite starve the exact route. Either run the exact routes first and give inference what remains, or reserve an exact share.
- Whenever a budget stop leaves the stream unreached (no items fixed), issue a continuation at the same cursor marked as a later window, so it computes no vector. A `b`-style flag would serve.
- Extend the F-04 test to assert a continuation and a walk that reaches the record. Add a recall-class embedding-timeout case.

### R10-2: Medium, blocking (F-I11AR2-05 residue). Halving the first block cannot progress when the stop's cost does not depend on block size

- **Owner:** D4 (core §9.5, D4 §16); D3 for the stated limit.
- **Locations:** `search.py:845–881` (per-window fixed work before blocks), `:922–931` (the check at the start of a block), `:1043–1055` (shrink), `:1807–1811`. README I-207.

**Trajectory:**
1. Eligibility for the reader's scopes (or the coordination population, or identifiers) takes longer than the cap. Example: orientation over a large population; the first block holds 256 items in 200 groups.
2. W1: the deadline passes in fixed work. The first block's start check fires, so `lowest = [block0[0]]` and `first = 0`. The block shrinks to `b = items of 100 groups` and nothing is released.
3. W2 repeats the same fixed work, stops in the same place, and halves to 50 groups, and so on.
4. After about 8 calls, each spending the full cap and releasing nothing, a one-group block is reached. That is the terminal unordered window, with nothing found and no continuation: exactly the loss Astra described.
5. The same holds when the per-block cost is a whole-segment decode (I-207's own "other stated limits"). A smaller block touching the same segment costs the same.
6. Stops before any item is fixed give an empty stream with no continuation at all (see R10-1). I-207 does not state this.

I-207 presents halving as the treatment for stops in "fixed work … or the evaluation of its first block". For the fixed-work cause this is not true; only termination holds.

The one-group terminal outcome is still stated as a limit "against core §9.5's continuation token and D4 §16". That is a contract violation without ratification, so it still blocks, as Astra ruled.

The F-05 tests charge time only on span reads (`stopping_reads`, per-read jumps of `now`). All fixed work is free under the frozen clock, so they pass for the one cost model under which halving works.

**Bounded repair:**
- Do not halve when the stop precedes evaluation of block 0. Go straight to the honest terminal outcome.
- Or make fixed work resumable or carried across the chain.
- Correct I-207 to state the fixed-work, segment-decode and empty-stream residues.
- Obtain the owner/D3 ruling on the terminal outcome.
- Add a test that charges time in eligibility or the coordination population.

### R10-3: Medium, blocking pending owner. F-I11AR2-03 is half repaired, and its executable call relies on an unratified interface extension

- **Owner:** D4.
- **Locations:** `search.py:72` (`REISSUE_ARGUMENTS`), `:1574–1591` (`_reissued`), `:1841–1863` (`_recovery`); `mcp.py:160–163`; README I-212.

What is repaired: the recovery call is now executable. `load_plan` binds principal and session (`:1455`), the argument set is restricted, and `mutating_command` is refused. Larger-class and `max_content` recovery are tested.

What remains:
- Astra's second requirement, "reduce response overhead or obtain an owner-approved representation/budget change", is not met. Orientation still returns no item (SC-R10-A). The offered call is a class change to recall, which D4 §10.10's list of next calls ("a narrower request, a smaller layer, or escalation") does not name.
- `plan_ref` is a new `search` request field that D4 §10.1's contract signature lacks. I-212 says "proposed", but the field is served.
- The MCP schema no longer requires `query_text`, which D4 §10.1 lists as required.
- Neither interface change is ratified.

**Bounded repair:** obtain the D4 owner's ruling on `plan_ref`, the optional `query_text`, and class-changing recovery calls, together with SC-R10-A. Until then, record F-03 as open.

### R10-4: Medium, non-blocking. A search whose first window shrinks never serves similarity proposals, and I-207 says otherwise

- **Owner:** D4.
- **Locations:** `search.py:839`, `:1151–1153`, `:1536`, `:1208–1224` (similarity's per-scope deadline check); README I-207 ("…serves no proposals, which the first window served").

**Trajectory:**
1. A shrink requires a work-budget stop, so the deadline has always passed before the similarity route runs.
2. In the first window, every scope's similarity is therefore `work_budget` (or the vector itself was cut), and no proposals are served.
3. Every later window, including the shrunk window at the same first cursor, is `later` and reports `first_window_only`.
4. Proposals are never evaluated for that search, and windows after the first read as if they had been served.

This is no regression against the old terminal case, but the README claim is false and the coverage misleads.

**Bounded repair:** while no proposals have been served, keep the shrunk first-cursor window as the proposal window. There is no duplicate risk, since none were served. Alternatively, carry an explicit "similarity never evaluated" state, and correct I-207.

### R10-5: Low, non-blocking. `key_unavailable` accounting

- **Owner:** D4 (§10.5 counts, RT5).
- **Locations:** `search.py:740–746`, `:881`, `:1893–1908`, and `AVAILABILITY_REASONS`.

Each readable record with an unreadable key:
- adds one separate, unaggregated skipped entry;
- is left out of `coordination_records`, which can still be reported as `exact`;
- is counted in neither `unavailable_coordination_records` nor `unavailable_parts`.

Many such records grow the coverage linearly. This can make every page `NothingFits`, and once no class holds the page, `_recovery` returns `[]`.

Also note: one such record makes every search of that reader incomplete for any query, because the key check runs before matching. That is conservative and correct, but heavy.

The confidentiality check passed: there is one registry row per `key_id`, and the entry names no scope or key detail.

**Bounded repair:** aggregate into one part with a count of readable records (allowed by RT5), and include them in the coordination count or mark it `lower_bound`.

### R10-6: Low, non-blocking. Test and mutant weaknesses

- The F-04 test runs R10-1's dead end and asserts nothing about the continuation or whether exact work ran.
- `test_F_I11AR2_05_every_window…` asserts that continuation tokens are unique. Tokens carry a random nonce (`tokens.py:75`), so this is vacuous; only `bounded(30)` checks termination.
- The F-05 cost model is per read (see R10-2).
- `AstraTwoOther` shares one tenant. F-02's permanently unreadable key makes every later F-03/F-04 search carry a `key_unavailable` part. This does not decide any assertion, but it couples them.
- Two paths have neither a test nor a mutant:
  - `issue()` injecting `b` into page-continuation tokens of a later window with a shrunk block (`:1781–1784`). Dropping it would surface as `search_projection_changed`.
  - The `except UpmsError` → `work_budget` mapping, independently of `remaining`.
- The F-03 test enshrines the orientation failure as expected behaviour.
- No suite or mutant results are recorded at 649e6b9.

### R10-7: Low, non-blocking. Deadline boundary details and README precision

- The deadline starts after `check`, compilation, `readable_scopes`, `record_plan` (a commit), and continuation token and plan verification.
- It now includes `_scopes_of` and `release.hold`.
- Page continuations of the first window recompute the embedding under the shared deadline. Inference latency variance therefore moves the exact stopping point, which raises the rate of `search_projection_changed`.
- I-212 says a re-issue "may change only its class and page size", but `min_position` is also accepted.

## Disposition of F-I11AR2-01..05

| Finding | Disposition at 649e6b9 |
|---|---|
| F-I11AR2-01 hidden-row checkpoint | **Repaired.** The `for … else` final check makes the same-stop worlds (0 vs ≥256 trailing or interleaved hidden rows) produce the same skipped part, `records_complete` and found set. Under the resource-outcome boundary, hidden-row work can still change the outcome, which T167 permits. The test is discriminating and the mutant `c11a_r10_no_final_check` is apt. |
| F-I11AR2-02 unreadable key | **Repaired** (no silent removal, no absence, total `unknown`). Accounting residue in R10-5. |
| F-I11AR2-03 response size and recovery | **Partly repaired.** The recovery is executable but depends on an unratified `plan_ref` and schema change. The orientation size half is open (SC-R10-A, R10-3). Blocking. |
| F-I11AR2-04 query embedding deadline | **Mechanism implemented as requested, not closed.** It introduces R10-1 (High), and the upstream reading is ambiguous (SC-R10-B). Blocking. |
| F-I11AR2-05 first-block continuation | **Partly repaired** for stops whose cost scales with block size. Not repaired for fixed-work, segment-decode and empty-stream stops, and the one-group terminal outcome remains unratified (R10-2). Blocking. |

## Evidence limits

- No tests, mutants or probes were run. The database suite was off-limits, and I did not build a substituted-storage harness.
- Every trajectory above comes from reading code paths. For R10-1, the commit's own F-04 test executes the path, but I did not observe its output.
- No token measurements were made. I relied on the commit's I-212 numbers and Astra's.
- I did not measure e5 inference latency, so how often R10-1 occurs at orientation is unknown. For recall timeouts it is certain by construction.
- I did not review `index.Snapshot`, `jobs.evaluate`/E2 internals, the internals of `similarity.published_vectors`, the release/allowance code beyond `delivery.read`, or the MCP tool-definition size test (CM-7).
- From 11b I compared only its `key_unavailable` code.
- Owner Questions 16 and the earlier Claude review records were not re-read.

## Files read (SHA-256)

Repository root:

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_Astra_Review.md` | `ff06b9a0b2890908ac997d619220325d3a2de5a00d545f3eb3326cd0c044d4fc` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (§10.1–§10.10, §16) | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` (§2, §7.1–§7.4, §12) | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` (§9.5) | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` (T148, T167) | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` (F-46 heading only) | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

Worktree `.dev/wt11a` at 649e6b9:

| File | SHA-256 |
|---|---|
| `src/upms/search.py` | `39c1a31c4d7ac4545dd479a53ba48d618cac9ad720a96046d301fd8f1b209fd6` |
| `src/upms/embedding.py` | `69cdc7df5726d8e757ba7657db958f78a41ee8cde71983613e6413dfe9167e2c` |
| `src/upms/mcp.py` | `dc84ddf042839cd71ad670e57412da0fe55d7328114eae1ee0afe708455b1197` |
| `src/upms/README.md` (I-204, I-207, I-208, I-212) | `87b108c47e1d03476319a36c6c9daeaf70c5cba3dfee57b45dee29951a97e999` |
| `src/upms/delivery.py` | `b9a8855c2cf7c822ae2c369ce5c08f50ee12a9a2547d14ff2a60ad4ab4625b84` |
| `src/upms/coordination.py` | `bf63c584e94ad291a8d666c8de91a3d716b3f99aa6fdb7b612e8deda8a701494` |
| `src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` |
| `src/upms/daemon.py` (`op_search`) | `54c33a4f5ee0ceadd6b025f65cf39466e5f4ed15fc6e90c321c32986607c1a0a` |
| `tests/test_increment11a_db.py` | `e5fa7a335c42d676fa14174221149ae0c227894cfe52c19545b7d8f19f71f438` |
| `tests/review_mutants.py` (c11a_r10_* and moved anchors) | `366385b1389e5ced18ce7aa6713a5bd5a17c7c8d083b7a4f3e6ab47e0b7e7012` |
| `tests/README.md` | `0c6bc7a788b53ed2df34ffb9fbf652c4d2991ffb75ea2eccd58fa7fd49af6b67` |

Also read: `git diff acce18d 649e6b9` in full, and `.dev/wt11b/src/upms/search.py` (`key_unavailable` excerpt only, 11b at `c0b0547`).

## Required disclosures

**Material findings.** SC-R10-A and SC-R10-B, and R10-1 to R10-7 above. The material ones are R10-1 (zero-budget exact execution with no continuation, introduced by the F-04 repair), R10-2 (the F-05 residue is larger than I-207 states and is still unratified), R10-3 (the F-03 size half is open, and `plan_ref` and the optional `query_text` are unratified) and R10-4 (no proposals in shrink chains; the README claim is false). No tools or agents beyond read-only shell inspection were launched.

**Realized results and gate evidence.** None. I produced, ran and prepared no realized results or gate evidence. I reviewed source and test code and the commit diff only, and no recorded results exist at 649e6b9. Null envelope:
- Examined: code paths of the five repairs and their tests and mutants, and the authority sections listed.
- Not examined: executed test outcomes, mutant outcomes, latency or token measurements, database integration, E2/Snapshot/similarity internals, T148/T167 realization beyond reading.

**Variants.** No analysis, pipeline, preprocessing, model or parameter variants were evaluated: count 0. I reasoned through several hypothetical trajectories (hidden-row placements, inference durations by class, fixed-work versus per-read stop causes, reassembly) by code reading only. There was no selection criterion over data, no held-out data, and no lineage beyond this review.
