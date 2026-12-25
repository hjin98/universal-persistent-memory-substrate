# Amendment 8 draft 6 · Sol review 5 · 25 December 2026

**NO-PASS · SSDP 7.2.1 · Codex, outside textual review of Claude’s draft.** The owner’s D-218 permits the recovery tradeoff. The remaining risks concern identifying the fallback and detecting failures in recovery and exclusion.

| Brief | Verdict | Basis |
| --- | --- | --- |
| 1 · Earlier findings settled | NO-PASS | Archive provenance and the U4 fixture remain open. |
| 2 · Consistency and decidability | NO-PASS | F-A8-30–31. No further conflict found with Amendments 1–6 or the proposed D3 scope limit. |
| 3 · Evidence | NO-PASS | T16(a) NO-PASS, V-54 NO-PASS through U4, X10 PASS for the specified decision cuts. |

| Finding | Verdict | Reason |
| --- | --- | --- |
| F-A8-14 | NO-PASS | Source-first load and row changes fixed. F-A8-30. |
| F-A8-15 | NO-PASS | Branch coverage fixed except U4. |
| F-A8-16 | PASS | Held deletion, derivative, survivor and original deadline specified. |
| F-A8-17 | PASS | Live and restored retry results distinguished. |
| F-A8-18 | PASS | Unreadable registry refuses startup. |
| F-A8-19 | PASS | Source and target checks separated, physical recovery gated. |
| F-A8-20 | PASS | Mark cuts and admitted registry sets covered separately. |
| F-A8-21 | NO-PASS | Live witness fixed. F-A8-31. |
| F-A8-22 | PASS | Survivor and purge separated from undecided scopes. |
| F-A8-23 | PASS | Admission, receipt failure and guard loss distinguished. |
| F-A8-24 | NO-PASS | F-A8-30. |
| F-A8-25 | PASS | Sequence-moving plans excluded before execution. |
| F-A8-26 | PASS | Only admitted starts decide. |
| F-A8-27 | NO-PASS | F-A8-31. |
| F-A8-28 | PASS | Separate histories and receipt fallback with retry. |
| F-A8-29 | PASS | Newest of two, replica and Gate B refusals required. |

## Ratification blockers and minimum edits

**F-A8-30 · SERIOUS CHALLENGE to D4 §5.4 point 3 and U5.** An archive taken at 40 precedes 44. The upgrade to 44 preserves the canonical cut. A second archive can have the same cut and a different registry. §14.5 puts versions inside the encrypted manifest. The inventory cut and signed identity establish no mapping to the step set. The current registry has timestamps, but §14.5 gives no ordering guarantee across clock changes or a restored history. A clock set back before a later upgrade can even put 45 before the old archive by timestamp. Testing a prefix against the table alone admits the wrong source. U5 only asks for identity and cut on success, while point 3 requires time, cut and count.

> Use the exact applied steps and digests bound to that archive identity at its database snapshot. Refuse if that binding is absent or the restore column rejects it. Show identity, time, cut and post-cut count. In U5 give the newest signed archive a rejected source, then no binding, with an older usable archive present. Require refusal in both cases.

**F-A8-31 · U4 and V-54.** The post-decision fork restores over a later live instance. §14.4 step 1 first saves a local archive, which can keep the redaction replacement (Amendment 6, T04). Even if the replacement is lost, §14.2 step 4 also allocates a result identity absent from the earlier cut. A loader that omits its missing-result notice can pass the singleton oracle. The common pending entry can itself have no outcome before startup and a missing result after it. Requiring exactly one unresolved operation in both forks would also be unsafe.

> Keep the §14.4 live guard archive. In a separate loss case simulate loss of every replacement copy including the guard after its creation and before replay, leaving the original in the selected archive. Where a copy survives, require the replacement. In both forks compare both unresolved lists and all missing references and result notices by identity against the cut and log under §14.4 step 3. Block and purge the original before serving in both cases.

**F-A8-32 · U1–U2 and point 1.** A killed command can release its locks while its private server still runs. A fast shutdown before the first inspection passes every final-state check. A second command in the gap can take the instance lock and race the old server. Conversely an orphan holding the runtime locks indefinitely prevents recovery. U1 requires a live child at the kill but observes neither exclusion nor automatic shutdown directly.

> At a precommit and a postcommit kill, delay child shutdown. Until it stops require the runtime locks continuously held and a competing upgrade refused busy. Release the delay and require autonomous child exit and successful lock acquisition before U2.

