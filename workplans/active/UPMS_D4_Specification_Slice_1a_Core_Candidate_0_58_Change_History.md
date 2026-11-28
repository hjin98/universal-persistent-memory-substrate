# UPMS D4 Specification, Change Map (Candidate 0.57 → 0.58)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.58 repairs Astra's independent round eight (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_8_Astra_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_57.md` | `b7952b91817f1a59d91728b00b117adddf561415359850c59aba0287ade65280` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md` | `e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I11AR8-01 | §10.3 step 9 and R-37 claim the envelope fit only for recovery and re-issue calls; a continuation call may be dropped and its token stays in the result; its task attribution is the call's |

## Edits

### 0.58.1 title

Was:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.57

````

Now:

````text
# UPMS D4 Specification: Slice 1a-core, Candidate 0.58

````

### 0.58.2 kind: revision 0.58

Was:

````text
It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.59. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_57_Change_History.md`;
````

Now:

````text
**Revision 0.58** repairs Astra's independent round eight (`UPMS_Slice_1a_Core_Increment_11a_Repairs_Independent_8_Astra_Review.md`, NO-PASS): the envelope fit is claimed only for the compact recovery and re-issue calls, and a continuation call may leave the envelope while its token stays in the result (SC-I11AR8-01). It is bound with core candidate 6.30, D2 candidate 1.14 and evidence candidate 1.60. Change maps: `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58_Change_History.md`;
````

### 0.58.3 bound with

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_59.md` (the acceptance evidence)
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md` (the acceptance evidence)
````

### 0.58.4 §10.3 step 9 fit

Was:

````text
Every next call carries the reference inside the 256-token envelope, and a reference bounded in characters, or counted unescaped, could push the call out (SC-I11AR5-01, SC-I11AR6-01, F-I11AR6-02; reading R-37).
````

Now:

````text
A recovery or re-issue call, which an envelope-only answer has no other channel for, must fit the 256-token envelope with the reference; a reference bounded in characters, or counted unescaped, could push it out (SC-I11AR5-01, SC-I11AR6-01, F-I11AR6-02; reading R-37). A continuation call need not fit: its token can exceed the envelope's room, so the envelope may drop the call, counted in `next_calls_omitted`, and the token stays in the result's `continuation_token` (§10.5). Its task attribution is kept only by the call: a caller that follows the token from the result passes its own `task_ref` (SC-I11AR8-01).
````

### 0.58.5 §24 R-37 shapes

Was:

````text
the recovery envelopes of `search` (its recovery, terminal re-issue and continuation) and of coordination-record `expand` fit the 256-token envelope
````

Now:

````text
the recovery envelopes of `search` (its recovery and its terminal re-issue, compact calls of a plan reference) and of coordination-record `expand` fit the 256-token envelope; a `search` continuation, whose token is larger, may be dropped from the envelope and stays in the result (§10.3 step 9; SC-I11AR8-01)
````
