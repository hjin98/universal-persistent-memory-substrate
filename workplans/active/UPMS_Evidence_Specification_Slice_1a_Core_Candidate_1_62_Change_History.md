# UPMS Evidence Specification, Change Map (Candidate 1.61 → 1.62)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.62 binds the evidence to D4 0.60 and repairs Astra's independent round three (`UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md` | `c46a9ef3940b85e39cc8c6009d5468a1cd564a40eba42ae670afcaa41d7d42a3` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md` | `f614735403548a28eefbeca99043bbb222f5abec72c481ff5807620bf76804d0` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-I11BR3-01 | Q3-8 (c): the recovery against pages near and over the class's limit; C-10.7-7 |
| F-I11BR3-02 | Q3-8 (h); C-10.7-8 |
| F-I11BR3-03 | Q3-8 (c), (f), (g) with their mutants; C-10.7-6 |
| F-I11BR3-04 | Q3-8 (d): boundary filters built and measured by the case itself |

## Edits

### 1.62.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.61

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.62

````

### 1.62.2 kind: revision 1.62

Was:

````text
**Revision 1.61** is bound with D4 0.59 and states the evidence for the owner's decisions D-193 and D-194 (`UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`): case Q3-8 and rows C-10.7-6 to C-10.7-8 check `discover`'s `plan_ref` re-issue, its recovery by reference and its filter bound, and C-10.3-21 names `discover`'s recovery among the calls that fit. CM-7 is unchanged: it measures every tool definition, `upms_discover`'s `plan_ref` included.

````

Now:

````text
**Revision 1.61** is bound with D4 0.59 and states the evidence for the owner's decisions D-193 and D-194 (`UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`): case Q3-8 and rows C-10.7-6 to C-10.7-8 check `discover`'s `plan_ref` re-issue, its recovery by reference and its filter bound, and C-10.3-21 names `discover`'s recovery among the calls that fit. CM-7 is unchanged: it measures every tool definition, `upms_discover`'s `plan_ref` included.

**Revision 1.62** is bound with D4 0.60 and repairs Astra's independent round three (`UPMS_D4_0_59_Evidence_1_61_Increment_11b_Independent_3_Astra_Review.md`): Q3-8 gains a fresh snapshot, a change of eligibility and another task between a plan and its re-issue, the recovery's allowance against a page near and over the class's limit, and stored filters over the bound (F-I11BR3-03); its boundary filters are built and measured by the case itself (F-I11BR3-04).

````

### 1.62.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61_Change_History.md`; for 1.55,
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62_Change_History.md`; for 1.55,
````

### 1.62.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md` ("D4 §n")
````

### 1.62.5 Q3-8

Was:

````text
| Q3-8 DISCOVER-REISSUE-1 | D4 §10.7, §10.10, §24 R-33, R-36 to R-38 | (a) `upms_discover` with `max_content` below its one-cell page, under a named `task_ref` at its bound, with filters at the filter bound; then the offered call. (b) Re-issues by `plan_ref`: of a `search` plan; of a `discover` plan of another session; an absent and a malformed reference; one beside filters, beside malformed filters and beside a continuation token. (c) With the task allowance between the one-cell page and that plus the re-issue margin. (d) Filters whose normalized JSON is at the bound, one token over it, and within 64 entries but over it. (e) A narrowing search whose root's filters merged with its own exceed the bound, with more unexplored cells than are listed | (a) The envelope alone, `budget_limited`, with one call `upms_discover{plan_ref, max_content, task_ref}` within the 256-token envelope, `max_content` the one-cell page's size plus the margin; following it returns the cell under a new plan that records `reissue_of`, from the first page, released to the same task. (b) Each is refused alike with `plan_invalid{reason: plan_ref}`, before the filters are judged. (c) The owner's escalation, not a re-issue. (d) At the bound the request runs; over it it is refused with `plan_invalid{reason: filters}` before the operation runs. (e) The unexplored part offers the call on the root's filters and not the one on the merged filters | Copy the filters into the recovery; accept a plan of any session or operation; judge the filters before `plan_ref`; drop `reissue_of`; judge the allowance after `max_content`; leave the filters unbounded; offer the merged-filter call over the bound |

````

Now:

