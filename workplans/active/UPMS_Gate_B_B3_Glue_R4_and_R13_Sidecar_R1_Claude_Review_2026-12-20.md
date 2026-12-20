# UPMS Gate B: review of the B-3 glue amendment r4 and the R13 socket-sidecar amendment draft r1

**Date** 20 December 2026 · **Protocol** SSDP 7.2.1 (no task or workplan assigns another version) · **Reviewer** Claude (Anthropic), Opus 5.5. Cross-family review. The author is GPT-6.2 Sol (Codex). I wrote none of the subject. · **Mode** Independent D4 review under the software-design Independent Review contract.

R is the repository root. S is `R/.dev/wip/i16c/snap-b3r4`, an export of commit `9b18b69` on branch `upms-increment-16c-merged`. I checked all 1,981 tracked files of `9b18b69` against S with `git hash-object`. All match. I changed nothing in S and made no git writes. My only written file in R is this review. Mutant copies, the driver and logs were under `$TMPDIR` only, and are not kept. The edits and the experiment code are in the appendix so they can be rebuilt.

## Verdicts

| Part | Verdict |
|---|---|
| B-3 glue r4 (amendment draft r4, staging manifest r4, report r4, code) | **NO-PASS.** The helper core is sound and should carry forward: it is forked before intake, owns the B-0d locks, checks peer credentials on every packet, accepts no descriptors and holds on death. But SC-R4-1 is still open. The closed operation list cannot complete an E24 capture (F-R5-01, High). An ordinary refusal strands a live postmaster (F-R5-02). A keyed process can still create a helper (F-R5-03). Most new guards are untested (F-R5-04). None of the r3-review findings F-R4-01 to F-R4-06 was addressed; r4 was drafted before that review arrived. |
| R13 socket-sidecar amendment draft r1 | **PASS with repairs.** The rule is exact, minimal and matches `gateb_recovery._socket_sidecars`. The two text edits from the r3 review are still missing, and one sentence contradicts the closing paragraph (F-R5-12). Ratify it together with the B-3 revision that binds who creates the directories. That is r5, not r4. |

**Counts.** No new SERIOUS CHALLENGE. SC-R4-1 is carried and still open. New findings: 1 High, 3 Medium, 8 Low (F-R5-01 to F-R5-12). Open from the r3 review: F-R4-01 (Medium) and F-R4-02, -03, -04, -06 (Low). F-R4-05 is carried by the B-0d r4 ratification.

## SERIOUS CHALLENGE (carried)

### SC-R4-1 · The anchor cluster and the selection workdir are plaintext sinks and child creators that no Gate B text covers. Still open.

**Route to:** the product owner as owner of 0.42 §B3 and of the E24 key-free launch decision, and the D4 E24 owner under C2 F-launch.

**What r4 says.** The report says the legacy anchor "has no bound E24 endpoint in this revision" and that "the installed boundary refuses those legacy packet paths".

**Is that a lawful, fail-closed resolution?** It is a lawful *hold*. It is not a resolution.
- **The hold is real.** `upgrade_capture.installed_reader` (S `src/upms/upgrade_capture.py:44-49`) always raises after `entry.reader_handoff`. On the sealed B-0d side, `upgrade.require_legacy_programs` (`src/upms/upgrade.py:69-72`) refuses the anchor's catalog `pg_dump` (`upgrade_capture.py:117-123`) and the `postgres -C` parser (`upgrade.py:105`). The very first step of `capture_prepared`, `server.require_clean_image_source()` (`upgrade_capture.py:255`), also refuses there. No code in `src` starts an anchor postmaster or calls `archive.test_restore`. I found no reachable installed path that creates an anchor child or writes anchor plaintext.
- **But the installed path needs the anchor.** The capture oracle `schema-44-logical-cut/v4` uses the anchor at every step. It checks the anchor's system identifier (`upgrade_capture.py:258-261`) and reads the archive target from the anchor's backup configuration (`:262`). It compares every canonical row of the source against the anchor (`verify_starting_cut`, `src/upms/upgrade_source.py:263-275`). It compares the catalog dumps (`upgrade_capture.py:303-305`) and the role and database digests (`:306-308`). Verification does the same (`:433-438`, `:494-496`). An E24 capture cannot complete without an anchor. So the anchor must go under the helper and §B3, or the oracle must change.
- **The gap is wider than the anchor.** `archive.validate` makes the `selected: archive.Validated` input of both functions. It decrypts the whole ordinary archive into a caller-chosen `workdir` on disk (`src/upms/archive.py:931-958`). It then runs `pg_restore -f -` children on the decrypted dump from the process that holds `kit.recovery_identity` (`snapshot_payload_units`, `:992`, through `_copy_column`, `:887-890`). `archive.test_restore` runs `pg_restore -d` into the anchor from the same decrypted files (`:1021-1023`). None of these three program sites is fenced by `require_legacy_programs`. Today they have no installed caller. The decrypted workdir is a plaintext sink. 0.42 §B3 item 2 does not name it.

