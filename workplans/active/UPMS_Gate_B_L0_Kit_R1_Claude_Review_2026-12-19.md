# Independent review: Gate B L0 owner kit, r1

- Date: 19 December 2026
- Reviewer: Claude (Anthropic, Opus 5.5). Cross-family reviewer of work by GPT-6.2 Sol (Codex). I am not the author.
- Method: SSDP 7.2.1, `software-design` Independent Review contract. No task or workplan assigns another `protocol_version`.
- Worktree: R/.dev/wt16m at `bb3bc6a`, branch `upms-increment-16c-merged`. The subject files are untracked. I did not change the worktree.

## Bound inputs

Subject files. Each hash matched the brief before review and again after review.

| File | SHA-256 |
|---|---|
| ops-draft/upms-l0-qualify.py | 62153c1e9d788c9c7a6d0833a088182143fc82b6ff7bbf223f81f69a12918316 |
| tests/test_gateb_l0_kit.py | 09a38273ade2e3ba1bc4a6170af5374eff3768e6b00a2c2e15e342af4fa6721b |
| workplans/active/UPMS_Gate_B_L0_Owner_Run_Sheet_2026-12-19.md | 5c4614f9b36147e16e6772b1f7e422b1ed47c7d968c687d99e725a97b9f2b339 |
| workplans/active/UPMS_Gate_B_L0_Policy_Qualification_Record_Template_2026-12-19.md | 73fd7b1564b69844a0188e1f2e9aeeee035fcce8f8707cd02ee8cb476ede33bc |
| workplans/active/UPMS_Gate_B_W25_Continuity_Log_Template_2026-12-19.md | 13891a3eba47a681c5b0dec5a8978e1f160a86d64142b78029e3ffb63361a071 |

Authority, shipped code and claims that I read:

| File | SHA-256 |
|---|---|
| workplans/active/UPMS_Increment_16c_Gate_B_Implementation_Workplan_Candidate_14.md (§4 L0 row) | 0d94b10db2c313a0fa7ac5c0b0f6153574c6ddfabaeb88212d48f9a0695b0ba4 |
| workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_r7_2026-12-18.md (W23a, W23b, W25) | f525ff2c8a2a1cac4641d010c6523c9239e4a7f8858f17c99e14926959a6b5ae |
| workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md (§B3.3, §B9 item 2, owner tool item 5) | 8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86 |
| workplans/active/UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md | 15dbb9f4cadb66a58fa925de81aa4f6f98d9749f187e8cc7eb37be3cc1580166 |
| workplans/active/UPMS_Owner_Decision_Gate_B_OD2_Applied_Check_2026-12-19.md | d0c53ff0d9c1797805fa95d7002e8fbe6aa33aa54ccf731fe8d8e38e62828653 |
| workplans/active/UPMS_Increment_16c_Gate_B_Successor_Workplan_Candidate_2_2026-12-19.md (W25 closeout, W23a successor) | 4f7b7507583b70eb3586ddbeb0bf1f0294f7611749a12aea065f905181248e9c |
| src/upms/gateb_host.py (shipped sampler) | d16b221c3873f06f579f9f32cee4f90eae3b906d933dd9af60b11929d64c015f |
| src/upms/gateb_entry.py (path binding, probe list) | f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515 |
| ops-draft/upms-luks.sh (frozen owner tool) | 6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a |
| tests/test_gateb_owner.py (owner stub W23a test) | 9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc |
| R/.dev/runs/s16cl0/brief.md | 516df822731177a9e64e404cc539ab363511c8eccd512ac62159f9998fa3a61d |
| R/.dev/runs/s16cl0/report.md | f1bfe70b63f32d1521d446146c10e4401291894ba1910668ce25419c2e2b0c85 |

## SERIOUS CHALLENGE

**SC-1. The L0 live subset of W23a is undefined, and part of it cannot be realized with the shipped callers.** Route: the D4 witness table owner (W23a row, column "Live row here": "L0 pre-provisioning subset") and the Candidate 14 L0 row ("W23 pre-provisioning refusals sampled"), for an owner decision.

