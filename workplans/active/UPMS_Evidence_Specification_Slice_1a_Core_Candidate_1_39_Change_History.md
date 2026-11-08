# UPMS Executable Evidence Specification, Slice 1a-core, Change History (Candidate 1.38 → 1.39)

8 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 1.39 is the evidence for D4 0.37 after owner decision D-150 (`UPMS_Owner_Decisions_Implementation_Startup_2026-11-08.md`), which resolves SERIOUS CHALLENGE SC-I2-01 in direction. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_39.md` | `4d1b36d4912cccde36f574ce27b958441efe6b75864bd295b9e94e7c59e0acf0` |

## Edits

### E1.39.1 title

Was:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.38
````

Now:

````text
# UPMS Executable Evidence Specification: Slice 1a-core, Candidate 1.39
````

### E1.39.2 Kind

Was:

````text
**Kind:** Executable evidence specification (core 6.25 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.36. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrected three oracles found by the Codex review of 1.3; revision 1.5 corrected W-7 after the Codex review of 1.4; revision 1.6 corrected W-8 after the Codex review of 1.5 and passed the reviews of packages 1.6 to 1.8; revision 1.7 follows D4 0.10 into the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): T17, RETRY-1, X21, V-5, V-35, V-49 and I-6 are rewritten for tool-mediated mode, §4.11 adds cases for core T169 to T173, and Appendix B replaces the allocation clauses; revision 1.8 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send bound, layers on every read, accounting of every result, sharper fixtures and the bindings; revision 1.9 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component at both layers, the full layer fallback, and the before-send order of size-only accounting (CM-8); revision 1.9 was ratified; revision 1.10 adds the evidence for application-level encryption at rest (D-143): S-9 and ENC-1, and the allocation enforced by UPMS; revision 1.11 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): W-18 and N-18 follow D4 §16, and S-9 and ENC-1 observe temporary storage, the cache's bound, TTL and shutdown, the derived-key inventory, E2 lookups and every UPMS process; revision 1.12 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): W-18 drives growth through the reserve boundary, ENC-1 tests derived-key lifetimes, wrapping and stalled decryption, and S-9 taps the database's writes; revision 1.13 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): the barrier drops derived keys, cached-key ages are observed directly, and ENC-1(k) tests the derived-key lifecycle; revision 1.14 repairs the Codex review of package 1.15 (`UPMS_Gate0_Specification_1_15_Independent_Review.md`, NO-PASS for the evidence, PASS for D4 0.16): ENC-1(k) covers hub keys and ENC-1(l) checks the introspection's output for key material; revision 1.14 was ratified with D4 0.16 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`); revision 1.15 added HC-1 for the host confidentiality check (D-144); revision 1.16 rewrites HC-1 and its rows after the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS). Revision 1.17 repairs HC-1 after the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS). Revision 1.18 repairs HC-1 after the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS). Revision 1.19 repairs HC-1 after the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS). Revision 1.20 repairs HC-1 after the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS). Revision 1.21 repairs the mutant-harness rule after the review of package 1.22 (`UPMS_Gate0_Specification_1_22_Independent_Review.md`, D4 0.22 PASS, evidence NO-PASS on R22-01); revision 1.22 requires a catch to be a failure inside a test body after the review of package 1.23 (`UPMS_Gate0_Specification_1_23_Independent_Review.md`, R23-01). Revision 1.23 attributes catches to the mutation by differential reruns after the review of package 1.24 (`UPMS_Gate0_Specification_1_24_Independent_Review.md`, R24-01, R24-02). Revision 1.24 requires the unchanged-checker comparison to have run its body to the end, after the review of package 1.25 (`UPMS_Gate0_Specification_1_25_Independent_Review.md`, R25-01). It was ratified with D4 0.22. Revision 1.25 is the evidence for D4 0.23 after owner decision D-145 and the fresh review by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`). Revision 1.26 is the evidence for D4 0.24 after D-146 and the reviews of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md` and `UPMS_Gate0_Specification_1_27_Gemini_Review.md`). Revision 1.27 is the evidence for D4 0.25 after the reviews of package 1.28 (`UPMS_Gate0_Specification_1_28_Astra_Review.md` and `UPMS_Gate0_Specification_1_28_Gemini_Review.md`). Revision 1.28 is the evidence for D4 0.26 after D-147 and the Astra review of package 1.29 (`UPMS_Gate0_Specification_1_29_Astra_Review.md`). Revision 1.29 is the evidence for D4 0.27 after the Astra review of package 1.30 (`UPMS_Gate0_Specification_1_30_Astra_Review.md`). Revision 1.30 is the evidence for D4 0.28 after the Astra review of package 1.31 (`UPMS_Gate0_Specification_1_31_Astra_Review.md`). Revision 1.31 is the evidence for D4 0.29 after the Astra review of package 1.32 (`UPMS_Gate0_Specification_1_32_Astra_Review.md`). Revision 1.32 is the evidence for D4 0.30 after the Astra review of package 1.33 (`UPMS_Gate0_Specification_1_33_Astra_Review.md`). Revision 1.33 is the evidence for D4 0.31 after the Astra review of package 1.34 (`UPMS_Gate0_Specification_1_34_Astra_Review.md`). Revision 1.34 is the evidence for D4 0.32 after the Astra review of package 1.35 (`UPMS_Gate0_Specification_1_35_Astra_Review.md`). Revision 1.35 is the evidence for D4 0.33 after the Astra review of package 1.36 (`UPMS_Gate0_Specification_1_36_Astra_Review.md`). Revision 1.36 is the evidence for D4 0.34 after the Astra review of package 1.37 (`UPMS_Gate0_Specification_1_37_Astra_Review.md`); its mutant runner places failures and hangs from the stack instead of from phase marks. Revision 1.37 is the evidence for D4 0.35 after the Astra review of package 1.38 (`UPMS_Gate0_Specification_1_38_Astra_Review.md`): no timeout is scored as a catch. Revision 1.38 is the evidence for D4 0.36 after the Astra review of package 1.39 (`UPMS_Gate0_Specification_1_39_Astra_Review.md`): a failure is placed from its whole traceback. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38_Change_History.md`.
````

Now:

````text
**Kind:** Executable evidence specification (core 6.25 §16, Gate 0: "executable test specification"), the acceptance evidence for the Slice 1a-core D4 specification 0.37. Revisions 0.2 to 1.2 repaired the Codex reviews of 0.1 to 1.1; revision 1.3 repaired the Codex review of 1.2 after an adversarial verification of every Appendix B row and of the whole D4 text: §4.9 extends the cases for 74 clauses whose duties were not all exercised, §4.10 covers 36 obligations the inventory lacked, and §7 states what the clause mutation run checks and what it does not; revision 1.4 corrected three oracles found by the Codex review of 1.3; revision 1.5 corrected W-7 after the Codex review of 1.4; revision 1.6 corrected W-8 after the Codex review of 1.5 and passed the reviews of packages 1.6 to 1.8; revision 1.7 follows D4 0.10 into the context modes of the ratified core 6.25 and D2 1.11 (D-133, D-136): T17, RETRY-1, X21, V-5, V-35, V-49 and I-6 are rewritten for tool-mediated mode, §4.11 adds cases for core T169 to T173, and Appendix B replaces the allocation clauses; revision 1.8 repairs the Codex review of package 1.9 (`UPMS_Gate0_Specification_1_9_Independent_Review.md`, NO-PASS): the send bound, layers on every read, accounting of every result, sharper fixtures and the bindings; revision 1.9 repairs the Codex review of package 1.10 (`UPMS_Gate0_Specification_1_10_Independent_Review.md`, NO-PASS): `get_context`'s retrieval component at both layers, the full layer fallback, and the before-send order of size-only accounting (CM-8); revision 1.9 was ratified; revision 1.10 adds the evidence for application-level encryption at rest (D-143): S-9 and ENC-1, and the allocation enforced by UPMS; revision 1.11 repairs the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, NO-PASS): W-18 and N-18 follow D4 §16, and S-9 and ENC-1 observe temporary storage, the cache's bound, TTL and shutdown, the derived-key inventory, E2 lookups and every UPMS process; revision 1.12 repairs the Codex review of package 1.13 (`UPMS_Gate0_Specification_1_13_Independent_Review.md`, NO-PASS): W-18 drives growth through the reserve boundary, ENC-1 tests derived-key lifetimes, wrapping and stalled decryption, and S-9 taps the database's writes; revision 1.13 repairs the Codex review of package 1.14 (`UPMS_Gate0_Specification_1_14_Independent_Review.md`, NO-PASS): the barrier drops derived keys, cached-key ages are observed directly, and ENC-1(k) tests the derived-key lifecycle; revision 1.14 repairs the Codex review of package 1.15 (`UPMS_Gate0_Specification_1_15_Independent_Review.md`, NO-PASS for the evidence, PASS for D4 0.16): ENC-1(k) covers hub keys and ENC-1(l) checks the introspection's output for key material; revision 1.14 was ratified with D4 0.16 (`UPMS_Owner_Ratification_D4_0_16_Evidence_1_14_2026-11-06.md`); revision 1.15 added HC-1 for the host confidentiality check (D-144); revision 1.16 rewrites HC-1 and its rows after the Codex review of package 1.17 (`UPMS_Gate0_Specification_1_17_Independent_Review.md`, NO-PASS). Revision 1.17 repairs HC-1 after the review of package 1.18 (`UPMS_Gate0_Specification_1_18_Independent_Review.md`, NO-PASS). Revision 1.18 repairs HC-1 after the review of package 1.19 (`UPMS_Gate0_Specification_1_19_Independent_Review.md`, NO-PASS). Revision 1.19 repairs HC-1 after the review of package 1.20 (`UPMS_Gate0_Specification_1_20_Independent_Review.md`, NO-PASS). Revision 1.20 repairs HC-1 after the review of package 1.21 (`UPMS_Gate0_Specification_1_21_Independent_Review.md`, NO-PASS). Revision 1.21 repairs the mutant-harness rule after the review of package 1.22 (`UPMS_Gate0_Specification_1_22_Independent_Review.md`, D4 0.22 PASS, evidence NO-PASS on R22-01); revision 1.22 requires a catch to be a failure inside a test body after the review of package 1.23 (`UPMS_Gate0_Specification_1_23_Independent_Review.md`, R23-01). Revision 1.23 attributes catches to the mutation by differential reruns after the review of package 1.24 (`UPMS_Gate0_Specification_1_24_Independent_Review.md`, R24-01, R24-02). Revision 1.24 requires the unchanged-checker comparison to have run its body to the end, after the review of package 1.25 (`UPMS_Gate0_Specification_1_25_Independent_Review.md`, R25-01). It was ratified with D4 0.22. Revision 1.25 is the evidence for D4 0.23 after owner decision D-145 and the fresh review by Gemini 3.8 Flash (`UPMS_Host_Check_Fresh_Review_Gemini_3_8_Flash.md`). Revision 1.26 is the evidence for D4 0.24 after D-146 and the reviews of package 1.27 (`UPMS_Gate0_Specification_1_27_Independent_Review.md` and `UPMS_Gate0_Specification_1_27_Gemini_Review.md`). Revision 1.27 is the evidence for D4 0.25 after the reviews of package 1.28 (`UPMS_Gate0_Specification_1_28_Astra_Review.md` and `UPMS_Gate0_Specification_1_28_Gemini_Review.md`). Revision 1.28 is the evidence for D4 0.26 after D-147 and the Astra review of package 1.29 (`UPMS_Gate0_Specification_1_29_Astra_Review.md`). Revision 1.29 is the evidence for D4 0.27 after the Astra review of package 1.30 (`UPMS_Gate0_Specification_1_30_Astra_Review.md`). Revision 1.30 is the evidence for D4 0.28 after the Astra review of package 1.31 (`UPMS_Gate0_Specification_1_31_Astra_Review.md`). Revision 1.31 is the evidence for D4 0.29 after the Astra review of package 1.32 (`UPMS_Gate0_Specification_1_32_Astra_Review.md`). Revision 1.32 is the evidence for D4 0.30 after the Astra review of package 1.33 (`UPMS_Gate0_Specification_1_33_Astra_Review.md`). Revision 1.33 is the evidence for D4 0.31 after the Astra review of package 1.34 (`UPMS_Gate0_Specification_1_34_Astra_Review.md`). Revision 1.34 is the evidence for D4 0.32 after the Astra review of package 1.35 (`UPMS_Gate0_Specification_1_35_Astra_Review.md`). Revision 1.35 is the evidence for D4 0.33 after the Astra review of package 1.36 (`UPMS_Gate0_Specification_1_36_Astra_Review.md`). Revision 1.36 is the evidence for D4 0.34 after the Astra review of package 1.37 (`UPMS_Gate0_Specification_1_37_Astra_Review.md`); its mutant runner places failures and hangs from the stack instead of from phase marks. Revision 1.37 is the evidence for D4 0.35 after the Astra review of package 1.38 (`UPMS_Gate0_Specification_1_38_Astra_Review.md`): no timeout is scored as a catch. Revision 1.38 is the evidence for D4 0.36 after the Astra review of package 1.39 (`UPMS_Gate0_Specification_1_39_Astra_Review.md`): a failure is placed from its whole traceback. Revision 1.39 is the evidence for D4 0.37 (D-150): RL-1 case (m) exercises both dispositions of an unresolved entry whose preconditions fail, `void` at ordinary start-up and containment in restore. Change maps: `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_2_Change_History.md` to `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_39_Change_History.md`.
````

### E1.39.3 Bound with

Was:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_42.md` ("profile §n").
````

