# Cross-family review: UPMS migration and serving contract, proposal 0.7

**Candidate:** `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_7.md`, SHA-256 `12d821b20ad82d440c03c6404dfa25b76f82db42821bde97dcf0a24854aae8dd`. I took the hash from the supplied header and did not recompute it.

**Reviewer and date:** Claude Opus 5.5, fresh session, 14 December 2026.

**Scope:** whether 0.7 resolves F-CL06-01 and F-CL06-02, and what follows from those repairs. M1, M2, M4, M5, M6 and M9 are unchanged, and I did not re-review them.

**Lineage disclosure.** This review is cross-family only with respect to Codex's 0.7 text. The inherited 0.4 direct-child design and the 0.5 and 0.6 reviews whose findings 0.7 answers are Claude-family work, from the same model as this reviewer. This session has no memory of that work beyond the supplied excerpts. That shared lineage carries two risks:
- correlated blind spots in the inherited M1 and M5 mechanisms;
- anchoring on the framing of F-CL06-02.

To counter the second risk, I tested whether the repair restores service end to end, not whether it matches the repair text I proposed. F-CL07-01 is partly a gap in my own option (a) in the 0.6 review: that option specified the reader but never asked what build the restored instance runs.

## 1. Verdict

| Subject | Verdict | Basis |
|---|---|---|
| F-CL06-01 (stranded `prepared`) | **Resolved in design** | Any verified `prepared` failure now retires (M3 line 54). Preflight is enforced read-only (line 51). `--abandon-prepared` covers unverified stops. Phase stickiness holds (§4). MIG-2 needs the small additions in F-CL07-05. |
| F-CL06-02 (Schedule B) | **Partially resolved** | The shape is right: an isolated private child, no `_guard_stopped`, no backup-config or pin writes, journal custody through the exchange. Three gaps remain. The terminal state does not return the instance to service with the same build (F-CL07-01). Intermediate states have no readable archive form (F-CL07-02). Ordinary guard vetoes are not checked at admission (F-CL07-03). |
| Design readiness of the M7 reader | **NO-PASS** | F-CL07-01 to -03 are open at an authority level, not just in implementation. |
| Changes that can proceed | M3's `prepared` retirement, read-only preflight and `--abandon-prepared` | These do not depend on the M7 gaps. |
| Evidence amendment | MIG-2 nearly sufficient; **MIG-6 insufficient** | See F-CL07-05. |
| Owner-decision list (line 195) | **Incomplete** | It omits the build used for recovery, upgrade ineligibility for instances without an archive binding, and the effect of blocking send rights on eligibility. |

## 2. Serious challenges

### F-CL07-01 · SERIOUS CHALLENGE · The recovered instance's build and schema are unspecified, and with the same build a deterministic defect comes back

**Earliest owners:**
- D4 contract owner (Codex), for the M7 and M8 text;
- restore owner, for how the loader treats an older-version source;
- product owner, if returning to the pre-contract build is to be allowed.

**Locators:**
- M7.1 (line 102): profiles are bound to the digests of the plan selected at migration admission.
- M3 (line 51): qualification happens only "before durably enabling writes".
- M7 row 93: a stopped cluster with settled absence and a known-pending registry is refused as `migration_pending`, and the only exit is an upgrade.
- M7 line 109 and M8 line 115: older binaries are excluded, and only "the intended build" may be selected.
- §5.4 (line 213).
- MIG-6 (line 153).

**Counterexample:**
1. Build B1, which implements the contract, migrates an archives-only instance from schema N−1 to N. Batch 3 fails on a data condition that existed before the newest archive A was taken. §5.4 rolls the registry back to N−1, and the intent stays `migration_started`.
2. The owner runs an in-place restore with B1 from archive A, whose schema is N−1. The reader re-authenticates the owner, writes the guard archive and copies the log, all as M7 specifies.
3. The staged replacement still has to reach a schema that B1 can serve. There are two possibilities:
   - **(a)** The load or post-load path applies the N−1→N migration in staging. It hits the same failure, and the restore refuses before the exchange. Nothing is harmed, and nothing is recovered.
   - **(b)** The replacement opens at N−1 with no journal. After the exchange, `upmsd` refuses `migration_pending` (row 93). `upms upgrade` then runs the same migration, which fails and writes a new `migration_started` intent.
   - Which branch holds depends on the loader, which is not in the excerpts, so this step is an inference. Either way, B1 does not bring the instance back to service.
