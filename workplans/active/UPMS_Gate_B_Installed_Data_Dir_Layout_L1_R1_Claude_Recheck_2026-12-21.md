# Recheck: data-directory layout r5, round L1 R1, at d221d0a

Reviewing model: Claude Opus 5.6 (`claude-opus-5-6`). This is a cross-family recheck of code written by GPT-6.2 Sol. SSDP 7.2.1. 21 December 2026.
Claude agents drafted the ratified layout text and wrote the L1 review, so this recheck is not independent of either.

## Binding

- Subject: `git diff a7b1a30 d221d0a`, read in W and run in C. The code at a7b1a30 is the same as at ccbd00e, which the L1 review covered.
- L1 review, SHA-256 `e00f2c00f2fb7b34a154a78b42419c8fb8773b820fe1d5bb538bad558e9109c2`.
- Implementer's report, SHA-256 `4efef3e1e787b3b0bfe6e619476b5cb0b359005b936df540dd01ebc976d5fdb0`.

## Verdict

**PASS with repairs**, for fixture use only.

- F-L1-02 to F-L1-04, F-L1-06 and F-L1-07 are repaired at the real entry points. F-L1-05 is repaired as it was listed.
- One repair opened something new. With a misplaced `socket` setting, a policy incident now writes lock files into a managed allocation (F-L1b-01). Repair this and recheck it.
- F-L1b-02 is a gap in the tests, not a defect in the code. I found no new SERIOUS CHALLENGE.

## State of the earlier findings

| ID | State | Evidence |
|---|---|---|
| F-L1-01 | Unchanged, as intended | `check_live_project` and the FIRST block-charge rule are not in the diff. |
| F-L1-02 | Repaired, with the side effect F-L1b-01 | I ran the failing case, a violated host policy with `OWNER_DIR/backup` linked into `stage`, on both commits. At service start, the old code wrote no witness and d221d0a writes one, for supervisor-first and owner-first incidents. The repository tests cover the same case for `--reconcile-gate-b` and the restricted disposition. They pass, and fail when I put the check back. |
| F-L1-03 | Repaired | FIRST, PREPARE, first-write, READER and the source launch call one function. FIRST accepts an empty `archive-staging`, and refuses `objects/junk` and a missing `pg_hba.conf`. |
| F-L1-04 | Repaired | The record writer and the helper use one function and report the inode of `live`. Making the writer report `pg` again fails the new test. |
| F-L1-05 | Repaired as listed | Each guard named in the smallest repair now has a negative with a passing control. The rest of the shared inventory has no negatives: F-L1b-02. |
| F-L1-06 | Repaired | Any entry in `archive-staging` is refused, a sealed final name included. That is the agreed rule until L2. |
| F-L1-07 | Repaired | The report states the change and its rule. The test keeps the unknown stage name and expects the same witness. |

## New findings

### F-L1b-01 · Medium, regression · an incident writes lock files inside an allocation

- **Where:** `src/upms/upgrade.py:504` (`_gate_b_endpoints`), reached from `src/upms/upgrade.py:557` through `src/upms/gateb_entry.py:864`.
- **Cause:** policy incidents and the restricted disposition now skip the whole endpoint check. They still take the two endpoint locks. The legacy lock code creates the lock files, and missing parent directories, next to the configured `socket`.
- **Case:** the host policy is violated and `socket` is `<mount>/instance/stage/s`. Run `upgrade --reconcile-gate-b`.

| Commit | Result |
|---|---|
| a7b1a30 | Refuses `target_allocation_unproved` and creates nothing. |
| d221d0a | Records the witness and creates `stage/s.cutover` and `stage/s.lease`. With `stage/run/s` it also creates `stage/run`. |

- **Reproduced:** yes, on both commits, for supervisor-first and owner-first. For the disposition I only read the code.
- **Effect:** §4.6 keeps the runtime endpoint outside every managed tree, and §4.3 NI-6 closes the stage root. After the host policy and the setting are corrected, reconciliation refuses `recovery_copy_name_unclassifiable` until someone removes the files by hand.
- **Limits:** it needs a wrong `socket` setting. By reading, the successor (B-0d) locks do not have the problem, because they live in their own directory.
- **Same hole, older:** service start takes its locks before any placement check (`src/upms/daemon.py:2638`). It leaves the same files on both commits, so this round did not cause that part.
- **Smallest repair:** before taking the endpoint locks, refuse if the parent of `socket`, as written or resolved, lies in an allocation. Check only `socket`, by path. A linked `backup` then still does not block an incident. Call the same check before the locks at service start.
- **Trial:** I tried this in a private copy, in `_gate_b_endpoints` only. The command refused with no files left, the linked-`backup` incidents still recorded their witness, and the 11 selected layout and disposition tests passed.

### F-L1b-02 · Low, evidence · guards that no test I ran covers

I made 22 single edits of my own and ran each alone. Seven were caught and 15 were not. For edits to `instance_layout.py` I also updated the hash in the owner tool. Otherwise every owner test fails on the hash alone, which says nothing about the rule.