**What is needed.** The owner chooses (see Owner questions, Q-1):
- (a) The anchor, the selection workdir and their programs become allocation-using E24 children and bound sinks in a named scratch class. The helper creates the anchor postmaster, the anchor data-only restore, the anchor catalog dump and the selection's `pg_restore -f -` children. Decryption stays in the key holder, and plaintext reaches each child only through a pipe or a bound sink. R13 gets the destination names. The capacity amendment gets the terms.
- (b) The capture and verification oracle is redesigned so that it needs no decrypted ordinary-archive rows outside a bound sink, with the reason recorded.

**Owner decision needed:** yes. Either choice changes 0.42 §B3.2 "Scope" and §B3 item 2 (sinks), or the E24 capture oracle. B-3 cannot settle that by itself.

## Findings

### F-R5-01 · High · The closed operation list cannot complete an E24 capture

**Where.** S `src/upms/gateb_b3_helper.py:24-31` (`_LAUNCHES`). B-3 r4 rule 8, "a closed list of operations for the two postmasters, source catalog and data dumps, verification catalog dump, and verification restore". The capture path needs more. That is the residual of F-R-01.

**Failure scenario.** The E24 capture and verification need these children or checks. The list does not provide them, and on the sealed side each one refuses:

| Need | Site | In r4 |
|---|---|---|
| Clean shutdown state and system identifier of the source (`pg_controldata`) | `upgrade.py:208-216` (`require_clean_image_source`), called at `upgrade_capture.py:255` and `:340` | No operation. `PROGRAMS` and `launch_inputs` support `pg_controldata` (`gateb_b3_workload.py:20`, `:247-249`), but the helper exposes no slot. |
| Signal-file refusal (`standby.signal`, `recovery.signal`, `backup_label`, `tablespace_map`) | `upgrade.py:213-215` | Lost on the B-0d side, because the check sits behind the fenced status probe. The helper's `source` launch has no such check (see F-R4-06). |
| `postgres -C` for a pending-restart postmaster setting | `upgrade_roles.py:29-42` | No operation. The workload supports `setting=` (`gateb_b3_workload.py:240-245`), but the helper never passes it. |
| Anchor postmaster, restore and catalog dump; selection `pg_restore -f -` | SC-R4-1 | No operation. |
| Creating `source-socket` and `verify-socket` with `pg_hba.conf` | Fixture only (`tests/test_gateb_b3_glue.py`, `EndpointFixtureSupport.endpoint`, and `:1067-1070`) | No code and no rule. `pg_hba.conf` decides who may connect to the source postmaster as superuser, so it is a security input. |

Today this fails closed. But ratifying r4 would freeze an operation list as "closed" when it cannot produce the F-launch positive. B-5b would then find the gap late.

**Repair.** Derive the list from the whole call graph of `capture_prepared` and `verify_prepared`, including the anchor and the selection after the owner's SC-R4-1 decision. Give each child a closed operation, or move the check to a form that needs no child. For example, the helper can read the signal files through its held pin. State who creates the socket directories and `pg_hba.conf`: an exclusive `mkdir` and an exclusive create, under the launch exclusion, from the verification scratch pin, with fixed content and mode. Add one structural test that fails when the capture or verification path reaches a program with no operation.

### F-R5-02 · Medium · An ordinary refusal inside the helper ends the channel and strands live postmasters

**Where.** S `src/upms/gateb_b3_helper.py:165-171` (`control` raises `Held` for an unknown slot, or for stop or cancel of the wrong kind), `:151-153` (`health` raises when the B-0d post-launch hold is set), `:110-139` (any birth refusal) and `:196-199` (`except (... ValueError ...)`, and `Held` is a `ValueError`, then `finally: channel.close()`).

**Failure scenario.** Any `Held` raised while serving a request is treated as loss of the channel. The helper closes the channel. It then waits, holding its locks, until the parent is empty. The key holder gets `b3_helper_lost` and can no longer stop anything. I reproduced it (experiment E1, appendix): start the fixture source postmaster, then call `Child.kill()` on it. The helper refuses the cancel and closes the channel. The following `Child.stop()` also fails with `b3_helper_lost`. The helper stays alive and the parent stays populated. The same happens after any refused birth or failed post-launch check (`health` then raises `b0d_postlaunch_hold`), or after a pin recheck failure. A live source postmaster on the live data directory then needs an out-of-band kill. The owner tool cannot close while the parent is populated. This is fail-closed, but every bounded refusal becomes a manual incident. It also contradicts r4's own model, where a held launch scope still permits "explicit shutdown" and drain. The generic cleanup in `_catalog_digest`, `if process.poll() is None: process.kill()` (`upgrade_capture.py:134-135`), is the kind of call that triggers it.

**Repair.** Reply with a closed refusal code for every `Held` from launch, control and health. Keep serving `poll`, `stop`, `cancel` and `drain`. Close the channel only on a credential, grammar, descriptor, truncation or EOF violation. On the key-holder side, refuse `kill()` of a postmaster before sending, or map it to `stop`. Test: a refused birth, then a cancel of a postmaster, then stop and drain both succeed and the parent empties.

### F-R5-03 · Medium · "A keyed process cannot create the helper" is not enforced, and the helper is a fork

