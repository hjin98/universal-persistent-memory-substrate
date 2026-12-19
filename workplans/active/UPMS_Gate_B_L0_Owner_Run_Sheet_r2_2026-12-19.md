# Gate B L0 owner run sheet r2

Use SSDP 7.2.1. Run on the disposable Gate B host as the normal owner account, before creating any scratch key. Repeat the record for each setup, including W40 and L2. The script reads host policy, sets its own core limits and dumpability, and saves one private evidence file.

## 1. Bind and export the kit

The r1 source commit is `01844f05d8c9e9f51e86746cf900f5d883fd75fb`. The r2 delivery is uncommitted. Before sampling, obtain the full r2 commit ID from the owner or integrator who binds this delivery. Record that ID as the expected commit. Supply it as `L0_COMMIT`. This is a required input. Stop if it is missing.

Get the expected SHA-256 manifest from the r2 delivery report. It lists the kit files, both sampler source files and the SC-1 decision record. Save the manifest as `L0_EXPECTED` outside the export. Use the delivery values for the check. Keep a copy with the owner record.

Use Bash and the project’s Python 3.12 interpreter. Set the placeholder values before running the block. Keep the evidence directory outside Git and all protected Gate B paths.

```bash
set -e -o pipefail
R='<repository root>'
WT="$R/.dev/wt16m"
PYTHON="$R/.dev/env/bin/python"
L0_COMMIT='<full r2 commit from owner binding>'
L0_EXPECTED='<absolute path to delivery SHA-256 manifest>'
L0_DIR="$HOME/upms-gate-b-evidence/SETUP-ID"

test "$L0_COMMIT" = "$(git -C "$WT" rev-parse --verify --end-of-options "$L0_COMMIT^{commit}")"
test -s "$L0_EXPECTED"
"$PYTHON" --version
umask 077
mkdir -p "$L0_DIR"
L0_EXPORT="$(mktemp -d "$L0_DIR/export.XXXXXXXX")"
git -C "$WT" archive "$L0_COMMIT" | tar -x -C "$L0_EXPORT"
(cd "$L0_EXPORT" && sha256sum --check --strict "$L0_EXPECTED")
cd "$L0_DIR"
```

Expect an exact commit match, Python 3.12, and `OK` for every manifest row. On any failure, stop before sampling. Use only the verified export for code and templates. Keep it private and free of edits. On a repeat run, make a fresh export and keep the earlier evidence.

The sample must report these three hashes. Also check them against the manifest.

| Sample field | Expected SHA-256 |
|---|---|
| `kit_sha256` | `61b89c3dc649a60d62832463f2975185ad888607ec8b8d41608e46f4d0dada0b` |
| `sampler_sha256` | `d16b221c3873f06f579f9f32cee4f90eae3b906d933dd9af60b11929d64c015f` |
| `entry_sha256` | `f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515` |

## 2. Open the owner records

Read the [OD-2 decision](UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md) and [applied check](UPMS_Owner_Decision_Gate_B_OD2_Applied_Check_2026-12-19.md). Copy the templates from the export. Link the setup from the running W25 log if the host already has one.

```bash
ACTIVE="$L0_EXPORT/workplans/active"
cp -n "$ACTIVE/UPMS_Gate_B_L0_Policy_Qualification_Record_Template_r2_2026-12-19.md" l0-policy.md
cp -n "$ACTIVE/UPMS_Gate_B_W25_Continuity_Log_Template_2026-12-19.md" w25-continuity.md
```

Record the owner, host, setup, and expected and observed commit and hashes. Record how the owner will account for changes and reboots over all outstanding key lifetimes. Keep existing entries on a repeat run.

## 3. Take and verify the sample

### Optional observation before reboot

Before the `nohibernate` reboot, the owner may run the sample command below once with the host as it stands. Label the file **before reboot, observation only**. Record the sample filename, UTC, boot ID, both raw power readings and the hibernation verdict. This step observes hibernation as exposed by the kernel. It supplies no W23a refusal credit and starts no W25 period. Skip it if the host has already rebooted.

### Qualifying sample after reboot

Boot with `nohibernate` before taking the qualifying sample. Record the old and new boot IDs where available and the kernel option as the means of meeting OD-2. Verify the raw `/sys/power/state` and `/sys/power/disk` readings in the sample. A state without `disk` or a disk mode of `[disabled]` satisfies the shipped supervisor check. Hold if the sampler still reports a violation or unknown.

