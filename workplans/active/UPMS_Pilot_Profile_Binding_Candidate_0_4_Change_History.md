# UPMS Pilot Profile Binding, Change History (Candidate 0.3 → 0.4)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Each replaced passage is quoted verbatim; applied in order to 0.3, the edits give 0.4 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_3.md` | `d192506acd0d2a39c7bfb9993a04e4526381a248ff6bed0c20509a9be90c662a` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_4.md` | `54628ff04a818f61017b2ea5118a45f3df2cea4abcdd30e9c91932c803ebb6bf` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-12 | Accepted. Data replica and log copy are separate services; the owner states their failure domain; P-3 tests each outage separately | §3.5, P-3 |
| F-G0-19 | P-3 adds the interruption between canonical commit and decision | P-3 |
| Owner bindings and feasibility (review §4.4) | Not repairable by the author; remain owner questions | §7 |

## Edits

### P.4.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.3
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.4
````

### P.4.2 Kind

Was:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revision 0.2 repaired the Codex review of 0.1; revision 0.3 repairs the Codex review of 0.2 (`UPMS_Gate0_Specification_0_2_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md`, `UPMS_Pilot_Profile_Binding_Candidate_0_3_Change_History.md`.
````

Now:

````text
**Kind:** Gate 0 deployment-profile binding (core 6.21 §14 instance), proposal. Revisions 0.2 and 0.3 repaired the Codex reviews of 0.1 and 0.2; revision 0.4 repairs the Codex review of 0.3 (`UPMS_Gate0_Specification_0_3_Independent_Review.md`, NO-PASS). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_4_Change_History.md`.
````

### P.4.3 Companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_3.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_3.md` (the executable evidence specification).
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_4.md` (the D4 specification this profile is bound with) and `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_0_4.md` (the executable evidence specification).
````

### P.4.4 secondary services (F-G0-12)

Was:

````text
| Secondary node | **OWNER**: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It runs a **synchronous PostgreSQL standby**, a **payload mirror**, the **recovery-log copy** and a copy of the **KMS state** (D4 §15), and receives the encrypted backups. Its identity, location and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
````

Now:

````text
| Secondary node and services | **OWNER**: a second machine the owner controls, on another site, reachable over an authenticated channel (for example SSH or a VPN). It hosts two **separate services with separate endpoints**: the **data replica** (a synchronous PostgreSQL standby and the payload mirror) and the **recovery-log copy**; plus a copy of the **KMS state** (D4 §15) and the encrypted backups. The owner states whether the two services share a failure domain (one machine and one network path do). Only an outage of the log copy alone keeps captures and recall going (core §12.4); an outage of the data replica, or of both, withholds acknowledgement and release (core §13; D4 §14.3). Placing the log copy on a third location, such as an object store with conditional writes, removes the shared failure domain. Identities, locations and retention are recorded; credentials are entered by the owner and never stored in the repository | Owner choice; blocks Gate 0 |
````

### P.4.5 P-3 (F-G0-12, F-G0-19)

Was:

````text
| P-3 Recovery log off-site | Synchronous append latency and every outcome of D4 §14.2 | Append through the D4 log writer to the secondary; then (a) cut the network before the append, (b) drop the acknowledgement after a durable off-site append, (c) crash after the local append and before replication, (d) lose the local log after an off-site append, (e) report a durability failure after a complete local write, (f) tear the local tail; during (a), run captures and recall | Latency recorded; log-writing operations return `pending` and are never acknowledged until resolved; captures and recall continue throughout (a); every case resolves each entry to a commit or a void exactly once after reconciliation; the canonical store and both log copies agree, and a restore from each resulting state applies the same entries |
````

Now:

````text
| P-3 Recovery log off-site | Synchronous append latency and every outcome of D4 §14.2, under each outage of D4 §14.3's service matrix | Append through the D4 log writer to the log copy; then (a) stop only the log-copy service, (b) stop only the data replica, (c) cut the shared network path; (d) drop the acknowledgement after a durable off-site append; (e) crash after the local append and before replication; (f) lose the local log after an off-site append; (g) report a durability failure after a complete local write; (h) tear the local tail; (i) stop the log copy between the canonical commit and the `commit` decision; during (a) to (c), run captures and recall | Latency recorded; (a) log-writing operations return `pending` while captures and recall continue; (b) and (c) captures return `replica_unavailable` and recall `release_unavailable`, with nothing acknowledged or released without its copies; (d) to (i) every operation entry is decided exactly once after reconciliation, and nothing is acknowledged before its `commit` decision; the canonical store and both log copies agree, and a restore from each resulting state decides and applies the same entries |
````

### P.4.6 appendix

Was:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; the Codex reviews of 0.1 and 0.2.
````

Now:

````text
- **Read directly:** core 6.21 §§1–14 (parts), §§15–18; the retrieval-and-scale annex in full; D2 1.7 §§7, 9, 10.6; the D-121/D-122 record; the Codex reviews of 0.1 to 0.3.
````