**Where.** S `src/upms/gateb_b3_helper.py:342-344` (the only guard is `_started_pid == os.getpid()` plus single-thread), `:106` (`key_absent=lambda: True`), `:368` (`os.fork()` without `exec`). `src/upms/upgrade.py:547-556`. B-3 r4 rule 8, last sentence of the birth paragraph. Owner E24 decision, point 4.

**Failure scenario.** The same-PID latch does not survive a fork. A child of the key holder has a new PID, one thread and every key object in memory. Once the first helper has drained, its locks are free and the parent is empty. That child can then call `start_public_helper`. I reproduced it (experiment E2, appendix): after intake of a canary and `launch.drain()`, a fork of the key holder started a second helper. The memory scan found the canary in that helper (`found=1`). The same weakness applies to any code that builds a `DraftSupervisor` in the keyed process after the helper exits, because its `key_absent` hook is a caller-supplied constant. Separately, because the helper is a fork without `exec`, it inherits the supervisor's whole pre-intake image and environment block (`/proc/<pid>/environ` shows the original exec environment). Today no UPMS code reads a secret from the environment (I searched `src`), but r4 does not state that precondition. The memory witness creates its canaries after the fork, so by construction it tests only the call order.

**Repair.** Set a process-lineage latch just before private intake: a module global that forks inherit. `start_public_helper` must refuse when it is set, and so must the `key_absent` hook of any `Supervisor.launch` in that lineage. Add E2 as a negative test. Either `exec` a fresh interpreter for the helper with an explicit empty environment and an explicit descriptor list, or state as a rule that the supervisor's exec environment and pre-intake memory hold no secret, and check the environment for the named KMS and credential variables. In the witness, also list the helper's and each child's open descriptors at birth.

### F-R5-04 · Medium · Most helper guards have no test that fails when they are removed

**Evidence.** I ran 22 single-edit mutants (16 new on the helper and its callers, plus the six untested guards from the r3 review), each on a fresh copy of S, against `tests.test_gateb_b0d tests.test_gateb_b3_glue`. That is 84 tests, with the 3 PostgreSQL cases skipped in my sandbox. The baseline passed.

| Mutant | Guard removed | Result |
|---|---|---|
| H01 | helper-side `SCM_CREDENTIALS` equality (`helper.py:79`) | killed |
| H02 | recheck that the holder is alive after parsing a packet (`:187`) | **survived** |
| H03 | single-thread and main-thread precondition for the fork (`:342-343`) | **survived** |
| H04 | `_close_inherited` in the helper (`:372`) | **survived** |
| H05 | `RLIMIT_CORE` 0 in the helper (`:373`) | **survived** |
| H06 | stop only postmasters, cancel only clients (`:170-171`) | **survived** |
| H07 | one-use launch slot (`:111-112`) | **survived** |
| H08 | refuse a client launch after its postmaster exited (`:118-119`) | survived (redundant with `check_peer`) |
| H09 | key-holder process and thread owner check (`:262`) | **survived** (first edit was a syntax error; corrected and rerun) |
| H10 | reply descriptors must be FIFOs (`:274`) | **survived** |
| H11 | holder-side peer credentials (`:269`) | **survived** |
| H12 | empty value for `source`, `verify`, `verify-restore`, `health`, `drain` (`:48`) | survived here; the PostgreSQL witness probably kills it |
| H13 | drain refuses while a slot is live (`:156-157`) | survived (redundant with `empty_parent`) |
| H14 | holder-side helper liveness pre-check (`:263`) | **survived** |
| H15 | snapshot grammar (`:32`) | survived (redundant with `dump_options`) |
| H16 | `installed_reader` raise after an unexpected return (`upgrade_capture.py:46-49`) | killed |
| MY3, MY4, MY5, MY7, MY11, MY12 | r3-review guards (port count, sidecar child device/owner/links, type/mode, in-observation UID re-read, verification name grammar, socket identity stability) | **all survived again** |

Codex's nine variants were all chosen to be killed. Of the 16 helper guards I mutated, two were killed without PostgreSQL. Three more are probably redundant with a deeper check.

**Repair.** Add direct negatives for H02 to H07, H09 to H11 and H14. Each is a small socketpair or fork test like the existing `HelperDeath` cases. Add descriptor and core-limit checks to the helper witness. Close F-R4-03 (MY3 to MY5, MY7, MY11, MY12, and the `capture_prepared` and `start_dump` PostgreSQL cases). Run the PostgreSQL leg for H12.

### F-R5-05 · Low · Carried B-3 text is stale, and the r3 rule 7 conflict is only half settled

**Where.** B-3 r4 says "Carry its rules 1 through 7". r3 rule 4 binds `E24Launch` and r3 rule 5 names `E24Launch.connect`. r4 deletes that class (`gateb_b3_glue.py`, diff `e13f8ff..9b18b69`). r3 rule 7 says "When S samples, only the supervisor process may run as the service account". r4 now has two service-account processes.

