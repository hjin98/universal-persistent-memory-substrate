# UPMS owner ratification · Amendment 28 of D4 0.85 and evidence 1.89 (D-240, D-241)

27 December 2026 · SSDP 7.2.1 · D3 (one sentence of the core), D4 and evidence · Ratified by the product owner · Recorded by Claude (AI, Opus 5.6)

**This is the product owner's ratification.** The question was: "Ratify both parts of Amendment 28, draft 5?" The owner answered **"Yes, ratify both"** on 27 December 2026.

## 1. What is ratified

This text, at exactly this hash. The file is in `workplans/active/`.

| Decision | Part | File | SHA-256 |
| --- | --- | --- | --- |
| D-240 | points 1 to 8 | `UPMS_D4_0_85_Amendment_28_Draft_5_2026-12-27.md` | `97e8e293bcf717bb280d2af095322b4f49b23ff08720499cb6a0b8b15987681b` |
| D-241 | point 9 | the same file | the same |

The new texts are in force. They change places in these accepted files, which are not edited and stay accepted at their hashes:

| File | SHA-256 | Places |
| --- | --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_34.md` | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` | §4.3, the sentence on request identity (point 9) |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md` | `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b` | §6.2 (point 9); §§13.1, 14.4 step 2 and 18 as the amendments leave them (point 3) |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md` | `deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8` | CM-8 ORDER-1, W-11, N-11 and W-68 |
| `UPMS_D4_0_85_Amendment_8_Draft_9_2026-12-25.md` (D-219) | `949cd0280e7ad564f25565ea9a00e412fce5161bda980da0fa0e9223cb9ddb03` | the table of schema steps in §5.4: a new row |
| `UPMS_D4_0_85_Amendment_9_Draft_5_2026-12-25.md` (D-220) | `32625b730b12568c619fd466890f0520239663601424586599a01b892d7d373f` | its §18 texts on the gate after a restore; W-39; BK-6 |
| `UPMS_D4_0_85_Amendment_13_Draft_7_2026-12-25.md` (D-225) | `2a0d8bf244c883b478753d707074734ae1d0baa75eaa2dace889ec5b55a306ad` | its texts of §§6.2 and 18 |
| `UPMS_D4_0_85_Amendment_14_Draft_11_2026-12-25.md` (D-226) | `2e1f2b201049fc785170f15316ccec469779ef6bafd912718d83a3fdf27c0410` | §18, two rows; W-66 and W-67 |
| `UPMS_D4_0_85_Amendment_16_Draft_11_2026-12-25.md` (D-228) | `ab2f902843644ebd627a31bc55b72738cc498e0ad5f944d283ae445e40cef2dc` | its text of §13.1; C-13.1-7 |
| `UPMS_D4_0_85_Amendment_17_Draft_9_2026-12-26.md` (D-229) | `17f8472a305f338c87581ad11d854a18ad0697aaaeb3d949309a5e06495d6d71` | §18, `restore_incomplete` |
| `UPMS_D4_0_85_Amendment_18_Draft_4_2026-12-26.md` (D-238) | `dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519` | W-93 (c) |
| `UPMS_D4_0_85_Amendment_26_Draft_6_2026-12-26.md` (D-237) | `c980bdf23a1077a27dfc90231ce047e908e38892a79dad858e3db3d1b7287311` | its additions to W-66 and RETRY-1(e) |

Drafts 1 to 4 are not ratified. The "Why" and "Code" paragraphs, the change map and the page for the owner describe that day and bind nothing.

## 2. What it settles

- **D-240, points 3, 5 and 8.** Status and the direct owner's refusals may go out without a reply record. Agents and captured turns hear a reason only once it is recorded. A backup rescan, a recovery kit, the outside-copy question and the views before a restore choice need a record first. Without the token counter's file, every operation that needs a record is refused before it writes.
- **D-240, points 1, 2, 4, 6 and 7.** Evidence rows no longer ask for a deadline or an export that do not exist, the upgrade table covers later steps, and a missed deadline is explained. This answers the challenge F-B65-07.
- **D-241.** Ten direct owner controls keep working without a client request number. The core's §4.3 and D4 §6.2 name the exception. If a reply to one of them is lost, the owner checks the state before repeating it. This answers the challenge on §4.3 in point 9.

## 3. What it does not do

- It accepts no code and no test, and closes no evidence row. The program does not yet follow points 3 and 8 in full; the draft's code list names the gaps known that day.
- It merges, pushes and tags nothing.

## 4. What the owner was told before deciding

A short form of both parts, with their prices: replies without a record leave no trace in the accounts; a repeated command of part 2 can act twice; part 2 also changes the architecture text; code changes follow. Claude recommended yes to both and offered part 1 alone. The owner was told that Codex wrote most of the text, that Claude agents reviewed it, and that nobody outside had read draft 5 again as a whole.

The message did not name three things: without the token counter's file every operation that needs a reply record is refused, some of the named corrections one by one, and the limit F-RA28-09 (`status` would show any admitted human the tenant's scope and scheduled deletion identifiers; today there is one human).

## 5. Reviews

| Record | SHA-256 | Subject | Verdict |
| --- | --- | --- | --- |
| `UPMS_D4_0_85_Amendment_28_Sol_Review_1_2026-12-26.md` | `d4d2794a541f0fe957cc8c4fe5e9c40adc337181e11c2e94b3854d5d8b707405` | draft 1 | points 1, 2, 4, 6 PASS; 3, 5, 7, 8, 9 NO-PASS |
| `UPMS_D4_0_85_Amendment_28_Claude_Review_2_2026-12-27.md` | `50abcb21d50d088e2363c0586ef5de60b32043aff48eee40cac6f710cde4962d` | draft 2 | points 1, 2, 4, 6, 7 PASS; 3, 5, 8, 9 NO-PASS |
| `UPMS_D4_0_85_Amendment_28_Claude_Review_3_2026-12-27.md` | `10b43c204ca252d274c116788c05be15d14094db4b6fe407f7d57222ec7ac4b9` | draft 3 | all PASS but point 3, for four word changes |
| `UPMS_D4_0_85_Amendment_28_Sol_Confirmation_2026-12-27.md` | `39e04a0b93514ced7b49543e8e7f934f9ad815ae0527576fa4147d5ba8e83079` | draft 4 | NO-PASS for one direction of the code list; its words are in draft 5 |

Draft 4 takes the four word changes that review 3 dictated. Draft 5 takes the sentences that the check of draft 4 dictated for the code list, which binds nothing. No reviewer read either draft again as a whole.

## 6. Independence

Claude wrote draft 1, and Codex (GPT-6.2 Sol) wrote drafts 2 and 3. Claude agents, from another model family, reviewed drafts 2 and 3. Points 1, 2, 4 and 6 stand almost as Claude wrote them, so Claude's PASS on them is weaker evidence; Codex passed those four in draft 1. The final words of point 3 come from both sides. This record states the owner's decisions and accepts nothing on Claude's own authority.
