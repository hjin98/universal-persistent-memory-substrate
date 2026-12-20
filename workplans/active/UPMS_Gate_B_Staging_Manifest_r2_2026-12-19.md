# UPMS Gate B closed fixture staging manifest r2

19 December 2026 · SSDP 7.2.1 · Codex · Closed baseline

The reviewed baseline is `19177beabdbc8d6886b95a60a147c19d7435cb4b`.
The historical checkout field is `bb3bc6aef0cc0c8241d907304e132558febd98b6`.
The staging fixture reproduced all 178 entries and the inventory digest
`652d568cd7488ed7a63dbd2b30dfb87bae3c61bf539eab68cc7410be3f51d748`.
The installed owner fixture refused authorize before its store changed.
The fixture sentinel reported zero real-host probes.
[Reviewed r1 manifest](UPMS_Gate_B_Staging_Manifest_r1_2026-12-19.md)

## Reproduction and comparison

From the worktree use the pinned suite interpreter with `PYTHONPATH=src:.`.
Run `nice -n 19 python -m tests.gateb_staging --reproduce-r1 --inventory NEW_INVENTORY`.
Compare its SHA-256 to the digest above. The runner checks the historic
toolchain and fixture UID/GID and uses the exact committed baseline.
Its default checkout field instead identifies the current checkout.

The historical selector is a documentary inventory with an empty enabled
list. This draft adds the read path to the new installed READER entry.
The outer switch, selector checks and independent adapter action gate
keep the path closed. Fixture tests exercise absent, closed, enabled-text
and malformed selector inputs. This replays the closed historical tree.
The candidate's open-configuration leg requires an approved restage
with the actual launcher, sinks and full-demand producer.
[Staging rebind table](UPMS_Gate_B_Staging_Manifest_r1_2026-12-19.md#rebind-before-enabled-use)

## Change map from r1

F-10 identifies the proposed consumer and the open leg. F-11 records
the comparator and exact reproduction. The two owner decisions govern
the candidate delta. Both historical closed inventories remain reproducible.

## Exact bindings

| File | SHA-256 |
|---|---|
| `tests/gateb_staging.py` | `6ff1363b9a83b20ac8d2537169b0f5d838c69812a3bb6197b424d761b487709e` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `tests/test_gateb_b3_glue.py` | `bf368d89a0c5ec6defa59be36ddef0971cac45e6e813205502bf40c996b4c9a5` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r1_2026-12-19.md` | `d4d62c67990a739bd872c4cd809ee817b359a392117945a9c75cf71189663c36` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md` | `c95aec3a870207fd03d93241c1b7e3d2316c8cc91c703ae52726c94b0e302e8b` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