**Failure scenario.** A reader of the ratified text could not tell which object binds both postmasters, which process is "the supervisor" when S samples, or who takes the exclusive use and launch-barrier locks for scratch removal. r4 also says "The key holder ... holds no copy of a POSIX record lock." r4's death section, "A retained allocation reference from either E24 process keeps it held", makes the sample fail closed while the helper lives. But no text says that the helper must exit first, or which process then samples.

**Repair.** Restate rules 4 and 5 against `LaunchHelper` and `_Producer`. Restate rule 7: the helper drains and exits first. Then one named process, with no other service-account task alive, takes the exclusive use lock and the launch barrier and samples. Name that process, either the key holder or a fresh key-free process. Say once whether the helper counts as "the supervisor" or as a §B3.2 child (the E24 decision lets it hold the lease). Say that it runs outside `upms-alloc` and that its pins count in the census. This was item 5 of the r3 review's helper list.

### F-R5-06 · Low · r4 does not say what the key holder's own write phases do after helper loss

**Where.** S `src/upms/gateb_b3_helper.py:260-264` (liveness is checked only on a call). The write phases that make no helper call: the custody seal (`upgrade_capture.py:353-359`), and in verification the key store, payload publication and restore stream (`:477-485`).

**Failure scenario.** The key holder holds no B-0d lock. If the helper dies once its children have exited, the lifecycle lock is free and the parent is empty. The key holder can keep writing into allocations with no exclusion, and only its own descriptor references protect it in the census. Writes made by path between descriptors are not seen. I found no concrete break, because the verification postmaster is alive during the scratch:verify writes. But the r4 text leaves the case open.

**Repair.** Require a `health` call (helper alive, lifecycle still held) before each write phase, and a refusal on loss. Or let the key holder hold its own shared lifecycle and use locks for its write phases. That is a second process, so B-0d's same-process reopen rule does not apply.

### F-R5-07 · Low · Child stderr, and the restore's stdout, are never read

**Where.** `upgrade_capture.py:124-126` and `:382-383` with a launcher. The helper returns three pipes (`helper.py:127-139`). The key holder reads only the stdout of a dump.

**Failure scenario.** A child that writes more than a pipe buffer to stderr blocks until the 120-second deadline. The step then refuses with no diagnostic. 0.42 §B3 item 2 says "stdout and stderr captured".

**Repair.** Drain stderr into a bounded memory buffer or `scratch:diag`, and record it on refusal.

### F-R5-08 · Low · `_close_inherited` stops at the soft descriptor limit

**Where.** `helper.py:325-331` (`resource.getrlimit(RLIMIT_NOFILE)` soft value).

**Failure scenario.** A descriptor numbered above the soft limit, for example after the limit was lowered, survives into the helper. H04 shows that no test checks the helper's descriptors.

**Repair.** Close up to the hard limit, or use `close_range`. Assert the helper's descriptor list in a test.

### F-R5-09 · Low · A fixed 20-second channel timeout covers whole births

**Where.** `helper.py:35`, `:367`. Each birth hashes the whole workload inventory twice: `Workload.verify` in `start_postgres` and again in `launch_inputs` (`gateb_b3_glue.py:205-217`). The manifest lists 699 files.

**Failure scenario.** On a slow disk or a loaded host, a birth that takes more than 20 seconds becomes `b3_helper_lost`. With F-R5-02 the new child is then stranded.

**Repair.** Measure the birth time. Separate the reply deadline from the per-packet timeout, or wait on the helper's pidfd and the channel together.

### F-R5-10 · Low · B-0d caller descriptions omit the helper

**Where.** B-0d r4 amendment, change-map row F-R-06. `gateb_b3_helper.py:18-21` uses `Cutover`, `empty_parent`, `endpoint_key` and the `Supervisor` through `DraftSupervisor`.

**Repair.** When the F-R4-05 text gap is repaired, add the B-3 helper to these caller descriptions.

### F-R5-11 · Low · The helper path and the legacy path dump with different compression

**Where.** `gateb_b3_workload.py:255` (`uncompressed=True`, so `--compress=none`) against `upgrade_capture.py:146-148` (default compression).

**Failure scenario.** The sealed image size and custody demand differ by path. The capacity amendment must count the path that is actually used. The r3 review noted this.

**Repair.** Choose one and record it in the profile's image-size term.

### F-R5-12 · Low · R13 draft r1 still lacks the two r3-review edits, and contradicts itself on creation

**Where.** S `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r1_2026-12-19.md`.

**Failure scenario.**
- "Each has the service UID". The code compares with the observer's effective UID (`gateb_recovery.py:196-197`).
- There is no exclusive-creation sentence.
- "Create a fresh directory under the admitted attempt" sits next to "The amendment grants no creation, reuse or cleanup authority." The directories are at the verification root, not under an attempt.

**Repair.**
- Say "the observing supervisor's UID, which is the service account".
- Replace the creation sentence with: "B-3 creates each directory by an exclusive `mkdir` under the launch exclusion. An existing directory holds until the separately authorized scratch removal."
- Keep the closing paragraph, and point it at the B-3 rule that grants the creation.

## Closure of the prior items

