# UPMS Slice 1a-core Increment 15a Review (Astra)

## 1. Reviewer, scope and decision

**Reviewer:** Codex, OpenAI GPT-6 family, performing the requested Astra review role. The precise serving-model variant is not independently exposed in this session.  
**Harness:** Codex, read-only filesystem inspection.  
**Date:** 24 November 2026 UTC; 23 November 2026 America/Chicago.  
**Governing protocol:** SSDP 7.2.1, explicitly assigned by workplan candidate 4.

**Decision: NO-PASS for increment 15a within its stated scope.** F-15A-A01 provides a concrete implementation counterexample independently of the disposition of Sol’s challenge.

This is a **same-family review of Sol’s implementation**, not the required outside-author-family review. Claude’s independent review remains necessary. No subagents were used.

The review examined candidate `a1253ea6632df902d535ab96b7b02dc037feee34` against its immediate parent, `fb806a63f81a9a414e83e23b131a1565d04b8199`. No files were created, changed, renamed or deleted. No tests, mutants or application programs were run.

## 2. Input identities

All **31 supplied SHA-256 values matched**. The candidate’s tracked working files also had no differences from `a1253ea` at the concluding inspection.

Paths below are relative to the repository root.

| File | Verified SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `.dev/runs/s15a/brief.md` | `5f3476b581bd014492f10915f2830c1a8933634c80831d70dd06071aff1f99cb` |
| `.dev/runs/s15a/report.md` | `9c7f7dd4c2348fcaf7fe8e0b714b6ad3a59dab54924e1bdd047c5aa65034b87d` |
| `.dev/wt15/src/upms/README.md` | `45c53849df3be584ae9ee75db3750b64226bb7131ddf5448315cb83f725bfb4b` |
| `.dev/wt15/src/upms/archive_ops.py` | `c11ad5ed4c002a8203d1f39d4c522a16c3eb7757c1ee3458820706eeb71e225b` |
| `.dev/wt15/src/upms/backup.py` | `e2f198a816a1c71664f21cad2d94f3e69033480b07df559f07c77112900189c9` |
| `.dev/wt15/src/upms/backup_worker.py` | `a559e05210fe9901cc12f221039350373d4c46b8a3b039f5f2b942ebdb900aa8` |
| `.dev/wt15/src/upms/cli.py` | `e0f29452c5fab6da4f6c08fbc0e07e6cc123dcc655716940db2d8366968fd764` |
| `.dev/wt15/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` |
| `.dev/wt15/src/upms/crypto.py` | `b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c` |
| `.dev/wt15/src/upms/daemon.py` | `b9f4e37626ccc3a83bfb6d979fed8badd8eedb616ad1598c6ac4ecff2c4657ce` |
| `.dev/wt15/src/upms/delivery.py` | `b433d0e5cfc8f23c266db8d31db0a9208162858bc05b9d7362ff81ecd1b1ffb3` |
| `.dev/wt15/src/upms/disable_marker.py` | `0283d5ff20ce66b2650c159fadb80228c55d8d88a17192523f52fcb686939071` |
| `.dev/wt15/src/upms/logged.py` | `31f53945ec485485ca98789942b5b3acae469e85970793e70ed2269a52a5da7c` |
| `.dev/wt15/src/upms/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` |
| `.dev/wt15/src/upms/release.py` | `7203133885c4d8ed94a7accb9b2b1bb78fd03ed42603cba9a88cdf9e915835f6` |
| `.dev/wt15/src/upms/replica.py` | `78592e477c3ee835b1b320866190715cedd015530bfc322a6be9fb98da3cbe87` |
| `.dev/wt15/src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` |
| `.dev/wt15/tests/README.md` | `6ab4a7e3d29dddbcb64b1f69eeed8b9ca1b605e1503023d453f1ed2545684870` |
| `.dev/wt15/tests/base.py` | `137ebbb9cc379dd49f236f07e2ce904244f79a346ed61b2519e3120bc1ab44a6` |
| `.dev/wt15/tests/pgcluster.py` | `8239d99157f922a3d8334942420cbcadaab7525d5c96585107d683a195a87e61` |
| `.dev/wt15/tests/review_mutants.py` | `ab52aef4154ae9a7546fd3611cd6ec2018f5a5a2a0f50dc77faac328222975c5` |
| `.dev/wt15/tests/test_replica.py` | `7a1c1cc9dd7c1084fa8772af0b736627bb0716a643ade1c6c0250736c1985e68` |
| `.dev/wt15/src/upms/keys.py` | `5d9580e0db316f2721ff56051f96c4b5ec8959fa52f68b07fa7f12bfb7dc61ae` |
| `.dev/wt15/src/upms/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` |
| `.dev/wt15/src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` |

