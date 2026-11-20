# UPMS D4 0.50, Evidence 1.52 and Profile 0.59 Review (Astra)

**Reviewer:** OpenAI family; Codex, based on GPT-6. The requested invocation identifies GPT-6 Astra (`gpt-6-astra`); that deployment identifier is not independently attested here.  
**Harness:** Codex read-only shell tools; no subagents or UPMS execution.  
**Date:** 20 November 2026, America/Chicago.  
**Method:** SSDP 7.2.1; no task-specific `protocol_version`. Software-implementation review skill applied.  
**Independence:** Outside the stated Anthropic author family. This review was not blind: it used the repair descriptions and previous OpenAI-family reviews. Common-mode and anchoring limits remain.

## 1. Files and hashes

All **ten supplied hashes match**, including at the final check. Paths below are relative to `workplans/active/`.

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_D4_0_49_Evidence_1_51_Astra_Review.md` | `20e723b01d8ffc45f943c1de7a3a5df0e0b641812c2ebf79af660600215e8259` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50.md` | `2179e646ceb45f5a028a585aeb31d393f3075609e22b67b4a33c893890c00b7c` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_50_Change_History.md` | `2ea29a24d46cd096a6a35d0d59c6bbb0e770791da21fd13f583e7ddffc1014a9` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52.md` | `33a0e2e24884800b7b6ae336379162943a23471da08de97469f3e593e87c7ff5` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_52_Change_History.md` | `b76c76b37ce5219416d23d5c35a219df37638c5435fb85111a7ff81555b70252` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_59.md` | `44554f63abc6e43bb57a207acd7e981e864842f9d04dd08670b78fdd4a37a5ac` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_59_Change_History.md` | `bb8d929ac68c87a267240f85d4aa59d5b6535e273440c2ba8098121c710c4747` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49.md` | `03032d80936b74dff2cf67c13075e4927e1cd49327648ce5388b45b801a8f11b` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51.md` | `0c22ace92530029ca4b51b1fb7c9c2ccc8b69f36327e47e2e9b7b6770aa3a533` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |

I also rehashed all **21 file bindings in the previous review’s tables**. All match, including its five implementation-context files. That establishes unchanged bytes, not a fresh implementation review.

The principal authority bindings are:

| File | Verified SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| `UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |

Additional documentary inputs used:

| File | SHA-256 |
| --- | --- |
| `UPMS_Gate0_Probe_P13_Full_2026-11-20.md` | `7a9188b118df9c9f904b2ee17f6fc0da41876d3ea01895fa55f861e179b6f561` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_Slice_1a_Core_Increment_5_Ninth_Repairs_Astra_Closure_Check.md` | `c5c102509a6674a0155c23bcad33b1485f9fb7213eddb88a447c12afd4a68097` |
| `UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |

Inspected HEAD: `849613241a50b9fe09427720cc399902339d86d1`.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to the product contract is established.**

D4 §14.7 now explicitly confines test-restore keys, secrets and pending files to the scratch directory. It forbids publication into provisioned places, preserves live authentication and specifies cleanup after interruption. This removes SC-D449-01’s normative counterexample under core §12.7.

**SC-R6A-01 remains open**, as D-173 requires, pending a ratified replacement specification and its implementation. The replacement direction remains admissible. The blocking findings below concern the proposed evidence specification; they do not establish a need to change D1, D2 or D3.

## 3. Findings

### F-D450-01 — Medium, blocking: C1 requires the final restore record before its specified creation

**Location:** Evidence §4.13, BK-11, checkpoint definition and C1 oracle, line 377. Governing sequence: D4 §14.4 steps 1–4 and §14.7 “Record.”

**Counterexample:**

1. A conforming archive restore completes its load and credential replacement.
2. BK-11 takes C1 immediately, “before any prompt.”
3. The restore has not yet established latestness, obtained an unproven acknowledgment or replayed the log.
4. D4 §14.4 step 4 therefore has not committed the restore record naming the proof and applied log position.
5. BK-11 nevertheless requires at C1 that this record’s `credentials_replaced` and its `restore` log entry name the replacement time and principals.

The preservation checks belong at C1. The final record and log-entry checks do not. A conforming implementation that creates them in step 4 fails the stated C1 oracle.

