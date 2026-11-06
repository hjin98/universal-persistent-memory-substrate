# UPMS Gate 0 Probe P-11, Change History (Revision 2 → 3)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 3 repairs F623-01 of `UPMS_Candidate_6_23_Independent_Review.md`. Each replaced passage is quoted verbatim; applied in order to revision 2, the edits give revision 3 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_2.md` | `5fe9461b197063516800841f068ee0185bf13553a3d3357233ae9059c5d11779` |
| `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3.md` | `2241c58bf16922d69345c6d169284867580cbcf67fbd3f2539cb1ee88ce4367d` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F623-01 | The non-persistence observation stated as consistent, not shown; the usage advice aligned with core 6.24 §10.4.1 | §2 |

## Edits

### P11.3.1 title

Was:

````text
# UPMS Gate 0 Probe P-11: Assembled Mode with the OMP Harness, Revision 2, 6 November 2026
````

Now:

````text
# UPMS Gate 0 Probe P-11: Assembled Mode with the OMP Harness, Revision 3, 6 November 2026
````

### P11.3.2 header

Was:

````text
Revision 2 narrows the verdicts after
````

Now:

````text
Revision 3 corrects two sentences after the Codex review of core 6.23 (`UPMS_Candidate_6_23_Independent_Review.md`, F623-01); its change map is `UPMS_Gate0_Probe_P11_OMP_2026-11-06_Revision_3_Change_History.md`. Revision 2 narrowed the verdicts after
````

### P11.3.3 non-persistence observation (F623-01)

Was:

````text
so OMP did not persist the note.
````

Now:

````text
which is consistent with OMP not persisting the note, though counts do not identify messages.
````

### P11.3.4 usage advice (F623-01)

Was:

````text
An assembled-mode allocation must read usage at each call and must not predict it
````

Now:

````text
An assembled-mode allocation needs the complete input before the call is sent, or a conservative upper bound on it; reading this estimate at each call is not enough, since it undercounted
````