| Item | State | Evidence |
|---|---|---|
| SC-R4-1, anchor cluster | **Partly closed: fail-closed hold, not resolved** | The installed reader always refuses. The anchor's legacy dump and parser are fenced on the B-0d side. No `src` caller builds an anchor. But the capture and verification oracle needs the anchor (see SC-R4-1). The selection workdir and three `pg_restore` sites in `archive.py` are also unbound and unfenced. Owner decision needed (Q-1). |
| F-R4-01, whole-table sorts with `temp_file_limit=0` | **Open** | `upgrade_source.py:263-272` and `upgrade_capture.py:90-95` are unchanged. `SOURCE_SETTINGS` still has `work_mem=4MB` and `hash_mem_multiplier=1` (`gateb_b3_workload.py:25-31`). See "What B-3 r5 must do", item 6, for the code side. |
| F-R4-02, UID-change false holds and the ESRCH race | **Open** | The last-use code is byte-unchanged apart from line shifts (`gateb_b3_glue.py:356`, `:419`, `_read` at `:263`). There is no new test. |
| F-R4-03, six untested guards | **Open** | MY3, MY4, MY5, MY7, MY11 and MY12 all survived again on `9b18b69`. |
| F-R4-04, shallow session listing | **Open** | `test_capture_source_session_and_program_inventory` (`tests/test_gateb_b3_glue.py:556-575`) only gained `_data_dump` in its name list. It still parses only the body of `capture_prepared`. |
| F-R4-05, B-0d text gaps | **Carried by the ratification** | The B-0d r4 ratification (SHA-256 `a9f8e8b0…`) carries both text repairs to "the next B-0d revision, or the next B-3 glue amendment that touches these rows". r4 does not touch them. Add F-R5-10 to the same repair. |
| F-R4-06, `primary_conninfo` and `primary_slot_name` | **Open, and wider** | `MAINTENANCE_SETTINGS` is unchanged (`gateb_b3_workload.py:32-36`). The legacy signal-file refusal is unreachable on the B-0d side (F-R5-01), so the E24 source launch now has no signal-file check at all. |
| R13 edit 1, observing supervisor UID | **Open** | The draft still says "the service UID" (F-R5-12). |
| R13 edit 2, exclusive `mkdir` | **Open** | Not added. The draft's creation sentence contradicts its closing paragraph (F-R5-12). |
| r3 rule 7 conflict | **Partly closed** | r4's "retained allocation reference from either E24 process keeps it held" makes the sample fail closed. No text names the sampler, the exit order or the lock holder (F-R5-05). |

The r3 review's seven helper requirements:

| # | Requirement | State |
|---|---|---|
| 1 | Start order | Partly. The fork happens before intake. Not enforced against a keyed fork. Fork, not `exec` (F-R5-03). |
| 2 | Every creation site moves into the helper | Partly. Anchor, selection, `pg_controldata`, `postgres -C` and socket creation are missing (F-R5-01, SC-R4-1). |
| 3 | Channel | Closed. Fixed grammar, no descriptors accepted, `SCM_CREDENTIALS` checked on every packet both ways, `MSG_CMSG_CLOEXEC`, truncation refused. The holder side is untested (H10, H11). |
| 4 | Lock tokens | Closed. The helper acquires `.cutover`, `.lease`, instance and shared lifecycle in its own process (`gateb_b0d_launch.py:131-136`). No descriptor is transferred. Death behaviour is stated and tested for both legs. |
| 5 | Helper status under §B3.2 | Partly. The E24 decision permits it to hold the locks. r4 does not state whether it is part of the supervisor or a child, or its containment (F-R5-05). |
| 6 | Rule 7 conflict | Partly (above). |
| 7 | Witness | Largely closed in the PostgreSQL fixture: memory, `environ` and `cmdline` of the helper and each paused child at 6 births. I did not rerun it. Descriptors are not listed, and the canaries are created after the fork (F-R5-03). |

## Attack on the helper design: summary

- **Can key material reach the helper or a child?**
  - Not by the channel: the grammar is ASCII-only and closed, and descriptors are refused.
  - Not by child inheritance: children are born from the helper, with an explicit environment (`gateb_b3_workload.py:262`) and only their pipes.
  - Yes, by creation order: a keyed fork can start a helper (F-R5-03, E2).
  - The helper inherits the supervisor's pre-intake environment and memory, because it is a fork.
- **Can the key holder bypass the helper?** Not on the sealed side through the legacy `upgrade` and `upgrade_capture` program sites: all seven are fenced and the fence is tested. But `archive.py:889`, `:1022` and the selection decryption are not fenced (SC-R4-1). Any keyed code can build a `DraftSupervisor` once the helper has exited, because `key_absent` is a constant (F-R5-03).
- **Lock ownership and exclusion.**
  - The helper holds every B-0d token.
  - On helper death, POSIX locks drop. The populated parent then holds every successor and every last-use (tested).
  - On key-holder death, the helper keeps its locks until the parent is empty (tested).
  - On any refusal, the helper also keeps its locks with live children and no stop path (F-R5-02).
- **PID reuse.**
  - The holder's pidfd is opened before the fork, so it names the exact process.
  - Children are reaped only by `status()`, and `SIGCHLD` is reset to default, so a PID is signalled only while it is unreaped.
  - Commands name slots, not PIDs.
  - I found no reuse path.
