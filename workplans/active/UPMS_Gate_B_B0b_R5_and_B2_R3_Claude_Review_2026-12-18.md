# UPMS Gate B: owner tool r5, producer contracts r4 and B-2 r3, Claude cross-family delta review

**Date** 18 December 2026 · **Protocol** SSDP 7.2.1 · **Reviewer** Claude Opus 5.5 (Anthropic) · **Author under review** GPT-6.2 Sol (OpenAI)
**Base** `6a697e7a83fe123642ab4f5a181378f9145a9145`, with the uncommitted worktree delta below. R is the repository root.

## Bound inputs

| File relative to R | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` (owner tool r5) | `272b5dd4f7bcbb63cd80233a59aed0480ef63669cd7de4232bbb60a7ea163e82` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `src/upms/gateb_adapter.py` | `258db0c690e5c5226cb0cefe1fcc83e5a166bd5ac18e977b71a53ae8ad7aff9c` |
| `tests/test_gateb_owner.py` | `19f571574852c6e0f9f0fb8fe592752bde135c9a0b43759fe626b5acc005dae5` |
| `tests/test_gateb_lock.py` | `d990b124f27b3569ae859914804a5e65a57f0892bffa2041d82b7c5120746c44` |
| `tests/test_gateb_recovery.py` | `7176cf9a1267204e461861b93a4ccfe0ec98f57cb46b7c77a44f37d9cf94b4a9` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r4_2026-12-18.md` | `bd31953ce7c18ccaaa492d78123ed2a850325f55a6b6c88b37925ae9546175a8` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r3_2026-12-18.md` (predecessor) | `bc336abbe9476270a8791cf525078041d8cb339a466ab67a1077a161b35cfc1c` |
| `src/upms/gateb_protocol.py` (model, untouched) | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` (untouched) | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |

All hashes match Sol's report r5. The model starts `7b1cad41` and is not in the diff. The owner tool's `LOCK_SHA256` equals the new `gateb_lock.py` digest.

---

## SERIOUS CHALLENGE

**None.** Nothing found makes accepted or candidate authority materially false, contradictory, ambiguous or unrealizable. The narrowed FIRST scope stays within 0.42 §B6.1, D1 r3 FIRST/PREPARE and D3 r4 E23/E35. It needs no model field, and the model is unchanged.

## Verdicts

| Subject | Verdict |
|---|---|
| **Owner tool r5** (A1, A2, A3) | **PASS with repairs.** The code refused every attack I tried except one pre-existing identity weakness (F-2). The required repairs are test-only: the core "stopped" guard has no killing test (F-1). |
| **Producer contracts r4** | **Accepted.** The diff adds only the stopped-source producer, its consumers and the two records the brief asked for. N-1 is a wording erratum for the next revision and does not block acceptance. |
| **B-2 r3** | **PASS. The B-2 exit is met.** All four surviving T-5 mutants from the earlier review (T1a, T1c, T4, T5) are now killed. MN-5 stays Note N-B. |

---

## 1. Findings

