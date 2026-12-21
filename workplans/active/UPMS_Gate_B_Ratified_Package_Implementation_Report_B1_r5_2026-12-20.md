# UPMS Gate B ratified package implementation report · B1 r5

**20 December 2026 · SSDP 7.2.1 · Codex · D4 fixture candidate.** The worktree started at `51a246160c5224383fff8171a3519268fa7d75e3`, which records the NO-PASS on binding r3 and r4. The Gate B package ratification and the Round A fixture binding govern this work. During the run HEAD advanced to `79518e1460f7c2f564fe2d9dba4deae6db172562`, which adds the R13 scratch-scope ratification. The tested sources, tests and README baseline are byte-identical at both heads. [Claude delta check](UPMS_Gate_B_Ratified_Package_Round_B1_r3_r4_Claude_Delta_Check_2026-12-20.md) · [Gate B owner ratification](UPMS_Owner_Ratification_Gate_B_Package_2026-12-20.md) · [Round A owner binding](UPMS_Owner_Binding_Gate_B_Round_A_2026-12-20.md)

## Change and findings

**F-RB1R34-01.** Path-only entries derive PGDATA from the same function as `Config.pg_data`. On an enrolled host, the shared route resolves PGDATA strictly, pins the directory, and checks the visible path against the pinned object. Classification includes the resolved PGDATA and the existing filesystem operands. A missing or dangling PGDATA, a symlink loop, a non-directory, a relative or absent data directory, or an inconsistent observation refuses before the effect. Separately specified staging and archive destinations remain classification inputs. When an entry inherits the serving endpoint's acquisitions, its configured PGDATA must identify the same object as the serving configuration's PGDATA.

G01 and W12 keep the r4 external-alias layout and the existing refusal oracles. The committer has `cfg.data_dir`, as in the daemon. The production archive writer factory supplies `cfg.data_dir` as its data directory and `cfg.data_dir/archive-staging` as its staging root, so E33 now tests that composition. The committer double catches E22b at its first effect. The routing module's W12 matrix also uses the external alias and the production-derived operands for these rows. A standalone routing test discriminates the configured live alias from its unmanaged parent and exercises invalid or inconsistent targets and a distinct unmanaged directory.