4. If the defect is a migration that silently corrupts data, branch (a) applies the same defective transformation again.
5. Only two exits restore service:
   - **Pre-contract build B0 on the replacement after the exchange.** That replacement has no journal, so the reason B0 was excluded no longer applies to it. M8 forbids this anyway.
   - **A corrected build B2.** Nothing requires B2 to carry read profiles for the states reachable under B1's digests, and nothing says which build's reader performs the restore.
6. **Resume gap.** A rerun that carries a `migration_started` intent forward skips the M3/M7.1 qualification entirely. A different build can therefore resume, or extend, a plan whose reachable states its reader was never qualified for.

**Consequence.** The owner's direction is to "preserve proven in-place recovery". As written, that recovery returns the instance to service only through a corrected build, and the corrected build is not bound by the text. MIG-6 could pass with a failpoint that fires only on the upgrade path, which would give green evidence for a recovery that does not exist when the defect depends on data.

**Minimum repair:**
1. State the terminal state: which build runs the reader and the restore, the schema at which the replacement opens, and how it reaches service.
2. Record the plan digests, in the journal or the registry.
3. Require any build that resumes or recovers a `migration_started` attempt to hold qualified profiles for every state reachable under those recorded digests. Return a typed refusal otherwise.
4. Re-run the read-only qualification on every carried-forward rerun before its next write.
5. If returning to B0 after the exchange is intended, record it as a product-owner amendment to M8.
6. Have MIG-6 use a defect that depends on data, and add a corrected-build schedule.

### F-CL07-02 · SERIOUS CHALLENGE · Intermediate migration states have no archive form the restore side may read under §5.4

**Earliest owners:** archive-format and compatibility owner (§5.4, core §9.6), then the D4 contract owner.

**Locators:**
- M7.1: "every reachable committed batch state and rollback state has a qualified reader for the same instance and archive format"; the guard archive "independently loads and restores … for each distinct source format".
- M7.3: "reuse the ordinary logical archive format".
- `archive.py:527–528`: the manifest's schema list contains only `state = 'applied'` records.
- `archive.py:536–545`: the excerpt shows dumps of `canonical` and `upms_meta.tenant` only. No migration-progress record is shown in the dump.
- §5.4: "never read with defaults".

**Counterexample.**
1. A plan has four batches. Batch 2 commits.
2. Then either the rollback of batch 2 fails deterministically, or the engine keeps committed batches for resume and batch 3 fails every time.
3. The registry now shows N−1 applied and N in progress, while the canonical tables have the shapes from batches 1 and 2.
4. The ordinary producer writes an archive that declares N−1 but whose dump is not N−1.
5. A loader that follows §5.4 must then either:
   - reject the archive, because the state is not a declared version; or
   - read it as N−1 with the wrong shape, which is the defaulting that §5.4 forbids.
6. Producing an archive at a declared version would mean projecting the intermediate state to N−1 or N. That projection is itself a migration and needs the §9.6 preservation guarantees: IDs, permissions, restrictions, tombstones and history. 0.7 describes no such projection.

**Consequence.** The text supports two readings:
- **Strict reading.** M7.1 can never be satisfied for a multi-batch migration whose batch boundaries are not declared versions, so all such migrations are refused while still `prepared`. Scope collapses, but nothing becomes unsafe.
- **Loose reading.** Admission passes, and the guard fails after the failure. The result is Schedule B for this class of state.

MIG-6's decisive schedule, a full rollback, ends at a declared version and never exercises this.

**Minimum repair.** The owner chooses one:
1. Make every committed-batch and rollback boundary a declared state, with READ, MIGRATE or REJECT rules, and carry it and the in-progress record in the manifest and the loader.
2. Specify a projection that meets §9.6 and has its own qualification.
3. Restrict the in-place guarantee to declared versions and disclose that the remaining states go to distinct-target restore.