Now:

````text
**Bound with:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_37.md` ("D4 §n") and `UPMS_Pilot_Profile_Binding_Candidate_0_43.md` ("profile §n").
````

### E1.39.4 RL-1 case (m)

Was:

````text
retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations |
````

Now:

````text
retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations; **(m)** append two operation entries for one scope, the second prepared against the revision the first replaces, then crash before either canonical commit; restart, and separately restore from a cut taken before the first entry |
````

### E1.39.5 C-14.2-13

Was:

````text
| C-14.2-13 | Startup reconciliation (a)–(d) by authenticated presence | RL-1(d)–(j) | covered |  |
````

Now:

````text
| C-14.2-13 | Startup reconciliation (a)–(d) by authenticated presence; at ordinary start-up an entry without a row whose preconditions fail is decided `void` (D-150) | RL-1(d)–(j), RL-1(m) | covered | D4 0.37 |
````

### E1.39.6 coverage map

Was:

````text
Every contract section of the D4 specification 0.36 and the cases
````

Now:

````text
Every contract section of the D4 specification 0.37 and the cases
````

### E1.39.7 clause inventory

Was:

````text
The normative clauses of the **D4 specification 0.36**, one testable
````

Now:

````text
The normative clauses of the **D4 specification 0.37**, one testable
````

### E1.39.8 RL-1 outcome (m)

Was:

````text
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations; **(m)** append two operation entries for one scope, the second prepared against the revision the first replaces, then crash before either canonical commit; restart, and separately restore from a cut taken before the first entry | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree; **(l)** after (k), restore from a cut preceding the voided deletion's outcome in which the record that made its preview change is lost, then retry the confirmation with the same `request_id`; likewise retry a committed operation after restoring a cut preceding its commit: the voided retry returns its original result record, structured fields included (the fresh preview and its confirmation token) or, when that record is missing since restore, its receipt with the record listed as missing, never a recomputed preview, and deletes nothing; a `revision_conflict` retry whose reported current revision is absent from the restored cut returns the receipt naming that revision as missing; the committed retry returns its original success with the original identities; **(m)** crash after the canonical failure row with outcome `void` is durable and before either log copy holds the `void` decision; restore both by promoting the data replica and from a cut containing that row: the entry is decided `void`, the original error result is returned on retry, a durable `void` decision is appended, and no deletion or correction is applied | Treating an idempotency row's presence as success; holding a canonical lock across the off-site wait; a retry after restore re-executing a terminal request; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known |
````

Now:

````text
| RL-1 | Recovery log (D4 §14.2, §14.3) | (a) Stop only the log-copy service and, during it, run captures and a real recall whose release record must commit; (b) stop only the data replica; (c) cut the shared path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) crash after both appends and before the canonical commit; (g) crash after the canonical commit and before the `commit` decision; (h) delete the local log after an off-site append; (i) report a durability failure after a complete local write; (j) tear the local tail, with and without the off-site copy holding that position; (k) make a correction's and, separately, a deletion's preconditions fail between their append and their canonical commit, and interrupt the `void` decision's replication; retry each with the same `request_id`; restore from each resulting state, including a restore from a cut taken before the voided operations; **(m)** append two operation entries for one scope, the second prepared against the revision the first replaces, then crash before either canonical commit; restart, and separately restore from a cut taken before the first entry | (a) log-writing operations return `pending` and are never acknowledged; captures and the recall complete and are delivered; (b) and (c) captures `replica_unavailable` and recall `release_unavailable`, nothing acknowledged or released without its copies; (d)–(j) each operation entry is decided exactly once after reconciliation, present in either authenticated copy means present, a torn tail is replaced from the off-site copy or discarded only when that copy lacks it, and nothing is acknowledged before its `commit` decision; (k) both end in durable `void` decisions with `revision_conflict` or `preview_changed`, the stored retry result is that error, and **no restore applies either voided operation**: the corrected record and the deleted record are restored as they were; in every case the canonical store and both log copies agree; **(l)** after (k), restore from a cut preceding the voided deletion's outcome in which the record that made its preview change is lost, then retry the confirmation with the same `request_id`; likewise retry a committed operation after restoring a cut preceding its commit: the voided retry returns its original result record, structured fields included (the fresh preview and its confirmation token) or, when that record is missing since restore, its receipt with the record listed as missing, never a recomputed preview, and deletes nothing; a `revision_conflict` retry whose reported current revision is absent from the restored cut returns the receipt naming that revision as missing; the committed retry returns its original success with the original identities; **(m)** crash after the canonical failure row with outcome `void` is durable and before either log copy holds the `void` decision; restore both by promoting the data replica and from a cut containing that row: the entry is decided `void`, the original error result is returned on retry, a durable `void` decision is appended, and no deletion or correction is applied | Treating an idempotency row's presence as success; holding a canonical lock across the off-site wait; a retry after restore re-executing a terminal request; acknowledging before the `commit` decision; applying an operation entry without its decision; purging during restore before all decisions are known; **(m)** at start-up the first is decided `commit` and the second `void` (`revision_changed`) with its receipt, and a retry of the second with the same `request_id` returns that void result; in the restore the second entry's scope is contained (`restore_unresolved`) whenever its preconditions fail in the replay state, never decided `void` (D4 §14.2(d), §14.4; D-150) |
````
