# UPMS D4 Specification, Change Map (Candidate 0.66 → 0.67)

29 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.67 repairs Astra's independent round five (`UPMS_D4_0_66_Evidence_1_68_Independent_5_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66.md` | `76fdf36262de1cfca0daa344d710e6f3107dc0a3f2c933c3d1c4a2c14c010611` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67.md` | `1b0589a215962364df193fc04610dcf37095a675b617b4574ffbb6c3e82fabea` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-D466-01 | §10.10: the task allowance is judged first for every operation; one that cannot hold the smallest first page, positive or not, gets the owner's escalation; the other-operation bullet no longer excludes it |
| F-D466-01 | §10.10: a zero `max_content` gets the operation's recovery with `max_content` omitted or at the class's limit; for `search`, the re-issue without `max_content`, serving a structure-only answer too |
| F-D466-02 | §10.10: `coverage_unavailable` only for coverage that cannot be read; coverage has no bound of its own and counts in the page (`page_over_limits`) |

## Edits

### 0.67.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.66

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.67

````

### 0.67.2 kind: revision 0.67

Was:

````text
It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.68. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_66_Change_History.md`;
````

Now:

````text
**Revision 0.67** repairs Astra's independent round five (`UPMS_D4_0_66_Evidence_1_68_Independent_5_Astra_Review.md`, NO-PASS): a task allowance that cannot hold the smallest first page, a positive one included, gets the owner's escalation for every operation (SC-D466-01); a zero `max_content` gets the operation's recovery directly, a structure-only `search` answer included (F-D466-01); and `coverage_unavailable` means only coverage that cannot be read, coverage that makes the page too large being `page_over_limits` (F-D466-02) (§10.10, reading R-41). It is bound with core 6.30 and D2 1.14, accepted-current since D-191, and evidence candidate 1.69. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_67_Change_History.md`;
````

### 0.67.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_68.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_69.md` (the acceptance evidence)
````

### 0.67.4 §10.10 allowance check extended

Was:

````text
The allowance check, escalation and class choice of the `search` recovery are not extended to these operations; a follow-up that still does not fit answers with its own recovery.
````

Now:

````text
The class choice of the `search` recovery is not extended to these operations; its allowance check and escalation are, as the next bullet states. A follow-up that still does not fit answers with its own recovery.
````

### 0.67.5 §10.10 zero max_content and the allowance

Was:

````text
  - A zero `max_content` is not by itself a reason to offer none. Where the class's limits and the remaining task allowance hold the first page, the answer offers the recovery it would offer at a positive `max_content` too small for that page, keeping `task_ref`. A spent task allowance follows the escalation of §10.6.

````

Now:

````text
  - **The task allowance is judged first.** Where the remaining task allowance, positive or not, cannot hold the operation's smallest first page (with the margin of reading R-36 where the operation's recovery uses one), the one call is the owner's escalation of §10.6, `escalate` by `owner_direct_entry`, for every operation as for `search`.
  - **A zero `max_content`** is not by itself a reason to offer none. Where the class's limits and the remaining task allowance hold the first page, the answer offers the operation's recovery call with `max_content` omitted or at the class's limit, keeping `task_ref`. For `search` this is the re-issue by `plan_ref` at the same class without `max_content`, which also serves an answer that has structure and no item (`C_ref` 0, `G_ref` > 0).

````

### 0.67.6 §10.10 coverage_unavailable

Was:

````text
or `coverage_unavailable` when the restore coverage a page must carry (§14.4 step 4) cannot be read or exceeds its bound.
````

Now:

````text
or `coverage_unavailable` when the restore coverage a page must carry (§14.4 step 4) cannot be read. Coverage is part of the page and has no bound of its own: coverage that makes the smallest page exceed the class's limits is `page_over_limits`.
````

### 0.67.7 R-41

Was:

````text
| R-41 | A zero `max_content` is a delivery choice, not a terminal state: where the page could be delivered, the envelope offers the recovery a too-small positive bound would get. Only a page that no permitted page or layer can hold within the class's limits, or restore coverage that cannot be read or bounded, leaves no call, and the envelope then states `recovery_unavailable` with its reason | F-D465-01: core §10.4.2 item 2 asks for the cheapest way forward, and an empty `next_calls[]` cannot tell the agent whether a call was withheld or none exists. Before revision 0.66 the zero-`max_content` answers of `search`, `discover` and coordination-record `expand` offered none (11c reading I-214) | A terminal reason not listed here; an operator action wanted in the envelope |

````

Now:

````text
| R-41 | A zero `max_content` is a delivery choice, not a terminal state: where the page could be delivered, the envelope offers the recovery a too-small positive bound would get. A task allowance that cannot hold the smallest first page, positive or not, gets the owner's escalation. Only a page that no permitted page or layer can hold within the class's limits, its coverage counted in it, or restore coverage that cannot be read, leaves no call, and the envelope then states `recovery_unavailable` with its reason | F-D465-01: core §10.4.2 item 2 asks for the cheapest way forward, and an empty `next_calls[]` cannot tell the agent whether a call was withheld or none exists. Before revision 0.66 the zero-`max_content` answers of `search`, `discover` and coordination-record `expand` offered none (11c reading I-214). Astra's round five found the positive balance below the smallest page, the structure-only `search` answer and an undefined coverage bound (SC-D466-01, F-D466-01, F-D466-02) | A terminal reason not listed here; an operator action wanted in the envelope |

````
