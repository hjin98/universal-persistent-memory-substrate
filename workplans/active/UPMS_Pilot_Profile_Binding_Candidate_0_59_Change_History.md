# UPMS Pilot Profile Binding, Change Map (Candidate 0.58 → 0.59)

20 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.59 follows Astra's review of D4 0.49 and evidence 1.51 (`UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`, NO-PASS). **F-D449-01:** P-13's record-for-record comparison now states D-173's exception: every principal's `credential_hmac` must differ, every other principal field must match exactly, and every principal must authenticate with its replacement secret. The parents add D-173, and the companions name D4 candidate 0.50 and evidence candidate 1.52. No other binding changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_59.md` | `44554f63abc6e43bb57a207acd7e981e864842f9d04dd08670b78fdd4a37a5ac` |

## Edits

### 0.59.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.58
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.59
````

### 0.59.2 kind

Was:

````text
and the historical parents (F-P057-03). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_58_Change_History.md`.
````

Now:

````text
and the historical parents (F-P057-03); revision 0.59 reconciles P-13's comparison with D-173's credential replacement (F-D449-01 of `UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_59_Change_History.md`.
````

### 0.59.3 date

Was:

````text
**Date:** 18 November 2026
````

Now:

````text
**Date:** 20 November 2026
````

### 0.59.4 parents

Was:

````text
owner decisions D-121 to D-137 and D-163 to D-172.
````

Now:

````text
owner decisions D-121 to D-137 and D-163 to D-173.
````

### 0.59.5 companions

Was:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` (the D4 specification this profile is bound with), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` (the executable evidence specification),
````

Now:

````text
**Companions:** `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50.md` (the D4 specification candidate this profile is bound with, replacing the accepted D4 0.48 once ratified), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52.md` (the executable evidence specification candidate, likewise for evidence 1.50),
````

### 0.59.6 P-13 oracle

Was:

````text
| The restored instance matches the cut record for record, and every payload decrypts. The unproven restore
````

Now:

````text
| The restored instance matches the cut record for record, except that every principal's `credential_hmac` differs, as D-173's credential replacement requires (D4 §14.7): every other field of every principal row matches exactly, and the owner and every service principal authenticate with their replacement secrets. Every payload decrypts. Revision 0.58's oracle had no such exception; the run of 19 and 20 November 2026 (`UPMS_Gate0_Probe_P13_Full_2026-11-20.md`), made before §14.7 was built, was judged under it. The unproven restore
````
