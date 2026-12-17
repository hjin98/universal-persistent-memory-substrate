# Cross-family review of Gate B round 7

Reviewer: Claude (Anthropic, Opus 5.5), a subagent launched by the integrating Claude session; cross-family to the author (GPT-6.2 Sol). Transcribed from the subagent's final report by the integrating session; condensed, findings unchanged. Subjects at c7dad62 (model `50397df7…`, tests `052d4a9b…`, matching the evidence and integrator log); governing text 0.24.

## Verdict
The model passes on safety as the normative system 0.24 binds: all four round 7 rows implemented as claimed; no unsafe edge or new dead end under either flag setting. It does not pass on fidelity to 0.24's text: the default hold does not exclude the alias class OD-7 names (M-1). 0.24 has small text defects.

## Rows verified
Scratch descriptor loss `interrupted_scratch_registration_descriptor_lost` (`gateb_protocol.py:656-660`) is in neither catalog; 4-edge exit (restart, three exact dispositions). OD-7 flag defaults false (`:359, :429`); enabled it requires full bound location and generation, a non-empty held descriptor (`:723`), PREPARE at planning (`:725`) and application (`:469-470`), and a new intent with syncs redone (`:727-729`). Re-registration after release refused with `fully_released_replacement_required` while retained intent is set (`:1606-1612`); live substitution `selected_live_allocation_unproved`. Projection before readiness: lifecycle lock, policy step, clean sample, then projection (`:1302-1315`), rechecked at application, once; boot still needs `boot_owner_proof_required`.

## Findings
- **M-1** (`_nonce_step` `:706-715`; test `:1291-1300`). After a session change, a role with a prepared binding and no intent begins registration on any held descriptor matching location and generation with empty nonce paths — with the flag off. Trace: prepare, settle to `begin_nonce_registration` for live/stage/custody, process crash, replace with an equal-tuple object → registered and settles. §B0.2, §B1.4(b) and OD-7 do not say so. Repair: state the pre-intent residual, or hold after any session change before the intent too (owner choice).
- **M-2** (`:710`). Re-registration after release skips the fresh preflight (PREPARE required only when the head is PREPARED); `begin_nonce_registration` does not recheck PREPARE at application. Contradicts §B1.4. Repair: PREPARE on every new descriptor session in every phase, rechecked in `apply`.
- **L-1** The flag also covers scratch roles; text says persistent only.
- **L-2** `project_owner_disposition` precedes the enrollment-line and allocation checks (appends with `enrollment=None`, lost authority, missing persistent directory or changed live inode). No authority gained; add a guard or state the order.
- **L-3** §B9.3 cites a nonexistent "Terminal and evidence-loss outcomes" table; link `TERMINAL_HOLDS`, `EVIDENCE_LOSS_HOLDS` and `_HOLD_CAUSES`.
- **L-4** Same-session object change holds before the intent but resumes after it under the flag (test `:1353`); unreachable on a real host; make consistent or note.

## OD-7 as enabled
After any durable intent (persistent or scratch, prepared phase or re-registration), continuation on equal filesystem UUID, protection, protection identity, inode, system identifier and generation (any 32-bit value), any non-empty held object identifier (not compared with the earlier one), a current PREPARE, and nonce paths final-empty with temporary empty/partial/exact, or final equal with no temporary; other finals hold `unexpected_nonce_file`, foreign temporaries `unexpected_nonce_temporary`. Enumerated over 36 windows × 12 nonce states × 2 object variants; an unrelated equal-tuple replacement with empty paths receives the nonce.

## Claims checked; examined; answers
Counts (5 terminal; 38 evidence-loss; 72 = 36 + 18 + 18, 0 under flag) and §B4.4 vocabulary (`rekey`/`restart`/`abandoned-open`; model `:147, :787, :836, :1276`, tool `:84, :771`) match. Examined the round 7 diff, disposition, round 6 review, round 7 evidence, 0.24, oracles, focused tests, integrator log (96 OK). Not examined: full suites, mutants, table body, host and tool code, D3 row text, real host. Probes and walks (150 seeds × ≤400 steps × 4 configurations; 8–14% fault rate; exit bound 4; `restore_via_tool` only): 0 invariant violations; illustrative, not gate evidence. No agents; no edits. No judgment relied on accepted D1/D2 authority.
