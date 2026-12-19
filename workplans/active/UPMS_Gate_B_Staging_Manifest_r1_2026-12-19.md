# UPMS Gate B closed fixture staging manifest r1

19 December 2026 · SSDP 7.2.1 · Codex · Fixture staging evidence pending cross-family review

R is the repository root. W is `R/.dev/wt16m`. F is a fresh private fixture root.
The branch is `upms-increment-16c-merged`. The source baseline is
`19177beabdbc8d6886b95a60a147c19d7435cb4b`. The final staging checkout was
`bb3bc6aef0cc0c8241d907304e132558febd98b6`. The intervening commits added OD-2 records and updated the
workplan index. The script verified the source bytes against the pinned baseline.

The [owner ratification](UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md)
binds B-0d r2 and [Candidate 2](UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md).
The installer checked all 37 distinct path and SHA-256 pairs in the
ratification and the B-0d r2 table, including the owner tool. It checked the runtime
closure against Git blobs from the ratification commit. The generated inventory records
178 nodes, their hashes or symlink targets, owners and modes. It also records
the reviewed hash map. Its SHA-256 is `652d568cd7488ed7a63dbd2b30dfb87bae3c61bf539eab68cc7410be3f51d748`.
The file is `staging.json` next to the run report.

From W, run `nice -n 19 python -m tests.gateb_staging --inventory NEW_INVENTORY`
with `PYTHONPATH=src:.` and the pinned test interpreter and PostgreSQL tool directory.
The staging script is `tests/gateb_staging.py`, SHA-256
`85ea90dbd2c5ccfeda69bb230e8c35268a1bf6785ddba174f1767c64a560fbe4`.
It makes F under the committed fixture binding and removes the disposable tree after
checking it. GCC 11.4.0 built the B-0d library with
`-std=c11 -O2 -Wall -Wextra -Werror -fPIC -shared`. The binary hash below binds
this build. Ratification fixed the source bytes. The library, unit and new selector
have fixture-generated metadata.

## Principal artifacts

Paths are relative to F. The staged files below had UID and GID 1000. F was mode 0700.
The source closure kept each Git executable bit. The host-check alias was a relative
symlink with the Git-bound target `../../tools/hostcheck/upms_hostcheck.py`. Setup under
the owner fixture generated the installed owner and unit. The script compared the
installed owner bytes with the ratified source and checked both files' modes and
ownership. It wrote the two closed configurations and read back every staged record.

| Path | Role | Mode | SHA-256 |
|---|---|---|---|
| `src/upms/gateb_b0d_birth.c` | Ratified birth source | 0644 | `190c7257ce64f5cfd916f6097a9c00faaaeda6b9c2d64519731dba05125de9eb` |
| `usr/local/lib/upms-gateb/gateb_b0d_birth.so` | Fixture native birth library | 0555 | `be91cd6eba017cbc51330c7dd9ed28f40260db507b1db8b2b6d1e3e0dea5efd2` |
| `src/upms/gateb_b0d_launch.py` | Ratified launch and pins | 0644 | `3dbe6a64825da2ad8c1a40e291d233bd55e9e12ef32a8dda0981f83c4b6d66b6` |
| `src/upms/gateb_b0d_close.py` | Ratified last-use and close guards | 0644 | `47bdb47760af8a33f316d0c26e87ded67e4dd0c5650880fc7ddc25dac9e095e9` |
| `src/upms/gateb_b0d_lock.py` | Ratified POSIX helper | 0644 | `fada932d51293a038302290863a977421a2321945bc9c2849e554d4de07ad99f` |
| `src/upms/gateb_b0d_cutover.py` | Ratified isolated verifier | 0644 | `d2ffe5bb7bff78bada94da550348704d51ffe96d3818b075a5409151579ad183` |
| `usr/local/lib/upms-gateb/gateb_lock.py` | Installed legacy helper | 0644 | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `usr/local/lib/upms-gateb/gateb_protocol.py` | Installed frozen model | 0644 | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `usr/local/sbin/upms-luks` | Installed owner tool | 0755 | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `etc/systemd/system/upms-luks.service` | Owner boot unit | 0644 | `23d711cbd5c330307f8ec33876ee6f87874b1a7593978548fa9e250afc36f2f3` |
| `etc/upms-luks.d/gate-b-enable` | Legacy switch, disabled | 0644 | `b5ea375becd3088862c16fc97fe379532c583079829fcf1fdcb549e6808262fb` |
| `etc/upms-gateb-successor.json` | Named path inventory, empty enabled list | 0600 | `1d4a6c655060cfae19245f03287acbd4b811f9039e1dc7b66833abc346efef98` |
| `src/upms/cli.py` | Supervisor CLI entry | 0644 | `45943d0e37dd3953c54c2d98339a873b8e1b3a0a31b20aa196ad1d3ae78c1d4e` |
| `src/upms/daemon.py` | Daemon and restore-job entry | 0644 | `b162890389ed1556e232b9660bfc8a0f9824688ab6cccb8faf835c47b6e567fa` |
| `src/upms/gateb_entry.py` | Supervisor and host routing | 0644 | `f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515` |
| `src/upms/upgrade.py` | E23/E24 CLI and PostgreSQL launcher | 0644 | `edf5fff2c774a403613f7d8036a7d6f8736481b746322e252ec9be405d4b7bec` |
| `src/upms/upgrade_capture.py` | E24 capture and verification entry | 0644 | `2bbd9dadb3ca74f121a333e23770671798ac4079e55e05857704b1c37ac79b0c` |
| `tools/hostcheck/upms_hostcheck.py` | Host check, fixture-root arguments | 0644 | `efea55a61ead7821ec57c959d47816205445de2198b5dcbb2bfe6a561e42d6e2` |
| `tests/__main__.py` | Committed test launcher and sentinel exit | 0644 | `b8ba78dc5b7f41b1e2c9f23a98d5196f96dbfb1a2755633b7f0c17b84a9575d8` |
| `tests/fixture_host.py` | Committed fixture binding | 0644 | `973b6369ca220dca87a090d3edf354b2796f759b4d92c4c7d7374c8aab64c1b4` |
| `tests/gateb_site/sitecustomize.py` | Committed host probe sentinel | 0644 | `7395276a06d5892f6c81e290ca4f82c6e7a1a3610606857caec69ffe40b931fc` |

