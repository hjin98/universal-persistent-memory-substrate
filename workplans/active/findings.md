# Gate B amendment drafting findings

20 December 2026 · SSDP 7.2.1 · Codex · Text-only run

Both drafts are held. Capacity r6 Q2 and Q3 remain pending. The owner must answer both yes for the full package and separately ratify the reviewed exact successors under C2. B-0d r4 remains the governing fixture mechanism.

## Serious challenges

### SC-B0D5-01 · Physical availability can be mistaken for quota headroom

**Scope and route.** Open against capacity r6 §4 and its reading of ratified contract 0.42 §§B5.2 and B5.4. Route to the capacity profile owner and the contract 0.42 capacity owner for a joint ruling. The host and B-0d owners then bind the two readers.

**Counterexample.** On Linux 6.8 ext4, a descriptor on a project-inheriting directory can yield project-limited geometry and project remaining blocks and inodes through `statvfs`. The kernel can replace physical `f_bavail` with project headroom. Suppose the physical filesystem has 8 MiB available, a quota view reports 100 MiB and the next phase needs 16 MiB. A quota-only read can pass the phase even before considering reserve. Adding a quota check against the same view still omits physical capacity. The current `gateb_host.require_capacity` validates the shape of the supplied descriptor's counters. It does not discriminate these views. This is a source-level counterexample to reading r6's held-descriptor instruction as sufficient for both measurements. It is not an observed installed failure. [Linux 6.8 ext4 source, `ext4_statfs` and `ext4_statfs_project`](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/ext4/super.c)

**Recommended disposition.** Pin an allocation-level descriptor outside the project view for physical availability. Independently verify project IDs, enforcement, usage and hard block and inode limits on that same mounted generation. Require both comparisons and keep positive installed admission held until the owner binds the reading. Test each shortage independently.

### SC-B0D5-02 · The proposed control leaf needs a bound helper scope

**Scope and route.** Open at the interface between ratified 0.42 §B3.2, capacity r6 §5 and B-3 r6. Route to the §B3.2 contract owner and B-3 owner with the capacity owner. The installed B-0d mechanism consumes that decision. This does not reopen the isolated r4 mechanism by itself.

**Counterexample.** B-3's fixture `start_public_helper` checks `empty_parent` and forks. Later `_Producer.provision` takes the shared launch barrier and scratch-use lock and creates a socket or an archive/anchor destination under the verification pin. This can happen before the first native workload birth, with the work parent still empty. A literal reading of §B3.2 places every allocation-using child in an attempt leaf. Capacity r6 puts this helper in the control leaf. Its use locks and the separate descriptor scan still give independent protection. They do not resolve the placement clause.

**Recommended disposition.** Bind which actions count as supervisory control, the installed actor that owns them, and how its surviving locks and references enter the last-use proof. Keep all workload children in the work leaf. Hold installed E24 until the actor boundary and first-access and last-use evidence bind. [B-3 helper source](../../../wt16m/src/upms/gateb_b3_helper.py) [Contract 0.42](../../../wt16m/workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md)

No new serious challenge was found against the ratified r4 fixture rules within the scoped review. Capacity r6 already carries SC-CAP-02 against the READER timing of §B5.3 failure growth. The contract, capacity and C2 owners still owe the cross-record ruling and the Gate C/SC-8 fit before START intent. SC-R4-1 and SC-R5-INIT remain with the B-3 and R13 owners for the anchor, archive unpacking and both installed initializer paths.

## Change map and other material findings

