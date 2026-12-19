# UPMS Gate B staging and B-3 glue implementation report r1

19 December 2026 · SSDP 7.2.1 · Codex · Author evidence for cross-family review

## Findings

1. **The installed F-launch path is held.** The real E24 entry in
   `src/upms/upgrade.py::_require_no_capture_retry` still stops before capture.
   `src/upms/gateb_adapter.py` gates both `Transaction.LAUNCH` and READER.
   `src/upms/upgrade_capture.py::capture_prepared` and `verify_prepared` enter that
   launch gate. A future authorized revision must route only the exact prepared and
   full-demand READER path to the re-staged launcher. It must replace the scoped
   `Server.launch` process spawn and E24 subprocess and sink use with the bound
   mechanism where those callers enter. Continuing through a legacy spawn would
   skip the launch boundary.
2. **Installed O/H/S still use v7.** The ordinary lifecycle entry in
   `src/upms/gateb_entry.py`, H's `gateb_host.lifecycle_acquisition`, and the
   owner tool's lifecycle entry use `gateb_lock`. A future authorized revision
   must route the named callers to the same ratified v8 helper and provision its
   exact file inodes, permissions and stable instance identity. The sealed
   isolated namespace in the draft covers the fixture helper callers. The
   installed v7 entries stay closed. The selected retirement request, readiness,
   intent, close, completion and fence-retirement integration belongs to the
   separate B-4 amendment. It needs the appropriate owner entry and O/S handoff
   bindings before F-selected. These are changes to protected code. Work stopped
   at these installed integration boundaries without changing those files.
3. **The actual workload and producers remain open.** The exact PostgreSQL
   configuration, loader and libraries, key-free domain, PGDATA/socket/sink
   relations, full-demand READER handoff, and service-account proc and mount
   scope were unavailable as approved B-3 bindings. Native child bootstrap
   directory opens and a fixture process tree supply local tests. They leave the
   real workload's first access, cgroup placement and complete last-use witness
   open. The draft requires these bindings before any enabled execution.
4. **A trial was rejected by the sentinel.** The added escape test tried to make a
   symlink whose text named a protected host path. The audit hook raised before
   the filesystem syscall. The corrected witness used a sibling path within the
   committed fixture host. There were zero real-host probes in the final staging
   and selected passing suites.
5. **The branch advanced during work.** Two other-session commits recorded OD-2
   and updated the workplan index. The final staging tool took the pinned
   ratification commit as its baseline, required it to be an ancestor, and
   checked the scoped bytes again. No Git writes were made by this work.

No serious challenge to the model was found in this scope. No agents were launched.
No protected repository files were changed by this work.

## Staging and fixture controls

The [staging manifest](UPMS_Gate_B_Staging_Manifest_r1_2026-12-19.md)
records the closed switch and the exact native build. All 37 reviewed hash pairs
matched. The generated inventory records 178 staged nodes. The script used a
disposable private tree and reproduced the installed owner, unit and paired
model and legacy helper. A separate installed-owner check exercised closed
enrollment before any owner store change. The [M exit](UPMS_Gate_B_M_R4_Claude_Check_and_Exit_2026-12-18.md),
[E exit](UPMS_Gate_B_E_Claude_Review_and_Exit_2026-12-18.md) and
[E check r2](UPMS_Gate_B_E_R2_Claude_Check_2026-12-18.md) supply the reviewed
predecessor exits.

