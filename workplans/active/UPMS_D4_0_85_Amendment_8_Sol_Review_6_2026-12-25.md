# Amendment 8 draft 7 · Sol review 6 · 25 December 2026

**NO-PASS overall · SSDP 7.2.1 · Codex outside review of Claude’s text.** The one-transaction route fits D-218. The blockers concern evidence.

| Brief | Verdict | Basis |
| --- | --- | --- |
| 1 · Earlier findings | NO-PASS | F-A8-31 partly repaired. |
| 2 · Product rules | PASS | No new material contradiction or undecidable case found in §5.4 against §§14.2–14.5, Amendments 1–6 or the express D3 0.3 exception. |
| 3 · Evidence | NO-PASS | T16(a) NO-PASS, V-54 NO-PASS through U4, X10 PASS for its stated cuts. |

Each verdict applies to every F-A8 number in its inclusive range.

| Finding | Verdict | Basis |
| --- | --- | --- |
| 01–07 | PASS | Loss warning, atomic checks, restart, admission, compatibility, decisions and Gate B boundary. |
| 08 | NO-PASS | Inherits the U4 defect. |
| 09–14 | PASS | Fallback bound to decrypted source, comparison, child exit, serving fence and source-first load. |
| 15 | NO-PASS | U4 still lacks a consistent comparison. |
| 16–20 | PASS | Purge deadline, retry, unreadable registry, physical recovery and interruption cuts retained. |
| 21 | NO-PASS | Live witness repaired. See F-A8-34. |
| 22–26 | PASS | Separate scopes, guard loss, archive admission, sequence refusal and admitted starts. |
| 27 | NO-PASS | Outcome priority repaired. See F-A8-34. |
| 28–29 | PASS | Separate histories, retry receipts, newest archive and replica refusals. |
| 30 | PASS | Point 3 opens the selected archive and checks its applied steps and digests. U5 rejects the incompatible newest source. |
| 31 | NO-PASS | Guard and loss forks supplied. Their expected lists still omit a determining input. |
| 32 | PASS | U1a observes exclusion during delayed shutdown and reacquisition on both sides. |
| 33 | PASS | Point 5 and U2 check matching-side digest substitutions with identity and numbers fixed. |

## Ratification blockers · D4 evidence

**F-A8-34 · SERIOUS CHALLENGE · U4 and V-54.** Fix the pre-redaction cut and live log. Destroy the only replacement copy in the guard after writing it. The two inputs named for the independent comparison are identical, yet Amendment 6 T04 and U4 require different missing-reference lists. A result surviving only in the guard poses the same problem. Selecting the newly written guard as “last” would also skip the original at risk. Replace “restore the last archive” and the sentence beginning “Both lists” respectively.

> Restore the archive selected at point 3, keeping it as source through the guard write.
>
> Independently derive and compare by identity both unresolved lists, missing references and missing-result notices under §14.4 step 3 from the cut, log and copies surviving in that branch.

**F-A8-35 · U6.** At 40 the worker cannot read the registry. A worker that exits on read error and accepts every readable version passes. Its session-loss case starts on supported code. It can take work on an incompatible store. U5 checks the command and V3 checks the daemon. Replace U6’s first sentence.

> Without a mark start each of `upmsd` and a worker separately on readable 40, on an otherwise current registry with an unknown step, and with an unreadable registry. Each must refuse with `schema_unsupported` and exit before recovery or work.

**F-A8-36 · U5.** A command can open the right archive, show identity and cut and commit immediately. Every refusal fixture can still refuse. The owner loses the chance to defer an irreversible change after seeing how much work lies beyond the cut. Replace U5’s last sentence.

> With both archives whole and post-cut work present, require the selected identity, time, cut, exact count and warning before confirmation. Decline and separately interrupt at the prompt. Require no migration or mark and unchanged store and log. Confirm in a fresh run and require success.

## Improvements

Give U4’s always-undecided operation its own identity and scope apart from the startup entry and redaction. Check an otherwise authorized agent’s refusal alongside the owner’s direct search under containment. Use a surviving binding and refreshed credentials in V4 (§14.7).