- The row does not say which faults must be shown live at L0, or which caller must refuse.
- Three cases cannot be isolated live at the owner entry. Dumpability and both core limits are set by the owner tool itself before its check (upms-luks.sh `main`). An unreadable core pattern has no ordinary host setting.
- The only owner-tool entry that runs the policy check before any setup exists is `setup`. That entry is not a safe witness (see finding (c) below). A fault that did not take effect lets `setup` go on to create keys.
- The supervisor's guard sits at PREPARE in an enrolled instance. That is after provisioning, so it cannot give a live pre-provisioning refusal at L0.

So L0 cannot close on W23a until the owner chooses one of these:

- (i) the L0 live subset is the clean live sample through the shipped sampler, plus the fixture refusal credit. Live faults go to B-3 and L3, where the row already places the full checks.
- (ii) the owner approves a no-provisioning live refusal procedure. That needs an owner-tool change through a successor amendment.

This does not block taking the L0 sample. The kit already keeps the live W23a row open, which is correct.

## Verdict

**PASS with repairs.**

- The sampler script, its tests and the two templates are sound for what they claim. The script calls the shipped sampler. It is read-only and refuses root. It stamps time, boot ID and hashes. It cannot change host settings.
- **Can the owner run L0 with it after the `nohibernate` step?** Yes, for the L0 sample, the policy record and the W25 start, once F-2 is repaired. F-2 is a short run-sheet edit: bind the kit to a committed revision and to the expected hashes. L0 still cannot close until SC-1 is decided.
- F-1 blocks a clean sample on this host today. It also blocks L1, because the owner tool applies the same hibernation rule.

## Findings

### F-1 (High, blocks L0 and L1; host and owner decision, not a kit defect). The host fails the shipped hibernation predicate.

- Location: src/upms/gateb_host.py `_hibernation_enabled`, and ops-draft/upms-luks.sh `Tool.policy_failures`, "hibernation" entry.
- Evidence: I read the files directly on this host with `cat`. `/sys/power/state` is `freeze mem disk`. `/sys/power/disk` is `[platform] shutdown reboot suspend test_resume ` (with a trailing space). Both checkers accept only a kernel without the `disk` state, or a disk mode reading of exactly `[disabled]`. The OD-2 systemd masks change neither file. The OD-2 applied check already said that hibernation is "masked, not removed from the kernel".
- Failure scenario: the L0 sample reports `hibernation: VIOLATION` and exits 1. At L1, the owner tool's `setup` refuses with "hibernation". The supervisor's PREPARE guard holds with `current_clean_policy_sample_required`.
- Repair (owner-run; no code change): boot with the `nohibernate` kernel parameter. In Linux, that parameter makes hibernation unavailable. Then `/sys/power/state` drops `disk` and `/sys/power/disk` reads `[disabled]`. It also sets `noresume`, which fits OD-2. I took this behavior from my knowledge of the kernel source. I did not run it on this host.
  - After the reboot, verify both files with `cat`, then take the L0 sample.
  - Record the old and new boot IDs.
  - Start the standing policy period after that reboot and clean sample. No key exists yet, so the reboot opens no continuity gap.
  - The owner should record this as a change to the means of OD-2. The OD-2 text says the masks disable hibernation, and the shipped gates disagree.
- Not recommended: loosening the predicate to accept masks. That would be a D4 change against §B3.3 "hibernation disabled", and it needs its own review.

### F-2 (Medium; the run sheet). The sample is not bound to a reviewed revision.

- Location: run sheet §1 and §3. Record template row "Worktree branch and commit, kit SHA-256…".
- Problem: step 3 compares the hashes in the record with the same files on disk. That only checks consistency, so it always matches unless a file changes mid-run. Step 1 expects "the commit for this run" but never defines it. The kit is untracked at `bb3bc6a`, so the commit does not contain it. Neither document checks for a clean checkout of the three files.
- Failure scenario: someone edits the kit, `gateb_host.py` or `gateb_entry.py` in the worktree before the run (for example while debugging). The sample then qualifies code that nobody reviewed, and every check in the run sheet still passes.
- Repair:
  - Commit the kit.
  - In the run sheet, name the exact commit and the three expected SHA-256 values.
  - Add `git -C "$WT" status --porcelain -- ops-draft/upms-l0-qualify.py src/upms/gateb_host.py src/upms/gateb_entry.py` and expect empty output.
  - Compare `kit_sha256`, `sampler_sha256` and `entry_sha256` with the listed values. Do not compare them only with the files on disk.
  - Add an "expected vs observed hashes" row to the L0 record template.

