# Cross-family review of Gate B round 4 (model and owner script)

Reviewer: Claude (Anthropic, Opus 5.5), a subagent launched by the integrating Claude session; cross-family to the author (GPT-6.2 Sol). Transcribed from the subagent's final report by the integrating session (Claude); wording condensed, findings unchanged.

Subjects at 6e54dce, digests matching proposal 0.21's bindings: `gateb_protocol.py` f24818cb…, `test_gateb_protocol.py` 0d62b181…, `test_gateb_host.py` 01ed2c2c…, `ops-draft/upms-luks.sh` 60d0c060….

## Verdicts
- **Protocol model: PASS** as the normative system 0.21 binds. H-1 closed; M-A closed in substance. Two Medium findings concern what 0.21's text claims, not model defects.
- **Owner script: PASS** for `setup --expect-sha256 60d0c0602cce78428bfdb926a511841a4e40a53f2ea76ec9e2ccd029c4ced92a --owner-user <name>` from a root-owned copy on this workstation, once swap, resume, hibernation, crash-kernel loading and the apport core pattern are off and no earlier draft's state remains in `/etc/upms-luks` (not checked). Teardown not usable on this host yet (L-5).

## H-1 rebuilt
enroll → PREPARE → INVENTORY → READER → IMAGE → START → WRITE → RETAIN_ORIGINAL → swap → policy incident (witness, taint ×3, guard clear) → hold while tainted mappings are present → host restart → `owner_disposes_unavailable_scratch` ×3 → `attest_slot_exchange` → PROCEED → `select_corrected_stage` (5 edges with the restart). Same with taint before the move. Variants: second incident (8), second restart (7), move undone (4), restart before move (8), policy after exchange (4), crash in window (1). Only DISPOSE (record append, `gateb_protocol.py:1398-1426`) is admitted in the moved, unattested window; its moved branch (`:1404-1409`) needs settled retention and no exchange record; partial or substituted swaps fail `_allocation_check(moved=True)`; EXCHANGE (`:1458-1466`) unchanged.

## M-A
`verify_exit` (`test_gateb_protocol.py:620-635`) runs at every principal state (`:725`), every incident endpoint and every first-command suffix endpoint (`:594, 611-614`); exit requires PROCEED or a terminal hold (`:507-549`); exceeding the 64-effect limit fails. Instrumented full `restore_via_tool` exploration (211 s): every exception follows from its injection and is consistent with D3 rows 76–77. Random fault walks (seeds 7, 21; about 2,700 states): no genuine dead end; five states after repeated policy incidents need 9 edges, missed by the 8-edge search, reproduced at 10 and 12.

## Medium
- **M-1 §B6.3 vs the model's exception list.** §B6.3 excuses only §B9 item 3's four classes; the model lists 30 reasons with visits (`test_gateb_protocol.py:464-498`), including `policy_continuity_record_missing` (3,026 visits, also on an idle enrolled instance), directory removal or replacement, authority and stage-marker loss, owner scratch-record loss, enrollment line, wrong request, de-enrollment projection loss. Repair: enumerate the classes in §B9 or cite the model's list and rationales.
- **M-2 Pre-move exchange authorization not in the model.** §B1.3 says an authorized exchange is recorded before the physical move; D3 row 76 requires both allocations and the publication proof bound first. The model has no such record; EXCHANGE and the window accept any exact swap after settled retention. Repair: §B6.3 states EXCHANGE only attests an observed move and presumes Gate C's prior binding; add a §B9 item.

## Low
- **L-1** Clean moved state (table rows 330, 550) reports `directory_continuity_unproved` while admitting `attest_slot_exchange`; window losses all report that reason; I188 shows "—". Evaluate the moved arrangement first; distinct reasons.
- **L-2** Exit length grows with accumulated taint; state a progress measure or bound about 2 plus outstanding tainted generations.
- **L-3** Exceptions keyed on injection origin, not cause; no misattribution found, but undetectable.
- **L-4** Script says "revision 5" (`upms-luks.sh:2`, `owner-v5.json`) where 0.21 says 4; `getent` via fixed PATH, not absolute path (`:221`).
- **L-5** Teardown needs a supervisor permit whose live producer is pending (`:29-31`); a real disposable setup cannot be torn down except by hand; teardown before the first manifest fails with raw ENOENT (`:945`). State the owner's teardown route for a never-enrolled disposable setup.
- **L-6** 0.21 says measured removal is required where a mapping is present; in the STARTED window REMOVE_PATHS needs SELECTED (`:1576`), so restart is the only route.

## Script round 4 changes
Round 3 Lows addressed: unit disable skipped when absent, unit published before the installed flag still cleaned (`:933-937, 978-984`); teardown latch until cleanup, state removed last (`:985-990`); fresh setup with a different hash works; `--owner-user` required and resolved to a non-root UID with an absolute home; name regex protects the unit line; `TimeoutStartSec=10min`; usage header with staging, reviewed hash, space, packages; no machine-specific values. No regression of round 3 safety properties. `bash -n` passes; embedded Python parses on 3.10.12. Real cryptsetup/dm/loop behaviour untested.

## Examined / not examined; required answers
Examined: round 3 review and disposition, round 4 evidence, protocol/test/host-test diffs, script (header, setup, open, teardown, policy, safety), 0.21 §§B1.3, B3.4, B6, B9 and bindings, D3 rows 72, 76–77, table rows, integrator log (77 OK, 931 s). Not examined: stub suite (sandbox /tmp read-only), `gateb_host.py`, exception tally under `untracked`, real root/device/reboot. Nothing run as root; no key or credential files read; no agents. One source revision under two settings; 4 H-1 trajectories, 9 window variants, one instrumented exploration, two random-walk seeds, three over-bound replays; no own mutants. No judgment relied on accepted D1/D2 authority.
