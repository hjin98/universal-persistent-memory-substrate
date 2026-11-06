# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 1.3 → 1.4)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.4 repairs the Codex review of 1.3 (`UPMS_Gate0_Specification_1_3_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 1.3, the edits give 1.4 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_3.md` | `a8ad700ee8152e840e7b54087c0a0fb007d3bbadb1c44f921ed2d6907d408a78` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_4.md` | `16d1b827ce899a1238da749dad3a7b92e0f3edc148f43a914f76698cc9722665` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-51 | V-18 uses `correct`, which D4 refuses with `forbidden`; `close_coordination` stays a recorded conflict | V-18 |
| F-G0-52 | W-10 split: `supersedes` under a barrier refused `not_found_or_unauthorized`; a barred decision basis refused `basis_invalid{absent_or_unreadable}` | W-10 |
| F-G0-53 | V-15 runs once per processor with the input boundary traced and one mutant per dispatch path | V-15 |

## Edits

### E.14.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.3
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.4
````

### E.14.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.9. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repairs the Codex review of 1.2 (`UPMS_Gate0_Specification_1_2_Independent_Review.md`, NO-PASS) after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_3_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.9. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrects three oracles found by the Codex review of 1.3 (`UPMS_Gate0_Specification_1_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_4_Change_History.md`.
````

### E.14.3 V-15 per processor (F-G0-53)

Was:

````text
| V-15 | C-3.2-11 | Bound-processor gate for the UPMS processors (embedder, language identifier, extractor). T62 tests only a translation request | CONF-1: remove the embedder from `eligible_processors`; capture → no embedding manifest or A vector; coverage names the span unprocessed. Mutant: embedder ignores scope config |
````

Now:

````text
| V-15 | C-3.2-11 | Bound-processor gate for each UPMS processor (language identifier, embedder, rule extractor). T62 tests only a translation request | CONF-1, three runs, one per processor: remove that processor alone from `eligible_processors`; capture a fixture through the real capture and indexing path, with the harness tracing each processor's **input boundary** (the call that would hand it content) → that processor receives no content (its input trace is empty) while the other two, still bound, do; coverage names its output unprocessed. Mutants, one per processor: its dispatch path ignores the scope configuration |
````

### E.14.4 V-18 operation (F-G0-51)

Was:

````text
| V-18 | C-6.1-3 | "Authorization first" ordering: no stimulus where a later check would produce a different error | GRANT-1: a default-grant session sends `close_coordination` with a stale `expected_revision` on a direct-entry record → `forbidden`, not `revision_conflict`. Mutant: revision check before authorization |
````

Now:

````text
| V-18 | C-6.1-3 | "Authorization first" ordering: no stimulus where a later check would produce a different error | GRANT-1: a default-grant session sends `correct` on a readable direct-entry record, with a stale `expected_revision`, otherwise valid arguments and a fresh `request_id` → `forbidden`, with no current revision disclosed, not `revision_conflict`. `close_coordination` by a non-author stays a recorded conflict (X30), not a refusal. Mutant: revision check before authorization |
````

### E.14.5 W-10 split (F-G0-52)

Was:

````text
| W-10 | §6.1 | The write transaction checks barriers and dependencies | `record_coordination` whose `supersedes` or basis is under a deletion barrier → refused `not_found_or_unauthorized`. Mutant: barrier check skipped on writes |
````

Now:

````text
| W-10 | §6.1 | The write transaction checks barriers and dependencies | Two trajectories, each otherwise valid (key offer completed, declarations present, exposure resolvable): (a) `record_coordination` with `supersedes` naming a revision under an acknowledged deletion barrier → refused `not_found_or_unauthorized` (§7.2), nothing committed; (b) a `recorded` decision whose basis revision is under an acknowledged deletion barrier → refused `basis_invalid{absent_or_unreadable}`, identical to the refusal for an absent basis (D4 §12.1 check 1, X19). Mutants: barrier check skipped on writes; the basis refusal distinguishing barred from absent |
````
