<!-- Recorded by Claude from a Claude (Opus 5.5) subagent review report, .dev/wip/i16c/b0c-review-contracts.md. -->

# Cross-family review of Gate B B-0c contract deliverables (D1, D2, D3, D6, R13, Producer Contracts)

17 December 2026 · Claude (Anthropic, AI, Opus 5.5), cross-family reviewer of text by GPT-6.2 Sol (OpenAI) · SSDP 7.2.1 · read-only review at worktree commit `5fb34af`.

## Verdict

**PASS with repairs** for the six documents.

The mechanical completeness requirement holds. Every `Action`, every `Check` and every entry of `_RECONCILIATION_OPERATIONS` in round 11i has a D1 row with exactly one class (or an explicit split). The boot-close alternatives are gone. Nothing that 0.42 §B3.2 or R12 gates is marked executable. All 108 SHA-256 bindings match the files. The proof-consumer analysis in Producer Contracts §5 matches the model's actual `_checked_proof`/`_recorded_proof` call sites.

The repairs below concern three things:
- interfaces R13 should freeze but leaves open or omits (readiness marker, outer switch, recovery-copy name grammar);
- two SERIOUS CHALLENGE routings that I think ratified authority already resolves, and that as routed make the B-5a and M exits unreachable;
- one D1 classification that contradicts its own action rows on an R12-allowed path;
- an ambiguity in D3 over which existing launch entries the inner gate refuses.

None of these requires a change to a ratified rule. None reopens B-0d.

## Findings