The sole unit's entry is `/usr/local/sbin/upms-luks open --owner-user fixture-owner`.
The fixture harness uses F for that path, passes `--stub F` and uses the committed
command shims. The independent staging control invoked the installed owner with a closed
switch and checked refusal before its store changed. The supervisor controls used fresh
M/E fixtures and the unchanged entry code.

## Executable identities

| Entry | Mode | Observed UID:GID | SHA-256 of executable bytes |
|---|---|---|---|
| GCC 11.4.0 | 0755 | 65534:65534 | `8523dc4c746ae72c8c27e437c272fd7d7065cca9274a16d06d2d09895d5501dc` |
| Owner shell, `/bin/bash` | 0755 | 65534:65534 | `59474588a312b6b6e73e5a42a59bf71e62b55416b6c9d5e4a6e1c630c2a9ecd4` |
| Owner interpreter, `/usr/bin/python3 -I -S` | 0755 | 65534:65534 | `badbe6a9bedb0a7c3ac0effa50119a7b55c20437fb921c67f871052f5d6467b9` |
| Supervisor suite interpreter, pinned Python 3.12.16 | 0775 | 1000:1000 | `dafe7bcc253e220a4a48773b5a8a5ae87864c5b77e71c7fea5a87994154d2dfb` |

These rows describe the fixture invocation. Installed loader and library identities,
privileged ownership and package provenance still need binding. The fixture selected
no enrolled workload executable. The draft records its static test workload separately.

## Rebind before enabled use

| Scope | Exact binding still needed |
|---|---|
| F-launch | Scoped entry and effective configuration, full-demand READER caller, workload and interpreter or loader and dependencies, pipes and sinks, key-free launch owner, delegated parent and attempt backend, binary, sibling and process producers. Bind direct and mediated callers to the same lock namespace. |
| F-selected | S removal, request publication and recovery, O direct close and stores, lock callers and scoped last-use checks, close and fence retirement, boot/open, successor and S ADOPT. Bind N-2 and N-3 in the separate close glue. |
| F-capture | Actual reader, capture, sealer, copy writer, verifier, rotation, restart and reacquisition. Bind the named entries and independent full-demand guard. Recheck B-3 bytes and sinks. |
| M2/E2 and L-act | Approved installed tree and interpreter/loader bindings, unit ordering and cgroup delegation, all O/H/S and adapter helper callers, persistent boot fence, exact v7 seal, installed permit, cutover and pre-privilege checks. |
| Every re-stage | Verify ratified sources and generated or copied bytes, modes, ownership and path identities. Review the manifest for that exact installed set before opening a fixture path. |

The selector lists F-launch for B-3 launcher and sinks, F-selected for B-4 retirement,
and F-capture for B-5b capture. Its enabled list is empty. Other entries retain the
reviewed closed implementation. The sentinel reported zero real-host probes for the
final staging run.
