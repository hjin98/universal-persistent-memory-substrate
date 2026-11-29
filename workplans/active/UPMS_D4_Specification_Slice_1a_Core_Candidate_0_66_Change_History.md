# UPMS D4 Specification, Change Map (Candidate 0.65 → 0.66)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.66 repairs Astra's independent round four (`UPMS_D4_0_65_Evidence_1_67_Independent_4_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65.md` | `c123d4c4126fd01359e565629a43c1d3c3153a9e0976bf7d832e024976b965e0` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66.md` | `76fdf36262de1cfca0daa344d710e6f3107dc0a3f2c933c3d1c4a2c14c010611` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-D465-01 | §10.10 states a way forward or why there is none: a zero `max_content` gets the recovery a too-small bound gets; a terminal answer states `recovery_unavailable{reason}` (`page_over_limits`, `coverage_unavailable`), never drops coverage and never repeats the request; §10.5 lists the field, §10.7 and the `search` recovery use it; reading R-41 |

## Edits

### 0.66.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.65

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.66

````

### 0.66.2 kind: revision 0.66

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.67. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_65_Change_History.md`;
````

Now:

````text
**Revision 0.66** repairs Astra's independent round four (`UPMS_D4_0_65_Evidence_1_67_Independent_4_Astra_Review.md`, NO-PASS): every agent-facing result offers its recovery whenever one is available, a zero `max_content` included, and where none is, its envelope says so with `recovery_unavailable{reason}` and never drops required coverage (§10.5, §10.7, §10.10, reading R-41, F-D465-01). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.68. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66_Change_History.md`;
````

### 0.66.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_67.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_68.md` (the acceptance evidence)
````

### 0.66.4 §10.5 envelope field

Was:

````text
and `next_calls[]`, the cheapest calls that obtain what was left out, each with its estimated content size;
````

Now:

````text
and `next_calls[]`, the cheapest calls that obtain what was left out, each with its estimated content size, or, where no call can, `recovery_unavailable{reason}` (§10.10);
````

### 0.66.5 §10.7 discover over the limit

Was:

````text
Where the page is over the orientation limit, nothing is offered, since `discover` has one class.
````

Now:

````text
Where the page is over the orientation limit, nothing is offered, since `discover` has one class, and the envelope states `recovery_unavailable{reason: page_over_limits}` (§10.10).
````

### 0.66.6 §10.10 search no class holds

Was:

````text
where no class does, nothing is offered.
````

Now:

````text
where no class does, nothing is offered and the envelope states `recovery_unavailable{reason: page_over_limits}`.
````

### 0.66.7 §10.10 a way forward, or why there is none

Was:

````text
carries no content ("Writes echo nothing", below), so it needs no recovery.

````

Now:

````text
carries no content ("Writes echo nothing", below), so it needs no recovery.
- **A way forward, or why there is none** (core 6.30 §10.4.2 item 2), for every agent-facing result (reading R-41):
  - An envelope-only answer offers the cheapest recovery this section names whenever one is available.
  - A zero `max_content` is not by itself a reason to offer none. Where the class's limits and the remaining task allowance hold the first page, the answer offers the recovery it would offer at a positive `max_content` too small for that page, keeping `task_ref`. A spent task allowance follows the escalation of §10.6.
  - Where no call can help, the envelope offers none and states `recovery_unavailable{reason}`: `page_over_limits` when no permitted page or smaller layer fits within the class's limits, or `coverage_unavailable` when the restore coverage a page must carry (§14.4 step 4) cannot be read or exceeds its bound.
  - It never drops required coverage to make a page fit, and never offers a call that cannot progress, such as the request it answers, unchanged.

````

### 0.66.8 R-41

Was:

````text
| R-40 | A recovery call never carries a continuation token, so a recovery offered on a later page starts at the operation's first page: the earlier pages are sent and charged again. A preview's confirmation token is still issued only on the completing page of a delivery whose every page was released (§12.6) | R-32: a continuation token, about 170 reference tokens, does not fit the envelope beside its fixed fields. A recovery is the rare path of an answer in which nothing fits; starting over loses no content and keeps the envelope's only call executable (D-199) | A recovery that must keep its position, which needs a position reference that fits the envelope; restarts observed to exhaust task allowances |

````

Now:

````text
| R-41 | A zero `max_content` is a delivery choice, not a terminal state: where the page could be delivered, the envelope offers the recovery a too-small positive bound would get. Only a page that no permitted page or layer can hold within the class's limits, or restore coverage that cannot be read or bounded, leaves no call, and the envelope then states `recovery_unavailable` with its reason | F-D465-01: core §10.4.2 item 2 asks for the cheapest way forward, and an empty `next_calls[]` cannot tell the agent whether a call was withheld or none exists. Before revision 0.66 the zero-`max_content` answers of `search`, `discover` and coordination-record `expand` offered none (11c reading I-214) | A terminal reason not listed here; an operator action wanted in the envelope |
| R-40 | A recovery call never carries a continuation token, so a recovery offered on a later page starts at the operation's first page: the earlier pages are sent and charged again. A preview's confirmation token is still issued only on the completing page of a delivery whose every page was released (§12.6) | R-32: a continuation token, about 170 reference tokens, does not fit the envelope beside its fixed fields. A recovery is the rare path of an answer in which nothing fits; starting over loses no content and keeps the envelope's only call executable (D-199) | A recovery that must keep its position, which needs a position reference that fits the envelope; restarts observed to exhaust task allowances |

````