| ID | Severity | Location | Counterexample | Repair |
|---|---|---|---|---|
| F1 | Major | `workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_2026-12-18.md:52` (ready marker row, "blocked at SC-3"); exit trace SC-3 | R13 must freeze the readiness-marker format before dependent coding (candidate 14 §2 R13). It leaves the marker's manifest binding open, and the exit trace then holds B-0b/B-1 integration, M activation and L1. Ratified 0.42 §B7.1–§B7.2 (`UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md:243–244`) already defines the marker: boot identifier plus every current generation, checked against the manifest's generations. It does not require a whole-manifest digest. The digest comes only from revision 7 (`ops-draft/upms-luks.sh:941–958`, `src/upms/gateb_host.py:624–637, 689`) and B-0 D2. The dead end SC-3 describes exists only because revision 8 would keep that digest. | Freeze the revision 8 marker in R13 under §B7.1: boot UUID plus `name generation fs-uuid` rows, matched to the manifest's current rows. If a manifest digest is kept, define it over the generation rows only, or require AUTHORIZE/activation to republish the marker inside the same exclusive acquisition and name the same-boot recovery entry. Then re-dispose SC-3 as resolved by binding existing authority, which the exit trace's own preamble permits, and lift its hold on M and L1. |
| F2 | Major | `workplans/active/UPMS_Gate_B_B0c_Producer_Contracts_2026-12-18.md:37–39`; exit trace SC-1 | Ratified 0.42 §B6.3 "First write (0.42)" (`…Proposal_0_42…md:219–223`) already settles the route. If a write can leave no conclusive evidence, the path holds or uses an independent durable witness, and "the producer is reviewed before any dependent code relies on it". Building that producer is B-5a's stated scope (candidate 14 §3 B-5a: "the first-write observation producer"). Routing SC-1 to D4 and blocking "real absent/present producer credit in B-5a" makes B-5a's own exit impossible. It also blocks the M W12 settled-prepared INVENTORY positive, which needs `migration_writes == ()` (model 1786–1792). The model input (`Container.migration_writes`) needs no new dimension. | Restate SC-1 as a B-5a producer obligation. Give acceptance criteria in Producer Contracts §2: the witness ordering, the loss cases it must survive, and its foreign-write coverage. Route to D4 only a specific fact that 0.42 does not authorize, such as a new trust boundary, and name that fact. |
| F3 | Major | R13 (whole document); `workplans/active/UPMS_Gate_B_B0c_D1_Operation_Contracts_2026-12-18.md:38`; `…D3_Entry_Matrix…md:53` | Under R12 the outer switch lives in the host's installed, root-owned configuration. The owner tool reads it for enrollment (B-0b), and so does the adapter for every enrolled entry (B-1). B-0b and B-1 run in parallel. R13 freezes no location, format, owner or mode for it, no lock under which it is read, and no fail-closed reading when it is absent or unreadable. R13:61 says only that there is no public option. Two parallel implementations can diverge, and E.a/E.b test "the ordinary installed configuration". | Add a switch row to R13: path under R/etc, the exact grammar, root ownership and mode checks, read under the lifecycle acquisition, absent/unreadable/malformed ⇒ closed, and which actors read it. |
| F4 | Major | `…Producer_Contracts…md:43`; R13 (no row) | B-2's ledger-independent discovery must enumerate "every name of the inventory's form" (0.42 §B3.5, `…0_42…md:171–176`). No B-0c document freezes that form: the sealed image, `.partial`, working copy and `scratch:decompress` staging root. Nor does any document say how a found name maps to the model's integer `attempt` in `Container.capture_residue` and `Scratch.capture_staging`. Legacy names use a UUID attempt (`src/upms/upgrade.py:455–459`, `f"upgrade-{attempt}.upmsimg"` with `attempt = new_id()`). A UUID→ordinal mapping that depends on the ledger defeats discovery under a lone ledger rollback, which is exactly the case `custody_residue_without_attempt` exists for. B-2 builds the producer and the successor's B-5b writers must produce the same names. | Freeze in R13 the grammar of each attempt-derived name and its root, and an attempt identifier that survives loss of the ledger. For example, embed the model ordinal plus the enrollment identity, or have the S intent publish the mapping durably outside the ledger. Also state how legacy names are classified. |
| F5 | Major | `…D3_Entry_Matrix…md:57–63, 73–76, 90` (E01, E02, E05–E07, E17, E19, E20, E34) | The B-0d gate refuses any transaction that would "launch an allocation-using child" on an enrolled instance (`…0_42…md:167`). §B3.2's scope sentence (`…0_42…md:145–147`) names "the source postmaster". Candidate 14 M composes "the existing launch entries, refused by the gate", but D3 never says which entries those are. E01 implies ordinary PG start proceeds after `may_serve`. E19 says only "Child lifetime follows D6 wherever allocation use is in scope". R13:68 says "Pre-B-0d allocation-using supervisor launches … are refused" without defining "supervisor". B-4 and E.b ("fresh entries … inner gate alone refuses every gated transaction") therefore have no oracle for daemon start, worker launch, transfer/restore-reader spawn or `--restore-job` on an enrolled instance. | Add a column or note to D3 classifying each launching entry: either an allocation-using child launch under §B3.2, refused pre-B-0d with the first effect named, or an ordinary launch outside §B3.2's children scope, with the citation that supports that reading. If 0.42 cannot settle it, raise a SERIOUS CHALLENGE to D4. |
| F6 | Major | `…D1_Operation_Contracts…md:54` | The observation row "Owners' dispositions and replacement authorization" is classed *Deferred · OD-5 and authorized L6a/L6b*. Yet DISPOSE (123), RESOLVE_UNBOUND (124) and `project_owner_disposition` (183) are Executable. The §B7.2 readiness-absent projection is an R12-allowed path that consumes these observations. Round 11i reads `owner_dispositions` on every reconcile (`_loss_or_restore`, model 1117–1139, and 1683–1703; checked at 1139 and 1696–1699). D2:46 and R13:45 treat them as B-0b/B-1/M/E.b work. | Split the row. Owner dispositions: Executable (B-0b producer, B-1/M back-checks, E.b supplied record, L4 genuine). Replacement authorization: Deferred (L6b, SC-5). |
| F7 | Minor | `…D1_Operation_Contracts…md:168` | `record_restart_retirement` gains a precondition, "No outstanding interrupted-close hold", that the model lacks. `_reconcile` runs `_boot` while `booting` (model 1704–1707). `_boot` plans `record_restart_retirement` whenever `current != mapping` (1020–1027), including for a generation carrying `close_request`. The model tests drive `host_restart` from every principal state. The precedence in 0.42 §B3.2 requirement 5 covers retry and interrupted-open cleanup, not restart accounting. A B-0b or B-4 oracle following D1 would hold where the model continues. | Either drop the precondition, or state it as a conservative producer hold. In that case cite the authority and record it as a deviation from the model for review. Practical impact is nil before B-0d, because no close intent can exist yet. |
| F8 | Minor | `…D3_Entry_Matrix…md:104–113` | The resumed-transaction rows cover a *published* request. They do not cover a ledger `retirement_request` with no published file: automatic reconcile then plans `publish_retirement_request` (model 1612–1615), which is an R12 prefix. Nor do they cover a present completion that leads to `remove_acknowledged_request` or ADOPT (model 1590–1593, 1600–1610). The generic "Automatic adapter reconciliation" row covers these only implicitly. | Add the two rows with their first effect, and an E.b injected control for the ledger-only request if B-0c allocates one. |
| F9 | Minor | `…D3_Entry_Matrix…md:99, 103, 108` | The installed boot entry (`open`) in revision 7 runs a teardown-challenge cancellation inside `locked()` before any boot classification: it unlinks `pub/teardown.tsv` and saves the state (`ops-draft/upms-luks.sh:353–360`). D3's boot-unit first-effect list (readiness withdrawal, accounting, reservation, intent, mount) and the resumed-teardown row do not say whether this cancellation is a gated teardown effect or an allowed one. R12 E.b injects a resumed teardown record and then runs the installed boot unit. | Classify the cancellation explicitly: refused before effect for an enrolled instance, or allowed with its authority. Name it in the boot-unit row. |
| F10 | Minor | `…Producer_Contracts…md:37`; `…D1_Operation_Contracts…md:95` | An unknown first-write observation is said to fence "START, ABANDON, WRITE, RESCIND". In settled PREPARED the model holds `migration_write_observation_unknown` before every begin that needs PROCEED (model 1786–1792, 2080). That includes INVENTORY, READER and IMAGE, and also ordinary admission. RESCIND requires positive absence `migration_writes == ()` (model 1990), but D1's RESCIND row omits that precondition. | Enumerate the held actions exactly as the model does, and add positive write absence to D1 RESCIND. Candidate 14's B-5a text has the same short list; note the difference in the B-0c disposition. |
| F11 | Minor | `…Producer_Contracts…md:68` (RELEASE row) | RELEASE is re-invoked on every reconcile once the head is RELEASED and authority is projected (model 1423–1427). That covers ordinary `may_serve`, and also the next attempt's PREPARE and DEENROLL, both of which require PROCEED (2080). The row names only ordinary `may_serve`. R14 requires each re-invoking consumer to be a witness. | List PREPARE (next attempt) and DEENROLL as RELEASE same-digest consumers, and allocate them. |
| F12 | Minor | `…D3_Entry_Matrix…md:110` | "B-0b and E.b allowed same-boot control" reads as a genuine E.b positive. Exit-trace SC-9 holds that positive because no lawful same-boot predecessor exists before E. | Mark the E.b part as supplied-state classification only, with the hold from SC-9. |
| F13 | Minor | `…D1_Operation_Contracts…md:184` vs `:99` | The START arm of `publish_phase_intent` is classed "B-5b for START". START itself is classed "successor B-0d ratification + B-5b". | Use the START row's prerequisite in both places. |
| F14 | Minor | `…R13_Interfaces…md:37–53, 66` | (a) Revision 7 manifests carry a `bound` tag (`ops-draft/upms-luks.sh:931, 1028–1030`). R13 neither defines nor retires it, so a revision 8 parser would hold on it as an unknown tag. (b) One `gateb_lock` module serves the root owner tool, but R13 does not say how the tool loads it. 0.42 (`…0_42…md:226`) hash-pins the model for the owner side; the lock helper needs the same treatment or a stated exception. | State that `bound` is retired (or define it). Bind the lock helper's installation the same way as the model's. |
| F15 | Minor | `…Producer_Contracts…md:39, 45, 53` | Three links anchor at a later range than the first range they cite (`#L1783` for `181–194, …`; `#L1096`; `#L639`). | Anchor each link at its first cited line. |

