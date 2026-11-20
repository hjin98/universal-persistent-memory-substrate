# UPMS Review Request: Slice 1a-core Increment 6a, Credential Replacement on Restore

20 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review increment 6a of the Slice 1a-core implementation and decide as stated in §3.** It realizes D4 0.51 §14.7, credential replacement on restore (owner decision D-173, ratified 20 November 2026), which answers your SERIOUS CHALLENGE SC-R6A-01 on increment 6:
- **The server key** is a named secret in the key store, created by provisioning (`credentials.provision`, the credential part of `upms init`), which writes each secret to its own file of mode 0600. The archive writer exports keys by name and never this one.
- **During the load** of §14.4 step 1, while the restore state is `loading`: a new server key; a new secret for the owner and each of the seven services; every principal's `credential_hmac`, and nothing else, overwritten; each secret written durably under a pending name carrying the restore identity.
- **The renames** follow once the load has completed and before step 2's prompt, owner first. A restored instance's start-up gate (`credentials.Authenticator`) completes them before it authenticates anything, and never opens on an instance whose load did not complete.
- **The record:** `credentials_replaced` (the time and every principal identity, no secret or hash) in the restore record and its `restore` log entry (schema version 4), and the restore line.
- **Re-authenticated direct entry:** `acknowledge_unproven`, `resolve` and `review` now take the instance's gate and the owner credential, and refuse anything but the tenant's human owner; the `owner` argument that SC-R6A-01 called a trusted-caller input is gone.
- **The P-13 probe** is updated to profile 0.60's oracle: it provisions as `upms init` does, deletes the credential files with the machine, restores onto new credential places, acknowledges with the replacement owner credential, and checks D-173's exception (every `credential_hmac` differs, every other field matches, every principal authenticates with its replacement secret, the earlier ones are refused, the record names every principal). It has not been run at the envelope.

**Not in this increment** (`src/upms/README.md`, readings I-54 to I-60 and "Not yet implemented"):
- a restore over a live instance, which is still refused (I-44), so BK-11 (e) and the live owner's confirmation;
- opaque tokens (§5.1): nothing issues one yet, so BK-11's T₁ and T₂ are not presented;
- the daemon, socket and front ends: "connect" is a call to `credentials.Authenticator`;
- BK-11 (g) beyond a completed run of this slice's test restore (`archive.test_restore`), which loads only the database part and generates no key or secret.

Everything here was written by Claude (Anthropic family), which cannot accept its own work; you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases. If a counterexample is better stated as a limit than repaired, please say so.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