## Basis and limits

One variant evaluated, Claude’s draft 7 of the one-transaction route descended from draft 6. Earlier reviews supplied challenges. All material findings including local tool observations appear above. No agents. No realized results produced, run or reviewed. Null envelope empty, zero executions, mutants, measurements, result sets or owner data. Textual counterexamples only. No implementation or qualification verdict.

Searched 16c closure, W22 and semantic history for recorded D1 and D2 tensions affecting replay, erasure, serving and evaluation. Found D1 F-46.3 (SC-16C8C-01 and F-080-01, D-209), F-46.2 (F-A4-14 to F-A4-21, D-214), F-D122-01 on F-39, D2 study rule SC-D205-R3-01, F-D207-R3-01 on §10.8 and Amendment 6’s one-span measurement limit. The editorial and measurement items remain open in those records. SC-16C7-01 concerns D4 worker leases, addressed by Amendment 4. No applicable challenge to accepted D1 1.22 or D2 1.18 surfaced. No full upstream reread. Private deliberations, remote issues and unexported records were beyond reach.

## Inputs by SHA-256

Relevant portions except full draft 7 and review 5. Active directory unless qualified. D4 §§5.4, 14.2–14.7, evidence rows, core §9.6, amendment scope, D3 boundary, owner direction, archive schema fields and tension records.

~~~text
4b74573df1993a47ef00f09c3194e309d86dbfe2c6668012544f9daf189923ec  UPMS_D4_0_85_Amendment_8_Draft_7_2026-12-25.md
3c4a0e1fec614f25490fd327c48b0aeb89934c0e32ef5932183669a0a0788e57  UPMS_D4_0_85_Amendment_8_Sol_Review_2026-12-25.md
1744f2c95d0484d9f569279fb6b2f1470313fdf1df19057175bdf091793c76f5  UPMS_D4_0_85_Amendment_8_Sol_Review_2_2026-12-25.md
1126f01c60de358f3c609b495988d64ad8ecafc5c7cd09d9bcf440e6dc83e097  UPMS_D4_0_85_Amendment_8_Sol_Review_3_2026-12-25.md
a2d4c8e8c32a1855bd2dad9eecf2605f9fc87ef8c7e06f24b39af599f879a78a  UPMS_D4_0_85_Amendment_8_Sol_Review_4_2026-12-25.md
73024a2c73712d32731b24e3347007d244d3758f899c0ac642ae2f6a8b348324  UPMS_D4_0_85_Amendment_8_Sol_Review_5_2026-12-25.md
6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md
deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md
bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6  UPMS_Architecture_Manual_Review_Candidate_6_34.md
024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661  UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md
b3b70e2e71471b961bcb8f387893ecd251b97dd09c5db9f47d17fd9c22b61d1e  UPMS_Owner_Decision_Upgrade_Route_2026-12-24.md
ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820  UPMS_D4_0_85_Amendment_1_2026-12-23.md
d4012fcb6326865d977d5441e66cb9e78e08919312210f8c2b9f7c338f8411da  UPMS_Owner_Ratification_D4_0_85_Amendment_1_2026-12-23.md
2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c  UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md
62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826  UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md
790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485  UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md
89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af  UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md
530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f  UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md
7f47ca98871f4b3f040af242b2c922b4f8c74de1b9916be10edd4fe1b0d2cf3e  UPMS_Increment_16c_Closure_Status_940e88f_2026-12-24.md
e28fb353a6e5ce7fd2218140553564946365802c229b598d57ba079b416faf6b  UPMS_Increment_16c_Acceptance_Map_W22_2026-12-24.md
69669d73552a949c1b39dcbe89f1e9aadbef11100d055453355fe30515cdcb04  src/upms/archive.py
26803c75f0101e20fc4bd34f3e840638ce8ae7705edb16a1e536493ed32d6eab  history/SEMANTIC_EVOLUTION.md
~~~
