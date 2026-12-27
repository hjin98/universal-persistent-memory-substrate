# D4 0.85 · Amendment 27, draft 2 · Long index work

26 December 2026 · SSDP 7.2.1 · Codex (GPT-6.2 Sol) · **Candidate, not in force.** Claude reviews. The owner decides.

## Text

**Old, core §14.2, Amendment 15 Text 1:** “Sealing, verification and committing an intermediate staging record renew nothing.”

**New:** Sealing, verification and committing an intermediate staging record renew nothing. Under D4 §15 a rebuild or index-key rotation may publish the exact sealed parts without reopening their inputs if an earlier staging commit was admitted in time. Start a fresh attempt immediately before the first covered act or, for a sealed-only switch, at admission. Check that attempt at admission. Every covered act keeps its applicable input deadlines.

D4 cannot grant an exception to the core’s submission rule. D4 §15’s existing Effects sentence stands.

**Add under D4 §15, Removals and opened material, Effects:**

> For a rebuild or index-key rotation, apply the clock and removal rules at staging admission to the part and its inputs in every scope. Bind the exact sealed bodies to the existing segment row, with the part’s ranges, analysis generations, program, key version and recorded input identities. Include rendering sources and E2 referents. The exception requires that admitted row.
>
> In the publishing transaction check each staged part against current authority in every contributing scope. Require its bound bodies and authorized wraps, current job and catalog, applicable program, key and processor permission. Check durable removals and restrictions, including after cleanup has been credited. Compare the recorded inputs and dependencies to what may be published now. Withhold unproved parts. An unrelated epoch advance leaves the part usable. Discard invalid parts and reoffer eligible survivors. Order the check with changes through commit. On rotation check both exact tiers, then switch atomically. Reconcile an uncertain commit before retrying.
>
> Later notes and renderings follow §§9.3–9.5. A text replacement or retraction, or withdrawal of a rendering or its source, bars publication of affected entries. After a language tag changes, the old exact entries keep their generation and give no coverage, statistics or result for that span. The current generation goes to the delta under §12.3. Keep the existing rebuild coverage rule. Give waiting barriers priority and qualify the switch under I-5’s existing acknowledgement target.

**Evidence 1.89 §4.5, T180 U3, Amendment 15 Text 4.** Old oracle sentence: “A new submission for publication of the expired output is refused.” Replace it as below. Add U12 after U11 and append “Require evidence U12.” to core T180.

| Part | What is done | Required | Fault caught |
| --- | --- | --- | --- |
| U3 Renewal | While the inputs are live, separately verify, reseal and commit an intermediate staging record as renewal controls. Let the earlier input deadline pass before the new publication submission. Separately try verification or resealing after expiry wherever that act needs the expired material. Rebuild from reopened inputs, once with one input removed. Reopen a published record | Refuse reliance on expired opened material. Run U12 for the sealed exception. Refuse any newly checked verification or resealing that needs an expired input. Sealing, verification or an intermediate commit supplies no new lifetime. The rebuilt output is published, nothing of the removed input is, and the record opens | A new key, seal or staging commit renews old work |
| U12 Sealed parts | **1. Keep.** In X27 and ENC-1(d) let the staging attempt expire. Publish after an unrelated same-scope deletion and, separately, an E1 language-tag change. **2. Refuse.** In each tier delete a staged input before the switch. Retry its stale selection after purge credit. Separately remove an E2 referent in another scope before staging admission. **3. Time.** At the bound workload queue a deletion during the switch | **1.** Same eligible parts publish atomically without reopening. Old analysis gives no coverage. **2.** No withdrawn bytes or coverage enter. Inspect bodies and catalog. **3.** Apply I-5, timing queue wait and acknowledgement separately. Keep U2 for covered admissions | Restart of survivors, resurrection, hidden barrier delay |

## Review answers

