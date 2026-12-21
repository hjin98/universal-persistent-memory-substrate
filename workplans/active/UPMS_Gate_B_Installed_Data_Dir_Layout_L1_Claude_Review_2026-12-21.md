# Review: data-directory layout r5, round L1, at ccbd00e

Reviewing model: Claude Opus 5.5 (`claude-opus-5-5`). This is a cross-family review of code written by GPT-6.2 Sol. SSDP 7.2.1. 21 December 2026.
Claude agents drafted the proposal and the ratification record, so this review is not independent of the ratified text.

## Binding

- Subject: `git diff 1c382bd ccbd00e` in W, branch `upms-increment-16c-merged`. R is the repository's `.dev` folder; W is `R/wt16m`.
- Ratification `UPMS_Owner_Ratification_Gate_B_Installed_Data_Dir_Layout_r5_2026-12-21.md`, SHA-256 `11fc739dc2974a02b7052a15d49dfca408561e725594902d009fc02cd82105c8`.
- Proposal `UPMS_Gate_B_Installed_Data_Dir_Layout_Proposal_r5_2026-12-20.md`, SHA-256 `16d9e8b1ba2447de15329045f63b59860f4e37ba4b68466da22e9dda834e6e10`.
- Implementation report `UPMS_Gate_B_Installed_Data_Dir_Layout_Implementation_Report_L1_2026-12-21.md`, SHA-256 `348815a7eb344117e5422094ba4b4f3a700cdf422f3908b5791f6ad4c773e68b`.

## Verdict

**PASS with repairs**, for fixture use only. Repair F-L1-02 to F-L1-05 and recheck them before the owner binds this round.

- I found no way to make a wrong directory pass as `live` or `live/pg`, or to make a running or crashed PostgreSQL pass as cleanly stopped.
- The defects found are lawful cases now refused, two checks that disagree with each other, and guards that no test covers.
- There is one **SERIOUS CHALLENGE** to the ratified text (F-L1-01). The code follows that text; the text needs an owner in D3.

## Findings

| ID | Severity | Where | Failing case | Reproduced | Smallest repair |
|---|---|---|---|---|---|
| F-L1-01 | **SERIOUS CHALLENGE**, D3 | r5 §4.1 entry rule "no file is sparse"; capacity r6 line 38 "sparse regular data". Applied at `gateb_recovery.py` `check_live_project` and `ops-draft/upms-luks.sh` `fixture_first_live` | PostgreSQL 16 itself leaves a sparse file after a crash and a normal recovery. See the next section. | Yes: real PostgreSQL makes the file; a file of that shape is refused at FIRST and PREPARE | D3 and the capacity owner limit the dense-file rule to the relation files that `H` counts, and charge other files by allocated blocks, as `L` already does. Then change both checks. |
| F-L1-02 | Medium, regression | `gateb_entry.py` `_require_configured_live(require_pg=False)`, which calls `require_external_endpoints`; also `upgrade.py` `_gate_b_upgrade` | Host memory policy is violated and `OWNER_DIR/backup` is a link into `stage`. `upgrade --reconcile-gate-b` now refuses `target_allocation_unproved` and writes no policy witness. At 1c382bd the same case recorded the witness. This breaks §10.1 "Supervisor-first policy incident at any cut: proceeds on its anchor", §4.4 and NI-8. By reading, the owner-first incident and the restricted disposition use the same call. | Yes, on both commits | Do not call `require_external_endpoints` for policy incidents or the restricted disposition. Keep it for admission and for full-identity entries. Add this case as a test. |
| F-L1-03 | Medium | `upms-luks.sh` `fixture_first_live` against `gateb_recovery.py` `check_live_inventory` | The two live inventories disagree. FIRST refuses names §4.1 allows: an empty `archive-staging`, or a `tokenizer` directory. FIRST also accepts `objects/junk` together with a missing `pg/pg_hba.conf`; the service refuses `objects/junk` at PREPARE and requires `pg_hba.conf`. An instance can so be enrolled and then never prepared. | Yes, except the service's `pg_hba.conf` refusal, which I read only | Give FIRST the same name, type and object-store rules as the service. The tool can load the service's check as a pinned module, as it already loads others. If the lists stay separate, add one test that runs both on the same trees. |
| F-L1-04 | Medium | `upgrade_capture.py` `_HelperSource.cluster_identity` against `upgrade.py` `Server.cluster_identity` and `_prepare_image_attempt` | The helper now reports the inode of `live`. The only code that writes the capture record still records the inode of `live/pg`. `capture_prepared` compares the two, so every capture through the helper would refuse `image_binding`. Before L1 both used the same pin. No test joins the two, and the report only says the full capture is outside its evidence. | Yes for the mismatch (two inodes, same endpoint); the refusal is by reading | Record the role inode through one shared function in both places, and add a test that prepares a record and passes it to the helper source. |
| F-L1-05 | Medium, evidence | Tests for the new guards | The L1 brief asks for a test that kills a single-edit mutant of each guard. I made 20 guard edits in one copy and no test I ran noticed them (list and limits below). They include removing the whole live inventory and project check before PREPARE, READER and the source launch. The implementer's 13 mutants cover other guards; its report does admit that no full sweep exists. | Yes | Add negatives, each from a passing control: one unknown live name, a bad object-store entry, a foreign project tag, a wrong `live` pin for the source, a non-empty source temporary directory, an owner proof that changes after the plan, and an A5 tree over its limits. |
| F-L1-06 | Low | `check_live_inventory`, `archive-staging` | Any content is accepted. A directory holding `anything.partial` passes PREPARE. §4.1 allows only an empty directory or sealed final names. The brief leaves this inventory to L2 and the report says so, but until then the check accepts what it cannot prove. | Yes | Until L2, require the directory to be empty. |
| F-L1-07 | Low | `gateb_entry.py` `_owner_policy_observer` | The owner-first incident no longer reads the nonce and copy inventory. With an unknown name on `stage` it now records the witness; at 1c382bd it refused `recovery_copy_name_unclassifiable`. NI-8 supports the new behaviour, but the report's change table does not mention it and no test covers it. | Yes, on both commits | Record the change and its rule, and add the test. |

