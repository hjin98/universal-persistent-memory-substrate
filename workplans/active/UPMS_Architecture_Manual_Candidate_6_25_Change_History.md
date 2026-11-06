# UPMS Architecture Manual, Change History A.35 (Candidate 6.24 → 6.25)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 6.25 repairs F624-01 of the Codex review of 6.24 (`UPMS_Candidate_6_24_Independent_Review.md`, NO-PASS) and cites D2 1.11. Each replaced passage is quoted verbatim; applied in order to 6.24, the edits give 6.25 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_24.md` | `88788928358dc054adb028d1407aca5004dbe9984a34a008962ba3b118504910` |
| `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F624-01 | §14.2 says the task budget bounds content released per task, with envelopes additional and measured and the push bounded separately | §14.2 |
| SC-D2110-01 (D2) | D2 1.11 cited as the co-dependency | §1.4, §10.4.2, T173, §18.2, §18.3 |

## Edits

### A.35.1 title

Was:

````text
# UPMS Architecture Manual (Review Candidate 6.24)
````

Now:

````text
# UPMS Architecture Manual (Review Candidate 6.25)
````

### A.35.2 status

Was:

````text
**Status: proposed D3 architecture, review candidate 6.24; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

Now:

````text
**Status: proposed D3 architecture, review candidate 6.25; not accepted-current and not implementation-qualified.** Core 6.21 with its retrieval-and-scale annex and anonymous-review annex 6.7 stays accepted-current until this revision is ratified (`UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md`). UPMS (Universal Persistent Memory Substrate) is a model-independent memory for continuing project work and scientific inquiry by people and agents. It records what was acknowledged (**evidence**: events, observations, received claims, results, references) and what was believed, analyzed and argued (**theory**: hypotheses, arguments, assessments, decisions) on one record model, keeps revisable assessments, shows the standing of each claim without choosing winners, and gives each reader a fast orientation map. It never infers permission from remembered text.
````

### A.35.3 revision paragraph

Was:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). **Revision 6.23** repairs the Codex review of 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS): a control envelope and a defined response at budget exhaustion (SC622-01), availability rather than window identity for reuse (F622-01), and assembled-mode qualification that P-11 does not yet meet (F622-02); D2 1.9 carries the measurement repairs (change history A.33, `UPMS_Architecture_Manual_Candidate_6_23_Change_History.md`). **Revision 6.24** repairs the Codex review of 6.23 (`UPMS_Candidate_6_23_Independent_Review.md`, NO-PASS, SC623-01): the task budget bounds the **content** UPMS releases; control envelopes are additional, bounded per response and measured, and no hard bound on total release is claimed. This is the author's choice between the two coherent options that review named, within D-133 (b), for the owner to confirm at ratification; D2 1.10 reconciles its quantities (change history A.34, `UPMS_Architecture_Manual_Candidate_6_24_Change_History.md`). The review package (D-56) is:
````

Now:

````text
**Revision 6.18 and its files.** Revision 6.18, at the product owner's request "Start drafting" (5 November 2026), answers the SERIOUS CHALLENGE that core 6.17 has no governed design for memory beyond its pilot envelope (owner decision D-101). It adds the retrieval-and-scale annex, opens a D2 parent for retrieval (§1.4), and points §§4.3, 10, 12.4, 14, 15, 16 and 18 to the annex; every other rule of core 6.17 is kept (change history A.28). **Revision 6.19** repairs the Codex review of 6.18 (NO-PASS, `UPMS_Candidate_6_18_Independent_Review.md`), under the owner's delegation of the review cycle: the repairs are in the annex, D1 1.20 and D2 1.1, and the core changes only in its version references (change history A.29). **Revision 6.20** repairs the Codex review of 6.19 (`UPMS_Candidate_6_19_Independent_Review.md`: PASS for D1 1.18, NO-PASS for D2 1.1 and this core): the repairs are in D2 1.2 and the annex, D1 1.20 is editorial, and the core again changes only in its version references (change history A.30). **Revision 6.21** repairs the Codex review of 6.20 (`UPMS_Candidate_6_20_Independent_Review.md`: PASS for D1 1.19, NO-PASS for D2 1.2 and this core): the repairs are in D2 1.3 and annex T167, D1 1.20 is editorial, and the core changes only in its version references and review records (change history A.31). **Revision 6.22**, at the owner's decision D-133 (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`), answers SERIOUS CHALLENGE SC-P6-01 (`UPMS_Serious_Challenge_Context_Allocation_Codex_2026-11-06_Revision_2.md`): the per-input context allocation of §10.4 and §14.2 cannot be realized through a runtime that does not expose its context assembly, as Gate 0 probe P-6 showed for Codex. It splits §10.4 into an **assembled mode**, which keeps 6.21's allocation, and a **tool-mediated mode**, with a weaker, stated guarantee and a procedure for exposing memory economically; it binds a mode per runtime (§14.1, §14.2), adds T169 to T173 and records D-121 to D-133 (§18.2). The annexes are unchanged; D2 1.8 carries the measurement (change history A.32, `UPMS_Architecture_Manual_Candidate_6_22_Change_History.md`). **Revision 6.23** repairs the Codex review of 6.22 (`UPMS_Candidate_6_22_Independent_Review.md`, NO-PASS): a control envelope and a defined response at budget exhaustion (SC622-01), availability rather than window identity for reuse (F622-01), and assembled-mode qualification that P-11 does not yet meet (F622-02); D2 1.9 carries the measurement repairs (change history A.33, `UPMS_Architecture_Manual_Candidate_6_23_Change_History.md`). **Revision 6.24** repairs the Codex review of 6.23 (`UPMS_Candidate_6_23_Independent_Review.md`, NO-PASS, SC623-01): the task budget bounds the **content** UPMS releases; control envelopes are additional, bounded per response and measured, and no hard bound on total release is claimed. This is the author's choice between the two coherent options that review named, within D-133 (b), for the owner to confirm at ratification; D2 1.10 reconciles its quantities (change history A.34, `UPMS_Architecture_Manual_Candidate_6_24_Change_History.md`). **Revision 6.25** corrects §14.2's summary of the task bound (F624-01 of `UPMS_Candidate_6_24_Independent_Review.md`) and cites D2 1.11, which states the unit of every size (change history A.35, `UPMS_Architecture_Manual_Candidate_6_25_Change_History.md`). The review package (D-56) is:
````

