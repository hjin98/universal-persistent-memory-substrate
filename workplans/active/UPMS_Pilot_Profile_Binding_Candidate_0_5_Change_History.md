# UPMS Pilot Profile Binding, Change History (Candidate 0.4 → 0.5)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.4, the edits give 0.5 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_4.md` | `54628ff04a818f61017b2ea5118a45f3df2cea4abcdd30e9c91932c803ebb6bf` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_5.md` | `1f4ba1b766bb387995b459b13e9c111cd95fcc3d254754c6586533c94b1c3faa` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-24 | P-6 checks whether the integration can reserve one allocation per model input | P-6 |
| Review §4.3, stale descriptions | The unavailable outcome now covers every agent-facing read | §3.2, P-6, question 5 |

## Edits

### P.5.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.4
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.5
````

### P.5.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 and 0.3 repaired the Codex reviews of 0.1 and 0.2; revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_4_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 to 0.4 repaired the Codex reviews of 0.1 to 0.3; revision 0.5 repairs the Codex review of 0.4 (`UPMS_Gate0_Specification_0_4_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_5_Change_History.md`.
````

### P.5.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4.md` (the executable evidence specification).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_5.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_5.md` (the executable evidence specification).
````

### P.5.4 tokenizer (review §4.3)

Was:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Context assembly (core §10.4) uses the model's actual tokenizer when UPMS has it; otherwise the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). Probe P-6 establishes which applies; if neither, no allowance can be measured and `get_context` is unavailable (D4 §10.8) | Per run |
````

Now:

````text
| Model, tokenizer, provider account and configuration | Recorded per qualification run, never bound as a permanent default (core §14.1). Every agent-facing read is bounded by one context allocation per model input (D4 §10.10), sized with the model's actual tokenizer when UPMS has it, otherwise with the UTF-8 byte count of the rendered text, which bounds the token count from above only if the model's tokenizer is byte-level BPE (each token covers at least one byte). Probe P-6 establishes which applies; if neither, no allocation can be measured and **no agent-facing read** is available (D4 §10.10) | Per run |
````

### P.5.5 P-6 (F-G0-24, review §4.3)

Was:

````text
| P-6 Tokenizer and remaining input | Whether UPMS can use the model's actual tokenizer or the byte bound, and whether Codex can tell an MCP server the remaining input | Check what the integration exposes; establish from the model provider's documentation or the tokenizer itself whether the model's tokenizer is byte-level BPE; compare the byte bound with reported counts on texts including code, Chinese and tool schemas as a sanity check, not as the justification | The actual tokenizer, or the byte bound with its byte-level premise documented; whether remaining input is available is recorded. If remaining input is unavailable, `get_context` is recorded as unavailable with Codex (D4 §10.8, reading R-9) |
````

Now:

````text
| P-6 Tokenizer, remaining input and assembly | Whether UPMS can use the model's actual tokenizer or the byte bound; whether Codex can tell an MCP server the remaining input; and whether the integration can reserve one allocation per model input and pass it to every read of that input | Check what the integration exposes; establish from the model provider's documentation or the tokenizer itself whether the model's tokenizer is byte-level BPE; compare the byte bound with reported counts on texts including code, Chinese and tool schemas as a sanity check, not as the justification; observe whether Codex issues several UPMS reads for one model input, concurrently or in sequence | The actual tokenizer, or the byte bound with its byte-level premise documented; whether remaining input and per-input reservation are available is recorded. If either is unavailable, **every agent-facing read** is recorded as unavailable with Codex (D4 §10.10, reading R-9) |
````

### P.5.6 question 5 (review §4.3)

Was:

````text
5. If probe P-6 shows Codex cannot report remaining input, whether to accept `get_context` as unavailable with Codex, or to ask D3 for a different context rule under the memory-service profile.
````

Now:

````text
5. If probe P-6 shows that Codex cannot report remaining input or reserve one allocation per model input, **every agent-facing read** is unavailable with Codex: whether to accept that, or to ask D2 and D3 for a different context rule under the memory-service profile.
````

### P.5.7 appendix

Was:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; the Codex reviews of 0.1 to 0.3.
````

Now:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; the Codex reviews of 0.1 to 0.4.
````
