# UPMS Gate B ratified package, round B1 r5: Claude delta check

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic, Opus 5.5), review subagent of the integrating session · **Subject** commit `2bc377a49efae95e3778e0bbfd7a648b67aa4af2` (B1 r5) on `upms-increment-16c-merged`, over `79518e1` (R13 r12 ratification record only). The code is by GPT-6.2 Sol (Codex).

**Independence.** Cross-family for the code. I wrote the r3/r4 delta check whose findings r5 answers, so this check is not independent of those findings. I rebuilt each check from the code and the ratified text. My mutants and probes are my own edits; I did not reuse Codex's `replay.py` or its verdicts. The integrating session (also Claude) made the commit.

**Inputs verified.** I extracted `2bc377a` with `git archive` into a private copy under `R/.dev/wip/i16c/rv5/` and confirmed its content matches the commit. The `79518e1..2bc377a` diff touches six product files, three test files, the README and the r5 report, and nothing else. I recomputed every binding hash (table at the end). I made no writes in W and no Git writes.

## Verdict

**PASS with repairs** for an owner binding of round B1 as fixture-only evidence. The repairs are record-level. No code change is needed before a binding.

- **F-RB1R34-01 is closed.** Path-only guarded entries now classify the resolved configured PGDATA, `data_dir/pg`, derived by the same function as `Config.pg_data`. With production operands on the r4 layout, all six rows (E21a, E21b, E22a–c, E33) refuse before their first effect, with the switch closed and open. G01 and W12 now witness production composition. Every per-row mutant I wrote is killed at its row in both switch states.
- **The classification fails closed.** A missing, dangling, looping, non-directory, relative or absent PGDATA or data directory refuses. A symlinked data directory, a chain of aliases, an alias of the mount root, a subdirectory of live and another allocation all classify as protected (ten probes). TOCTOU exposure is no worse than before.
- **Nothing the old operand gave is lost.** The data directory itself stays a classification operand, next to PGDATA. The backup sites keep their staging and destination operands. That half is correct but has no committed witness (F-RB1R5-02).
- **F-RB1R34-02, -03 and -04 are closed.** Scope is limited to what F-RB1R34-01 needs. SC-B1-1's holds and the empty scratch quota rows are unchanged. R13 r12 is not implemented, as expected.
- **One carried gap of the same class.** The E19 transfer rows also use a hand-fed live operand. With the production operand, that entry's own gate fails open (F-RB1R5-01, Medium). I missed this in the r3/r4 check. It is defence-in-depth only, because outer guards still refuse. A binding must record it.

## Serious Challenge (routed, narrowed)

**SC-RB1R34-1 stands in narrowed form · route to the D3 owner of the Gate B allocations layout, and to the owner-tool or host-configuration owner.**

- **Answered at D4.** The realizability prong is answered. A lawful D4 classification exists and is implemented: the entry matrix r4's "classify the exact target" (line 82), applied to the configured PGDATA. Path-only entries no longer fail open on an off-allocation data directory.
- **Still open at D3.** The layout prong stands. The ratified rules still force any admissible installed `data_dir` off every managed allocation (the r3/r4 analysis is unchanged by r5). So the instance state under `data_dir` sits outside the LUKS and quota allocations:
  - the key store `data_dir/keys/kms.json` (`config.py:126`);
  - `data_dir/objects` (`config.py:130`);
  - the local log `data_dir/log`;
  - the archive staging `data_dir/archive-staging` (`archive_ops.py:133`).

  No ratified text I found says whether this is intended. Allocations 0.42 §B1 calls live "the instance root".

**What the D3 layout owner must still decide** before the installed route opens:

1. Is an off-allocation `data_dir`, with a PGDATA alias to the pinned live root outside the quota scope, the intended installed layout? If yes, state the required protection of the key store, objects, local log and archive staging at that location. If no, amend one of the four layout rules so that `data_dir` can sit on an allocation.
2. Where does `OWNER_DIR/backup` belong? The README requires it to be private and outside the data directory. Is the E19 transfer entry's own classification required to treat it as protected (F-RB1R5-01)?
3. Record the carried constraint from the r5 report: the configured target used by path-only entries must classify as the protected allocation. Also account for a `pg_wal` symlink made by `initdb -X`, which holds quota adoption.

