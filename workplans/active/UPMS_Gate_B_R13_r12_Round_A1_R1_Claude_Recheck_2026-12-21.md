# UPMS Gate B R13 r12 · Round A1 repairs R1 · Recheck by Claude

21 December 2026 · SSDP 7.2.1 · D4 implementation review of commit `3f91e35` against `dd594e8` (`ops-draft`, `src`, `tests`)

A Claude agent (Opus 5.6) wrote this record. Codex wrote the code, so the review crosses model families for the code. Claude also wrote disposition r7, Erratum 1 and the first A1 review, so nothing here is an independent opinion of those texts.

**Verdict for fixture binding: PASS with repairs.** All seven findings of the first review are closed in the product code for fixture use. F-A1-06 is closed only in part for installed use (F-A1R1-02). No SERIOUS CHALLENGE and no High finding. Two repairs come before binding, and both change tests only: two delivered tests fail on a machine whose hard core-file limit is not zero (F-A1R1-01), and five guards on the changed lines can be removed without a test noticing (F-A1R1-03).

## 1. Inputs

| Input | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `87f48a690e1abf5b5d945385f6264c9abacec4ed06135c1bcd35152dceebd19b` |
| `tests/gateb_owner_stub.py` | `77cf3164519553f213b4244a8563130b1c5f46a929f696d4f3b64e25f27fbe4a` |
| `tests/test_gateb_owner.py` | `a302245067196b55f4d2e94adb720325254dfef567fbbfcb0d00b4221283f8bb` |
| `tests/test_gateb_enablement.py` | `ef62da790106100035234425a8222208bde736f85bc9bec50568c5135919696c` |
| `tests/test_gateb_integration.py` | `1f5fe0e8b4bf3e78d3aecc04548ac7ddfd2ea461ad0a154af62274c4931af74d` |
| Implementation report A1 R1 | `c23d4fc3cc72fe5dbf8ea556a900654f997f1e71c2870697a4b46a9bf94be46f` |
| First A1 review | `5b6053c1e1c77d63bd56f0a0244605a85e9c9da714236f352b8d29bca03114af` |
| First reviewer's tests, `tests/test_review_a1.py` | `5deab095ba724cc48f297f7c20dd2a24f3fb84dc67d8e76f122e9fe2c1814c97` |
| r12 amendment | `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733` |
| Disposition r7 | `376ee7c5d33f5437bfc58070e6e7154351c25f6c74335ec19157c46b4cadcbc3` |
| Erratum 1 | `93f5373d3534d2354dc310c44a96d40190389d6bc153d8fb17e72ab9510bf294` |
| Owner endorsement of r7 | `26413861626614ff0a04a42ba117593e7a257b9835e6176a3cf0338c3c038915` |

The five changed files were compared with the commit and are identical. `src` has no change in this range. The report's digests for the state before the repair match the commit.

## 2. The seven findings

Line numbers refer to `ops-draft/upms-luks.sh` and `tests/test_gateb_owner.py` at `3f91e35`. "Removed" means that I took the repair out and ran the named test.

| Finding | Closed? | Code | Test, and what happens without the repair | First reviewer's test |
|---|---|---|---|---|
| F-A1-01 | Yes | `first_scope` 2037–2042, `enroll` 2055 | `test_R13_unsealed_enrollment_checks_last_use` (580) and `..._rechecks_last_use_during_validation` (600). Removed: both fail. | Both tests now fail, because `authorize` holds `scratch_last_use_unproved`. This is the repair: that file and its fixture inputs did not change. |
| F-A1-02 | Yes | `teardown` 2314–2326, `scratch_devices` 1616–1620, `mapped` 1339–1361 | `test_R13_teardown_reproves_last_use_at_every_retry_cut` (814). Removed: 27 subtests fail, the number the report gives. | Both tests now fail, because the retry holds. This is the repair. |
| F-A1-03 | Yes | Test only: `hide_scratch_mounts`, `tests/test_gateb_integration.py` 133 | `test_gateb_enablement`: 14 of 14 pass. Rows are now chosen by mount target, not by position. | None |
| F-A1-04 | Yes for the rows the first review named | Tests only | X1 to X7, X10 and X13 rerun by me: each is killed by the test the report names. X8, X9 and X11 have tests, which I read but did not run against mutants. | Not applicable |
| F-A1-05 | Yes, as a hold | `legacy_last_use` 1643–1644 | `test_R13_legacy_guard_requires_installed_cgroup_anchor` (883). Removed: fails. | **Still passes, and should.** It runs with the fixture switch on, where the guard keeps its old meaning. The repair acts only outside the fixture. |
| F-A1-06 | Fixture: yes. Installed: in part, F-A1R1-02 | `check_mount_slot` 1390, called at 1428, 1858 and 1994 | `test_R13_slot_refusals_can_be_repaired_and_retried` (1098): early scratch check removed, fails. `test_R13_slot_is_checked_again_after_mapping_open` (1134): late check removed, fails. | Its four cases now fail, because the retry succeeds. This is the repair. |
| F-A1-07 | Yes | Lines 3–6 | A comment. Its ten names equal the ten modules that the installed tool loads by digest. | None |