| ID | Severity | Where | Finding | Fix |
|---|---|---|---|---|
| F-1 | **Minor (test-only; required repair)** | `tests/test_gateb_owner.py:798–819`, against `ops-draft/upms-luks.sh:268–273` | **The `DB_SHUTDOWNED` guard, which is what "stopped" means, has no killing test.** Mutant X3 (`state in (1, 6)`, which accepts `in production`) passes Sol's whole A1 selection. Sol's "running" case is a `postmaster.pid` holding the test's own PID beside a *stopped* control file, so the PID guard refuses first and the state guard never runs. The control-version check (X4), size check (X7), `O_NOFOLLOW` (X5), `nlink == 1` (X8) and owner-uid check (X14) also survive Sol's suite. The code refuses every one of these cases (§2, §3). | Add owner tests that each refuse before any owner record, for both AUTHORIZE and ACTIVATE: (a) control state `IN_PRODUCTION` with no PID file. Either rewrite byte 16 and recompute the CRC32C at offset 288, or use a real `pg_ctl stop -m immediate`; my attack module shows that a real postmaster starts in the fixture with `listen_addresses=127.0.0.1` and `unix_socket_directories=''`. (b) A truncated control file (4096 bytes). (c) A symlinked `global/pg_control` pointing at a valid file. (d) A control version of 1700 with a valid CRC. (e) A hard-linked `pg_control`. X14 can be killed only with a direct call: `stopped_source(fd, uid + 1, names)`. |
| F-2 | Minor | `ops-draft/upms-luks.sh:1517–1525` (setup records `st_ino` only), `:1781–1782`; Producer contracts r4 §1.1 "setup-time persistent role inodes" | **A deleted and recreated persistent role passes FIRST when ext4 reuses the inode number.** The setup-time identity is `st_ino` alone: no inode generation, owner or mode. Sol's "replaced root inode" test renames the role away, which keeps the old inode alive, so it never meets reuse. This weakness existed for empty roots before r5, but A1 now admits populated live content, which widens its reach. The safety effect is small: S's PREPARE takes a fresh capture with inode generation, so nothing durable binds to the setup object. | **Now, with no format change:** at FIRST, require each role directory's `(st_uid, st_gid, mode)` to equal `(owner, group, 0o700)`, the values setup created at `:1517–1522`. This refuses my reproduction, which recreated live at 0755. **Later owner-state format:** record the inode generation (`FS_IOC_GETVERSION`) in `setup_roles` and compare it. Then say "inode and generation" in the next producer-contracts revision. |
| F-3 | Minor (fixture realism) | `ops-draft/upms-luks.sh:1251–1254`; `tests/test_gateb_owner.py:144–148` | **Dropping the real `fchown` survives everything (X13).** In stub mode the ownership model is a separate `setxattr` statement, so deleting `os.fchown(lost, …)` leaves the modeled owner correct. The S-side inventory (`gateb_recovery.py:222`) reads the real `st_uid`, which is always the test uid, so it cannot see the modeled ownership either. The "fixture passes where the real host holds" gap from review §1.7 is therefore closed on the owner side only: FIRST refuses a modeled `0:0` scratch `lost+found`. The S side is not closed. | Route ownership through one helper that calls `fchown` on the real host and writes *only* the xattr in stub mode. Removing the call then removes both, and X13 is killed by `test_W44a_setup_makes_formatter_directory_readable_by_service`. Record the S-side limit for M/L1: the real-host W44a positive stays the L-stage witness. |
| F-4 | Minor (test-only) | `ops-draft/upms-luks.sh:1808` | **Nothing tests that the instance root's `lost+found` must stay formatter-owned.** X10 (drop `name in SCRATCH` from `service_owned`) passes Sol's suite. My attack kills it. | Add the case: set the instance `lost+found` xattr to the service uid and gid; FIRST and teardown must both hold with `untrusted lost+found: instance`. |
| N-1 | Note (text erratum) | Producer contracts r4, line 122 (§5 FIRST row) against line 81 (§1.1 consumer table) | §5 says FIRST requires "O's current §1.1 observation" unconditionally. §1.1 requires the stopped-source proof only for *nonempty* live, and says empty live cannot supply a §1.1 proof. Read literally, the two rows disagree on whether empty live is admitted. The code admits it, which matches §1.1 and the brief. | In the next revision, change the §5 FIRST row to "with O's current §1.1 observation when live is nonempty". |
| N-2 | Note | `src/upms/gateb_recovery.py:126` | The B-2 recovery producer still reads `descriptor_session._pins`. A3 allowed editing only the B-1 adapter, so this is in scope as delivered. It works because `_pins` and `pins` are the same read-only `MappingProxyType`. | Switch to `.pins` at the next B-2 code revision. |
| N-3 | Note | `ops-draft/upms-luks.sh:1776` | A live role replaced by a symlink refuses with the raw `[Errno 20] Not a directory` message rather than a `held:` reason. It fails closed before any record. | Optional: wrap the error as `held: unaccounted setup role content or identity: live`. |
| N-4 | Note | `ops-draft/upms-luks.sh:40` against `gateb_recovery.py:97` | The owner reserves only the exact legacy grammar `upgrade-<26 base32>.upmsimg[.partial]`. S reserves the whole `upgrade-` prefix. A near-miss `upgrade-x` in live is admitted by O. That is harmless in a PostgreSQL data directory, but the two grammars differ. | Optional: reserve the `upgrade-` prefix in the owner residue test as well. |
| N-5 | Note (limit) | Producer contracts r4 §1.1; `upms-luks.sh:249–274` | "Stopped" is file evidence at one point in time: no PID file before and after, plus a CRC-valid `DB_SHUTDOWNED`. That is at least as strong as `pg_ctl status` plus `pg_controldata`. A deliberate same-UID forgery defeats it: a running server with its PID file deleted *and* a rewritten, CRC-valid shutdown control file. Review §2.1 also suggested a root `/proc` scan for processes with cwd or descriptors in the allocation. The brief narrowed that away, and neither D1 r3 nor r4 requires it. No exclusion stops a postmaster starting after the check. Before ENROLL that is lawful legacy use. After ACTIVATE it is B-4 routing (E01) and B-0d. | Optional O-side hardening: as root, scan `/proc/*/cwd` and `/proc/*/fd` for objects on the instance filesystem. Otherwise no action. |
| N-6 | Note | D2 r2 "Stable enrollment line" row | Review §2.1 suggested stating the owner's FIRST stopped-source evidence in D2's owner producers. Sol states it in producer contracts r4 §1.1 (O consumer row) and §5 FIRST instead. D2 r2 is silent on FIRST scope rather than contradictory, so no D2 revision is required. | The B-0c exit trace should bind producer contracts r4 §1.1 as the owner FIRST-scope text. |

