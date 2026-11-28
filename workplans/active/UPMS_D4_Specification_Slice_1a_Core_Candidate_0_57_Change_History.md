# UPMS D4 Specification, Change Map (Candidate 0.56 → 0.57)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.57 repairs Astra's independent round seven (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_7_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56.md` | `43a261039503db9b76bd7b690d626d6ad2963427cc775420c20d24cddf970810` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_57.md` | `b7952b91817f1a59d91728b00b117adddf561415359850c59aba0287ade65280` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR7-01 | R-37 claims the fit only for `search`'s and coordination `expand`'s calls; the variable-argument deletion recoveries are stated as open and routed; §25 gains a trigger |
| F-I11AR7-01 | R-37 states that event `expand`, the overview's fallback and `explain_access` drop the task reference, routed to those operations |

## Edits

### 0.57.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.56

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.57

````

### 0.57.2 kind: revision 0.57

Was:

````text
It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.58. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_56_Change_History.md`;
````

Now:

````text
**Revision 0.57** repairs Astra's independent round seven (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_7_Astra_Review.md`, NO-PASS): reading R-37 claims the recovery fit only for the calls it is shown for, `search`'s and coordination-record `expand`'s, and states the other operations' recovery defects as open and routed (SC-I11AR7-01, F-I11AR7-01). It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.59. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_57_Change_History.md`;
````

### 0.57.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_58.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_59.md` (the acceptance evidence)
````

### 0.57.4 §24 R-37

Was:

````text
| R-37 | With its task reference at the bound, a recovery envelope fits the 256-token envelope: its other fields are fixed (keys, class and operation names) or bounded (identifiers of fixed length, counts and sizes of at most ten digits) | SC-I11AR6-01 asks the fit over the whole domain. Astra measured 198 reference tokens for a `search` recovery with a 32-token reference | A new field in a recovery envelope, a longer identifier format, or a recovery that carries more than one reference |
````

Now:

````text
| R-37 | With its task reference at the bound, the recovery envelopes of `search` (its recovery, terminal re-issue and continuation) and of coordination-record `expand` fit the 256-token envelope: their other fields are fixed (keys, class and operation names) or bounded (identifiers of fixed length, counts and sizes of at most ten digits), and they carry one reference each. **Not established for other operations' recovery calls** (SC-I11AR7-01, F-I11AR7-01). `delete_preview`, `delete_confirm`'s fresh preview and `deletion_status` copy their whole arguments into the call, so one over many targets can exceed the envelope whatever the task reference; event `expand`, the overview's fallback and `explain_access` offer calls without the task reference. These are defects of those operations' own realizations, which predate this revision; they are routed to them, and this revision does not close them | SC-I11AR6-01 asked the fit over the whole domain. Astra measured 198 reference tokens for a `search` recovery with a 32-token reference, and found the exceptions in round seven | A bounded, session-bound reference to a recorded request for recoveries whose arguments vary in number; the routed repairs of those operations; a new field in a recovery envelope |
````

### 0.57.5 §25 trigger

Was:

````text
a `discover` or `get_context` answer overflows its class's limit through its structure (R-33);
````

Now:

````text
a `discover` or `get_context` answer overflows its class's limit through its structure (R-33); the routed recovery defects of R-37 are repaired, which needs their calls' fit and task attribution tested;
````
