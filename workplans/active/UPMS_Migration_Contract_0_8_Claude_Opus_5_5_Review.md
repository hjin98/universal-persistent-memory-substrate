# Cross-family review: UPMS migration and serving contract, proposal 0.8

**Candidate:** `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_8.md`, SHA-256 `8b17d505a9a8af7a0d1dacc43c62d5ae71f8786c25313146475d7eecc898d8e3`. I took the hash from the supplied header and did not recompute it. I also did not recompute the hashes of the parents, the owner directions or the code files.

**Reviewer and date:** Claude Opus 5.5, fresh session, 14 December 2026, no tools.

**Scope:** the delta from 0.7 to 0.8 and its answers to F-CL07-01 to -07. The focus is on:
- source digests recorded in the journal;
- qualification on each resume;
- refusal of plans that have unrepresentable committed or partial-rollback states;
- corrected-build in-place recovery.

M1, M2, M4, M5, M6, M8 and M9 are unchanged apart from the cross-references I cite, and I did not re-review them. This review is not ratification, contract acceptance or increment acceptance.

**Lineage and independence.** The review is cross-family only with respect to Codex's 0.8 text. The 0.4 direct-child design and the 0.5 to 0.7 reviews come from Claude-family work, the 0.7 review from this same model. Most of the 0.8 changes answer my own F-CL07 findings, so the main risk is that I confirm my own repair wording. To counter that, I tested each repair by asking whether it returns a damaged instance to correct service. Matching the text I asked for was not the test. Both serious challenges below come from that end-to-end test, and F-CL08-01 is again partly a gap in my own F-CL07-01 repair. Codex recorded both owner-direction files. I took them as the owner's decisions without independent confirmation.

## 1. Verdict

| Subject | Verdict | Basis |
|---|---|---|
| **0.8 as a design-ready contract (hash above)** | **NO-PASS** | F-CL08-01 and F-CL08-02 are open at the design and authority level. |
| Bounded admission rule: digest binding (line 54), qualification on each resume, refusal of unrepresentable plans, source-only guard vetoes (line 105) | **Design-ready as a bounded admission rule** | It refuses before writes, gives typed reasons and fails closed. Implementation and qualification are still owed (§4). The small atomicity point in F-CL08-06 should be fixed in text. |
| Corrected-build in-place recovery (M7.4, line 108) | **Not design-ready** | It can carry defective committed output into service (F-CL08-01). It also places new failure points after §14.7's credential renames, which removes the proven retry (F-CL08-02). |
| F-CL07-01 | **Resolved for build identity and terminal registry.** New gaps found. | The corrected build only, B0 excluded, digests recorded, qualification repeated on resume, and exact corrected registry validated before exchange. The gaps are F-CL08-01, -02, -03 and -05. |
| F-CL07-02 | **Resolved by restriction** | The owner chose refusal, the strict reading of F-CL07-02. Partial rollback is covered explicitly (line 105). The open question is whether increment 16c's own plan is admissible (F-CL08-04). |
| F-CL07-03 | **Resolved in design.** The disclosure is incomplete. | See F-CL08-07. |
| F-CL07-04 | **Resolved** | Runtime root outside the exchange (line 103). One attempt identity and recorded residue (line 106). Residue cleaned before the exchange. `prepared` routed to retirement. "Uninterrupted" scoped to the invocation (line 156). |
| F-CL07-05 | **Mostly resolved** | Counterfactual gaps listed in F-CL08-08. |
| F-CL07-06 | **Resolved,** with one residue | The tenant (`backup_tenant`) binding of the reader is not named (F-CL08-09). |
| F-CL07-07 | **Partially resolved** | The new reasons have names but are not routed into the §18 amendment. The key-inventory equivalence is not addressed (F-CL08-09). |

## 2. Serious challenges

### F-CL08-01 · SERIOUS CHALLENGE · Corrected-build recovery does not limit which state it starts from, so defective committed output can be served

**Earliest owners:**
- D4 contract owner (Codex), for M3 line 54 and M7.4;
- product owner, if forward repair over committed batches is to be allowed.

**Locators:**
- Line 54: "extend any new qualified plan as attributed history"; "qualify the actual source against the recorded plan"; "Require the corrected-build recovery path in M7".
- Line 105: "Compare the actual canonical layout and semantics to the archived applied-version digest set".
- Line 106: "selected restore source and cut".
- Line 108: "loads and replays the selected archive".
- Core §9.6: migrations preserve permissions, controls and deletion restrictions.

**Counterexample:**
1. B1's plan N−1→N is admitted. Every batch boundary is a declared version N.1, N.2, … as the line 105 rule requires.
2. Batch 2 has a data-dependent defect. On some rows it drops a restriction mapping, and it commits as N.2. Batch 3 then fails deterministically because of the bad values. The rollback fails, or the engine keeps committed batches. The source rests at N.2 with B1's digests.
3. **Route A (M3).** Corrected build B2 resumes:
   - Requalification passes, because N.2's layout and digests match the recorded plan. A digest comparison cannot detect content that is wrong but well-formed.
   - B2 extends with its corrected plan N.2→N′ "as attributed history". Line 54 forbids retrying only the *same* plan.
   - The instance serves with restrictions lost.
