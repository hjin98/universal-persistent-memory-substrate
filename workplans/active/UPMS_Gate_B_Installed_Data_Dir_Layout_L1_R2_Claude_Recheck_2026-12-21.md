# Recheck: data-directory layout r5, round L1 R2, at f60dc11

Reviewing model: Claude Opus 5.6 (`claude-opus-5-6`). Cross-family recheck of code written by Codex. SSDP 7.2.1. 21 December 2026.
Claude agents drafted the ratified layout text and wrote the finding this round repairs, so this recheck is not independent of either.

## Verdict

**PASS**, for binding to test fixtures only.

- F-L1b-01 is closed for the case it described, at both places that lacked the check.
- F-L1b-02 is closed as listed.
- Nothing must be repaired before the code is bound for test fixtures. Three Low findings and one note can wait.
- No SERIOUS CHALLENGE.

## Findings

All of these can wait.

### F-L1c-01 · Low, older than this round · a second mount of the allocation still gets lock files

- **Where:** `src/upms/gateb_entry.py:436` (`require_external_socket_parent`).
- **Cause:** the new check compares paths only. A second mount of the instance device elsewhere in the tree is not a link, so its path does not lead into the allocation.
- **Case:** the instance device is also mounted at `<other>`, and `socket` is `<other>/s`.
  - `upgrade --reconcile-gate-b` with a violated host policy refuses `target_allocation_unproved`, but leaves `s.cutover` and `s.lease` behind.
  - Service start refuses too, and leaves the same two files.
- **How I know:** reproduced on the fixture. The fixture cannot make a real mount, so I gave a directory the instance device number and added its mount row.
- **Why Low:** it takes two host mistakes. Every ordinary route already refuses a second mount, and the restricted disposition checks it before it locks. By reading, a7b1a30 had the same gap for this command, so neither round caused it. The earlier recheck asked for a check by path only.
- **Smallest repair:** in the same function, also refuse when the socket parent is on the device of the held `instance` mount. I tried this in a private copy. Both cases then refused with no files left. Six policy and disposition tests, including the linked-`backup` controls, still passed. It is a trial, not proposed final code.

### F-L1c-02 · Low · three commands lock without the check when the configured instance is not the managed one

- **Where:** `src/upms/upgrade.py:491` (`take_upgrade_lease`, used by `upgrade` and `abandon_prepared`); `src/upms/gateb_entry.py:1024` (`admit_direct`, distinct restore); `src/upms/restore_command.py:884` and `:897`.
- **Cause:** when an enrolled host runs a command for another instance whose paths are all outside, `route` returns no entry. These callers then lock without looking at the socket's parent. Service start does look, because it tests `enrolled_host`.
- **Why it rarely matters:** `route` already classifies `socket` itself. The gap needs a parent that leads into an allocation while the last name is a link leading out again. So a stray link must already be inside the allocation.
- **Case:** `stage/d/s` links to an outside name, `<other>/in` links to `stage`, and `socket` is `<other>/in/d/s`. `route` returns no entry on an enrolled host. `upgrade` and a distinct `admit_direct` each create `s.cutover` and `s.lease` in `stage/d`.
- **How I know:** reproduced for `upgrade` and distinct `admit_direct`. By reading for `abandon_prepared` and the two restore lines.
- **Smallest repair:** call the same check in these callers when the host is enrolled. Making it once inside `route` would cover every caller, but changes the order of refusals, so it needs its own test run.

### F-L1c-03 · Low, evidence · edits that no selected test notices

| Edit | Why it matters |
|---|---|
| Service start checks only when `route` returns an entry | This is the one place where the new code covers F-L1c-02. No test uses an enrolled host with an unmanaged instance. |
| The check looks at `socket` instead of its parent | Same missing case: no test has a last name that links out. |
| Only the `instance` slot, or only `instance/stage`, is protected | Every socket case is in `stage`. None is under `live`, `custody` or a scratch slot. |
| In `instance_layout.py`: owner, device, file type and same-entry checks in `lookup`; required names in `live` and in PGDATA; extra file and change-during-read in `tokenizer`; shard-name pattern; final same-entry check of each `live` child | Ten edits. Each rule is right in the code. F-L1b-02 did not list them. |

- **How I know:** I ran each edit. The ten layout edits also survive the owner tool's inventory test and one recovery test. I did not run them against the whole suite, so another test may cover some.
- One more survivor, the object-ID pattern, is weak evidence: the test's bad name also breaks the shard-prefix rule.
- **Smallest repair:** add one socket case under a scratch slot, one start with the unmanaged instance of F-L1c-02, and more rows in the inventory table.

### F-L1c-04 · Note · two points in the report

- It says the full observer "still validates all configured endpoints and the device rule". That does not hold for policy incidents and the restricted disposition, which skip the full check by design. F-L1c-01 follows from this.
- It binds the earlier recheck by hash `f2f8176a…`. The committed recheck has `72bfc08c…`. The report says its copy had a placeholder for the integration result, so Codex worked from an earlier copy. I did not have that copy to compare. Record the difference in the binding.