| Edit that no test noticed | Weight |
|---|---|
| The endpoint check in `_require_configured_live` (`gateb_entry.py:814`) | Matters most. It is the only check of `backup` placement at service start. With it removed, my start-sequence probe admitted the linked `backup`; unchanged code refuses `target_allocation_unproved`. |
| The endpoint check before the locks when readiness is absent and scratch is mapped (`gateb_entry.py:903`) | A later check still refuses, by reading. Only the lock order is lost. |
| In `instance_layout.py`: directory owner, device and mode; `kms.json` mode; `pg.log` link count; tokenizer hash; credential names; credential mode; shard prefix; staged-object name; empty `pg_tblspc`; group or world write bits | Ten separate edits. Each rule is right in the code. Most were also untested before this round. |
| The final re-listing, the match of `pg` to the `live` child, and the parent-child check in `capture_role_identity` | Weak evidence. The first guards a race; for the other two, the callers' pins or target checks cover part of the ground. |

- **Caught:** the endpoint check in the full fallback and in the full entry; the check wrongly applied to the disposition or to incidents; the wrong inode in the record; the `archive-staging` rule; the required PostgreSQL files.
- **Limit:** I ran each edit against the layout tests that bear on it, not the whole suite. A text search of the Gate B tests found no other case that varies these rules.
- **Smallest repair:** one start-sequence test with a linked `backup`, and one table-driven test that runs `check_live_inventory` over small bad trees.

## Answers to the questions

1. **Repaired at the real entry points?** Yes; see the table above.
2. **Anything newly opened or refused?**
   - Opened: F-L1b-01. The two callers of `reconcile_policy` are the command and service start. The restricted disposition also has two ways in, and neither runs the endpoint check.
   - Order: the full entry, the full fallback and direct admission check placement before they lock. Service start does not, as before.
   - Codes: `instance_busy` is unchanged with and without an incident, on both commits. The inventory still gives `live_instance_inventory_unproved` at PREPARE and READER, and the owner tool still prints its own `held:` text.
   - Two small changes, neither material. With readiness absent, a failed binding is now reported before `instance_busy`. Stray `ValueError` and `RuntimeError` in reconciliation now give `target_allocation_unproved` instead of a traceback; `UpmsError` still passes through.
3. **Is anything lost in the move to `instance_layout.py`?** No.
   - I ran the old check, the new check, and the new file loaded alone under Python 3.10 on 24 trees. All agree except for a sealed name in `archive-staging`, which is the intended change.
   - The service list, tokenizer hash, identifier pattern and staged-name pattern are the same values, and the old import names still work.
   - The function now raises `ValueError` instead of `model.Refused`, which is a subclass of it. All callers catch `ValueError`.
   - The pinned hash in the owner tool matches the file.
   - Loading it only for the fixture build is right today: `enroll` refuses outside the fixture build before it reaches this code, and installed setup accepts only empty role roots. When the installed procedure is built, note that the shared check compares owners with `os.geteuid()`. The tool runs as root there, so the service user must then be passed in.
4. **Do the tests prove the report's claims?** Yes, for what it states. Its module counts add up to 708. It says openly that integration passed 40 of 43 and that the rest passed in a replay. The claim that the inventory is shared is true; that every rule in it is tested is not claimed and not so.
5. **Is it the simplest code?** Close enough. The owner tool lost about 30 lines of duplicate rules. `before_observe` and `acquire_endpoints` are two hooks for one action. They could become one, but I would not hold the round for that.

## Examined and not examined

- **Read:** the L1 review, r5 §§3 to 6, the product and test diffs, then the report and findings. I did not reread the r5 ratification record or r5 §10; I took §10's rules from the L1 review.
- **Run on unchanged code in the sandbox, over TCP:**

| Tests | Result |
|---|---|
| owner | 77 passed |
| upgrade | 54 passed |
| recovery, nonce, object store, credentials | 68 passed |
| integration, full module | cut off: 36 of 43 finished, all passed |
| b3_glue, layout tests only | 7 of 9 passed |

- **Integration was cut off.** The lead deleted C at about 17:21 while this module was running, so it has no final result. The log shows 36 tests finished, all `ok`, and no failure. The last write was after the deletion, and the log has no time for each test, so a few of these finished after it. I stopped the run and did not repeat it. The finished tests include all ten layout tests and the disposition test.
- The two b3_glue failures are the real PostgreSQL source-stop tests. They timed out waiting for the server; I take the sandbox's block on Unix sockets as the cause but did not prove it. The implementer's log shows them passing outside the sandbox.
- **Also run:** the 39 selected tests on the mutant copy before any edit (all passed), my endpoint, start and inventory probes, and the 22 edits.
- **Not run:** the rest of b3_glue, and the routing, enablement, protocol, host, b0d, storage and upgrade image, source and matrix modules.
- **Not examined:** the real host, LUKS, real quotas, installed READER or enrollment, and the separate sparse-file change.

## Closing statements

- **Material findings:** F-L1b-01. F-L1b-02 is a lesser evidence gap. I launched no agents or other models.
- **Realized results and gate evidence:** yes. I produced fixture test and probe results, and reviewed the implementer's report and logs as evidence for the fixture binding. What I examined and did not is listed above. No scientific results were involved.
- **Variants:** yes.
  - Two product versions were compared: a7b1a30 and d221d0a.
  - The 22 single edits were chosen from the diff before any of them ran. After the baseline proved slow, I cut the test selection for each edit to the tests that bear on it.
  - One trial repair was made after seeing F-L1b-01. It is not proposed as final code.
  - One probe was corrected: the start sequence first asked for a launch, which is held for another reason, and was rerun with in-process admission.
  - No variant was selected or tuned as a result.
- Probes, the edit script and logs: `R/runs/s16clayL1brev/`.