**Repairs required for owner tool r5's PASS:** F-1. F-2 to F-4 are recommended before M composes W10/W44a. N-1 goes in the next producer-contracts revision. A diff check and a rerun of the A1 selection are enough; no new review round is needed.

---

## 2. Task A1: narrowed AUTHORIZE and ACTIVATE scope

### 2.1 The in-process check (`upms-luks.sh:219–274`, called from `:1787–1792`)

- **`pg_control`** is read relative to the `global` descriptor, which is opened relative to the live role descriptor with `O_DIRECTORY|O_NOFOLLOW`, and must have `st_dev` equal to live.
  - The file is opened `O_RDONLY|O_NOFOLLOW|O_NONBLOCK|O_CLOEXEC`. It must be a regular file with the same `st_dev`, `st_uid == owner`, `nlink == 1`, user-readable, and not group- or other-writable.
  - Exactly 8192 bytes are required; the tool reads 8193 to detect extension.
  - Read stability: the 8-field stamp before the read, after it, and from a path `lstat` must all be equal.
  - The `global` directory's `(dev, ino)` is rechecked against a no-follow `stat` after the read.
- **Layout.** The tool decodes `=QIII` at offset 0 (system id, `pg_control_version`, `catalog_version_no`, `state`) and requires `(1300, 202307071)` and `floatFormat == 1234567.0` at offset 208. I compiled the PostgreSQL 16.15 headers in `env/include/server` and confirmed the offsets: `state` 16, `floatFormat` 208, `crc` 288, `sizeof` 296.
- **CRC.** CRC-32C uses the reflected polynomial `0x82F63B78`, init `0xFFFFFFFF` and a final XOR, over bytes `[0, 288)`, compared with the native `uint32` at 288. That matches `offsetof(ControlFileData, crc)`.
- **Byte order.** Native `=` is used. A byte-swapped header fails the version and `floatFormat` checks.
- **DB state.** Must be `1` (`DB_SHUTDOWNED`). `SHUTDOWNED_IN_RECOVERY`, a stopped standby, is also refused, which is conservative.
- **`PG_VERSION`.** Must equal exactly `b"16\n"`, read the same way.
- **`postmaster.pid`.** Any directory entry with that name refuses, whether file, directory or dangling symlink, stale or live. The PID is never signalled and the file never removed. After the control read, a fresh `listdir(live)` must equal the initial listing, so a PID file appearing mid-observation refuses.
- **No child.** The stopped-source code launches nothing. During a whole fixture AUTHORIZE, the only shimmed children are `findmnt --kernel`, `blkid -p` and `dumpe2fs -h`: the pre-existing device and mount metadata reads, run by O, not allocation-using supervisor children. No PostgreSQL binary runs, and `pg_control` is byte-identical afterwards (Sol's W10a test, and mine).
- **Pins and TOCTOU.** With `first=True`, the mount root and each role are opened by name, no-follow, relative to the root descriptor. Their `(dev, ino)` is compared with `self.dir_pins`, and the role `st_ino` with `setup_roles`. All reads go through those verified descriptors, never through a path, so there is no check-then-open gap against the pins. The scope check runs at planning and again inside `validate` (`:1445–1453`) before publication, under the exclusive lifecycle acquisition (`first_scope`, `:1640–1643`).
  - **Residual.** The pins are taken in the same invocation (`observe_directory`, `:1306–1321`), so the only check against *setup time* is `st_ino`. See F-2.

### 2.2 Does "stopped" as checked meet D1 r3 and r4?

- **Producer contracts r4 §1.1:** yes, clause by clause. It requires PID absence before and after the read, versions and native layout, CRC32C, a nonzero system id and `DB_SHUTDOWNED`. Unreadable, unsupported, running, recovery, residue, changed and ambiguous cases hold. No child runs, and neither `pg_ctl` nor `pg_controldata` is used.
- **D1 r3 PREPARE** ("S verifies stopped source") and **row 75** ("verified stopped system identifier"): the observation supplies both. For S, binding the identifier into the live `Directory` witness is still E23 implementation work.
- **D1 r3 FIRST** does not require a stopped source. Requiring it at O only narrows what FIRST admits.
- **Limit:** N-5.

### 2.3 Attack table (each must refuse before any owner record)

"Direct" means a call to `stopped_source` on a real `initdb` copy, using the exact script body. "E2E" means the fixture owner tool through `/bin/bash upms-luks.sh --stub` with `assert_first_refuses`. That check compares manifest, serials, ready marker, private state, trace and journal.

| # | Attack | AUTHORIZE | ACTIVATE | Reason seen | Sol test? |
|---|---|---|---|---|---|
| 1 | Real running PG 16.15 postmaster in live (TCP loopback) | refused (E2E) | refused (E2E) | `postmaster.pid present` | PID file only, on a stopped control |
| 2 | Running, with `postmaster.pid` moved away | refused (E2E) | refused (E2E) | `not DB_SHUTDOWNED` (`in production`) | no (F-1) |
| 3 | `pg_ctl stop -m immediate` (crashed: `in production`, no PID file) | refused (E2E) | refused (E2E) | `not DB_SHUTDOWNED` | no (F-1) |
| 4 | Postmaster `SIGKILL` (PID file left; stale) | refused (direct) | — | `postmaster.pid present` | yes, equivalent |
| 5 | Stale PID file as a dead PID, a directory or a dangling symlink | refused (direct) | — | `postmaster.pid present` | partly |
| 6 | States 0, 2, 3, 4, 5, 6 with a valid recomputed CRC | all refused (direct) | — | `not DB_SHUTDOWNED` | no |
| 7 | Bit flip with a stale CRC; flipped CRC field | refused (direct, E2E) | refused (E2E) | `checksum or system identifier` | yes |
| 8 | Truncated to 4096 and to 296 bytes; extended to 8193 | refused (direct; 4096 also E2E) | — | `pg_control size` | no (F-1) |
| 9 | All-zero 8192 bytes | refused (direct) | — | `version or layout differs` | no |
| 10 | Control version 1700 or catalog version 202406281 with a valid CRC | refused (direct) | — | `version or layout differs` | no (F-1) |
| 11 | Wrong `floatFormat`; byte-swapped header with a big-endian CRC | refused (direct) | — | `version or layout differs` | no |
| 12 | System id 0 with a valid CRC | refused (direct) | — | `checksum or system identifier` | no |
| 13 | `PG_VERSION` of `15`, of `16\n\n`, or missing; `PG_VERSION` symlinked | refused (direct; `17` in Sol's E2E) | — | `version differs` or `unreadable` | yes (`17`) |
| 14 | `global/pg_control` symlink to a valid copy | refused (direct, E2E) | — | `unreadable stopped-source pg_control` | no (F-1) |
| 15 | `global` symlink to a valid copy | refused (direct, E2E) | — | `global directory` | no |
| 16 | `pg_control` hard link (`nlink` 2), FIFO, directory, mode 0660, mode 0 | all refused (direct) | — | `unreadable` | mode 0 only |
| 17 | `pg_control` owned by another uid | refused (direct, via the owner argument) | — | `unreadable` | no (F-1) |
| 18 | Live residue: `.upms-nonce`, `.upms-nonce.tmp`, `.upms-nonce.extra`, `authority`, `journal`, `marker`, `.upms-b1-…tmp`, legacy `upgrade-….upmsimg.partial` | refused (E2E) | refused (Sol E2E) | `reserved stopped-source residue` | yes, plus mine |
| 19 | Recovery-copy names in live (`.working`, `.upmsimg`, a bad `.verify`) | refused (E2E) | refused (Sol) | `wrong allocation` or `unclassifiable` | yes |
| 20 | `.upms-nonce` in stage, custody, the verify root or the instance root; `.upmsimg.partial` in custody; `.upmsimg` in the diag root | refused (E2E) | — | `unaccounted setup role/root content` or `wrong allocation` | partly |
| 21 | Whole cluster in **stage** or in **custody**, with live empty | refused (E2E) | — | `unaccounted setup role content or identity: stage` / `custody` | indirectly (`marker`) |
| 22 | Role replaced by rename and copy (new inode) for live, stage and custody | refused (Sol E2E) | refused (Sol E2E) | `… identity: <role>` | yes |
| 23 | **Live deleted and recreated, reusing the inode (mode 0755), cluster moved back** | **admitted (rc 0)** | — | — | no: **F-2** |
| 24 | Live replaced by a symlink to the cluster | refused (E2E) | — | raw ENOTDIR (N-3) | no |
| 25 | Scratch `lost+found`: content planted, mode 0750, symlinked, wrong modeled gid | refused (E2E); teardown also holds | — | `unaccounted lost+found` / `untrusted lost+found` | partly |
| 26 | Instance `lost+found` modeled as service-owned | refused (E2E); teardown also holds | — | `untrusted lost+found: instance` | no (F-4) |
| 27 | Clean stop (`pg_ctl stop -m fast`) after any of 1–3 | **admitted**, as it should be | **admitted**, and then active | — | yes (`initdb` only) |

**Reproduction for F-2** (fixture, after `setup` and `initdb` on live):

```python
ino = live.stat().st_ino
for e in live.iterdir(): e.rename(hold / e.name)
live.rmdir()
# ext4 reuses the freed inode; create sibling candidates until one matches, then rename it to live
for i in range(400):
    c = live.parent / f".cand{i}"
    c.mkdir(mode=0o755)
    if c.stat().st_ino == ino:
        c.rename(live)
        break
for e in hold.iterdir(): e.rename(live / e.name)
# upms-luks.sh --stub ROOT authorize enrollment-a --owner-user fixture-owner  -> exit 0, pending line written
```

**Reproduction for F-1 / attack 3:**

```text
pg_ctl -D live -o "-c listen_addresses=127.0.0.1 -c port=P -c unix_socket_directories=''" -w start
pg_ctl -D live -m immediate -w stop      # pg_controldata: "in production", no postmaster.pid
upms-luks.sh --stub ROOT authorize …     # r5: exit 1 "not DB_SHUTDOWNED"; mutant X3: exit 0
```

### 2.4 Never-enrolled teardown

- With `first=False`, `(not names or (first and role == "live"))` still requires empty roles.
- Sol's W10a positive asserts that teardown holds with `unaccounted setup role content or identity: live` when a stopped cluster is present.
- All seven W40 teardown tests pass, as does `test_R13_W40_recovery_copy_names_refuse_wrong_root_and_preserve` (§5).
- Sol's M3 (prefix widening of the setup-root check) is still killed by the W40a tests (§6).
- The only relaxation for teardown is the `lost+found` owner: scratch may now be service-owned at exactly 0700 or formatter-owned; instance remains formatter-only.

---

## 3. Task A2: `lost+found`

- **Against R13 r6 T-5** (lines 150–154: scratch admits an "empty `lost+found`", which "must have the expected object type"; unreadable or nonempty holds):
  - S's `_lookup` admits owner `0` or the service uid and requires the user read and execute bits, no group or other write, and emptiness (`gateb_recovery.py:170–176, 222–224`).
  - A service-owned 0700 directory satisfies all of that. A root-owned 0700 directory is unreadable to S and holds, which was the real-host defect in §1.7.
  - **Conformant.**
- **Owner checks.**
  - At setup, `make_mapping` (`:1245–1259`) acts only on a fresh scratch format. It refuses a nonempty formatter directory, then `fchown`s it to the service account, sets 0700 and syncs it before the mount root is chowned and before readiness.
  - FIRST requires a service-owned 0700 scratch `lost+found` and a formatter-owned instance `lost+found`.
  - Teardown accepts either form for scratch.
  - Boot open does not re-inspect `lost+found`; scratch is re-formatted for each new generation.
  - Readiness does not read it.
  - **Consistent.**
- **Is it safe?** Yes.
  - The service account already owns each scratch mount root (`:1260`), so it can already delete, replace or populate `lost+found`. Giving it ownership adds no capability.
  - The owner never trusts content there: every owner check requires it to be an empty directory, no-follow, with an identity check, and holds otherwise (attack 25).
  - Scratch is never fsck-repaired after format, so `e2fsck` never writes into it.
  - S content planted there can only block FIRST or teardown, which S can already do through the root.
  - The instance `lost+found` stays root-owned, and FIRST rejects a service-owned one (attack 26).
- **Crash window.** A crash between `mount` and `fchown` leaves a root-owned scratch `lost+found` for that generation. FIRST then holds and S inventory holds; both fail closed, and a new generation (reboot) clears it. That is the existing mid-open crash behavior, not a new defect.
- **Fixture realism.** The stub now models formatter `0:0` through `user.stub_uid_gid`, and FIRST refuses the modeled root-owned scratch directory, which Sol tests. The modeled ownership is written by a separate statement from the real `fchown`, and S-side code in the fixture cannot see the model (F-3).

## 4. Task A3: public pin accessor

- `_DescriptorSession.pins` returns the `MappingProxyType` around the session's own `duplicates` dict, which no caller holds, so it is truly read-only. Values are `(Path, int)`.
- Internal use (`revalidate`) only iterates it.
- The adapter is changed only at `gateb_adapter.py:225`, which is the one allowed B-1 edit.
- The lock test checks the path, a distinct duplicate descriptor, samestat and a `TypeError` on assignment.
- `gateb_recovery.py:126` still reads `_pins` (N-2).

## 5. Task B: producer contracts r4

**Diff against r3:**
- the status line;
- a revision 4 change map binding r3, the governing review, D1 r3, D2 r2 and D3 r4 by hash;
- new §1.1;
- the §5 FIRST and PREPARE rows, each extended by one clause;
- new §7 with the B-0d exclusion input and the R13 `postmaster.pid` erratum, both requested by the brief "without implementing".

Nothing else changed. In particular, no proof field, model row, refusal oracle or entry boundary changed.

**§1.1 content.**

| Item | Assessment |
|---|---|
| Observations | `PG_VERSION` and `global/pg_control` relative to the live pin; no-follow; stable, readable objects of the expected type on the pinned allocation; PID-file absence before and after; versions and layout; CRC32C; nonzero system id; `DB_SHUTDOWNED`. The code matches each clause (§2.1). |
| Holds | Unreadable or missing file, unsupported version or layout, CRC failure, running or recovery state, PID residue (stale or malformed included), changed observation, ambiguous path, type or identity. "A missing PID file by itself supplies no stopped proof" is correct and important. All of these were reproduced (§2.3). |
| Consumers | O AUTHORIZE and ACTIVATE (E35) under O's exclusive lifecycle acquisition, rechecked during validation before the pending or active line. S PREPARE (E23) under the lifecycle acquisition plus the cutover and runtime exclusions, rechecked at apply and at the nonce preflight boundaries. Empty live gives no PREPARE proof. An enrolled entry without proof refuses `stopped_source_unproved` before its first effect. |
| Children | None; neither `pg_ctl` nor `pg_controldata`. This keeps §B3.2: those tools are gated children on an enrolled instance before B-0d. |

**Consistency with D1 r3.**
- PREPARE (line 90, "S verifies stopped source, cutover/runtime/lifecycle exclusion…") and the Directory row (line 75, "verified stopped system identifier") are implemented by §1.1 without changing their meaning.
- FIRST (line 89) gains an O-side measurement that only narrows what FIRST admits.
- ENROLL, AUTHORIZE and activate (lines 118, 145, 161) are unchanged.

**Is Sol right that D1 and D3 need no change? Yes.**
- **D1:** the reasons are above.
- **D3 r4 E35:** "Refuse before … owner-record change absent exact producer facts" (line 122) and E35 enrollment (line 129) already cover a refusal before the pending line.
- **D3 r4 E23** (line 110): "only with actual proofs … No legacy sweep or child as prefix" already requires a child-free proof before the first PREPARE append.
- **D2 r2** is silent rather than contrary (N-6).
- The §7 records match review §2.1 (the SC-2 residual) and §1.2 (the erratum).

**Decision: accepted.** N-1 is a wording erratum for the next revision.

## 6. Task C: B-2 tests, and the mutants

Each mutant was one change to a scratch copy, run against the three B-2 modules (51 tests).

| Mutant (from review §1.6) | Change | Result | Killing tests |
|---|---|---|---|
| T1a (widen) | `postmaster.pid` added to the stage list | **Killed** | `…populated_root_exact_non_copy_entries_and_unknown_hold` (exact `_NON_COPY` equality); `…wrong_type_and_near_miss_non_copy_names_hold` (stage `postmaster.pid`) |
| T1c (widen) | `lost+found` added to custody | **Killed** | the same two (custody `lost+found`) |
| T4 (drop the empty check) | `if empty:` changed to `if False:` | **Killed** | `test_W44a_excluded_directories_really_are_empty` (stage `pg_tblspc`, and all three scratch `lost+found` subtests) |
| T5 (drop the type check) | `expected_type(info.st_mode)` removed | **Killed** | `…wrong_type_and_near_miss…` (directory at `postmaster.opts`); my broader form is also killed by the existing `…wrong_namespace_and_unsafe_or_unreadable_candidate_hold` |

The B-2 exit is met. The exact-table assertion literally equals R13 r6 lines 146–154: nonce names; custody `authority` and `journal`; stage `marker`, five PostgreSQL files plus `postmaster.opts` and 17 directories; and `lost+found` in each of the three scratch roots.

---

## 7. Tests

The run used a scratch copy of the worktree under `$TMPDIR`, PostgreSQL 16.15 and Python 3.12 from `../env`, `nice -n 19` and `PYTHONDONTWRITEBYTECODE=1`.

| Selection | Result |
|---|---|
| Required: `tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_host tests.test_gateb_adapter tests.test_gateb_recovery tests.test_gateb_nonce tests.test_gateb_b2_classifiers tests.test_gateb_ledger` | **241 passed** in 1196.3 s, exit 0. Sol reports 171 for the first four modules plus 51 for the three B-2 modules. |
| Mutation control: 17 owner tests (W40a/b/c, W04f, W10a ×3, W44a ×2, W02 ×3, R13_W40) | 17 passed |
| Mutation control: B-2 three modules | 51 passed |
| My attack module (7 tests: running and crashed cluster at AUTHORIZE and ACTIVATE, control forgeries, cluster in stage or custody, residue, live symlink, inode reuse, `lost+found` abuse) | 7 passed. The inode-reuse probe reports, rather than asserts; it got rc 0. |
| Direct `stopped_source` harness (35 cases, §2.3) | Only the clean `initdb` cluster was admitted |
| Real running-cluster harness (6 states) | Admitted only after `stop -m fast` |
| Protocol suite | Not run, as instructed |

The worktree was not modified. `git status` was identical before and after, and no `__pycache__` was written. No `/tmp/upmspg*` was created. Scratch was deleted afterwards.

## 8. Mutants

My mutants are X1–X15 (X1–X9, X14 and X15 on A1; X10–X13 on A2). The "Sol suite" column is the 17-test owner selection; the attack column is my 7-test module.

| ID | Guard weakened | Sol suite | My attacks | Note |
|---|---|---|---|---|
| X1 | CRC check skipped | **Killed** (W10a refuse, both actions) | survived | killed by Sol's bit-flip |
| X2 | `postmaster.pid` check skipped | **Killed** | killed | |
| X3 | Accept `in production` (state 6) | **Survived** | killed (attacks 2, 3) | **F-1** |
| X4 | Control and catalog version check dropped | **Survived** | survived (direct harness covers it) | **F-1**; `PG_VERSION` stays a second guard |
| X5 | `O_NOFOLLOW` removed | **Survived** | killed (reason changes to `ambiguous`) | still refuses through the lstat stamp; F-1 |
| X6 | Live residue check removed | **Killed** (11 subtests) | killed | |
| X7 | Size check relaxed to ≥ 296 | **Survived** | killed (4096 truncation) | **F-1** |
| X8 | `nlink == 1` dropped | **Survived** | survived (direct harness covers it) | F-1 |
| X9 | `PG_VERSION` check dropped | **Killed** | survived | |
| X14 | `st_uid == owner` dropped | **Survived** | survived (direct, by argument) | needs a direct test (F-1) |
| X15 | Admit nonempty stage at FIRST | **Killed** | killed | |
| X10 | Instance `lost+found` may be service-owned | **Survived** | killed | **F-4** |
| X11 | Formatter-owned scratch `lost+found` admitted at FIRST | **Killed** | survived | |
| X12 | Nonempty-formatter check at setup removed | **Killed** | survived | |
| X13 | Real `fchown` removed (stub xattr kept) | **Survived** | survived | **F-3**: not killable in the fixture as written |

- **Totals for my 15 mutants:** Sol's suite kills 7 (X1, X2, X6, X9, X11, X12, X15). Sol's suite plus my attack module kills 11 (adding X3, X5, X7 and X10). X4, X8 and X14 are refused at the function level by my direct harness but have no end-to-end killer. X13 survives everything.
- **Sol's mutants spot-checked (2 owner and 4 B-2):**
  - A1-INO (FIRST waives the setup-role inode): **killed** (W10a refuse, both actions), matching Sol.
  - M3 (setup-root equality relaxed to a superset): **killed** (W40a, 7 failures and 2 errors), matching Sol.
  - B-2 T1a, T1c, T4 and T5: **killed** (§6), matching Sol.

## 9. Scope and limits

- **Examined:**
  - the full owner-tool r5 diff;
  - the lock and adapter A3 change;
  - the three changed test files;
  - producer contracts r4 against r3;
  - authority: 0.42 §B3.2 (lines 140–150); D1 r3 rows 75, 89–90, 118, 145 and 161; D2 r2 rows 56 and 68; D3 r4 E23 and E35; R13 r6 T-5 lines 146–154; the governing review §1.2–§1.7 and §2.1–§2.4; Sol's brief and report r5.
- **Not examined:**
  - candidate 14 in full;
  - D4 r3, D5 r2 and D6 r2 beyond the review's citations;
  - other owner-tool paths: open, rekey, policy, restore, except where they share `check_setup_roots`;
  - the M1–M15 mutants other than M3;
  - Sol's other 17 mutants.
- **Not exercised:**
  - real devices, privileged formatting or real root ownership of `lost+found`;
  - S-side readability of a real root-owned directory;
  - systemd, power loss or reboot;
  - E23 PREPARE, which is not yet implemented;
  - real M composition, multi-config exclusion or B-0d;
  - big-endian or 32-bit hosts;
  - a concurrent postmaster start racing the final `listdir`, for which no injection point exists.
- **Environment.** PostgreSQL started in the sandbox over TCP loopback only; Unix sockets are not permitted. The `initdb` clusters used `--no-sync`. Inode reuse depends on the ext4 allocator: a plain `rmdir` and `mkdir` reused the inode in one run but not inside the fixture, where the sibling-candidate method was needed.
- **Review independence.** This is a cross-family review (Anthropic reviewing OpenAI). It is not owner ratification. Accepting producer contracts r4 is a delta acceptance under delegated review cycles; the owner's ratification state is unchanged.

---

## Required statements

**1. Material findings, including from any tools or agents launched.**
- No SERIOUS CHALLENGE.
- **F-1 (Minor, test-only, required):** the `DB_SHUTDOWNED` guard, and the version, size, no-follow, link-count and owner guards, have no killing test. Mutant X3, which accepts `in production`, passes Sol's suite. The code itself refuses a real running, crashed or forged cluster.
- **F-2 (Minor):** a deleted and recreated live role that reuses its ext4 inode number is admitted by AUTHORIZE, because the setup identity is `st_ino` only. This is pre-existing, but A1 widens it.
- **F-3 (Minor):** in the fixture, removing the real `lost+found` `fchown` cannot be detected.
- **F-4 (Minor, test-only):** the instance `lost+found` ownership rule is untested.
- **Notes N-1 to N-6.**
- No agents were launched. The tools were shell, Python, gcc (to compute the header offsets), PostgreSQL 16.15 `initdb`, `pg_ctl` and `pg_controldata` on scratch clusters only, and the repository test runner.

**2. Realized results or gate evidence: yes. I ran and reviewed realized test and mutation results. This is inspection-ready review evidence, not gate evidence.**
- **Null envelope, what was examined:**
  - the required eight-module selection (241 passed) on a byte-identical scratch copy;
  - 15 of my own mutants and 6 of Sol's, each against a fixed 17-test owner selection and/or the 51-test B-2 selection plus my 7-test attack module;
  - a 35-case direct harness;
  - a real running, killed, immediately stopped and fast-stopped PostgreSQL 16.15 cluster.
- **Null envelope, material areas not examined:** the list in §9. The main ones are real-host privileges and ownership, E23 and M composition, B-0d exclusion, the unrun protocol suite, and Sol's 17 unrechecked mutants. The absence of further findings does not extend to those areas.

**3. More than one variant: yes.**
- **Count and kind:**
  - 21 single-change code mutants (15 mine, 6 of Sol's) plus 1 unmutated control, run in 4 parallel groups;
  - a 35-case direct input harness and a 6-state running-cluster harness: input variants, not code variants;
  - a 7-test attack module, revised three times after seeing results, all fixes to my own harness rather than the code under review: (i) the inode-reuse probe gained the sibling-candidate method after a plain `rmdir`/`mkdir` did not reuse the inode in the fixture; (ii) two symlink probes switched from "any refusal" to recording the actual reason; (iii) PostgreSQL ports were parameterized for parallel runs.
- **Selection criterion:** each mutant targets one guard named in the brief's attack list or in the A2 contract, chosen before running. Kill means any failure or error in the fixed selections against a passing control.
- **Data:** fixed repository fixtures and fresh `initdb` clusters. There is no held-out dataset and no tuning to results.
- **Lineage:** my own fresh work in this session, with no delegated or resumed work. Sol's mutant tables were read from the report r5, and three of the owner-side ones were re-run here.
