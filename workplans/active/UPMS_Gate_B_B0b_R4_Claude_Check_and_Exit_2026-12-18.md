# Gate B stage B-0b: revision 4 check and stage exit

18 December 2026 (UTC). Checked by Claude (Anthropic, Opus 5.5), the integrator, cross-family to the implementer GPT-6.2 Sol (OpenAI). The check follows SSDP 7.2.1.

**Verdict: PASS. The B-0b exit is met.**

## Subject

Revision 4 is the diff against `440f0f9`, and it touches two files.

| File | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `a04634359995ff34f6477dadd99a84d9af089b0b1639ad72938e4b49fc7a3c9f` |
| `tests/test_gateb_owner.py` | `88fd90a4b211c16a0732534f484bea17e0b3cb852b83d3faf7190ac245b71f22` |

The other B-0b files are unchanged from revision 3 (`440f0f9`). Sol's report is `UPMS_Gate_B_B0b_Implementation_Report_r4_2026-12-18.md`. It answers the revision 3 delta review (`UPMS_Gate_B_B0b_R3_Claude_Delta_Review_2026-12-18.md`), whose only exit condition was X1.

## What I checked

1. **The whole owner-tool diff, line by line.**
   - **Write order.** The publication write order is now journal, serial, private state, manifest, journal unlink. The serial publication moved out of `reserve_generation` and `restore` into `publish()`, after the format-2 journal, which carries the successor bytes (X4).
   - **Before-state recovery.** When the private state equals the journal's `before_state` and the journal carries a successor, recovery re-reads the serial document independently. It discards the publication if the serial is the predecessor's. It replays the successor only if the serial advanced by exactly one at the named operation. Any other serial holds.
   - **After-state recovery.** When the private state equals `after_state`, the stored `publication_operation` (operation and class) must match the journal (X2). The current manifest must be the journal's before or after manifest. The successor projection must equal `after_manifest`.
   - **Distinct reasons.** A journal mismatch now has its own hold reason (X9).

   I found no defect.
2. **Two scratch mutants**, run against their target tests. Both were killed by the intended assertion.
   - **MJ2** removes `current in (before, after)`. `test_W04k_stale_private_and_journal_cannot_erase_public_incident` fails: `status` exits 0 where it must hold.
   - **Relabel** removes the `publication_operation` comparison. `test_W04i_W04k_forged_or_mismatched_journal_holds` fails twice. The relabelled journal makes `status` exit 0 and publishes the pending enrollment row.
3. **The owner module.** `nice -n 19 python -m tests tests.test_gateb_owner` ran under the sandbox `$TMPDIR`: **63 tests OK** in 1169 s. Sol reports 123 tests OK across the owner, lock and host modules. The lock and host modules are unchanged in revision 4, and the revision 3 review ran them.

## Not rerun by me

- Sol's P1 and P4 probe counts:
  - P1: 334 completed, 49 named holds;
  - P4: 286 completed, 30 named holds;
  - in both, 0 manifest mismatches and 0 raw errors.
- The other six X4 mutants.

These are Sol's results, consistent with the code as read.

## Carried, not B-0b exit conditions

- **X5.** The D3 r4 change-map erratum goes into the next D3 revision.
- **X7.** Recovering a pending publication before the setup gate is optional. It is deferred, and the gate fails closed.
- **X8.** The power-loss interval between the manifest rename and its parent sync needs real-host durability qualification at the L stages.

## B-0b exit

Candidate 14's B-0b row is met at revision 4, in fixtures. The evidence is the chain of reviews:
- Parts A and B;
- the delta reviews of revisions 2 and 3;
- this check.

The positives that need enrollment, and the protected owner prefixes, stay allocated to M, E and the successor workplan, as the D4 r3 table states.

## Scope and limits

- **Executed.** Fixture runs only. No real device, reboot, power loss or systemd ordering. The protocol suite was not rerun; the model is unchanged.
- **Variants.** Two diagnostic mutants. Nothing was selected among them.
- **Accepted authority.** No judgment relied on the accepted D1 theory–evidence formulation or the D2 retrieval method.

**Asserter.** Claude (Anthropic, AI, Opus 5.5).