4. **Route B (M7).** The operator selects the newest valid archive as the restore source. That is the guard archive taken at step 3 of M7, which is N.2 and declared. B2 loads it, runs its corrected migration and validates the corrected registry. The result is the same.

**Consequence.** The owner's "corrected build only" decision is honored in name, yet the served state may contain the defect it was meant to cure. MIG-6's data-dependent fault (line 156) could pass with a fault that only aborts and never one that corrupts. It is also unclear whether "the corrected-build recovery path in M7" includes route A at all.

**Minimum repair:**
1. Name the routes. State whether a corrected build may supersede in place (route A) or must restore (route B).
2. Require B2 to declare, using §5.4's own machinery, a READ, MIGRATE or REJECT rule for each B1 intermediate version under B1's recorded digests. A state written by an implicated batch is REJECT.
3. For a REJECT state, require restore from an archive whose cut and applied-version set equal the recorded starting registry. That archive must come from before the attempt's first write, and must never be the guard archive or any archive taken after `migration_started`.
4. If the owner wants forward repair, record it as an owner decision with its §9.6 preservation qualification.
5. MIG-6 adds a fault that corrupts and commits, run through both routes. The oracle is the restriction and permission content compared with the pre-attempt cut.

### F-CL08-02 · SERIOUS CHALLENGE · The corrected migration and registry validation fail after §14.7 has replaced the live credentials, so the proven retry is lost

**Earliest owners:**
- restore owner (D4 §14.7 ordering);
- D4 contract owner (M7.4 sequence);
- product owner, if §14.7's ordering is changed for this path.

**Locators:**
- D4 0.77 line 903: the pending files replace the current ones "when the load completes and before any prompt of §14.4 step 2".
- D4 0.77 line 905: the live credentials stop authenticating at the renames.
- 0.8 line 108: load, replay, corrected migration, then validation of the exact registry, then exchange; "Use the existing … credential replacement and publication path".
- Line 110: "A pre-exchange failure leaves the old target and pending intent in place".
- Line 106: the live owner authenticates against the original's server key and stored hash.

**Counterexample:**
1. B2 loads archive A in staging. Following §14.7, the owner's and service principals' new secrets are renamed into their provisioned places when the load completes.
2. Replay follows, then the corrected migration, which fails on a data condition or an unmet registry check.
3. The exchange never happens. The original target and its intent stay in place, as line 110 says. But the owner's credential file now holds a secret hashed under the *staging* server key.
4. A retry needs live-owner re-authentication against the original (line 106), and that can no longer succeed. The only remaining route is the distinct-target path of line 112, which ends in the unproven acknowledgment that the owner direction sought to avoid.

Pre-0.8 restores had this window too, but 0.8 adds a new failure point inside it, deterministic in class, and makes the retry depend on the old credential.

**Inference.** `restore_command.py:460` passes `stage_only=True`, and that may defer the renames. `restore.begin` was not supplied. The contract text binds the accepted ordering regardless of the implementation.

**Minimum repair:**
1. On the corrected-build in-place path, keep every §14.7 secret staging-local, as a test restore does, until the exact corrected registry has been validated. Perform the renames as part of publication, immediately before the exchange and under the same custody.
2. Alternatively, define the retry authority after the renames.
3. MIG-6 counterfactual: fail the corrected migration after the load, then show that the original owner credential still authenticates the reader and that a proven retry succeeds.

## 3. Other findings

