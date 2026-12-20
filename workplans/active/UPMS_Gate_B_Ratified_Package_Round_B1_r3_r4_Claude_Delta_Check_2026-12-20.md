# UPMS Gate B ratified package, round B1 r3 and r4: Claude delta check

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude (Anthropic, Opus 5.5), review subagent of the integrating session · **Subject** commits `502000907f884df919681f58f3dba400ae973f6d` (B1 r3) and `b466edb93813daa8c6cdc7c8c72df5a521d29a77` (B1 r4) on `upms-increment-16c-merged`, over `0248db8` (prior delta check) and `f88ccc0` (R13 records only). The code is by GPT-6.2 Sol (Codex).

**Independence.** Cross-family for the code. I wrote the prior delta check whose findings this round answers, so this check is not independent of those findings. I rebuilt each check from the code and the ratified text. My mutants are my own edits, written in different forms from Codex's `replay.py`. I did not reuse Codex's replay script or its verdicts. The integrating session (also Claude) made the commits.

**Inputs verified.** I extracted `b466edb` with `git archive` into a private copy under `R/.dev/wip/i16c/`. I recomputed every binding hash from the commits (table at the end). Between `0248db8` and `b466edb` the `ops-draft`, `src` and `tests` changes touch exactly six files. `f88ccc0` adds R13 documents and a README row only. I made no writes in W and no Git writes.

## Verdict

**NO-PASS for an owner binding at `b466edb` as it stands.** The block is narrow. It is one finding, F-RB1R34-01, in the r4 integration fixture.

- **B1 r3 passes.** The symlink refusal is correct. It does not over-reach, and its comment is accurate. All eleven F-RB1R2-01 negatives kill independent forms of their guard edits. No switch hides another guard. F-RB1R2-01 and F-RB1R2-02 are closed.
- **The r4 enablement change passes.** G02, G04 and W01 now reach their intended oracles. The new in-scope alias negative kills a reversion of the refusal.
- **The r4 integration change does not pass.** Codex says the assertion expressions are unchanged, and that is true. But the operands of six path-only entry rows changed. Before r4 they came from the configuration, as production derives them. Now each is the live path, written into the test by hand. I put the production operand back on the r4 layout. All six rows then fail: five reach their first effect, and E22b errors on the committer double. This holds with the switch closed and with it open. So the r4 layout hides a product gap rather than fixing a fixture error.

The repair needs a small D4 product change, or a D3 layout decision. A test edit alone cannot close it (see F-RB1R34-01). SC-B1-1 stays open. Its holds are unchanged.

## Serious Challenge (routed, conditional)

**SC-RB1R34-1 · installed layout realizability · route to the D3 owner of the Gate B allocations layout, and to the owner-tool or host-configuration owner.** Five rules now bind the installed layout:

1. The configuration derives PGDATA as `data_dir/pg` (`config.py:134`).
2. Admission requires PGDATA to be the owner-pinned live root (`gateb_entry._require_configured_live`).
3. B1 r3 holds any symlink in the live, stage or custody quota scope.
4. The owner tool holds unaccounted content at the instance mount root.
5. Path-only guarded entries classify only `committer.data_dir` (`keys.py:80,234,299,328`, `deletion.py:737`, `purge.py:380`; the backup writer uses `staging_root`).

With rules 1–4, I found no installed `data_dir` that both lies on the managed allocation and resolves `data_dir/pg` to the live root:

- `data_dir` = live needs `pg -> .`, which rule 3 now holds.
- `data_dir` = instance root needs a `pg` entry there. Rule 4 holds that: in my v2 probe, `authorize` failed with `held: unaccounted setup root content: instance`.
- `data_dir` in stage or custody needs a symlink in a quota scope, which rule 3 holds.

So any admissible layout puts `data_dir` off the allocation. Rule 5 then makes the per-entry B-0d refusals of E21a, E21b, E22a–c and E33 fail open. 0.42 §B1 also calls live "the instance root". The location of `data_dir`'s keys, objects, log and staging relative to the allocations is not stated in any ratified text I found.

This is a challenge only if no lawful D4 repair exists. One exists in principle: classify path-only entries by the resolved configured PGDATA, or by the serving configuration's targets. It would be lawful under the entry matrix's "classify the exact target" (B-0c D3 entry matrix r4, line 82). The D3 owner should still state the intended installed relation between `data_dir` and the live role before the installed route opens.

## Findings