### A.35.4 §14.2 task bound wording (F624-01)

Was:

````text
the task budget's returned-context component bounds release per task (annex R9)
````

Now:

````text
the task budget's returned-context component bounds the **content** released per task (annex R9); control envelopes are additional, each bounded, and measured with the release; the session-start push is bounded separately
````

### A.35.5 §1.4 D2 1.11

Was:

````text
also rely on the proposed D2 1.10 (§2 reference tokens and content size, §7.3, §10.7)
````

Now:

````text
also rely on the proposed D2 1.11 (§2 units, reference tokens and content size, §7.3, §10.7)
````

### A.35.6 item 7 D2 1.11

Was:

````text
measured (D2 1.10 §10.7). The agent
````

Now:

````text
measured (D2 1.11 §10.7). The agent
````

### A.35.7 item 7 D2 1.11 (second)

Was:

````text
not assumed (D2 1.10 §10.7; §15.2).
````

Now:

````text
not assumed (D2 1.11 §10.7; §15.2).
````

### A.35.8 T173 D2 1.11

Was:

````text
(D2 1.10 §10.7): each evaluated task
````

Now:

````text
(D2 1.11 §10.7): each evaluated task
````

### A.35.9 §18.2 D2 1.11

Was:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.10 |
````

Now:

````text
| D-133 | Two context modes, assembled and tool-mediated; the tool-mediated guarantee and exposure procedure; context cost measured; the OMP harness tests assembled mode (`UPMS_Owner_Decisions_Context_Modes_2026-11-06.md`) | §10.4, §14.1, §14.2, T169 to T173; D2 1.11 |
````

### A.35.10 §18.3 6.25

Was:

````text
Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65). Revision 6.23 repairs the Codex review of 6.22 (SC622-01, F622-01, F622-02; with SC-D218-01 and F-D218-01 in D2 1.9). Revision 6.24 repairs the review of 6.23 (SC623-01; SC-D219-01 in D2 1.10).
````

Now:

````text
Revision 6.22 answers SERIOUS CHALLENGE SC-P6-01, raised by the author from Gate 0 probe P-6 and sustained by the Codex reviews of the Gate 0 packages 1.7 and 1.8: the per-input allocation cannot be realized through a runtime whose context assembly is private. The answer is the mode split of §10.4, chosen by the owner (D-133); the option the challenge's revision 2 called D (hook-bounded release through Codex hooks) is not adopted, since tool-mediated mode needs no hooks and the hooks could not be shown authoritative (F-G0-65). Revision 6.23 repairs the Codex review of 6.22 (SC622-01, F622-01, F622-02; with SC-D218-01 and F-D218-01 in D2 1.9). Revision 6.24 repairs the review of 6.23 (SC623-01; SC-D219-01 in D2 1.10), and revision 6.25 the review of 6.24 (F624-01; SC-D2110-01 in D2 1.11).
````