**D4 authority.** The entry matrix r4 requires classification of the exact target before first effect. The r4 alias still resolves to the owner-pinned live root and sits outside the quota scope. It introduces no content at the instance allocation root. The repair changes the classification operand while preserving the layout rules and the r3 symlink refusal. This answers the conditional D4 realizability issue in SC-RB1R34-1 for the fixture. The installed relation between the configured data directory and live role remains with the D3 layout owner and the owner-tool or host-configuration owner. [Entry matrix r4](UPMS_Gate_B_B0c_D3_Entry_Matrix_r4_2026-12-18.md#L82) · [Allocations 0.42](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md#b1-allocation-identity)

**F-RB1R34-02 · installed-layout constraint.** The configured PGDATA alias must sit outside the live quota scope, and **the configured target used by path-only entries must classify as the protected allocation**. The same owner must account for `pg_wal` created as a symlink by `initdb -X`. That link sits within PGDATA and holds the quota-adoption walk even if the configured PGDATA alias is outside the live scope. Capacity r6 already holds external tablespaces. The fixture establishes classification and refusal policy. The placement and project accounting of installed keys, objects, logs and staging still require owner verification. [Owner-tool amendment r4](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md) · [Capacity amendment r6](UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r6_2026-12-20.md)

**F-RB1R34-03.** The install-shaped symlink negative makes a fixture boot transition, checks the original hold reason, asserts that the new boot remains `booting`, and checks that ordinary admission refuses. The transition starts a new readiness cycle. The same-boot `open` branch rechecks an already-ready boot.

**F-RB1R34-04.** The committed r3 enablement file at `502000907f884df919681f58f3dba400ae973f6d` hashes to `b948b72a0a0a99d244e7cb7ce64ca045886de59aa27987b062ebeb1af5b19a48`. The prior reports remain frozen.

**Carried.** The R13 r12 ratification answers SC-B1-1 at the normative level. Implementation closure still requires a reviewed and bound implementation of that text. The B1 r5 scratch quota rows remain empty. The custody aggregate project, installed setup and open, formatter and dependency qualification, kernel-backed quota and geometry witnesses, later-root reuse, F-RB1-08 and the pending B2 items retain their prior disposition. This report supplies author-side fixture evidence for independent review and an owner decision. [R13 r12 ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md)

## Regression results

The runs used PostgreSQL 16.15 from `R/.dev/env/bin` via `UPMS_PG_BIN`, with `nice -n 19 python -m tests -v`. G01 and W12 passed on the same integration candidate and witnessed all six refusals before their effects. The focused open-switch W12 replay also passed in 90.360 seconds.

| Module | Tests | Result | Transcript |
|---|---:|---|---|
| `tests.test_gateb_integration` | 33 | Passed | `gateb-integration.log` |
| `tests.test_gateb_enablement` | 13 | Passed | `gateb-enablement.log` |
| `tests.test_gateb_routing` | 37 | Passed on the routing-only revision | `gateb-routing.log` |
| `tests.test_gateb_storage` | 48 | Passed | `gateb-fast.log` |
| `tests.test_gateb_owner` | 72 | Passed | `gateb-fast.log` |
| `tests.test_daemon` | 34 | Passed | `product-regression.log` |
| `tests.test_keys` | 24 | Passed | `product-regression.log` |
| `tests.test_deletion` | 38 | Passed, including purge | `product-regression.log` |
| `tests.test_backup` | 109 | Passed | `product-regression.log` |
| `tests.test_archive_ops` | 31 | Passed | `product-regression.log` |

The five requested Gate B modules account for 203 passes. The affected service modules account for 236 more. All selected modules completed with zero skips, and each launcher reported zero real-host probes. The full integration run took 2,211.849 seconds. The initial combined routing, storage and owner run took 1,518.408 seconds and reported five subtest failures and one error, all in the old routing W12 fixture. Storage and owner each completed with all checks passing. The routing-only rerun passed all 37 checks in 51.347 seconds. Its source was the only changed file between those runs. The initial combined traceback can display source lines from the revised worktree. The saved r5a source, test IDs and reason fields retain the original witness.

The findings are in `R/.dev/runs/s16cimpB1r5/findings.md`. The transcripts, mutation replay, candidate diff and SHA-256 manifests are in `R/.dev/logs/s16cimpB1r5/`. The PostgreSQL temporary-directory check was empty before and after the runs.

## Mutation evidence

Seven distinct single-edit counterfactuals ran on disposable copies. M0 restores classification by the data directory alone. M1–M6 individually restore each row's previous operand selection. The focused routing witness kills M0 at the external alias. The closed-switch G01 matrix kills each row edit at that row's first-effect sentinel. The final unmodified fixture also runs the open-switch W12 matrix.

| Mutation | Witness | Outcome |
|---|---|---|
| M0 · Ignore configured PGDATA | Routing external alias with the switch closed | Killed |
| M1 · Deletion finish supplies the data directory alone | G01 E21a | Killed |
| M2 · Purge tick supplies the data directory alone | G01 E21b | Killed |
| M3 · Key rotation supplies the data directory alone | G01 E22a | Killed |
| M4 · Key destruction supplies the data directory alone | G01 E22b | Killed |
| M5 · Wrapper cleanup supplies the data directory alone | G01 E22c | Killed |
| M6 · Archive recovery supplies staging and destination paths alone | G01 E33 | Killed |

**Seven killed, zero survived, zero inconclusive.** Each G01 mutant triggers its row's first-effect assertion and the matrix's final effect assertion. M0 is the same edit in two replays, once before and once after the routing fixture correction.

## Null envelope and variant lineage

Codex ran and reviewed local fixture outcomes and prepared D4 gate evidence. The materiality basis is the entry matrix's classification-before-effect rule, the B1 requirements to preserve the refusal oracles and verify unready admission, the owner-tool r4 adoption rules, and the package's fixture-only authority. The examined surface includes the real daemon and archive writer construction, enrolled routing with both switch states, invalid PGDATA routing, new-boot symlink adoption with the owner tool in stub mode, and the affected service, storage and owner regressions. The filesystem and project-quota fixtures stand in for the installed topology. Real-host operations, installed layout qualification, installed formatter and dependency qualification, kernel-backed ext4 project quotas and LUKS, the rest of the repository-wide suite, independent r5 review and owner acceptance are outside this evidence. No agents were launched.

Two r5 source variants ran. The first implemented the classifier, restored production operands in the integration matrices and strengthened enablement. Its routing run exposed one additional W12 matrix with a synthetic live-root data directory lacking its derived PGDATA and a writer double lacking the data-directory source. The second variant corrects that routing fixture, preserves its refusal reason assertions and adds a nested-target consistency check. Product sources and all other test files are byte-identical across the two variants. The selection criterion was the original matrix reasons and first-effect oracles with production operand derivation, plus the new fail-closed oracles and affected regressions. The seven single-edit counterfactuals were diagnostic variants. M0 ran on both source variants and M1–M6 used inputs unchanged by the routing-only revision. There was no held-out dataset. The r3/r4 check and its historical variants are lineage, separate from the r5 evaluations.

## SHA-256 bindings

The working-tree candidates below are relative to the review-record commit. The r3 enablement correction appears above. The existing r3 quota-adoption code and its owner-tool pin are inherited. The report and README entry describe fixture evidence awaiting independent review and owner binding.

| Path | Baseline at `51a2461` | B1 r5 working tree |
|---|---|---|
| `src/upms/backup.py` | `732b72bd27c83e324a8eaef3d5c3319e7dfdb077ff2630d3e0db3621b4e95831` | `006ac51a39e2df3feceb342070998c7ab5c80fcfc95862d34ac4a6aa4473b1a4` |
| `src/upms/config.py` | `cb45d15e721c1c8f8c79b4c7b0706fadb1353567b305827df6800cdcbc467fb0` | `e8f90f23721bf20a4bb5a4ce9c8ec35f9bfb18f57c7b0a72f9175fb909396b63` |
| `src/upms/deletion.py` | `a244bc554c65ad7901ac2db2af666fd3c9fa2e3fd96c31fae66d78e6e5033c03` | `ea268b98bd187964921a8e93fac589d4c2e5baddb79a7b51407292363955fcbb` |
| `src/upms/gateb_entry.py` | `591ca6cac46fd946c507d0bea7b818d0d2f0e69626938fcacaf706c91865a902` | `e5033e5c8c59571b4bf9c2c3275f7be6465a294b44df210afb24852d6800fe64` |
| `src/upms/keys.py` | `086289ea372c4a6aadafeb03785ee1596047030213eed7dbcb67f50451842a62` | `c340865561b4c6d6fdbdcc075643da89fbf64960e775cd3913cc2a91ebb8f87e` |
| `src/upms/purge.py` | `e7e5fe892a38aeea81e1c409634a2f155fc38cf808a7056cf70088b96821da13` | `fcfa6d3003d1cc52c55b5642cf2558156ea89a9a089915a1c0503432c43a8ae7` |
| `tests/test_gateb_enablement.py` | `9186fef114036ef1a956f0db3d4947c790489c15daa8718b66c5df7458299695` | `1986d504c1aa2dd9937527dc8d065d40ed70b6aba9da78fa073f2f7e318efa9d` |
| `tests/test_gateb_integration.py` | `c6171dfadf3f38011fbf9aa1282873c42a94bcaff864abe729307d77f0f5f640` | `b3b718d591e781c51607f652c1800c99cb91b7b859c9a6b721159250b79b2bfb` |
| `tests/test_gateb_routing.py` | `a553dd03e4a2e7b5b6ea0ab4b051221cea8d5577a949e7ced380ffddbb9cb58c` | `8665f0d47376b11b8a1c68652f2dfce873f72fcb07d2dd92781e866b421e5fc9` |
| `workplans/README.md` | `fdd8f1d8d24a4a0541b825ec52b3201225739eff9bf4b942c38a3c643f3e1aba` | `d55e330519beb4353fe420f24addd70c2cbb06f09e569f22ef55960930e6e57b` |
