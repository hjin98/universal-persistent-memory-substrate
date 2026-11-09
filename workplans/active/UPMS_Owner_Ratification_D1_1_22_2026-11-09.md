# UPMS Owner Ratification of D1 1.22, 9 November 2026

9 November 2026 · ratified by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification record

**This is the product owner's ratification.** The author put one recommendation to the owner in `UPMS_Owner_Questions_8_2026-11-09.md` (SHA-256 `c5375188cd1a8d975e019529163063eb76aadda0d744d98163e3d671e1a76f62`): ratify D1 1.22. The owner answered **"Ratify as recommended"** (9 November 2026).

## 1. Ratified text

Ratified at exactly this hash; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | Accepted D1 theory–evidence formulation, replacing D1 1.20 (`d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab`) |

**What it changes.** It realizes owner decision D-162 (`UPMS_Owner_Ratification_D4_0_41_Evidence_1_43_2026-11-09.md` §3). It changes F-39's retrieval clause and the text's metadata, and nothing else. The changes:
- The guard is against person-level reputation, not against relevance.
- Authorship may enter retrieval's operational matching and ordering only through the request's resolved author relations, never as a sealed or withheld identity.
- Retrieval must be identity-neutral: under a consistent renaming of persons, its selection, order and scores are unchanged beyond numerical error.
- A method using authorship needs an accepted D2 realization with discriminating checks before it is enabled.
- Relevance judgments, evidential and source assessments and standing still never use authorship.

The change maps quote every edit:
- map W, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_21_Change_History.md` (`1872076e…`);
- map X, `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22_Change_History.md` (`5335d1b5…`).

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_D1_1_21_Astra_Review.md` | `faa19bbada17693e9429ca247341e3786b77ed2c693f385af7ba4bac439055fe` | Astra (OpenAI): NO-PASS for 1.21 (SC-D121-01, F-D121-02 to F-D121-04) |
| `workplans/active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` | Astra: **PASS for D1 1.22 as the successor of D1 1.20**; nonblocking editorial F-D122-01 |

Astra is outside the Claude author family.

## 3. Consequences and what this does not decide

- No product behaviour changes. Core 6.26 §§9.13 and 10.2 and D2 1.11 §6 stay stricter than D1 1.22 requires, which is a conforming concretization. D4 0.41 embeds no person identity. Any author-aware retrieval feature needs revisions of D2 and the lower texts, and a win in the retrieval bench (D-155).
- **F-D122-01** (a historical predecessor label in §0.1 still says "Immediate predecessor") is carried to the next D1 revision.
- **Unchanged:** D2 1.11, core 6.26 with its annexes, D4 0.41 with evidence 1.43, the host-check files, and owner decisions D-1 to D-162. Gate 0 is not passed.
