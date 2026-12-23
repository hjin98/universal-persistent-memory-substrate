# UPMS Evidence Specification, Change Map (Candidate 1.88 → 1.89)

22 December 2026 · written by Claude (AI, Opus 5.6) · change history, not authority

Revision 1.89 is bound with the unchanged D4 0.85. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_88.md` | `96e0c57ac4e9e9601aaa5ae851be4e31b1cb9e506c66a9fc5c1cb229ad4acc0f` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| F-088-01 | C-10.10-5 |
| References | Front matter |

## Edits

### 1.89.1 title

Was:

````text
Slice 1a-core, Candidate 1.88

````

Now:

````text
Slice 1a-core, Candidate 1.89

````

### 1.89.2 revision 1.89

Was:

````text
It is bound with the unchanged D4 0.85 and takes the place of 1.87 where that text names it. Appendix B's counts are unchanged.

````

Now:

````text
It is bound with the unchanged D4 0.85 and takes the place of 1.87 where that text names it. Appendix B's counts are unchanged.

**Revision 1.89** makes the one repair of the outside review of 1.88 (`UPMS_D4_0_85_Evidence_1_88_Independent_7_Sol_Review.md`, PASS with repairs, F-088-01): C-10.10-5 also lists Q4-8. It is bound with the unchanged D4 0.85 and takes the place of 1.87 where that text names it. Appendix B's counts are unchanged.

````

### 1.89.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_88_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89_Change_History.md`; for 1.55
````

### 1.89.4 C-10.10-5

Was:

````text
| C-10.10-5 | Task allowance drawn down atomically at the release commit; concurrent calls never overspend | T17, V-49 | covered | D4 0.10 |
````

Now:

````text
| C-10.10-5 | Task allowance drawn down atomically at the release commit; concurrent calls never overspend | T17, V-49; Q4-8 (g) for the one transaction | covered | D4 0.10 |
````
