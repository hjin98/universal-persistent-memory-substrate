<!-- Recorded by Claude from a Claude (Opus 5.5) subagent delta-check report, .dev/wip/i16c/b0c-r2-delta.md. -->

**Verdict: PASS with repairs.** All 18 repair items are applied. One Medium and two Low clarifications remain (N1–N3, below). Each is a sentence-level change to R13 (and to G01's oracle for N1) that can be applied without another full check; a diff confirmation is enough. Once they are applied, the B-0c exit is met.

# Delta check of Gate B B-0c revision 2

17 December 2026 (UTC; the files are dated 18 December). Reviewer: Claude (Anthropic, Opus 5.5), cross-family to the author GPT-6.2 Sol (OpenAI). SSDP 7.2.1. Static, read-only review at worktree commit `389a665`.

**Subject.** The nine `_r2_2026-12-18.md` files in `workplans/active/` (D1, D2, D3, D4, D5, D6, R13 Interfaces, Producer Contracts, Exit Trace), compared with their revision 1 predecessors and with the review record `UPMS_Gate_B_B0c_Claude_Review_2026-12-18.md` and its parts A, B and C.

**Authority used.** Ratified 0.28 and 0.42 (`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md`, with the OD-8 record), the round 11i model `src/upms/gateb_protocol.py` and its tests `tests/test_gateb_protocol.py`, candidate 14 (R12–R14, §3, §3a, §3b, §7), `src/upms/gateb_host.py` and `ops-draft/upms-luks.sh` (revision 7).

## 1. The 18 repair items

| # | Item | Status | Where verified (revision 2 files, repo-relative) | Note |
|---|---|---|---|---|
| 1 | Readiness marker: boot plus generation projection; SC-3 withdrawn | Applied | R13 r2:72, :78; D1 r2:66; D2 r2:56, :59; Exit Trace r2:98; D4 r2 W04f/W10a/P04/G02/W19c | The marker is `boot LF` followed by `name gen fs-uuid` rows. That is the v7 marker (`gateb_host.py:624–637`) without its `manifest-sha256` line. It meets 0.42:243 ("boot identifier and every current generation"). AUTHORIZE and ENROLL require `_host_ready` (model:1942–1975), and pending or active line publication no longer invalidates the marker. See N2 for the model-mapping gap. |
| 2 | First-write observation: scoped pre-START absence, B-5a builds it, unknown-hold list complete | Applied | Producer r2 §2 (:45–59); D1 r2:112 (RESCIND `migration_writes == ()`); D5 r2:57–58; D4 r2 FW01/FW02/F97a, W12/E23; Exit Trace r2:96 | The unknown list now names nonce registration after `settle_prepared`, INVENTORY, READER, IMAGE, START, ABANDON, WRITE and ordinary admission, and states RESCIND's own `()` requirement (model:1786–1792, 1990). D5's M trajectory lists the seven nonce operations in model order (model:897–942). The post-START trace is carried to B-5b and Gate C, and Gate A keeps its proofs. See §2.4. |
| 3 | W44a oracle `capture_residue_without_authorization`; §B3.5 erratum to the owner | Applied | Producer r2:63; D4 r2 W44a; Exit Trace r2:97, :111 | Matches model:1181–1197 and the 0.42:173 label difference. |
| 4 | Earlier-boot mapping: one adapter rule with a named producer reason | Applied | D1 r2:64; D2 r2:74; D3 r2:131; Exit Trace r2:99 | `earlier_boot_mapping_present_or_ambiguous`; `mapping=None` only on verified absence. |
| 5 | `object_id` is the measured witness; D1:52 reconciled; L6b held for the owner | Applied | R13 r2:80; D1 r2:67; D6 r2:63; D2 r2:63; D5 r2:68, :79; Exit Trace r2:100, :110 | See §2.3 and N3. |
| 6 | SC-6 rebased on §B9.1 and §B4.4 with a conditional hold | Applied | Exit Trace r2:101; Producer r2 §6; D4 r2 W17c | |
| 7 | W47b at the first lawful settled-SELECTED boundary; no L3 credit | Applied | D4 r2 W47b; Exit Trace r2:102, :172, :177; D4 differences | |
| 8 | W28 stage-build held for the Gate C corrected writer; owner scope flagged | Applied | D4 r2 W28a–c; Exit Trace r2:103, :112; D5 r2:62 | |
| 9 | Same-boot `abandoned-open`: E.b supplied state only; genuine positive at L4 or E2 | Applied | D5 r2:59, :63; D4 r2 W32b, G04; D3 r2:130; D2 r2:81; Exit Trace r2:104, :190 | The L4 trajectory is lawful in the model. Reboot, then `_boot` (restart retirement, reserve, intent), then `process_crash` before mapping sets `interrupted_open`. A same-boot retry then takes `abandoned-open` (model:970–990, 2252–2258). |
| 10 | Outer switch: location, grammar, mode, fail-closed reader shared by B-0b and B-1 | Applied | R13 r2:71; D1 r2:71; D2 r2:56; D3 r2:69, :116 | The format is frozen, but the scope of "O applies the same decision" is ambiguous. See N1. |
| 11 | Recovery-copy name grammar and attempt identity independent of the ledger; legacy names | Applied | R13 r2:82–93; Producer r2:63 | Unmatched or legacy residue is passed as attempt 0. That reaches `capture_residue_without_authorization` (model:1111–1113, 1189–1197) and never authorizes. |
| 12 | Existing allocation-using launches classified as gated | Applied | D3 r2:71, E01/E02/E05–E07/E17/E19/E20/E34 (:75–108); D6 r2:64 | Matches the review's list. See §2.6. |
| 13 | D1: split row :54; drop the close-hold precondition; state START's prerequisite once | Applied | D1 r2:69–71, :185, :201 | |
| 14 | D3: ledger-only request; completion, removal and ADOPT; teardown-challenge cancellation | Applied | D3 r2:117, :123–124, :128; D4 r2 G03c/e/f | The cancellation matches `upms-luks.sh:353–360`. |
| 15 | RELEASE consumers include next-attempt PREPARE and DEENROLL | Applied | Producer r2:88; D4 r2 P08/P08a/P08b; D5 r2:65, :70 | |
| 16 | v7 `bound` tag retired; lock helper hash-pinned for O | Applied | R13 r2:76, :109; D6 r2:61 | v7 already holds on `bound` (`upms-luks.sh:925–931, 1024–1030`). |
| 17 | D4 and exit-trace corrections (B-F4 to B-F8, B-F10 to B-F12) | Applied | D4 r2 W03b (live "—"); W04i excludes post-mapper cuts; W41b with no L1; W12/E* "G02 gate refusal only, W12 projection guard unexercised"; W23a/W24a–b/C37e–f with B-3; W34a–b with B-4 retirement fixtures; W46a–c with L6a/L6b; ACT with the cutover-script review; M01 added; G02 with B-0b/B-1/B-4 isolated; W31b with B-0b; W09a/b after E; W44b, W31a, W45a–d and W14a–c discriminators restored; differences section updated (D4 r2:312–320) | |
| 18 | Citations: anchors and the candidate 9 range 75–284 | Applied | Exit Trace r2:193; D4 r2:76; Producer r2 §§2–4 | Mechanical check: all 222 line-anchored links in the nine r2 files anchor at their first cited line, and every range is within its file. |

## 2. Scrutiny of the new design choices

### 2.1 R13 outer switch (R13 r2:71)
- **The format is sound:** `R/etc/upms-luks.d/gate-b-enable`, exactly `enabled LF` or `disabled LF`, root:root, mode 0644, read through trusted descriptors with no symlink traversal, under the current lifecycle acquisition. Any other observation reads as closed. Updates are serialized under O's exclusive lock, so the switch cannot change inside an acquisition.
- **No B-0d mechanism is chosen.** It uses revision 7's lifecycle lock.
- **The added sentence is ambiguous.** "O applies the same outer-switch decision at enrolled owner/installed boot entries" goes beyond R12's definition (candidate 14:81–85). R12 limits the switch to O accepting enrollment and S admitting an enrolled instance. G01 (D4 r2:292) makes it "Installed O/S config → all D3 entries". That would include D3's E35 owner-first policy row (D3 r2:120) and restart accounting. See N1.

### 2.2 Readiness marker (R13 r2:72, :78)
- **Consistent with 0.42 §B7.1–2** (0.42:243–244) and with the model. `_readiness` is (boot, scratch current set) (model:1000–1001), and `_host_ready` compares it (:1014–1017). The marker is a superset: it adds the instance row and FS UUIDs.
- **Owner publications that preserve readiness keep the marker valid.** This removes SC-3's dead end; the review's Part B traced it to model:1324–1330 against 1768.
- **The format fails closed against revision 7.** The v7 reader requires a `manifest-sha256` line (`gateb_host.py:626`), and a v8 reader cannot parse v7's 2-field digest row as a 3-field generation row. The two formats are mutually exclusive.
- **Not frozen:** how the three-valued observation (`current`, `absent`, `unproved`; R13 r2:105) becomes the model's `State.readiness`. See N2.

### 2.3 `Directory.object_id` (R13 r2:80; D1 r2:67)
- **The encoding is consistent with the model within a session.** It is the SHA-256 of the model-codec JSON `["upms-directory-object-v1", filesystem, protection, protection_identity, inode, inode_generation, system_identifier]`, read on the held descriptor. Within a session the held pin fixes the object. A path-level replacement changes the inode, so `_aid_location` (model:810–817) fails first, and `registration_descriptor_required` (model:844) keeps its same-session meaning.
- **Across sessions** the model compares the session, not `object_id` (model:852–857). OD-6/OD-7 already accepts that residual.
- **Across O→S**, aliasing between equal-witness objects is acknowledged and routed (SC-5).
- **Some test-only states become unrealizable.** Test states where `object_id` differs while every measured field is equal (for example tests:1369–1372, 2897, 2921) can no longer occur in practice. That is a loss of detection power, which the residual and the routing already acknowledge, not an inconsistency.
- **Empty `object_id` is replaced by a producer hold.** The model uses `object_id=""` for "no held descriptor" (tests:2692, 3018). R13 replaces this with a producer hold when the measurement is missing. That is fail-closed. Registered bindings do not consult `object_id`, so nothing is lost after a restart.
- **D1's wording matches the review's recommendation** (Part A, the D1:52 note). Each acquisition has a fresh identity, while `descriptor_session` lasts as long as its pins. That is consistent with `process_crash` (model:2252–2258).
- **Not stated:** how a non-reused session integer is produced, and that path-to-pin identity must be re-verified when a session continues across a lifecycle reacquisition. See N3.

### 2.4 Scoped pre-START first-write absence (Producer r2:51–59)

I checked the witness against the model guards.

**Why no WRITE can exist at the witness's cuts.** WRITE needs `head.kind == STARTED` and a reconcile PROCEED (model:2080, 2102–2105). Reaching STARTED takes, in order: the START intent in A (R13 r2:98; 0.42:214); the ledger append; the A projection that supersedes the intent; then J and settlement (model:1394–1453). The witness accepts only two shapes, both with the effective head PREPARED, A at the exact PREPARED digest, the cut settled, and no STARTED row:
- no phase intent; or
- the exact synced START intent with an absent append.

**Each single-store rollback lands on unknown or on a pre-write state:**
- A ledger rollback after the STARTED append but before A projection leaves A = PREPARED plus intent. No write can have been authorized, so the witness holds.
- A ledger rollback after A projection leaves A = STARTED. The witness returns unknown.
- An A rollback with the ledger at STARTED: the ledger shows the STARTED row, so the witness returns unknown.
- A joint rewind is outside §B0.1. An in-profile OD-4 restore holds earlier (`owner_restore_pending_provenance`, model:1096–1100).

**Foreign writers.** Exclusion relies on D3's launch refusal and on B-4 routing, which is consistent with item 12.

**Conclusion.** Within the single-store-rollback threat model, the witness is ordered before any WRITE can be planned, and it uses a store (A on the instance) that is independent of the ledger document. This is the "independent durable witness with reviewed ordering" of 0.42:222. No finding.

**Note (successor scope only).** The "Present" row (Producer r2:53) says to include "any foreign attempt" in `migration_writes` but does not say which integer represents it. See N4.

### 2.5 Recovery-copy names (R13 r2:82–93)
- **Grammar:** `upms-b8-<sha256(enrollment identity)>-<ordinal>` plus one of the suffixes `.upmsimg`, `.upmsimg.partial`, `.working` or `.staging`, each at a declared root. The name length is well under 255.
- **Writer and model ordinal agree.** The writer uses the PREPARE ordinal, which is the model's `prior[-1].attempt + 1` (model:2084–2085). The sealer's `.upmsimg` suffix check (`upgrade_image.py:131`) accepts it.
- **Rollback is detected without the ledger.** Under a lone ledger rollback, current-tag residue keeps its encoded ordinal, so a missing PREPARED row is detected.
- **Foreign, legacy and re-enrollment residue holds.** Foreign or legacy residue maps to attempt 0, outside the positive domain, and holds. Residue from a previous enrollment also holds once re-enrolled, as the model requires.
- **Legacy UUIDs never become ordinals.**
- No issue.

### 2.6 Launch classification (D3 r2:71 and rows)
- **The classification is fail-closed and matches review item 12.**
- **Consequence for E01.** An enrolled instance cannot start PostgreSQL from a stopped daemon until B-0d (E01); E02's attach-only path remains.
- **No live outage results.** Candidate 14 §3b runs L1 and L2 on clean disposable or separately authorized hosts, so this is not a live-service outage within this workplan. It is an operational fact the successor should carry, not a defect.
- **Nothing changes a ratified rule or chooses a B-0d mechanism.** A grep for lock kind, creation primitive, quiescence, cgroup and kill finds only D6's existing "B-0d carries the mechanism choice" and ratified text.

### 2.7 Implementability for B-0b, B-1, B-2, B-4 and B-5a
- **Unambiguous apart from N1–N3.** The R13 record formats, the switch, the marker, the names and the API are concrete enough for parallel B-0b and B-1 work.
- **B-5a.** It has acceptance criteria: both shapes, plus the lost-intent, raw-versus-projected, lone-rollback, scope-substitution and foreign-write negatives.
- **B-2.** It has the name grammar and the attempt-0 rule.
- **B-4.** It has first effects for every launch entry.

## 3. Removed L1/L2 placements against candidate 14 §3a and §3b

Revision 2 removed live cells from W02, W03b, W04i, W04j, W08, W32b, W40d, W41b and RB02 (a mechanical comparison of the "Live row here" column). Candidate 14 requires these live parts:
- §3a: W01 at L1, W09a/b at L2, W10 at L1, W11/W20 at L1, W14/W16/W18 at L1 on the prepared route, W25 from L0, and W40's clean-teardown and unobservable-intent cases at L1.
- §3b: L0 W23 pre-provisioning; L1 inner-gate fresh-entry refusals; L2 W09a/b.

All are still present in revision 2:
- W01, W10a, W11 and W20 at L1;
- W14a–c, W16.1–13 and W18.1–12 at "L1 prepared";
- W40a and W40b at "L1 separate L0 setup";
- W09a and W09b at L2;
- W23a at L0 and W25 from L0;
- G02 "L1 fresh only".

Of the removed cells:
- **W40d** (enrolled-teardown refusal) is a fresh inner-gate refusal covered by G02 at L1.
- **RB02's and W03b's restore-serial parts** at L2 are covered by W09b ("newest body lost under surviving restore serial") at L2.
- **None of the others** is required by §3a or §3b.

**No required witness was dropped.** The retained extras (W04e, W04f, W04g, P04, P10) are reported under "Differences requiring review" (D4 r2:316).

## 4. Spot checks
- **SHA-256 bindings.** All 255 binding rows across the nine r2 files match `sha256sum` at `389a665` (D1 18, D2 20, D3 35, D4 37, D5 19, D6 25, Exit Trace 58, Producer 19, R13 24). The r2 files do not bind each other, which is expected; this delta check binds them.
- **Citations.** 222 line-anchored links were checked mechanically (anchor equals first line; range within file). Content was checked for 24 of them, and each matched its claim:
  - 0.42:171–176, 184/187, 205–223, 243–244, 257–260;
  - model:168–178, 805–857, 897–942, 965–1034, 1096–1116, 1181–1197, 1356–1375, 1420–1428, 1783–1868, 1942–1975, 1985–1997, 2040–2056, 2080–2120, 2150–2157, 2168–2174, 2252–2266;
  - `gateb_host.py:64–70, 624–709`;
  - `upms-luks.sh:270–276, 305–310, 350–362, 925–931, 941–948, 1024–1030`;
  - `upgrade.py:442–467`, `upgrade_capture.py:217–222`, `upgrade_image.py:124–135`;
  - `daemon.py:2447–2452`, `restore_command.py:735–740`;
  - tests:2286–2292;
  - OD-7 re-registration:5–11;
  - candidate 14:80–158 and 158–236.
- **D4 completeness (script).** 227 rows (222 in r1 plus P08a, P08b, G03e, G03f and M01). None removed. Every row has all eight columns non-empty under the same header. 109 rows changed.
- **No regressions.**
  - D1 still classifies all 29 Actions, 21 Checks and 54 `_RECONCILIATION_OPERATIONS` (mechanical match against the loaded model).
  - The D1 diff changes only the rows named in its change map.
  - No boot-close alternative reappears.
  - No D4 ID was lost.
  - The R12-allowed paths keep their classes.

## 5. New findings

| ID | Severity | Location | Counterexample | Repair (and whether it needs another check) |
|---|---|---|---|---|
| N1 | Medium | `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r2_2026-12-18.md:71` ("O applies the same outer-switch decision at enrolled owner/installed boot entries"); `…D4_Witness_Table_r2…md:292` (G01: "Installed O/S config → all D3 entries") | R12 defines the switch as O accepting enrollment plus S admitting an enrolled instance (candidate 14:81–84). It lists §B3.3 policy safety, §B0.5 readiness withdrawal, restart accounting, same-boot `abandoned-open` and §B7.2 projection as "still allowed" (candidate 14:113–118). Under R13 and G01 as written, a closed switch on an enrolled instance would make B-0b refuse D3's E35 owner-first policy row (`…D3_Entry_Matrix_r2…md:120`) and restart accounting. This can happen at E.a on the M fixture, or after an owner later closes a live switch. An owner-sampled violation would then go unrecorded while existing key lifetimes continue, contrary to ratified 0.42 §B3.3 (0.42:168: the owner withdraws readiness and records the incident for the full lifetime of each secret). B-0b and E.a could build opposite oracles. | Narrow the sentence. The closed switch refuses AUTHORIZE (first enrollment) and every S enrolled entry, plus any O enrolled operation that is not one of R12's still-allowed owner paths. Those paths (policy withdrawal and incident, OD-4 withdrawal, restart accounting, same-boot `abandoned-open`, §7.5 never-enrolled teardown) run regardless. State whether the installed boot open and readiness publication for an enrolled instance runs while the switch is closed. Align G01's oracle to match. This is a sentence-level change; a diff confirmation is enough. |
| N2 | Low | R13 r2:72, :105 (`observe_readiness` returns current, absent or unproved); D1 r2:66 | The model consumes `State.readiness` as (boot, ((scratch role, generation), …)) (model:355, 1000–1001). R13 does not say how the marker maps to it: that the instance row and FS UUIDs are checked outside the model and dropped, that the three scratch names are translated, that `absent` becomes `None`, and what `unproved` becomes. If B-1 maps `unproved` (present but mismatched or unreadable) to `None`, S treats a present stale marker as readiness-absent. That is benign for the §B7.2 projection, but it diverges from O's handling, and B-0b and B-1 are built in parallel. | Add one line to R13. `current` maps to the scratch projection in model role names. `absent` maps to `None`. `unproved` is a producer hold and is never passed as `None`. Instance and FS-UUID equality are checked by the reader. A diff confirmation is enough. |
| N3 | Low | R13 r2:80; D1 r2:67 | A durable nonce intent records `descriptor_session` (model:906, 918). If a session integer is ever reused after a process restart or reboot, `_same_object` (model:825–828) accepts a lost descriptor as continuous. D1 also lets the session survive lifecycle reacquisition while pins are held. Between acquisitions O can change the mount under its exclusive lock (0.42 §B3.2 requirement 6). R13 says only "read on the held descriptor and with the applicable §B2.2 checks", without requiring that the path chain still resolve to the pinned object before the continuing session is used. | State in R13 that `descriptor_session` is a positive integer that is never reused for the instance across process lifetimes and boots (for example a durable counter, or 63 or more bits of randomness), and that 0 is never issued. On each reacquisition, re-verify path-to-pin identity under §B2.2 before treating the session as continuous; otherwise issue a new session. A diff confirmation is enough. |
| N4 | Info (successor scope) | `…Producer_Contracts_r2…md:53` | "including any foreign attempt" in `Container.migration_writes` has no integer representation, unlike residue's attempt 0 (R13 r2:93). Attempt 0 would reach `migration_write_without_authorization` (model:1198–1203). | When the successor's post-START producer is specified, reuse the attempt-0 rule. Not needed for B-0c's exit. |
| N5 | Info | `…D1_Operation_Contracts_r2…md:116` (START: "known first-write observation") | A known *present* observation at a PREPARED cut holds through `migration_write_without_authorization`, so only positive absence admits START. The wording predates r2 and is not a regression. | Optionally read "positive first-write absence (Producer §2)". |

No new possible SERIOUS CHALLENGE. I agree with the exit trace's statement to that effect (Exit Trace r2:114). Nothing here changes a ratified rule or chooses a B-0d mechanism. N1's repair restores consistency with ratified §B3.3 and R12.

## 6. Required statements

- **Material findings.** N1 (Medium), N2 and N3 (Low), plus two Info notes (N4, N5). All 18 repair items are applied. I launched no agents. Tools: read-only `sed`, `grep`, `diff` and `sha256sum`, plus four scratch Python scripts run under `python3 -I` in `$TMPDIR`. The scripts parsed D4 tables, compared the live columns, checked link anchors and ranges, and loaded the model module to list its enums for D1 coverage. Loading the module ran no transitions or tests.
- **Realized results and gate evidence.** None produced, run or reviewed, and no gate evidence was prepared. This was a static text review. **Null envelope.** I examined:
  - the nine r2 files in full or by diff against r1;
  - the review record and parts A, B and C (findings and recommendations);
  - candidate 14 §§2–3 (R12–R14, the stage table, §3a, §3b);
  - 0.42 §B3.2, §B3.5, §B4.4/§B4.7, §B6.3, §B7.1–2 and §B9;
  - the model regions cited above, and the test anchors on `object_id` and first write;
  - the `gateb_host.py` marker and readiness code;
  - the owner tool's `bound`, `locked`, `publish_ready` and teardown-cancellation code;
  - the legacy image naming in `upgrade.py`, `upgrade_capture.py` and `upgrade_image.py`.

  I did not examine:
  - every D4 row's text beyond the 60-odd rows named here and the mechanical column checks;
  - D3 rows E03–E33 beyond the diff;
  - the cited `daemon.py`, `worker.py`, `backup*` and `restore_command.py` lines beyond the two spot checks;
  - the full model test suite.

  I did not execute the model, tests, owner tool or host reader. The trajectory claims in §2.4 and item 9 are static readings of the 11i guards.
- **Variants.** No variants were evaluated. One subject package (revision 2) was compared with its predecessor under one governing workplan and one model. N1–N3 suggest one repair each and did not compare alternatives.

**Asserter.** Claude (Anthropic, AI, Opus 5.5), cross-family reviewer. This check accepts nothing on the owner's behalf.