Additional authority identities checked:

| File under `workplans/active/` | SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |

These records establish the accepted texts and D-183/D-184’s fixture scope. They do not accept this implementation.

## 3. SERIOUS CHALLENGE: SC-I15A-01

**Disposition: sustained as a D4 fault-envelope ambiguity, with a bounded operational-limit interpretation available for owner adjudication.**

**Owners:** D4 0.51 §§14.2 and 14.5; core 6.29 §§12.4 and 12.7 supply the preservation and outage requirements.

Sol’s counterexample distinguishes two histories:

- Local storage ends at authenticated position `p`; the unavailable remote also ends at `p`.
- Local storage has the same surviving prefix, but the remote holds authenticated `p+1`, whose local bytes were subsequently lost or corrupted.

Without the remote or another trustworthy witness, the writer cannot distinguish them. Appending a different `p+1` forks the second history; extending it requires its unavailable digest and bytes.

**Important qualification:** ordinary process failure alone does not establish this trajectory. The prescribed writer fsyncs locally before sending remotely. The problematic trajectory additionally requires local-log loss/corruption, or another failure that invalidates reliance on the local durable prefix. It is therefore not proof that ordinary outage disable is unrealizable.

The accepted wording does not clearly delimit §14.5’s outage-disable promise against that combined fault. The bounded resolution is to distinguish:

- an outage with an authoritative, intact local writer log; and
- an outage with uncertain local-log completeness, which remains closed pending recovery or an explicitly authorized recovery procedure.

That distinction must be settled by the specification owner. This review does not silently amend accepted authority or authorize position reuse. F-15A-A02 also shows that the implementation’s present guard does not enforce the claimed fail-closed boundary.

## 4. Findings

All counterexamples below are **static execution traces**, not reproduced runtime results.

### F-15A-A01 — High, blocking: an uncertain mode-switch commit leaves replication permanently in the previous runtime state

**Locations:** `.dev/wt15/src/upms/logged.py:259–295`, especially the precondition check at 272 and runtime update after 278; `logged.py:297–320`, `344–368`, `399–411`; `replica.py:93–98`; `daemon.py:1446–1447`.

**Contract:** D4 §§6.2, 14.2, 14.3 and 14.5.

**Counterexample:**

1. The replica binding exists, but replication is disabled.
2. The owner submits enable request E. Its operation entry is durable locally.
3. `_resolve(..., local_switch=True)` commits the new `backup_config` revision and E’s idempotency/result rows.
4. The database connection fails after that commit becomes durable but before the COMMIT reply reaches the daemon.
5. `_resolve` raises before `_switch_replica` updates `replica.active`, binds the secondary KMS, or configures the log copy. The daemon closes that client connection but remains alive.
6. The resolver finds E. `_switch_replica` now rejects its old revision precondition: the committed configuration has already advanced.
7. `_resolve` finds E’s committed row. Because `replica.active` is still false, `replica.confirm()` does nothing. E’s decision is appended locally, with `log.offsite` still unset.
8. Retrying E returns success. Subsequent canonical commits continue through the inactive replica branch with local durability. No resolver path repairs the discrepancy.

Thus configured enablement can be acknowledged while the standby, log copy and KMS binding remain unenforced. This is within 15a’s core scope; it does not depend on the deferred payload mirror.

The reverse transition also fails: a committed disable whose reply is lost can leave `active=True`, so same-identity retry and pending work continue waiting on the unavailable replica despite the durable disable.

**Bounded repair:** reconcile runtime replication obligations from the authoritative committed configuration after uncertain switch outcomes and before returning stored switch results. Distinguish “already committed” from “precondition no longer holds”; do not replay an older switch over a newer configuration. Add fault injection after the durable configuration commit but before its reply/runtime update, for both enable and disable, with the daemon kept alive. Verify same-ID retry, background resolution and subsequent commits.

The existing switch failpoints do not cover this interval: `replica.mid_disable` precedes the canonical switch, while `replica.mid_resync` follows `active=True`.