- **Channel authentication.** Per-packet kernel credentials (PID, real UID, GID) on both sides, and pidfd liveness. A request carrying descriptors refuses (tested). A forked holder is refused by PID on the helper side and by the owner check on the holder side (untested, H09).
- **No-spill code obligation.**
  - Complete for the operations that exist. The direct source session carries the options, is admitted against the catalog and is read back. Both source `pg_dump` packets carry the options. The postmaster command line carries the settings. `check_source_settings` runs again before each source dump (`helper.py:310-313`). No UPMS code sets a spill setting (`src` search).
  - Two caveats. First, the whole-table sorts make the source refuse on realistic tables (F-R4-01). Second, the operation list will grow (F-R5-01), and each new source operation must be bound the same way.

## What B-3 r5 must do

1. Bind the owner's SC-R4-1 decision. Under (a): add the anchor endpoint and its operations (postmaster, data-only restore by pipe, catalog dump), and the selection `pg_restore -f -` children. Bind the decrypted selection workdir as a sink in a named class. Fence `archive.py:889`, `:1022` and `validate` on the sealed side. Give R13 the names and the capacity draft the terms.
2. Complete the closed operation list from the call graph (F-R5-01): source `pg_controldata` state and identifier, the pending-restart parser, the signal-file refusal under the pin, and socket directory and `pg_hba.conf` creation. Add a structural test that every program the E24 path reaches has an operation.
3. Answer refusals over the channel and keep stop and drain available (F-R5-02). Add the E1 case as a test.
4. Add an intake latch that forks inherit, checked by `start_public_helper` and by `key_absent` (F-R5-03). Add the E2 case as a negative. Either `exec` the helper with an explicit environment, or state and check the no-secret-in-environment precondition. List descriptors in the witness.
5. Add tests that kill H02 to H07, H09 to H11 and H14, and MY3 to MY5, MY7, MY11 and MY12. Add the PostgreSQL cases from F-R4-03, and a deeper session inventory for F-R4-04 (counted source connections, or a call-graph walk).
6. F-R4-01, code side. Make `logical_digest` and `verify_starting_cut` sort-free on the source. Either stream each table in primary-key or unique not-null index order and assert that the plan has no Sort or spillable node, refusing a table without such an index; or keep the sort but read a per-table bound (sum of `octet_length(to_jsonb(t)::text)`, a non-sorting aggregate) at admission and refuse above the bound the profile ties to `work_mem`. Bump the oracle identifier if the digest changes. Add a fixture with one table larger than `work_mem` that completes with no temporary file. Count the verification-side sort spill in the `scratch:verify` capacity term.
7. F-R4-02: hold on a UID change only when the service UID or the observer is in either tuple. Treat `ProcessLookupError` on an out-of-scope task like `FileNotFoundError`. Add both synthetic tests.
8. F-R4-06: add `primary_conninfo=` and `primary_slot_name=` to `MAINTENANCE_SETTINGS`, and refuse signal files before the source launch.
9. Text (F-R5-05, F-R5-06, F-R5-10):
   - Restate carried rules 4, 5 and 7 for the helper.
   - State the helper's §B3.2 status and containment.
   - State the write-phase rule on helper loss.
   - Carry the F-R4-05 repairs and the helper caller rows.
   - Bind the B-0d r4 ratification record by hash.
10. Small repairs: drain stderr (F-R5-07), close descriptors up to the hard limit (F-R5-08), set the timeouts from measurement (F-R5-09), choose one dump compression (F-R5-11).
11. Re-issue R13 with the F-R5-12 edits, for ratification together with r5.

## Questions only the product owner can decide

**Q-1 · SC-R4-1: how does the anchor (and the selection workdir) fit Gate B?**
- (a) Put the anchor, the selection workdir and their programs under the helper and §B3, as allocation-using children and bound sinks in `scratch:verify`, with a capacity term.
- (b) Redesign the capture oracle so that it needs no decrypted ordinary-archive rows outside a bound sink.

*Recommendation: (a).* It keeps the independent-reference oracle that the capture's evidence rests on. It adds one child family and one sink in a class that already holds decrypted image content. (b) changes what the capture proves, and that needs its own review. Under (a), `scratch:verify` must hold the verification cluster, the anchor cluster and the decrypted archive at once. The capacity amendment should count all three.

**Q-2 · F-R4-01: a per-table size bound, or a sort-free digest?**

*Recommendation: a sort-free digest in index order, with a plan check,* where every compared table has a primary key or a unique not-null index. A per-table bound ties `work_mem` to data size and caps admissible instances. Index order keeps exact sequence equality and adds no collision assumption. This is a D4 change for the E24 capture owner. I put it to the owner because it changes the capture oracle's identifier, and the profile owner's capacity draft depends on the choice.

## Evidence

