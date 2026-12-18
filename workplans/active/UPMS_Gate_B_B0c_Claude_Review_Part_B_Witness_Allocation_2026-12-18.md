<!-- Recorded by Claude from a Claude (Opus 5.5) subagent review report, .dev/wip/i16c/b0c-review-d4.md. -->

# Cross-family review: Gate B B-0c D4 witness table, D5 reachability and exit trace

18 December 2026. Reviewer: Claude (Anthropic, AI, Opus 5.5), a read-only review subagent started by the integrating Claude session. The subject was written by GPT-6.2 Sol (OpenAI), so this review is cross-family. SSDP 7.2.1. Commit `5fb34af`, worktree `.dev/wt16m`.

Subject:
- `workplans/active/UPMS_Gate_B_B0c_D4_Witness_Table_2026-12-18.md` (D4c)
- `workplans/active/UPMS_Gate_B_B0c_D5_Reachability_2026-12-18.md` (D5c)
- `workplans/active/UPMS_Gate_B_B0c_Exit_Trace_2026-12-18.md` (XTc)

Predecessors: the B-0 D4, D5 and exit trace of 2026-12-17. Binding workplan: candidate 14 (C14), with R1–R11 incorporated from candidate 5. Normative model: round 11i (`src/upms/gateb_protocol.py`, `tests/test_gateb_protocol.py`). Contract: 0.28 as amended by 0.42.

## Verdict: PASS with repairs

The three documents are a careful, mostly accurate R14 allocation.
- Every bound hash matches.
- Every B-0 witness and every witness C14 names has a row.
- The stage order is respected. Enrolled witnesses are real only at M or later, M's real positives end at `INVENTORY`, and supplied inputs earn classifier credit only.
- The R14 proof clause follows round 11i's actual consumers.
- D5's two-boot §B7.2 trajectory and E23's `PREPARE` → `settle_prepared` trajectory are lawful under 11i.

Three Major findings must be repaired before the table takes R14 binding force. Each is a case where D4c or D5c credits a witness that the package's own SERIOUS CHALLENGES, or the model, make unreachable.
- **F1.** SC-1's blocked scope omits the prepared-route nonce registration. Round 11i also requires positive first-write absence for that step.
- **F2.** SC-3 holds M activation and L1. Meanwhile D4c and D5c still allocate the enrolled M, E, L1 and L2 cells. The ratified §B7.1–2 appears to settle the marker binding inside B-0c's own R13 freeze.
- **F3.** D5c and W32b credit a genuine same-boot `abandoned-open` at E.b, which SC-9 itself shows is unreachable.

The Minor findings are column errors, unreported differences from C14 §3a, carry-forward gaps against candidate 9 and citation ranges.

## Findings