| Candidate 2 §4 path | Control exercised or reason held |
|---|---|
| F-launch and F-capture | The closed switch refused installed supervisor entry. The existing inner gate separately refused E24 capture and verification, launch, work-root and sweep paths at the first-effect tripwires. The selector names only the requested B-3 and B-5b paths. No approved open configuration exists yet. |
| F-selected | Fresh installed owner rekey, retirement, close and dependent actions refused before changes. Supplied installed request, close and completion histories refused at their reached guard. Actual authorized selection, physical close and resumed effect histories are held. |
| F-prebarrier | The reviewed E23 path took PREPARE and its allowed projections before the matrix tested ordinary refusal. ABANDON with insufficient proof refused. Gate A RESCIND proof, where required, has its own condition. |
| F-compose and F-open | Retained the E closed and inner-gate controls. Fresh and supplied resumed prefixes exercised the covered owner and supervisor guards. Already-lawful same-boot open kept its existing control. Real reboot and installed v8 composition remain held. |
| F-disposition and F-release | Exact supplied disposition projection and the covered refusals ran under E. Genuine DISPOSE consumption needs S-1 and its proof producer. RELEASE has no newly authorized producer. These rows earn no positive successor credit. |
| F-teardown and F-started | Fresh and supplied resumed teardown and pre-effect migration refusals kept their existing limits. No authorized teardown, real target write or Gate C fault cut was in scope. |

The 50-test refusal run selected the independent closed enrolled matrix, the separate
inner-gate matrix, all of `tests.test_gateb_enablement` and `tests.test_gateb_routing`.
It reached real legacy entries and tested the corresponding effect tripwires and
unchanged stores. Those tests distinguish exact held effects from allowed exceptions.
They supply no first-effect credit for a successor prefix that was unreachable or only
supplied to a classifier.

## Draft checks and null envelope

The [draft amendment](UPMS_Gate_B_B3_Glue_Amendment_Draft_r1_2026-12-19.md)
binds the exact files and states what reopens it. Final
`tests.test_gateb_b3_glue tests.test_gateb_b0d` passed all 52 tests through
`nice -n 19 python -m tests`. The tests covered a failure after simulated birth,
an owner lock conflict, protected-effect refusal even after a supplied empty
observation, fresh attempt identity, native refusal of an ordinary directory,
static descriptor exec after pathname replacement, sibling replacement, and complete
and incomplete fixture task samples. The native child test used a test fork and
executed the static fixture workload. It earned child-setup credit. Real atomic
delegated placement remains open.

The realized results are staging metadata, installed refusal controls and isolated
glue witnesses. Materiality comes from Candidate 2 §3 and §4 and the carried N-1/N-4
items. The run excluded B-3 itself, enrolled workload and writer positives, physical
close, real mount and process census, reboot and power loss, live activation, production
capacity, and scientific results. The code retained the exact inventory, hash bindings,
test commands and outcome log for review. There was no D1 or D2 conclusion. Independent
review, owner ratification and exact re-staging remain open.

## Variant lineage

Six staging revisions were exercised. The initial stage rejected the tracked host-check
alias. The second admitted that one baseline alias but hit the stub's direct-parent
check. The third put that subprocess under its exact fixture TMPDIR and discovered
fresh setup leaves the switch absent. The fourth explicitly staged the disabled switch
and passed. The fifth added the independent installed-owner refusal and stopped on the
concurrently advanced HEAD. The sixth pinned the baseline as an ancestor, rechecked
the bytes and passed the new installed-owner check. Selection required the exact reviewed
bytes, verified metadata, closed configuration and untouched stores on refusal.

Four glue and witness revisions were exercised. The first used Python's missing memfd
and seal bindings and failed. The second moved sealing to C and passed. The third
added the native cgroup filesystem refusal and bounded fixture link resolution. Its
escape test named a protected path and was stopped by the sentinel. The fourth replaced
that symlink text with a sibling fixture target and passed. Selection used the same
N-1 and N-4 requirements and the same closed boundary. No held-out workload or
alternative model was selected. Repeated selectors on identical inputs were not
counted as new workflow revisions.

A broader trial included the unchanged `tests.test_gateb_protocol` on the third glue
revision. After the escape-test sentinel finding, I stopped that trial without a suite
pass. Before interruption the frozen runner reported 112 named counterfactual outcomes
from 110 distinct model digests. Those were existing model-test mutations covering
transition and proof guards. They were checked against the existing test oracles.
None was used to select the staging or glue code.
