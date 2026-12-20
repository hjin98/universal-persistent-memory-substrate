# UPMS Gate B B-3 glue implementation report r7

20 December 2026 · SSDP 7.2.1 · Codex · D4 fixture candidate

The subject is `upms-increment-16c-merged` over `b5842f80ae4ce511e3047d90da83d52d2e6d178b`.
The prior independent review gave B-3 r6 PASS with repairs and R13 r3 PASS.
This revision awaits independent review and owner decisions. Installed
READER stays held. The 15 SHA-256 rows in the B-0d r4 owner ratification
matched the checkout.

## Serious Challenges and owner questions

- **SC-R4-1, carried.** Route to the product owner for allocation contract
  0.42 §B3 and E24. Decide whether the comparison database and selected
  archive may coexist in verification scratch. The three option (a) names
  remain held in installed inventory. R13 r4 binds the new B-3 and capacity
  inputs and preserves that condition.
- **SC-R5-INIT, carried.** Route to the product owner for 0.42 §B3.2 and
  the E24 D4 owner. Choose whether to allow the system shell ELF plus
  host loader and libc under route (i), consider the package loader and
  libc under (i′), or use the two independent templates under (ii).
  Decide what descendant birth evidence the selected route owes. All
  installed empty-cluster starts stay held. Route (i′) is an option.
- **Capacity.** The integrating session resolved the B-3 deadline input
  for this fixture by choosing capacity r6. Capacity ratification and the
  positive installed READER evidence remain owner matters. The B-3 D4
  owner owes a closed restore command schedule, per-operation boundaries
  through COMMIT and its sync, and the residual-WAL ledger before lifting
  the named verifier restore hold.

## Change map and material findings

| Item | Implementation and evidence boundary |
|---|---|
| F-R7-01 | Added failure witnesses for stopped geometry and checksum fields, WAL inventory, the exact 288 MiB ceiling and its next allocation unit, redo ordering and advancement, checkpoint timeout, slice splitting, disconnect ordering, stopped-control prerequisites, descriptor identities, source readback, inventory and runtime pins. The results below distinguish the new review controls from the r6 campaign's overlapping control lists. |
| F-R7-02 | Capacity r6 §4 is bound. Both the helper wire operation and caller hold an opaque full verifier restore with `b3_verifier_restore_operation_deadlines_unproved`. The prepared caller refuses before custody decryption, stage keys or payloads. The independent fixture CREATE binds the fresh `template0`, `WAL_LOG`, 32 MiB template ceiling, and a 30-second client and server deadline. PostgreSQL tests contend on `pg_database` and then observe a fresh stage creation under the separate operation deadline. The peer-checked checkpoint session requires effective `pg_checkpoint` privilege or superuser status. |
| F-R7-03 | Route (i) verifies the shell ELF, its declared interpreter, the named host loader and libc by the frozen fixture manifest. Both initializer births use an empty package search path. PostgreSQL negatives assert the missing usable system-locales warning and the five-collation inventory in the verifier. The fixture fingerprints are version-specific. Installed loader resolution and descendant attestation stay open. |
| F-R7-04 | The direct supervisor source session uses the five-minute statement timeout. `pg_dump` disables its own statement and lock timeouts. The fixture dump budget covers drained output and the child's exit. The source data dump gets 160 seconds, the catalog dump 120 seconds. The data budget starts at the birth reply and includes time spent preparing earlier image parts. |
| F-R7-05 | Map non-ASCII stopped output and checkpoint errors to the corresponding holds. Join a pending checkpoint worker after requesting cancellation before releasing its connection. The pump samples at about one MiB of delivered input and continues to drain while paused. The 2,412-second anchor outer stream window accounts for 74 nominal 30-second checkpoint windows plus 192 seconds of tool and transfer allowance. Early WAL-triggered extra pauses can exhaust it. |
| F-R7-06 | Reopened selected key, log and payload data use a new SHA-256 check over the bytes subsequently consumed. Keep streaming comparison for the two dumps, including the unread remainder when the selection child closes early. |
| F-R7-07 | Bind the allowed fresh cluster inventory on the peer-checked verifier, including role, database, membership, tablespace, settings, schema, relation, function, type, extension, dependency and large object checks. The refusal fixture introduces independent dirty-object cases before the held restore. Exact installed template and maximum-cost residual-WAL qualification remain open. |
| F-R7-08 | The staging manifest excludes `workplans/README.md`. It is the mutable index. The manifest binds the candidate files and the frozen predecessor and authority bytes directly. |

