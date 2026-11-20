# UPMS Pilot Profile Binding, Change Map (Candidate 0.59 → 0.60)

20 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 0.60 follows Astra's review of the 0.59 package (`UPMS_D4_0_50_Evidence_1_52_Astra_Review.md`, NO-PASS). **F-D450-05:** §6's summary no longer lists P-13 as not run; it names the library-level run of 19 and 20 November under revision 0.58's oracle with its limits and the owner's open decision, and it records P-15's pass of 19 November. The companions name D4 candidate 0.51 and evidence candidate 1.53. No binding changes. Each replaced passage is quoted verbatim; applied in order to the predecessor, the edits give the successor byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Pilot_Profile_Binding_Candidate_0_59.md` | `44554f63abc6e43bb57a207acd7e981e864842f9d04dd08670b78fdd4a37a5ac` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |

## Edits

### 0.60.1 title

Was:

````text
# UPMS Pilot Profile Binding, Candidate 0.59
````

Now:

````text
# UPMS Pilot Profile Binding, Candidate 0.60
````

### 0.60.2 kind

Was:

````text
revision 0.59 reconciles P-13's comparison with D-173's credential replacement (F-D449-01 of `UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_59_Change_History.md`.
````

Now:

````text
revision 0.59 reconciles P-13's comparison with D-173's credential replacement (F-D449-01 of `UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`); revision 0.60 brings §6's run summary up to date (F-D450-05 of `UPMS_D4_0_50_Evidence_1_52_Astra_Review.md`). Change maps: `UPMS_Pilot_Profile_Binding_Candidate_0_2_Change_History.md` to `UPMS_Pilot_Profile_Binding_Candidate_0_60_Change_History.md`.
````

### 0.60.3 companions

Was:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50.md` (the D4 specification candidate this profile is bound with, replacing the accepted D4 0.48 once ratified), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52.md`
````

Now:

````text
`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` (the D4 specification candidate this profile is bound with, replacing the accepted D4 0.48 once ratified), `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md`
````

### 0.60.4 §6 summary

Was:

````text
P-8, which can now run on the local key store (§3.6); and P-13, which needs the archive writer to run against the bound cloud target. **P-14 ran on 15 November 2026** on Google Drive and met its pass conditions (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`). **P-15** (D-172) is not run; it must pass before deployment qualification relies on reading I-38.
````

Now:

````text
and P-8, which can now run on the local key store (§3.6). **P-13 ran once, at library level, on 19 and 20 November 2026** through Google Drive, under revision 0.58's oracle (`UPMS_Gate0_Probe_P13_Full_2026-11-20.md`): the probe passed the owner's identity and confirmations itself, standing in for authenticated recovery, which SC-R6A-01 leaves unestablished; the run predates D4 §14.7, is no evidence for it or for this revision's P-13 oracle, and whether it counts for Gate 0 is the owner's decision. **P-14 ran on 15 November 2026** on Google Drive and met its pass conditions (`UPMS_Gate0_Probe_P14_Provider_2026-11-15.md`). **P-15** (D-172) ran on 19 November 2026 and passed, for that rclone build, account and date (`UPMS_Gate0_Probe_P15_Refresh_Token_2026-11-19.md`).
````