| ID | Severity | Location | Counterexample | Repair |
|---|---|---|---|---|
| F1 | Major | D4c W14a–c, W16.1–13, W18.1–12, W04e, W17e (lines 71, 135–177, 164), P10 live "L1 PREPARE" (258); D5c M row (41) and L1/L2 row (44); XTc SC-1 (70) | In 11i, once `prepared_settled` exists, `_reconcile` holds `migration_write_observation_unknown` whenever `migration_writes is None` (`src/upms/gateb_protocol.py:1786–1792`). That check comes before the prepared-route nonce loop (`:1837–1841` → `_nonce_step` `:897–942`). `INVENTORY` also needs reconcile PROCEED (`:2080`, `:2097–2101`), which is reached only after every binding is registered. The test helpers show this: `owner_selected()` supplies `migration_writes=()` from the start (`tests/test_gateb_protocol.py:76–81`), and `prepare()` settles through registration. Take the M fixture after E23's actual `PREPARE` and `settle_prepared`, with the real first-write producer's absent credit held by SC-1, so the observation is `None`. Reconcile then holds before `begin_nonce_registration`. No real prepared-route W14, W16 or W18 can run at M, nor the L1 prepared route (C14:227), nor L2's prepared instance. SC-1 and D4c's differences note (line 289) name only B-5a and the M `INVENTORY` positive. D5c's M trajectory goes straight from "each settled projection" to `INVENTORY` and omits the registration steps. | Choose one: (a) extend SC-1's held scope to every effect after `settle_prepared`, namely M's enrolled W14/W16/W18, W04e, W17e, the L1 prepared route, L2's preparation and P10's PREPARE at L1, and mark those cells "held by SC-1"; or (b) resolve SC-1 for the pre-START PREPARED cut within the B-0c producer contract. A possible source is a stopped, pinned target whose control-file and WAL position equal the cut recorded at PREPARE; this is the reviewer's suggestion, not a binding one. In either case, list the nonce registration sequence explicitly in D5c's M trajectory between `settle_prepared` and `INVENTORY`. |
| F2 | Major | XTc SC-3 (72); D4c W10a (96), P04 (252), G02 (269), W19c (180), W04f (72); D5c M row (41); also `UPMS_Gate_B_B0c_R13_Interfaces_2026-12-18.md:52` | C14 R13 assigns the readiness-marker format to B-0c's freeze. 0.42 §B7.1–2 (`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md:243–244`) defines the marker as listing the boot identifier and every current generation, reconciled with the manifest. §B7.2 checks "generations match the manifest". The whole-manifest digest comes from revision 7 and the current host reader (`src/upms/gateb_host.py:624–628`) and from B-0, which are inputs, not ratified authority. SC-3's dead end is real only if the frozen marker binds enrollment-line bytes. In 11i, readiness does not depend on the enrollment line (`:1000–1017`), and with a pending line and an empty ledger the only way back to readiness is a reboot (`_enrollment` holds at `:1324–1330` before the republish branch at `:1768`). As written, SC-3 holds "M activation and all dependent enrolled positives including L1". That holds the only enrolled fixture, so M, E, L1 and L2 are all held. Yet D4c still records "M real" and "L1" for W10a and P04, and "actual M enrollment" for G02, with only an "SC-3" tag. D5c presents the M fixture as reachable. The package is inconsistent either way. | Either freeze the marker in R13 in line with §B7.1–2, so that it binds the boot identifier and the current generation set as reconciled against the manifest's generation records and excludes enrollment-line bytes, and withdraw SC-3; or cite the ratified clause that requires whole-manifest binding and then mark every M, E, L1 and L2 cell in D4c and D5c as held by SC-3. |
| F3 | Major | D5c E.b row (42); D4c W32b fixture "E.b allowed same-boot absent" (209); compare XTc SC-9 (78) and D4c G04 "E.b except SC-9" (274) | In 11i, `abandoned-open` needs a same-boot `slot.opening` with `interrupted_open` (`:960–990`, `process_crash` `:2252–2258`). After enrollment the M/E fixture has a `current` generation for every scratch role. A fresh opening arises only through `_boot` after `host_restart` (reboot, which belongs to L4) or through the close-dependent successor (gated). So E.b cannot reach it. Yet D5c's E.b route says "observe … genuine same-boot abandoned-open accounting", and its credit column names only restart and disposition as held. | In D5c's E.b row, state that SC-9 holds the genuine positive and that E.b earns supplied-state classification only. Requalify W32b's E.b cell the same way. |
| F4 | Minor | D4c W03b, "Live row here" (65) | "L4 generation" is in the current-workplan live column. L4 is a successor row, and it is repeated in the Successor column. A mechanical scan of all 222 rows found no other non-L0/L1/L2 entry in that column. | Remove "L4 generation" from "Live row here". |
| F5 | Minor (difference reported under R14) | D4c "Differences requiring review" (285–291) | D4c extends this workplan's live rows beyond C14 §3a and §3b, and its differences section does not report it. It adds L1 or L2 parts for W02, W03b, W04e/f/g/i/j, W08, W12 (E01–E09, E11–E22, E26–E35), W32b, W40d, W41b, P04, P10, RB02, G02 and G04. §3a gives W02, W03, W04, W08 and W12 no live part here, and §3b's L1 and L2 criteria do not list them. Fixture additions to §3a are also unreported: W30a at B-0d, W44a and W44b at M, W17c at M. Under C14 R14 (C14:156), these extensions govern once reviewed and must be reported. They are reported here. | Add them to the differences section, with a one-line justification of the §3b entry state for each L1/L2 addition, or drop the additions. |
| F6 | Minor | D4c W41b live "L1 early gated refusal only" (223); W12 rows "E.b fresh gate" / "L1 fresh applicable gate" (99–133) | W41b's oracle is the intake format guard, and no authentic attempt-image specimen exists at L1. An early gate refusal at L1 is G02 credit, and R14 says it "cannot qualify a later guard" (C14:149). The W12 cells credit the same fresh-gate refusal under W12, whose oracle is the ledger-only, stale or missing projection guard. The held-remainder text partly bounds this, but the credit cells do not. | Remove L1 from W41b. For W12, label the E.b and L1 cells "G02 gate refusal only; W12 projection guard not exercised". |
| F7 | Minor | D4c W04i fixture "M/E where lawful", live "L1 setup" (75) | The W04i cuts include "open intent and current generation" publication. A kill after the mapper appears and before generation publication is exactly the genuine resumed open that C14 §7 item 8 (C14:317) moves to the successor, "held until the successor's open path exists". C14 §3b L1 forbids genuine resumed history on a live host (C14:227). Before B-0d no close exists for it (0.42:248), so the live L1 host would be stranded in `unpublished_mapping_unverified`. | Exclude the post-mapper cuts from M, E and L1 explicitly, and point them to E2 or a named successor row. |
| F8 | Minor | XTc line 141 claim "carries all other candidate 9 §§2–4 criteria"; D4c Successor column | (a) Candidate 9's B-3 exit (`…Candidate_9.md` §3 B-3 row) requires launcher and sink checks of W21–W24, pipes-only at exec, the lock, lease and live-key prohibitions at birth, descendant containment, and concurrent owner close with supervisor re-entry. D4c's W23a, W24a and W24b successor columns and the C37a–h successor columns omit B-3. (b) Candidate 9's B-4 (retirement) requires "W34 in fixtures", but W34a and W34b have no successor fixture exit (L4, E2 and L5b only). (c) Candidate 9's L6a requires "W46–W47 removal parts", but W46a/b/c successor columns stop at B-5b and L3. (d) Candidate 9's L-act "cutover script … reviewed with M2" is absent from ACT. C14 §7 item 8 still carries all of these, but XTc's blanket claim is inaccurate as written. | Add B-3 to W23a, W24a/b and C37e/f (plus any other child rows); add B-4 (retirement) to W34a/b; add L6 to W46a/b; add the cutover-script review to ACT. |
| F9 | Minor | XTc:141 cites candidate 9 lines 53–270; D4c:54 cites 187–270 | Candidate 9's §2 starts at line 75 and §4 runs from line 274 to line 284. So §4 falls outside both cited ranges, and §1's non-goals (53–74) fall inside one. | Cite candidate 9:75–284. |
| F10 | Minor | D4c (no row) | Several C14 exit items have no D4c row or cell: M's "mixed-protocol refusal", "both actor orders for each shared operation" and "lock lifetime through sync and readback" (C14:191), which D4c has only as C37g at B-0d and M2; B-0b's "R12 inner gate at every tool entry" and B-1's "gate exit", which G02 lists at E.b only; and B-0b's "existing interrupted close with an intact usable mapping" with close-hold precedence (C14:186), where W31b's fixture cell lacks B-0b. The stage text still binds, but R14 makes the reviewed table bind exits, so an absent cell can be read as no obligation. | Add the cells: an M row for revision-7 mixed-protocol and actor-order controls; B-0b, B-1 and B-4 isolated gate controls under G02; B-0b in W31b. |
| F11 | Minor | D4c W09a/W09b fixture "M composed authorized fixture branch" (94–95) | C14 has exactly one enrolled fixture, created at M and reused by E (C14:176–177). An OD-4 restore event holds that enrollment, with no Gate B clear transition (C14:228; B-0 exit trace:89). If W09a runs on it before E, every E.b allowed positive and every fresh-entry control runs under a restore hold that masks the guard under test. A cloned "branch" of an enrolled fixture would instead raise W45a's reused-enrollment issue. | State that W09 at M runs only after E has passed on that fixture, or name a separate owner-authorized enrolled fixture and reconcile that with C14's single-fixture statement. |
| F12 | Minor | D4c change map "preserve baseline discriminators" (47) | Several B-0 discriminators are missing from the split rows: W44's "including plaintext inside LUKS envelope" (B-0 D4:132); W31's "wrong owner" (B-0 D4:107); W45's "without substituting future profile" (B-0 D4:133); W14's "fresh stopped source/lock/capacity … Cross one field at a time" (B-0 D4:63), which W14a–c compress to "preflight". | Restore these phrases in W44b, W31a, W45a–d and W14a–c. |