**Executed by me.**
1. A blob comparison of all 1,981 tracked files of `9b18b69` with S. All match.
2. SHA-256 of all 56 rows of staging manifest r4 (the code, test and authority files under S, and the eight `R/.dev` artifacts), the 2 rows of the R13 draft and the 15 rows of the B-0d r4 ratification. All match. The three authority hashes in the B-3 r4 table match the manifest.
3. A read of the full diffs `e13f8ff..9b18b69` for `gateb_b3_glue.py`, `gateb_b3_workload.py`, `upgrade.py`, `upgrade_capture.py` and the test file, and a full read of `gateb_b3_helper.py`. I also read the capture and verification paths, `archive.validate`, `test_restore` and `_copy_column`, `upgrade_roles._file_settings`, the B-0d `Supervisor` and the R13 sidecar check.
4. `PYTHONPATH=src:. nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue` on a copy of S: 36 run, OK, 3 skipped (PostgreSQL). With `tests.test_gateb_b0d` added: 84 run, OK, 3 skipped.
5. 22 single-edit mutants plus one corrected rerun (F-R5-04).
6. Two experiments (E1, E2) built on the `HelperDeath` fixture. Both reproduced their failure.

**Reused, not rerun.** Codex's logs under `R/.dev/logs/s16cb3g`: `b3-r4-final.log` (37 passed, including the PostgreSQL canary witness), `legacy-image-r4.log` and `mutants-r4-summary.log` (9 killed, legacy-probe killed on rerun). I checked these files only by hash.

**Missing.**
- Any PostgreSQL run of my own: the canary witness, H12, the F-R4-03 PostgreSQL cases, and a capture at a realistic table size.
- Real procfs, real cgroup placement and cross-UID locks.
- An installed E24 caller, because none exists.
- The PostgreSQL leg for H12 and the MY cases: recreate each mutant edit from the appendix in a copy of S, then run `PYTHONPATH=src:. UPMS_B3_RELOCATABLE_PG=R/.dev/fixtures/b3-pg-16.15/install UPMS_B3_PATCHELF=R/.dev/fixtures/b3-pg-16.15/tool/bin/patchelf nice -n 19 R/.dev/env/bin/python -m tests tests.test_gateb_b3_glue`.

## Bound inputs

| File (relative to S unless marked R) | SHA-256 |
|---|---|
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r4_2026-12-19.md` | `0fb7936aad2378558fea367326fef5980daae751a6eee0d9f4e1c05ac142d429` |
| `workplans/active/UPMS_Gate_B_Staging_Manifest_r4_2026-12-19.md` | `c8fbf15c007cabde2647c7ff12a8a15afba044af8874ff47ab692efbe15d4e12` |
| `workplans/active/UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r4_2026-12-19.md` | `ac927284828917bc86b2c0b866b6511d6acb7833effb9769583ff71aa2272143` |
| `workplans/active/UPMS_Gate_B_R13_Socket_Sidecar_Amendment_Draft_r1_2026-12-19.md` | `477aba439963d2dbf1251062b03ee68e1b29a499a66541f15ee2140b9d8c7af0` |
| `src/upms/gateb_b3_helper.py` | `6d3b325f7c397a164a42370ff86bebb2551fd3450382461ccbeb99b8c2861293` |
| `src/upms/gateb_b3_glue.py` | `8c245c8646ba4d7dea8845e4da3e49533d4fb257b0652c88420fcd5a5535eb2d` |
| `src/upms/gateb_b3_workload.py` | `dad988751a6d91028f792b346c9c9af4065fdb150426d50148904e39262e1cfb` |
| `src/upms/upgrade.py` | `2077ff6db05914dfc25c2b223048fde5774274661c19e8f5197186fa5e682c61` |
| `src/upms/upgrade_capture.py` | `712b5189d418041b8d1852c22a1bfe8ecfdb111e82a8a5e7e3b987e4d205bafe` |
| `tests/test_gateb_b3_glue.py` | `cb270c10d4f0e331f564c2ac272c276bdd10be97b0a68c31f06fae82caeb9d31` |
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/upgrade_roles.py` | `e0028017e68317743e400d8d5fee10d0979bc6f9e37497ca0f93c68ca3adc739` |
| `src/upms/upgrade_source.py` | `f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952` |
| `src/upms/gateb_recovery.py` | `0720c13f5da5b47ad4b0a5ccaa549799ff5be5cfe9a96725dd0e03a45c79f1e0` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/gateb_b0d_lock.py` | `5445e112e543ba93c5acf1ed7a211711dd52f41380d34781c561c16665b0ab51` |
| `src/upms/gateb_entry.py` | `7a15ecae6026cfcc9aec6a8290ad8b0358b1095d88a746b12728359f17fcbd52` |
| `workplans/active/UPMS_Gate_B_B3_Glue_Amendment_Draft_r3_2026-12-19.md` | `84c1ad204f8ad0ae062d9c921ecfd08c11ced802a585672ddf1c46cdd67d797a` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md` | `4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c` |
| `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_r8_2026-12-18.md` | `b0ce99c3258d5806322e92df1b3167dc131b7e35346a72d4d717e131f955e41f` |
| `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md` | `f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_E24_Key_Free_Launch_Helper_2026-12-19.md` | `9792606869501bda66c1add2727023f81c4d0233241dff2ddd32c1c73b4eebb0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_PREPARE_Capacity_2026-12-18.md` | `3fe0b9733577faa0830ccaba9bc9d1ffd4d4a428707ba505678cb01f49aa4458` |
| `workplans/active/UPMS_Gate_B_B0d_R4_and_B3_Glue_R3_Claude_Review_2026-12-19.md` | `2ababaee1b214a105c976c30a1b7e81f642951f4de673ccb8caae4819d4eec43` |
| R: `.dev/runs/s16cb3g/findings.md` (Codex run notes; same body as report r4, with one link path changed) | `92592911eec3b412716208e2754b35c358bac7aa80e1aec9b3a4e81f399202c8` |
| R: `.dev/runs/s16cb3g/brief.md` | `8ebab124f2609bb2dab40f7aea976f73c83c738f26403b2ff44aababcc3d67ed` |
| R: `.dev/logs/s16cb3g/mutants-r4-summary.log` | `ea18d7e10b1c5e40543004d6e812fe3bc28745b8dd36bca655403cd161f5ed9c` |

