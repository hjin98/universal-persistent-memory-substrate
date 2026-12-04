# UPMS D4 Specification, Change Map (Candidate 0.74 → 0.75)

3 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.75 follows D2 1.16 (D-207) and states what a session-level gap is (found by increment 11e). Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_74.md` | `0035a9d605f3f48a3c7476403012b7dea4a0ef3eb9b0c9af8e1d86fc55dca8bd` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_75.md` | `0e28561ee0d3e13d54262c54507d6cd9f79b375dd3811b3e36f6eccc110c36a4` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| D-207 | §9.7 item 6 |
| X31(c), increment 11e | §10.5 |

## Edits

### 0.75.1 title

Was:

````text
Slice 1a-core, Candidate 0.74

````

Now:

````text
Slice 1a-core, Candidate 0.75

````

### 0.75.2 kind

Was:

````text
It is bound with core candidate 6.32, retrieval annex candidate 6.32, D2 candidate 1.15 and evidence candidate 1.76. Change maps:
````

Now:

````text
Revision 0.74 was ratified (D-206, `UPMS_Owner_Ratification_D205_Package_2026-12-03.md`). **Revision 0.75** replaces the sentence of §9.7 item 6 that suspended adoption records, since D2 candidate 1.16 §10.8 settles the method (D-207), and says what a session-level capture gap is (§10.5). It is bound with core candidate 6.33, the retrieval annex 6.32, D2 candidate 1.16 and evidence candidate 1.77. Change maps:
````

### 0.75.3 change maps

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_74_Change_History.md`;
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_75_Change_History.md`;
````

### 0.75.4 parents

Was:

````text
**For revisions 0.70 to 0.74:** D-205, core candidate 6.32 with retrieval annex candidate 6.32 (6.31 for 0.70), and D2 candidate 1.15; this revision is conditional on their ratification.
````

Now:

````text
**For revisions 0.70 to 0.74:** D-205, core 6.32 with retrieval annex 6.32, and D2 1.15, ratified with 0.74 (D-206). **For revision 0.75:** D-207, core candidate 6.33 and D2 candidate 1.16; this revision is conditional on their ratification.
````

### 0.75.5 bound with

Was:

````text
Candidate_1_76.md` (the acceptance evidence)
````

Now:

````text
Candidate_1_77.md` (the acceptance evidence)
````

### 0.75.6 §9.7 item 6

Was:

````text
No adoption record exists while the statistical question of evidence §6.6 is open (SC-D205-R3-01).
````

Now:

````text
An adoption record needs the owner's margins and unit numbers for the bench, set before its freeze (evidence §6.10).
````

### 0.75.7 §10.5 session gaps (X31(c))

Was:

````text
and session-level gaps (T164).
````

Now:

````text
and session-level gaps (T164): for each session whose records the answer may show, that some of its turns carry no declarations or refer to a preceding turn UPMS does not hold. UPMS records no interval in which an adapter was down, so it states none and counts no missing turn.
````