## Checks performed and results

**1. Coverage and allocation (item 1).**
- Mechanical scan. A Python regex extraction over the B-0 D4, C14 and D4c found the following:
  - every B-0 base ID (W01–W35, W39–W48) has one or more D4c rows;
  - every C14-named ID (W05a/b, W07a, W09a/b, W19a/d, W39a/b, W43, W46a/b, W46c, E23–E26 and the 0.37-review witnesses as C37a–h) is present;
  - D4c has 222 data rows, every one with the eight required columns;
  - the E01–E35 set matches the B-0c D3 entry matrix.
- Row by row against C14 §3a, apart from the findings above:
  - W01, W09a/b, W10a/b, W11, W20, W14/W16/W18, W15a–i, W19a–e, W25, W33a/b, W34b, W40a–d, W41–W43, W44–W47, W48 and C37a–h agree with §3a and §3b.
  - W33b keeps M at supplied-state credit only, with the genuine cut at B-4 (retirement) and M2 and the live cut at L5b, as C14 requires.
  - W40c keeps the later-generation case at supplied state, with no live rerun allocated.
  - W12/E23 stops before READER. E24 READER, IMAGE and START at M are classifier credit only.
  - P05, P06, P08 and P09 follow 11i's consumers:
    - IMAGE is re-invoked at START begin, at the intent append (`_phase_intent_proved` `:1282–1288`), at the START authority projection and at WRITE.
    - REQUEST consumes the removal row and has no REMOVE check (`:2190–2199`).
    - S REREGISTER consumes the exact O scope with no re-invoked check (`:2050–2056`).
    - TERMINAL is re-invoked at `mark_enrollment_terminal` (`:1388–1392`, apply `:521–524`).
    - ENROLL re-invokes FIRST through `CHECKS` (`:1873`, `:1939–1941`).