## 3. New findings

### F-A1R1-01 · Medium · blocks fixture binding · Two delivered tests depend on the caller's core-file limit

`tests/test_gateb_owner.py` 775 (`test_R13_teardown_drops_scratch_pins_before_unmount`) and 1134 (`test_R13_slot_is_checked_again_after_mapping_open`).

- **Scenario, executed.** On the unmodified copy, in a shell with soft limit 0 and hard limit unlimited, both tests fail: `umount failed (1)` and `fallocate failed (1)`. With `ulimit -Hc 0` first, both pass.
- **Cause.** The command double asserts that both core limits are zero (line 42). The owner's shell script sets them, but these tests call the owner tool inside the test process, which does not. An older in-process harness in the same file sets the limit itself (line 3023).
- **Consequence.** The module fails in an ordinary shell. The report's "107 passed" holds only where the limit is already zero, and the report does not say so. The two tests are the only witnesses for X5 and for the late slot check, so without the limit those two guards have no usable evidence.
- **Repair.** Set the limit for the child commands of these tests, or run the two cases in a child process that sets it, as line 3023 does. State the condition in the report.

### F-A1R1-02 · Medium · installed use only · The scratch slots are checked after the instance is already mounted

`begin_boot` 1856–1868 comes before the first scratch check at 1994.

- **Rule.** Erratum 1 makes a refusal the normal result on a host whose containing mount is shared. It allows two remedies: make that mount private, or give the slots a private mount of their own. The tool's message is "prepare a private mount containing the scratch slots".
- **Code.** On such a host the instance is checked only for an empty slot. It is then formatted (first `setup`), mapped and mounted at its slot beside the scratch slots. Only then is `verify` refused.
- **Scenario, modeled on the fixture.** `setup`, and separately `open` after a reboot, are refused with that message. A new private mount over the parent of the slots is modeled by an empty directory in its place. It hides the instance mount, and the same command then holds `unpublished_mapping_unverified`. With the same preparation made before the first run, both commands pass. I did not make a real mount.
- **Consequence.** No data is at risk. For one of the two allowed remedies, the state that F-A1-06 described remains. Making the existing mount private works, and so does removing the covering mount.
- **Repair.** Check the three scratch slots once before the first effect on the instance. Keep the present checks.

### F-A1R1-03 · Low · blocks fixture binding under r12 §17 · Five changed guards have no test that kills their removal

r12 §17 asks for a killing test for each guard. These single edits leave the selected tests passing. The delivered code is correct in every case; my own probes confirm it.

| Mutant | Guard removed | What then happens | Probe on the delivered code |
|---|---|---|---|
| N5 | The teardown loop's look for a mapper whose backing is gone (2337) | With an instance mapper left behind, teardown reports success and deletes the owner state and the key | Holds `missing backing for mapper: instance` |
| N6 | The mount lookup when the mapper is absent (in `mapped`, 1358–1360) | With a mount row left behind, teardown reports success | Holds, for `instance` and `verify` |
| N7 | The early slot check for `decompress` and `diag` | F-A1-06 returns for these two slots | Repair and retry work for all four slots, in `setup` and `open` |
| N8 | The place of the instance check, before its opening intent | The intent becomes durable before the refusal; a retry should still work. The report claims the order, and no test asserts it. | The refusal leaves the instance `reserved`, with no intent |
| N9 | The late slot check for the instance | An entry that appears between the checks is covered by the mount | Holds before `mount_intent` |

