# UPMS Retrieval Method, Change History (D2 Candidate 1.11 → 1.12)

28 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.12 realizes owner decision D-186 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`), which disposed of SERIOUS CHALLENGE SC-R10-A (`UPMS_Owner_Questions_17_2026-11-28.md` §2) by option (a). Each replaced passage is quoted verbatim; applied in order to 1.11, the edits give 1.12 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Retrieval_Method_D2_Candidate_1_12.md` | `43d9d6ef548e6e67978b65190576cb0c8999dafcad126f5e6087c8e1bff625f6` |

## Why

- **The conflict.** D2 1.11 §2 put identities, counts, coverage and continuations in the envelope `E`. The envelope's 256-token bound cannot hold them: a one-item search answer's structure measured about 1,950 reference tokens with the pinned tokenizer. D4 0.51 §10.10 counted all of it as content, against orientation's 1,500.
- **The ruling.** `C` stays the memory text. The structure becomes a part of its own, `G`, bounded per class by D4. It enters `X` and the task budget's returned-context component, so a task's returned context stays bounded.
- **Method impact.** Admission, the runtime cut and the witness `k*` still concern `C` only. A result that does not count `G` apart has `G_ref = 0` and over-counts `C`, which no rule of D2 treats as unsafe.

## Edits

### 1.12.1 title

Was:

````text
# UPMS Retrieval Method: D2 Candidate 1.11

````

Now:

````text
# UPMS Retrieval Method: D2 Candidate 1.12

````

### 1.12.2 kind

Was:

````text
first candidate, revision 1.11.
````

Now:

````text
first candidate, revision 1.12.
````

### 1.12.3 kind: revision 1.12

Was:

````text
uses reference-token counts of every component in both modes (`UPMS_Retrieval_Method_D2_Candidate_1_11_Change_History.md`).
````

Now:

````text
uses reference-token counts of every component in both modes (`UPMS_Retrieval_Method_D2_Candidate_1_11_Change_History.md`); revision 1.12 realizes owner decision D-186 (`UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md`), which disposed of SC-R10-A: `C` stays the memory text, the rest of a result's content texts is a bounded structure part `G`, and `X` and the task budget's returned-context component count it (`UPMS_Retrieval_Method_D2_Candidate_1_12_Change_History.md`).
````

### 1.12.4 date

Was:

````text
**Date:** 6 November 2026

````

Now:

````text
**Date:** 28 November 2026

````

### 1.12.5 status

Was:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.7. Not accepted, not ratified; D2 1.7 governs until this revision is reviewed and ratified, together with core 6.25, which it serves.
````

Now:

````text
**Status:** PROPOSED revision of the accepted-current D2 1.11 (`UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md`). Not accepted, not ratified; D2 1.11 governs until this revision is reviewed and ratified.
````

### 1.12.6 author

Was:

````text
recorded as D-133. No subagents were used.
````

Now:

````text
recorded as D-133; revision 1.12 after the owner's ruling on owner questions 17 §2 (28 November 2026), recorded as D-186. No subagents were used.
````

### 1.12.7 E and G

Was:

````text
| `E(π)` | **Control envelope** `E_ref(π)`: the size, in reference tokens, of the rest of the rendered result in tool-mediated mode (status, error codes, identities, counts and coverage, cut statements, continuations, next-call hints), which carries no memory text
````

Now:

````text
| `G(π)` | **Structure part** `G_ref(π)`: in tool-mediated mode, the size in reference tokens of the rest of a result's content texts besides its memory text (identities, counts and coverage, cut statements, continuations), for a result that counts the two apart (D-186). It carries no memory text, and is bounded per response by a per-class structure limit. A result that does not count them apart counts its whole content texts as `C`, which over-counts its memory text, and has `G_ref = 0`; in assembled mode `G_ref = 0` | reference tokens |
| `E(π)` | **Control envelope** `E_ref(π)`: the size, in reference tokens, of the control envelope in tool-mediated mode (status, error codes, sizes and bounds, counts, next-call hints), which carries no memory text
````

### 1.12.8 X

Was:

````text
`X(τ)`, everything UPMS released for it in reference tokens, `C_ref + E_ref` over its results
````

Now:

````text
`X(τ)`, everything UPMS released for it in reference tokens, `C_ref + G_ref + E_ref` over its results
````

### 1.12.9 §7.3 which quantity

Was:

````text
**Which quantity each rule constrains.** Every returned-context limit (class, agent-requested and the task budget's component), the estimate
````

Now:

````text
**Which quantity each rule constrains.** Every returned-context limit (class and agent-requested), the estimate
````

### 1.12.10 §7.3 G and the task component

Was:

````text
`E` is bounded per response by the profile (core 6.25 §14.2) and enters only the release accounting `X` (§10.7).
````

Now:

````text
`E` is bounded per response by the profile (core 6.25 §14.2) and enters only the release accounting `X` (§10.7). `G` is bounded per response by the class's structure limit, which D4 sets as an initial default, and enters `X`. The task budget's returned-context component bounds `C + G` over a task (D-186).
````

### 1.12.11 §7.3 not total release

Was:

````text
the task budget's component bounds the content UPMS releases over a task, not total release, since envelopes are additional.
````

Now:

````text
the task budget's component bounds the content and structure UPMS releases over a task, not total release, since envelopes are additional.
````

### 1.12.12 §10.7

Was:

````text
the content and control envelope of every result
````

Now:

````text
the content, structure part and control envelope of every result
````
