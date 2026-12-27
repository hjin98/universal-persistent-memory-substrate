# Amendment 28 draft 1 · Sol review · 26 December 2026

SSDP 7.2.1 · GPT-6.2 Sol · SHA-256 `51ea65aa3f6cafd401ef23a176042c891882332a3da7baac62eb2a7d9b7c9f7a`. Input hashes match.

**NO-PASS.** Points **1, 2, 4, 6 PASS** and can be decided now. **3, 5, 7, 8, 9 NO-PASS.** 8 depends on 3.

**1, 2, 4, 6.** Old wording matches A26 E, A18 W-93(c), and A14 W-67. A8 lacks the row. Permission narrowing creates no fence. W-93 drops an unavailable reader-export test. Sealed archive/restore coverage and the export prohibition stand. F153 admits exactly the added prefixes, which U3 covers. W-67 bounds no acknowledgment to accounting failure. Code unchanged.

**F-A28-01 · must · 3(a,c,e), §13.1.** A16 says “Any other response without memory content (an envelope-only response, a write acknowledgement)”. A9 keeps specified diagnostics reachable at the post-restore gate. F-B65-09 stands for writes and protected output. Inventory rescan writes findings. Kit generation can persist a signing key and returns recovery material. Outside-copy questions disclose deletion/copy state. Closed restore attestation also persists a decision. Replace exceptions 1–2 with: “Exempt authorized, content-free diagnostics only: ping, status, hostcheck, explain-capture, backup status, inventory without rescan and rebuild status. Other views retain applicable release checks. For a reauthenticated restore control that leaves the instance closed, report its state and any recorded acknowledgment or attestation only as established by the durable restore record.” Add to §14.4: “The closed-restore reply follows §13.1’s exception.” F153 lacks write accounting that P65B supplies; both need reconciliation with the narrower list.

**F-A28-02 · must · 3(d,f), §§13.1, 18; CM-8.** I-78 governs MCP. Retaining the early owner diagnostic is preferable to hiding it, but requires an explicit policy choice. Replace exceptions 3–4 with: “After authentication and applicable authorization, the direct owner’s early log-conflict gate may return `recovery_log_unavailable{reason: log_conflict}` alone besides the protocol identifier. Preserve §18 restore rules. For a direct capture blocked before commit, give its applicable refusal without accounting or a saved acknowledgment. Apply ordinary delivery rules after commit or when the outcome is uncertain.” In CM-8, compare exact wire fields and durable records for the early owner gate, admitted backup configuration, agent calls, and captured turns. Prove each injected fault fired. F153 sends a raw conflict to captured turns at the early gate. P65B routing needs revision. Retain F-B66-07’s fixture repair and admitted-config `release_unavailable`. Strict accounting leaves backup status available.

**F-A28-03 · must · 5, §18/W-39.** Old fragment exact. `Replica.lacking` can name the standby before mirror or final proof. Replace parenthesis with “(standby readiness or, with log, standby and keys proved, final secondary proof is still required)”. W-39: “Check exact owner reasons and precedence, omit reason for stale or different observations, and require bare `release_unavailable` for an agent when its entry cannot commit.” Code unchanged.

**F-A28-04 · must · 7, §18.** Old exact. A14/A21 already establish enforcement. Clearance alone cannot deliver confirmation. Replace new text with “The restriction is in force. Confirmation awaits proof of applicable sender and holder clearance. An authorized same-request retry applies the remaining decision and delivery checks in §14.2.” Code unchanged.

**F-A28-05 · must · 8, W-67.** Old exact. A mirror publication failure can follow commit. Replace addition with “Run both cuts on owner direct capture and captured turns. Prove the commit state independently. For a precommit direct refusal require `replica_unavailable`. For a governed reply require recorded `replica_unavailable` or bare `release_unavailable` when accounting fails. No saved acknowledgment or pending pair.” Code depends on point 3.

**F-A28-06 · must · 9, core §4.3, D4 §6.2.** Exact anchors. SERIOUS CHALLENGE to D3. Continuity attestation has an internal binding and stored result. Replace D4 addition with “The listed controls take no client-chosen request ID. Preserve internal bindings and operation-specific recovery. A lost reply or `release_unavailable` leaves the caller uncertain. Inspect state before repeating. A repeat can create another effect.” Core §4.3: “Every mutation other than the explicitly enumerated owner controls in D4 §6.2 has a principal- and tenant-scoped request identity,” retaining the rest. Prefix §6.2 Result records and N-11 with “For calls subject to the request-binding rule”. W-11: “Cut before effect and after effect before delivery. Verify durable state and the specified repeat outcome separately.” “Code: nothing” is unproved pending classification of rescan and kit creation.

**F-A28-07 · must · Owner summary.** Keep 2 and 7.

- **1.** “This changes owner reply rules and evidence.”
- **3.** “Some diagnostics remain available when writes stop.”
- **4.** “Specified early refusals give a reason. A refused reply can hide a saved write.”
- **5.** “Governed agent replies need a record. Failed accounting gives only its code and identifier.”
- **6.** “The restriction holds while confirmation awaits clearance and other checks.”
- **8.** “Approval, scope-key rotation, backup run and reconcile, restore acknowledgment, continuity attestation, payload repair and live preparation lack client request IDs. Inspect state before repeating.”
- **9.** “Choose narrowly scoped diagnostics or stricter accounting with less detail during failures.”
- **10.** “Decide 1, 2, 4 and 6 now. Revise 3, 5, 7–9.”

**F-A28-08 · limit · Review envelope.** Material findings above. Static review only, including prior summaries. Null envelope: zero tests, measurements, mutants or delegates. Compared two source snapshots, merged F153 and unmerged P65B from F147. Searched supplied reports for D1 waiting spans, hidden coverage and marker/wording tensions and D2 paired-study, repeated-offer and §10.8 tensions. Found D-209/D-214 dispositions, open F-W26-01 and F-D122-01, D-208’s disposition of SC-D205-R3-01, and open F-D207-R3-01/F-A20-23. No new conflict. Primary D1/D2 texts, underlying trials and private records outside supplied evidence.
