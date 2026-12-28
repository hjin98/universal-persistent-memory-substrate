# UPMS increment 16c, piece D163: READMEs and help texts

Author: Claude Opus 5.6 (Anthropic), 27 December 2026. Base: the merged state F163. Governing SSDP version: the task names none; the package used is 7.2.1. This is a documentation change. It accepts nothing and closes no gate, evidence row or closure test. It needs an outside review.

## What changed

| File | Words before | Words after |
| --- | --- | --- |
| `README.md` | 248 | 293 |
| `tests/README.md` | 32,510 | 5,018 |
| `src/upms/README.md` | 58,769 | 49,448 |
| `tools/hostcheck/README.md` | 1,889 | 1,617 |
| `tools/study/README.md` | 2,705 | 2,717 |
| `tools/egress/README.md` | 605 | 594 |

In the code, only texts changed: the start notice in `cli.py` and the docstrings of `cli.py`, `daemon.py`, `config.py` and `refsize.py`. A comparison of the syntax trees without the module docstrings shows no difference in the last three. In `cli.py` the only other change is the notice.

**New for the operator** (`src/upms/README.md`, first part): installation, the token counter's file and the model files with their SHA-256, every setting, what each refusal at the start means and what to do, the fields of `status`, the log lines with the barrier line, the steps after an upgrade (rebuild of the three tiers, one full download per remote target), and the commands.

**What was untrue (main cases)**

- The start notice and texts named a command `upmsd`. The package installs no command. They now give `python -m upms.daemon`.
- Parts were called not built that exist: the daemon, `upms init`, `attest-continuity`, deletion and purge, files of 10 MiB, recognition of typed text, the exits of a remote copy. Readings I-25, I-26, I-29, I-36, I-44, I-50, I-54, I-56, I-58, I-59, I-62, I-64, I-66, I-69, I-72, I-75, I-89, I-95, I-102, I-103, I-105, I-115, I-118, I-120, I-122, I-131, I-139, I-140, I-154, I-180, I-196 and I-197 are corrected.
- The daemon's docstring gave `expand`, `begin_send` and `end_send` to `mcp` alone, and left out most operations. The docstring of `config.py` left out five settings. `refsize.py` said that direct entry works without the token counter's file; it is refused.
- The recorded SHA-256 of the write tap was old. `tests/README.md` called three tests held back that are in the suite, and had old counts. `tools/hostcheck/README.md` called the daemon trace owed, one paragraph above its description.

**What went, and where its content stands**

- Review rounds, repair tables and mutant counts: in the review records in `workplans/active/` and in `tests/review_mutants*`.
- Tables of increments 1 to 13: replaced by one module map.
- Several lists of owed work: replaced by one list in each of the two large READMEs, "Limits and open points", with finding numbers. † marks a point that I found again in the code.
- Every reading I-1 to I-214 that the file had, and every heading that code or a test cites, is still there.

## Defects found in the code (not changed)

1. `errors.restore_diagnostic` drops reasons that an operator needs. Run and seen: `embedding_digest` and `embedding_model` become a bare `payload_unavailable`; `another_instance` and `step_recorded_twice` a bare `schema_unsupported`; `replica_unconfigured` a bare `plan_invalid`.
2. `instance_layout.py` (Gate B's inventory) requires that `DATA_DIR/tokenizer` holds exactly `tokenizer.json`. `upmsd` needs `o200k_base.tiktoken` in the same folder. An instance that can answer therefore seems unable to pass that inventory. Read, not run.
3. `upmsd` does not check `fsync`, `synchronous_commit` and `wal_level` on a cluster that already runs. The brief expects database settings that the start refuses without. I found none of that kind.
4. `restore.status` writes `restore_tiers.A: "unavailable"` as a constant, also after a rebuild of tier A. Read, not run.
5. `tools/study/qualification.py` accepts a qualifying attempt only with D4 0.77 and evidence 1.79. D4 0.85 and evidence 1.89 are in force.
6. No test compiles or loads the BPF policy of the network guard.
7. `test_BULK1_X5_T84_manifest_above_one_mib_refuses_without_acknowledgement` asserts the opposite of its name. About 20 subcommands have no help line. An import of `tools/hostcheck/mutants.py` starts its whole run.

## Checks

- `tests/review_mutants.py --check-anchors`: 4,447 definitions, 0 invalid.
- `test_index` with `test_credentials`: 61 tests, OK, 1 skipped. `test_daemon`: 36, OK, 4 skipped. `test_skeleton`: 41, OK, 1 skipped. `test_cli.MissingEncoding` and `ControlHelp`: 6, OK, 1 skipped. Host check: 196, OK.
- `test_increment16b.EgressDevelopment`: 1 of 8 fails here (the x32 case), and fails in the unchanged F163 too. The likely cause is the sandbox, which can hide that call.
- Commands from the READMEs that ran: the test runner with `tests.test_committer.Commits`, both build commands of the guard, a guarded command, the host check, and the help of `upms`, `upms.worker`, `upms.daemon`, `upms.mcp` and `tools.study`.

**Not checked.** The sandbox has no Unix sockets. So `init`, a start, `status`, `upgrade` and `rebuild` were read in the code and not run; the socket tests (`test_cli` except two classes, `test_upgrade_serving` and the list in `tests/README.md`) must run outside. I did not check each of the 213 readings against the code; I searched for overtaken statements and corrected those. Points without † are carried from the earlier text. Times of long runs come from the earlier text. The whole suite was not run. `src/upms/README.md` is still long, because code and tests cite its readings.

## Answers

- **Material findings:** the seven above. Of these, 1 and 2 matter most to an operator. No other agent worked on this.
- **Realized results:** none produced, run or reviewed, and no gate evidence prepared. Examined: texts, code and software tests. Not examined: any study result, bench result or evidence record.
- **Variants:** one version of each text. No choice between variants by a measured criterion.
- **Accepted D1 or D2 authority:** no consequential judgment rests on it. I raise no SERIOUS CHALLENGE.

## Changed files (SHA-256)

- `README.md`: `efe64e2dc45160cbb933f74995ab3ad8024fe33e9225307b514ae26746feeae7`
- `tests/README.md`: `51e3ee527182cc7d833ffe4cd8e782464d3824feb8585520eb402654fe04c517`
- `src/upms/README.md`: `ec250a0e2c2fe7fbbcad804a2d5b263968aa3e7dca5b06905e2c8b92251e1f67`
- `tools/egress/README.md`: `c083ae20b8aaea513b98ee17af3fe3e9088c8d8eef64e435169fbee844628f5d`
- `tools/hostcheck/README.md`: `d700b0f870bea0da8b77895968234318add08eba32386dcc481576d6553b79bd`
- `tools/study/README.md`: `5f4b7a777134855596fd62e0dd1e4531fd0f762002bca2ddd7ccacc39925404f`
- `src/upms/cli.py`: `53821de2749cd0b08b77b7ff7fb449d33dc68181a728d9e07ebde5c6056a9cf2`
- `src/upms/daemon.py`: `e5fc93a4522e40027683f725f52b4247125e3b4d7719f66500a75a1311d4e08a`
- `src/upms/config.py`: `31e8e6e4ba4b0358cc4fe0d1c94258230da893b81df30c73a65136bd9a40429a`
- `src/upms/refsize.py`: `e322da6d30ea042550ce039267c0fd3dcb5015b08119cfc4c147953a94f701ca`