## Findings

**F-RB1R5-01 · Medium (record in the binding) · E19 transfer operand substituted · `tests/test_gateb_integration.py` E19 transfer row and `backup_worker.main --config` row; `tests/test_gateb_routing.py` W12 "E19 transfer parent".**

*Evidence.*
- All three witnesses pass `live/rclone.conf` (or `live/bridge-fixture.conf`). Production derives `OWNER_DIR/backup/rclone.conf` (`archive_ops.py:116`, `restore_command.py:312`).
- `backup_worker.start` and `main` classify only `dirname(config)`, through `admit(extra=..., require_existing=True)`.
- Probe P11 sets up a fixture `OWNER_DIR/backup` off the allocation and closes the switch. `backup_worker.start` then reaches its first effect (`_start`).
- r5 changed the routing operand from `cfg.data_dir + "/rclone.conf"` to `live/rclone.conf`. The value is the same live path as before, so this is not new masking. The integration rows have used the live operand since at least `5020009`.

*Consequence.* Defence-in-depth loss of the same class as F-RB1R34-01, on one launch row. The outer guards still refuse in the same matrices: E17 archive run is cfg-classified LAUNCH, and the restore work is admitted. Any binding that cites the E19 transfer rows as evidence for that entry's own gate cites a hand-fed operand.

*Repair.*
- For this binding: mark the E19 transfer rows "operand substituted" and record this finding as open.
- Product, later: give the worker a production-derived classification operand. For example, the daemon could pass the instance data directory so that the worker classifies by its PGDATA. Or the D3 decision 2 above could place `OWNER_DIR/backup` on an allocation.

**F-RB1R5-02 · Low · the data-directory operand is unwitnessed · `gateb_entry.route`, `targets += (data_dir,)`.** My K6b replaces the data-directory operand with the unresolved PGDATA name. It survives the committed routing witnesses and G01/W12 in both switch states. My probe P4 kills it: P4 sets up a data directory inside an allocation with a distinct, unmanaged PGDATA. The product behaviour is correct. The old `paths=(data_dir,)` classification is preserved, but no committed test would notice its loss. *Repair:* add the P4 case, in both its direct and its aliased form, to `test_path_only_entry_classifies_the_configured_pgdata`.

**F-RB1R5-03 · Low · pin consistency unwitnessed · `gateb_entry._path_device`.** My K3 drops the re-resolve and `samestat` check after the `O_PATH` open, keeping only the `S_ISLNK` test. It survives every witness and probe. The gap is not new, because the check was also unwitnessed in the non-directory form. The consequence is small: the device classification reads the pinned descriptor, and the lexical check can only add "managed". *Repair (optional):* a double that swaps the alias between `resolve` and `open`.

**F-RB1R5-04 · Low · four changed sites have no enrolled witness.**
- The sites: `keys.complete_destructions`, `keys.destroy_retired`, `backup.Writer._remove_claimed` and `backup.Writer.run`. Each now passes `data_dir=`, but no Gate B test calls them directly.
- They share the decorator path that G01/W12 exercise, and outer guards cover them (`recover`, archive run, daemon scheduling).
- The gap is not new. Record it, or add them to the routing W12 matrix.

**F-RB1R5-05 · Low · binding table · r5 report, row `workplans/README.md`.**
- The report gives `d55e3305…` as the r5 value. The committed README at `2bc377a` hashes to `c415ee3486eaedbb1ce564be22ea549964022f7309bb3cb628b24e26d64baed2`.
- The cause: the commit also adds the R13 r12 ratification row, which the commit message notes.
- Every source and test hash in the report matches the commit. The report is frozen, so the binding must use the recomputed value.

