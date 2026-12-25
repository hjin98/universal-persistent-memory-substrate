# UPMS increment 16c: trial of an upgrade in one transaction

24 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6) · Not reviewed. **No evidence, and no case is closed:** the rule is a direction (D-218) and not ratified.

**Question:** can all steps after schema 40 (41, 43, 44, 45) run in one transaction, with the same result as one by one, and with nothing left after an interruption?

**Answer: yes, on small test databases.** The migrator is unchanged (`src/upms/db/migrate.py` at commit 35a12b5). Its own transactions become savepoints inside an outer one.

| Test class | What it does | Result |
| --- | --- | --- |
| `FromForty` | From schema 40; then a real turn, an index build and a search | Passes. Schema and registry equal those of the step-by-step upgrade; every row unchanged |
| `FromEightBTip` | The same from a registry with 44 and without 41 and 43 | Passes |
| `KilledAnywhere` | The client is killed inside each of the four steps, and after the last one before the commit | Schema, rows and registry equal the old ones each time; the retry succeeds and serves |
| `ServerCrash` | PostgreSQL is stopped with `immediate` inside a step, before the commit, and after it | Old state twice, then the complete new one |
| `Refused` | Step 43 refuses a row; and a plan from 39, whose step 40 needs `VACUUM` | Both fail and leave the old state |

Each class takes 8 to 14 seconds. **The tests can fail:** without the outer transaction, `KilledAnywhere` and `ServerCrash` fail at their comparison of states.

## Findings

- **F-UT-01 (implementation).** After a failure outside a savepoint, the migrator's own unlock fails too and hides the first error. An unfit plan should therefore be refused before anything is written.
- No material finding against the approach.

## Not examined

Time, locks and disk use on a large store; a power loss; a full disk; the command `upms upgrade` itself, which still refuses; records written by real schema-40 code (the rows here are fabricated by the test); a comparison of rows inside the transaction, as the draft asks.

## Statements

- **Realized results:** the runs above, by the author. Materiality: anything that would leave a mixed state or change the result of the steps.
- **Variants:** one design. Two test corrections after the first run: the error expected for the `VACUUM` case, and a check of transaction numbers that proved nothing and was removed. One deliberately broken version, run once.
- **Test file:** `tests/test_upgrade_one_transaction_db.py`, SHA-256 `eb172f0d8816c51be1f44aa592766011d42b173a4eba171250492f377d1307dc`. It is not committed and waits for the ratified text.
