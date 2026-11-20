# UPMS Owner Ratification of D4 0.51 with Evidence 1.53, and of Pilot Profile 0.60, 20 November 2026

20 November 2026 · ratified by the product owner (Sam) · recorded by Claude (AI, Opus 5.5) · ratification record

**This is the product owner's ratification.** After Astra's PASS of the package as fit for ratification, the author asked: "Ratify D4 0.51, evidence 1.53 and profile 0.60?" The author had stated that ratifying would not:
- implement credential replacement;
- close SC-R6A-01;
- decide whether the library-level P-13 run counts for Gate 0;
- pass Gate 0.

The owner answered **"Ratify all three"** (20 November 2026).

## 1. Ratified texts

Each is ratified at exactly this hash; any other revision needs its own review and ratification.

| File | SHA-256 | Authority |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted bounded D4 specification for Slice 1a-core, replacing D4 0.48 (`5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e`) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted executable evidence specification, replacing evidence 1.50 (`311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa`); its §6.10 remains the unchanged retrieval bench plan 1.2 (`UPMS_Retrieval_Bench_Plan_Candidate_1_2.md`, `03243da5df291d751bda48486a461edb7babf64ecbb62e7e7f8920fd2a429ab0`) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted-current bound profile of the pilot instance, replacing profile 0.58 (`b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf`) |

**Changes.** The change maps quote every edit, and Astra replayed each byte for byte.

| Change map | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49_Change_History.md` | `95ffe56175982f7be1ad2d7b97f3d4453d1eac1aab239823ab7455a48c704ba6` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50_Change_History.md` | `2ea29a24d46cd096a6a35d0d59c6bbb0e770791da21fd13f583e7ddffc1014a9` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51_Change_History.md` | `3e0ec716c81016d17bed9a78f94483206b89780aff189e8d478afa1ce71dade8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51_Change_History.md` | `50d136706e03b60db8b521287f786b16b8df424d2dc5ad457d78c92bc1a9c66b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52_Change_History.md` | `b76c76b37ce5219416d23d5c35a219df37638c5435fb85111a7ff81555b70252` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53_Change_History.md` | `541e38971d10d110778af4c5955f203c29c2f7fee47695fa596c713b341f146f` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_59_Change_History.md` | `bb8d929ac68c87a267240f85d4aa59d5b6535e273440c2ba8098121c710c4747` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60_Change_History.md` | `07b3d66b8387ef5f2bd1a98a1863ccd64f89540f8e8ab7746bea490934b6b1d1` |

The changes realize owner decision D-173 (`UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md`, `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5`):
- **D4 §14.7** (new): every archive restore replaces the credentials of the owner and of the seven service principals under a new server key, authorized by the recovery kit. The server key is never archived. A test restore keeps its credentials inside its scratch instance.
- **D4 §§4.2, 5.2, 14.1, 14.4, 14.5, 15 and R-26** follow §14.7.
- **The D4 header** names D1 1.22, as the D4 0.48 ratification asked.
- **Evidence:** case BK-11 and clauses C-4.2-5, C-14.7-1 to 9 and C-15-16 (partial, stated).
- **Profile:** P-13's comparison states D-173's credential-hash exception, and §6's run summary is current.

**What ratification covers.**
- **The texts as written,** with their own qualifiers. Initial defaults stay initial defaults, and values left unset stay unset.
- **The probe definitions of profile 0.60 §6,** P-13's revised oracle included, are the ones Gate 0 evidence must meet. Every later evaluation and qualification record names profile 0.60.
- **The Status lines** still read "PROPOSED". This record governs instead; frozen text is not edited in place.
- **Implementation** of Slice 1a-core follows D4 0.51, including §14.7.

## 2. Evidence the owner relied on

All reviews are by Astra (GPT-6 Astra through Codex, OpenAI family), outside the Claude author family. Everything reviewed was written by Claude.

| File | SHA-256 | Result |
| --- | --- | --- |
| `workplans/active/UPMS_D4_0_49_Evidence_1_51_Astra_Review.md` | `20e723b01d8ffc45f943c1de7a3a5df0e0b641812c2ebf79af660600215e8259` | NO-PASS: SERIOUS CHALLENGE SC-D449-01 (a test restore would publish scratch credentials over the live files); F-D449-01 to 04 blocking; F-D449-05 low |
| `workplans/active/UPMS_D4_0_50_Evidence_1_52_Astra_Review.md` | `cd7d76a54c63a63bf73b373aac3bad324140cfa505cb3a834d97b6a23fba72d6` | NO-PASS: SC-D449-01 closed at the specification level; no defect in D4 0.50's rules; BK-11 blockers F-D450-01 to 04; F-D450-05 low |
| `workplans/active/UPMS_Review_Request_D4_0_51_Evidence_1_53_Profile_0_60.md` | `9bbdce512e1f64e2aaa3540917a5971303d8f439402ccabcbcf312cc580db986` | Request for the review of the ratified package |
| `workplans/active/UPMS_D4_0_51_Evidence_1_53_Astra_Review.md` | `b9b6491e94b4015998013ac289308219326ecb959429efc79263f6cdecd91aaa` | **PASS for D4 0.51 with evidence 1.53 and profile 0.60 as a documentary package fit for the owner's ratification**; nonblocking F-D451-01 |

Astra reviewed text, not realized results. No BK-11 case has been implemented or run.

## 3. What this does not decide

- **SC-R6A-01 stays open** until §14.7 is implemented and its evidence (BK-11) runs, as D-173 states. Until then the restore library keeps its trusted-caller limitation.
- **The P-13 run of 19–20 November 2026** (`UPMS_Gate0_Probe_P13_Full_2026-11-20.md`) was judged under profile 0.58's oracle. It predates §14.7 and is no evidence for it or for profile 0.60's P-13 oracle. Whether it counts for Gate 0 is still the owner's decision.
- **Gate 0 is not passed.** It still needs:
  - P-8;
  - P-13 under profile 0.60, or the owner's decision on the earlier run;
  - the residuals of P-1, P-4, P-5 and P-9;
  - the operational closure of SC-P6-01.
- **Not accepted:** any implementation (the increment 5 and 6 PASSes are review results), and deployment.
- **Carried to the next revisions:**
  - F-D451-01: profile §3.5 still calls P-15 "not yet probed"; §6 records its pass, which holds only for that rclone build, account and date;
  - C-15-16's partial coverage of credential-preserving replica and KMS-state corruption recovery;
  - the earlier documentary debts F-D122-01, F625-01 and F629-01.
- **Unchanged:**
  - D1 1.22, D2 1.11, core 6.29 with its annexes, bench plan 1.2 and the host-check files;
  - owner decisions D-1 to D-173.
