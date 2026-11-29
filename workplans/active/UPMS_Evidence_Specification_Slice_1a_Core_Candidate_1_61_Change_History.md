# UPMS Evidence Specification, Change Map (Candidate 1.60 → 1.61)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.61 binds the evidence to D4 0.59 and states the evidence for the owner's decisions D-193 and D-194. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md` | `53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61.md` | `c46a9ef3940b85e39cc8c6009d5468a1cd564a40eba42ae670afcaa41d7d42a3` |

## Dispositions

| Decision | Disposition |
| --- | --- |
| D-193 | Case Q3-8 (a) to (c); rows C-10.7-6, C-10.7-7; C-10.3-21 names `discover`'s recovery |
| D-194 | Case Q3-8 (d), (e); row C-10.7-8 |

## Edits

### 1.61.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.60

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.61

````

### 1.61.2 kind: revision 1.61

Was:

````text
**Revision 1.60** is bound with D4 0.58 and repairs Astra's independent round eight (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_8_Astra_Review.md`): C-10.3-21 claims the fit for recovery and re-issue calls only, and C-10.3-23 checks that a dropped continuation stays in the result.

````

Now:

````text
**Revision 1.60** is bound with D4 0.58 and repairs Astra's independent round eight (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_8_Astra_Review.md`): C-10.3-21 claims the fit for recovery and re-issue calls only, and C-10.3-23 checks that a dropped continuation stays in the result.

**Revision 1.61** is bound with D4 0.59 and states the evidence for the owner's decisions D-193 and D-194 (`UPMS_Owner_Decisions_Increment_11b_Discover_2026-11-28.md`): case Q3-8 and rows C-10.7-6 to C-10.7-8 check `discover`'s `plan_ref` re-issue, its recovery by reference and its filter bound, and C-10.3-21 names `discover`'s recovery among the calls that fit. CM-7 is unchanged: it measures every tool definition, `upms_discover`'s `plan_ref` included.

````

### 1.61.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60_Change_History.md`; for 1.55,
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_61_Change_History.md`; for 1.55,
````

### 1.61.4 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_59.md` ("D4 §n")
````

### 1.61.5 Q3-8

Was:

````text
| Q3-6 KEYUNAVAIL-1 | D4 §10.3, §24 R-31 |
````

Now:

````text
| Q3-8 DISCOVER-REISSUE-1 | D4 §10.7, §10.10, §24 R-33, R-36 to R-38 | (a) `upms_discover` with `max_content` below its one-cell page, under a named `task_ref` at its bound, with filters at the filter bound; then the offered call. (b) Re-issues by `plan_ref`: of a `search` plan; of a `discover` plan of another session; an absent and a malformed reference; one beside filters, beside malformed filters and beside a continuation token. (c) With the task allowance between the one-cell page and that plus the re-issue margin. (d) Filters whose normalized JSON is at the bound, one token over it, and within 64 entries but over it. (e) A narrowing search whose root's filters merged with its own exceed the bound, with more unexplored cells than are listed | (a) The envelope alone, `budget_limited`, with one call `upms_discover{plan_ref, max_content, task_ref}` within the 256-token envelope, `max_content` the one-cell page's size plus the margin; following it returns the cell under a new plan that records `reissue_of`, from the first page, released to the same task. (b) Each is refused alike with `plan_invalid{reason: plan_ref}`, before the filters are judged. (c) The owner's escalation, not a re-issue. (d) At the bound the request runs; over it it is refused with `plan_invalid{reason: filters}` before the operation runs. (e) The unexplored part offers the call on the root's filters and not the one on the merged filters | Copy the filters into the recovery; accept a plan of any session or operation; judge the filters before `plan_ref`; drop `reissue_of`; judge the allowance after `max_content`; leave the filters unbounded; offer the merged-filter call over the bound |
| Q3-6 KEYUNAVAIL-1 | D4 §10.3, §24 R-31 |
````

### 1.61.6 coverage map §10.7

Was:

````text
| §10.7 discovery | T159 |

````

Now:

````text
| §10.7 discovery | T159, Q3-8 |

````

### 1.61.7 counts

Was:

````text
Counts, computed from the rows below: covered 712, later-slice 3, not-testable 22, owner-blocked 3, partial 4, structural 31, total 775.
````

Now:

````text
Counts, computed from the rows below: covered 715, later-slice 3, not-testable 22, owner-blocked 3, partial 4, structural 31, total 778.
````

### 1.61.8 C-10.3-21

Was:

````text
at the bound the recovery and re-issue calls of `search` and the recovery call of coordination-record `expand` fit the envelope with the reference | Q3-2 | covered | D4 0.55; serialized and every operation for D4 0.56; narrowed to the tested calls for D4 0.57 |
````

Now:

````text
at the bound the recovery and re-issue calls of `search`, the recovery call of `discover` and the recovery call of coordination-record `expand` fit the envelope with the reference | Q3-2, Q3-8 | covered | D4 0.55; serialized and every operation for D4 0.56; narrowed to the tested calls for D4 0.57; `discover` for D4 0.59 |
````

### 1.61.9 C-10.7-6 to -8

Was:

````text
| C-10.7-5 | Narrowing via `refines_plan`; final answer lists unexplored parts with sizes | T159 | covered |  |

````

Now:

````text
| C-10.7-5 | Narrowing via `refines_plan`; final answer lists unexplored parts with sizes | T159 | covered |  |
| C-10.7-6 | `discover{plan_ref}` re-issues a `discover` plan of the calling session by itself, judged before the filters; an absent, malformed, foreign or other-operation plan, or one beside filters or a continuation token, is refused alike with `plan_invalid{reason: plan_ref}`; the re-issue counts afresh under a new plan recording `reissue_of`, from the first page, charged to its own `task_ref` | Q3-8 | covered | D4 0.59 (D-193) |
| C-10.7-7 | When no cell fits, the task allowance is judged first (escalation within the margin); a page over the orientation limit has no call; otherwise the one call is `upms_discover{plan_ref, max_content, task_ref}` with the one-cell page's size plus the margin, within the envelope | Q3-8 | covered | D4 0.59 (D-193, F-I11B-01) |
| C-10.7-8 | `discover`'s filters, as echoed in normalized JSON, are at most 256 reference tokens, refused beyond with `plan_invalid{reason: filters}`; an offered `discover` call on built filters is offered only within the bound | Q3-8 | covered | D4 0.59 (D-194) |

````

### 1.61.10 appendix A

Was:

````text
- **Realized results:** none. **Variants:** none evaluated.
````

Now:

````text
- **Read directly for revision 1.61:** D4 0.59 §10.7 and §24 R-33, R-37, R-38; the owner decisions D-193 and D-194; Astra's rounds one and two of increment 11b.
- **Realized results:** none. **Variants:** none evaluated.
````