**2. D5c lawfulness (item 2).**
- **E23.** `begin(PREPARE)` with head None: reconcile reaches PROCEED with no first-write dependency, because the check at `:1786` applies only to an intent, a settled PREPARED head or STARTED. The projections then run J → A → stage fence → `settle_prepared` (`:1358–1375`). `may_serve` is false throughout (`:1862–1868`, PREPARED head). Lawful. Beyond `settle_prepared`, see F1.
- **Two-boot §B7.2.**
  - In boot 1, `host_restart` → `_boot` records `restart` retirements, opens fresh generations and publishes readiness.
  - O `DISPOSE` then needs host and persistent readiness, a settled head, active fences and `retired_by == "restart"` (`:1999–2022`). That is why the first boot must reach readiness.
  - In boot 2, the owner-disposition projection loop runs before the `booting` and readiness checks (`:1683–1705`). It needs an active line, a matching settled head, active fences and a clean sample when the lock is shared. Retry does not duplicate, because the appended row is skipped.
  - Lawful as D5c and C14 §7 item 8 state.
- **M INVENTORY endpoint.** Lawful given `migration_writes == ()` and completed registration (`:2097–2101`). D5c omits registration (F1).
- **E.b abandoned-open.** Unreachable (F3).
- **L3, L5a/L5b and L6.** Consistent with C14 §7 and the model's selected and released guards (`:2126–2176`).
- **§B9 item 7.** Matches the model (`:1786–1792`, `:1830–1834`, `:1855–1858`).

**3. Exit trace (item 3).**
- The repair trace covers C1–C14 and the B-0 disposition's items (the D1 corrections, the withdrawn model-round routings, the conditional same-boot renumbering).
- The C14 §7 trace covers items 1–7 and every row of the item 8 map, including W12/E10, W17e/f, W46/W47, the L4 device outcome, the corrected L5b/L6b proofs, W10b and AUTHORIZE_REREGISTER, resumed histories, real READER/IMAGE/START, the two-boot trajectory and the resumed open.
- The claim that every other candidate 9 §§2–4 criterion is carried is not fully accurate (F8), and the citation range is wrong (F9).
- SC-7 is accurate: `RETIRE_IMAGE` requires SELECTED (`:2150–2153`).
- SC-2, SC-4, SC-5, SC-6 and SC-8 hold scopes that are limited and plausible.
- SC-1's scope is understated (F1).
- SC-3 appears resolvable inside B-0c (F2).
- SC-9 is correct but contradicted by D5c (F3).

**4. Hashes.** All bound SHA-256 values in the three documents' header tables match the files at `5fb34af`.

## Required closing answers

- **Material findings.** F1–F12 above: three Major, nine Minor. I launched no agents. The only tools were read-only `sed`, `grep`, `sha256sum` and one Python regex scan for ID coverage and column placement.
- **Realized results or gate evidence.** None produced or run. This was a static review that prepared no gate evidence.
  - Null envelope, examined: the three subject documents in full; the three B-0 predecessors (D4, D5, exit trace) in full; C14 in full; candidate 9 §§2–4; the B-0 disposition; the B-0 Claude review (findings and spot checks); the C14 Sol review; the B-0c Producer Contracts §§1–6; the B-0c R13 interfaces (marker and lock lines); the B-0c D3 entry IDs; 0.42 §B7; and round 11i `gateb_protocol.py` lines 30–62, 168–196, 317–380, 452–560, 633–1036, 1096–1116, 1282–1460, 1538–1660, 1662–2250 and 2252–2300, with the test helpers at `tests/test_gateb_protocol.py:76–110`, 395–515 and 2280–2310.
  - Not examined: B-0c D1, D2 and D6 beyond what is cited above; candidate 5's R1–R11 text; 0.28 and 0.15 in full; the round 11i evidence and its Claude check; most of the test file; `gateb_host.py` beyond the marker parser; the owner tool; `upgrade*.py` beyond `upgrade.py:430–480`; the D3 0.3 and D4 0.77 texts; any host, installed state or live behavior.
  - I did not run the model or the tests. The F1 and F3 trajectories are static readings of 11i guards, not executed transitions.
- **More than one variant.** No. One subject package against one governing workplan and one model. For F1 and F2 I mentioned possible resolutions (a control-file or WAL source, and a marker binding that excludes enrollment lines) only as illustrations. I did not evaluate either.