The verifier's 30-second stage deadline, 32 MiB ceiling and 8 MiB/s
assumption are proposed fixture sizing chosen during implementation. Four
seconds account for the maximum fixture template transfer at that rate and
26 seconds cover sync, catalog work and margin. The test exercises the command
deadline and refusal. Qualification still owes full-bound measurement and
drain, fence and residue evidence. On a stage timeout the result may be
uncertain. The attempt must retain its fence and residue.

PostgreSQL 16.15's pinned `pg_restore` interface exposes a single input
stream and child result. The executable contains no admitted observer or
enforcer for the separate restore operations. Keeping the fixture verifier
held avoids assigning per-operation credit to a whole-child deadline.
The archive comparison anchor remains the witness for ordered projection.

## Tests and mutation results

Run evidence is under `R/.dev/logs/s16cb3j/`. The runner uses
`nice -n 19 python -m tests`, disposable PostgreSQL 16.15 instances and
psycopg 3.3.8.
The main affected selection is B-3 glue, B-3 capacity, B-0d, source cut,
image, archive operations, backup, upgrade entry and recovery. The two
entry modules use canonical scratch paths. The other seven use a short
descriptor alias for private sockets. The separate regression adds six
adjacent modules. No L0 kit, owner tool or enrolled host operation is
part of the runs.

<!-- r7-evidence -->
- `quick/BASE.log` records pass, 142 tests and 0 skips for the 142-test review replay with PostgreSQL (first snapshot).
- `quick/` records the 142-test review replay with PostgreSQL (first snapshot). 34 killed, 1 survived.
- `affected/BASE.log` records pass, 403 tests and 0 skips for the nine-module affected run.
- The delivery snapshot's whole affected-suite mutation replay is running. The 403-test baseline in this directory used the first frozen snapshot. The final-source regression has its own `final-affected/` directory.
- `affected/` records the nine-module affected run. 4 killed.
- `capacity-witness/BASE.log` records pass, 1 tests and 0 skips for the real checksum, prepared-transaction and role-override witness.
- `capacity-witness/` records the real checksum, prepared-transaction and role-override witness. 4 killed.
- The optional 15-module combined regression on a predecessor snapshot is incomplete. See `broad/summary.tsv` for the runner failure.
- Supplemental modules completed so far: `gateb_adapter` pass (44 tests, 0 skipped), `gateb_lock` pass (8 tests, 0 skipped).
- `witness/` records the individual guard witnesses (inventory iteration before the final catalog scan). 23 killed.
- `inventory-witness/BASE.log` records pass, 1 tests and 0 skips for the verifier inventory and restore-hold witness.
- `inventory-witness/` records the verifier inventory and restore-hold witness. 1 killed.
- `final-witness/` records the individual guard witnesses on the final candidate. 1 incomplete, 87 killed, 1 survived.
- `final-inventory/BASE.log` records pass, 1 tests and 0 skips for the final verifier inventory and restore-hold witness.
- `stopped-witness/BASE.log` records pass, 1 tests and 0 skips for the delivery snapshot live and stopped prerequisite repair.
- `stopped-witness/` records the delivery snapshot live and stopped prerequisite repair. 2 killed.
- `witness-repair/` records the delivery snapshot literal MY10 replay. 1 killed.
- `final-quick/BASE.log` records failed, 142 tests and 0 skips for the 142-test selection on the delivery snapshot.
- `signal-baseline/BASE.log` records pass, 5 tests and 0 skips for the five stop fixtures with normal signal dispositions.
- `normalized-witness/` records the focused delivery controls with normalized signals. 89 killed.
- `normalized-quick/BASE.log` records pass, 142 tests and 0 skips for the 142-test delivery regression with normalized signals.
- `normalized-quick/` records the 142-test delivery regression with normalized signals. 1 killed.
- `final-affected/BASE.log` records pass, 403 tests and 0 skips for the nine-module regression on the delivery snapshot.
- The existing supplemental protocol tests reported 112 distinct built-in model controls caught in their log. They are outside the requested 89 B-3 edits and carry this supplemental scope.

