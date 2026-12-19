# Delta check: Gate B L0 owner kit r2

- Date: 19 December 2026
- Checker: Claude (Anthropic, Opus 5.5). Cross-family checker of repairs by GPT-6.2 Sol (Codex). I am not the author of the kit or of the r2 repairs. I wrote the r1 review, so this is a delta check by the same reviewer, not a fresh independent review.
- Method: SSDP 7.2.1 (no task or workplan assigns another `protocol_version`), `software-design` Independent Review contract.
- Worktree: R/.dev/wt16m at `9e8f6fb`, branch `upms-increment-16c-merged`. I did not change the worktree and made no Git writes in the repository.

## Bound inputs

Subject. Each hash matched the brief at the start and again at the end.

| File | SHA-256 |
|---|---|
| ops-draft/upms-l0-qualify.py (r2, modified in place) | 61b89c3dc649a60d62832463f2975185ad888607ec8b8d41608e46f4d0dada0b |
| tests/test_gateb_l0_kit.py (r2, modified in place) | da536d4847ebd4e2113edc15067e0d3a5de107c60fda1f140d8fefa045b1f0b5 |
| workplans/active/UPMS_Gate_B_L0_Owner_Run_Sheet_r2_2026-12-19.md | b1f87d5328fe289f9fe7d1af1972c36685ab477118074c2f091685d1cfecdbfe |
| workplans/active/UPMS_Gate_B_L0_Policy_Qualification_Record_Template_r2_2026-12-19.md | 9da023917a0c6ff3238d9e01a1eab1323ede2c6fec404532587beb256f32c357 |

The r1 versions at HEAD: script 62153c1e…6316, tests 09a38273…1b, run sheet 5c4614f9…b339, template 73fd7b15…33bc. These match the r1 review.

Other inputs I read:

