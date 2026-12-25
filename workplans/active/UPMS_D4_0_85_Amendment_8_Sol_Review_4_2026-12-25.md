# Amendment 8 draft 5 · Sol review 4 · 25 December 2026

**NO-PASS overall. SERIOUS CHALLENGE to D4 and evidence.** SSDP 7.2.1 · Codex Sol (OpenAI, AI) reviewing Claude’s proposal. A sequence change can survive refusal. A restore can pass the search check by opening a scope it must close.

| Finding | Verdict | Reason |
| --- | --- | --- |
| F-A8-14 | NO-PASS | Staged source order fixed. The fallback can still be an unsupported archive. See 24. |
| F-A8-15 | NO-PASS | Registry coverage and durable cuts fixed. See 26. |
| F-A8-16 | PASS | Derivative, linked purge and release specified. |
| F-A8-17 | NO-PASS | Live deletion restored. See 28 for retry. |
| F-A8-18 | PASS | Unreadable registry exits in U6. |
| F-A8-19 | PASS | Source then target equality, physical READ and separate archive load. |
| F-A8-20 | NO-PASS | U2 still requires a decision on a blocked branch. |
| F-A8-21 | NO-PASS | Independent load comparison fixed. See 27 for proof and missing references. |
| F-A8-22 | PASS | Cut and scope separation fixed. |
| F-A8-23 | PASS | Admission, usable and unusable receipt, guard loss and committed cut distinguished. |

Brief 1, 2 and 3 each **NO-PASS**. Draft 1 **NO-PASS** (offline, Serving and table PASS, fallback and rollback NO-PASS), 2 **PASS**, 3 **PASS**, 4 **PASS**, 5 **PASS**, 6 **NO-PASS** (T16(a), V-54 and X10 NO-PASS, X23 PASS). D-218 permits proposing this narrow exception. Ratification remains with the owner.

## Blockers and replacement text

**F-A8-24 · §5.4 points 2–3.** An authentic newer archive with an unknown step wins selection even if the only usable archive is older. The encrypted source registry cannot be inferred from the outer signature (§14.5). The failure message can direct the owner to an impossible recovery.

> Offer restore only from a separately admitted archive. Require the selected archive’s authenticated source registry to be READ or MIGRATE, established at creation and bound to its signed identity and digest, or checked at inspection. Otherwise refuse.

**F-A8-25 · §5.4 points 2, 4 and U5.** A step can set the outbox sequence backwards. Detecting the difference and aborting does not undo PostgreSQL setval. U5 demands unchanged state even for this step. A subsequent write risks reusing a position. The four present steps need no such operation.

> Reject before execution any plan that can change a sequence outside rollback, even if declared harmless. In U5 require refusal before the sequence operation and compare sequence state after refusal.

**F-A8-26 · U2.** With another instance’s mark retained, startup is forbidden. The same branch unconditionally requires the pending decision. A product could decide it through the refusal. A later build also needs a start to decide it.

> On each admitted start require §14.2. Start the later build after its upgrade. On foreign-mark refusal require unchanged store and log and continued startup refusal. After refused abandonment retain the new mark until normal completion.

**F-A8-27 · U4 and V-54.** A frozen log copied to empty staging alone cannot prove latest position (§14.4 step 2 and Amendment 4). Without acknowledgement there is no serving branch. With acknowledgement even the survivor’s scope is contained (§14.6). Also an undecided entry with an outcome at the cut must use it. A loader that silently drops a post-cut reference can pass “what is missing is listed” with an empty list.

> In each fork retain its uninterrupted live log in place and supply truthful proof under §14.4 and Amendment 4. Separately withhold proof and require closure before acknowledgement and owner-only containment afterwards. Check V-54 search by authorized direct owner entry outside unresolved scopes. Decide from recorded outcomes first. Require restore_unresolved and both unresolved lists for the specified outcome-free operation. Include a committed post-cut redaction with missing replacement and require the exact missing list, original blocked and purged before serving, and replacement shown missing.

**F-A8-28 · V3–V4.** V3’s opening kill after append and its committed cut need separate histories. V4 can demand the full stored error after restore even when only the terminal receipt survives (§14.4 step 3). Requiring the same decision alone also lets the product lose the restored retry binding.

> In V3 kill after append before commit except in the separate committed cut. In V4 retry live and again after restore. Require the original stored answer live and wherever retained, otherwise the §14.4 receipt and missing-result listing after restore. Check both restore cases with no repeated effect.

**F-A8-29 · U5 and U6.** A product that always prefers the older valid archive and ignores an enabled replica can pass. The damaged input need never be the newest of two, and no replica cut is required. An in-place upgrade can then leave an old failover image eligible for promotion by older software.

> Require the displayed newest verified cut and identity with two valid copies, then refusal when only that copy fails verification. Independently require refusal before migration for enabled and resynchronizing replicas, a named synchronous standby and each excluded Gate B state.

## Scope and limits

Improvement: specify a total identity order for equal cuts. No additional conflict found in the reviewed portions of Amendments 1–6 or D3 0.3. One textual variant evaluated, Claude’s fifth revision of the single-transaction route. Prior reviews supplied challenges. All material tool findings are above. No agents. No realized results produced, run or reviewed. Empty null envelope, zero tests, mutants, measurements or owner records exercised. Static review only, without qualification of SQL admission or host durability.

Searched local semantic history and 16c reviews for F-S1-04, SC-16C7-01, F621-01 and D-208. Found the startup and worker disputes in D4. The older T148 equality objection has separate resource cases in 1.89. Found secondary accounts of D1 F-46.3, the D2 statistical disposition and §10.8 editorial issue. No applicable tension with accepted D1 1.22 or D2 1.18 surfaced. Private, remote and unexported branch deliberations were beyond reach.

### Inputs · SHA-256

Read in relevant part, chiefly core §9.6, D4 §§5.4, 14.2–14.7 and 18, the three rows, amendment boundaries, recovery scope and prior challenges. Also inspected the registry and step declarations in src/upms/db/migrate.py and migrations 2, 41, 43–45.

~~~text
b117e9d60a4593e69d970287348b8e6fac07485d4e694bff071122b0810bc74c  UPMS_D4_0_85_Amendment_8_Draft_5_2026-12-25.md
3c4a0e1fec614f25490fd327c48b0aeb89934c0e32ef5932183669a0a0788e57  UPMS_D4_0_85_Amendment_8_Sol_Review_2026-12-25.md
1744f2c95d0484d9f569279fb6b2f1470313fdf1df19057175bdf091793c76f5  UPMS_D4_0_85_Amendment_8_Sol_Review_2_2026-12-25.md
1126f01c60de358f3c609b495988d64ad8ecafc5c7cd09d9bcf440e6dc83e097  UPMS_D4_0_85_Amendment_8_Sol_Review_3_2026-12-25.md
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
~~~