**F-RB1R5-06 · Info · mutant notes.**
- *K4 is equivalent at every current call site.* K4 lets a `None` data directory skip classification. But with no other operand, the empty target list refuses `target_allocation_unproved`. The backup writer cannot hold `None`.
- *K5's kill is weaker than it looks.* K5 drops the same-PGDATA check for inherited endpoint acquisitions. The routing nested case kills it with an `AttributeError` in the serving double (`socket` missing), and only after admission had passed `_require_configured_live`. So the kill is real, but a complete serving double would turn it into a refusal-reason oracle.

**Carried, unchanged.**
- SC-B1-1 answered at the normative level by R13 r12. Implementation closure waits for a bound implementation, and the scratch quota rows stay empty.
- F-RB1R2-03.
- The custody aggregate project.
- Installed setup and open.
- Formatter and dependency qualification.
- Kernel-backed quota and geometry witnesses.
- Later-root reuse.
- F-RB1-08.
- The B2 items.

## Checks

**1. F-RB1R34-01, production operands.**
- *Construction.* The daemon builds `Committer(..., data_dir=cfg.data_dir)` (`daemon.py:139`). `purge.Controller` takes `logged.committer`. The archive writer comes from `ArchiveOperations.writer`, with `data_dir=cfg.data_dir` and `staging_root=cfg.data_dir/archive-staging` (`archive_ops.py:127–136`).
- *Integration fixture.* r5's integration fixture uses that factory and a committer double with `data_dir=cfg.data_dir`. Its `internal` attribute is a first-effect sentinel, so E22b no longer errors on the double. These are the production operands that my r3/r4 v1 probe restored. On `2bc377a` the committed G01 and W12 are that probe.
- *Result.* Both pass (2 tests, 151.9 s): the six rows refuse with `gate_b_enablement_closed` when closed, and with `directory_continuity_unproved` or `protected_transaction_held_by_b0d` when open. The calls set stays empty, and the host records and manifest are unchanged.
- *Codex's M0, replayed as my K1.* The route computes PGDATA but passes `pg_data=None` to the classifier. All six rows then reach their effect in both G01 and W12 (12 row failures plus both terminal `{'effect'}` checks), and in the routing W12 matrix. That is the r3/r4 v1 result, reproduced on r5's product minus the fix.

**2. Fail-closed classification.** I read the code:
- `guarded` maps a `None` data directory to `""`.
- `route` refuses a relative one.
- `_path_device(directory=True)` resolves strictly (`FileNotFoundError`, or `RuntimeError`/`OSError` on a loop), opens with `O_PATH|O_NOFOLLOW|O_DIRECTORY`, and re-checks the resolved path and the visible `stat` against the descriptor.
- Every exception class involved maps to `target_allocation_unproved` in `route`.
- Classification is "managed" if the lexical or resolved PGDATA is under a slot, or if the pinned descriptor's device is one of the observed protected devices. An unready observation refuses.
- The committed routing test covers the dangling, loop, relative, `None`, missing-`pg` and regular-file cases.

My probes on `2bc377a` all pass:

| Probe | Case | Result |
|---|---|---|
| P1 | data directory is a symlink to a directory whose `pg` aliases live | `gate_b_enablement_closed` |
| P2 | two-hop alias chain to live | closed |
| P3 | `pg` aliases a subdirectory of live | closed |
| P4 | data directory inside stage, distinct unmanaged `pg` (direct and aliased) | closed |
| P5 | `..` in the data directory | closed |
| P6 | switch open, no serving scope | `recovery_copy_namespace_exclusion_unproved` |
| P7 | switch open, serving scope at a different data directory | same refusal (no borrowing) |
| P8 | distinct unmanaged `pg`, both switch states | effect (correct unmanaged route) |
| P9 | `pg` aliases custody | closed |
| P10 | `pg` reaches live through an alias of the mount root | closed |

*Symlink redirection.* An alias cannot move classification off the protected allocation. The resolved path and the pinned descriptor's device both see through every alias, and the lexical name can only add "managed".

