# UPMS Gate 0: Questions for the Owner, 6 November 2026

6 November 2026 · prepared by Claude (AI, Opus 5.5) at the end of an autonomous revise-and-review cycle · **not a decision record**: nothing here is decided

The owner asked the author to work autonomously and leave the questions that need the owner to the end. These are the questions the Gate 0 specification work could not settle, collected from the author's texts and the Codex reviews of the Gate 0 package (`UPMS_Gate0_Specification_0_1_Independent_Review.md` to the latest). Each says what it unblocks and what the author recommends. The author's recommendation is not a decision.

## 1. Product scope

| # | Question | Unblocks | Author's recommendation |
| --- | --- | --- | --- |
| 1 | Accept the proposed **D-123** (`UPMS_Proposed_Decisions_Gate0_Package_2026-11-06.md`): the restore coverage line, decision status for `reported` and `recorded` decisions with their labels, and the "cites a withdrawn record" label, for Slice 1a-core and later? | The D4 specification's PASS is conditional only on this; the cases marked [D-123] can run | Accept as proposed |
| 2 | Gate 0 also requires the **proposal v0.1** to be accepted and decisions **D-1 to D-100 confirmed or changed** (core §16). Should the author prepare a consolidated confirmation record for you to review? | Two Gate 0 items no specification can close | Yes |

## 2. The pilot instance (profile)

| # | Question | Unblocks | Author's recommendation |
| --- | --- | --- | --- |
| 3 | **Secondary node:** which second machine, on another site, will host the synchronous database standby, the payload mirror, the recovery-log copy (as a separate service) and the KMS state? Do the log copy and the data replica share a failure domain? | Single-node durability (core §14.2), the recovery-log promise (D-65, D-84) | A second machine you control; put the log copy on a third location if practical |
| 4 | **KMS:** local OpenBao/Vault with its storage replicated to the secondary, a cloud KMS, or none for now (which keeps per-unit erasure unclaimable)? Where are the credentials that recover the log key kept? | Encryption and recovery of payloads | Local OpenBao with replicated storage |
| 5 | **Host:** is the disk encrypted at rest? How much capacity do you allocate to UPMS (proposed 64 GiB, as a quota or dedicated volume)? | Disk admission; protection of searchable plaintext | Encrypt the disk; allocate 64 GiB |
| 6 | **Lifecycle workload** for purge sizing: accept the proposed pilot values (1% deletions per month with 1,000-per-hour bursts, 0.5% corrections, maintenance concurrency 2/1/1)? | Purge feasibility (P-9) and T168 | Accept the proposals |
| 7 | **Capture path:** MCP only, or MCP plus a session-log adapter that captures every Codex turn? And the agent-session grant: keep deletion and correction of others' records to direct entry? | Capture coverage and the declaration-share measurement | Decide after probe P-5; keep the default grant |

## 3. Feasibility work

| # | Question | Unblocks | Author's recommendation |
| --- | --- | --- | --- |
| 8 | Authorize installing PostgreSQL 16 and downloading the pinned Python runtime, libraries and local models for probes **P-1 to P-10**, and connecting to the secondary node and KMS? | All Gate 0 feasibility evidence (core §16, §18.1); none has run | Yes, once questions 3 to 5 are answered |
| 9 | If probe P-6 shows that Codex cannot report the remaining input or reserve one allocation per model input, **every agent-facing read** is unavailable with Codex under the current rules. Accept that, or ask D2 and D3 for a different context rule under the memory-service profile? | Whether the pilot can read memory through Codex at all | Wait for P-6; if it fails, ask D3 |

## 4. After calibration

| # | Question | Unblocks | Author's recommendation |
| --- | --- | --- | --- |
| 10 | Which class, language and workload-family claims must the pilot qualify, at which limits (D2 §§7.3, 10.3, 10.6), with which generation and human-adjudication resources? | Qualification (D-122) | Decide after calibration, as D-122 says |

## 5. Not owner questions

No author-repairable finding remains open. After sixteen Codex rounds (`UPMS_Gate0_Specification_1_6_Independent_Review.md`), the D4 specification 0.9 and the evidence specification 1.6 both have a technical PASS conditional only on question 1 (D-123); the profile 0.7 is NO-PASS until questions 3 to 8 are answered and the probes have run. Gate 0 is not passed, and no case or probe has run.