### F-3 (Medium; evidence scope and a D4 attribution mismatch). The owner's pre-provisioning guard does not use the shipped sampler.

- Location: ops-draft/upms-luks.sh `Tool.policy_failures` (from line 931), which `policy()` and `open_all` use. The W23a row names the producer "H sample_memory_policy → O/S policy guard".
- Problem: the owner tool checks five host predicates with its own code. It does not use `gateb_host.sample_memory_policy`. The guard that gates the first key creation is therefore not the code that L0 samples. The live L0 sample qualifies the supervisor sampler only. The template says "The script calls the shipped supervisor sampler", which is accurate. But neither the record nor the run sheet says that the owner tool's predicates are not qualified by the sample. No test compares the two sets of predicates on the same inputs.
- Spot check: on today's host readings, both checkers agree (hibernation fails, the rest pass). I found no divergence on the W23a cases. The two checkers parse differently: for example, the owner tool needs `/sys/power/disk` to equal exactly `[disabled]\n`.
- Repair:
  - (a) Say in the record template and the run sheet that the owner tool's predicates are covered by its stub test, not by the live sample.
  - (b) Add a fixture differential test that runs both checkers on the same inputs. Include today's host readings and the `[disabled]` and no-`disk` readings expected after `nohibernate`.
  - (c) Route the producer attribution to the witness table owner. Either correct the row for O, or have a successor align the owner tool.

### F-4 (Low; run sheet). Exit code 1 is ambiguous.

An uncaught exception also exits 1, with a traceback and no `Saved` line. Examples are an import failure or an unreadable source file for hashing. The run sheet reads exit 1 as "hold". Repair: say that exit 1 without a `Saved` line means the sample is incomplete. Or wrap `main` so that unexpected exceptions exit 2.

### F-5 (Low; tests). Some behavior is not tested.

Six of my mutants survived (see Variants):

- a failed self-protection still giving `OK`;
- the probe-set check removed;
- `fsync` removed;
- the root refusal removed;
- the protected-directory refusal removed;
- `entry_sha256` replaced with a constant.

Repair: add small tests for:

- protection failure → `HOLD` and exit 1;
- euid 0 → exit 2 with no file;
- a protected working directory → exit 2;
- `entry_sha256` equal to the hash of `gateb_entry.py`.

### F-6 (Low; optional). Kit details.

- The sample has no host identity. Add `/etc/machine-id` or the hostname.
- The sample has no raw non-secret readings for `power/state`, `power/disk`, `resume`, `kexec_crash_loaded` and `core_pattern`. These would help the owner record "the exact reading". Leave swap paths out.
- The directory is not synced after the evidence file is created.
- The working-directory guard does not cover `/var/lib/upms-luks` or the repository itself. The run sheet asks for records outside the repository, but the kit does not enforce it. An unprivileged owner cannot write to the protected roots anyway.

### F-7 (Low; run sheet §4 planning table). The live fault plan has no refusal caller.

- The table says "collect the named refusal" but names no caller. The kit only samples and does not refuse. The owner tool's `setup` is unsafe as a witness (finding (c) below). The rows give no exact commands ("use the host's reviewed commands").
- This is acceptable only because the live row stays open. The table should say plainly that it is planning only and has no approved caller.
- Note: the host is in the hibernation fault state right now. If the owner takes one sample before the `nohibernate` reboot, that gives a free live sampler-level reading of the hibernation case. It is not a gate refusal.

## Disposition of Sol's findings

**(a) Hibernation predicate vs OD-2 masks: confirmed, and wider than reported.**

- The shipped sampler fails on this host. So does the owner tool's own check, which applies the same rule.
- This blocks the clean L0 sample and also L1 `setup`. The `nohibernate` route fixes both with no code change. See F-1.

**(b) Live W23a needs an approved refusal procedure: confirmed.**

I raised it as SC-1. The row is ambiguous, and the dumpability, core-limit and unreadable-pattern cases cannot be realized live at the owner entry.

**(c) The owner setup touches protected paths before its policy check: confirmed.** The exact code in ops-draft/upms-luks.sh:

