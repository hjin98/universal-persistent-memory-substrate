# UPMS Evidence Specification, Slice 1a-core, Change History (Candidate 1.4 → 1.5)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.5 repairs the Codex review of 1.4 (`UPMS_Gate0_Specification_1_4_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 1.4, the edits give 1.5 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_4.md` | `16d1b827ce899a1238da749dad3a7b92e0f3edc148f43a914f76698cc9722665` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_5.md` | `371d0b1cc0f939f0b9bc94a9c05fdbdbdc6fce438ccdc23b1ae6ce0c76aa4abc` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-54 | W-7 separates foreign, forged and incompletely released references (refused) from an exact idempotent retry (first result); no single-use rule is asserted, since D4 defines none | W-7 |

## Edits

### E.15.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.4
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.5
````

### E.15.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.9. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrects three oracles found by the Codex review of 1.3 (`UPMS_Gate0_Specification_1_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_4_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.21 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.9. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrected three oracles found by the Codex review of 1.3; revision 1.5 corrects W-7 after the Codex review of 1.4 (`UPMS_Gate0_Specification_1_4_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_5_Change_History.md`.
````

### E.15.3 W-7 (F-G0-54)

Was:

````text
| W-7 | §12.1 step 1 | Second call accepted only with the caller's own valid `key_offer_ref` | X7-style: foreign, forged and reused offer refs → refused, nothing committed. Mutant: unchecked offer ref |
````

Now:

````text
| W-7 | §12.1 step 1 | Second call accepted only with an offer whose every page was released to the caller | (a) A session presents a `key_offer_ref` issued to another session, whose pages were never released to it → refused, nothing committed; (b) a forged or tampered reference → refused, nothing committed; (c) a session presents its own reference before the offer's last page was released → refused, nothing committed; (d) after a successful second call, an exact retry with the same `request_id` and logical arguments (the same reference) under a valid allocation → the first result, with no duplicate record (D4 §6.2, X28). D4 defines no single-use rule for offers, so reuse under a different request is not asserted either way. Mutants: unchecked reference; offer validation placed before the idempotency check, refusing the retry |
````