An owner crash alone cannot produce the states for N5 and N6, because the close comes before the deletion. They need an outside action, hence Low. **Repair:** let the retry test leave an instance mapper and, separately, a mount row; let the refusal test cover all three scratch slots; assert the instance step after a refusal; add the late case for the instance.

### F-A1R1-04 · Low · installed use only · The new hold also stops teardown, with a reason that no drain can clear

`require(STUB, reason)` at 1644.

- **What it holds on an installed host.** `setup` and `open` when they find readiness in place, so also a second start of the boot unit in the same boot. Every `teardown`, first run and retry. `authorize` and `activate` were held already.
- **What it does not hold.** `status`, `restore`, `policy-check`, `project-policy` and `disposition` do not call it. A first `open` of a boot does not call it either, and stops later at the formatter binding.
- **Scenario, by reading.** Teardown on an installed host returns `scratch_last_use_unproved`. r7 D-4 gives that code the meaning "a lawful drain and a fresh check may clear it". Here nothing clears it. The report's opening names only `setup` and `open` as held.
- **Repair.** Name teardown and same-boot adoption in the installed holds beside H-1. A separate reason for the unbound work parent would help the operator.

### Observation, older than this change

If `setup` is killed after it creates a backing file and before it records the file's identity, a following `teardown` writes its intent, deletes the instance backing and then stops at `backing identity differs: verify`. I ran it: a retry stops at the same place, and `setup` then refuses too. The first teardown gives the same refusal at `dd594e8`, so this is not a finding against R1. Only a never-enrolled host is affected. It should be routed on its own.

## 4. Answers on the points named for attention

- **`allow_removed_backing`.** Only the latched teardown and the teardown loop allow a missing backing. If any mapper row, device node or mount remains, the tool holds. I left a row, a node, both, or a mount behind, for `instance` and for `verify`; each time the retry deleted nothing. Outside teardown a missing backing still holds.
- **Can a legitimate state no longer finish teardown?** I found none in the fixture. Teardown still finishes from setups killed at six other points, and from all seven slot refusals of a first `setup`. Partly removed files finish at every cut. A latched teardown at a later boot is refused as before, by `load`, ahead of the new proof. A service process in another root or mount namespace now also holds a retry; r7 requires that. On an installed host see F-A1R1-04.
- **Scratch pins before the first unmount.** Closed on the first run and on a retry; keeping them on a retry is killed (N4). Teardown takes no instance pin on either path.
- **Early check and durable intents.** For scratch, a refusal leaves the generation `reserved`, with no opening intent. The same command works after the repair, and so does a run after a reboot. An `open` refused at `verify` keeps generation 2 `reserved` and uses it on the retry; no number is lost. For the instance, no header, key or intent is written before the check.
- **The module-table restore (`Owner.run`, 331).** It does not hide a product failure. Without it, two classifier tests fail with `unknown_action_or_actor`, as the report says: they load a test module late, which then binds to the owner tool's own copy of the protocol. Each owner command is its own process, so this mix exists only in the tests. I traced six tests. Only the pinned modules were replaced, and all were restored.

## 5. The report's claims

| Claim | Result |
|---|---|
| 107 owner tests pass | Only with a hard core limit of zero (F-A1R1-01) |
| 35 cuts, 34 unfinished retries, 21 with a descriptor | Agrees with the test's own list |
| 27 subtests fail without the proof after the latch | Reproduced |
| The module table caused the two classifier errors | Reproduced |
| The early check runs before the instance header or reopening intent | True in the code, not asserted by a test (N8) |
| Every entry rechecks O before it can unmount or delete | True. Removing that one line survives (N3), because each later command checks O again through the inherited lock. |
| "Installed `setup` and `open` remain held" | True but incomplete (F-A1R1-04) |

## 6. Mutants

One edit each to the owner tool, in a separate small tree. The hard core limit was zero. X10 and X13 change `gateb_proc.py`, with its pinned digest updated. Only selected owner tests were run, not the whole module. Unmutated control: 3 of 3 passed.