## Checks performed

**1. Completeness (mechanical).** I parsed every table row of D1 and matched its first cell against `Action`, `Check` and `_RECONCILIATION_OPERATIONS` from `src/upms/gateb_protocol.py` (round 11i, hash verified):
- all 29 Actions, 21 Checks and 54 reconciliation operations have a row with a class;
- the non-enum interfaces also have rows: `record_restore`, `withdraw_policy_readiness`, `record_policy_incident`, `sample_supervisor_policy_violation` and `retirement_completion`;
- the CLOSE dispatch to `withdraw_retirement_readiness` and the intent dispatch to `publish_phase_intent` (model 2240–2243) are documented at D1:187.

**R12 and 0.42 consistency.** Every R12 prefix maps to a Refused-until-B-0d row:
- `remove_partial_nonce_temporary`, `publish_retirement_request` and `withdraw_retirement_readiness`;
- CLOSE, `close_requested_mapping` and `record_request_completion`;
- REMOVE_PATHS, REQUEST, ADOPT and `remove_acknowledged_request`;
- the successor variants of the reserve, open and publish rows.

The allowed paths are Executable:
- `record_restart_retirement`;
- same-boot `retire_interrupted_open`;
- the restore readiness withdrawal under §B0.5;
- the §B3.3 policy rows;
- `project_owner_disposition` (§B7.2);
- `rename_nonce` (publication).