**Bounded repair:** Keep principal and permission/configuration/grant comparisons at C1. Check the committed restore record, its log entry and displayed replacement statement after §14.4 step 4, explicitly identifying that checkpoint. Distinguish any implementation-private pending recovery metadata from the final record.

### F-D450-02 — Medium, blocking: BK-11 applies serving checks to a scratch instance forbidden to serve

**Location:** Evidence §4.13, BK-11’s two “In every branch” clauses and branch (g), line 377. Contract: D4 §14.5 “Test restore” and §14.7 “Test restore”; Appendix B C-14.7-9.

**Counterexample:**

1. Branch (g) runs a correct test restore beside the live instance.
2. The scratch instance has no socket, never serves, and is deleted on completion, as §14.5 requires.
3. BK-11’s common trajectory still requires connections with O₂ and every new service secret, followed by searches.
4. Its common oracle requires these new credentials to authenticate.
5. Those checks cannot succeed against the scratch instance. Redirecting them to the live instance also fails: the live instance correctly retains O₁/S₁ and rejects the scratch credentials.

The common requirement that O₁/S₁ be rejected likewise cannot apply to branch (g)’s live instance, whose continued authentication is the branch’s essential invariant.

**Bounded repair:** Scope the common connection, token-consumer and serving-line checks to restores that become serving instances, after their required opening steps. Give branch (g) a separate oracle: live authentication and byte-preservation checks, scratch-state inspection through the harness, absence of a scratch serving endpoint, and successful/interrupted cleanup. Do not introduce a scratch socket to satisfy the test.

This is an evidence-composition defect. D4’s isolation repair itself is sound.

### F-D450-03 — Medium, blocking: “undecided” alone does not guarantee an entry that can be set aside

**Location:** Evidence §4.13, BK-11’s initial permission-revision fixture and C3, line 377; referenced BK-10(d), line 376. Contract: D4 §14.4 step 3.

**Counterexample:**

1. Append permission operation P.
2. Commit its canonical transaction and idempotency row.
3. Hold its log decision for ten minutes, for example at the existing `commit.before_decision` boundary.
4. Take the archive snapshot after that canonical commit.
5. The archive lists P in `undecided[]`, satisfying BK-11’s stated fixture.
6. On restore, §14.4 step 3 finds P’s committed idempotency row and establishes its outcome from that row.
7. P is not an unresolved historical operation. C3’s required `restore resolve --set-aside` has no planted unresolved entry to disposition.

BK-10(d) specifies an operation without a decision; it does not additionally require absence of its canonical row at the cut.

**Bounded repair:** Plant P after its log append but before its canonical commit. Assert that the archive contains P’s operation entry, no decision and no canonical idempotency row. After replay, assert that the specific position appears in `unresolved_entries` before resolving it. Keep this fixture distinct from the committed-row/late-decision case.

### F-D450-04 — Medium, blocking: the held-startup observations still permit the named ordering mutant

**Location:** Evidence §2.3 definition of `restore.hold_startup_rename`, line 49; §4.13 BK-11(d), line 377; Appendix B C-14.7-4, line 1186.

**Concrete mutant schedule:**

```text
startup:
    reach restore.hold_startup_rename
    wait for release
    enable authentication with O₂       # wrong: services remain pending
    finish the service credential renames
    return
```

This placement meets the failpoint’s definition: it holds startup before completion of the renames.

While held, BK-11’s O₂ connection is refused or waits, and no request commits. After release, the mutant enables authentication too early but completes the renames before the harness makes its final observation. Every stated branch-(d) observation can pass while D4 §14.7’s ordering requirement is violated.

The repair observes a forbidden interval only if the hold actually covers it. Merely placing the hold somewhere before rename completion does not establish that.

**Bounded repair:** Add an independent event-order assertion at the actual authentication-success boundary: every pending rename must complete before any connection authenticates. Alternatively, locate the hold inside the unfinished rename operation and demonstrate that the named early-authentication mutant reaches successful authentication while that operation remains held. Require that this exact mutant fails, including when premature authentication begins after the current hold is released.

### F-D450-05 — Low, nonblocking: the profile retains a contradictory P-13 execution-status summary

**Location:** Profile 0.59 §6 introductory paragraph, line 121, versus the revised P-13 oracle, line 135.