| Mutant | Edit | Tests run | Result | SHA-256 of the owner tool |
|---|---|---:|---|---|
| N1 | No hold when a mapper outlives its backing (1361) | 8 | Survived. Later checks still hold in all eight probe cases. | `0c505c9c70239845904b6fd2600e4527463128893812a9c08ffe68e0bec1ea44` |
| N2 | A missing backing allowed outside teardown | 34 | Survived. Same hold and message in my probe. | `b1430074d5d0fe5c4f4db42295fc1bd88548107dad61c9b2a780945978895b25` |
| N3 | No recheck of O after the teardown proof | 12 | Survived. Repeated by every later command. | `6722b60f79246dc8d2905b8ec14c4f101bc784944798d2aff82f72da81621647` |
| N4 | Keep the scratch pins on a retry | 1 | Killed | `32429dcbd2565b800bd5823ba34fef51c36b931360b66a3b7b65c1cdfbc9a677` |
| N5 | Loop skips a removed backing without a look | 12 | **Survived** | `685879c5e12a0f7574766706792d1b19ce8b3b7dc70094cd95e9888c20be879d` |
| N6 | No mount lookup when the mapper and backing are gone | 12 | **Survived** | `aee5e2952758e9c59685bc27f463cbed9fe57cd2a5da5ae870a83f5a60ff12e2` |
| N7 | Early check for `verify` only | 7 | **Survived** | `67a290040a9ee6719489fa43020a328527864aaf6877ab49a963e5ab731ad10e` |
| N8 | Instance checked after its opening intent | 4 | **Survived** | `6c637154af670eb42214da5a0257294a80eb3c441413fef8b6c4849dcf5289b5` |
| N9 | Late check for scratch only | 7 | **Survived** | `0e88b1e05f3c5e7f0c8d37fdb79f8fc8ea1b581ab2f05db75b434533319c5be1` |
| N10 | No early check for the instance | 3 | Killed | `4191e1ce14c6617eef858f3575595267e1f0446568f60dc4f93ade607692ac26` |
| N11 | A removed backing never allowed | 5 | Killed (W40a) | `7c6613c15a5cdccd5a13ce35965c0726776ad5fb1c3fde212fd3ded6890b7e89` |
| N12 | Enrollment proof after the checker | 3 | Survived. The checker only reads, so no effect differs; the order is r7 D-3. | `236512839537e683dac013950ff3927842e56051c6783f9f3a63aed06fee0b05` |
| N13 | No recheck of O after the enrollment checker | 5 | Survived. The plan check repeats it before the write. | `18a888a6c7ec5bfe07a559818ad06c505204aebd2e2814380b198b4cb70cbad3` |

Of the thirteen, three were killed and ten survived. Five survivors are redundant or have no different effect (N1, N2, N3, N12, N13); five are gaps (F-A1R1-03).

Repeats of earlier mutants, all killed: X1 to X7, X10, X13, and the report's five repair removals (enrollment proof, proof after the latch, installed hold, early scratch check, late check). That is 27 mutants in all.

## 7. Tests run

| Module, unmodified copy | Ran | Passed | Skipped | Failed |
|---|---:|---:|---:|---:|
| `test_gateb_owner`, hard core limit unlimited | 107 | 105 | 0 | 2 (F-A1R1-01) |
| The two failing tests again, hard core limit 0 | 2 | 2 | 0 | 0 |
| `test_gateb_enablement` | 14 | 14 | 0 | 0 |
| `test_gateb_integration` | 46 | 46 | 0 | 0 |
| `test_review_a1` (first reviewer) | 18 | 13 | 0 | 5, all expected, see §2 |

The PostgreSQL fixtures used TCP. No test in these runs failed for want of a Unix socket.

## 8. Findings, results and limits

**Material findings:** F-A1R1-01 to -04 and the older teardown observation. I launched no other agent.

**Results produced and reviewed.** I produced the test counts, mutant results and probe results above, and read the diff, the report, the first review and the governing clauses. Every process list, mount table, device and quota is a model from the test fixtures. The results show control flow only.

**Variants.** 27 mutants: 13 of my own, chosen on the changed lines to look for gaps, and 14 repeats chosen to check closure. The survival ratio therefore does not measure the suite. I wrote nine probes and ran them against the delivered code and, where useful, against a mutant or the parent. One probe first failed because of my own use of the reboot helper, and I corrected the probe. One mutant run was stopped and repeated after I found the core-limit cause.

**Not examined.**
- Any real mount, mapping, namespace, process census or crash (T15), and any installed run.
- The other modules in the report's table, the full suite, and several modules run together in one process.
- X8, X9, X11, X12 and X14, which I did not run again.
- Mutants against the whole owner module; a test outside my selection might kill a survivor.
- Round A2, round A0, and whether r7 and Erratum 1 are right.