*TOCTOU.* The PGDATA descriptor is held through the effect, in the route's `ExitStack`. The effects of these entries are database transactions to the cluster and files under the data directory; none goes through the alias. Re-pointing the alias after the pin changes neither the effect target nor, with the switch open, the `_require_configured_live` comparison of `cfg.pg_data` with the pinned live root. This is no worse than the old non-strict data-directory pin.

*Endpoint borrowing.* Endpoint borrowing now matches on the data directory alone, no longer on staging or destination paths. It also requires `samefile(pg_data, serving.pg_data)`. This is stricter than before.

**3. Every guarded call site in `src/`.**
- `git grep gateb_entry.guarded` finds 29 decorated sites.
- *Path-only sites.* Ten have no `cfg`, and all ten now pass `data_dir=`: `deletion.finish`; `purge.Controller.tick`; `keys.rotate_scope_key`, `destroy_scope_key`, `reclaim_scope_wrappers`, `complete_destructions` and `destroy_retired`; and `backup.Writer._remove_claimed`, `recover` and `run`.
- *Other sites.* `physical_restore.run` and `restore_command._remove_stage` pass `paths=` together with a `cfg`, so `_targets` already includes `cfg.data_dir` and `cfg.pg_data`.
- *Result.* No guarded site still classifies the raw data directory alone. The only remaining path-only admission outside the decorator is `backup_worker.start`/`main` (F-RB1R5-01).
- *Committers without a data directory.* A committer built without `data_dir` still refuses on an enrolled host, as before. This applies to `restore.py:684` and `daemon.py:2578`.

**4. Tests and mutants.**
- *Routing W12.* The matrix keeps its loop, its `_hold("gate_b_enablement_closed", ...)` oracle and its no-change check of the marker, manifest and ledger. Only the operands changed: an external `pg` alias, a production writer factory and a committer with an `internal` sentinel. The r5a-to-r5b lineage is as Codex reports: r5a's routing W12 used `data_dir = live` without `live/pg`, which r5 now correctly refuses with a different reason. The integration G01/W12 assertion expressions are unchanged.
- *Enablement G02.* Passes (12.6 s). It now reboots, asserts the new boot stays `booting` and requires the ordinary hold (F-RB1R34-03).
- *Routing module.* All 37 tests pass (49.8 s).

My mutants, each a single edit fixed before any run. The routing witnesses are `test_path_only_entry_classifies_the_configured_pgdata` and the W12 matrix. "Integration" means G01 plus W12.

| ID | Edit | Routing witnesses | Integration | My probes |
|---|---|---|---|---|
| K1 | Codex M0: PGDATA not passed to `_classify` | KILLED (6 rows + alias case) | KILLED, both switch states, six rows | kills P1–3, 5–7, 9, 10 |
| K2 | classify the alias name itself (`lstat` device), not its target | KILLED (same rows) | not run (same mechanism as K1) | same as K1 |
| K3 | drop re-resolve/`samestat` pin check | survived | not run | survived (F-RB1R5-03) |
| K4 | `None` data directory skips classification | survived: equivalent (F-RB1R5-06) | not run | survived |
| K5 | drop same-PGDATA check on inherited acquisitions | KILLED (nested case, via `AttributeError`) | not run | survived |
| K6 | drop the data-directory operand | KILLED by reason only: fail-closed `target_allocation_unproved` | not run | — |
| K6b | replace the data-directory operand with the unresolved PGDATA name | survived | survived | P4 kills (F-RB1R5-02) |
| K7 | `backup.Writer.recover` loses `data_dir=` | KILLED (E33) | KILLED (E33, both states) | — |
| K8 | `deletion.finish` classifies `data_dir/log` | KILLED (E21) | KILLED (E21a, both) | — |
| K9 | `keys.rotate_scope_key` classifies `data_dir` and `data_dir/keys` | KILLED (E22 rotation) | KILLED (E22a, both) | — |
| K10 | `purge.Controller.tick` reverts to `paths=(data_dir,)` | KILLED (E21 purge) | KILLED (E21b, both) | — |

Every killing mutant failed only at its intended rows.