Whichever is chosen, "rollback state" should explicitly cover partial-rollback states.

## 3. Other findings

| ID · severity | Locator | Gap | Minimum repair · owner |
|---|---|---|---|
| **F-CL07-03 · Medium** | M7.1 last two sentences; M7.3 ("disallow unfinished release rights…"); `restore_command.py:197–199, 201–202, 207–209`; M5 line 75; lines 193 and 195 | M7.1 says it "admits existing instances only where this guard is available", but admission checks only the backup binding and readable ingredients. **Counterexample:** an exit 4 leaves an `uncertain` right. The operator follows M8 and upgrades, and admission passes. The migration writes and fails. The guard then refuses `outstanding_send`, so the only route left is the unproven distinct-target restore. Before the contract the same right probably blocked the guard too, but the old build could still serve. The upgrade turns a blocked but servable instance into a blocked and unservable one. Other vetoes of the same kind: a recovery key missing at failure time, an archive target in history inside the allocation, and (inference) log entries whose decision the offline producer's decision-closed prefix check cannot close without a writer. | Evaluate every guard veto that does not depend on the restore source, read-only while `prepared`, and name a typed reason for each. Add to the owner list: (1) instances without an archive binding cannot upgrade under this contract; (2) by the line 193 consequence, instances with §13.2-blocking rights may never become eligible. · D4 contract owner; product owner |
| **F-CL07-04 · Medium** | M7 line 100 (lease and journal placement); M7.2 ("Record the reader's … directory under the same pending `migration_started` intent"); M7.4; M3 line 52; `restore_command.py:633, 646` | (a) The placement of the runtime root, which holds the private attempt directories, is not tied to the exchange. If it sits outside and reader cleanup fails, M7.4 still allows the exchange. The residue survives while its intent moves to retired custody, and is probably deleted under `archived` (`cleanup_retired` not supplied). M3 forbids sweeping by prefix, so the residue is permanent. (b) It is unclear whether the reader's record keeps the original attempt identifier, to which consent is bound, or replaces it. If it replaces it, the earlier upgrade residue becomes unreferenced. (c) M7 assumes `migration_started`, and restore over a `prepared` intent is undefined. (d) MIG-6 says "uninterrupted lease custody", but the lease is released between the failed upgrade and the recovery. | Bind the root's placement. Require a verified stop and synced removal of all recorded residue before the exchange. Define how the record is rewritten. Refuse restore over a `prepared` intent and point to retirement or abandonment. Scope "uninterrupted" to the recovery invocation. · D4 contract owner |
| **F-CL07-05 · Medium** | MIG-6 and MIG-2 (lines 149, 153) | **MIG-6:** one schedule (full rollback) stands in for an every-state claim. It has no oracle that the source stays unchanged, no corrected-build or data-dependent defect, no state where a guard veto is present, and no reader crash or rerun. Missing counterfactuals: invoke `_guard_stopped`, `guard_archive`, `set_config` or pin writes on the source; start ordinary service on the old cluster; admit with an uncovered intermediate state; recover with a build lacking the recorded profiles; reuse consent across source, target or attempt; place a credential in the journal or receipt; leave reader residue across the exchange; resume a carried intent without coverage. **MIG-2:** add retirement after failed cleanup; both sync outcomes for `coordination=retirement_uncertain`; abandonment while an orphan holds the lease; a reader record that alters the phase. | Bind these before execution. · evidence owner |
| **F-CL07-06 · Low** | `restore_command.py:837–838`; `restore_command.py:748–749`; `archive.py:455–457, 526, 538, 544`; `restore.py:886, 893` | The M7 gate must **replace** several existing paths, not wrap them:<br>• `_restore_work` sweeps staging under the cutover lock before the runtime lock is held and before the journal is checked, which contradicts M7 line 100.<br>• For a journaled target, `pg_stop(cfg)` follows the PID-file path, which contradicts line 83 and M1.<br>• `archive.build` writes pin rows, so the offline producer has to be a separate path. That is consistent with the M7.3 substitution of the offline lease.<br>• `pg_dump` sessions cannot run M1's first-statement identity check. State the equivalent: the owned private socket, the `--snapshot` import, and suppressed startup preloads.<br>• The reader must keep the tenant binding (`backup_tenant`) and the server-key binding of F-R6A6A-01 without the service gate. | Text binding; delegated realization. · D4 contract owner, restore owner |
| **F-CL07-07 · Low** | M2 table; proposed §18 amendment; M7.1; §15 and R11 item 1 | M7.1's refusals have no named reasons: missing coverage, unknown schema, no archive binding, guard veto. Neither does missing coverage found at restore time, when the intent is already `migration_started`. The guard archive is outside the source inventory, so check that its key-inventory registration matches the ordinary guard's. This is an inference, because the ordinary carry-over through `result["local_archive"]` was not supplied. | Text edits plus a check of the inventory equivalence. · D4 contract owner |