Focused replays killed 89 of 89 distinct controls, including 35 of the 35 review guards. These counts use the delivery snapshot with the runner's corrected stop-signal disposition.

The per-control table reports completed outcomes. A dash identifies a missing result at this observation. The shorter replay and individual witnesses cannot establish completion of the full affected suite.

| Guard edit | Whole affected suite | Review replay | Focused witness |
|---|---|---|---|
| `C01` | — | KILLED (142) | KILLED (1) |
| `C02` | — | KILLED (142) | KILLED (1) |
| `C03` | — | KILLED (142) | KILLED (1) |
| `C04` | — | KILLED (142) | KILLED (1) |
| `C05` | — | KILLED (142) | KILLED (1) |
| `C06` | — | KILLED (142) | KILLED (1) |
| `C07` | — | KILLED (142) | KILLED (1) |
| `C08` | — | KILLED (142) | KILLED (1) |
| `C09` | — | KILLED (142) | KILLED (1) |
| `C10` | — | KILLED (142) | KILLED (1) |
| `C11` | — | KILLED (142) | KILLED (1) |
| `C12` | — | KILLED (142) | KILLED (1) |
| `new-H01` | — | KILLED (142) | KILLED (1) |
| `new-H02` | — | KILLED (142) | KILLED (1) |
| `new-H03` | — | KILLED (142) | KILLED (1) |
| `new-H04` | — | KILLED (142) | KILLED (1) |
| `new-H05` | — | KILLED (142) | KILLED (1) |
| `new-H06` | — | KILLED (142) | KILLED (1) |
| `new-H07` | — | KILLED (142) | KILLED (1) |
| `new-H08` | — | KILLED (142) | KILLED (1) |
| `W01` | — | KILLED (142) | KILLED (1) |
| `W02` | — | KILLED (142) | KILLED (1) |
| `W03` | — | KILLED (142) | KILLED (1) |
| `W04` | — | KILLED (142) | KILLED (1) |
| `W05` | — | KILLED (142) | KILLED (1) |
| `W06` | — | KILLED (142) | KILLED (1) |
| `W07` | — | KILLED (142) | KILLED (1) |
| `G01` | — | KILLED (142) | KILLED (1) |
| `A01` | — | KILLED (142) | KILLED (1) |
| `A02` | — | KILLED (142) | KILLED (1) |
| `A03` | — | KILLED (142) | KILLED (1) |
| `A04` | — | KILLED (142) | KILLED (1) |
| `A05` | — | KILLED (142) | KILLED (1) |
| `P01` | — | KILLED (142) | KILLED (1) |
| `S01` | — | KILLED (142) | KILLED (1) |
| `H01` | KILLED (403) | — | KILLED (1) |
| `H02` | KILLED (403) | — | KILLED (1) |
| `H03` | KILLED (403) | — | KILLED (1) |
| `H04` | KILLED (403) | — | KILLED (1) |
| `H05` | — | — | KILLED (1) |
| `H06` | — | — | KILLED (1) |
| `H07` | — | — | KILLED (1) |
| `H08` | — | — | KILLED (1) |
| `H09` | — | — | KILLED (1) |
| `H10` | — | — | KILLED (1) |
| `H11` | — | — | KILLED (1) |
| `H12` | — | — | KILLED (1) |
| `H13` | — | — | KILLED (1) |
| `H14` | — | — | KILLED (1) |
| `H15` | — | — | KILLED (1) |
| `H16` | — | — | KILLED (1) |
| `MY3` | — | — | KILLED (1) |
| `MY4` | — | — | KILLED (1) |
| `MY5` | — | — | KILLED (1) |
| `MY7` | — | — | KILLED (1) |
| `MY9` | — | — | KILLED (1) |
| `MY10` | — | — | KILLED (1) |
| `MY11` | — | — | KILLED (1) |
| `MY12` | — | — | KILLED (1) |
| `MY13` | — | — | KILLED (1) |
| `MY15` | — | — | KILLED (1) |
| `R01` | — | — | KILLED (1) |
| `R02` | — | — | KILLED (1) |
| `R03` | — | — | KILLED (1) |
| `R04` | — | — | KILLED (1) |
| `R05` | — | — | KILLED (1) |
| `R06` | — | — | KILLED (1) |
| `R07` | — | — | KILLED (1) |
| `R08` | — | — | KILLED (1) |
| `R09` | — | — | KILLED (1) |
| `R10` | — | — | KILLED (1) |
| `R11` | — | — | KILLED (1) |
| `R12` | — | — | KILLED (1) |
| `R13` | — | — | KILLED (1) |
| `R14` | — | — | KILLED (1) |
| `R15` | — | — | KILLED (1) |
| `R16` | — | — | KILLED (1) |
| `R17` | — | — | KILLED (1) |
| `R18` | — | — | KILLED (1) |
| `R19` | — | — | KILLED (1) |
| `R20` | — | — | KILLED (1) |
| `R21` | — | — | KILLED (1) |
| `R22` | — | — | KILLED (1) |
| `R23` | — | — | KILLED (1) |
| `R24` | — | — | KILLED (1) |
| `O1` | — | — | KILLED (1) |
| `O2` | — | — | KILLED (1) |
| `O3` | — | — | KILLED (1) |
| `MY10-literal` | — | — | KILLED (1) |
<!-- /r7-evidence -->