### F-L1-01 in detail

I started a real PostgreSQL 16 from the project environment, took a checkpoint, committed 12,000 small transactions, killed the server with SIGKILL, started it again and stopped it normally.

- The stopped proof passes and every name is lawful.
- `pg_subtrans/0000` has a size of 57,344 bytes and 16,384 allocated bytes. Recovery writes only the last page and leaves a hole before it.
- `check_live_project` then refuses `live_instance_inventory_unproved`, and FIRST refuses with the block-charge rule. I confirmed both with a file of the same shape in the fixtures.
- The hole needs roughly 2,000 to 4,000 or more transactions after the last checkpoint before the crash. From my knowledge of PostgreSQL, it stays until the server drops that file, which takes about 65,000 more transactions. Nothing in scope can clear it.

So one ordinary crash can make a healthy instance fail enrollment, PREPARE and the source launch. It fails closed. A hash index leaves the same kind of hole; I found no hash index in the source.

### Mutants for F-L1-05

One copy carried all 20 edits; I did not run each edit alone. Each edit removes or weakens a check, except (16), which changes which inode is reported.

- **Entry and service:** (1) inventory and project check in `_require_stopped_live`; (2) inventory check in the first-write observer; (8) endpoint check in `admit_direct`; (9) exact path match for path-only entries; (17) device and owner check of the `pg` child.
- **Source launch:** (3) inventory and project check; (20) the direct stopped read; (4) all of `LivePgPin.check` beyond the base pin; (5) the match between the `pg` pin and the held `live` pin; (6) the operand walk; (7) memory of a failed stop; (18) empty source temporary directory; (16) the helper's role inode.
- **Owner tool:** (10) PostgreSQL names; (11) descendant tags; (12) block and inode fit; (13) proof unchanged after the plan; (14) the closed list of live names; (15) contents of `keys` and `log`; (19) the cluster identifier in the receipt.

Results on that copy:

| Module | Tests | Result |
|---|---|---|
| upgrade, routing, owner | 53, 66, 73 | all passed |
| recovery, nonce, b0d | 20, 24, 48 | all passed |
| integration, 20 selected of 38 (all layout, W11, W12, W24 and PREPARE cases) | 20 | all passed |
| b3_glue | 99 | 93 passed, 5 skipped, 1 error because my copy lacks a `workplans` file it reads |

The five skipped tests need the relocatable PostgreSQL build. They could only bear on the source-launch edits. I read the two layout ones: they cover a clean and an immediate stop, and none of the source negatives listed in F-L1-05. The other 18 integration tests were not run on the copy.

Other checks may cover part of some edits: (13) and (19) are partly covered by the authorization digest, and (20) by the control read just before it. A short note that says so is enough where that is true.

## Answers to the questions

