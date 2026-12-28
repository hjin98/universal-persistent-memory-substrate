# P79 · bounded B76 repairs · 2026-12-27

Built on F163 plus the F-B76-06 order fix. Authority was SSDP 7.2.1, D4 0.85 and evidence 1.89 with Amendments 1–23
and 25–28, Amendment 27 part A only. Used ratified drafts for the affected rules, including §6.2 and §15. No schema
or contract change. B76 report SHA-256 `fc65c9ddef4c695b495fe97c7f52b63282edf5d333474c31414999cd5399e898`.

- **F-B76-02.** Rebuild and rotation reserve their request identity in `canonical.idempotency` with job admission.
  Either committed direction now rejects conflicting reuse. Removed `_unused` and its four-table search. Rebuild
  recognizes a rightful replay before new-job eligibility. Both operations expose present job state. Older job rows
  without canonical bindings remain a limit. By inspection, an archive can keep the binding without the serving
  queue row. Replay then declines with `index_not_due`. Restore replay remains unqualified.
- **F-B76-03–04.** Share the bounded, cycle-safe source and edit-link walk with authorization. Traverse those edges
  in reverse to the same hop limit for the restriction fence and staged withdrawal. Repeating a tag still fences
  and keeps staged work. Per-part dependency manifests and redundant different tags remain open.
- **F-B76-05–08.** Count custody call sites per function and correct the rb71 docstring. Keep the prior order
  repair. Assert W-62’s once-only durable saves, both W-64 negatives, U3 decoded bodies and survivor opening, and
  U7 admitted bytes with zero fresh unwraps. Inline `_settle` at both lock sites and keep reconnect ordering.

**Change size in `src` · +106 / −65** — `authz.py` +6/−15, `committer.py` +5/−5, `index_jobs.py` +53/−28,
`logged.py` +6/−10, `rendering.py` +31/−0, `scope_controls.py` +5/−7.

**Realized results.** Whole modules passed for deletion (99 including the overlap witness), hidden changes (53),
index rebuild (103), large capture (44), logged (41), and p47 (99). The readers and logged run passed 58 combined.
Long text passed 40 of 41, including U3 and both isolated 2 GiB worker cases. Its
`test_two_10_MiB_files_and_a_note_with_the_real_processes` published one E1 and three E2 parts, against three each.
Both file batches hit the key deadline. The F163 parent failed the same assertion with two E1 and three E2 parts.
D-239 records this long-input limit and leaves Amendment 27 part B open. I checked the `p79-*.txt` suite logs and
the `p79_*.txt` fault logs in `scratch/logs/`.

**Faults and variants.** All 16 final `p79_` mutants failed at their intended assertions. All 4,463 catalog anchors
validated. Evaluated 18 final states, the F163-plus-order-fix parent, P79 and 16 single-fault derivatives of P79.
One superseded lock fault also ran during development. No agents or scientific variants. The fixture envelope was
PostgreSQL, isolated Unix daemon and worker processes, synthetic clocks and data, fixture KMS and archives. No
selected socket case was blocked. This copy located `env` and `downloads` four levels up. The large-capture suite
used its default 1 MiB size. The larger override, full repository suite, pre-P79 mutant campaign, live custody,
provider, suspend and throughput qualification did not run.

**Material findings and limits.** The overlap witness verified both delivered confirmation tokens and used the
overwritten one successfully. F-B76-01 stays open for display stability, uncertain ends and session controls.
F-B76-05 still lacks the full custody race and child-lifetime controls. F-B76-07 retains W-64 equal-work, mode and
bound variants, W-90 vector, restore and holder cuts, and the other T180 cut, reassembly and import controls. The
restored rebuild binding and long-text result above go to the reviewer.

**Recorded tensions.** Searched W22/W26, local ratifications, semantic history and B76’s references against D1 1.22
and D2 1.18. Found D-209’s waiting-span and D-214’s hidden-count settlements, D-208’s SC-D205-R3-01 settlement,
editorial F-D122-01/F-D207-R3-01, and the open F-W26-01 markers and F-GB71-02 retry age. No new D1/D2 conflict
found. Hosted issues, private deliberations and older qualification logs were out of reach.
