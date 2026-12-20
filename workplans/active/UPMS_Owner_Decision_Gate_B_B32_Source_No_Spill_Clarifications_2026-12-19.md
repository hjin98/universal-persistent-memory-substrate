# UPMS Gate B: owner confirmation of two clarifications to the source no-spill decision

**Date** 19 December 2026 · **Protocol** SSDP 7.2.1 · **Decision by** the product owner (human) · **Recorded by** Claude (Anthropic, Opus 5.5, the integrating session)

This addendum clarifies an owner decision record. It does not edit that record.

| File | SHA-256 |
|---|---|
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` (the decision clarified) | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Gate_B_B0d_R3_and_B3_Glue_R2_Claude_Review_2026-12-19.md` (review raising them) | `f96ede015eeba606055d43dd0996f5ef8a37f659b846502b28488366123b4b2d` |

## Why

- **Who must not raise the limit.** GPT-6.2 Sol raised a SERIOUS CHALLENGE in run `s16cb3e`. Under migration contract 0.4 M1 the source bootstrap account is a PostgreSQL superuser, so it can `SET temp_file_limit`. The decision says "Neither the supervisor nor any workload it starts may raise it" but does not say whether that is a code obligation or an engine-level ban. The cross-family review (its question a, finding F-R-02) found the code-obligation reading sound inside 0.42 §B0.3's trust model. It added that, because operator error is inside the §B0.2 fault model, the reading must also cover settings left in the source catalog. It asked the owner to confirm, because the reading narrows the owner's words.
- **When the full-size check happens.** The review raised SC-R-1. The decision's Effect section assigned the point 3 qualification (a full capture at the admitted §B5.3 object-count bound) to the B-3 glue amendment r2. Producer contracts r8 §1.1 and successor workplan candidate 2 put full-bound capture at B-5b and L3. Pilot profile 0.60 §3.4 states no §B5.3 byte bound, object-count bound or failure amplification. The Effect line was a recording error by the integrating session.

## Decision

The owner's words, in reply to "Confirm both no-spill clarifications: our code never raises the limit, and the full-size check moves to B-5b/L3?": **"Yes, confirm both"**.

## Clarifications

1. **Point 1 is a code obligation, including catalog settings.** "May raise it" binds UPMS code and the operator's admitted state, not the PostgreSQL engine's privilege model. It is met when all of these hold:
   - Every SQL session and program the supervisor or E24 opens against the source is enumerated and bound. Each one sets or carries `temp_file_limit = 0` itself, where libpq allows it, and none issues `SET`, `SET LOCAL`, `ALTER SYSTEM`, `ALTER ROLE`, `ALTER DATABASE` or `set_config` for `temp_file_limit` or `temp_tablespaces`.
   - Before the source serves any capture session, the supervisor reads the source catalog for role, database and function settings (`pg_db_role_setting`, and `proconfig` on functions the capture can call) of `temp_file_limit`, `temp_tablespaces` and `work_mem`. Any such setting refuses the step as an ordinary bounded refusal. The supervisor never removes or changes such a setting.
   - A test fails if any bound path raises the limit, and a test shows the catalog-setting refusal.
   - The source launch fixes `work_mem` to a bound value, so that whether a capture needs a temporary file does not depend on the instance's own configuration. The value is a D4 choice, marked as a proposed default until the owner ratifies the B-3 amendment.
   
   An engine-level ban is not required. A same-UID process deliberately raising the limit is outside the fault model (0.42 §B0.1).
2. **Point 3 moves to B-5b and L3.** The B-3 glue amendment owes fixture tests for points 1, 2 and 4 only. The point 3 qualification runs at B-5b (fixture, at the admitted bound) and L3 (live). It needs the §B5.3 bounds first. Claude drafts an amendment to pilot profile 0.60 that proposes numeric instance byte and object-count bounds and a failure-amplification measure, for cross-family review and owner ratification. Until those bounds are ratified, the point 3 qualification cannot run and B-5b's READER full-demand check stays held.

## Effect

- The next B-3 glue amendment revision binds this addendum with the decision it clarifies.
- The next revision of the 0.42 text, or of the D4 witness table and R13, should carry the combined wording. Until then the decision record and this addendum govern together.