The literal MY10 edit removes the preliminary source-setting check. The
capacity check still refuses the dump, and the fixture detects the
changed refusal label.

## Required disclosures

**Material findings.** The change map and the two routed Serious
Challenges record the material findings. The setup-repair run exposed a
legacy witness transaction requirement, a PostgreSQL setting unsuitable
for a role-override witness and missing fixture constructor arguments.
Those were test setup repairs. The capacity negative was strengthened
once the first witness worked, to use a checksum-enabled verifier and
an actual prepared transaction with one test-only prepared slot. A second
inventory pass covered standalone catalog objects and caller-chosen low
large-object OIDs. The first focused mutation driver lacked R01–R24
test locators in its input table. It was corrected to read the older
machine-readable summary and rerun the final candidate. A background-shell
replay also inherited an ignored SIGINT and failed five stop fixtures. The
runner now restores the normal signal dispositions before invoking the test
interpreter. The five tests passed on the unchanged delivery snapshot with
that correction. The evidence table records each run under its own scope.
No agents were launched. Tools supplied fixture results
and hash checks. There were no material scientific findings about a
model, estimator or the v5 comparison semantics.

**Realized results and null envelope.** This work ran and reviewed
engineering fixture results and prepared a D4 review packet. It made no
gate admission or acceptance. The examined boundary includes launch
and stop order, capacity and inventory readback, initializer fingerprints,
selection bytes and identities, anchor checkpoint pacing, deadline refusal
and the bounded SQL stage operation. The deliberately held verifier
restore including COMMIT, largest admitted sizes, full in-flight WAL
transients and quota geometry, installed cross-UID and cgroup placement,
native birth, fail-closed restart, and the entire one-hour reader window
remain outside the examination. The materiality basis is whether a
change can affect write admission, exclusions, key custody, a writer
limit or the archive comparison under 0.42 §B3, the E24 decision, the
B-0d r4 binding and the proposed capacity r6 obligations.

**Variants, selection and lineage.** The engineering lineage starts at
`7ded8ac` and its review at `b5842f8`. The review's 35 guard-removal
variants and the r6 campaign's 54 distinct recorded controls form 89
unique mutations. The 54 already include R01–R24. R05's earlier repeat is
one fault. The earlier H01–H08 controls retain their names and the review's
different H01–H08 edits are listed as `new-H01`–`new-H08`. C03, W05 and P01
target the same guards in revised code. The mutation criterion is a failing
assertion at the targeted guard on an otherwise successful baseline with
the selected modules complete. This run evaluated six unmutated code or
test states: the initial working-copy fixture run and five frozen
snapshots. In order, the frozen states corrected fixture setup, used a
real capacity negative, expanded the verifier catalog check, added the
low-OID large-object refusal and isolated the live-postmaster witness.
Each refinement followed the observed setup result or a review of the
guard's coverage. The final two snapshots have identical executable source.
The baseline and fault replays reuse the same synthetic fixtures. There
is no held-out data or statistical or scientific model selection.
