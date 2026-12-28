# `upms upgrade` in one transaction (piece P12, part 1)

25 December 2026 · Written by Claude (AI, Opus 5.6). Not reviewed, not accepted. No gate evidence. Tree: P12, base F6. SSDP: no version assigned, method 7.2.1. Authority: D4 0.85 §5.4 as Amendment 8, draft 9 has it (ratified, D-219).

## Result

- **Part 1 is built: points 1 to 5 of §5.4, and the start's refusal while a mark stands.** Part 2 (serving, §14.2) is not started. The list of what it needs is below.
- **`upms upgrade` now upgrades.** Before, it refused every pending step (`recovery_profile_unavailable`), as the old contract said. A schema 40 instance, and every other registry that the table admits, now ends at schema 45 with the schema of a new instance.
- Every refusal of U5 that I could reach leaves store, log and registry as they were.
- `serving` has nothing to mark invalid: none of the steps 41, 43, 44 and 45 touches it.
- No migration and no contract was changed. No SERIOUS CHALLENGE. Points of the text that need a look are under "Findings".

## What changed

1. **One table, one place** (`db/migrate.py`). `admission` answers for a start, an upgrade and a restore. `ONE_TRANSACTION` holds the declaration of each step above 40, bound to its digest. The restore uses the same table now.
2. **The mark** (`upgrade_mark.py`): one file in the data directory, written beside its place, synced, renamed, directory synced. It holds instance, cluster, and old and new steps with digests. `upmsd`, a worker and a restore refuse while it stands. `--give-up` works on the old side only. A new run finishes the new side, or begins again on the old side.
3. **The look at the fallback** (`upgrade_fallback.py`). It runs as `upmsd --upgrade-look`, because that program owns the keys and the backup credentials. The `upms upgrade` process reads no key. The kit is read by the code that a restore uses. The key is passed by file name only.
4. **The comparison** (`upgrade_in_place.py`, `db/schema_record.py`). The schema is compared with `db/recorded_schema.json`, which `tools/record_schema.py` writes. A test fails when that file is old. For rows, each table is read once before and once after: a count, and a sum of the rows' SHA-256 values. No row is kept.
5. **What the owner sees** (`cli.py`): identity, time, cut, positions after the cut, the warning word for word, and a question that needs "yes". Each refusal prints its reason as JSON and one plain sentence.
6. The transport of the private server is now in three small methods (`Server._listen`, `_open`, `_peer`), so a test without Unix sockets can use 127.0.0.1. The product's transport is unchanged.

## Choices that the text leaves open

- **No launch record in an ordinary upgrade.** The text says "Without a mark, the table below decides alone". The old record closed the instance after every crash, also when nothing was pending. A record that an earlier build left is still respected, and a `prepared` one is retired.
- **The mark stays after a refusal that comes after it was written.** The owner runs again or gives up. The command says so.
- **The private directory's name is made from the endpoint**, so the next run removes a leftover and never another one's.
- **A copy at any of its targets is enough** if the newest archive stands at several targets.
- **`instance_busy` replaces `cluster_running`**, and refusals of an ordinary upgrade have the code `schema_unsupported`, as point 1 says.

## Findings

1. **An enrolled Gate B instance keeps its own route and codes.** Point 1 says it is refused with `schema_unsupported`. The brief says those paths stay, and existing Gate B tests need them. `upms upgrade` on such an instance enters Gate B's PREPARE, as before. Someone must decide which text rules.
2. **A restore can leave an instance that no upgrade admits.** If a stored outcome contradicts a decision in the log, the look refuses ("no decision in it contradicts the store"). That is the literal text. There is no way out but another restore.
3. **A registry with a hole below step 40 can no longer be restored.** Piece P7 had admitted it, with a test for schema 40 without step 36. The table says "Any other set: REJECT". I replaced that test case by one that requires the refusal, and added two admitted branches.
4. **A mark blocks a restore over the same data directory.** If a marked instance is too damaged to upgrade or to give up, its data directory must be moved aside first.
5. **The test restore of an archive** (`archive._restore_migrations`) applies every step up to the archive's highest, also one that the archive lacks. I left it alone.
6. **Limits of the comparison.** Comments, extension versions and settings per role or database are not in the recorded schema. It holds for PostgreSQL 16 only; another major version is refused. The rule for sequences looks at the words of a step and of the functions it could reach; any `EXECUTE` is refused.

## Cost of the comparison