Run from the evidence directory. Use the script in the verified export.

```bash
cd "$L0_DIR"
status=0
"$PYTHON" -IB "$L0_EXPORT/ops-draft/upms-l0-qualify.py" || status=$?
printf 'Sample exit code %s\n' "$status"
```

| Exit | Meaning |
|---|---|
| 0 with `Saved` and a verified `OK` record | Clean sampler observation. |
| 1 with `Saved` and a verified `HOLD` record | Complete observation. Hold provisioning and record the reason. |
| 2, any other status or inconsistency, or no `Saved` line | Incomplete. Hold provisioning. Preserve any errors or files for diagnosis. |

Use the exact filename shown after `Saved`. Compare the two payload digests.

```bash
L0_SAMPLE='<filename from Saved>'
head -n 1 "$L0_SAMPLE"
tail -n +2 "$L0_SAMPLE" | sha256sum
```

Check the sample’s three source hashes against the values in §1. Record the expected and observed values. Confirm `source` is `live_host`, `host_id` matches the host, and `w23a_live_refusal` is `NOT_RUN`. A clean sample has matching boot IDs, all seven statuses `OK`, and no process protection error. Record any mismatch, missing reading, failed status or process protection error. Keep the original file and payload hash.

The raw readings are separate reads in the same window. The sampler’s statuses come from its own reads. The record includes no swap paths. `dumpable` and `core_limit` describe the sampler process.

## 4. Record W23a status

**The live fault table is open for B-3 and L3.** It was pending SC-1 at review. The [owner’s SC-1 decision](UPMS_Owner_Decision_Gate_B_L0_SC1_Live_Refusals_2026-12-19.md) assigns L0 the clean live sample and fixture refusal credit. It assigns live refusals to B-3 and L3 under separate owner authorization. The sampler only reports policy. Owner setup can write state before its policy check and can reach key creation if the expected fault is absent. Keep setup out of L0 sampling.

Under D-147, the live sample qualifies only the supervisor sampler. The owner tool’s separate `policy_failures` has fixture coverage from its existing W23a stub test and the r2 cross-check. The cross-check compares the five shared host predicates. Its recorded parser differences leave any general equivalence claim open. The supervisor fixture takes sampler results through the shipped PREPARE guard in an enrolled fixture. That evidence is for the enrolled fixture boundary.

Use the fixture results bound to the exact kit and tested sources. If repeating the L0 kit fixture test, use the verified export.

```bash
(cd "$L0_EXPORT" && PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 \
  nice -n 19 "$PYTHON" -m tests tests.test_gateb_l0_kit)
```

Expect `OK` and `Fixture sentinel: zero real-host probes`. Keep the affected evidence open on failure or skip. No live fault execution is part of this run sheet.

| W23a case | Reading for planning | Clean reading or restoration evidence |
|---|---|---|
| Swap | An active row. | Empty swap table. |
| Resume device | A nonzero device. | `0:0`. |
| Hibernation | A `disk` state and enabled disk mode. | No `disk` state or `[disabled]`. |
| Crash kernel | Loaded, `1`. | Unloaded, `0`. |
| Core pipe | A pipe pattern. | Saved regular-file pattern. |
| Core socket | An `@` pattern. | Saved regular-file pattern. |
| Unreadable core pattern | A failed read at the caller. | A successful normal read. |
| Dumpability | Nonzero value at the caller. Owner setup sets its own value before its check. | Zero at the assigned boundary. |
| Core limits | Nonzero hard limit, or nonzero soft and hard limits, at the caller. Owner setup clears both before its check. | Both zero at the assigned boundary. |

## 5. Record the disposition

After the clean post-reboot sample, record the start of the standing policy on that boot. Complete the L0 record and open or update the W25 log before any key. Record the OD-2 statement, sample, W23a fixture evidence and SC-1 decision. A later clean sample leaves any earlier continuity gap open. The owner records the disposition. An open required item holds the setup.

## Change map from r1

| Finding | Change |
|---|---|
| F-2 | §1 binds the expected commit and checks the delivery hashes in a fresh export. §3 compares sample hashes to those values. |
| F-3 | §4 marks the live evidence boundary and names the owner fixture tests. |
| F-4 | §3 defines the saved and incomplete exit outcomes. |
| F-6 | §§1 and 3 describe the separate directory, host ID and raw readings. |
| F-7 | §§3 and 4 add the optional before-reboot observation and mark the fault table open for the stages named in the SC-1 decision. |
