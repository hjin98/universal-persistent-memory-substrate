# Disposition of the 0.24 text review and the round 7 code review (Claude, 17 December 2026)

Integrating author: Claude (Anthropic, Opus 5.5). Proposed; acceptance remains the owner's. Inputs: `UPMS_Migration_Contract_0_24_Gate_B_Sol_Review_2026-12-16.md` (NO-PASS: default re-registration of an equal-tuple replacement before the intent; readiness wording) and `UPMS_Gate_B_Round_7_Claude_Review_2026-12-17.md` (safety PASS; same alias class as M-1).

## Decision
Both reviews find one gap: after the prepared binding, a persistent role whose descriptor session is lost can be reacquired on any equal-tuple directory. The default becomes **hold**: registration of a persistent role requires a descriptor session continuous from the capture of its prepared binding (location and generation captured at preparation under the held descriptor) through `registered`. After a descriptor loss, the only routes are rescission at the exact pre-barrier prefix with positive no-write proof, or a hold. **OD-7** is restated to cover every persistent-role descriptor loss after binding capture (before or after the intent): continuation only when the full location and generation equal those captured at preparation, with a fresh preflight, renewed intent and fresh syncs. Scratch roles keep the restart-and-disposition route and are outside OD-7.

## Codex round 8
| Finding | Disposition |
|---|---|
| Sol SC; Claude M-1 | Default hold as above; OD-7 flag covers pre- and post-intent loss, compared with the preparation capture; tests with state 12 / `I60` as the discriminator, under both settings. |
| Claude M-2 | PREPARE on every new descriptor session in every phase (including re-registration after release), rechecked at application. |
| Claude L-1 | Flag limited to persistent roles. |
| Claude L-2 | Enrollment-line guard before owner-disposition projection (or order stated in evidence). |
| Claude L-4 | Same-session object change holds consistently before and after the intent. |
| Counts | Terminal outcomes from fault-free interruptions per setting, recounted. |

## 0.25 text (Claude)
§B0.2, §B1.4 and OD-7 per the decision; §B7.2 projection whenever readiness is absent under the model's predicates; §B9.3 links the catalogs (`TERMINAL_HOLDS`, `EVIDENCE_LOSS_HOLDS`, `_HOLD_CAUSES`) and realized tables, count corrected; OD-6 repeats its conditions; §B7.5 same-boot uninspectable root needs the permit route.