| ID · severity | Locator | Gap | Minimum repair · owner |
|---|---|---|---|
| **F-CL08-03 · Medium** | Line 108: "loads and replays the selected archive in staging, runs only its separately qualified corrected migration"; line 105 lists the profiles | The replay order is fixed before the migration, so B2 must apply the log against the source version (N−1 or a B1 intermediate) using reducers qualified for that version. The read profiles cover credentials, cut, snapshot, payload, keys and protection configuration, but not replay reducers. The alternative order, migrate then replay, needs log entries replayed across versions. Neither order is qualified. | State the order. Add qualification of the replay reducers for every source version B2 accepts. Add a MIG-6 schedule with log entries after the cut. · D4 contract owner, restore owner |
| **F-CL08-04 · Medium** | Line 105, representability rule; `archive.py:527–528` (manifest lists `applied` only) | Admission needs the registry's applied set to match the canonical shape at every batch commit. In practice the registry marks each version `applied` in the same transaction as its last batch. Whether the current engine does so, and whether **increment 16c's own plan** passes this rule, is not shown. If it does not, the contract refuses the upgrade it exists for. | Bind "registry state update atomic with the version-completing batch" as a postcondition. Owe evidence that the 16c plan is admissible. Disclose to the owner the expected share of multi-batch plans refused. · D4 contract owner, evidence owner |
| **F-CL08-05 · Medium** | Line 54: "A failure proven deterministic" | No one is named to classify failures, and no evidence for the classification is defined. A misclassification as transient leads to repeated restore and retry cycles with the same plan: credentials replaced each time, guard and unresolved-copy entries created each time. This is liveness, not safety. A misclassification as deterministic only blocks. | Name the classifier: operator attestation, a recorded failure signature, or a rule that the same digests failed at the same boundary twice. Treat "unknown" as deterministic for route selection. · D4 contract owner |
| **F-CL08-06 · Low** | Line 54: digests bound "before the first write"; the transition to `migration_started` is a separate sentence | If the digests and the phase are written in two atomic replaces, a crash between them leaves `migration_started` without a recorded plan. Resume and M7.4 then refuse for lack of coverage forever. This is harmless, but it is a custody dead end. | Require the digests, build identity and starting registry to be part of the same atomic `migration_started` record. · D4 contract owner |
| **F-CL08-07 · Low** | Lines 105, 207–209 | The new vetoes `outstanding_send` and `archive_guard_unavailable` imply two things. First, instances without an archive binding cannot upgrade. Second, with line 207, instances with rights blocked under §13.2 may never become eligible. Line 209 lists these checks as "proposed" but does not put the consequences on the owner list. | Add both consequences to the owner decisions. · D4 contract owner, product owner |
| **F-CL08-08 · Low** | MIG-2 and MIG-6, lines 152 and 156 | Missing counterfactuals:<br>• resume of a carried intent that skips requalification;<br>• admission with a source-only guard veto present, where `outstanding_send` and archive-binding refusals before writes are in no case;<br>• credential in the journal or receipt (dropped from F-CL07-05);<br>• F-CL08-01's corruption fault;<br>• F-CL08-02's staging failure after the renames;<br>• a crash between the digest and phase writes. | Bind these before execution. · evidence owner |
| **F-CL08-09 · Low** | Line 34, §18 amendment; line 106 | Two routing gaps:<br>• The `recovery_profile_unavailable`, `archive_guard_unavailable`, `outstanding_send` and `registry_missing` reasons appear in prose but not in the §18 amendment. Their carrying code for the guard vetoes is unstated.<br>• Neither the reader's `backup_tenant` binding nor the guard archive's key-inventory equivalence is addressed. `cleanup_retired` behavior under `archived` (`restore_command.py:646`) is still not supplied, so the custody of the retired journal and log is inferred. | Text edits; inventory check. · D4 contract owner, restore owner |

## 4. Admission rule design-ready versus work still owed

**Design-ready, as a bounded admission rule:**
- Plan digests, build identity and starting registry are recorded before the first write, subject to F-CL08-06.
- Every resume repeats read-only qualification, first against the recorded plan and then against newly reachable states.
- A refusal never modifies the registry and never loses custody.
- A plan with any committed, interrupted or partial-rollback state that is not a complete declared version is refused while still `prepared`.
- Source-only guard vetoes are checked read-only before the first write and before each further write.
- The rule fails closed in every branch I tested.

**Postconditions and evidence still owed:**
1. The qualification corpus: real predecessor instances, a witness for each class of durable state, and an isolated guard round trip for each source format. All of it is bound to digests.
2. Evidence that the 16c plan is admissible (F-CL08-04).
3. Executions of MIG-1 to MIG-7 on the final assembly, including the corrected-build schedule with a data-dependent fault that both aborts and corrupts.
4. Implementation work:
   - replace the `_restore_work` early sweep, `pg_stop` and the pin writes in `archive.build`;
   - build the offline guard producer;
   - define how `restore.begin` handles versions under B2;
   - pin the `pg_dump` helper binding.
5. The evidence owner adopts the 1.79 amendment.
6. The owner confirms the line 207 consequence and the F-CL08-07 disclosures.
7. The §18 amendment covers all the new reasons.

## 5. Method, outcome and limits

- **Material findings:** F-CL08-01 and -02 (Serious); F-CL08-03 to -05 (Medium); F-CL08-06 to -09 (Low).
- **Outcome:** NO-PASS on hash `8b17d505…d8e3` as a design-ready contract. The admission component is design-ready in the bounded sense of §4. No ratification or acceptance is given or implied.
- **Experiments:** none.
- **Tools and agents:** none. I used no file, shell or network access and no sub-agents.
- **Realized results reviewed:** none. The probe observations at line 128 are the author's report.
- **Variants evaluated:**
  - two readings of "the corrected-build recovery path": in-place supersession (route A) and restore (route B);
  - two choices of restore source: an archive from before the attempt, and the guard archive;
  - two credential orderings: the accepted §14.7 ordering, and the deferral suggested by `stage_only` (inference);
  - two replay orders (F-CL08-03).

  No alternative candidate documents were supplied.
- **Limits:**
  - `restore.begin`, `cleanup_retired`, the migration engine's batch and registry semantics, and the log-prefix logic were not supplied. Inferences are marked.
  - Unchanged clauses and the PostgreSQL and Linux claims were not verified.
  - The independence limits are stated at the top.
