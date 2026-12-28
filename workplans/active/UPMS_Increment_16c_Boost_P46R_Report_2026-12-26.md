# UPMS P46R implementation report · 26 December 2026

SSDP 7.2.1 · D4 0.85 and evidence 1.89 under D-209 and ratified Amendments 1–10, 12 and 13. The hashes match the owner records. The review input was `UPMS_Increment_16c_Boost_P46_Claude_Review_2026-12-26.md` at SHA-256 `f4b01e3cb2167d790481153dbe326de831072783a96fe95e3d04c2e055eab4ff`. Independent review and owner acceptance are pending.

| Finding | Disposition |
| --- | --- |
| F-RP46-01 | Confirmed. D4 §14.6 and R-21, with core 6.34 §12.7, identify the tenant owner. Scalar and batch authorization now use one SQL decision for containment and post-review session renewal. The two-principal fixture compares both predicates and exercises search, expand, history and context against the same note. |
| Third site found while tracing F-RP46-01 | `RestoreReview.authorize` also required scope ownership. Core §12.7 assigns the review of each scope to the tenant owner. The real review originally refused that owner in the second scope. The change checks that the scope belongs to the caller's tenant and requires the tenant owner. An unresolved scope remains subject to Amendment 9 A8. Capture's contained branch already delegates the containment decision to `require_scope`. |
| F-RP46-02 | The behavior is real. D4 §6.1 requires current authorization before replay under §6.2. In the two-owner fixture, the contained-entry exception supplies capture admission until review. The same request then fails ordinary scope-owner authorization even though the tenant owner retains read access. A real review test checks the replay before review, the refusal afterward, and the single captured event. I-47 documents the limit. |
| F-RP46-03 | The offer code already records a gap that first appears at commit. The new test opens a readable same-kind record with no vector after preparation, observes the first warning, publishes the vector and checks the warning on replay. The new mutant keeps preparation gaps alone. |
| F-RP46-05 | Updated the two stale test README rows. The BK-4 opacity comparison again includes an existing record in the second scope. A fixture grant makes it unreadable to the chosen session, beside the absent and tagged cases. |

F-RP46-04, the meaning of *current* across a chain of supersessions, stays with the D4 owner. Amendments 11 and 14–21 remain outside the implementation. The product change removes 12 lines net across `authz.py` and `restore.py`. There is no schema change. The second-person fixture exercises the authority boundary in a product slice that provisions one human owner.

## Material findings, realized results and variants

Code inspection and tools reproduced the scalar/batch disagreement for both people, the missing search and context hit, and the tenant owner's `forbidden` restore review on the baseline. The initial test needed an explicit E1 build for the newly provisioned scope and the canonical record table for the post-review event count. A wider U4 control returned `restore_unresolved` for `get_evidence` on an erased record where the fixture expects `not_found_or_unauthorized`. Replacing both changed product sources with their baseline versions reproduced the same failure. That refusal-order gap remains open. The earlier P46 publication-thread exception was attributed by Claude to the test fixture. No agents were launched for P46R.

Produced, ran and reviewed synthetic PostgreSQL and pinned-model fixtures. The null envelope covered the merged baseline, the tenant owner and scope owner, an absent record and unreadable records, review and post-review replay, and an offer before and after vector publication. The tests exercised real authorization, indexing, served replies and restore review in disposable instances. Production data, multi-user deployment, retrieval quality, capacity, power loss and whole-suite qualification were outside the envelope.

The two product states were the supplied merged baseline and this repair. Fixture corrections reused the same synthetic cases. Six distinct hand mutants descend from the repaired source. The choice followed the owner rule and the behavior assertions, with no score-based selection, model or parameter variation, or held-out sample. Earlier search history is outside this count.

## Recorded D1 and D2 tensions

Checked hash-bound D1 1.22 F-43–F-46 and F-49–F-50 and D2 1.18 §§3–4 and 9.4. Searched W22 r2, W26, the P42R and P46 records, semantic history, and their predecessor references by coverage, hidden eligibility, pruning, and vector availability. Hosted issues, private discussion and an exhaustive predecessor-branch search were outside reach.

Sol's F-B33-07 and F-B39-08 concern D1 F-46 and F-49. P46R adds a witness for the original offer coverage rule. Sol's F-B28-01/-02 concern hidden eligibility under F-46.2 and core question 5 (D-223). They remain outside this repair. The records carry the D-209 and D-214 dispositions for Claude/Sol's SC-16C8C-01/F-080-01 and Sol's F-A4-14, Claude's F-W26-01 marker question routed by D-220, and Astra's paired-study SC-D205-R3-01 settled by D-208 with F-D207-R3-01 wording outstanding. No new D1 or D2 authority contradiction surfaced. P46's wider evidence limits remain open.

## Verification

- `baseline-review.log` records the original two-way containment disagreement, the missed search and context results, and the refusal of the real second-scope review. `baseline-offer.log` records the passing commit-gap case on the supplied code.
- `batch-offer.log` records 11 passing batch-eligibility, session-containment and offer tests. `restore-final.log` records three passing acknowledged and unresolved restore tests, including the four read operations and the pre- and post-review capture retries. These ran via `python -m tests` with the pinned fixture environment, Unix sockets, `nice -n 19` and at most two suites concurrently. The fixture sentinel reported zero real-host probes.
- `mutants-p46r.log` records the passing two-test control and all three `p46r_` mutants failing their intended assertions. `python tests/review_mutants.py --check-anchors` reported **3,251 definitions and 0 invalid anchors**.
- Three existing mutants also failed their intended assertions. `mutants-reanchored.log` records the older-session admission and scope-owner mutants. The first regrant mutant run reached the existing text assertion with no reply content and raised `TypeError`. The test now checks the envelope first, and `mutant-regrant-final.log` records a direct failure on the unexpected `scope_contained` refusal.
- The pre-existing U4 mismatch appears in `mutants-existing.log` and `baseline-u4.log`. That control failure prevented execution of the U4-bound legacy mutant `p36r2_agent_served_while_contained`.

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/README.md` | `20e05f5c723eaf4d671724c6a29f8050b5a4dd46f939492047ddf346b16b2315` |
| `src/upms/authz.py` | `9a38675d1ae202f23e4f0006d8c494b4bac986160bff9250c4bbc235889e1c9e` |
| `src/upms/restore.py` | `ac1ecf4355cf07d64f8c6d71344de6d566d7ee78d5c0693a89107ae0fb946756` |
| `tests/README.md` | `5bd621ddc1751e0900234973083079c843a0fbe025a8ad7e0d13a79d36f4c70d` |
| `tests/review_mutants.py` | `fc14b5e806eb45bd99be437980eed75af47f1dc1fa306cc08e36a8394169fafe` |
| `tests/test_contained_restore_db.py` | `806ca927a1deb0d5a766fd0bc73ce2c3f497d649ac57f1183e25488b7e04ab90` |
| `tests/test_increment10b_db.py` | `3e7ce6aba84c439834983de86950b258a77c0b4c1f060a883df991cacdb82e35` |
| `tests/test_session_capture.py` | `6cd121de02549a388f91d09d62dff950304dc81e794289c770f5a72f1f64a463` |
