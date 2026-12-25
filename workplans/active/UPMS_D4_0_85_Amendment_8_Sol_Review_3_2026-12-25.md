# Amendment 8 draft 4 · Sol review 3 · 25 December 2026

**NO-PASS overall.** SSDP 7.2.1 · Codex Sol (OpenAI, AI) reviewing Claude's text. **SERIOUS CHALLENGE** to D4 and evidence. Applying target equality to both reads rejects every pending upgrade. A restore can correctly close a scope that the evidence requires to serve.

| Earlier finding | Verdict | Basis |
| --- | --- | --- |
| F-A8-09 | PASS | Inventory cut, signed identity, chain, store references and explicit warning cover the bounded fallback. |
| F-A8-10 | PASS | Both directions, old columns, unfiltered reads, sequences and rollback eligibility covered. New timing conflict below. |
| F-A8-11 | PASS | Child exit, later build and normal cleanup covered. |
| F-A8-12 | PASS | Admission, guarded void and unavailable receipt distinguished. |
| F-A8-13 | PASS | Same server, stop on loss and Amendment 4 fence retained. |
| F-A8-14 | NO-PASS | Source order fixed. F-A8-18, 19. |
| F-A8-15 | NO-PASS | F-A8-20, 21. |
| F-A8-16 | NO-PASS | Derivative and hold fixed. F-A8-22. |
| F-A8-17 | NO-PASS | Live deletion and retries fixed. F-A8-23. |

Brief questions 1–3 each **NO-PASS**. Draft point 1 **NO-PASS** (1–3, 5–6 and Serving PASS, 4 and table NO-PASS), 2 **PASS**, 3 **PASS**, 4 **PASS**, 5 **PASS**, 6 **NO-PASS** (T16(a), V-54 and X10 NO-PASS, X23 reference PASS). D-218 supports the narrow D3 exception subject to ratification. The recovery profile remains paused under the owner direction. The §18 codes and compatibility labels agree with the bound files.

## Findings and exact edits

F-A8-19 through F-A8-23 block ratification.

**F-A8-18 · §5.4 and T16(a), improvement.** A valid 40 registry contains no worker grant until step 45. A worker cannot read it to execute the prescribed version check. Treating denial as a transient connection fault can leave startup retrying indefinitely on the old side.

> If the registry cannot be read, refuse with `schema_unsupported` and exit before work or recovery. In T16(a) require this on an unmarked 40 worker start.

**F-A8-19 · §5.4.** Point 4 puts target equality on both reads. At 40 the registry necessarily lacks 45. The table also gives MIGRATE to a pre-40 physical standby although §14.4 promotes it directly and D-218 routes pre-40 through archive load. A valid step list alone cannot authorize serving a promoted old database.

> Require the admitted source registry before the first step and exactly the target registry after the last. Apply the table to the migration registry only. Other durable schema checks still apply. MIGRATE on restore authorizes only a logical archive load under §14.4. Require READ before publishing physical recovery. Offer restore only from a separately admitted source.

**F-A8-20 · T16(a).** Kill before mark publication and 40 refuses this build. Kill after durable removal and startup can already decide the entry. Abandoning a marked source still leaves 40. An unconditional service expectation fails these cuts. A mark surviving only in cache passes process death. A 40-only upgrader can use the restore arm of “upgraded or restored” for every other branch.

> Fork each continuation independently. Include a durable host restart at mark publication and removal. Inspect recovered state before application startup. Require mark coverage from the first migration write through durable commit. With a mark refuse service. Without one apply the Start column and §14.2 on admission. After abandonment use the compatible old build. Exercise each action on every admitted registry with valid data. Reject a single omission only where the resulting set requires rejection for that action.

**F-A8-21 · T16(a) restore.** Starting first can append a decision to the very log needed for the earlier cut. Credential replacement changes rows during load (§14.7). The same faulty transformation in both loaders can silently lose an unlogged history row. A restore that reconstructs a decision from the later live store can pass both runs.

> Fork before startup and after decision. Restore each into fresh staging with its own frozen surviving log. Independently derive expected rows from source and specified transformations before credential replacement and replay. Check replacement separately. Require §14.4 effects, missing references and containment from each fork's evidence, including a post-cut operation without outcome or decision.

**F-A8-22 · V-54.** A survivor in the undecided scope must be withheld by §14.4 step 3 when the archive lacks its outcome. A survivor added after the cut can be missing altogether. The same ambiguity can prevent purge progress.

> Put both barred records, the indexed derivative, the held purge and a searchable survivor in the fixture at the archive cut. Keep the survivor and purge outside unresolved scopes. Release the hold on an eligible branch and check completion and lateness against the original deadline.

**F-A8-23 · X10.** Step 4 needs a separate receipt transaction. A registry mismatch can leave this possible or prevent it. X10 unconditionally demands a void. A product can append on an admission mismatch or write through a lost guard without facing either cut.

> For the live schema void keep the guard and receipt path usable through decision. Also mismatch at admission and require no append. Separately make receipt storage impossible and separately lose the guard after append before commit. Require neither effect nor decision before exit in both, then §14.2 on compatible restart. For the committed cut kill after canonical commit before decision. Create the contained case by §14.4 before the refused start.

## Improvements and limits

Break ties by archive identity at equal inventory cuts and label the count as distinct surviving commit positions after the cut. A rehearsal is optional. No further conflict found with Amendments 1–6 or D3 0.3 in scope.

One variant evaluated, Claude's fourth textual revision of the single-transaction proposal. Both prior reports supplied objections. Read the inputs below in relevant part, especially core §9.6, D4 §§3, 5, 14.1–14.7 and 18, evidence rows, amendment scope and worker leases, and D3 scope. Inspected registry and SQL declarations in `src/upms/db/migrate.py` and steps 41, 43–45. All material tool findings appear above. No agents. No realized results produced, run or reviewed. Null envelope empty, with no tests, mutants, owner data or runtime measurements. The brief barred installed skill access.

Searched semantic history and local 16c closure reviews for F-S1-04, SC-16C7-01, F621-01 and D1 1.22/D2 1.18 tensions. Found the startup dispute and worker fence issue in D4, and secondary accounts of the T148 equality objection, F-46.3 reading and D-208 statistical and editorial dispositions. No applicable recorded D1/D2 conflict found. Branch-only deliberations, remote issues and private records were outside reach.

### Inputs by SHA-256

~~~text
63abcd50dbf08988149a9af03cd82d26e283006915f6e094dac2b2cfc2452f03  UPMS_D4_0_85_Amendment_8_Draft_4_2026-12-25.md
3c4a0e1fec614f25490fd327c48b0aeb89934c0e32ef5932183669a0a0788e57  UPMS_D4_0_85_Amendment_8_Sol_Review_2026-12-25.md
1744f2c95d0484d9f569279fb6b2f1470313fdf1df19057175bdf091793c76f5  UPMS_D4_0_85_Amendment_8_Sol_Review_2_2026-12-25.md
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
