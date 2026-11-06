# UPMS Gate 0 Probe Results, Change History (Revision 2 → 3)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 3 repairs F-G0-66 of the Codex review of package 1.8. Each replaced passage is quoted verbatim; applied in order to revision 2, the edits give revision 3 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md` | `7526e5c6f161550254640496fe1afb020978dce433ba44699e052450c162bd93` |
| `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3.md` | `594c0631bf32a5ab06ebce8882c34743d01f8fc0a8732e887a25810e1a112805` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-66 | Telemetry trace rerun with exit status, session marker and observation marker retained; lineage updated | §2 P-7, §4 |

## Edits

### R.3.1 title

Was:

````text
# UPMS Gate 0 Feasibility Probe Results, Revision 2, 6 November 2026 (P-1, P-4 to P-7, P-9)
````

Now:

````text
# UPMS Gate 0 Feasibility Probe Results, Revision 3, 6 November 2026 (P-1, P-4 to P-7, P-9)
````

### R.3.2 header

Was:

````text
Revision 2 replaces `UPMS_Gate0_Probe_Results_2026-11-06.md`
````

Now:

````text
Revision 3 changes only the P-7 telemetry evidence, after the Codex review of package 1.8 (`UPMS_Gate0_Specification_1_8_Independent_Review.md`, F-G0-66); its change map is `UPMS_Gate0_Probe_Results_2026-11-06_Revision_3_Change_History.md`. Revision 2 replaced `UPMS_Gate0_Probe_Results_2026-11-06.md`
````

### R.3.3 P-7 telemetry (F-G0-66)

Was:

````text
**Telemetry:** a retained `strace` of `connect()` calls shows one outbound inet connection attempt by default, one with `onnxruntime.disable_telemetry_events()`, and **none** with `ORT_DISABLE_TELEMETRY=1` (`summary.txt`);
````

Now:

````text
**Telemetry:** a retained `strace` of `connect()` calls (rerun with each workload's exit status, a session-created marker and an 8-second observation marker, all retained) shows, for three workloads that each exited 0, created their session and completed the observation, one outbound inet connection attempt by default, one with `onnxruntime.disable_telemetry_events()`, and **none** with `ORT_DISABLE_TELEMETRY=1` (`summary.txt`, `*.out`, `*.err`); the telemetry warning ONNX Runtime prints appears in the first two workloads' error output only;
````

### R.3.4 P-7 lineage

Was:

````text
P-7, two runs at 4 threads with rounded confidences before the telemetry switch, three with rounded confidences after it (revision 1's outputs, in Git history), three with unrounded confidences (retained), and one telemetry trace (retained);
````

Now:

````text
P-7, two runs at 4 threads with rounded confidences before the telemetry switch, three with rounded confidences after it (revision 1's outputs, in Git history), three with unrounded confidences (retained), one telemetry trace without workload markers (revision 2's, in Git history) and one with them (retained);
````