- `Tool.locked` (line 388) calls `locks.acquire(... actor="O", mode="exclusive")`. That creates `/run/upms-luks/` and `lifecycle.lock` (src/upms/gateb_lock.py, lines 107–127).
- `run_locked`, lines 410–426, runs before the check:
  - creates `/var/lib/upms-luks` (`trusted_dir(..., create_last=True)`);
  - creates `/etc/upms-luks` (0700), `/etc/upms-luks.d` and `/mnt/upms` (`directory`);
  - syncs `/etc`.
- `load` (from line 480), on a fresh setup, publishes `serials.tsv`, the publication journal, `owner-v8.json` and `manifest.tsv` (`publish("setup-state")`).
- Only then does `open_all` call `self.policy()` (line 1567). That still comes before `setup_backing` and `create_key` (line 1137).

Consequence:

- It is not a breach of §B3.3. No key, mapping or `cryptsetup` call comes before the check, and `main` sets the core limit and dumpability first. The pre-check writes hold no secret.
- It is a real defect for witness use, for two reasons:
  1. A refused live `setup` leaves durable owner history. In the same boot, the never-enrolled `teardown` (0.42 owner tool item 5) can remove it. After a fault that needs a reboot (resume or hibernation profiles), `teardown` refuses: "held: teardown requires the setup boot" (line 1859). The residue then needs the permit route, and the host no longer meets L1's "clean disposable host".
  2. A fault that did not take effect, or that was restored early, lets `setup` pass the check and create scratch keys before L0 has closed.
- The owner stub W23a test checks that no device command and no ready marker appear. It does not check for the state and manifest residue.

Severity:

- Low as an owner-tool defect, since no contract is breached.
- Medium as a hazard for the live witness. The run sheet already warns about it correctly.

Owner: the B-0b owner tool, which is frozen and ratified. Any fix goes through a successor amendment, for example:

- a read-only pre-setup `policy-check` that runs before any write; or
- moving the `setup` policy check ahead of the first durable write.

What it blocks:

- Only a live owner-tool W23a refusal at L0, if the owner requires one (SC-1, option ii).
- It does not block the L0 sample.
- It does not block L1. On a clean OD-2 host the check passes before any key. A refused L1 setup in the same boot can be torn down.

## Checks on the brief's points

1. **Shipped path and read-only.** Confirmed.
   - The kit calls `gateb_host.sample_memory_policy(gateb_entry._paths())` and reuses `_POLICY_PROBES`.
   - Mutant M1 replaced the call with a reimplementation, and the tests caught it. M11 pointed the kit at the real host paths, and the sentinel caught it.
   - It refuses euid 0, writes one 0600 file in the working directory, and refuses `/etc/upms-luks*`, `/run/upms-luks` and `/mnt/upms` as that directory. It changes only its own process limits.
   - The record carries the start and end time in UTC, boot IDs before and after, three source hashes and a payload hash. The payload hash detects corruption, not tampering, and the template says so.
   - I checked that `python -IB` imports the kit's modules from `src` with the live default paths. That was an import-only check; I did not run the kit.
   - The `dumpable` and `core_limit` results measure only the kit process after it sets its own controls. They always read OK when self-protection succeeds. The template states this limit.
2. **W23 refusals.**
   - The kit feeds sampler outputs from fixture inputs into the shipped supervisor PREPARE guard in an enrolled fixture, ten isolated faults in all. It asserts the hold `current_clean_policy_sample_required` and an unchanged store.
   - That is supplied-observation credit at the supervisor, after provisioning. It is not a live pre-provisioning refusal.
   - The owner stub test covers the owner side, with seven cases, in the fixture.
   - No real setting is changed. Fault flips appear only as owner planning, opt-in, with restore steps, and not as commands. See SC-1 and F-7.
3. **Run sheet.** Plain and in order. No step needs an agent to use privilege. The issues are F-2, F-4 and F-7. The hibernation hold text in §3 is accurate.
4. **Templates.**
   - The L0 record covers owner, host, setup, hashes, OD-2, standing-policy start and boot ID, sample, W23a evidence, W25 link and disposition. It states what the sample does and does not prove, including the §B9 item 2 crash gap and that "a later OK leaves that gap open".
   - The W25 log has: per-generation and recovery-session rows with UTC and boot ID; samples at each §B3.3 point; boot changes; handoffs with both acknowledgments; incidents tied to affected generations and open intents; dispositions and scrubs; closeout. It says a fresh sample cannot certify an earlier interval.
   - The gaps are the F-2 hash row and the F-3 scope note.