**F-A8-33 · §5.4 point 5 and U2.** Keep the correct instance identity but replace one target digest in the mark while the registry is complete. A command comparing only version numbers clears the mark, losing the evidence of a different attempted transaction. The foreign-instance branch and ordinary registry rejection both miss this case.

> With the same instance and step numbers, vary one digest on the side being matched, old and new in turn. Require refusal, mark retained, no start and unchanged store and log.

## Improvements

Specify the order for equal-cut identities and the choice among targets holding the same identity. In U4 use an owner’s direct search outside closed scopes and check refusal of an otherwise authorized agent after acknowledgement (§14.6). In V4 use a surviving binding and refreshed credentials under §14.7. Spell out READ/MIGRATE/REJECT for the three columns to avoid confusing a restore load with ordinary startup.

## Basis and limits

One variant evaluated, Claude’s draft 6 of the one-transaction route descended from draft 5. Reviews 1–4 supplied prior challenges. Static reasoning only. All material findings, including local tool observations, appear above. No agents. No realized results produced, run or reviewed. Null envelope empty, zero executions, mutants, measurements, result sets or owner data. No judgment on implementation or qualification.

Searched local semantic history, 16c status, owner readings, W22 and review material for D-208, F-46.3, F-S1-04, SC-16C7-01 and F621-01. Closure Status line 167 reports SC-16C8C-01 on D1 1.22 F-46.3 settled by D-209. It calls the worker dispute open, W22 records D-214 text settlement with product work pending. F-S1-04 concerns D4 startup, addressed here. Evidence 1.89 separates T148 resource outcomes. No applicable challenge to accepted D1 1.22 or D2 1.18 surfaced in that search. No full upstream reread, private deliberations, remote issues or unexported history available to this check.

### Inputs by SHA-256

Relevant portions only. Active directory unless specified. Reviews in order, D4 §§5.4 and 14.1–14.7, evidence rows, core §9.6, amendment boundaries, recovery scope, registry and archive snapshot fields.

~~~text
af20fdb42785630ad200950fab89ff03e9d12f0a128d18ad64b8426f75aa6944  UPMS_D4_0_85_Amendment_8_Draft_6_2026-12-25.md
3c4a0e1fec614f25490fd327c48b0aeb89934c0e32ef5932183669a0a0788e57  UPMS_D4_0_85_Amendment_8_Sol_Review_2026-12-25.md
1744f2c95d0484d9f569279fb6b2f1470313fdf1df19057175bdf091793c76f5  UPMS_D4_0_85_Amendment_8_Sol_Review_2_2026-12-25.md
1126f01c60de358f3c609b495988d64ad8ecafc5c7cd09d9bcf440e6dc83e097  UPMS_D4_0_85_Amendment_8_Sol_Review_3_2026-12-25.md
a2d4c8e8c32a1855bd2dad9eecf2605f9fc87ef8c7e06f24b39af599f879a78a  UPMS_D4_0_85_Amendment_8_Sol_Review_4_2026-12-25.md
6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md
deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md
bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6  UPMS_Architecture_Manual_Review_Candidate_6_34.md
024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661  UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md
b3b70e2e71471b961bcb8f387893ecd251b97dd09c5db9f47d17fd9c22b61d1e  UPMS_Owner_Decision_Upgrade_Route_2026-12-24.md
ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820  UPMS_D4_0_85_Amendment_1_2026-12-23.md
2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c  UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md
62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826  UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md
790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485  UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md
89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af  UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md
530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f  UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md
7f47ca98871f4b3f040af242b2c922b4f8c74de1b9916be10edd4fe1b0d2cf3e  UPMS_Increment_16c_Closure_Status_940e88f_2026-12-24.md
e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b  UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md
dd67efd2c5eb14722ac0d1d823199725eca62c8df238bbff1910c9a5f0f213d8  UPMS_Increment_16c_Readings_For_The_Owner_Draft_1_2026-12-24.md
180372f308baeda6f93f7fa8807f6566d1e75066469e4ea8887b011b05c21ee0  src/upms/db/migrate.py
69669d73552a949c1b39dcbe89f1e9aadbef11100d055453355fe30515cdcb04  src/upms/archive.py
26803c75f0101e20fc4bd34f3e840638ce8ae7705edb16a1e536493ed32d6eab  history/SEMANTIC_EVOLUTION.md
~~~