| File | SHA-256 |
|---|---|
| workplans/active/UPMS_Gate_B_L0_Kit_R1_Claude_Review_2026-12-19.md | 74af3b4c3f689083fa88e6e13b6158f89b83fb7a5bce3ba71c3ec219a0404f43 |
| workplans/active/UPMS_Owner_Decision_Gate_B_L0_SC1_Live_Refusals_2026-12-19.md | 6b5ae2464ed1efe44fd1b66172495f0a7010bf6c914e89035a42e23a705a4c1b |
| workplans/active/UPMS_Gate_B_W25_Continuity_Log_Template_2026-12-19.md (unchanged r1) | 13891a3eba47a681c5b0dec5a8978e1f160a86d64142b78029e3ffb63361a071 |
| src/upms/gateb_host.py (shipped sampler, unchanged) | d16b221c3873f06f579f9f32cee4f90eae3b906d933dd9af60b11929d64c015f |
| src/upms/gateb_entry.py (path binding, unchanged) | f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515 |
| ops-draft/upms-luks.sh (frozen owner tool, unchanged) | 6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a |
| R/.dev/runs/s16cl0b/brief.md | 14b30724d0c52e175f35ff088c724c044bf63857676f6eb385400f89f44a66d5 |
| R/.dev/runs/s16cl0b/report.md (as now on disk; see N1) | befa60d97d14d65c8c403e96fe9605b315d892de12bbc5a19c4bf4275963d4e5 |
| R/.dev/runs/s16cl0b/run.jsonl (Sol's transcript; read for the lost report text) | not hashed |

## Isolation from the parallel run

- `git diff HEAD --stat` shows the parallel run changing only `src/upms/gateb_b0d_close.py`, `gateb_b0d_cutover.py`, `gateb_b0d_launch.py`, `gateb_b0d_lock.py` and `tests/test_gateb_b0d.py`. `ops-draft/upms-luks.sh`, `gateb_host.py` and `gateb_entry.py` are unchanged from HEAD.
- The kit's runtime import closure is `upms`, `errors`, `gateb_adapter`, `gateb_entry`, `gateb_host`, `gateb_ledger`, `gateb_lock`, `gateb_nonce`, `gateb_owner_records`, `gateb_protocol`, `gateb_recovery` and `ids` (import-only check under `-IB`). None of these is being changed. No kit or test file names `gateb_b0d` or `gateb_b3`.
- One dependency is shared: the new cross-check test reads `ops-draft/upms-luks.sh`, which is in the parallel run's scope. It is unchanged now. See N3.
- I ran the tests in W and again from a scratch `git archive` export of HEAD with the r2 files copied in. Both gave the same result.

## SERIOUS CHALLENGE

None.

## Verdict

**PASS with repairs.**

- F-2 to F-7 are genuinely repaired. The change maps match the diffs.
- All 11 tests pass. The fixture sentinel reports zero real-host probes. All 21 of my mutants were killed except one equivalent mutant (see Variants).
- The one required repair (N1) is an integrator action, not a change to the subject files. The run sheet tells the owner to take the expected SHA-256 manifest "from the r2 delivery report". That report no longer contains it. The integrator must supply the manifest together with the r2 commit ID.

**Readiness for the owner.** The kit is ready for the owner to run L0 after the `nohibernate` reboot once the integrator has:

1. committed exactly the four r2 subject files, with the hashes above, on top of `9e8f6fb`, staged by explicit path and with none of the parallel run's edits;
2. given the owner the full commit ID (`L0_COMMIT`) and a manifest in a durable place (N1).

N2 and N3 are low. They are worth putting in the integrator's binding note to the owner, but they do not block. Every one of those failure modes stops the run safely.

On this host today, `/sys/power/state` still reads `freeze mem disk`, and `/proc/cmdline` has no `nohibernate`. The owner's reboot has not happened yet. That is expected; F-1 stays with the owner.

## Disposition of r1 findings

| Finding | r2 change | Disposition |
|---|---|---|
| F-1 (host fails the hibernation rule) | Run sheet §3 requires the `nohibernate` boot, and the template records it. | Open with the owner, as planned. This is not a kit defect. |
| F-2 (sample not bound to a revision) | §1 exports an exact full commit with `git archive` into a fresh `mktemp -d` directory under the evidence directory. It checks the manifest with `sha256sum --check --strict` and lists the three expected sample hashes. The template has rows for expected and observed commit and hashes. | **Repaired.** I ran blocks 1 and 2 against a scratch Git repository holding the r2 files. A correct full commit with a correct manifest passed. A 12-character commit ID stopped the block. A changed manifest line stopped it. A repeat run with `cp -n` kept the existing records. The remaining gap is N1. |
| F-3 (owner tool not qualified by the live sample) | (a) The run sheet §4 and template "Evidence limits" both state the integrator's decision under D-147. (b) A new test feeds the same fixture inputs to `gateb_host.sample_memory_policy` and to the owner tool's real `Tool.policy_failures` from the embedded Python. | (a), (b) **Repaired.** The test is sound: it loads the exact embedded source with the entry point disabled. My three owner-side mutants were all killed. (c) The producer attribution to route to the witness table owner is not in either r2 document. It was in Sol's original report, which was overwritten (N1). It stays open, recorded here. |
| F-4 (exit 1 ambiguous) | The script returns 0 for a saved OK, 1 for a saved HOLD, and 2 for a refusal or any `Exception`. The run sheet requires the `Saved` line and a verified record for 0 and 1. | **Repaired.** Mutants N4 and N7 were killed. `--help` exits 0 with no `Saved` line, which the table treats as incomplete. |
| F-5 (surviving mutants) | Tests added for protection failure, wrong probe set, missing host ID, root refusal, protected and repository directories, an unexpected error, a failed directory sync, and the entry hash. | **Repaired.** I re-made M3, M6, M9 and M12, and all were killed. My new mutants N3, N12 (sync) and N6, N8, N10 (directory guard) cover M8 and M10. |
| F-6 (host ID, raw readings, directory sync, guard) | Adds `host_id` from `/proc/sys/kernel/hostname`, which must be non-empty for OK. Adds five raw non-swap readings, a directory fsync, and a guard against `/var/lib/upms-luks` and any directory under a Git checkout or worktree. The guard runs before the import. | **Repaired.** The hostname is weaker than `/etc/machine-id`, but the template also asks for a separate host ID, so this is acceptable. A parent that cannot be read makes `lstat` raise, which ends as exit 2. That fails closed. |
| F-7 (fault table had no caller) | The fault table is marked open for B-3 and L3, citing the owner's SC-1 decision. There is an optional read-only sample before the reboot. | **Repaired, and consistent with SC-1 (i).** The run sheet and template give L0 the clean live sample plus fixture credit only. Live faults go to B-3 and L3 under separate owner authorization. Owner setup stays out of L0. The step before the reboot runs only the read-only kit. |

## New findings

### N1 (Medium; integrator, before the owner run). The manifest the run sheet relies on is gone.

- Location: run sheet §1, "Get the expected SHA-256 manifest from the r2 delivery report". The report is R/.dev/runs/s16cl0b/report.md.
- Observation: Sol wrote a full report with an "Expected export manifest" section (SHA-256 `6315c3ad…a80a3`, per Sol's own check in run.jsonl). At 15:02:51 the run wrapper replaced `report.md` with Sol's final chat message (1818 bytes, `befa60d9…`). The current report has no manifest. It also lost Sol's routing of the parser differences and the F-3 (c) attribution, and its full variant history. The transcript run.jsonl keeps the command that built the manifest, but not the hash lines.
- Failure scenario: the owner cannot fill in `L0_EXPECTED`. The block stops on `test -s`. Or someone builds the manifest from the live worktree, which is the binding F-2 was meant to stop.
- Repair (integrator; no change to the subject files):
  - Commit the r2 files as described under Readiness.
  - Generate the manifest from that commit's export.
  - Check it against the hashes bound in this check.
  - Give it to the owner with `L0_COMMIT` in one durable record, for example the integrator's binding note in `workplans/active/`.
  - The expected lines, if the commit holds these exact bytes:

```text
61b89c3dc649a60d62832463f2975185ad888607ec8b8d41608e46f4d0dada0b  ops-draft/upms-l0-qualify.py
da536d4847ebd4e2113edc15067e0d3a5de107c60fda1f140d8fefa045b1f0b5  tests/test_gateb_l0_kit.py
b1f87d5328fe289f9fe7d1af1972c36685ab477118074c2f091685d1cfecdbfe  workplans/active/UPMS_Gate_B_L0_Owner_Run_Sheet_r2_2026-12-19.md
9da023917a0c6ff3238d9e01a1eab1323ede2c6fec404532587beb256f32c357  workplans/active/UPMS_Gate_B_L0_Policy_Qualification_Record_Template_r2_2026-12-19.md
13891a3eba47a681c5b0dec5a8978e1f160a86d64142b78029e3ffb63361a071  workplans/active/UPMS_Gate_B_W25_Continuity_Log_Template_2026-12-19.md
d16b221c3873f06f579f9f32cee4f90eae3b906d933dd9af60b11929d64c015f  src/upms/gateb_host.py
f49ebcd58172f3e7f2ee8ecf084251228cdcd6ae3c50659f8d541b836df38515  src/upms/gateb_entry.py
6b5ae2464ed1efe44fd1b66172495f0a7010bf6c914e89035a42e23a705a4c1b  workplans/active/UPMS_Owner_Decision_Gate_B_L0_SC1_Live_Refusals_2026-12-19.md
6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a  ops-draft/upms-luks.sh
```

  - The last line is my addition (see N3). The run sheet's own description of the manifest does not list it, but `sha256sum --check` accepts extra lines.
- Process note: the Codex run wrapper should not overwrite a `report.md` that the agent wrote. It should write the final message to a separate file.

### N2 (Low; run sheet §1 and §3). Interactive-shell hazards.

- Location: §1 `set -e -o pipefail`; the post-reboot block in §3.
- Failure scenario 1: if the owner pastes §1 into a login terminal, the first failure closes that terminal. That includes a short commit ID, which fails with no message. The owner loses the error text, and `set -e` stays on for the rest of the session.
- Failure scenario 2: the qualifying sample comes after a reboot, so `R`, `PYTHON`, `L0_DIR` and `L0_EXPORT` are gone.
  - The post-reboot block then runs `cd ""`, which succeeds and stays in place, and `"" -IB "/ops-draft/…"`, which exits with 127.
  - The table treats that as incomplete, so it is safe. But the sheet does not tell the owner to set the variables again, or to re-run the manifest check on the existing export after the reboot.
- Failure scenario 3: the sheet gives no expected result for the optional sample before the reboot. The expected result is exit 1, `HOLD`, and only `hibernation: VIOLATION`.
- Repair, in the integrator's note to the owner or in a later r3:
  - start a fresh `bash` before pasting §1, so a failure returns to the login shell with the error still visible;
  - after the reboot, set the four variables again, pointing `L0_EXPORT` at the existing `export.*` directory, and re-run the `sha256sum --check --strict` line before sampling;
  - record `cat /proc/cmdline` showing `nohibernate` as the "evidence of the `nohibernate` configuration" that the template asks for;
  - state the expected result of the sample before the reboot.
- I checked on this host: coreutils 8.32 `cp -n` returns 0 when the target exists, so a repeat of §2 is safe.

### N3 (Low; test binding). The cross-check depends on a file in the parallel run's scope.

- Location: `test_owner_and_supervisor_policy_verdicts_on_shared_inputs` reads `ops-draft/upms-luks.sh` from the tree it runs in.
- Failure scenario: the r2 commit, or a later owner rerun from an export, contains a changed owner tool from the parallel B-3 run. The "owner stub result and cross-check, with exact tested versions" row then refers to an owner tool that was not ratified. Or the pinned parser-difference subtests start failing, for a reason unrelated to L0.
- Repair: commit the L0 r2 files alone (see Readiness). Put the owner tool's hash in the manifest (N1). Record that hash in the template's "Owner tool revision and SHA-256" row.

### N4 (Low; D4 witness table owner and B-0b owner tool, later). The parser differences are wider than reported. See the next section.

## The hibernation parser differences

**Sol's two cases: both confirmed** by the r2 test and by my own run.

- (1) `disk` is in `/sys/power/state` and `/sys/power/disk` reads `[disabled] \n`: the supervisor says OK, the owner tool says fail.
- (2) `/sys/power/state` reads `freeze mem mem\n`: the supervisor says UNKNOWN, the owner tool says pass.

**Further cases I found.** I compared the two checkers on 179 fixture inputs: 156 pairs of state and disk readings, plus format variants for resume, crash kernel, swaps and core pattern. There were 23 differing inputs in five classes:

| Class | Example | Supervisor | Owner tool |
|---|---|---|---|
| A. Space around `[disabled]` while `disk` is present (Sol's case 1, plus a leading-space variant) | `[disabled] \n`, ` [disabled]\n` | OK | fail |
| B. Duplicate state label (Sol's case 2, any disk reading) | `freeze mem mem\n`, `freeze disk disk\n` | UNKNOWN | pass |
| C. State line with no final newline | `freeze mem disk` with `[disabled]\n` | UNKNOWN | pass |
| D. Resume device with a leading zero | `00:0\n` | OK | fail |
| E. Swap header with no final newline, or followed by a blank line | header only, or header plus `\n` | UNKNOWN | pass |

C, D and E are new. D and E are outside hibernation. The r2 test pins only A and B.

**Consequence: none for L0, L1, or the live faults at B-3 and L3.**

- In no class does either checker pass a reading that means the policy is violated. Each difference is about how strictly the checker reads the text format.
  - Every input the owner tool passes in B, C and E means "no hibernation" or "no swap".
  - Every input the supervisor passes in A and D means "disabled" or device 0:0.
- None of these texts is one the kernel produces. In the Linux source, as I know it, and not executed on this kernel:
  - `state_show` prints each state label once and ends with a newline;
  - `disk_show` prints exactly `[disabled]\n` when hibernation is unavailable;
  - `resume_show` prints `%d:%d\n`;
  - `/proc/swaps` always prints its header with a newline.
- After `nohibernate`, `hibernation_available()` is false. `/sys/power/state` then has no `disk`, so neither checker reads `/sys/power/disk`. Both pass on the expected `freeze mem\n` (with or without `standby`). The canonical case is in the r2 test and agrees.
- Live faults at B-3 and L3 change real settings, so the kernel formats the text. The differences cannot arise there either. Faking the text with a bind mount is not a planned procedure.

**Owner and timing.**

- No fix is needed before L0 or L1. `gateb_host` needs no change. The supervisor is the stricter, fail-closed reader in B, C and E. Its looser readings in A and D are still semantically correct.
- The owner tool (B-0b, frozen and ratified) should take the alignment in its next successor amendment, together with the open write-before-check finding. The simplest route is for the owner tool to use the same parser as the shipped sampler. Then the W23a producer cell "H sample_memory_policy → O/S policy guard" becomes true for O.
- Until then, the D4 witness table owner should record the F-3 (c) attribution in the next table revision, with these five classes: the owner guard uses its own predicates and is covered by its stub test and the r2 cross-check, not by the live sample.
- The post-reboot sample's raw readings will confirm the kernel format on this host. The run sheet already makes the owner verify them.

## Evidence

**Executed by me:**

- Hash checks of all subject and bound files, at the start and the end.
- `nice -n 19 python -m tests -v tests.test_gateb_l0_kit` in W with the prescribed command: 11 passed, sentinel zero.
- The same suite from a scratch export of HEAD with the r2 files, using the exact §4 command from the run sheet with an absolute interpreter and no PATH change: 11 passed, sentinel zero.
- 21 mutants (see Variants).
- A fixture comparison of 179 inputs across both checkers, from a scratch copy, with the sentinel active (zero probes).
- The run sheet blocks 1 and 2, run against a scratch Git repository and a scratch HOME: accepted, short-ID, changed-manifest and repeat cases. I did not run the kit itself outside the fixture.
- An import-only check of the kit's module closure under `-IB`.
- Read-only `cat` of `/sys/power/state`, `/sys/power/disk` and `/proc/cmdline`, and `ls` for `.git` above the planned evidence directory (none found).
- A diff of r1 against r2 for the script, the tests and both documents.
- Reading Sol's transcript to recover what the overwritten report held.

**Reused, not re-executed:**

- the owner stub W23a test from the r1 review (`tests/test_gateb_owner.py`);
- Sol's claim that the archive check rejected r1 against the r2 manifest. I ran my own equivalent instead.

**Missing (not mine to produce):**

- the r2 commit and the manifest record (N1);
- the `nohibernate` reboot;
- any live L0 sample;
- any live refusal;
- any W25 interval.

**Not run, by instruction:** the kit against the real host, the owner tool, sudo, systemctl, sysctl, mount, cryptsetup, losetup.

## Null envelope

**Examined:**

- the r2 script and tests in full, and their diff against r1;
- the r2 run sheet and template in full, and their diff against r1;
- the owner tool's `policy_failures`;
- the supervisor's `_hibernation_enabled`, `_lines`, `_single_line`, `_swap_enabled` and `_core_pattern_is_non_file`;
- the SC-1 decision;
- the kit's import closure against the parallel run's diff;
- the run sheet's shell behavior in scratch;
- the current host power readings.

**Not examined:**

- the W25 template, which is unchanged and was reviewed in r1;
- the rest of the owner tool;
- the parallel run's B-0d and B-3 changes;
- the full test suite;
- kernel output on this kernel after `nohibernate` (reasoned from source knowledge, not run);
- the owner account's environment if it is not this account.

**Materiality basis:** a finding is material if it can change whether the owner can run L0, whether L0 can close, or what the L0 record proves.

## Variants

**Count and kind.** 21 single-change mutants, run against the unchanged r2 test file on scratch copies of a HEAD export with the r2 files in place:

- 1 no-op control;
- 13 new-code mutants of the r2 script (N1 to N13);
- 4 re-made r1 survivors (M3, M6, M9, M12);
- 3 mutants of the owner tool's predicates in a scratch copy (O1 to O3).

**Results:**

- The control passed.
- All 13 N mutants and all 3 O mutants were killed.
- M3, M6 and M9 were killed.
- My first M12 used the correct entry hash as its constant, so it was an equivalent mutant and survived. I re-ran M12 with a wrong constant (the sampler's hash), and it was killed. I report both runs.
- N8 (narrowed `/etc/upms-luks` prefix) also tripped the fixture sentinel: the mutant reached an `lstat` under the protected path, and the sentinel caught it. The sentinel works.

**Comparison.** One fixture comparison set of 179 inputs, chosen before I ran it. Nothing was selected from it; all differences are reported.

**Selection criterion:** none. No mutant or input was selected. No held-out data was involved.

**Lineage:** all my own work in this session. I launched no agents. Sol's 7 script variants and 2 manifest pairings, and my 14 r1 mutants, are earlier evidence. I did not count them here.