1. **Are the assigned rules met?** Mostly. The layout, the pin, plain identity, configured-alias refusal, the FIRST rule for an empty root and the running-source checks are in the code at the real entries. Row 17 of §10.1 ("Met") is no longer fully true (F-L1-02), and row 3 is only partly met (F-L1-03). I found no L1 duty presented as held. One consumer needs a name in L2: `_Entry._directory` gives an empty identifier, so ordinary admission after a release cannot match the registered `live` binding. That was so before L1, and release is L2 work.
2. **Can something wrong pass?** Not that I found. I read the checks for symbolic links, alternate mounts, renames, a changed parent and a different configured path. The PID file is checked on both sides of the control read in the service. The after-stop probe refuses a leftover `postmaster.pid`; I tested that, because it is not visible at the call. A killed and an immediately stopped server were both refused.
3. **Lawful refused, or newly accepted?** Refused: F-L1-01, 02 and 03. Newly accepted: F-L1-07. Also refused are the files of the logging collector (`log`, `current_logfiles`), which §4.1 excludes by name. `backup_label.old` and SSL files are excluded in the same way, by reading. Statistics files and `postgresql.auto.conf` changes pass. Teardown still accepts an empty instance and refuses a filled one.
4. **Identity and stopped proof.** They are separate at each consumer:

   | Consumer | Plain identity | Stopped proof |
   |---|---|---|
   | First-write and target observer | yes | separate, twice |
   | PREPARE and registration attestation | from the observer | `_require_stopped_live` |
   | READER handoff | from the observed state | `_require_stopped_live` |
   | Registration continuity (`cluster_identity`, `checked_intent`) | yes | not claimed |
   | Source launch | through the control read | control read, direct read, inventory |
   | Capture before and after | from the record | control read |
   | Owner FIRST | returned by the stopped read | the same read |
   | Supervisor-first and owner-first incident, disposition | none | none |

   F-L1-04 is the one place where the identities disagree.
5. **Fixture-only parts and holds.** `enroll` refuses outside the STUB before it reads anything, and the receipt is read only behind that gate. READER still ends in `reader_full_demand_unproved`. I found no change that opens HP-1 to HP-7. `credentials` is only a recognized name; nothing activates it.
6. **Do the tests prove their claims?** The changed expectations I read follow a rule: a real `pg` child, FIRST needing a filled instance, stage PostgreSQL names refused, plain identity surviving a PID file, and the incident with `pg` missing. The weak point is what is not tested (F-L1-05).
7. **Simplicity.** Acceptable. The directory list exists in the owner tool and in the service, and the surrounding rules already disagree (F-L1-03).

For later rounds: with this layout the legacy capture authority file (`<data_dir>.upgrade-custody`) would sit at the instance mount root, which §4.1 closes. It is unreachable on an enrolled instance today. Give it to the Gate C owner. I found no conflict between round A0 and L1.

## Examined and not examined

- **Read:** the ratification, r5 §§2 to 10, the Sol review, the L1 brief, all product changes, the test changes, then the report and findings. I read the two B1 binding records too, but the capacity and R13 texts only at the cited lines.
- **Run in the sandbox at ccbd00e:** upgrade, recovery and nonce modules, 97 tests, passed. My own probes: real PostgreSQL trees, FIRST, PREPARE variants, both incident types on 1c382bd and ccbd00e, the after-stop read, and the identity pair.
- **Seen from outside the sandbox** (`R/logs/L1-mods/s0.txt`, still running): 13 modules passed, including b3_glue (99 tests, none skipped) and integration (38 tests). Owner, protocol, recovery, routing and upgrade had no result there when I finished.
- **Not run:** the tests that need real PostgreSQL over Unix sockets inside the native helper (five skipped here), so I read them only. I did not run the integration, owner, routing or protocol modules on the unchanged commit myself.
- **Not examined:** the real host, real quotas, LUKS, the native C code, bind mounts inside one filesystem below `live/pg`, and installed READER or enrollment.

## Closing statements

- **Material findings:** the seven above. They come from my reading and probes. No agents or other models were launched.
- **Realized results and gate evidence:** I produced fixture test and probe results and reviewed the implementer's report and test list as gate evidence for the fixture binding. Examined and not examined are as above. No scientific results were involved.
- **Variants:** two code versions were compared (1c382bd and ccbd00e) for the incident cases. One mutant copy with 20 edits was run once; the edits were chosen before the run by looking for new guards without a direct test. No variant was selected or tuned. Two of my probes were corrected before use: one lost its output, and one did not reach a clean exit.
- Logs and probe scripts: `R/runs/s16clayL1rev/`.
