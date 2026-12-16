# Cross-family review of the Gate B protocol model and host checks at 1604ec8

Reviewer: Claude (Anthropic, Opus 5.5), a subagent launched by the integrating Claude session; cross-family to the author (GPT-6.2 Sol). Transcribed from the subagent's final report by the integrating session (Claude); wording condensed, findings unchanged.

Subjects: `src/upms/gateb_protocol.py` (a5a1b587…), `tests/test_gateb_protocol.py` (76539af1…), `src/upms/gateb_host.py` (685040d5…), `tests/test_gateb_host.py` (400014cd…), the two evidence records and the generated table (b9726225…), against proposal 0.20 and D3 0.3.

## Verdicts
- **Protocol model: NO-PASS** as Gate B implementation code and as the normative transition system 0.20 §B6.3 makes it. Useful as bounded design evidence.
- **Host checks: PASS with repairs** as owner-free, unwired helpers.
- Re-run: 39 tests in 227 s OK; counts and the five bound digests match the evidence.

## Protocol model findings
- **H1 — losing the single taint record lets an attempt release without owner disposition.** `Generation.tainted` (`gateb_protocol.py:131-135`) has no serial or second witness; `record_policy_taint` (`:1144-1148`) sets the manifest taint and clears supervisor-side guards in one step across different stores; `sampled_policy_violation` sets owner readiness to `None`, which the supervisor cannot withdraw (§B7.1). Trace: enrol, prepare, inventory, image, start, write, FORWARD and settle; sample violation; persist taint; lose the taint record with readiness still present → `reconcile` = `settled_protocol_state`; REMOVE_PATHS … RELEASE all succeed; end state `may_serve` true with zero `owner_disposition` rows. `loss_cases` never drops a single generation field. Repair: independent taint witness (ledger row or taint serial outside the manifest) written before the guard clears; ordered durable steps; the sample must not edit owner readiness; field-level generation losses.
- **H2 — not usable as the normative system implementation calls.** One scratch role (`ROLES` fixed, `prepared.data[0]` binds one generation) vs three roles in §B1.1/§B2.5/§B4.5 — a type change, not a wider bound. No actor attribution: `reconcile` returns owner-tool steps beside supervisor steps as free strings. `Step.after` contains model-invented identities (`_scratch(number)`), so exact-equality checks cannot match real observations. No record codec: after JSON round-trip, `Binding` tuples become lists and `_record`'s `lru_cache` raises `TypeError`. Process-local sync flags (`file_synced`, `directory_synced`, `temporary_synced`) are treated as durable (`_registered`, `:404-406`), so an honest adapter gets a permanent hold after restart. Repair: N scratch roles and generations, actor field and operation enum, observations separated from predictions, a codec, sync facts derived from the ledger.
- **M1 — taint and proof-specificity rules untested by the exhaustive run.** Of five extra single-change mutants run through full VIA_TOOL exploration, four survived: release recheck using `Check.IMAGE` (`:607`, `:621`); `_retirement` ignoring a bound taint (`:710`); `host_ready` ignoring taint (`:785`); `_fresh_generation` adopting a tainted successor (`:877-878`). Causes: the explorer always supplies every attestation; taint occurs only in incident suffixes where no command is tried. Repair: withhold each attestation singly per continuation; explore commands after taint.
- **M2 — commands never explored from incident-suffix states.** Under `untracked`, 6,947 incident suffixes end in proceed; 3,755 lie outside the principal set and 681 can serve; one step of every command from them was accepted 3,559 times without deeper exploration. Host restarts only from boot-0 principal states, never during boot bookkeeping or twice. Process crashes are identity self-loops, so "up to two crashes including during reconciliation" adds no coverage.
- **M3 — holds without exits, contrary to D3 0.3 rows 76–77.** (a) A tainted generation not bound to the attempt (including an idle enrolled instance) holds forever: `resolved` counts only `owner_disposition` rows, writable only for the bound generation (`:788-791`, `:957-978`). (b) A directory change after a fully released attempt holds forever (`_allocation_check`, `:655-677`); no re-registration, and the Gate C exchange cannot be expressed. (c) Recorded restore events are never cleared (`:497-498`). Repair: owner-resolution and re-registration transitions; model the exchange as a slot move.
- **L1.** `_bindings` (`:382-386`) reuses a previous registration by role and filesystem without `_same_object`; masked today by `_allocation_check`.
- Robustness check without defect: whole-ledger rollback to any consistent prefix across all 21,058 untracked principal states produced no serving state outside the principal set.

## Host check findings
- **M-H1.** No provider for the independent directory-object witness 0.20 §B1.4 requires; `AllocationIdentity` (`gateb_host.py:103-108`) lacks it. Repair: `statx` `STATX_BTIME` or ext4 `FS_IOC_GETVERSION` on the descriptor, `UNKNOWN` when absent.
- **L-H2.** `_mounts` (`:281-309`) validates every mountinfo row, so one nsfs bind row (root `net:[…]`) or an unfamiliar escape makes readiness permanently `UNKNOWN`. Repair: strictly validate the descriptor's row and rows at or below its target.
- **L-H3.** `core_pattern` check tests only a leading `|` (`:506-508`); newer kernels add `@` socket core dumps. Repair: pin the kernel ABI or treat any non-file prefix as a violation.
- Verified: `EXT4_IOC_GETFSUUID` encoding and reply checks; dm/uuid forms as cryptsetup builds them; fdinfo `mnt_id`, mountinfo separator, optional fields and octal escapes (185 real rows parse); `RLIMIT_CORE` (0,0); `PR_GET_DUMPABLE`; `/sys/power/disk`; statvfs units; boot-id rechecks; `UNKNOWN` on missing inputs. Live sample: swap, hibernation, core_pattern, dumpable and core limit all VIOLATION.

## Examined and not examined
Examined: all four sources, both evidence records, 0.20, D3 0.3 rows 65, 76, 77; probes and mutants in the reviewer's scratch directory. Not examined: 0.19 and 0.15 in full; the table beyond its hash; the M2 probe under `restore_via_tool`; real cryptsetup, reboot or fsync behaviour; run logs.

## Required answers
- Material findings: H1, H2, M1–M3, M-H1 above; no agents launched.
- Realized results: suite, probes and gate evidence reviewed; envelope as above; not covered: real LUKS topology, privileged paths, three scratch roles, Gate C exchange, two host restarts.
- Variants: five single-rule model mutants (four survived), one ledger-rollback sweep, one incident-suffix command sweep, three targeted traces.
- D1/D2 tensions: no judgment relied on accepted D1/D2 authority; no search.
