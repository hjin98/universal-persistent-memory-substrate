# Owner decision: migration and serving contract direction (11 December 2026)

Recorded by Claude (AI, Opus 5.5) from the product owner's answers in chat on 11 December 2026. The answers are the owner's (human); this file only records them. **This is a direction, not a ratification**: the contract binds only when the owner ratifies it after the independent review named below.

Subject: `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_1.md` (SHA-256 `fac1dffb0421ea3c103bcb8b1a6e5dd498441e0e8d1338685c3c7a51c9fe92aa`), proposed as an addition to D4 0.77 §5.4, answering F-S16CM4-01 and -02 of `UPMS_Slice_1a_Core_Increment_16c_Repair_Round_Sol_Review.md` (`a407106`).

| Question | Owner's answer |
|---|---|
| Adopt M1 to M6 (offline migration, immediate typed refusal, fail-stop on guard loss) as the §5.4 addition? | Adopt M1 to M6 |
| Add an operator upgrade step (`upms upgrade --config <path>`) in this slice? | Add it now |
| Independent review route | One Sol pass over the contract and its implementation together, after the repair round |

Next: increment 16c repair round two implements M1 to M6 and the upgrade step, together with the bounded repairs of F-S16CM4-03 to -08; Sol then reviews the contract and the round once; the owner ratifies or not.