**F-RB1R34-01 · High (for the binding) · D4 entry classification, masked by the fixture · `tests/test_gateb_integration.py:89-90,1016,1023`; `src/upms/gateb_entry.py` `_classify`/`guarded`.**
*Evidence.*
- r4 moves the default `data_dir` to the mount tree's parent, `root/mnt`, with `pg -> live`. That directory is not under any allocation slot and not on a managed device.
- r4 then changes the path-only operands of G01 and W12 from production's `committer.data_dir = cfg.data_dir` and `writer.staging_root = cfg.data_dir` to the live path.
- On my private copy of `b466edb` I put back only those two operands (variant v1). Both matrix tests then fail: 12 failures and 2 errors in 141.7 s. E21a, E21b, E22a, E22c and E33 reach "reached a refused entry's effect". E22b reaches the committer double (`no attribute 'internal'`). Both switch states fail.
- At `5020009` the default layout was `data_dir = live`. There the same rows passed with production operands (Codex's r3 integration log, 33 OK).
- Codex's own first r4 revision hit the same failure. Its report reads that failure as fixture targeting ("had moved outside the allocation"). It did not read it as the product classifying the configured target as unmanaged.
- The second and third revisions then adjusted the layout until the substituted operand also inherited endpoint locks. Endpoint containment is not a constraint in production: there, `committer.data_dir` equals `serving.data_dir`.

*Rule.* Entry matrix r4, line 82: "Classify the exact target and transaction before its first effect". The E21, E22 and E33 rows require refusal before execution. The B1 brief requires that no test oracle be weakened. AGENTS.md says to raise a challenge "instead of patching around it".

*Consequence.* The G01 and W12 path-only rows no longer witness production composition. In the only layout the fixture now builds, six guarded entries pass their own gate. Outer daemon and worker guards (E05, E17, E20) still refuse in the same matrix, so this is a defence-in-depth loss, not an open serving path. But any binding that cites these rows as entry-matrix evidence would be citing a hand-fed operand.

*Fix, either of:*
- (a) A D4 change. Path-only guarded entries also classify the resolved `os.path.join(data_dir, "pg")`, or an equivalent configured-target rule. Then put the production operands back in G01 and W12 on the external-alias layout, and add a negative that fails if the classification ignores the alias.
- (b) A D3 or owner decision on a layout that puts `data_dir` on the allocation without a quota-scope alias, with the fixture rebuilt to match.

Until either lands, a binding should exclude the r4 integration file, or bind it with this finding recorded as open and the six rows marked "operand substituted".

**F-RB1R34-02 · Medium · installed-layout constraint incomplete · B1 r3 report §"Installed-layout constraint"; B1 r4 report header.** The recorded constraint is only "PGDATA alias outside the live quota scope". Neither code nor authority records it. It is recorded in the two implementation reports, and both name the owner-tool or host-configuration owner, which F-RB1R2-02 asked for. Followed alone, it allows the r4 fixture's layout, which fails open as F-RB1R34-01 shows. The carried constraint needs a second half: the configured target used by path-only entries must classify as the protected allocation. An installed PGDATA with symlinked `pg_wal` (`initdb -X`) or tablespace links would also hold under the new refusal. Capacity r6 already holds external tablespaces. Record the `pg_wal` case for the same owner.

**F-RB1R34-03 · Low · `tests/test_gateb_enablement.py:100-103`.** The new negative checks only the exit status and the reason substring. It does not show that the hold leaves boot state unready, or that ordinary admission still refuses after it. G02's positive sibling asserts both. Add `assertNotEqual(owner.read().boot_state[1], "ready")`, or the equivalent store comparison.

**F-RB1R34-04 · Low · binding table typo · B1 r4 report, SHA-256 bindings, row `tests/test_gateb_enablement.py`.** The "Committed r3" value is 62 hex characters: `b948b72a0a99d244…`. The committed file hashes to `b948b72a0a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48`, so one `0a` is missing. The report is frozen, so the binding record must use the recomputed value below.

**F-RB1R34-05 · Info · process.**
- `5020009` alone fails `tests.test_gateb_enablement`. The commit message says so, and r4 repairs it. Bind `b466edb` or a successor, never `5020009` alone.
- Codex's r3 findings report that it opened a skill file under `~/.codex`, against the brief's directory restriction, and then switched to the repository copy.
- Evidence directories were created through file-only escalated approvals, by chunk IDs `44997b` and `acd67c`.
- None of these changes results. They are recorded for the binding's provenance.

**Carried, unchanged.** F-RB1R2-03: N02 and N03 are a defensive branch. The rest of the prior check's carried list stands: custody aggregate project, installed formatter and dependency qualification, kernel-backed quota and geometry witnesses, later-root reuse, F-RB1-08 and the B2 items.

## Checks

**1. F-RB1R2-01 negatives.** I wrote 13 owner-tool and reader edits of my own. Each ran against the targeted test method on a fresh copy, with the pin digest refreshed for edits to pinned modules.

| ID | Guard (prior N-edit) | My edit | Witness row that failed | Result |
|---|---|---|---|---|
| C05 | block size (N05) | `== "4096"` → `!= ""` | `wrong-block-size`: setup exits 0 | KILLED |
| C06 | block count (N06) | equality → tolerance ±1 | `wrong-block-count`: refused later, wrong reason ("superblock geometry differs from mounted geometry") | KILLED |
| C07 | closed feature set (N07) | superset accepted, but `needs_recovery` still refused | `extra-ext4-feature` alone: setup exits 0 | KILLED |
| C08 | `needs_recovery` before mount (N08) | strip unconditionally | `needs-recovery-at-format`: setup exits 0 | KILLED |
| C09 | mapping sector size (N09) | drop the field from the comparison | `wrong-mapping-sector-size`: setup exits 0 | KILLED |
| C10 | mapping length (N10) | echo the observed size | `wrong-mapping-length`: setup exits 0 | KILLED |
| C13 | geometry > 0 (N13) | `<= 0` → `< 0` | `geometry=[0, …]`: no HostUnknown | KILLED |
| C14 | used inodes > 0 (N14) | `0 <` → `0 <=` | `used_inodes=0` | KILLED |
| C15 | project root inode (N15) | drop `inode <= 0` | `inode=0` | KILLED |
| C16 | record root inode (N16) | `<= 0` → `< 0` | `root_inode=0` | KILLED |
| C23 | formatter path (N23) | drop the conjunct | `field='binary'`: setup exits 0 | KILLED |
| C23s | formatter path | `endswith("mke2fs")` | `field='binary'` (`/fixture/other-mke2fs`) | KILLED |
| C23p | formatter path | `startswith("/")` | `field='binary'` | KILLED |

All 13 failed only at the intended row. Codex's r3 replay used a single superset edit for N07 and accepted two failing rows. C07 shows that `extra-ext4-feature` alone kills the closed-set guard. So the feature switch does not depend on the `needs_recovery` row.

*Breadth.* Each kill except C06 came from the mutant setup succeeding outright. So for those switches no other guard catches the injected fault: each switch is specific to its guard. C06 is the one case where a later guard (the record's superblock cross-check, after mount) also catches the fault. The test still kills C06, because it requires the specific reason before mount.

The shim's default outputs keep their values. `sector_size=512` and `block_size=4096` are the old literals, and the feature line is unchanged. So the switches cannot change the positive paths.

**2. Symlink refusal.**
- *Correct.* `check_descendants` classifies by `lstat` and refuses `S_IFLNK` before any open or ioctl, with `held: symlink in project quota scope`. My quota mutants all fail their tests:
  - Q01 restores the "." `O_PATH` route: raw EBADF.
  - Q02 removes the refusal: "unsupported project descendant".
  - Q03 refuses only at depth 0: the nested `external-symlink` row fails.
  - Q04 skips "." aliases: no refusal.
  - Q01 also fails the new enablement negative (`[Errno 9] Bad file descriptor`).
- *Comment.* Accurate. On Linux, `O_NOFOLLOW` without `O_PATH` gives `ELOOP` on a symlink, and `FS_IOC_FSGETXATTR` on an `O_PATH` descriptor fails with `EBADF`. The quota double models the latter (`test_kernel_stub_refuses_ioctl_on_path_descriptor` keeps it).
- *Over-reach.* None found. Owner-tool r4 §2 (adoption) says to "Hold on unknown paths, a second mount, unsupported aliases". No ratified text I found names a symlink that must pass inside a live, stage or custody project scope. Capacity r6 "allowed aliases" applies to the payload namespace walk, not to the quota walk. The refusal fails closed.
- *Pin.* `QUOTA_SHA256` in the owner tool equals the committed module's hash, `2b0080dd…`. The owner-tool diff is that one line.
- *Installed-layout constraint.* Recorded in the reports for the named owner, but incomplete (F-RB1R34-02).

**3. r4 oracles.**
- *Assertion expressions.* `grep` over assert, `hold(`, `status=` and `reason=` lines finds them identical between `5020009` and `b466edb` in both files, apart from the new test. Codex's claim holds literally.
- *Path-only probes.* E21a, E21b and E22a–c take `committer.data_dir` and E33 takes `writer.staging_root`. All now equal `str(self.live)`, the protected live path. At r3 they reached the same path through `cfg.data_dir`, because `data_dir` was live. So the probes do target the protected live path. But they no longer use production's derivation. F-RB1R34-01 shows why that matters.
- *Other moved operands.* The retargeting tests (W24 and the E23 PGDATA pin) swap `cfg.pg_data` between stage and live. They keep their reasons and still exercise `_require_configured_live`. The recreated-live helper drops its in-scope alias. The external alias resolves to the replacement directory, so the inode and continuity checks hold.
- *First two revisions.* Understood in mechanism, but not in consequence. Revision 1's failure was a true positive for the product's classification under an off-allocation `data_dir`. Revisions 2 and 3 fitted the layout to the substituted operand. Endpoint containment, which revision 3 satisfies, is not a production constraint, because production operands equal `serving.data_dir`.

**4. Scope.**
- *Product change.* Exactly one: `gateb_project_quota.py`, plus its pin in `upms-luks.sh`.
- *Unchanged since the prior check.* `gateb_storage.py` (`37a041c2…`) and the quota stub (`cdf4d7ec…`). `gateb_host.py`, `gateb_entry.py`, `gateb_policy.py`, `gateb_owner_records.py` and `gateb_protocol.py` have no diff.
- *SC-B1-1.* `validate_projects` still expects `{}` for scratch roles. The owner tool's scratch handling is untouched, so the holds are kept.
- *Test changes.* Limited to `test_gateb_owner.py` (shim switches), `test_gateb_storage.py`, `test_gateb_enablement.py` and `test_gateb_integration.py`.

## Tests run

Every run used `nice -n 19`, `PYTHONPATH=src:.`, `PYTHONDONTWRITEBYTECODE=1` and `UPMS_PG_BIN` = `R/.dev/env/bin` (PostgreSQL 16.15), on private copies of `b466edb`. Load average was 3–4 on 32 cores. Another suite was running.

| Run | Tree | Tests | Result | Seconds |
|---|---|---:|---|---:|
| targeted witnesses (7 methods) | `b466edb` | 7 | OK | 11.9 |
| `tests.test_gateb_storage` | `b466edb` | 48 | OK | 59.9 |
| `tests.test_gateb_enablement` | `b466edb` | 13 | OK | 202.3 |
| integration focus: G01, W12, W14, W14c, W24, E23 pin, W04j, SC1 | `b466edb` | 8 | OK (with the r4 substituted operands) | 1,028.1 |
| 13 owner/reader mutants (C05–C23p) | mutant copies | 1 each | all KILLED | 2.5–9.1 each |
| 4 quota mutants (Q01–Q04) | mutant copies | 1–2 each | all KILLED | < 0.1 each |
| Q01 against the new enablement negative | mutant copy | 1 | KILLED (EBADF) | 12.2 |
| v1: production operands on the r4 layout, G01 and W12 | probe copy | 2 | FAILED (12 failures, 2 errors) | 141.7 |
| v2: `data_dir` = instance mount root, production operands, G01 and W12 | probe copy | 2 | FAILED at `authorize`: unaccounted setup root content | 4.0 |

I did not rerun `tests.test_gateb_owner` (72 tests) or the full `tests.test_gateb_integration` (33 tests). For those I rely on Codex's r4 logs on the same bytes: owner 72 OK, integration 33 OK. My first v1/v2 attempt copied only `src`, `ops-draft` and `tests`, and failed on import of a symlinked tool module. I discarded it and reran on full copies. No `upmspg*` folders were created under `/tmp`. Runtime directories used the sandbox temporary root. Ten older `upms-host-*` runtime folders there predate my runs (02:23 to 13:47), so I left them alone.

**Evidence kept.** `R/.dev/wip/i16c/rv34/` holds the following. The private source copies are deleted.
- `mutate.py`: my mutant edits, SHA-256 `c5fd0693…`.
- `mut/*.log`: per-mutant transcripts. `Q01.log` holds the later enablement run, which overwrote the storage run's log. Both verdicts are in the table above.
- `logs/`: baseline transcripts, plus `v1.diff` and `v2.diff`, the exact probe edits.

## Binding hashes (recomputed from the commits)

| Path | `5020009` | `b466edb` |
|---|---|---|
| `ops-draft/upms-luks.sh` | `6a0fe10799b6c65922fb72685ff4f3705db7e407a6c6f717f3ffa2b8eec30c7e` | same |
| `src/upms/gateb_project_quota.py` | `2b0080ddf42f227b82582ef0bcfccbd2960d9829ceb55b2e644becbffbc7158f` | same |
| `tests/test_gateb_owner.py` | `d4e40d8682d8c511ff95549705e8d12095ef5ef342d578f101a7a53423341266` | same |
| `tests/test_gateb_storage.py` | `945b785358eaddfe95a02800d285eb4799c14e237cfb9debb1897329dd741a7d` | same |
| `tests/test_gateb_enablement.py` | `b948b72a0a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48` | `9186fef114036ef1a956f0db3d4947c790489c15daa8718b66c5df7458299695` |
| `tests/test_gateb_integration.py` | `b3cdbf84efd00237e72dfc68832f74631a54eee46feee9f9287df64cd90fe3d3` | `c6171dfadf3f38011fbf9aa1282873c42a94bcaff864abe729307d77f0f5f640` |
| `workplans/README.md` | `238383ccfe4bdc0f6555bc91eba452aa09b1d8528c2c12a0934cca0f6075534f` | `13e9373349b1da1f5789be63e8dd3148bc0439785169a848cbc3cd21f9b80803` |
| B1 r3 report | `d3585d7846f384593e3d8b0500e9b20c976f5a040325366217c54f68a54ac375` | same |
| B1 r4 report | absent | `b464c6f7d9167f6500008d0787b1307ac5c5ef27d8fefe8a427dc76d0f391f61` |

All of these match Codex's tables except the one r4 typo (F-RB1R34-04).

## Readiness for an owner binding

**Not ready at `b466edb`** for a binding that includes the r4 integration file as entry-matrix evidence. Two routes are open:

- **Preferred.** One more implementation round lands F-RB1R34-01 fix (a): a small `gateb_entry` change, the production operands restored in G01 and W12, and a classification negative. It also fixes F-RB1R34-03 and carries the completed constraint (F-RB1R34-02). A delta check on `test_gateb_integration` G01 and W12, plus the new negative and `test_gateb_routing`, would then be enough.
- **Alternative, owner's choice.** A fixture-only binding of `5020009`'s product and storage and owner test bytes, with `b466edb`'s enablement file. The r4 integration file would be bound only with F-RB1R34-01 recorded as open and the six rows marked operand-substituted. That is narrower evidence than Round A had for those rows.

Either way:
- SC-B1-1 stays open, with scratch quota rows empty.
- Installed setup and open stay held.
- SC-RB1R34-1 goes to the D3 layout owner before the installed route opens.
- The binding uses the hashes above.

## Appendix

**Null envelope.** I examined:
- the full `0248db8..b466edb` code and test diff;
- the quota descendant walk;
- the owner tool's `qualify_fs`, `verify_mapping_geometry` and `pin_formatter`;
- the record reader bounds;
- the r4 fixture layout, and the `gateb_entry` classification (`_classify`, `_targets`, `endpoint_locks_for`, `guarded`, `_require_configured_live`);
- the production construction of `Committer` (`daemon.py:139`) and of the backup staging root;
- the owner-tool r4 adoption text, capacity r6 alias text and entry matrix r4 rows E21, E22 and E33;
- 0.42 §B1 roles;
- Codex's r3 replay script, and Codex's r3 and r4 findings and reports.

I did not examine:
- the full owner and integration modules in my own runs;
- Codex's per-mutant logs beyond the replay script;
- real kernel, ext4 or LUKS behaviour;
- installed paths;
- the R13 successor text;
- whether any other test module builds a `data_dir` off the allocation. I saw `test_gateb_nonce.py:473`, which uses a synthetic `data_dir` under custody, and did not pursue it.

**Materiality basis.**
- The B1 brief's guard-test and no-weakened-oracle rules.
- Owner-tool r4 adoption holds.
- Entry matrix r4, line 82, and rows E21, E22 and E33.
- AGENTS.md's challenge rule.

**Variants.** I evaluated 17 mutants of my own: 13 guard edits and 4 quota edits. One quota edit was also run against the enablement test. I also ran two fixture-layout probes, v1 and v2. Every mutant was fixed before any run, and none was revised after seeing a result. The probes were designed after I read Codex's r4 lineage, to test its explanation. The one rerun, v1 and v2 on full copies, fixed only a copy error. There is no held-out data. Codex's own lineage (three r4 revisions, 24 r3 trials) is recorded in its findings and is not counted here.

**Commands.** `git show`, `git diff`, `git archive` and `sha256sum` on W (read-only). The runs above. I ran no owner tool against the host. I ran no `sudo`, `mount`, `mkfs`, `losetup`, `cryptsetup`, `tune2fs`, `chattr` or `setquota`. I deleted the private copies at the end.
