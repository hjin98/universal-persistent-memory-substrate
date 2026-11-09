# UPMS Owner Questions, Set 8: Ratify D1 1.22 (F-39 Refined), 9 November 2026

9 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority you delegated on 7 November (D-147) · owner questions, not decisions

## 1. Ratify D1 1.22?

**What you are deciding.** Whether D1 1.22 replaces D1 1.20 as accepted-current, realizing your refinement D-162.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |

**What changes.** Only F-39's retrieval clause and the text's metadata. The new clause says:
- **Reputation is guarded, relevance is not.** The guard is against person-level reputation, not against relevance to a search.
- **One way in.** Authorship may enter retrieval's matching and ordering only through the author relations resolved from the request itself, for example "works by Bob", "a reply to Bob's note" or "what I said". Naming a person permits nothing beyond that relation, and a sealed or withheld identity never enters.
- **Identity neutrality.** Renaming people consistently, across the works' authors and the request's resolved relations, must leave the selected items, their order and their scores unchanged, beyond numerical error. So no prior, boost, per-person parameter, shared learned weight or feedback feature may let a person's identity itself raise or lower a work.
- **Before use.** Any method that lets authorship into retrieval needs an accepted D2 realization with discriminating checks before it is enabled.
- **Unchanged.** Relevance judgments, evidential and source assessments, and standing still never use authorship, and no person-level quantity is ever produced.

**Consequence.**
- Nothing in the product changes now. D4 0.41 embeds no person identity, and core 6.26 and D2 1.11 stay stricter than D1 requires, which is allowed.
- A literal person's name embedded with a work would generally fail neutrality, because pretrained models don't treat all names alike. An author-aware retrieval feature therefore has to go through resolved relations, such as a flag saying "this work's author matches the requested author". It would need a D2 and D4 revision and a bench win.

**Review.** Astra (OpenAI family, outside the Claude author family) reviewed it in two rounds:
- `UPMS_D1_1_21_Astra_Review.md` (`faa19bba…`): NO-PASS for 1.21, because a check on result order alone could miss a per-person boost (SC-D121-01), plus three other findings.
- `UPMS_D1_1_22_Astra_Review.md` (`7c06b745…`): **PASS for D1 1.22 as the successor of D1 1.20.** Every finding is closed. One nonblocking editorial residue remains (F-D122-01: an old row in §0.1 still says "Immediate predecessor"), to be fixed in the next D1 revision. Maps W and X replay exactly.

**Recommendation:** ratify D1 1.22 at this hash, replacing D1 1.20, with F-D122-01 carried to the next D1 revision.
