# UPMS Slice 1a-core Increment 9 Second Repairs Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude Opus 5.5 (`claude-opus-5-5`), Anthropic family. The repairs are by GPT-6.2 Sol (OpenAI family), so this is the outside-family review.
- **Harness:** Claude Code (Claude Agent SDK), as a read-only review subagent. The `software-design` independent implementation-review procedure applies under SSDP 7.2.1; no `protocol_version` is assigned.
- **Date:** 23 November 2026.
- **Read-only:**
  - I created, edited, renamed and deleted no file.
  - I ran no tests, mutants or PostgreSQL.
  - My only computation was in-memory Python 3.12.16, run with `-B` and `PYTHONDONTWRITEBYTECODE=1` (`.dev/env/bin/python`). It called `lexical.compile_plan`, `index._applicable_rules`, `index._span_exact` and `index_reference.match` on literal strings.
  - `git status --short src tests` was empty.
- **Independence:** I did not read Astra's reviews. I read only the F-I9R-01 description quoted in the request. I read Sol's brief and report for this round.

## 2. Files and hashes checked

All hashes match the request's table. I recomputed them with `sha256sum`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9_Repairs.md` | `3ad3577122e78da2227b73c83bf0f88fd8c41e1b879e8aabed4a4cff5b4953ac` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Repairs_Claude_Review.md` | `438110d7be7f7ec8808e2daad0671d832604c63de448c1da3a6ec04ccf94716c` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_9_Repairs_Astra_Review.md` (hash only; not read) | `042d4a5ca73f7b1acec3749b0a9b2491ddf724a14f7851f924bd753d8a3b02f7` |
| `.dev/runs/s9r2/brief.md` | `febf09036e7e685b9966f17b98e878cf1ec7f944aa7cf62efdcfd460deeb2099` |
| `.dev/runs/s9r2/report.md` | `ca4021732fcdac5f721be8cd978190fb69055c485a239c41c4709f2735112b75` |
| `src/upms/README.md` | `746de3e886379aa0cd4a1777a42b9c1218e177865e29ea5aa1fd072e4db83b6a` |
| `src/upms/worker.py` | `a484df0ed52b492325723bd9665c70418ebeb3e648f93aa2e1719365cc60ac66` |
| `src/upms/lexical.py` | `4661bfda4b9dae5a99777861a90f700c24c408b6e3a8e49be39eefd8ebf1d900` |
| `src/upms/index.py` | `71bc094ffee4f49907f7a554ebd6700448b6cfbe612dfbb2930a0e24f99e1126` |
| `src/upms/index_reference.py` | `ff5ffd24964134e348dd2813bda79ab22f440b89273255e65544ed42fbb4f578` |
| `src/upms/analyzer.py` | `8138a6a7637500c636e26088fafbde7db0fc50a2409e3d35ebdf58255e5acdcd` |
| `src/upms/index_jobs.py` | `bcedcad3e8708a3e5f1ec467ec6514785447607d5b8867c061154f1b5c4fd1f5` |
| `src/upms/cli.py` | `e2cc5c0cfdb538b70cddb36e90f48809372aa7c0766d38448f48f3eefb814a89` |
| `src/upms/mcp.py` | `9bf1607c2bf8fd3ec70db4cde95e05919e31a387b7e579ae4c657e24ea982dcf` |
| `tests/test_index.py` | `d032e92f7a117de0230d8de91c0ef13391eabefeda06c58a62770473e0d1593d` |
| `tests/review_mutants.py` | `ceaad42846f56c25ff0a79382417cefc06436aef0768dc41a4578b260d230396` |
| `tests/README.md` | `8f6972db6b8f0e1721a9d98c078dce68ed76710073d79e9e8f84a5c3200b1ad9` |
| `tests/__main__.py` | `ca35b0ad09f7cb5abd19e1358e62ef215e6b525fa1f1246a6ad20aaa48536d29` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_9_Second_Repairs.md` (this request, commit `48e0615`) | `0b898857bdff5e48a77ab6d7443bdb06473072190dd7bbe022d4ba16210be2f8` |

## 3. SERIOUS CHALLENGEs

No new SERIOUS CHALLENGE. SC-I9C-01 (the delta definition) and SC-I9C-02 (the cadence bound) remain with the owner, unchanged in this round. Neither blocks the stated scope.

## 4. Disposition of my second-round findings

### F-I9CR-01: closed as a stated limit (option b)

- I-95 now names it, with the 北京大学 example from my second review. Increment 11 must tag query runs before any absence is released to an agent.
- The "Not yet implemented" list carries the same obligation (`README.md`, the entry citing I-95 and F-I9CR-01).
- This is the scoping D-147 prefers, and I accept it.

### F-I9CR-02: closed

**The repair.**
- `compile_plan` marks a positive `Or` that is not inside an `And` or a `Not` as `partial_disjunction` (`lexical.py:95-104`). Children of a non-partial formula, and everything under negation, compile with `strict=True`.
- `_span_exact` evaluates each branch of a partial disjunction on the span's rule and unions the branches that match (`index.py:223-230`).
- `scan` confirms every span whose rule is in the union of branch rules (`evaluable`).
- A span whose rule is not in the strict intersection (`applicable`) is popped from `unevaluated_spans` only when it matches (`index.py:334-335`). Otherwise it stays `atom_not_representable`, and absence is withheld.

**Counterexample and neighbours (reproduced, production and oracle in agreement).** All are `und` queries against the `ko` span "서울에서 만나요".

| Predicate | Result |
| --- | --- |
| `Or(서울, 만나요)` | match on 만나요, bytes (13, 22) (my F-I9CR-02 counterexample) |
| `Or(서울, 없어요)` | unevaluated |
| `Or(Not 서울, 만나요)` | match |
| `Or(Not 서울, 없어요)` | unevaluated: the unrepresentable negated atom is never taken as true |
| `Or(서울, Not 없어요)` | whole-span match: the representable negation holds |
| `Or(Or(서울, 없어요), 만나요)` | match: nested partial |
| `Or(And(서울, 만나요), 만나요)` | match |
| `And(Or(서울, 만나요), 만나요)` | unevaluated: conjunction stays conservative |
| `Not(Or(서울, 만나요))` | unevaluated |
| `Not(And(서울, 없어요))` | unevaluated |

Two further checks:
- `Or(京大, 北京大學)` against a `zh-Hant` span matches through the trigram branch.
- `Or(서울, then)` against an `en` span "the hen" gives no match, and the span counts as evaluated; that is correct, since both atoms are representable under `en`.

**The request's three questions:**
- **No false match.** A match comes only from an exactly confirmed representable branch, and one true disjunct makes a disjunction true.
- **No absence over an unrepresentable branch.** The span stays in `unevaluated_spans` unless it matched, and `absence` requires that set to be empty.
- **Pruning is within D2 §3.3.** `_possible` is unchanged and covering, and a negated atom is still always possible. A pruned segment holding a still-unevaluated span is reported unevaluated by `with_coverage`.

**The oracle.** It implements the same rule independently (`index_reference.py:141-172`: `strict` propagation, and `known`/`incomplete`).

**Tests and mutant.** `test_T60_disjunction_matches_a_representable_branch` covers the matched and unevaluated cases. `c9_disjunction_requires_all_atoms` (`partial = False`) would be killed by it.

### Residuals from my second review

- The design correlation between the oracle and production (I-93) is unchanged.
- The concurrent T145 test still uses an English-only vocabulary. That remains acceptable while the case only realizes branches.

## 5. F-I9R-01 on its own terms, and new findings

### The repair

- All key-bearing staging moved into `_seal` (`worker.py:150-185`), which runs entirely inside `with _LeaseWatchdog`.
- On an exceptional exit, `_LeaseWatchdog.__exit__` calls `_release_failure_frames` before it disarms (`worker.py:41-47`, `67-80`). That function:
  - walks the exception, its `__cause__`, its `__context__` and any exception-group members;
  - calls `traceback.clear_frames` on each traceback, which skips the still-executing `_stage` frame and releases the finished `_seal`, `payload`, `Lease.use`, `statement_deadline` and crypto frames;
  - sets each `__traceback__` to `None`.
- The cleanup `DELETE` runs under `SET statement_timeout = '5s'` (`worker.py:119-121`), on the build's own connection, which closes when `build` returns.

### Remaining paths checked for a lease reachable past deadline plus grace while the worker waits

- **A typed refusal (`UpmsError`), including `lexical.payload`'s `raise … from None`.** Its suppressed `__context__` (an `InvalidTag` whose frames hold the key) is still walked and cleared.
  - After re-raise, the caught exception's traceback gains only the `_stage` and `build` frames. They hold `conn`, `segment` and `watchdog` (a float deadline), and no lease.
  - The cleanup `DELETE` and `index_abort` then wait with no lease reachable. `index_abort` has no timeout, but nothing key-bearing waits on it.
  - The new test verifies this through `Worker.build` with weak references. The cleanup outlasts the 0.4 s unit lease plus 0.1 s of grace, and the process is not killed.
- **A non-typed exception** (`psycopg.Error`, `UnicodeError` from analysis, any other `Exception`). `__exit__` clears the frames in the same way. The exception then reaches `main`: `psycopg.Error` and `OSError` loop after a 0.5 s sleep, and others end the process with code 1. Neither path holds a lease.
- **`BaseException`** (`KeyboardInterrupt`, `SystemExit`). `__exit__` runs and clears the frames, and `main` exits.
- **A failure inside `__exit__` before `_closed` is set** (for example an interrupt during the clearing). The watchdog stays armed, so the process exits with code 124 at the deadline plus grace. That is fail-safe.
- **A stalled call while a lease is held** (a lease refresh while the unit lease is held, the store read, the span query). The watchdog stays armed on the earliest deadline among the leases still held, and the SQL is capped by `statement_deadline`.
- **The successful path.** `_seal` returns `parts`, which hold no key material. The `INSERT` after disarming holds no lease.
- **Residuals already stated in I-97, not lease objects:**
  - the `IndexClient` buffered reader may keep the last response's raw bytes, including a key's hex, until they are overwritten;
  - Python bytes are not zeroed.

### Can the traceback clearing hide an error that should be reported?

No. The exception's type, code and fields are re-raised unchanged; the test asserts the typed `payload_unavailable{payload_integrity}`. The worker's logs carry only codes and type names, as D4 §9.6 requires. Only frames are lost.

Observation, not a finding: an unexpected bug during staging loses its inner stack for developer diagnosis. That is acceptable under content-free logging.

### Regression

- `confirm(span, rule)` has a single caller, `scan`.
- For plans without a partial disjunction, `evaluable` equals `applicable`, so behaviour is unchanged.
- The worker restructuring keeps the staging order and the lock, staging, publish and abort sequence.
- The updated anchor of `c9_worker_lease_read_unbounded` matches the new indentation.
- `c9_exception_keeps_worker_leases` removes the release call, so the new test's weak-reference assertion would fail.

### New findings

None.

## 6. Revised readings

| Reading | Disposition |
| --- | --- |
| I-95 | **Accept.** It now states the disjunction rule (conservative under conjunction and negation) and the increment-11 limit for F-I9CR-01. |
| I-97 | **Accept.** It adds the exceptional-exit frame release, the 5 s cleanup timeout and the unit-lease liveness limit. The other stated limits stay as accepted: thread scheduling, non-preemptible CPU and object I/O in `upmsd`, and no zeroing in Python. |

## Decision

**PASS for increment 9 within its stated scope.** The PASS is conditional on every mutant being killed by its intended test:
- in `tests/review_mutants_result_increment_9_repair2.md`;
- and, for `c9_worker_core_connection`, in `tests/review_mutants_result_increment_9_repair2_unix.md`.

**What this PASS rests on.** I checked the F-I9R-01 repair:
- every exception class and chained context;
- the paths where `__exit__` fails;
- the cleanup and `index_abort` waits;
- the stalled-call paths;
- reporting fidelity.

I checked the F-I9CR-02 repair:
- my counterexample and nine neighbouring predicates, against production and the oracle;
- that pruning stays within D2 §3.3;
- how absence and coverage interact.

I also checked the two new mutants and the test that targets each, regression in the changed files, and the revised I-95 and I-97. The rest of increment 9 stands as my second review found it. SC-I9C-01 and SC-I9C-02 remain with the owner.

## Answers for my own work

- **Material findings:** none new. F-I9CR-01 is closed as a stated limit, and F-I9CR-02 is closed. The residuals from my second review are as stated. I launched no tools or agents.
- **Realized results:** in-memory probes only, about 13 predicates over 2 invocations, plus a version check. I produced or reviewed no gate evidence.
  - **Null envelope, examined:** disjunction semantics in production and the oracle; applicability, coverage and absence; the worker's exception, frame and lease paths, by code reading.
  - **Null envelope, not examined:**
    - the suite and PostgreSQL;
    - the subprocess lease test and the 200-trial run;
    - the pending mutant results;
    - real KMS and socket behaviour;
    - Astra's records.
  - **Materiality basis:** wrong or missed matches, false absence, and keys reachable past 60 s.
- **Variants:** several probe inputs. I built all of them from reading the code before running them, and selected none after seeing a result. No data, models or parameters were involved. All lineage is within this session.
- **Recorded-tension search** (relied-on authority: D2 1.11 §3.3 and §4, and D1 F-45, for absence and pruning):
  - **Searched:** the workplan and history files changed between `a8472e9` and `48e0615`, which are only the two second-round reviews and this request, with `history/` unchanged; Sol's round-three report. I also rely on my earlier searches.
  - **Not reached:** remote trackers, and Astra's reviews (deliberately unread).
  - **Found:** no recorded tension against D2 or D1. F-I9CR-01, which I recorded in my second review as a local tension with D2 §4.3 and §4.5, is now a stated limit in I-95. Asserter: Claude Opus 5.5 (AI).