### F-15A-A02 — High: a valid shortened prefix passes the startup guard and can fork an existing remote position

**Locations:** `.dev/wt15/src/upms/daemon.py:161–175`; `logged.py:230–246`, `259–295`; `recovery_log.py:440–455`.

**Contract:** D4 §14.2’s authenticated-presence and position-preservation rules. Applicability to the combined fault requires SC-I15A-01’s disposition.

**Counterexample:**

1. Both copies hold authenticated positions through `p`.
2. Operation O at `p+1` reaches the remote, but its canonical transaction has not run.
3. Local tail loss removes O exactly at the preceding frame boundary. The nonempty local log still contains valid frames `1…p`. The remote becomes unreachable.
4. At restart, `end == len(raw)`, and the highest canonical `log_position` is at most `p`. The guard at `daemon.py:168` therefore accepts the log for control-only startup.
5. An owner disable is appended as a **different authenticated `p+1`**, committed locally, and acknowledged.
6. The remote still holds O at `p+1`. Reconnection discovers incompatible authenticated chains.

Frame completeness and the highest canonical operation position do not prove that no authenticated, pre-canonical remote suffix exists.

**Bounded repair:** do not describe this guard as proof of local-log completeness. Under the adjudicated fault envelope, require sufficient continuity evidence before allowing the outage-disable append; otherwise retain the closed recovery state. Add a nonempty, frame-boundary suffix-loss case, alongside empty-log and torn-frame cases, and verify that no conflicting append occurs.

This extends Sol’s challenge into a concrete unsafe implementation branch. It should not be “repaired” by discarding the remote entry.

### F-15A-A03 — Medium: interrupted marker publication can permanently poison its final filename

**Locations:** `.dev/wt15/src/upms/archive_ops.py:222–252`; `backup.py:859–875`; corresponding remote no-overwrite behavior at `backup_worker.py:127–140`.

**Contract:** D4 §14.5’s best-effort publication of signed disable markers.

**Counterexample:**

1. Publication creates the deterministic final `.upmsmark` filename.
2. An interrupted or failed copy leaves that file empty or partial.
3. The target becomes healthy again.
4. Every retry encounters `FileExistsError`; `_put_marker` then verifies the partial file and returns false.
5. Neither the running process nor a restart has a path that completes publication at that occupied name.

The target’s temporary failure becomes a permanent missing valid marker.

**Bounded repair:** publish through a recoverable staging path, verify and establish durability, then publish without overwriting an existing valid marker. Define recovery for an incomplete artifact created by this publication attempt, including the remote worker path. Test interruption after final-name creation and before complete transfer.

Because marker publication is explicitly best effort, this finding alone does not establish a violation of the acknowledged-commit durability promise. It is a material recovery weakness, not the sole basis for NO-PASS.

## 5. Readings and split

| Reading | Disposition |
|---|---|
| **I-156** | The normal active-replica path implements synchronous commit plus standby-head confirmation, including the precheck before stored-result replay. The 2 s fixture wait is appropriately distinguished from qualification. The statement is incomplete until F-15A-A01 ensures that committed enablement actually activates those checks. |
| **I-157** | The socket path uses an absolute deadline, ordered duplicate-sensitive appends and post-fsync acknowledgement. Lost log acknowledgements retain pending positions. The startup/completeness claim requires correction under SC-I15A-01 and F-15A-A02. Deterministic deadline tests do not establish deployed latency. |
| **I-158** | **Not accepted as a complete implementation reading.** The intended disable/resynchronization sequence is reasonable, but F-15A-A01 breaks recovery of a committed switch without daemon restart; F-15A-A03 limits marker retry. |
| **I-159** | The secondary-first key-store write ordering is present in the inspected fixture implementation. Keeping full `replica_synchronized=False` and exposing `replica_core` separately is appropriate. This supplies neither OpenBao qualification nor payload-mirror durability. |

**The 15a/15b split is acceptable as development sequencing**, consistent with D-183/D-184 and workplan §4.1, provided:

- 15a claims only its explicitly realized branches.
- No full F-MODE replica case closes here.
- The payload mirror, matching recovery surfaces and full protection statement remain owed.
- P-2, P-3 and P-10 remain unrun.
- Reachable remote-target marker publication remains explicitly tracked. The test README defers its F-REMOTE branch; local-target marker tests do not establish that branch.

