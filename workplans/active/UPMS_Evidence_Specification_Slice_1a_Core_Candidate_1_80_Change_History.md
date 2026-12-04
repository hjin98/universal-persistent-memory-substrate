# UPMS Evidence Specification, Change Map (Candidate 1.79 → 1.80)

4 December 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.80 is bound with D4 0.78 and answers SC-I16C1-R4. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79.md` | `d1458627ba67724688459e20658178970005d9b9dcac7eaef6c93627db591809` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80.md` | `5b5f726daddb55c51a269d6f4edf59241e0b3eb9ff6fc5e2a882a2dcffc15bcd` |

## Dispositions

| Finding | Disposition |
| --- | --- |
| SC-I16C1-R4 | §6.6 |
| D4 0.78 §14.4 | BK-10 (i), C-14.4-34 |

## Edits

### 1.80.1 title

Was:

````text
Slice 1a-core, Candidate 1.79

````

Now:

````text
Slice 1a-core, Candidate 1.80

````

### 1.80.2 revision 1.80 note

Was:

````text
Appendix B's counts are unchanged.

Change maps:
````

Now:

````text
Appendix B's counts are unchanged.

**Revision 1.80** is bound with D4 0.78. §6.6's shortcut check could not fail for a program that always answers, because about half of the questions had no answer (`UPMS_Slice_1a_Core_Increment_16c1_Claude_Independent_Review_4.md`, SC-I16C1-R4). It now scores such programs on answerable questions only, and §6.6 says which questions are absent. BK-10 gains case (i) for D4 §14.4's lost replacement, and Appendix B one row.

Change maps:
````

### 1.80.3 change maps

Was:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_79_Change_History.md`; for 1.55
````

Now:

````text
`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_80_Change_History.md`; for 1.55
````

### 1.80.4 bound with

Was:

````text
Candidate_0_77.md` ("D4 §n")
````

Now:

````text
Candidate_0_78.md` ("D4 §n")
````

### 1.80.5 §6.6 absent questions and fields

Was:

````text
- fields asked when the answer is absent are asked as often when it is present;

````

Now:

````text
- every category draws its fields from the same list, independently of whether the answer is present, so a field says nothing about it;

````

### 1.80.6 §6.6 the shortcut check

Was:

````text
are scored on development episodes by whole questions, as the study scores. Each is reported per category and language, with its count; a cell with fewer than 20 questions is reported and does not decide. One exemption exists: always-absent in the absence category.
````

Now:

````text
are scored on development episodes by whole questions. A program's answer counts when its values are right, whatever it cites. Always-absent is scored on every question; each other program, only on questions whose answer is present. Each is reported per category and language, with its count; a cell with fewer than 20 such questions is reported and does not decide, and the check uses enough development episodes that every cell outside the exemptions has 20. Two exemptions exist: always-absent in the absence category, and the others there, where no answer is present.
````

### 1.80.7 BK-10 stimulus

Was:

````text
Control: RL-1 (n) on an intact store | (a) The archive's log runs through position 101,
````

Now:

````text
Control: RL-1 (n) on an intact store. (i) Leave unresolved a correction and a redaction whose replacement texts are lost, and `--reissue` each, then `--set-aside` each; afterwards repair the originals' payloads | (a) The archive's log runs through position 101,
````

### 1.80.8 BK-10 outcome

Was:

````text
The control still decides its entry by D-150's rule | Recording the owner's choice as the old request's success |
````

Now:

````text
The control still decides its entry by D-150's rule. (i) Each `--reissue` is refused with `payload_unavailable{reason: reissue_replacement_lost}`; no log entry or row is written, and the scope stays `restore_unresolved`. Before each `--set-aside` is confirmed, the command says that the original stays in force and that its text can be served again. After it and the repair, the originals are served unchanged, and a new redaction of one succeeds | Recording the owner's choice as the old request's success; recording a disposition before the refusal in (i) |
````

### 1.80.9 Appendix B row

Was:

````text
| C-14.4-33 | An entry that does not authenticate, other than a torn tail, refuses the restore | X17 | covered | added for D4 0.70 (D-205) |

````

Now:

````text
| C-14.4-33 | An entry that does not authenticate, other than a torn tail, refuses the restore | X17 | covered | added for D4 0.70 (D-205) |
| C-14.4-34 | A re-issue whose replacement text is lost is refused and changes nothing; setting it aside applies neither the correction nor the redaction, and says so first | BK-10 (i) | covered | added for D4 0.78 |

````

### 1.80.10 Appendix B counts

Was:

````text
covered 736, later-slice 3, not-testable 21, owner-blocked 3, partial 3, structural 32, total 798.
````

Now:

````text
covered 737, later-slice 3, not-testable 21, owner-blocked 3, partial 3, structural 32, total 799.
````

### 1.80.11 §6.6 the share of absent questions

Was:

````text
and answer key; questions whose correct answer is that the memory does not contain it (absence and abstention) make up at least 10% of each category.
````

Now:

````text
and answer key. In the absence category every question's correct answer is that the memory does not contain it. In each other category a question is drawn so with probability 30%, independently. The shares that result are reported, and the draw stands.
````