The only inconsistency found is F6.

**No boot-close alternative remains.** Predecessor D1:160–161 ("or close under boot authority") is replaced by B-0c D1:168–169. No boot-close clause exists in D2, D3, D6, R13 or Producer Contracts.

**2. D3.** Every row from E01 to E35 has a first-effect column, and every owner sub-row and resumed row states its first effect. The test-restore refusal precedes `_test_work`. That is correct: `_test_work` does `root.mkdir`, then the lock, then `_sweep_test_jobs` (`src/upms/restore_command.py:819–830`), and the test branch of `_restore_work` enters it before anything else (833–838). The installed boot-unit row places classification before readiness withdrawal. That is correct against revision 7: `open_all → policy() → withdraw("policy-withdraw")` at `ops-draft/upms-luks.sh:800, 419–421`, and `boot_reconcile` at 775–789. Open gaps: F5, F8, F9 and F12.

**3. R13 and Producer Contracts against model fields.** These match round 11i:
- `enrollment` matches `Enrollment` field order;
- the S request (7 fields) matches `Request`;
- the disposition tuple (attempt, role, generation, taint, request, removal|`mapping-unavailable`, incident, proof) matches the `owner_dispositions` entries at model 1985 and 2022;
- the policy receipt maps to `policy_projected`, with the three-field (owner-first) and four-field (supervisor-first) witness bodies (model 1049–1054, 1071–1075, 1668–1671);
- the replacement scope is `(head.digest, Directory…)` (model 2045–2050);
- the serials match `generation_serial` and `restore_serial`.

**Lock helper.** It stays on revision 7's flock protocol on `lifecycle.lock` (O exclusive, S/H shared). It selects no lock kind, creation primitive or quiescence choice: per-allocation use locks are stated only as caller obligations copied from §B3.2 requirement 3. D6 likewise makes no mechanism choice.

