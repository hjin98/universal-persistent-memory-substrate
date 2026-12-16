# Cross-family review of Gate B round 3 (model, host checks, owner script)

Reviewer: Claude (Anthropic, Opus 5.5), a subagent launched by the integrating Claude session; cross-family to the author (GPT-6.2 Sol). Transcribed from the subagent's final report by the integrating session (Claude); wording condensed, findings unchanged.

Subjects (committed at 7ca6c65 except the script): `gateb_protocol.py` 28fa0091…, `test_gateb_protocol.py` e181221b…, `gateb_host.py` f336762e…, `test_gateb_host.py` eaae6101…, table 34259ca7…; owner script draft `ops-draft/upms-luks.sh` 7e998fd2… (untracked).

## Verdicts
- **Protocol model: NO-PASS** as the normative transition system 0.21 would bind. All round 2 rows closed; one new High (a hold without exit reachable from one owner policy incident) and a Medium on the scope of the exit invariant.
- **Host checks: PASS.**
- **Owner script: PASS** for the owner's sudo run on this host to create disposable containers. No path touches the wrong device, runs `mkfs` on the wrong target or edits fstab. As the host stands it stops at the policy check before creating backings and names the failures (swap, hibernation, core pattern). Fix the Low teardown items before relying on `teardown`.

## Runs
Integrator log: 71 tests OK in 802.9 s (kill placements 89 setup, 67 boot, 31 retirement). Reviewer's protocol run: 12 tests OK in 332.7 s; 13,739 principal states; 7,030 clean holds with named exit; 1,200 restart exits.

## Round 2 rows rebuilt
M-1 closed (restart at each of four unsettled prepared prefixes; rescission admissible at the first two; disposition after settlement). M-2 closed (idle enrolled taint resolves through witness, taint, guard clear, restart and `RESOLVE_UNBOUND`; unwitnessed taint holds; script and model compute the same affected set). M-3 closed (`abandoned-open` path adopts 1→3). M-4 closed per disposition; residual for 0.21: after a restart the owner's "key and every copy" attestation stands in for supervisor-side copy accounting. M-5 closed as stated. S1–S3 and Low rows closed.

## High
- **H-1 Policy incident in the Gate C window holds without exit.** EXCHANGE (`gateb_protocol.py:1452-1459`) requires no unresolved taint; DISPOSE (`:1404-1410`) requires `_allocation_check` without `moved=True`, failing once slots are swapped; RESOLVE_UNBOUND (`:1377-1379`) excludes bound generations. Trace: enroll → PREPARE → INVENTORY → READER → IMAGE → START → WRITE → RETAIN_ORIGINAL (settled) → observed slot move → policy violation → witness, taint ×3, guard clear → HOLD `directory_continuity_unproved` with no admissible command; restarts do not help (BFS with two restarts exhausts 35 states). Also with a taint before the move whose dispositions are outstanding. Visible in the generated table (principal rows 330, 550; incidents I176/I178), counted among `directory_continuity_unproved` holds the evidence attributes only to lost or replaced objects. Only exit-less case in a sweep of all 13,739 principal states × {policy, policy then restart, restart then policy}. Repair: accept the observed-move arrangement in DISPOSE's allocation check while original retention is settled and no exchange recorded, or drop bound-scratch taint from EXCHANGE's precondition and dispose after; add the trace as a regression test.

## Medium
- **M-A Exit invariant covers only principal states and restart endpoints.** `assert_recovery_exit` (`test_gateb_protocol.py:531-541`) is called only at `:551` and `:633`; other incident endpoints without command go to `self.blocked` (`:506-523`) and do not fail. Any admitted command counts as an exit (`:537-540`); after a restart any command is accepted (`:512`). Repair: check every endpoint except an explicit list of evidence-loss reasons; require reachability of PROCEED or a listed terminal hold. "PROCEED implies an admissible command" is checked at every probed endpoint and is not vacuous.

## Low (owner script)
- Teardown on a never-installed setup runs `systemctl disable` (`upms-luks.sh:885`) without checking `installed`; if it exits 1, teardown is latched (`:870-871`) after removing backings and cannot finish. Skip when not installed.
- Teardown leaves state file (`teardown: true`), installed binary, unit and directories (`:886-891`); a new setup needs manual removal (`:258`); pinned `install_sha256` (`:246-249`) blocks setup with a revised script.
- Teardown authorization echoes world-readable values (`:853-867`); usage header should say no live supervisor measurement exists yet.
- Kill between `O_EXCL` create and identity-anchor save (`:459-464`) leaves a permanent "File exists" hold; document the manual step.
- User name and home directory hard-coded (`:165-166`, `:179`); AGENTS.md forbids committing machine-specific values.
- `Type=oneshot` unit without `TimeoutStartSec` (`:901-911`); consider a timeout.
- Usage header should name: copying the draft into a root-owned location; passing the reviewed hash, not one computed from the copy; about 24 GiB free on `/`; packages; the teardown permit procedure.

## Owner script checks that passed
Descriptor-relative read through a root-owned chain and install of exactly the verified buffer (stub test mutates the source mid-run). No user-exploitable TOCTOU: root-owned chain, 0700 store created descriptor-relative, dev/ino recheck before every child call; `mkfs` only on a fully verified dm mapping with blkid empty on the same boot while unmounted; `luksFormat` only on the backing created with `O_EXCL`; no fstab edits; discards blocked. Keys via `O_TMPFILE`, fsync, `linkat`, parent fsync; scratch keys never stored. Lock inherited by children; policy items named without echoing settings; embedded Python parses on 3.10.12; `bash -n` passes. Stub shims model topology as text and pass every command; real cryptsetup/loop/blkid/systemctl exit behaviour untested.

## Examined / not examined; required answers
Examined: round 2 review and disposition, round 3 evidence, all five subjects (script in full; protocol and host diffs), generated hold table, integrator log, own protocol run; probes: five round 2 rebuilds, 230 random walks, 300 fault walks from 117 states, the principal sweep (`restore_via_tool` only; 115 restart-then-policy cases ended "unknown" on budget, one followed by hand to PROCEED). Not examined: `untracked` setting in sweeps, loss incidents for exits, 0.20 and D3 0.3 in full, host diff beyond `metadata_csum`, second mount and readiness, real root/device/reboot behaviour. Nothing run as root; no key or credential files read. No agents launched. One source revision, no own mutants, seven probe families. No judgment relied on accepted D1/D2 authority.
