# UPMS Gate B R13 r12 · Round A0 stop report for disposition r3

21 December 2026 · SSDP 7.2.1 · Codex

## Decision

**NO-PASS at Step 0.** SC-R13A-1 remains open. The r3 reading permits a service using a single mount view to retain a pathname whose placement changes when the owner mounts scratch. The review gives two independent cases, the first effect in the daemon, and replacement text requiring prospective disjointness under a verified common lookup root and namespace.

Branch `upms-increment-16c-merged`, HEAD `7f683953668349cd4c48c1e4d874f0b5a38f9c5f`. The product, tests and owner tool match `a25a22883150fdb4159d193c280efab66fc86f4b`. The r3 review was written before any product or test edits. Its SHA-256 is `d00b93e64730608dee0e78051d197770afa9b9f6b326a1812ab4909e7ab6963a`. [Disposition r3 review](UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r3_Sol_Review_2026-12-21.md)

E-1–E-3, U0 and the C1 A5 witnesses remain pending. F-RB1E-01's E19 witness and F-RB1E-02's three mutant anchors also remain pending. The stop occurred before A0, Part A and Part B. All ratified holds carry. Two index rows record the review and this stop. There were no Git writes.

## Gate evidence envelope and lineage

Prepared source-level gate evidence from the bound r3 and r12 texts, owner ratification, predecessor disposition reviews, and the current entry, owner, lock, census and witness sources. The Linux and CPython primary references establish pathname semantics used in the source analysis. No agents were launched. No owner invocation, fixture, mount, mixed-generation handoff, installed operation, storage v2, quota, census or crash test ran. The repository's named skill files and saved memories were outside the permitted read scope.

The proposed disposition lineage is r1 → r2 → r3. The current subject was one disposition, r3, against one unchanged product baseline. The two new schedules vary independent environment conditions in static reasoning. The criterion is whether an entrant without S can reach scratch under the stated admission, mount and population checks. No code or test variant was built, run or selected. The replacement text is a review proposal.

The requested scratch directory `R/.dev/logs/s16cimpR13a0b/` was available. No test scratch, private device tree, PostgreSQL configuration, or `upmspg*` temporary directory was needed or created for this stop. The host load was sampled once. No heavy run followed.

## Findings, mutant replay and file SHA-256

| Finding | Severity | Disposition |
|---|---|---|
| F-R13AD3-01 | High | Filesystem-equivalent prospective slot names can lead to the single owner mount despite the two spelling tests and an ordinary-device observation. |
| F-R13AD3-02 | High | A different lookup root in the same mount namespace can lead to the sole owner mount from a locally off-slot pathname. |
| F-R13AD3-03 | Medium | The W12 order can carry only with a proof of off-scratch disjointness through the first endpoint effects. |
| F-R13AD3-04 | Low | U0 needs distinct refusal reasons for positively scratch and unresolved placement. |

Zero mutants applied, killed, survived or classified as equivalent in this turn. No test modules were edited. The historical W12 result belongs to the r2 review.

| Module | Executed | Passed | Failed | Skipped |
|---|---:|---:|---:|---:|
| `tests.test_gateb_routing` | 0 | 0 | 0 | 0 |
| `tests.test_gateb_integration` | 0 | 0 | 0 | 0 |
| `tests.test_gateb_enablement` | 0 | 0 | 0 | 0 |
| `tests.test_gateb_host` | 0 | 0 | 0 | 0 |
| `tests.test_gateb_storage` | 0 | 0 | 0 | 0 |
| `tests.test_gateb_owner` | 0 | 0 | 0 | 0 |
| `tests.test_backup` | 0 | 0 | 0 | 0 |
| `tests.test_archive_ops` | 0 | 0 | 0 | 0 |
| `tests.test_restore` | 0 | 0 | 0 | 0 |
| `tests.test_restore_assembly` | 0 | 0 | 0 | 0 |

| File | Before | After |
|---|---|---|
| `workplans/README.md` | `c0280573c3aeaddc6c676283fce153431326e77fd4e956f2b6f3afaa917da4ff` | `d18e9b46c23154853322ace0c514024827e106e724a85d3c7364e24b1fcee5b1` |
| `UPMS_Gate_B_R13_r12_Scratch_Use_Exclusion_Disposition_r3_Sol_Review_2026-12-21.md` | Absent | `d00b93e64730608dee0e78051d197770afa9b9f6b326a1812ab4909e7ab6963a` |
| `UPMS_Gate_B_R13_r12_Implementation_Report_A0_r2_2026-12-21.md` | Absent | Detached end-state digest in the delivery message |