Two reads of every table outside `serving`, no sort, no disk space. On a small database at load 24: 0.04 s for the schema, 400,000 short rows (102 MB) in 0.78 s, 1,500 rows of 96 kB (144 MB) in 0.42 s. Memory did not grow. So about 130 to 340 MB per second, twice. The time is part of the one transaction. A large instance was not measured.

## What is checked

`tests/test_upgrade_one_transaction.py` drives the command as a process on copies of one schema 40 instance: history, a restriction, a deleted record whose purge waits, a second deletion left undecided in the log, three archives (the two newest with one cut, the lesser identity first) and work after the cut.

| Part | State |
| --- | --- |
| U1 | Kills before the confirmation, at the writing of the mark, in each of the four steps, before and after the commit, at the removal of the mark; `immediate` stop before and after the commit. "Only what was made durable" is checked by the order of the syncs, not by a host that loses power |
| U1a | Complete |
| U2 | Complete. The later code has a step 46 made by the test |
| U3 | Every admitted registry upgraded. The restore half is in `test_restore.OlderSchemas` |
| U5 | All inputs, except that Gate B's enrolment is left to its route (finding 1), "resynchronizing" is tested as "enabled" (it is a state of an enabled replica), and the archive that no restore admits is tested at the function, not through the command |
| V-54 | Only this: after each branch that serves, both deleted records are refused and the one that stays is answered. The derivative, search, the old cursor and the purge's clock are open |
| U4, U6, X10 V1 to V4 | Not reached. They need part 2 or a real `upmsd` |

`tests/test_migration_contract.py` was changed where Amendment 8 makes it untrue. It needs Unix sockets and **was not run here**. It must be run outside, and `test_upgrade_one_transaction` once more without `UPMS_PG_TCP`, because only then the real private socket is used.

## Runs

All with `UPMS_PG_TCP=1` in the sandbox, PostgreSQL 16.15. Logs: `DEV/logs/boost/P12`.

| Run | Result |
| --- | --- |
| `test_upgrade_one_transaction`, `test_increment16c8a`, `test_migrate`, final code (`final.log`) | 53 tests, OK, 605 s. One test (sequences) was added after it and passed in its class |
| Upgrade and interruption tests of `test_increment16c6c_db` and `test_index_e2`, final code (`final_b.log`) | 5 tests, OK, 1 skipped |
| `test_restore.OlderSchemas`, `test_migrate`, `test_gateb_routing`, `test_gateb_upgrade` (`affected_1.log`) | 147 tests, 2 failures and 1 error. The failures were my own wrong edit of `test_gateb_routing`, now taken back; that module passes in the next run. The error is a module name that does not exist |
| 16 other modules that touch the changed code (`affected_2.log`) | 573 tests, no failure, 79 errors, 40 skipped. 39 errors are all of `test_migration_contract` that need `upms init` (`/tmp` and Unix sockets). The other 40 are in `test_upgrade_image`, `test_gateb_b3_glue` and `test_gateb_b3_capacity` |
| Those three modules on the unchanged base F6 (`base_F6.log`) | 199 tests, 38 errors, all among my 40 (no Unix sockets). The two extra ones were a PostgreSQL server that did not stop in time and a `/proc` entry that could not be read. Run alone on my tree, one passes and the other fails as on the base |

The last change of the product code (the log head that a waiting restore names) came after `affected_1` and `affected_2`. `final.log` covers it.

## Mutants

23 mutants with the prefix `p12_`, 25 runs, **all found**, each at an assertion that I read in the log (`mutants_1.log`). They include every one that the amendment names for part 1: steps committed one by one; the schema, the rows, the sequences and the registry not compared, each by itself; the archive taken from the inventory only; the mark ignored by `upmsd` and by the worker, written after the first step, removed before the commit. "A migration that drops tombstones" is a test input. "A `void` entry applied" belongs to part 2. "A change of rows left out or repeated" has the mutants of P7. The comparison of sequences is tested at the function, because the rule before the start refuses such a step first.

All 2408 anchors are valid. Seven old mutants got new anchors. I removed `c16cm6_record_not_written`, because the record is no longer written. The old mutants with new anchors were not run; their tests need Unix sockets.

## What part 2 needs

1. The registry session of `upmsd` and of each worker, the check at admission and again in the transaction, and `fenced` (point 6). Today the check is at the start and per request.
2. §14.2: a start that is refused for its schema changes neither store nor log, and the next good start decides every entry anew.
3. U6, U4, X10 V1 to V4 and the rest of V-54, with their mutants: a `void` entry applied; barriers rebuilt empty; barrier rows kept and not enforced; the purge's clock set anew; and those of X10.
4. A merge with P6 and P9. They change `daemon.py` (P6 about 90 lines, P9 about 14) and `worker.py` (about 290 and 64). My edits there are one import and one line in each, and the option `--upgrade-look`.