| Finding | Answer | Reason |
| --- | --- | --- |
| F-A27-01 | Take with changes | Rewrite debt can be empty after credit or absent for a policy change. Durable restrictions decide. §12.3 permits inert older language entries. A21 forbids newly publishing withdrawn replacement or retraction inputs. |
| F-A27-02 | Measure under I-5 | The review’s switches took 3.3 and 5.4 s. Core §14.2 sets a 2 s acknowledgement target, including the wait under D-221. Keep body removal with retirement. A22 §12.4 requires every live surface satisfied for `purged_live`. |
| F-A27-03 | Take for staging | Check referents across scopes. The append defect belongs to V-6 repair. |
| F-A27-04 | Take | U12 has three cases. The binding protects exact bodies even when the test drops byte substitution. |
| F-A27-05 | Take | Requires an admitted staging commit for a rebuild or rotation. |
| F-A27-06 | Take with limits | The trace shows repeated E1 expiry. It establishes no usual note size or search success rate. |
| F-A27-07 | Take | Keep the submission sentence and leave purge outside the exception. |

**Code.** `index_jobs.py:181–191,733–776,950–971,1284–1468,1533–1542`: preserve unaffected parts. Protect staged bytes and validate their bindings with canonical dependencies (`deletion.py:609–634`, `e2.py:28–36`). Prepare checks outside the switch and prove they still hold inside. `committer.py:445–455,672–695`: check at admission. Rotation’s protected registry and hub work can still stall.

**Alternatives.** Dual generations need dual-key lookup, deduplication and retirement and give up the atomic switch. Longer attempts mostly change the deadline and watchdog and allow longer use of opened copies.

**Old-text check.** Each Old stands once at its named place after Amendments 16–23, 25 and 26. D-223’s activation checks still apply.

## Inputs · SHA-256

Bare names are in `workplans/active/`. Other checked inputs retain draft 1’s hashes.

```
6617647a52ac7cf589254d40267f3ee007ec563e91b8a360d5b11a731074a793  UPMS_D4_0_85_Amendment_27_Draft_1_2026-12-26.md
4333c50d00d7a465c71cdd286c86ae2aa33f8ee5dbf42276fd6c4b0edcb418d3  UPMS_D4_0_85_Amendment_27_Claude_Review_1_2026-12-26.md
bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6  UPMS_Architecture_Manual_Review_Candidate_6_34.md
6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md
deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md
18c138b1ceff7b1f8ecda99062a984e4c0028a41d1de2b89939cbdaa7a88e681  UPMS_D4_0_85_Amendment_10_Draft_3_2026-12-25.md
c599de283280650d6f3feeb46f03f23d74e4ffc14a256db1980e76bb5cf6d3b1  UPMS_Owner_Ratification_D4_0_85_Amendment_10_2026-12-25.md
044e9d82ac010bfc9e6be0b7f01a0d2bdba1950b1d45ff81d7dfc229121dc382  UPMS_D4_0_85_Amendment_15_Draft_11_2026-12-25.md
dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519  UPMS_D4_0_85_Amendment_18_Draft_4_2026-12-26.md
a2c67ba4259676636227a7d0b05f7dfe46bf001ba32b401932365c5b30a0fd12  UPMS_D4_0_85_Amendment_21_Draft_5_2026-12-25.md
37307b642dba00f51cf9335d111834d7627a2c3b5f8767fb46f5f35e2019456c  UPMS_D4_0_85_Amendment_22_Draft_14_2026-12-26.md
c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311  UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md
31bfbcb2a0f4812d690137bcee8431d497659fd1207b822f0f619082500d4605  src/upms/index_jobs.py
d99204c8cfa7089ee034d43d4f19b43db03262782d94d4c3de3718f37355c854  src/upms/committer.py
a496939580f3e2a9429aa6a631d71f922d7b1ed0ebd252084589175ff5450c0e  src/upms/deletion.py
a371e63c798448b0229b17657376d3082ce26f9ec41b0f6185a726fa3a8dd8cd  src/upms/e2.py
e1bdfeba5290bcc505106a9ca4a4637ff104614a19d05bfdc75abd28a016e444  src/upms/purge.py
b6ecaa162354f6d2ab9c76f80cba2a6a47f111631549cf98b67fe6a14d2723c8  scratch/two-large-files.txt
```

## For the owner

**A: Yes.** A big rebuild can take minutes. Opened text keeps its minute. The price is sealed staging and checking each part before the switch. **No** keeps today’s rule. A rebuild or rotation that needs expired staging still cannot switch.

**B: Defer.** A saved slow note can stay unindexed. Search has a two-second work budget. If it cannot check a note you can read, it reports the gap and cannot conclude “nothing found.”