**Counterexample:** The introduction lists P-13 as “Not run” and says it needs the archive writer to run against the cloud target. The revised row names the completed 19–20 November run. A reader of the summary receives a different execution history from a reader of the row.

This is distinct from whether that run satisfies Gate 0.

**Bounded repair:** Update the summary to identify the reported library-level run under profile 0.58, retaining its trusted-caller limitation, unresolved authenticated-recovery claim and owner-dependent Gate 0 standing. Do not relabel it as evidence for §14.7 or profile 0.59.

## 4. Repair dispositions

| Prior identifier | Disposition |
| --- | --- |
| **SC-D449-01** | **Closed at the D4 specification level.** Scratch destinations, non-publication, live credential preservation and interrupted cleanup are explicit. Executable evidence remains unqualified, and BK-11(g)’s composition needs F-D450-02 repaired. |
| **F-D449-01** | **Closed for the proposed profile contract.** P-13 permits exactly the principal-field exception needed for replacement and separately requires authentication. Probe implementation and execution remain outstanding. |
| **F-D449-02** | **Original wrong-interface counterexample removed.** T₁ is first accepted by its search and later presented at that consumer, with a fresh-token control; branch (f) adds T₂ across the second restore. Overall BK-11 execution still needs the branch scoping and prerequisites repaired above. No executed token-discrimination result is claimed. |
| **F-D449-03** | **Partially repaired; remains open.** C1/C2/C3 separate load preservation, replay and review. F-D450-01 identifies misplaced record assertions; F-D450-03 shows that the fixture still does not guarantee the required resolution. |
| **F-D449-04** | **Partially repaired; remains open.** A held connection attempt is now required, but F-D450-04 preserves a concrete surviving startup-order mutant. |
| **F-D449-05** | **Closed.** D4 revision, `partial` definition and counts are correct. Independently counted: **747 unique rows**, comprising **688 covered, 30 structural, 22 not-testable, 3 later-slice, 3 owner-blocked and 1 partial**. These remain designed-coverage statuses, not execution results. |
| **SC-R6A-01** | **Open under D-173.** The specification supplies the intended recovery route; this package’s evidence still has blockers, and neither ratification nor implementation closure follows from this review. |

## 5. Profile scope, parent conformance and change maps

### Profile 0.59

The P-13 exception is appropriately narrow:

- Every principal’s `credential_hmac` must differ.
- Every other field of every principal row must match exactly.
- The owner and every service principal must authenticate with replacement secrets.

It does not exclude the whole principal table or authorize changes to identities, attribution or permissions. It is consistent with D-173 and D4 §14.7 within the single-owner built-in directory.

No other probe definition or instance binding changes in the 0.58→0.59 map. The companion revisions and D-173 reference are explicit. D4 0.50 makes its profile dependency conditional on ratification.

The new historical sentence does not retroactively judge the 19–20 November run under 0.59. The run record itself reports a library-level result under 0.58, using trusted-caller inputs, with authenticated recovery unestablished. Those limitations remain. I did not independently validate its raw execution evidence.

### Parent and recovery boundaries

R-26 now expressly excludes a multi-user recovery policy. The inspected core identity and trusted-operator rules remain compatible with D-173’s explicit recovery authorization. No changed retrieval behavior, authorship assessment or D1 historical meaning was found in the edits.

C-15-16 now correctly distinguishes archive-based corruption recovery from recovery with the cut’s KMS state. Its `partial` status remains justified: this package does not supply the missing credential-preserving replica/KMS recovery case. That is an explicit coverage limit, not closure of that path.

### Replay and scope

I applied each change map sequentially in memory, requiring a unique match for every “Was” passage.

| Map | Edits | Result |
| --- | ---: | --- |
| D4 0.49 → 0.50 | 9 | Successor reproduced byte for byte |
| Evidence 1.51 → 1.52 | 15 | Successor reproduced byte for byte |
| Profile 0.58 → 0.59 | 6 | Successor reproduced byte for byte |

No unlisted byte changes were found. The maps accurately identify their textual scope. Exact replay does not establish semantic closure: the BK-11 findings above arise within the listed edits.

## 6. Decision

**NO-PASS for D4 0.50 with evidence 1.52 and profile 0.59.**

The package is **not yet fit for owner ratification as a coherent specification-and-evidence package**.