## Answers

### 1. Is F-L1b-01 closed on every route?

Yes for a socket parent that lies in an allocation by path or by link, on the managed instance.

| Route to the endpoint locks | Check before the locks |
|---|---|
| `upgrade`, `enroll`, abandon | Full endpoint check, then the new check |
| `--reconcile-gate-b`, policy incident, either origin | New check |
| `--reconcile-gate-b`, restricted disposition | New check, after the device chain is read |
| `--reconcile-gate-b`, readiness absent with scratch mapped, or readiness present | Full check, then the new check |
| Service start on an enrolled host, any state | New check |
| Direct admission (restore, init), managed instance | Full check |
| Same commands, unmanaged instance on an enrolled host | None: F-L1c-02 |

- Nothing is created before the check. `route` takes only the existing lifecycle lock. The lock code's `mkdir` runs after the check.
- Worker, MCP and client code take no endpoint locks. The owner tool names neither lock.

### 2. Does it refuse anything lawful?

I found nothing.

- **Not enrolled:** both additions are skipped. Fifteen routing tests, including startup and restore without enrollment, passed.
- **Linked `backup`:** policy incidents and the restricted disposition still record. An edit that adds `backup` to the new check is caught by five tests.
- **Two effects to know:**
  - On a host with the successor (B-0d) locks, a misplaced socket now stops the incident record, although those locks live elsewhere. Section 4.6 requires that refusal.
  - Service start now reports a misplaced socket before `instance_running`.

### 3. Do the tests discriminate?

Yes for what they claim.

- **Codex's 15 edits:** I repeated all 15, splitting some. All are caught, each by the case the report names. The combined owner, device and mode guard is caught separately for each part.
- **My edits to the socket check:** caught are no check at start, no check in the command, either check moved after a lock, no written-path test, no resolved-path test, and `backup` added.
- **Survivors:** F-L1c-03.
- **Full endpoint check:** removing its path part or its device part alone survives. In the selected fixture cases each part catches what the other would, so this is weak evidence.

### 4. Is the merge correct, and is the report honest?

- **Merge:** yes.
  - Applying the change to aef1190 gives exactly the seven code and test hashes in the report.
  - Its source and test hunks are the same as the diff from 916b458 to f60dc11.
  - The sparse repairs touch other functions in `gateb_entry.py`. The new tests call only `check_live_inventory`, whose code did not change.
  - The `LAYOUT_SHA256` pin matches the merged file.
  - `workplans/README.md` says that two hashes differ after the merge, which is right.
- **Report:** honest, apart from the wording in F-L1c-04. It states its limits, its failed first attempts and the holds. I did not check its test counts, because I had no logs from those runs.

### 5. Is it the simplest sufficient repair?

Yes. It is one small function that shares its rule with the full check, called at the two places that lacked it. The two call sites have no common owner today other than `route`.

## What I ran

Everything ran in the export or in private copies, over TCP, on f60dc11.

| Tests | Result |
|---|---|
| `tests.test_gateb_layout` | 4 passed |
| Enablement: in-process start, W24a, two W24b | 4 passed |
| Integration: ten layout tests and the SC1 disposition test | 11 passed |
| Upgrade: layout tests | 3 passed |
| Routing: startup, unenrolled and unmanaged selection | 15 passed |

- No selected test failed for lack of Unix sockets.
- I also ran 13 edits to the endpoint checks, 24 to the inventory, one to `capture_role_identity`, and Codex's 15. The inventory edits updated the hash in the copied owner tool.
- I ran three probes for F-L1c-01 and F-L1c-02. One was rerun after I had guessed the wrong refusal code.
- I read Git objects of the main repository, without writing, to check the merge.

## Not examined

- The full suite, and the full integration, enablement, upgrade, routing and daemon modules.
- The sparse-file change itself, beyond conflicts with this one.
- The real host: real mounts, LUKS, quotas, installed enrollment or READER.
- The successor-lock case, which I only read.
- Codex's logs.

## Closing statements

- **Material findings:** none that block the fixture binding. F-L1c-01 to F-L1c-03 are Low. I launched no agents or other models.
- **Realized results and gate evidence:** yes. I produced fixture test, probe and edit results, and reviewed the implementer's report as evidence for the fixture binding. What I did not examine is listed above. No scientific results were involved.
- **Variants:** yes.
  - One product version was reviewed, f60dc11. a7b1a30, aef1190 and 916b458 were only read.
  - My 38 single edits were chosen from the diff and the inventory code before their results were known. The 24 inventory edits ran twice, the second time with an owner and a recovery test added, to see whether survivors were covered elsewhere.
  - Codex's 15 edits were repeated from its report.
  - One trial repair was made after F-L1c-01 was seen. Nothing was selected or tuned as a result.
- Logs are in `runs/s16clayL1crev/`.