The production status path inspected does not promote `core_synchronized` to full `replica` protection. The test that passes `replica_synchronized=True` directly to the renderer is only a renderer check.

## 6. Tests, mutants, fixture and regression coverage

I inspected the new tests and all 19 `c15a_` mutant definitions against their intended assertions.

The tests provide useful discrimination for ordinary log-copy outages, lost log acknowledgements, paused standby replay, duplicate-position conflicts, key-copy failure, restart reconciliation, local marker signatures and truthful core-only status. They do **not** cover F-15A-A01’s lost configuration-COMMIT reply, F-15A-A02’s nonempty shortened prefix, or F-15A-A03’s interrupted publication.

The node-loss test explicitly retains the primary payload store and decrypts the canonical result using surviving secondary state. That is a bounded canonical/KMS check, not full T13(c) recovery.

The fixture registers primary and secondary class cleanups before starting each cluster; startup failure calls cleanup, and standby restart cleanup resolves the current handle. These are useful structural checks. I did not observe process termination or filesystem cleanup in a run. The log server runs in a thread in these tests, and instance restart tests reopen objects rather than demonstrating every real-process crash boundary.

Regression review covered the changes in the requested shared modules and their relevant callers. No additional concrete regression is asserted beyond the findings above. This is not an exhaustive correctness finding for their unchanged bodies.

The reported TCP and Unix results remain **author-reported results**. Their test populations overlap and must not be summed as independent coverage. I did not verify raw full-suite completion or the complete intended-test mutant kill records. A later green run cannot close a counterexample that its tests do not exercise.

## 7. Decision and review disclosures

**NO-PASS for increment 15a at `a1253ea6632df902d535ab96b7b02dc037feee34`.**

F-15A-A01 is sufficient: after a durable enable whose COMMIT reply is lost, the daemon can acknowledge the stored enable result and subsequent work while retaining disabled replication machinery. Repair and discriminating evidence are required. SC-I15A-01 and F-15A-A02 require an explicit continuity/fault-envelope disposition; F-15A-A03 needs bounded publication recovery.

Full-suite success, intended-test kills for every mutant, and outside-OpenAI-family review remain outstanding requirements. This record grants no implementation acceptance, deployment or qualification.

**Material findings:** SC-I15A-01 sustained with the qualification above; F-15A-A01 through F-15A-A03. No scientific or numerical-method defect is newly asserted.

**Realized results and null envelope:** I produced no runtime results and ran no tests. I reviewed implementation/test source and summaries of reported synthetic results, and prepared this review evidence. Materiality was assessed against acknowledged durability, authenticated log continuity, owner-controlled mode changes and truthful protection. Unexamined empirically: real process crashes, transport timing, power-loss durability, full cleanup behavior, the complete regression/mutation runs, payload recovery, physical secondary failure, OpenBao and qualification workloads.

**Variants:** one candidate was reviewed against one baseline—two source revisions, not two executed experimental variants. Alternative fault trajectories and the 19 proposed mutants were inspected, but none was run. No scientific configuration was selected and no held-out data was used. The implementation’s complete prior trial history was not reconstructed.

**Recorded tensions against D1/D2:** I searched the current D1 1.22 and D2 1.11 owners and their ratifications; D1 §§14–15 and D2 §14; the named predecessor/version references; relevant review records; `history/SEMANTIC_EVOLUTION.md`; the core 6.25 findings ledger; and Gate 0’s carried-limit record. The search found:

- **F-D122-01:** Codex/Astra’s predecessor-label finding against D1 1.22 §0.1; its ratification carries it as editorial debt.
- **F625-01:** Codex’s unit-cell finding against D2 1.11 §2; D-135 records editorial debt.
- The **7 November Astra ledger**, bound to the older core 6.25 package, records **TE-R11, TE-R17, V4-12 and V4-15** as open domain/integration scope, **R-19 and R-20** as lacking whole-finding closure, and **F621-01** as an outstanding oracle qualification issue. Its own verdict rejects universal closure; it does not revoke ratification.
- D-182 carries the open D1 §15/D2 §14 obligations and the named documentary debts; Gate 0 does not close them.

I do not disposition those inherited tensions through this replica review. No new D1/D2 tension was identified as necessary to explain the three implementation findings. External issue trackers and a complete predecessor-by-predecessor closure audit were not accessed, so this is not exhaustive tension clearance.

This final message is the review record. Repository persistence remains with the owner because this request prohibits writes.