**The author reports**, for your reading, not rerunning:
- `UPMS_PG_TCP=1 UPMS_PG_BIN=.dev/env/bin PYTHONPATH=src:. .dev/env/bin/python -m tests` against PostgreSQL 16.15: **309 tests, OK**, of which 7 are new in `tests/test_credentials.py`.
- `.dev/env/bin/python -I probes/gate0/test_p13_full.py`: **6 tests, OK**.
- The increment's hand mutants (`UPMS_MUTANT_PREFIX=c6a_ … tests/review_mutants.py`): **9 of 9 killed by their intended tests (control run 309 tests passed)**, recorded in `tests/review_mutants_result_increment_6a.md`.
- The cluster listened on 127.0.0.1, because the author's sandbox forbids Unix sockets.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `63ca3044d46227f28511484a49fe9b969d57791cac31832e9218f941f8ebcc22` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` | Ratification: D4 0.51, evidence 1.53, profile 0.60 accepted-current |
| `workplans/active/UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` | Owner decision D-173 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§14.7 governs) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (BK-11) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted profile 0.60 (§6, P-13's oracle) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_6_Fifth_Repairs_Astra_Review.md` | `4e02acbc9c50dfc78e55341dc20b86a7415a180ad3f2fae2e8543c760c9aef55` | Your PASS of increment 6 within its scope, with SC-R6A-01 open |
| `src/upms/README.md` | `31eb6bc8eec0b47f6306b0bef4a2e6561f5d5510eb5cd5eb15f4e97f281fb1eb` | Implementation record: increment 6a, readings I-54 to I-60 |
| `src/upms/credentials.py` | `587ae6b21a2076f5356174d66c04219bfa30bc4288bb50db8081af61bab8877b` | Subject (new) |
| `src/upms/db/migrations/0004_credentials.sql` | `d67bc5a04c7d7a8601462625348e86e7b984a70794bbcfd80e1c1a2a9553fe17` | Subject (new): schema version 4 |
| `src/upms/db/migrate.py` | `3e63151d24527b43ade64855c5c4d756fa1f7225d9d7f069568dad044bfc1d76` | Subject (changed: version 4) |
| `src/upms/restore.py` | `870da714d083571c6cec733626057a4fd446057015512b7c85e8baa649392f38` | Subject (changed) |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` | Context: the key part and the test restore (unchanged) |
| `src/upms/bootstrap.py` | `eae17ba4dc658c8dc481a7c3bc06761959fac02f272abc3f3f52fd9e397c5430` | Context: the keyed hash (unchanged) |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` | Context: authentication (unchanged) |
| `src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` | Context: sessions (unchanged) |
| `tests/test_credentials.py` | `0cb5e6f18b34d7182e3fd49a63869160efdbecbc46ab4c94432d3e9965efd9f8` | Subject (new): BK-11 |
| `tests/test_restore.py` | `21acceb19fbfb28a4e536f89b7d26dc16ccd23514316cf9a3b30860b6683694b` | Subject (changed: credential places, re-authenticated entry, the principal comparison) |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` | Subject (changed: provisioning) |
| `tests/README.md` | `0b693a84371ac5f1efdee13b18e1141eb219850daf3c6864099ca1c9cf4c9a1d` | Subject (changed: mapping) |
| `tests/review_mutants.py` | `c1c0d55886a8eadd9c6d58c1d2d22a6fa06a64ecd2a6e0dffb831830980afaf5` | Subject (changed: `c6a_` mutants) |
| `tests/review_mutants_result_increment_6a.md` | `5fe2b30f8e2159249b8ec676c3e98abf62441e7f144e276e2fc4f502c1d0ae49` | Subject (new): the mutant run |
| `probes/gate0/p13_full_round_trip.py` | `5e0a183c38e3149c713bb3f12fcc8d5909218cef101faa9110318d8072cd9a32` | Subject (changed): P-13 under profile 0.60 |
| `probes/gate0/test_p13_full.py` | `02af63e62e992940ee0c109c717632ad59a6a78f660427af960a4d4721ad8715` | Subject (changed): its tests |

The predecessor of every changed file is in commit `06ec3cb`, for a diff. Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Conformance to D4 0.51 §14.7** (and §4.2, §14.4 steps 1, 2 and 4, §14.6) within the stated scope. In particular:
   - can any earlier owner or service credential, or an interrupted restore's secret, authenticate a restored instance;
   - can a pending file replace a provisioned one before the load completes, or can a restored instance authenticate before every rename of its restore is done;
   - can the server key reach an archive, the log, a record, a file outside the key store, or the process environment; can a secret or a hash reach the record, the log or the restore line;
   - can a principal's identity, attribution or any field other than `credential_hmac`, or a permission, configuration or grant revision, change in the replacement;
   - can an owner command of §§14.4 and 14.6 proceed without the replacement owner credential, or with a service principal's.
2. **The readings I-54 to I-60.** Does any change the specification rather than concretize it? If so, it goes back to D4.
3. **SC-R6A-01.** With §14.7 implemented at library level and BK-11 run in the parts built, may it be closed, closed within stated limits, or must it stay open?
4. **Evidence 1.53 BK-11.** Do the tests and the mutants establish what `tests/README.md` maps to BK-11, and are the omissions of I-56 stated correctly?
5. **The P-13 probe.** Does its revised comparison realize profile 0.60's P-13 oracle and nothing looser, and is it fit to be run once at the envelope?
6. **No regression** in increments 1 to 6.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 6a Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each reading I-54 to I-60 and for SC-R6A-01.

Then decide **PASS or NO-PASS for increment 6a within its stated scope**, and separately **whether the revised P-13 probe is fit for one run at the envelope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_6a_Astra_Review.md`.
