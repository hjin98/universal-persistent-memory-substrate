# UPMS Owner Ratification of Pilot Profile 0.58, 18 November 2026

18 November 2026 · ratified by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification record

**This is the product owner's ratification.** After Astra's PASS of profile 0.58 as a proposal for ratification, the author asked: "Ratify profile 0.58?". With the question, the author said that ratifying would bind 0.58 at exactly its current hash. It would not:
- accept the increment 5 code;
- pass Gate 0;
- count as running probe P-15.

The owner answered **"Ratify 0.58"** (18 November 2026).

## 1. Ratified text

Ratified at exactly this hash; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` | Accepted-current bound profile of the UPMS pilot instance (core 6.29 §§14, 16), the first profile ratified |

**Changes from 0.55:** the change maps quote every edit:
- `UPMS_Pilot_Profile_Binding_Candidate_0_56_Change_History.md`;
- `…_0_57_…`;
- `…_0_58_…` (`f505d09e527e1a84393ed1a1b563bdf0167d4067996ffa43e6b43200c62d3f57`).

The edits:
- record D-168 to D-172 (`UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md`, `db637a9ee2cc34838b2c8d1edef2da00577b44c9e9fa79e7d20382f250c78dac`);
- decide the exclusive folder for the cloud and the local target;
- state the pilot's backup claim limits;
- add probe P-15;
- correct the header.

**What ratification covers.**
- **The text as written.** The instance bindings of §3 bind the pilot instance, with their own qualifiers. A row that says what evidence it still needs, or what it leaves open, keeps that need open.
- **Family constraints (§2).** These stay owned by core 6.29 and its annexes; the profile only restates them.
- **Product choices (§4).** These stay D4 0.48's initial defaults.
- **Values left unset (§5).** These stay unset until the owner sets them after calibration (D-120, D-122).
- **The probe definitions of §6.** Their procedures and pass conditions are the ones Gate 0 evidence must meet for this profile, P-13 and P-15 included. Every evaluation and qualification record names profile 0.58.
- **The profile's Status line.** It still reads "PROPOSED". This record governs instead; frozen text is not edited in place.
- **The convention it supersedes.** Earlier records left every profile revision a proposal until Gate 0. Examples are profile 0.54 in `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` and D-165's "when a profile is accepted at Gate 0". From this record on, profile 0.58 is the accepted binding. Gate 0 is still the point at which its evidence is judged.

**What leads to a new revision.** These each need a new revision, reviewed and ratified like this one:
- a probe result that contradicts a binding, for example a P-15 Fail or a P-13 restore time above 4 h;
- a change of host, provider, folder or key store;
- an answer to §7's questions that changes a row.

## 2. Evidence the owner relied on

All reviews are by Astra (GPT-6 Astra through Codex, OpenAI family), outside the Claude author family. Everything reviewed was written by Claude.

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_Pilot_Profile_Binding_0_56_Astra_Review.md` | `08cd57afd2a5b1c909a57164c1023508a26b07234e5c587ab5ba45a24abb246e` | NO-PASS for profile 0.56 (F-P056-01 blocking) |
| `workplans/active/UPMS_Pilot_Profile_Binding_0_57_Astra_Review.md` | `abea9b2b0a21611bc73366abe5ceebe6e42e151e7fadafa415ef8777ee423370` | NO-PASS for profile 0.57 (F-P057-01, F-P057-02 blocking) |
| `workplans/active/UPMS_Review_Request_Pilot_Profile_0_58.md` | `2648cd4194fb9d675fa8793398140dc04c999435e124496a750e5dec5a82ff1e` | Request for the review of 0.58 |
| `workplans/active/UPMS_Pilot_Profile_Binding_0_58_Astra_Review.md` | `ce5254a3a4c7ce58c4bbcab78577639fd78bee04ba88566865fb85a7a0d5ca46` | **PASS for profile 0.58 as a proposal for ratification**: no SERIOUS CHALLENGE, no new findings, change map exact; nonblocking limit L-P058-01 |

Earlier profile revisions were reviewed together with the D4 and evidence specifications they were bound with. The last joint review is `UPMS_D4_0_48_Evidence_1_50_Astra_Review.md` (PASS with profile 0.54). Astra reviewed text, not realized results: P-15 has not run.

## 3. What this does not decide

- **Gate 0 is not passed.** It still needs:
  - P-8 (local key store);
  - P-13 (archive round trip through Google Drive), including the partial-name and server-side-move sequence that P-14 did not exercise;
  - the residuals of P-1, P-4, P-5 and P-9;
  - the operational closure of SC-P6-01.
- **P-15 has not run.** Deployment qualification may not rely on reading I-38 until it passes. Astra's L-P058-01 limits what a Pass shows: no replacement was observed in the two exchanges, for that rclone build, account and date. A Pass does not show that the refresh token stays usable afterwards, and the result and the deployment assessment must keep that wording.
- **Not accepted:**
  - the increment 5 implementation or any other code (Astra's PASS of increment 5 is a review result);
  - deployment.
- **Not answered by this ratification:**
  - §7's open questions, including whether "capacity" in core §14.2 may be read as the allocated capacity, which needs a D3 clarification if not;
  - the confirmation that §6 asks of the owner under D-130's erratum 1.
- **Owner actions still due** (§7):
  - keep the Google Drive folder and the local archive directory for UPMS only;
  - keep the rclone configuration private and outside the data directory;
  - store the recovery kit when archives are first enabled (D-167).
- **Unchanged:**
  - D1 1.22, D2 1.11, core 6.29 with its annexes, D4 0.48 with evidence 1.50 and bench plan 1.2, and the host-check files;
  - owner decisions D-1 to D-172.
