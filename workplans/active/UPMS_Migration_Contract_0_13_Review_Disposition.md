# UPMS 0.13 negative qualification and operating scope

14 December 2026 · Codex (OpenAI, AI) · D4 review disposition. The owner authorized investigation of the inventory-only profile. The contract, implementation and increment remain candidates.

## Decision consequence

The present upgrade candidate admits zero recovery profiles. Every existing instance that needs a migration, including schema 44, receives `schema_unsupported{reason=recovery_profile_unavailable}` before any migration write. An existing installation with settled custody can continue on its authorized predecessor service. A current-registry check can complete without applying migrations. Fresh initialization retains its existing migration path.

A prior candidate's valid `migration_started` intent refuses as a pre-attempt decision, with neither a stage nor a maintenance outcome field. Both the intent and its residue remain in custody. The ordinary daemon, upgrade retry, abandonment and ordinary in-place restore refuse the quarantined instance. The future supervised stopped-target path remains unimplemented. An independently admissible distinct-target restore may still use the accepted archive rules. The number of staging or pilot instances carrying such an intent is unverified. This is a prerequisite to any later adoption or deployment decision.

## Findings and evidence

F-CL13-01 sustains the D4 Serious Challenge. Opinion on a position relabeling or an informational timestamp cannot qualify this profile. The predecessor writer records an archive's own publication after the cut. The `archive_copy` replayable state in §14.1 carries the inventory transition, and the commit decision carries the outcome and identities. Neither carries the protected result ciphertext or key. The source fixture held them, and the stage returned the explicitly missing-result form defined in §14.4. The reviewer withdrew the inventory-only equivalence suggested in the 0.12 review. A new workplan needs separately governed evidence of an available result- and key-preserving recovery source before reopening qualification.

F-CL13-02, -03, -06 and -08 are clarified by the operating scope above. F-CL13-04 concerns a future path where this attempt can change phase. The active candidate constructs only `prepared` attempts and checks a predecessor's phase before changing its files. The retirement guard must be reconsidered if a write path returns. F-CL13-05 adds two named mutant bindings to distinguish the two admission guards. A separate control ran the exact previous `upgrade.py` with the new tests, and both detected unsafe success. F-CL13-07 binds the exact inputs below. The fixture probe is a negative witness, and its scope is the rows and outcomes printed in its report. Any future positive gate needs an exhaustive validator and separately controlled suffix variants.

| Input | SHA-256 or exact commit |
|---|---|
| 0.13 proposal | `720ce1cdcf9cda7a09e89a4ebf90743eecc914d5a690ea2759cfdc7d243ffac1` |
| Claude Opus 5.5 original review | `aa28bcc67c183f766876f7d8e0d5606dca53a6e8d33fa979ff27c7d996eda1ea` |
| Review packet | `db1d435a151c39fccb9deee30e9d96645ab1a2030a235b2633049d73f5b6f3b2` |
| Predecessor used by the probe | `314044e5a5db183f9573f5e07badc3628a2ce63a` |
| Stage used by the probe and old refusal control source | `f49d22b848e177cbe1a1c1bc2ec8ae303f3c5e65` |
| Upgrade refusal implementation | `bfa6d46` |
| Refusal patch, `git diff f49d22b..bfa6d46` | `dff635bf8a5e87842c7071c0ff838f2f6a88e71739cc8aaf21c6a55f2c013c3b` |
| `inventory-only-probe.py` | `300c302cf3c3d7dbdeb2ad2afefd9bec90843af16ddfd3523df5960900985aa7` |
| `inventory-only-probe.sh` | `db49d516cc9a8987c3a97c1d5f4d62b251cf400fc507e22003e12156e6011976` |
| `inventory-only-probe.log` | `3661b78327f1af642b1df373048de8907672114c70198a0ea92bea1bb1ec221d` |
| `upgrade-refusal-pg.log` | `c007b7d130fa903a491b20594b3f9455a60cd2d049b1d3903a4dc83e84198145` |
| `upgrade-refusal-unit.log` | `353120c5aa6d998e1b70830af1bbfbf7fe0e8bdb8afbc99d089be82ae7dcc798` |
| `legacy-upgrade-control.log` | `cc8e01e7d420e14dc02a59b863cda94de7252a5d331e94baa49690ba07b683b5` |
| `lower-migration-regressions.log` | `561a718975c6fd7b9065407003e15f2a85f69712a6babd926deb89b74f8ce7aa` |

Logs and test harnesses are retained under `.dev/wip/i16c/r13/` and the copied packet and raw model response are retained under `.dev/runs/claude-16cm17/`. The six process and 22 unit results were produced against the tested working candidate later committed at `bfa6d46`. The probe compared the predecessor and stage before the new restore record on disposable local fixtures. No tested agreement here supplies a deployed profile, operational inventory, completed forensic custody, or positive MIG-6 recovery.