| Area | Finding and change |
|---|---|
| r4 rule 1 and caller map | Both F-R4-05 corrections are explicit. The owner uses its verifier in acquisition and reads readiness through the selected helper. `provision-b0d` is fixture-only and the installed route refuses. F-R5-10's `Cutover`, `empty_parent`, `endpoint_key` and `Supervisor` through `DraftSupervisor` match r6's helper source. The draft also records the helper's direct pin and lock calls. |
| r4 rules 2–8 | Add the sibling control leaf, kernel readback, pre-writer gates and holder-loss fence. Preserve work-parent population checks, native birth, pins, locks, close timing and attribution, and fixture cutover. F-R-07 MX4 remains with B-3. F-R-10 remains with L-act. |
| Holder-loss persistence | If group OOM kills holder and helper, their locks can drop. With an empty work parent, population supplies no record of the failed attempt. The B-0d successor must bind a durable hold or an equivalent existing durable prefix before intake and prove the both-dead cut. No new model transition is assumed. |
| Owner geometry and quotas | Capacity §4 sums recompute to 7,624 MiB / 184,144 inodes, 7,552 / 239,680, 960 / 3,080 and 320 / 5,120. `-m 0` only changes reserved blocks. The current format check is UUID and `metadata_csum`. The proposed owner successor binds explicit geometry, active enforcement, inherited projects, limits and used charges. It keeps reserve inside each envelope and outside the writer limits. |
| Privilege and freshness | Under Linux 6.8, `Q_GETQUOTA` for a project needs `CAP_SYS_ADMIN`. An installed unprivileged supervisor cannot simply make the call. Use a narrowly scoped, read-only owner observation path, recheck scope on both sides and bind it to the current mount and acquisition. The observer must not require exclusive O while S holds lifecycle shared. No such installed producer was established. [Linux 6.8 quota permissions](https://raw.githubusercontent.com/torvalds/linux/v6.8/fs/quota/quota.c) |
| Owner ordering | The reviewed owner tool can create the legacy lock namespace, setup directories and durable history before `open_all` checks policy. The later check precedes key and mapping creation. Owner-tool r1 proposes pure preflight and a repeat check under a preprovisioned, non-creating lock. This repairs the refusal residue without claiming a prior key exposure. [L0 Kit r1 review, Sol disposition (c)](../../../wt16m/workplans/active/UPMS_Gate_B_L0_Kit_R1_Claude_Review_2026-12-19.md) |
| Parser alignment | Owner and model-facing host readers implement separate policy predicates. The prior review records five differential classes. Use the same pinned parser and keep incident projection semantics. Also cross-check emitted v8 records with the R13/model-facing reader. R13's obsolete v7 `bound` tag remains refused. The new quota observation needs its own versioned contract. [L0 Kit r2 delta check, N4](../../../wt16m/workplans/active/UPMS_Gate_B_L0_Kit_R2_Claude_Delta_Check_2026-12-19.md) [R13 r7 wire formats](../../../wt16m/workplans/active/UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md) |

The later implementation expects new hashes for the owner tool, B-0d launch module and B-0d test module. It must bind the new installed unit, boot and fixture artifacts, B-3 and host consumers, quota observer and exact formatter manifest. The original 31 r4 bindings all matched the supplied W file bytes. W's branch and HEAD are recorded as supplied in the brief. This run checked file identity by hash.

## Open items

- Obtain the owner decisions under capacity r6 and independent cross-family review under C2. Resolve both challenges above. Keep installed memory and quota controls, positive READER and installed E24 held on their respective conditions.
- Bind the effective kernel, formatter/config and mapping inputs, the project ID and limit map, and the privileged live readback. Prove physical and project counts on the mounted generation. Prove preservation across reuse, links, exchange and restart. Keep the actual PostgreSQL, quota and Gate C exhaustion witnesses at their named gates.
- Bind installed cgroup placement and ancestor headroom, a crash-surviving control-loss hold, and the exact restart and incident path. Qualify group OOM, including simultaneous holder/helper loss, and the no-swap fallback.
- Preserve the OD-2 reboot addendum requirement before L0, OD-5, the §B3.5 erratum, SC-5/OD-7 before L6b, SC-8/W28 at Gate C and all live fault and reboot authorizations. Maintain N-1/N-4 with B-3 and N-2/N-3 with B-4.
- The proposed first storage setup holds any legacy generation that needs a feature retrofit or unsupported retagging. That is a scope decision for the owner. Formatter and project-map values beyond those already measured or specified remain to be bound.

## Owner questions

Capacity r6 Q2 and Q3 remain in their own record. The draft-specific questions are below.

| Owner decision | Recommendation |
|---|---|
| B-0d installed control actor and surviving hold | Use the reviewed root-owned service unit and require a durable pre-intake hold with a both-dead/empty-parent witness. |
| B-0d quota readback interface | Use the read-only owner observer with separate physical and project readings and no nested exclusive lifecycle acquisition. |
| B-0d installed helper scope | Bind the specific supervisory actions and last-use proof under §B3.2. Keep installed E24 held. |
| Owner-tool formatter baseline | Use the explicit sampled geometry and pin binary, feature mask and remaining defaults. Verify the mounted generation. |
| Owner-tool treatment of old data | Adopt only a compatible and fully accounted generation under exclusion. Hold feature retrofits or unsupported retagging for separate disposition. |
| Owner-tool setup lock and parser | Require a trusted, separately provisioned lock and the shared parser under the pinned loader. Prove the zero-residue refusal and matching R13 reads. |

## Findings, null envelope and variants

**Tools and agents.** The material findings are above. Read-only workspace inspection, SHA-256 checks, budget arithmetic and primary Linux documentation and source checks produced them. No agents were launched. No Git, PostgreSQL suite, owner tool, formatter, mount or live host qualification executed.

**Realized results and gate evidence.** This run reviewed the earlier reported geometry results and read the r4 fixture evidence summary. It produced no new realized results or gate evidence. The null envelope covers reported sparse-file format outputs and the effective-offset result, capacity r6's static recomputation, the written r4 test scope, and the exact input-byte checks. It excludes raw predecessor traces, live or mounted availability, actual project enforcement, installed cgroup placement, OOM or restart behavior, host policy, raw PostgreSQL outputs, WAL and sync peaks, forensic and corrected writers, and gate acceptance. The basis for materiality was anything that could alter pre-writer refusal, held-prefix behavior or owner routing. The reported 16 MiB cluster holdback is a kernel-based calculation from the earlier review. The six-block and one-inode charge is a sample, with no general upper-bound claim.

**Variants.** No execution or data variants were run here. Five design comparisons were made on paper, with two candidates in each comparison. The selection criterion was a check against the actual producer with preserved authority and recoverability. No held-out data were reused.

| Comparison | Choice and lineage |
|---|---|
| Physical capacity descriptor or project-scoped descriptor used as the physical source | Use an allocation-level descriptor outside the project view. Use an independent quota reading for project fit. This follows r6's two budget dimensions and the Linux 6.8 source check. |
| Direct unprivileged quota read or read-only owner producer | Use the owner producer. The kernel privilege check rules out the direct unprivileged project query. |
| Explicit geometry with remaining defaults pinned or reliance on a wholly pinned default profile | Prefer explicit key inputs and pin any remaining effective defaults. This follows F-CAP5-01 and keeps the sampled geometry reviewable. |
| Creating a lock after an initial sample or using a preprovisioned lock for both setup gates | Prefer the preprovisioned lock. It preserves a zero-residue refusal even if the second sample fails. This follows the L0 Kit r1 ordering finding. |
| Distinct policy parsers with parity tests or one pinned shared parser | Prefer the shared parser, with parity tests at both entry points. This follows the L0 Kit r2 recommendation and avoids drift. |

The five historical instance-misfit options and the formatter samples belong to Claude's r5 review. Capacity r6 already carries option (ii-a). This run did not reopen that selection or the measured WAL design. The prior review describes its own option count and evaluation. Earlier unrecorded lineage is unknown.

## Draft identities

| File in this run directory | SHA-256 |
|---|---|
| `UPMS_Gate_B_B0d_D4_Amendment_Draft_r5_2026-12-20.md` | `c0011694bd7ff23e46d68e87c49bfebedf0d83dd005cd31bbb2bfff4f76c8e4e` |
| `UPMS_Gate_B_Owner_Tool_Amendment_Draft_r1_2026-12-20.md` | `ad016eea9babb703504da150ac280d2fd5f44b86512efab379fbb2322349f456` |