**5. F-RB1R34-02..04 and scope.**
- *F-02.* The r5 report states both halves of the installed-layout constraint and the `initdb -X` `pg_wal` case, for the named owner. Closed as a record. The owner decision is still open (SC above).
- *F-03.* Closed (check 4).
- *F-04.* Closed: the r5 report records `b948b72a0a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48`.
- *Product scope.*
  - `gateb_entry` (classification and route), plus `config.pg_data_path`, a single derivation that `Config.pg_data` now uses.
  - Operand-only decorator edits in `backup`, `deletion`, `keys` and `purge`.
  - Nothing else.
- *Unchanged since the r3/r4 check.* `gateb_storage.py` (`37a041c2…`), `gateb_project_quota.py` (`2b0080dd…`) and `ops-draft/upms-luks.sh` (`6a0fe107…`), with their pins.
- *SC-B1-1.* `validate_projects` still expects `{}` for scratch roles. Its holds are kept. R13 r12 is not implemented, as expected.

## Tests run

Every run used:
- `nice -n 19`, with load 3.6–4.9 on 32 cores while another suite was running;
- `PYTHONPATH=src:.` and `PYTHONDONTWRITEBYTECODE=1`;
- `UPMS_PG_BIN` = `R/.dev/env/bin` (PostgreSQL 16.15);
- private copies of `2bc377a` (mutants as hard-linked copies, with each edited file unlinked before writing).

| Run | Tests | Result | Seconds |
|---|---:|---|---:|
| `tests.test_gateb_routing` (whole module) | 37 | OK | 49.8 |
| integration G01 + W12 | 2 | OK | 151.9 |
| enablement G02 | 1 | OK | 12.6 |
| probes P1–P10 | 10 | OK (see note) | 0.7 |
| probe P11 (E19 transfer, production operand) | 1 | effect reached (F-RB1R5-01) | 0.4 |
| K1–K10, K6b: routing witnesses | 2 each | see table | < 1 each |
| K1–K10, K6b: probes | 10 each | see table | < 1 each |
| K1, K6b, K7–K10: integration G01 + W12 | 2 each | see table | 150–154 each |

*Notes.*
- My first P1–P10 run failed P10 on my own fixture error: live is `mounts/instance/live`, not `mounts/live`. With the path fixed, P10 passes. The failing run had refused fail-closed (`target_allocation_unproved`).
- My first launch of the base routing and integration runs was detached from the tool shell and was killed when that shell exited. I removed the four runtime folders it left in the sandbox temporary root and reran both through the tool's background mode.
- No `upmspg*` folders were created under `/tmp`.
- I did not rerun the full integration (33), owner (72), storage (48) or the five service modules. For those I rely on Codex's r5 logs on the same bytes.

**Evidence kept.** `R/.dev/wip/i16c/rv5/` keeps the following; the private source and mutant copies are deleted.
- `mutate.py` (SHA-256 `58b8e159…`): the mutant edits.
- `probe_rv5.py` (`c1fa9781…`): P1–P11.
- `run.sh`.
- `logs/`: every transcript and exit file.

## Binding hashes (recomputed from `2bc377a`)

