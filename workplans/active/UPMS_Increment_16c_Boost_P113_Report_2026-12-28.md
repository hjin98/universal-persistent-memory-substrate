# UPMS P113 · B84 repairs · 28 December 2026

SSDP 7.2.1. Sol (OpenAI), implementer. Compared with `P113.base`. D4 0.86 and evidence 1.90 under D-242, with D-245 for W-106 and the rebuild check. Ready for outside review.

| Finding | Result |
|---|---|
| F-B84-01 | Each incompatible E1 part uses its own intersection with the delta’s unresolved spans. The delta retains its cause. |
| F-B84-02 | A deterministic same-scope walk ends after exhaustion or four failures and one elapsed second. The next check resumes after the last failure in this process. Both rebuild and rotation read outside the commit lock. An individual read can outlast the time check. |
| F-B84-03 | Left as directed. D-245 8c requires two failed openings in this rebuild and a fresh readable peer at the deciding check. A hole stays reportable and retryable. |
| F-B84-04 | New context tokens carry separate hub and hit fingerprints in the existing field. Older tokens retain their combined comparison. |
| F-B84-05 | Left as directed. Failed loads cannot reach stage finalization or publication. Serving refuses `loading` and replay requires `replaying`. I found no resume path for a failed load. |
| F-B84-06 | An early database fault can recover the authorized, unlogged child binding and report its stored `void` using the ordinary reply proof. |
| F-B84-07 | A frame-blocked full history offers an index restart beside pageable expand. The witness imports a file and sets a finite content bound. |
| F-B84-08 | Open. The shared diagnosis would require changes in Gate B-bound `archive.py`. |
| F-B84-09 | W40 checks a real hidden record and an empty-scope stub. W75 checks the actual notice-only page and a hit-bearing continuation. W122 retains both channels and an explicitly scheduled deletion. The staged-peer witness checks exact read order and the slow-stop rule. |

| Hub | Hits | Search uncapped | Search capped |
|---|---|---|---|
| Same | Same | Serve | Serve |
| Same | Shorter | Context changed | Incomplete |
| Same | Changed | Context changed | Incomplete |
| Changed | Same | Hub changed | Hub changed |
| Changed | Shorter | Hub changed | Hub changed |
| Changed | Changed | Hub changed | Hub changed |

**Evidence.** Product +72/−30 lines, tests and faults +221/−12. Twenty-one focused test methods passed on the disposable TCP fixture, including interrupted restore and intact-dump refusal. Nineteen planted faults failed at their intended assertions. The first campaign summed 220 s wall and 63 s CPU. A final rerun confirmed the W40 fault. Gate B binds `tests/review_mutants.py`, so the new faults and seven named replacement anchors live in `tests/review_mutants_p113.py`. Those anchors follow the changed history predicate, E1 branch, token comparison and peer walk. The D12 hit-walk fixture now passes the split-token flag when replaying its captured token.

Changed-source-and-test manifest SHA-256 (relative paths sorted before `sha256sum`) is `c0bc3bb32f4f154d9c0b6b3bac1ec67ee0306b216169134060fce5d831fe5c87`.

**Material findings.** The table records the repairs and open diagnostic. No agents ran. The Gate B-bound archive, layout and mutant registry files match the base.

**Realized results and null envelope.** These are targeted D4 regression and mutation results. Full suites, live Unix-socket and Gate B recovery, the excluded reference files, and production performance were outside the run.

**Variants.** One P113 candidate against its base and 19 single-fault variants, selected by the B84 findings and inherited witnesses. Fixture retries addressed path length and the hidden-record setup. No held-out data or parameter sweep.

**Recorded tensions.** Checked local owner records and the relevant clauses, amendments and B84 predecessors by finding and section. D-250 answers F-B79-01 in the evidence text. Amendment 1 retains the unfinished-fence versus unreadable-log tension, and D-208 leaves F-D207-R3-01 open. Neither was decided here. External records were outside scope.
