# Disposition of option A round 1 reviews (Claude, 16 December 2026)

Integrating author: Claude (Anthropic, Opus 5.5). Proposed dispositions; acceptance remains the owner's.

Inputs: Sol review of 0.20 (`UPMS_Migration_Contract_0_20_Gate_B_Sol_Review_2026-12-16.md`, NO-PASS); Claude review of the model and host checks (`UPMS_Gate_B_Protocol_Model_and_Host_Checks_Claude_Review_2026-12-16.md`; model NO-PASS, host checks PASS with repairs); owner decisions (`UPMS_Owner_Decisions_Gate_B_2026-12-16.md`, OD-4 = `restore_via_tool`).

Both reviews converge: the option A route stands; the model must become a real multi-role transition system with attributed actors before it can be normative. Dispositions:

| Finding | Disposition | Owner |
|---|---|---|
| Sol SC (OD-4) | Answered by the owner: `restore_via_tool`. 0.21 fixes the setting and states that Gate B stops at a recorded restore hold; clearance is out of Gate B scope (also answers Claude M3(c)). | 0.21 text |
| Sol H1, Claude H2 (one scratch role, interface) | Model round 2: N scratch roles (three in the profile) with one shared phase and an all-roles closure condition; actor attribution and an operation enum; observations separated from predictions; a record codec; sync facts derived from durable records; bind `begin`, `reconcile` (one step, then fresh read) and `may_serve`. | Codex, model |
| Sol H2 (§B6.5 vs `L+J` continuation) | The model's classification governs supervised prefixes; §B6.5 applies only to unexpected absence or ambiguity. F15-01 kept at both placements. | 0.21 text |
| Sol H3, Claude M-H1 (continuity witness) | Host round 2 adds a qualified object witness (`statx` birth time or ext4 inode generation) with `UNKNOWN` when absent; 0.21 requires a witness whose non-aliasing is qualified for the admitted filesystem, else hold for no-write abandonment; the model gets a witness-collision case. | Codex + 0.21 |
| Claude H1 (taint loss) | Independent taint witness written before guards clear; ordered steps; sample does not edit owner readiness; field-level generation losses. | Codex, model |
| Claude M1, M2 (coverage) | Withhold each attestation singly; explore commands from incident suffixes; host restart during boot bookkeeping and twice; crash placements that are not self-loops, or 0.21 states the true schedule (Sol M4). | Codex, model |
| Claude M3(a), (b), L1 | Owner-resolution transition for unbound tainted generations; re-registration transition after release; Gate C exchange as a slot move (modelled as an attested input until Gate C); `_same_object` in `_bindings`. | Codex, model |
| Claude L-H2, L-H3 | Validate only the relevant mount rows strictly; treat any non-file `core_pattern` as a violation. | Codex, host |
| Sol remaining table (G3, revision 3, G2, G5, `aid-1`, G7, §B2.4/B7 existing LUKS2 unlock boundary) | Implementation and qualification; the §B2.4/§B7 boundary sentence goes into 0.21. Script revision 4 next. | Codex + 0.21 |