## The four answers

- **Findings:** the six above. No tool or agent of mine found others. I started no agents.
- **Realized results:** none of a scientific kind, and no gate evidence. I ran tests, mutants and one small measurement of time. Not examined: large instances, remote targets, real Unix sockets, real loss of power, PostgreSQL other than 16.15.
- **Variants:** no parameter or method was chosen by comparing results. Tests and code were corrected after failed runs: five corrections of tests or tools (two of the schema recorder, one fixture call, the configuration in the serving check, one wrong edit taken back) and one addition to the product after reading the schema (the log head of a waiting restore). This count is a lower bound: my work before a break in the session is known to me from notes only. Data: fixtures only, nothing held out.
- **D1/D2 authority:** no judgment here relied on it. I searched for no tensions against it.

## Changed files

| File | SHA-256 |
| --- | --- |
| `pyproject.toml` | `bf61cf4bc8c6a91c1d6008c10d8ff43425599da4bbb1c44cd627580026b8621f` |
| `src/upms/README.md` | `541195d72fcc916a7c6ecd34818023ba349591c2b4f773fb30f5a9e94a9a0333` |
| `src/upms/cli.py` | `1e7e592cffa3516c2aa090caff844829b6de3f700b535023aadf866e0ef58d6c` |
| `src/upms/daemon.py` | `ae86fab648e422d323d47598c59bf016e3c8bb202865cd0db985b61faa29e352` |
| `src/upms/db/migrate.py` | `5af165557025d29bdacc6f84b76daa034d69461404648b341af839980141c4f5` |
| `src/upms/db/recorded_schema.json` | `246145cd5bd10a3e6279378bd86336f6670f6a85309e3d71bf95cdaccc1f0533` |
| `src/upms/db/schema_record.py` | `22ec7b6734e059ca615dc2abe5273bdc32631392be9a07bbcc4b48ff37ae3aa7` |
| `src/upms/delivery.py` | `1e205cf110c958aa987776c56bc7a561e1dd515d90db0cd9a0d288fea0c09db1` |
| `src/upms/errors.py` | `0d59fd31b5b7b9cadf9b7d6e15800ea121d8cde338973cde0a8d3e4d781a9e29` |
| `src/upms/restore.py` | `e9e1fb69c8b360642f4b32129e9fa0392a455cc3d321a98ac7e8c0294df2789c` |
| `src/upms/upgrade.py` | `2538cd57caadcc5fd61ca8b876a5f7c1f784354981f6fd843a71284c24e4d836` |
| `src/upms/upgrade_fallback.py` | `edb5be921bf959ac2836fdb7d422af4cbc58ca3b787b1ecb90e77e8643d9b237` |
| `src/upms/upgrade_in_place.py` | `781acb6ca1de5bde34a7cca5ce5163ab2fba1b7fdb087c6b07ba026b045f2fd9` |
| `src/upms/upgrade_mark.py` | `7aee6987c7edc59bd8e73436736fcf3acfd80c1305ff70573b7bfc62df549290` |
| `src/upms/worker.py` | `03d660a8b78f67e940da5097f62438449f0013114707ad6c18de7b66a44302a5` |
| `tests/README.md` | `bcc371830c3b54a50a9741a7af55a26202b00baddbb1928f1cb84f5c79de083c` |
| `tests/review_mutants.py` | `1f67f15e59d95fd68e45f58a7960969d17b8567e6c1efe4b64d3d5f3fcee02eb` |
| `tests/test_migration_contract.py` | `200ee87a22d0f5c8fd989f9f1043e2c96adcbfc377153509f38139a344e17cd4` |
| `tests/test_restore.py` | `b177d7662a9e68a61051e306a6021302c78cdd52486221588033631f6d815ff6` |
| `tests/test_upgrade_one_transaction.py` | `f12cc908b5e0bb5638fa58ee44a403afe6950d6d9cbe27371f6b63251c14c1d6` |
| `tests/upgrade_child.py` | `7d8f6174d747f1ffdcf64ae6b58f7d21413f395885bf5e2598635c18ea0728c8` |
| `tools/record_schema.py` | `2fbdd48d140833c6e7ec905059869cb8514db8a8e50d7aa887c18ca0fb102e95` |
