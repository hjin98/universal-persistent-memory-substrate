# UPMS Evidence Specification, Change Map (Candidate 1.80 → 1.81)

4 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.81 is bound with D4 0.79 and repairs SC-078-01. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80.md` | `5b5f726daddb55c51a269d6f4edf59241e0b3eb9ff6fc5e2a882a2dcffc15bcd` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81.md` | `48a8a37539651fa5485e195cd62c938b6b1c731c0dd3dd29f3e1698ac85bb0ec` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-078-01 | §6.6 |

## Edits

### 1.81.1 title

Was:

````text
Slice 1a-core, Candidate 1.80

````

Now:

````text
Slice 1a-core, Candidate 1.81

````

### 1.81.2 revision 1.81 note

Was:

````text
and Appendix B one row.

Change maps:
````

Now:

````text
and Appendix B one row.

**Revision 1.81** is bound with D4 0.79 and repairs SC-078-01 of `UPMS_D4_0_78_Evidence_1_80_Reference_Chunker_Independent_Astra_Review.md`: §6.6's shortcut check draws its own episodes, since its cells could not be filled from the study's 100 development episodes. Appendix B's counts are unchanged.

Change maps:
````

### 1.81.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_81_Change_History.md`; for 1.55
````

### 1.81.4 bound with

Was:

````text
Candidate_0_78.md` ("D4 §n")
````

Now:

````text
Candidate_0_79.md` ("D4 §n")
````

### 1.81.5 §6.6 who is scored

Was:

````text
are scored on development episodes by whole questions. A program's answer
````

Now:

````text
are scored by whole questions. A program's answer
````

### 1.81.6 §6.6 the check's own episodes (SC-078-01)

Was:

````text
is reported and does not decide, and the check uses enough development episodes that every cell outside the exemptions has 20.
````

Now:

````text
is reported and does not decide. The check draws its own episodes, from seeds of its own and in steps of 100, until every cell outside the exemptions has 20 such questions; when it stops depends on the counts alone, never on a score. These episodes are used for nothing else and are not among the study's 300 (§6.1, core §15.2); every draw is kept and reported.
````