## Required disclosures

**1. Material findings.** SC-R4-1 (carried, open, now also covering the selection workdir), F-R5-01 to F-R5-12, and the open F-R4 items in the closure table. I launched no agents. The tools I ran produced the evidence listed above. There are no scientific findings: the subject is launch, custody and exclusion machinery.

**2. Realized results and gate evidence.** I produced, ran and reviewed engineering fixture results: the non-PostgreSQL test runs, 22 mutants plus one corrected rerun, and experiments E1 and E2. I reviewed Codex's fixture logs by hash only. This review informs an owner ratification decision. I prepared no gate evidence and recorded no acceptance.

Null envelope:
- **Examined:**
  - where key material lives at each child creation;
  - helper start order, channel grammar and credentials;
  - lock ownership on helper and holder death;
  - PID handling;
  - legacy program fences and the installed reader;
  - the anchor and selection paths;
  - no-spill session enumeration for the existing operations;
  - R13 sidecar text against code;
  - hash bindings.
- **Not examined:**
  - any PostgreSQL run of my own, including the canary witness;
  - real procfs, cgroup or cross-UID behaviour;
  - the native birth library;
  - the owner tool;
  - capture at a realistic table size;
  - production NSS and loader behaviour.

The materiality basis is a change to launch authority, key inheritance, exclusion, descendant accounting or a protected sink, under 0.42 §B3, the E24 decision and C2 F-launch.

**3. Variants.** I evaluated 22 single-edit mutant variants and one unmutated baseline.
- **Selection.** I chose the 16 new edits (H01 to H16) before running, one per helper or caller guard I judged material from reading the code. The six MY edits repeat the r3 review's edits unchanged, to check closure.
- **Criterion.** Whether the existing suite fails.
- **Change after seeing results.** H09's first edit produced a syntax error, so it measured nothing. I corrected the edit and reran it once.
- **Experiments.** Two experiments, each run once.
- **Scope.** No selection among variants and no held-out data. Codex's nine mutants were reused, not rerun.

## Appendix: mutant edits and experiments

Each mutant replaces exactly one unique text span in a fresh copy of S. All paths are under `src/upms/`.

- H01: `gateb_b3_helper.py`, drop `credentials != [peer] or` in `_receive`.
- H02: drop `or not _alive(holder)` in `_serve`.
- H03: reduce the start guard to `_started_pid == os.getpid()`.
- H04: delete the `_close_inherited(...)` line.
- H05: delete the `setrlimit(RLIMIT_CORE ...)` line.
- H06: delete the stop/cancel kind check.
- H07: delete the `operation in self.children` check.
- H08: delete the dead-postmaster check.
- H09: replace the owner tuple check with `False`.
- H10: drop the `S_ISFIFO` clause.
- H11: the holder passes no peer to `_receive`.
- H12: drop `and value == ""`.
- H13: delete the live-slot drain check.
- H14: drop `or not _alive(self._pidfd)` before send.
- H15: replace the snapshot regex with `.+`.
- H16: `upgrade_capture.installed_reader` returns the handoff result.
- MY3 to MY12: the r3 review's driver edits (`R/.dev/wip/i16c/review-b0dr4-b3r3/driver/mutants.py`, SHA-256 `3e7ccdda…`).

Experiments, in a test module subclassing `tests.test_gateb_b3_glue.HelperDeath`, with its `launch_inputs()` fake backend:
- **E1.** A forked holder runs `upgrade.run_e24_fixture` with `accept_private=lambda: None`. `capture` starts the source postmaster, then calls `child.kill()`, then `child.stop()`. It records the helper's pidfd liveness and `parent.empty()`. Result: `kill:b3_helper_lost stop:b3_helper_lost helper-alive:True parent-empty:False`.
- **E2.** A forked holder runs `run_e24_fixture` with `accept_private=lambda: canary`. `capture` calls `launch.drain()`, then forks a child. That child calls `helper.start_public_helper(**{**inputs, "attempt": "keyed"}, stack=...)`, runs `memory_canaries(second.pid, (private,))`, then drains. Result: `started found=1`.
