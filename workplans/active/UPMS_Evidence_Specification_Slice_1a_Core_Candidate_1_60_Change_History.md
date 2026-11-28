# UPMS Evidence Specification, Change Map (Candidate 1.59 → 1.60)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.60 binds the evidence to D4 0.58 and repairs Astra's independent round eight (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_8_Astra_Review.md`). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_59.md` | `a39edbf2a03ebbebef803e273060198cfb113dba0d5ae50d3eb02a24dc452604` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md` | `53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR8-01 | C-10.3-21 narrowed to recovery and re-issue calls; C-10.3-23 and Q3-3 check a dropped continuation |

## Edits

### 1.60.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.59

````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.60

````

### 1.60.2 kind: revision 1.60

Was:

````text
Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_59_Change_History.md`;
````

Now:

````text
**Revision 1.60** is bound with D4 0.58 and repairs Astra's independent round eight (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_8_Astra_Review.md`): C-10.3-21 claims the fit for recovery and re-issue calls only, and C-10.3-23 checks that a dropped continuation stays in the result.

Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60_Change_History.md`;
````

### 1.60.3 bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_57.md` ("D4 §n")
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md` ("D4 §n")
````

### 1.60.4 C-10.3-21 shapes

Was:

````text
recovery calls of `search` and of coordination-record `expand` fit the envelope with the reference
````

Now:

````text
recovery and re-issue calls of `search` and the recovery call of coordination-record `expand` fit the envelope with the reference
````

### 1.60.5 C-10.3-23

Was:

````text
| C-10.3-22 | Other operations' recovery and continuation calls fit the envelope and keep the task reference: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access` |  | partial | D4 0.57 (R-37): known defects of those operations' realizations, routed to them (SC-I11AR7-01, F-I11AR7-01); no case discriminates their repair yet |

````

Now:

````text
| C-10.3-22 | Other operations' recovery and continuation calls fit the envelope and keep the task reference: `delete_preview`, `delete_confirm`'s fresh preview, `deletion_status`, event `expand`, the overview's fallback, `explain_access` |  | partial | D4 0.57 (R-37): known defects of those operations' realizations, routed to them (SC-I11AR7-01, F-I11AR7-01); no case discriminates their repair yet |
| C-10.3-23 | A `search` continuation call the envelope drops is counted in `next_calls_omitted`, and its token stays in the result's `continuation_token` | Q3-3 | covered | D4 0.58 (SC-I11AR8-01) |

````

### 1.60.6 Q3-3 continuation

Was:

````text
their pages before the last carry page continuations and no re-issue;
````

Now:

````text
their pages before the last carry page continuations and no re-issue, a continuation the envelope drops being counted in `next_calls_omitted` and kept in the result's `continuation_token`;
````

### 1.60.7 Appendix B counts

Was:

````text
Counts, computed from the rows below: covered 711, later-slice 3, not-testable 22, owner-blocked 3, partial 4, structural 31, total 774.
````

Now:

````text
Counts, computed from the rows below: covered 712, later-slice 3, not-testable 22, owner-blocked 3, partial 4, structural 31, total 775.
````