````text
| Q3-8 DISCOVER-REISSUE-1 | D4 §10.7, §10.10, §24 R-33, R-36 to R-38 | (a) `upms_discover` with `max_content` below its one-cell page, under a named `task_ref` at its bound, with filters at the filter bound; then the offered call. (b) Re-issues by `plan_ref`: of a `search` plan; of a `discover` plan of another session; an absent and a malformed reference; one beside filters, beside malformed filters, beside filters over the bound and beside a continuation token. (c) With the task allowance between the one-cell page and that plus the re-issue margin; and the recovery itself, with a one-cell page near and over the class's limit while the allowance cannot hold it plus the margin (pages of 1,490 and 1,600 against a limit of 1,500, with 1,500 and 1,550 left), and with room in the allowance. (d) Raw filters with duplicates and JSON-escaped text whose normalized JSON measures exactly 256 and exactly 257 pinned reference tokens, built and measured by the case itself rather than by the implementation under test. (e) A narrowing search whose root's filters merged with its own exceed the bound, with more unexplored cells than are listed. (f) A plan over one month; a record committed in that month before its re-issue; then one of its records embargoed before a second re-issue. (g) A re-issue under a `task_ref` other than the plan's. (h) A plan whose stored filters exceed the bound, as a plan recorded under no bound holds them: re-issued, continued, and refined by a narrowing with more unexplored cells than are listed | (a) The envelope alone, `budget_limited`, with one call `upms_discover{plan_ref, max_content, task_ref}` within the 256-token envelope, `max_content` the one-cell page's size plus the margin; following it returns the cell under a new plan that records `reissue_of`, from the first page, released to the same task. (b) Each is refused alike with `plan_invalid{reason: plan_ref}`, before the filters are judged. (c) The owner's escalation, not a re-issue, in each allowance case; with room, no call over the limit, and a re-issue asking for at most the limit near it. (d) At 256 the request runs and echoes the normalized filters; at 257 it is refused with `plan_invalid{reason: filters}` before any plan is recorded. (e) The unexplored part offers the call on the root's filters and not the one on the merged filters. (f) The first re-issue counts the new record, the second no longer counts the embargoed one. (g) The re-issue's release names the second task and draws its content. (h) The re-issue and the continuation are refused with `plan_invalid{reason: filters}`; the narrowing still reports its unexplored sizes and offers no call | Copy the filters into the recovery; accept a plan of any session or operation; judge the filters before `plan_ref`; drop `reissue_of`; judge the allowance after `max_content`, or against the request clipped to the class's limit; leave the filters unbounded, or skip the request's check; offer the merged-filter or the root's call over the bound; restore the plan's snapshot on a re-issue; charge a re-issue to no task; trust a stored plan's filters |

````

### 1.62.6 C-10.7-6

Was:

````text
the re-issue counts afresh under a new plan recording `reissue_of`, from the first page, charged to its own `task_ref` | Q3-8 | covered | D4 0.59 (D-193) |
````

Now:

````text
the re-issue counts afresh, at the current snapshot under current eligibility, under a new plan recording `reissue_of`, from the first page, charged to its own `task_ref` | Q3-8 | covered | D4 0.59 (D-193); snapshot, eligibility and task trajectories for D4 0.60 (F-I11BR3-03) |
````

### 1.62.7 C-10.7-7

Was:

````text
| C-10.7-7 | When no cell fits, the task allowance is judged first (escalation within the margin); a page over the orientation limit has no call;
````

Now:

````text
| C-10.7-7 | When no cell fits, the task allowance is judged first, against the one-cell page plus the margin before the class's limit clips the call (escalation within the margin); a page over the orientation limit has no call;
````

### 1.62.8 C-10.7-8

Was:

````text
refused beyond with `plan_invalid{reason: filters}`; an offered `discover` call on built filters is offered only within the bound | Q3-8 | covered | D4 0.59 (D-194) |
````

Now:

````text
refused beyond with `plan_invalid{reason: filters}`; a recorded plan's filters are judged again when it is continued or re-issued; every offered `discover` call on filters, the root's included, is offered only within the bound | Q3-8 | covered | D4 0.59 (D-194); stored and root filters for D4 0.60 (F-I11BR3-02) |
````

### 1.62.9 appendix A

Was:

````text
- **Read directly for revision 1.61:**
````

Now:

````text
- **Read directly for revision 1.62:** D4 0.60 §10.7; Astra's round three.
- **Read directly for revision 1.61:**
````