**Proof consumers.** These are verified against every `_has`/`_checked_proof` site:
- IMAGE at START begin, intent append and apply, STARTED authority, and WRITE;
- ABANDON at begin, intent append, selected authority, and RESCIND;
- FIRST at AUTHORIZE, ENROLL and activation;
- TERMINAL at plan and apply of `mark_enrollment_terminal`;
- RETAIN and EXCHANGE in the corrected selection scope, with the same recorded digest;
- REMOVE, READER, WRITE, IMAGE_GONE, ACCOUNT, DISPOSE and POLICY have no later re-invocation.

The only incomplete list is RELEASE (F11). All 18 refusal-oracle reason strings exist in the model. The tri-state observation, copy discovery, write-ahead intent, attestation binding, canonical reproduction including RELEASE, and the four W17 decision boundaries are each specified with a producer and refusal cases. F2, F4 and F10 are the qualifications.

**4. Ratified rules and owner items.** I found no change to:
- 0.28/0.42 ratified rules;
- OD-5, OD-2, §B9 or B-0d;
- the fail-closed proof consequence.

F7 is a producer-side tightening, not a rule change, but it diverges from the model.

**Hash bindings.** All 108 binding rows across the six documents match `sha256sum` at `5fb34af`. Every cited file is bound, and every cited line range is within its file.

**Citations spot-checked (31).** The content matched the claim in each:
- model: 30–145, 198–229, 479–549, 639–769, 960–1095, 1783–1834, 2102–2147;
- round 11 evidence: 119–153;
- 0.42: 136–176, 197–232, 241–251;
- OD-8: 36–54;
- `src/upms/daemon.py`: 2418–2465, 2447–2465, 2559–2567;
- `src/upms/worker.py`: 437–522;
- `src/upms/cli.py`: 608, 634–635;
- `src/upms/restore_command.py`: 581–627, 788–832;
- `src/upms/upgrade.py`: 142, 480;
- `src/upms/process.py`: 7–16;
- `ops-draft/upms-luks.sh`: 270–289, 305–373, 775–815, 1127–1147;
- `src/upms/gateb_host.py`: 624–709, 641–670;
- `UPMS_Migration_Contract_0_37_Gate_B_Sol_Review_2026-12-18.md`: 5–20;
- test anchors: 1792, 1824, 1887, 2011, 2168, 2250, 2286, 3045, 3221, 3399.

The only defect found is the anchors in F15.

**5. Implementability.**
- B-0b: F1, F3, F9 and F14b.
- B-1: F1, F3 and F6.
- B-2: F4.
- B-4: F5 and F8.
- B-5a: F2 and F10.

With F1 and F2 left as routed, the exit trace's own holds make M's E23 activation path and its W12 INVENTORY positive unreachable. Disposition should settle them before B-0b and B-1 code depends on the marker or the first-write producer.

## Required statements

- **Material findings.** F1–F6 (Major) and F7–F15 (Minor), above. I launched no tools or agents beyond read-only shell inspection and one scratch script that parsed tables and checked citations.
- **Realized results and gate evidence.** None produced, run or reviewed. This was a static text review, and I prepared no gate evidence. Null envelope: I examined the six named B-0c documents, their 17 December predecessors (D1 fully; D2, D3 and D6 by change map), candidate 14 §§1–3, 0.42 §§B3, B4.7, B6, B7 and the OD-8 record, round 11i (`src/upms/gateb_protocol.py`), selected test anchors, `src/upms/gateb_host.py` readiness, owner tool revision 7 (`locked`, `policy`, boot, teardown and manifest), and the cited entry code. I did not review the B-0c D4 witness table, D5 reachability or the exit trace beyond SC-1 to SC-9. I did not run the model, the tests or any tool, and I did not check the R14 allocations row by row.
- **Variants.** No variants were evaluated.