| Path | `2bc377a` |
|---|---|
| `src/upms/backup.py` | `006ac51a39e2df3feceb342070998c7ab5c80fcfc95862d34ac4a6aa4473b1a4` |
| `src/upms/config.py` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| `src/upms/deletion.py` | `ea268b98bd187964921a8e93fac589d4c2e5baddb79a7b51407292363955fcbb` |
| `src/upms/gateb_entry.py` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| `src/upms/keys.py` | `c340865561b4c6d6fdbdcc075643da89fbf64960e775cd3913cc2a91ebb8f87e` |
| `src/upms/purge.py` | `fcfa6d3003d1cc52c55b5642cf2558156ea89a9a089915a1c0503432c43a8ae7` |
| `tests/test_gateb_enablement.py` | `1986d504c1aa2dd9937527dc8d065d40ed70b6aba9da78fa073f2f7e318efa9d` |
| `tests/test_gateb_integration.py` | `b3b718d591e781c51607f652c1800c99cb91b7b859c9a6b721159250b79b2bfb` |
| `tests/test_gateb_routing.py` | `8665f0d47376b11b8a1c68652f2dfce873f72fcb07d2dd92781e866b421e5fc9` |
| `workplans/README.md` | `c415ee3486eaedbb1ce564be22ea549964022f7309bb3cb628b24e26d64baed2` (report: `d55e3305…`, F-RB1R5-05) |
| B1 r5 report | `f7a53e7a1b3319e73f45c4736ae35238c555b146146c0f4a95758fbd0b801588` |
| `src/upms/gateb_project_quota.py` (unchanged) | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` |
| `src/upms/gateb_storage.py` (unchanged) | `37a041c211b03afe8ba225532a2682f4a4f11a1bff53dcf459f7ac288ec1b24d` |
| `ops-draft/upms-luks.sh` (unchanged) | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` |

Codex's report matches every source and test row.

## Readiness for an owner binding

**Ready for a fixture-only binding of round B1 at `2bc377a`.** This means `5020009` (r3), `b466edb` (r4) and `2bc377a` (r5) as one round, on these conditions:
- Bind the hashes above, with the README value recomputed (F-RB1R5-05).
- Record F-RB1R5-01 as open and mark the E19 transfer rows "operand substituted".
- Carry F-RB1R5-02 to -04 as Low test repairs for the next round that touches `gateb_entry`.
- SC-B1-1: R13 r12 is ratified, but its scratch implementation is pending. The scratch quota rows stay empty and the R13 holds stay.
- SC-RB1R34-1 (narrowed) goes to the D3 layout owner, with the three decisions above, before the installed route opens.
- Installed setup and open stay held. This binding grants no installed authority.

## Appendix

**Null envelope.** I examined:
- the full `79518e1..2bc377a` diff;
- `gateb_entry` `guarded`, `admit`, `route`, `_classify`, `_path_device`, `_targets`, `endpoint_locks_for` and `_require_configured_live`;
- every `gateb_entry.guarded` site in `src/`;
- production construction in `daemon.py:139`, `archive_ops.py:116,127–136` and `backup.Writer.__init__`;
- `config.py`'s data-directory paths;
- `backup_worker.start` and `main`;
- the G01/W12 integration and routing matrices, and the enablement G02;
- entry matrix r4, line 82, and rows E21, E22 and E33;
- the R13 r12 ratification's "Not covered" clause;
- Codex's r5 report, findings and command list.

I did not examine:
- the full integration, owner, storage and service modules in my own runs;
- Codex's per-mutant logs;
- real kernel, ext4 or LUKS behaviour, and installed paths;
- whether `OWNER_DIR` sits on an allocation in any intended installed layout (no ratified text found);
- the R13 r12 text itself, beyond the ratification record.

**Materiality basis.**
- Entry matrix r4, line 82, and rows E21, E22 and E33.
- The B1 brief's no-weakened-oracle rule.
- Owner-tool r4 adoption holds.
- AGENTS.md's challenge rule.

**Variants.** I evaluated eleven mutants of my own: K1–K10 and K6b.
- K6b was added after seeing that K6 is killed only by its fail-closed reason, so that the data-directory operand could be tested in isolation.
- K8's first form failed to parse and was rewritten to the same semantic edit before any run.
- I ran eleven probes (P1–P11). P4 and P11 were designed after I read the code. P11 was designed after I noticed the E19 operand.
- One probe run was repeated after I fixed my own path error in P10.
- There is no held-out data.
- Codex's lineage (r5a/r5b, M0–M6) is recorded in its findings and is not counted here.

**Commands.** On W (read-only): `git show`, `git diff`, `git grep`, `git archive` and `sha256sum`. Plus the runs above. I ran no owner tool against the host, and no `sudo`, `mount`, `mkfs`, `losetup`, `cryptsetup`, `tune2fs`, `chattr` or `setquota`.
