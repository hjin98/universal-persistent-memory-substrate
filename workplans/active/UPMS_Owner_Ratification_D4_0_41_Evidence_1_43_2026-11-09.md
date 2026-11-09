# UPMS Owner Ratification of D4 0.41 with Evidence 1.43, 9 November 2026

9 November 2026 · ratified by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification record and owner decisions

**This is the product owner's ratification.** The author put four questions to the owner in `UPMS_Owner_Questions_7_2026-11-09.md` (SHA-256 `0ac8df6f8eefeb3fb75f3fd74a928be04a80582b2cd1bab39e403d9d0a2d98eb`). The owner answered with one refinement and then: **"Other than that I'll accept."** The refinement concerns D1 F-39 and is recorded as D-162; it changes none of the ratified texts.

## 1. Ratified texts

Ratified at exactly these hashes; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_41.md` | `302bc3e637fe27e479be60d5bcf8072a609268b1b76de8a1c5b46a44135d64e0` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.38 (`d6e0a9a6…`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_43.md` | `1d519d117d9b133317445e12d624f101908430c992ee5ca4ff6b9575cb65651b` | Accepted executable evidence specification for Slice 1a-core, replacing evidence 1.40 (`09d5aab8…`) |
| `workplans/active/UPMS_Retrieval_Bench_Plan_Candidate_1_2.md` | `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0` | Accepted as part of evidence 1.43 (its §6.10) |

**What they change.** They realize D-154 and D-155:
- the query in two forms (`alternatives`, `semantic_text`);
- at most five similarity proposals per page;
- chunk-aware `expand`;
- two specified retrieval configurations, with configuration 1 (D4 0.38's retrieval) served until the retrieval bench adopts another and the owner ratifies that adoption;
- the bench's procedure.

The change histories quote every edit:
- `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_39_Change_History.md`, `…_0_40_…` and `…_0_41_…`;
- `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_41_Change_History.md`, `…_1_42_…` and `…_1_43_…`;
- `UPMS_Retrieval_Bench_Plan_Candidate_1_1_Change_History.md` and `…_1_2_…`.

**Bound with.**
- The host-check files remain accepted at their hashes; §16.1 is unchanged.
- Profile 0.47 (`UPMS_Pilot_Profile_Binding_Candidate_0_47.md`, `1cf3f6cb…`) names these texts and stays a **proposal**.

## 2. Evidence the owner relied on

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_D4_0_39_Retrieval_Design_Astra_Review.md` | `88100df977a53a501656e31db7dade6c2b26c907834bc8d0a37d479dfb1359e2` | Astra (OpenAI): NO-PASS for 0.39 (SC-A39-01, SC-A39-02, F-A39-01 to F-A39-07); PASS for the implementation as changed in `c53d2dd..ffb638d` |
| `workplans/active/UPMS_D4_0_40_Retrieval_Repairs_Astra_Review.md` | `7b8400b38330f2ced6aa0a4365f42d0d0adde9bf999a8d7a7077b4aafd4ddaed` | Astra: NO-PASS for 0.40 (SC-A40-01, F-A40-01); the other findings closed |
| `workplans/active/UPMS_D4_0_41_Bench_Repairs_Astra_Review.md` | `de2c5b9217fbda905fa8e918e41f5131ea7f8d9b925929b1ef151373c78e19e5` | Astra: **PASS for D4 0.41 with evidence 1.43, profile 0.47 and bench plan 1.2 as the successors of D4 0.38 with evidence 1.40 and profile 0.44** |

Astra is outside the Claude author family.

## 3. Decisions

| ID | Decision | Basis |
| --- | --- | --- |
| **D-160** | **The bench's values:** a margin `δ` of 2 percentage points of first-page recall; no language may lose more than 3 points; at least 60 independent units in each held-out set. Latency limits stay core §14.2's (500 ms warm, 2 s cold). | Question 2, accepted as recommended |
| **D-161** | **The bench's data:** the bench may use the UPMS development sessions as real-session data, locally on the pilot host, and run the bench's candidate models on them, with results reported as counts and rates only. No real Chinese source is named, so Chinese is measured on planted-fact episodes only, and the report states that limit. | Question 3, accepted as recommended |
| **D-162** | **D1 F-39 is to be refined: the guard is against person-level reputation, not against relevance.** The owner: "The 'ranking' that D1 forbids is only for reputation. The 'ranking' you are referring for the embedding … is the ranking for relevance of a search, which does not count as 'reputation'. There are other ranking / scoring systems as well that are not reputation relevant. I would suggest you refine that meaning." The author drafts D1 1.21 refining F-39's clause "Authorship is never an input … to retrieval ranking", for independent review and ratification. Until then D1 1.20 governs as written, and D4 0.41's header without person identity conforms to both. | The owner's instruction. D1 1.20 F-39 now names retrieval ranking without qualification; core §9.13 and D2 §6 follow it. A refinement in D1 permits a later D4 challenger (a speaker in the embedded header) without obliging any lower text to change. |

## 4. Consequences and what this does not decide

- The implementation of Slice 1a-core's retrieval follows D4 0.41. Until the bench runs and an adoption is ratified, retrieval is configuration 1, D4 0.38's.
- **Gate 0 is not passed.** It still waits on the second machine (D-152).
- **Unchanged:** D1 1.20, D2 1.11, core 6.26 with its annexes, the host-check files, and owner decisions D-1 to D-159.
- **Not accepted:** profile 0.47 and the implementation.

