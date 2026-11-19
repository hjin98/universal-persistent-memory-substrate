# Gate 0 feasibility probes

Scripts and retained outputs for the probes of the pilot profile (`workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_9.md` §6). The results and their reading are in `workplans/active/UPMS_Gate0_Probe_Results_2026-11-06_Revision_2.md`; this directory is evidence, not authority. Every probe uses synthetic data only.

| Script | Probe | Output in `results/` |
| --- | --- | --- |
| `p1_storage.py` | P-1 storage durability under process kill | `p1.json` |
| `p1_migrations.py` | P-1 migration step: the implementation's schema migrated, interrupted migrations, and acknowledged commits through the committer under postmaster kills, each recovered result compared with the acknowledged one (identity, position, decrypted content) and positions checked to increase in acknowledgement order (rerun 8 November 2026 on each corrected schema; the retained run names its migration digest, `ab6b2c94…` after the ninth review's repairs, F-I1-11, F-I9-02). All five interrupted-migration kills landed before the migration's commit, so they show rollback on a crash, not a crash after commit. Not shown: power loss, node loss, payload objects, a replica, a qualifying KMS | `p1_migrations.json` |
| `p4_probe_mcp_server.py` | P-4 and P-6: what Codex sends an MCP server | `p4_mcp_observations.json` (summary of the server's logs) |
| `p5_session_structure.py` | P-5: structure, never content, of Codex's session records | `p5_structure.json` |
| `p5_adapter_check.py` | P-5: a candidate capture rule on the synthetic probe sessions | `p5_adapter_check.json` (expected prompts in `p5_adapter_expected.json`) |
| `p6_byte_bound.py` | P-6 sanity check of the byte bound on two public tokenizers | `p6_byte_bound.json` |
| `p7_processors.py` | P-7 local processors | `p7_threads1.json`, `p7_threads4.json`, `p7_threads8.json` |
| `p7_telemetry_trace.sh` | P-7: ONNX Runtime outbound connection attempts, traced with `strace` | `p7_telemetry_trace/` |
| `p6_hook_logger.py` | P-6: what a Codex hook receives (not yet run with trusted hooks) | — |
| `p9_purge_proxy.py` | P-9 single-segment purge, on a proxy segment | `p9.json` |
| `p14_provider.py` | P-14 provider behaviour (profile 0.54 §6): single-copy publication under unique names, verification by provider hash and by download, hard-deleted replacement, and an upload killed mid-way, on random test bytes in one probe folder of the owner's rclone remote (`upms-gdrive:`, scope `drive.file`). Results are read in `workplans/active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `p14.json` |
| `p15_refresh_token.py` | P-15 refresh token under the per-run copy (profile 0.58 §6): two private copies of the rclone configuration made with the archive writer's own `_snapshot_config`, their access-token expiry set in the past, one listing with each (`--config`, `PATH`-only environment), then fail / inconclusive / pass by precedence; copies removed only after a pass, otherwise kept until `cleanup` finds the original lists again. Prints no token, token digest, subprocess output or configuration path. Tests: `test_p15_refresh_token.py` (fake rclone, no network) | `p15.json` (run 19 November 2026: pass; read in `workplans/active/UPMS_Gate0_Probe_P15_Refresh_Token_2026-11-19.md`) |
| `p13_stage1_round_trip.py` | P-13 stage 1 (profile 0.58 §6, without restore, which is not built): an F-ENV-like seeded corpus through the real capture path in a throwaway instance, one archive build and publication (partial name, verification, server-side move) to a probe folder on the owner's remote, discovery and validation with only the probe kit and the target, the test restore, payload decryption and a row-for-row comparison of every archived table with digests taken before the build; sizes and times recorded. Tests: `test_p13_stage1.py` (small corpora, a local target and an rclone `local` remote) | `p13_stage1.json` (run 19 November 2026: stage-1 round trip **pass**, not a P-13 pass; `UPMS_Gate0_Probe_P13_Stage1_2026-11-19.md`) |

**Environment.** A conda-forge environment (`conda-explicit.txt`; create it with `conda create -p ENV --file conda-explicit.txt`) plus the pip packages of `pip-freeze.txt`, and `intfloat/multilingual-e5-small` at revision `614241f622f53c4eeff9890bdc4f31cfecc418b3` (`onnx/model.onnx`, `onnx/tokenizer.json`). Run every Python script with `python -I`, and with `ORT_DISABLE_TELEMETRY=1` set: ONNX Runtime otherwise connects to Microsoft's telemetry endpoint.

**Socket paths.** `p1_storage.py` and `p9_purge_proxy.py` take a socket directory, which must be short: a Unix-domain socket path is limited to 107 bytes.

**P-4.** The probe server is registered for one run only with `codex exec -c mcp_servers.probe.command=… -c mcp_servers.probe.args=[…]`; no Codex configuration file is changed.
