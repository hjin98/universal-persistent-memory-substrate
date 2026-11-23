# UPMS Slice 1a-core Increment 13b Repairs Review (Astra)

## 1. Reviewer and binding

**Reviewer:** Astra, OpenAI GPT-6 family, through the Codex harness.  
**Date:** 23 November 2026.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.

This is the **additional, same-family review**: Sol and I share the OpenAI family. It does not satisfy independent, outside-family review. I read both first-round reviews and the repair brief and report; this review is not blind.

**Subject:** `.dev/wt13b`, branch `upms-increment-13b`.  
**Candidate:** `c5a1010c4c09d4dfeb6dcfb8e9d7a06c0d01f24d`.  
**Parent:** `77f86d426f140d08425293c44abb4476eb5ae894`.

I inspected the eight-file repair delta, relevant surrounding implementation, contracts, fixtures and mutation definitions. I created, changed, renamed and deleted no files, ran no tests, and launched no agents. The eight changed files match the candidate commit.

**Decision: NO-PASS against the currently bound package.** The implementation repairs address my first-round findings, but SC-I13B-A01 remains an unresolved contradiction in the accepted evidence oracle.

## 2. Files and hashes checked

All **20 supplied hashes matched**. The repository instructions, D4, core, evidence specification and implementation workplan are byte-identical between the main checkout and subject worktree.

Abbreviations:

- `W/` = `workplans/active/`
- `S/` = `.dev/wt13b/src/upms/`
- `T/` = `.dev/wt13b/tests/`

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `W/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `W/UPMS_Review_Request_Slice_1a_Core_Increment_13b.md` | `b5594e9be4ed9c049a611c8d4478d72c8b57620266c73a4d11aa8328a3d41632` |
| `W/UPMS_Slice_1a_Core_Increment_13b_Claude_Review.md` | `237b94853616772751cec58b7d7086259faa898734d5d71bce8bb8b5b50ef601` |
| `W/UPMS_Slice_1a_Core_Increment_13b_Astra_Review.md` | `335cbfd02061141c4e2b3a122390cc8f50fec30f24ead388469c7f1a384edbde` |
| `.dev/runs/s13br1/brief.md` | `6579e13ee5eef7e9191a8ccb57c459fd362942854d7c0a48105961523b9115e2` |
| `.dev/runs/s13br1/report.md` | `0eed511c5c7157d173a2e6695e92960ae76f44e3960cd385c4d13ea160454931` |
| `S/README.md` | `960841b78f9334de4d9bb2a121b35e33cad4847b3b644d0bba862dd5fdc0db5a` |
| `S/coordination.py` | `ac544e1003ac934fdd46ee2cfd8533bfd5e9c6f2b8b7aa3c72bccd6ff31eea41` |
| `S/history.py` | `62cd7be00826899cd4750031c346ae8c0c91e8fc3a09b06bcc96feff17da6fb8` |
| `S/lifecycle.py` | `92fc89cd6cf19c1f34ed33301a66128ddf989758e2c0fb27281c5d034e9ac8c8` |
| `S/logged.py` | `0cd96e25f4ca6c5cecdea7ee481ccc2a61eeb42225134e963dffe6392032c63a` |
| `T/README.md` | `064104ea0976800ab715c5dc2f91f877ebb8fa5997e5580a023414cab670b692` |
| `T/review_mutants.py` | `1b0784da156215a73c946f24afbe438b68d20b1c5df1fc69f4ff70c179f4694f` |
| `T/test_lifecycle.py` | `710998da1c7ffd12925ae2b7f691f9648014e05a1b45e0a32efd53564d21647a` |
| `S/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |
| `S/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |
| `S/overview.py` | `c899d5a64d369b45967b64872b44c9573291e4c3ce8bcd89188ae42a137ab953` |
| `S/db/migrations/0014_lifecycle.sql` | `9c0d5c4088ef594d254e6ee8eb52beb1f0e919ce64e883be3b8312b53b298780` |

Additional authority and tension-search records checked:

| File | SHA-256 |
| --- | --- |
| `W/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `W/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `W/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `W/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `W/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md` | `af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf` |

## 3. SERIOUS CHALLENGE

### SC-I13B-A01 — Sustained; blocking evidence-contract reconciliation

**Owner:** D4 evidence specification, reconciled with D4 recovery semantics.

**Locations:** evidence 1.53 V-12, line 237, and C-12.5-4, line 1004; D4 0.51 §14.2; `S/README.md`, I-127; `T/test_lifecycle.py:432–456`.

The original counterexample remains:

1. The protected redaction stage and authenticated operation entry survive.
2. Interruption between replacement insertion and barrier insertion rolls back the canonical transaction.
3. Before replay, neither half is canonical.
4. Ordinary startup finds no outcome row and unchanged preconditions.
5. D4 §14.2 requires replay and decision: replacement and barrier become canonical together.

V-12 still requires **neither present after restart**. The revised fixture explicitly expects **two revisions and their connecting control after restart**.

The implementation follows the recovery contract. The defect is the contradictory evidence requirement. Calling it a wording defect identifies a small repair, but does not resolve its normative effect. I found no owner disposition replacing or narrowing the bound oracle.

**Bounded resolution:** have the evidence owner distinguish pre-replay rollback from completed recovery, retaining the genuine split-transaction negative case. Successful recovery should not be disabled to satisfy the old wording. This needs no broader implementation redesign.

The inherited registry-membership challenge **SC-I13A-A01**, retained in I-120, remains outside this repair delta; I did not re-review or close it.

## 4. Disposition of my first-round findings

| Finding | Disposition |
| --- | --- |
| **F-I13B-A01 — Unqualified decision history** | **Repaired in source; runtime confirmation outstanding.** `history.py:220–231` calls the shared `coordination.decision_projection`. Full rows attach qualifications and support at lines 140–144; excerpt comparisons attach both sides and support at lines 176–184. Page release accounting unions the selected rows’ dependencies at line 106. |
| **F-I13B-A02 — Silent unavailable payloads** | **Repaired in source; runtime confirmation outstanding.** `history.py:232–235` preserves `payload_unavailable`; lines 138–139 expose it per revision and lines 178–180 expose each affected comparison side. Redaction withholding remains distinguishable through lifecycle status without falsely reporting missing payload. |
| **F-I13B-A03 — Proxy mutants** | **Repaired at the mutation-definition level; intended kills outstanding.** The expiry mutant disables actual stage cleanup. The split mutant commits `_publish` through `committer.internal` before the interruption and separate barrier transaction. These now alter the claimed behavior. |
| **SC-I13B-A01** | **Sustained**, for the concrete trajectory in §3. Referral to the owner is not disposition. |

The new history tests discriminate the original defects:

- `test_A01_history_qualifies_both_sides_and_accounts_for_decision_support` checks full and excerpt output for reported decisions citing an interpretation or withdrawn basis, including release-ledger support.
- `test_A02_history_marks_unavailable_body_and_comparison_sides` removes actual payload objects and checks missing old and new sides.
- The existing history fixture additionally checks that deliberate redaction withholding has no `payload_unavailable` marker.

Removing the corresponding repairs would violate these assertions. This is static assessment of the fixtures, not an observed test result.

## 5. Other repairs, regression and new findings

**No new material implementation finding was established within this delta.**

### Barriers and quota

**F-13B-C01 is repaired in source.** Quota checks were removed from barrier replacement publication; ordinary capture, coordination creation and registry admission retain their quota checks. The registered lifecycle handlers are correction and redaction. Their replacement paths still require an authorized, current target and apply the control and fence in the canonical transaction.

I found no reachable non-barrier write newly using this exemption. Repeated authorized corrections consume storage, but they are themselves the barriers for which core §8.6 reserves capacity. This is not evidence that disk-reserve enforcement is qualified.

The quota fixture distinguishes ordinary capture refusal from successful redaction, event correction and coordination correction at quota. Removing `quota_exceeded` from `VOID_REASON` no longer misclassifies quota exhaustion as schema failure.

### Frame preservation

**F-13B-C02 is repaired in source.** `lifecycle.py:378–390` copies the original context-frame fields and opens and reseals its protected document under the replacement identity. The original frame’s session, unknown-session flag, time, time zone, scope, preceding-turn references and protected speaker/context fields are preserved. New commit metadata belongs to the new revision.

The fixture compares decrypted frames across an agent-authored note and CLI redaction, and checks preservation of declaration state with omission of declaration rows. The frame-synthesis mutant directly breaks that comparison.

No differing provenance within the copied frame was found. The declaration state is now explicitly documented as describing the original capture, rather than promising retained declaration rows.

### Regression boundaries

The shared decision formatter is an extraction of the former projection logic; its existing coordination caller retains the same inputs and dependency handling. History adds the same formatter at its body-bearing surfaces. Pagination selects the qualifications together with their owning row and records that row’s support.

The `logged.py` change is confined to the void-reason mapping. No migration changed. I found no new concrete regression in the inspected paths; concurrency, PostgreSQL execution and assembled regression remain unverified here.

## 6. Revised readings

| Reading | Disposition |
| --- | --- |
| **I-122** | Supported for staging, frame preservation and declaration-state interpretation. Checkpoint-redaction refusal and current-revision-only mutation are now explicit limits. They do not establish field-level checkpoint redaction or erasure of older revisions. |
| **I-123** | Supported with the stated dependency: every supported restriction must fence affected rights before acknowledgement. The inspection-route release cannot independently substitute for proactive eligibility checks. Future archive behavior remains an obligation. |
| **I-124** | The two history defects are addressed. The distinction between a committed restriction and completed acknowledgement is accurately disclosed. Restore coverage and detailed rendering presentation remain deferred. |
| **I-125** | Supported for full decision history and both excerpt comparison sides, including qualification dependencies in release accounting. This does not close deferred conflict or search projection. |
| **I-126** | Appropriate qualification limit. The reported 19-token stand-in margin is not pinned-tokenizer or real-client evidence. |
| **I-127** | Accurately records the disagreement, but **does not resolve SC-I13B-A01**. |
| **I-128** | Supported. The named checkpoint and rendering revalidations explain `capture_rejected → schema`; scope quota is no longer a barrier void reason. Disk-reserve qualification remains separate. |
| **I-129** | Accurate description of latest-eligible checkpoint fallback, with the product question routed to D4. It does not establish that the fallback is the current task state. |
| **I-130** | Appropriate qualification obligation; no latency conclusion follows from this review. |

Deletion/purge, older-revision erasure, retrieval-intent branches and real-Codex qualification remain outside the stated increment boundary. Under workplan §4.1, **no complete case closes here**.

## 7. Evidence and decision

A read-only AST extraction and in-memory anchor check found:

- **544 mutation definitions**;
- **34 `c13b_` definitions**;
- **zero invalid sequential replacement anchors**.

I did not import or execute the mutation harness, compile mutants, run tests or contact PostgreSQL. Anchor validity establishes applicability of textual mutations, not their semantic validity or kills.

The reported **193 tests, OK, five skipped**, **112 offline tests**, compilation checks and five offline mutant kills remain supplied results. I did not verify their raw execution logs.

**NO-PASS for increment 13b within its stated scope against the currently bound package.**

The remaining decisive counterexample is SC-I13B-A01: the same surviving-stage restart must produce both halves under D4 §14.2 and neither under V-12. This is an evidence-owner blocker, not a newly discovered production-code failure.

The source repairs otherwise address the reviewed blockers. Once the owner reconciles the observation points, the outstanding full-suite, Unix and mutation runs remain necessary. Every required mutant must fail through its intended semantic assertion on a passing control run; incidental setup or execution failures are insufficient.

This decision does not accept implementation, authorize integration or deployment, or close qualification cases.

## 8. Disclosures

**Material findings:** SC-I13B-A01 remains material and unresolved. No new material implementation defect or scientific empirical finding was established.

**Realized results and null envelope:** I produced structural hash/anchor-check results, reviewed supplied software-test summaries, and prepared this review evidence. I produced no application runtime or scientific result. The examined envelope comprises the pinned repair delta, relevant authority, adjacent owners, test assertions and mutation definitions. It excludes actual recovery execution, sender races, full regression, disk-reserve and latency qualification, physical crash durability, purge, old-backup behavior and real-client integration. Materiality was assessed against the bound provenance, disclosure, barrier and recovery contracts.

**Variants:** yes, statically. I compared the parent and repaired candidate and assessed the eight changed mutation definitions. I also checked all 544 definitions mechanically by applying their replacement strings in memory. These were not executed mutant trials. I selected no implementation survivor, performed no parameter/model search and used no held-out data. Earlier development and execution history remains limited to the supplied reports.

**Recorded-tension search:** I checked the D1 1.22 and D2 1.11 ratification bindings; searched local review material and semantic history using current/predecessor identities and relevant locators, including F-3b, F-31, F-49, availability, withdrawal and recovery; and inspected the closure ledger, D1 review and subsequent owner records.

The relevant recorded entries were:

- **R64-03:** ledger records closure against D1 F-3b/core §6.9 through the withdrawn-basis qualification.
- **TE-R09 / TE-R20:** ledger records closure with explicit reconstruction and availability limits.
- **F625-01:** ledger and D-135 record owner-decided D2 editorial debt; D-182 retains it.
- **F-D122-01:** D1 review and ratification record nonblocking editorial debt; D-182 retains it.
- **SC-P6-01:** ledger records authority-level owner disposition, with operational evidence still owed; D-182 schedules runtime evidence at Gate 1a-core.

These are the records’ statuses, not new closures by me. The ledger and D1 review state Astra as asserter; the ratification and decision records state owner decisions recorded by Claude. I did not authenticate the original owner conversations. D1 §15 and D2 §14 retain their empirical and qualification limits.

The native GitHub issue query failed with `error connecting to api.github.com`. Native issues, unmatched terminology and a complete historical tension audit remain coverage limits. No new D1/D2 contradiction was established in the examined material.

**Persistence:** this final message is the requested review record. No repository artifact was written; recording it in an authorized review home remains with the coordinator.