5. **Tests.** 3 tests passed, and the sentinel reported zero real-host probes. The owner stub W23a test also passed.

## Evidence

**Executed by me:**

- hash checks of all subject files, before and after review;
- `python -m tests -v tests.test_gateb_l0_kit` in W, through the prescribed command: 3 passed, sentinel zero;
- `python -m tests -v tests.test_gateb_owner.Owner.test_W23a_policy_independent_refusals_before_fixture_device_effect`: 1 passed;
- 14 kit mutants run on a scratch copy (see Variants);
- an import-only check of the kit's modules under `-IB`;
- read-only `cat` of `/sys/power/state`, `/sys/power/disk`, `/sys/power/resume`, `/sys/kernel/kexec_crash_loaded`, `/proc/sys/kernel/core_pattern`, `/proc/swaps` and `/proc/cmdline`. Readings: swap table empty, resume `0:0`, crash kernel `0`, core pattern `core`, hibernation exposed, and no `nohibernate` on the command line.

**Reused, not re-executed:**

- Sol's run of 8 tests: the 3 kit tests, the owner W23a test and 4 `tests.test_gateb_host.MemoryPolicy` tests. I did not rerun `MemoryPolicy`.
- The OD-2 applied check record.

**Missing (none of it is mine to produce):**

- a live L0 sample;
- any live refusal;
- any `nohibernate` boot;
- any W25 interval.

**Not run, by instruction:** the kit against the real host, the owner tool, sudo, systemctl.

## Null envelope

**Examined:**

- the five subject files;
- the shipped sampler and its path binding;
- the owner tool's policy predicates and its setup order up to `create_key`, including teardown admission;
- the fixture binding and sentinel;
- the authority rows;
- the live policy readings on this host;
- fixture test results and mutants.

**Not examined in depth:**

- the rest of the owner tool outside the policy, setup and teardown paths;
- the B-3 glue and staging files (another reviewer's subject);
- the full test suite;
- `MemoryPolicy` host tests (not rerun);
- how the kernel behaves under `nohibernate` on this exact kernel (reasoned, not executed);
- whether the owner account's Python environment is complete.

**Materiality basis:** a finding is material if it can change whether L0 can be run or closed, or what an L0 record proves.

## Variants

**Count and kind: 14 single-line mutants of ops-draft/upms-l0-qualify.py** on a scratch copy, run against the unchanged test file. One was a no-op control and 13 were real mutations.

The first harness attempt failed for all 14 mutants, including the control. The scratch copy lacked `tools/`, which `src/upms/_hostcheck_tool.py` links to. I fixed the harness and reran all 14. I report only the rerun, and nothing was selected.

The no-op control passed, which validates the harness.

**Killed (7):**

- M1: sampler replaced by an all-OK reimplementation
- M2: boot-ID equality dropped
- M4: self-protection skipped
- M5: `source` forced to `live_host`
- M7: exit code forced to 0
- M11: real `HostPaths()` used; the sentinel caught it before any real read
- M13: second boot-ID read skipped

**Survived (6; see F-5):**

- M3: protection error ignored
- M6: probe-set check dropped
- M8: no fsync
- M9: no root refusal
- M10: no protected working-directory refusal
- M12: constant `entry_sha256`

**Selection criterion:** none. Every mutant is reported. No held-out data was involved.

**Lineage:** all my own work in this session. No agents or tools were delegated.

## Owner questions

1. Do you approve booting the Gate B host with `nohibernate`, as an owner-run step before the standing policy starts and recorded as a change to the means of OD-2? Or do you want the masks-only reading reviewed as a D4 predicate change? I do not recommend that route.
2. For SC-1, which L0 W23a live subset do you choose?
   - (i) the clean live sample plus fixture refusal credit, with live faults at B-3 and L3; or
   - (ii) an approved no-provisioning live refusal, which first needs an owner-tool successor change.
3. Do you want one optional sample taken before the `nohibernate` reboot, to keep a live sampler reading of the hibernation case?
4. Do you accept that the live sample qualifies the supervisor sampler only? The owner tool's predicates would rest on its stub test plus the F-3 differential test.