## 4. Specific checks requested

- **Retirement after a non-registry refusal.** The F-CL06-01 counterexample (an enabled subscription) now ends in a verified stop, retirement, and normal service. The M7.1 refusals for qualification and archive binding also retire. An unverified launch stays `prepared` and can leave through `--abandon-prepared` once the lease is free.
- **Phase stickiness.** I found no counterexample:
  - Writes wait for the synced transition to `migration_started`.
  - A visible `prepared` therefore means nothing was written, including after a rename that was lost before its directory sync.
  - A temporary file carrying `migration_started` is discarded without launching anything.
- **Unverified child.** A surviving descendant holds the lease's open file description, so recovery sees `instance_busy` and never acts on a cluster that is merely "stopped". No path signals a process from old PID data, provided F-CL07-06's `pg_stop` is replaced.
- **Races around settled publication and the fallback.**
  - Every transition happens under the runtime lock.
  - The exchange moves the journal atomically.
  - Distinct-target restore never touches the original.
  - The restore entry must apply M3's re-sync of absence before taking the path without a journal. If it does not, a resurrected intent after a crash is reconciled by an upgrade rerun on a registry that has already been verified, which is harmless.
  - I found no material race.
- **Authority versus delegation versus evidence.**
  - *Genuine open authority:* F-CL07-01 (recovery build and terminal state, and whether B0 may return), F-CL07-02 (archive format and compatibility of intermediate states), and the F-CL07-03 scope disclosures.
  - *Delegated:* profile queries, the reader-residue layout, `pg_dump` binding, autovacuum and options, reason plumbing.
  - *Missing evidence:* all of MIG-1 to MIG-7 and the qualification corpus of real predecessor instances.
- **Earlier findings F-CL06-03 to -08.**
  - 03: resolved, except for the root placement (F-CL07-04).
  - 04: resolved.
  - 05: resolved for MIG-2 but not for MIG-6.
  - 06: surfaced, without its effect on upgrade eligibility (F-CL07-03).
  - 07: resolved.
  - 08: resolved, with the new reason gaps in F-CL07-07.
  - F-CL06-09 was not in the supplied excerpt and was not assessed.

## 5. Method, outcome and limits

- **Outcome.** NO-PASS on 0.7 as a design-ready contract for the M7 isolated-reader recovery. The F-CL06-01 repair is adequate. No acceptance or ratification is given or implied.
- **Tools and agents.** None. I used no file, shell or network access and no sub-agents.
- **Realized results reviewed.** None. The probe observations at 0.7 line 125 are the author's report, and I did not inspect them as artifacts.
- **Variants evaluated.** No alternative candidates were supplied. I evaluated two readings of M7.1 (strict and loose; see F-CL07-02) and two loader behaviors (staged migration versus opening at N−1; see F-CL07-01). Both branches support the findings.
- **Limits.**
  - The code excerpts are partial. I did not see `restore.begin`'s version handling, `cleanup_retired`, `_retired`, the migration engine's resume or rollback policy, the log-prefix logic, or `owner_entry`'s write behavior. Inferences are marked.
  - Unchanged clauses, the PostgreSQL and Linux semantics claims, and the parent-document hashes were not verified.
  - Partial runtime work on child custody was out of scope.
