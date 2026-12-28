# UPMS increment 16c · P106 third repair

28 December 2026 · P110 · SSDP 7.2.1 · D-249 point 9 · T177/W-123 · schema 51 · source +187/−100 against merged P110.
D4 §18 carries 0.85 Amendment 9's rule. “After a restore with the online replica enabled, refuse memory
reads, captures and changes until the new secondary is proved.” Diagnostics and cached inventory
answer. §§8.2, 14.2, 14.4 and 14.5 govern
capture, log repair, restore and disable.

**Gate B.** Reinstated `instance_layout.py` and its test byte for byte from F175. The layout digest is
`b8e4026a78920f37b563ab29a1e2e3a939cd57c0315524d02828fbc9b12b7a8c`. Matched all 14 loader constants
to source bytes and compared the owner tool, 23 Gate B modules and 30 owner records to F175.
`gateb-pins.log` lists edited paths that also appear in dated service-build manifests. A former mirror
or a shared root can carry the mark as a staging-directory extended attribute. It adds no inventory
entry. A restore that copies named payloads creates a fresh store. The checker refuses an old loose mark.

**Custody.** The standby endpoint comes from configuration. A half-second wait for one shared mirror
probe can leave an unknown binding. Startup and replacement record custody before replica work, enable records it with
the switch, and retry resolves unknowns. Inventory and deletion accounting retain unknown and former
holds. Attestation requires a known target. An uncataloged repository shows unknown. Startup defers
its scan, and base and WAL publication require per-artifact records. A waiting restore keeps its refusal
before any new probe.

**SERIOUS CHALLENGE.** Unconditional reads conflict with D4 §14.3 and core §13. `expand` and
`deletion_status` require a committed release record and can answer `release_unavailable`. Backup
inventory shows unknowns during the outage. Completed startup replay opens the dispatch gate before
reporting custody failure. The separate restore gate still applies.

**Replay.** The request-boundary double lacked an operation state and the custody query's shape.
Authenticated replay now names missing state as log damage. Store faults still propagate and
the disable pass can answer the original request.

**Evidence.** All 15 requested modules passed across 435 core and 477 Gate B tests. Unix sockets
worked, including both W-39 outage cases and all 10 source-version cases. A mixed B3 run hit a child
descriptor denial. Native B3 passed all 145 and cleared seven prerequisite skips. No required test
remained sandbox-blocked. All 5,094 anchors held. All 13 planted faults failed at their intended
assertions. Logs are in `scratch/logs/`.

**Material findings and limits.** T84 distinguishes an unproved repository from an empty artifact
catalog. The first replica run also exposed an untracked standby double. No agents ran. One repair
lineage with six new and seven carried single-fault variants. Searched A9, D-249, Gate B records,
P35S/P94, P106 and semantic history.
Same-endpoint/path reuse and missing history remain serious challenges F-P106-01/-02. F-RP106-05/-07
remain open. No D1/D2 judgment or external issue search. Fixtures covered a stalled probe, loss
after a check and a waiting restore. Live rollout, hardware mount failure, full-window V-16 and
the full suite were outside the run. PostgreSQL streaming configured outside UPMS can precede
application admission.