The decision rests on concrete evidence counterexamples:

- a conforming restore reaches C1 before the required final restore record exists;
- a conforming scratch restore cannot satisfy BK-11’s universal authentication/search checks;
- a permitted undecided fixture can leave no unresolved entry to set aside;
- an early-authentication startup mutant can satisfy both held and post-release observations.

The substantive scratch-isolation and P-13 comparison repairs are retained as successful repairs. A bounded evidence revision can address the blockers without reopening those product decisions.

This is a documentary review decision. It grants no implementation acceptance, Gate 0 passage or deployment qualification.

## 7. Findings, realized results, variants and tension search

**Material findings:** F-D450-01 through F-D450-04. F-D450-05 is editorial. No new D1 scientific or D2 numerical defect was established. Materiality was assessed against faithful recovery, live-instance preservation and whether acceptance evidence distinguishes required behavior from forbidden behavior.

**Realized results:** I produced hash checks, exact change-map replay results, an inventory count and source-search observations. I prepared this review evidence. I ran no UPMS process, restore, probe, fault injection or mutant.

I read the P-13 report’s realized-result claims to assess their applicability and standing. I did not inspect its raw result JSON, reproduce its measurements or audit its complete execution lineage. Runtime authentication, crash durability, live cutover, filesystem behavior and replica/KMS recovery remain unexamined empirically here. The counterexamples in this review are static trajectories.

**Variants:** Yes, at documentary level: three predecessor/successor pairs, plus alternative startup schedules and undecided-operation states. I created and ran **zero executable product variants**, used no held-out dataset and selected no empirical survivor. The author’s complete development and trial history was not reconstructed; the P-13 report’s one envelope run does not establish the count of earlier development trials.

**Fresh tension search beyond previous reviews:** I searched local active/archive review, decision, ratification and closure records, semantic history and `workplans/README.md` using the current D1/D2 owner names, recorded predecessors including D1 1.20 and D2 1.3/1.7, F-31, F-39 and relevant finding identifiers. Discovery covered **401 files**, with **244 matching files**; this was not a full review of every match. I freshly read the relevant canonical clauses and selected status entries.

| Binding or tension | Recorded entries and asserters retained |
| --- | --- |
| **D1 1.22 §0.1, F-D122-01** | Astra’s review records nonblocking predecessor-label debt. The owner ratification, recorded by Claude, carries it to the next D1 revision. |
| **D2 1.11 §2, F625-01** | The Astra ledger records the omitted model-token unit. Owner D-135, recorded by Claude, retains editorial debt with the explicit definition governing. |
| **D1 propagation and terminal warrants: TE-R11, TE-R17, V4-12** | The Astra ledger records open scope. Owner D-148, recorded by Claude, explicitly defers those capabilities and requires D1 reopening before reliance. Deferral is not technical closure. |
| **SSDS exchange: V4-15** | The Astra ledger records the absent mapping. Owner D-149 defers it to the integrating slice. No exchange capability is relied on here. |
| **R-19, R-20 and F621-01** | The original Astra ledger retains gaps. The item-level record gives bounded R-19 closure with D-39 preserved and retains R-20 residuals. The later increment-5 closure account reports subsequent documentary dispositions and the F621-01 repair/ratification. I did not independently reconstruct that entire chain. |
| **D2/D3 context allocation: SC-P6-01** | The ledger and 6.25 ratification record the owner-decided mode split while retaining operational qualification obligations. This review supplies no such qualification. |
| **D1 1.22 F-31, restore history** | The canonical rule requires disclosure of missing history and forbids invented historical knowledge. The present findings concern D4/evidence concretization; no defect in F-31 was established. |
| **D4 recovery: SC-R6A-01** | The prior review and D-173 retain it as open. D-173 decides the replacement route without declaring closure. |

These are attributed recorded statuses, not new closure declarations. Asserter identities follow record contents, not writing-account identity. No additional unraised D1/D2 tension changing this bounded verdict was established in the inspected material.

Native GitHub issue discovery failed with `error connecting to api.github.com`; no suitable connected issue-search tool was available. External issues, original owner conversations and complete historical evidence chains remain unsearched.

Memory supplied review-discipline guidance only. Current authority and package identities were checked against repository files. I created, edited, renamed and deleted no file. This response is the review record for the invoking process to save.

