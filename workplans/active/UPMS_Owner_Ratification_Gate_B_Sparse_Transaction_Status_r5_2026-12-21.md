# UPMS owner ratification · Gate B sparse `pg_subtrans` amendment r5

21 December 2026 · SSDP 7.2.1 · Product owner decision, recorded by Claude (Opus 5.6)

## Decision

The product owner answered **"Ratify draft 5"** on 21 December 2026. The question put to them was whether to ratify the fifth draft with its two points. This record ratifies, by hash:

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_Sparse_Transaction_Status_Amendment_Draft_r5_2026-12-21.md` | `745e330d92a8f35815fc497bc5508d39e6df1d94c319c74504aa7b101309d776` |

It answers the SERIOUS CHALLENGE F-L1-01 (`UPMS_Gate_B_Installed_Data_Dir_Layout_L1_Claude_Review_2026-12-21.md`) at D3 and in the pilot profile's capacity text. The implementation is still pending.

## What is ratified

The proposed text of r5 §4. It amends two ratified files, which stay unedited and are read with it:

| Rule | Amends | SHA-256 of the amended file |
|---|---|---|
| SP-1 | Layout r5 §4.1, line 83, the whole bullet | `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10` |
| SP-2 | Capacity r6 §2, line 38, the words "sparse regular data" | `185dffbd23b301bd0c15573018975394c0350f94ce05a60a8723e6242b0a278b` |
| SP-3, SP-4 | New, in layout §4.1 after the entry rules | as above |

## The two owner points (r5 §5)

| Point | Answer |
|---|---|
| 1. A database with a sparse file that SP-3 does not admit is refused while that file is sparse | Accepted |
| 2. OI-3 must decide, for every such file, whether adoption may make a dense copy or must refuse the source, and what proof of the source it needs first | Accepted. Until OI-3 decides, installed adoption stays held. No dense copy is authorized by this record. |

## Carried into implementation (D4)

- r5 §10: the service check and the FIRST walk, with the stopped proof, the empty `pg_twophase` and the segment entries checked under held descriptors in one observation (F-SP4-06), and witnesses 1 to 7.
- Until that is implemented and bound, the code keeps the old rule and refuses every sparse file. That is the safe side.
- Rows and hashes that name the changed code are rebound when the implementation returns.

## Review evidence

| Item | Result |
|---|---|
| Draft r1, GPT-6.2 Sol review (SHA-256 `c51143ab57191a5d476d8da4e2e19c43575ad65e403586cf2ccb3db7fd41f514`) | NO-PASS; the challenge to the old rule upheld |
| Draft r2, GPT-6.2 Sol review | Stopped by OpenAI's content filter; no verdict |
| Draft r3, check by a Claude agent (SHA-256 `e07d83e4e2b3f1032d53cc21139b4dc35cba2ebee530b9dfa0350042047a0742`) | PASS with repairs; not independent |
| Draft r4, Gemini Helium review (SHA-256 `95473065ae276f9a167b93d19a253ef7497c7869c1b500152cd33a04c96cbee0`) | PASS with repairs, across model families; the challenge upheld |
| Draft r5 | Makes the r4 repairs. The rule changes in one word: SP-4 says "fully allocated". No reviewer saw r5 itself, and the owner was told so before deciding. |

## Holds that stay

Every hold of the layout r5 ratification (SHA-256 `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8`) and of the Gate B package ratification (SHA-256 `5f2190d4ee6feaf5e47ff3819e337c1e0b49f1c43e0d792515f187c5ea867c51`) stays. This record binds no code and grants no installed authority.

**Reopen** if a sparse `pg_subtrans` segment that meets SP-3 is shown to matter after a clean stop, if another cluster file becomes sparse in ordinary UPMS use, or if a Gate B step comes to copy the live directory physically.

## Independence

Claude drafted the amendment. Gemini Helium reviewed r4 as a different model family. This record is written by Claude at the owner's instruction. It records the owner's decision and accepts nothing on Claude's own authority.
