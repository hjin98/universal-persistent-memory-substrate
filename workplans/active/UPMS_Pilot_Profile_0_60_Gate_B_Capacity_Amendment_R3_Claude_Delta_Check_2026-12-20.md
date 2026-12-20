# Gate B capacity amendment r3 · Claude cross-family delta check

**Date** 20 December 2026
**Protocol** SSDP 7.2.1 (no task or workplan assigns another version)
**Reviewer** Claude (Anthropic, Opus 5.5), a review subagent of the integrating session
**Subject** `UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r3_2026-12-20.md`, SHA-256 `b8760d6b2dd56619f3c81a8696dd654478bc3134eb6b891fdc4fe57629fb149f` (matches the brief)
**Author** GPT-6.2 Sol (Codex). This check is cross-family. I rebuilt the rules from the snapshot S of commit `9b18b69`, not from the author's reasoning. I did not use the live worktree.

## Verdict: PASS with repairs

r3 closes all nine r2 findings in substance. Every total reproduces exactly. The restore, opener and temp lines now derive from admitted terms. The memory design is sound. The control leaf outside `upms-alloc` is the right placement. SC-CAP-02 is now framed as a lawful proposal for the owner.

Three Medium gaps remain. None needs a redesign:
- The decrypted archive is charged to `scratch:decompress`. B-3 r5 is putting it on `scratch:verify`. Owner question 5 does not mention it (F-CAP3-01).
- The two verification WAL lines are not derived. The WAL settings that would bound them are not pinned (F-CAP3-02).
- Pinning `max_connections=8` shrinks PostgreSQL's lock table about ninefold. Nothing derives the lock capacity the capture and restores need (F-CAP3-03).

There are also six Low findings. An r4 with these repairs can go to the owner. If the repairs change any line or total, the integrating session should recheck the sums. That check is mechanical and needs no new cross-family review.

## Serious challenge

### SC-CAP-02 · Evidence sequence · still open, now lawfully framed

**Route:** the product owner, as owner of 0.42 §B5 and C2. Decide it together with SC-8.

r3 frames it as I asked: a reading in the style of Q-1. Space for the target-write states is reserved at READER. The real Gate C writers are measured on separately authorized fixtures before the protected WRITE. Positive READER stays held until the owner decides. This is lawful as a proposal. Only the owner can adopt it.

**The START intent claim is right.** I checked it against the model in S (`src/upms/gateb_protocol.py`):
- START does not append a record directly. It publishes a phase intent (line 2115).
- While any phase intent is pending, every other action is refused with `protocol_not_settled` (line 1928). So ABANDON cannot start.
- ABANDON needs a PREPARED head and no STARTED fact (lines 2127–2129).
- WRITE, FORWARD and CORRECTED all need a STARTED head. FORWARD and CORRECTED also need a recorded write.

So once a START intent exists, the attempt has no lawful no-write exit. An attempt that has STARTED but has not written has no exit at all. Checking the Gate C fit before START intent is therefore the right boundary.

**One part is wrong: RESCIND is never available at this boundary.** RESCIND needs `_rescission_prefix`. That requires the PREPARED record to be **unsettled** (lines 1904–1912). INVENTORY, READER, IMAGE and START all need the settled PREPARED record (line 2080, with the `settle_prepared` step at lines 1356–1381). So after READER, the only lawful exit is ABANDON. r3's "or RESCIND on a prefix where rescission is still lawful" is never true there. See F-CAP3-06.

**No new serious challenge.** The "started but never written" dead end is a property of the ratified model, not of this draft. r3 avoids it by checking before START intent, and it names the hold for an already-started witness leg. The owner should hear about it in plain words (F-CAP3-06).

## Findings

### F-CAP3-01 · Medium · The decrypted archive's sink does not match the B-3 r5 direction

**Location:** r3 §4, row "Decompress · archive opener" (1,216 MiB) and the "Archive and opener" paragraph; Owner question 5; §1 "Open B-3 dependency SC-R4-1".

**Failure scenario.** SC-R4-1 covers two plaintext sinks, not one: the anchor cluster and the selection workdir. The selection workdir is where `archive.validate` decrypts the whole ordinary archive and extracts its parts (S `src/upms/archive.py`, lines 930–958). B-3 r5 is building option (a), with both on `scratch:verify`. r3 charges the anchor to `scratch:verify` but charges the decrypted archive to `scratch:decompress`. Owner question 5 asks only about the anchor.

If the owner says yes to question 5 and B-3 r5 lands as planned, the 1,216 MiB peak lands on `scratch:verify`, which has no line for it. That is a breach at an admitted bound, which §B5.4 makes a qualification failure. The other way round, `scratch:decompress` holds a 1,216 MiB reserve that nothing uses.

Either placement fits by bytes:
- On `scratch:verify`: 6,336 + 1,216 = **7,552 MiB**. That leaves 640 MiB nominal slack. r2's review estimated about 210 MiB of filesystem overhead on an 8 GiB allocation, so roughly 430 MiB would remain.
- On `scratch:decompress` (as r3 has it): verify keeps 1,856 MiB nominal slack. Decompress keeps 1,920.

**Repair.**
- Name both sinks in question 5: the anchor cluster and the decrypted archive with its extracted parts.
- Agree one placement with the B-3 r5 author before the question goes to the owner.
- Make the budget match. If the archive goes to `scratch:verify`, move the 1,216 MiB and 16,000-inode line there and retotal: verify 7,552 MiB and 239,680 inodes; decompress 960 MiB and 3,080 inodes.
- If it stays on `scratch:decompress`, say which §B3 class rule covers its children. Under option (a), a `pg_restore` child that reads the dump from decompress and writes to the anchor in verify would reach two classes, unless the dump reaches it by pipe.

### F-CAP3-02 · Medium · The verification WAL lines are not derived, and WAL settings are not pinned

**Location:** r3 §4 rows "Verify · anchor WAL" (384 MiB) and "Verify · verifier WAL" (512 MiB); §5 settings table; and, at Gate C, "Instance · in-place target" (768 MiB).

**Failure scenario.** The B-3 workload starts every cluster with `wal_level=replica` (S `src/upms/gateb_b3_workload.py`, line 229). Both restores use `pg_restore --single-transaction` (`archive.py` line 1023; `gateb_b3_workload.py` line 257). At `wal_level=replica`, every loaded row and every index build is written to WAL. The no-WAL fast path for tables created in the same transaction applies only at `wal_level=minimal`.

r3 budgets up to 1,536 MiB of restored data per cluster. WAL is recycled only after a checkpoint. Checkpoints are triggered by `max_wal_size`, which r3 does not pin. Each cluster therefore takes it from its own `postgresql.conf`: 1 GB from `initdb`, or whatever the live instance set. So a restore near `L_max` can hold close to 1 GiB of WAL before recycling. That is more than either line. Under the hard project quotas r3 proposes, a WAL write that hits the quota makes PostgreSQL panic. The result is a refusal at an admitted bound, which is a qualification failure. r3 itself notes that "`max_wal_size` alone supplies no hard limit". But it never derives these lines from any WAL setting.

**Repair.** Choose one:
- Pin `max_wal_size`, `min_wal_size`, `wal_keep_size=0` and `checkpoint_completion_target` on the anchor and verifier. Derive each WAL line from those values, plus segment rounding and a full-page-image burst after a checkpoint.
- Or run the two restore clusters at `wal_level=minimal`. r3 already pins `max_wal_senders=0`, which minimal requires. Then derive the smaller line. This changes a B-3 pinned setting, so it belongs to the B-3 r5 owner.

Apply the same derivation to the Gate C in-place target line when SC-CAP-02 is measured.

### F-CAP3-03 · Medium · The lock table shrinks about ninefold and its capacity is not derived

**Location:** r3 §5, settings table, "All three clusters" row (`max_connections=8`).

**Failure scenario.** PostgreSQL sizes its shared lock table as `max_locks_per_transaction × (MaxBackends + max_prepared_transactions)`. `MaxBackends` is connections, plus autovacuum workers, plus one, plus background workers, plus WAL senders. Today nothing pins `max_connections`, so the default of 100 applies. That gives about 64 × 112 = **7,168** lock slots. With r3's settings it is 8 + 3 + 1 + 0 + 0 = 12, so 64 × 12 = **768** slots, plus a small overflow from spare shared memory.

The demand is real and does not depend on how much data the cut holds:
- Schema 44 has about 71 tables. The migrations also have 55 explicit indexes and about 100 primary-key and unique constraints. Most tables also have a TOAST table and a TOAST index.
- A full traversal in one transaction (`logical_digest`, `verify_starting_cut`) locks each table. The planner also locks every index of each table it plans. That is roughly 400 or more locks per session. Only 16 fit in a backend's fast-path slots.
- `pg_dump` locks every table it dumps.
- `pg_restore --single-transaction` holds an exclusive lock on every relation it creates until commit.

Two traversal sessions and a dump running at once could need more than 768 slots. They would then fail with "out of shared memory". That is a refusal at the admitted bound. The 128 MiB `shared_buffers` and the memory table make no allowance for the lock table either.

**Repair.** Pin `max_locks_per_transaction`, `max_prepared_transactions=0` and `autovacuum_max_workers` on all three clusters. Derive the lock capacity from the admitted schema-44 relation inventory and the permitted concurrent sessions. Add the lock table's shared memory to the "Other overhead" line, or show that it fits there. Add a B-3 fixture that runs the permitted concurrent capture sessions and a single-transaction restore at the pinned values. The same pin also fixes the count of possible anti-wraparound workers, which r3 checks only for eligibility.

### F-CAP3-04 · Low · The 8 MiB contingency conflicts with the 4 MiB decision, and "measured" is the wrong test

**Location:** r3 §5, "Source" row ("Allow up to 8 MiB only in a reviewed B-3 r5 packet after proof and measurement"); the "Query and index work" line (sized at 8 MiB); the change-map entry for F-CAP2-05; Owner question 1.

**Failure scenario.** The integrating session has decided the sort-free digest as a D4 choice under delegated authority. That decision keeps the source at `work_mem` 4 MiB and `hash_mem_multiplier` 1. The no-spill clarification makes the value a D4 choice, so 8 MiB is not unlawful in principle. But r3 grants it in advance, through a review packet rather than a reopened decision, and that conflicts with the decision as recorded.

The test is also wrong. Under `temp_file_limit=0`, any operation whose memory grows with the cut will refuse at some size, whether the limit is 4 or 8 MiB. Doubling the limit moves the cliff. It does not remove it. A maximum measured on fixtures shows nothing at the admitted bound unless it was measured there. Elsewhere r3 itself says a new plan without a no-spill proof blocks the route.

Sizing the memory budget at 8 MiB is harmless and conservative. Keep that.

**Repair.** Remove the pre-granted contingency. State that the source stays at 4 MiB and 1. Any raise reopens the D4 decision, with a bound proved from the READER counters or a plan shape whose memory does not grow with the cut. A fixture measurement is not enough. Keep the 128 MiB allowance as headroom if you wish.

### F-CAP3-05 · Low · The enforcement amendments touch B-0d-ratified bytes; name the vehicle

**Location:** r3 §5 "Placement and controls", third paragraph; §4 "Hard writer guards"; Owner question 2.

**Failure scenario.** r3 routes the topology to "the B-0d and owner-tool owners". That is the right owner: 0.42 §B3.2 binds only `upms-alloc`, its per-attempt children and the `populated` observation, and leaves "everything else" to B-0d. But two things are left unsaid:
- B-0d r4 is now ratified. A new rule needs a new revision file: cross-family review and owner ratification under C2. Until then B-0d r4 governs, and B-3 r5 cannot rely on the control leaf on an installed host.
- Project quotas need filesystem features set at format time. The formatter is `ops-draft/upms-luks.sh` (line 1282: `mkfs.ext4 … -m 0`). B-0d r4 binds that file by hash. Its ratification record also keeps the owner tool's own amendment separate. Adding the quota features or the cgroup provisioning changes a ratified binding, so it reopens B-0d.

The memory writes at `_attempt_group` (S `src/upms/gateb_b3_glue.py`, line 89) are B-3 glue. They are correctly routed to B-3 r5.

**Repair.** Say that a B-0d r5 (or the next B-3 glue amendment, if the owner prefers one vehicle) carries the control-leaf rule, controller enablement, the installed provisioning actor and the formatter's quota features. Say it needs cross-family review and owner ratification. Say the F-R4-05 text repairs can ride in the same revision. Until then, memory and quota enforcement is fixture-only.

### F-CAP3-06 · Low · SC-CAP-02 exit wording: RESCIND is unavailable; lead with START intent

**Location:** r3 §1, the paragraph after the SC-CAP-02 reading; §6 item 5; Owner question 3; change map for SC-CAP-02.

**Failure scenario.**
- r3 says to stop "before WRITE" and also to check "before publishing START intent". An implementer who reads the first phrase could check at WRITE. By then the attempt has STARTED and has no exit.
- r3 offers "ABANDON, or RESCIND on a prefix where rescission is still lawful". As shown above, RESCIND is never lawful after READER.
- The START, ABANDON and RESCIND claims rest on `src/upms/gateb_protocol.py`. r3 does not bind that file.
- Question 3 says "preserve the lawful no-write exit". It does not tell the owner that an attempt which has STARTED but not written has no exit in the current model.

**Repair.** Make the rule "check the Gate C fit before publishing START intent; on a misfit, hold at the settled PREPARED record and leave only by Gate A ABANDON". Drop RESCIND from this boundary. Bind `gateb_protocol.py` at `7b1cad41…`. In question 3, add one plain sentence: "Once a migration has started, the current rules give it no way out without writing; that is why the check comes first."

### F-CAP3-07 · Low · The 640 MiB decoded cap is not derived, and its refusal is not named

**Location:** r3 §4, "Archive and opener", two paragraphs.

**Failure scenario.** The 512 MiB compressed cap is an admission check on an immutable artifact. The 640 MiB decoded cap can be checked only while decrypting and decompressing, after READER. r3 gives the number, but no derivation and no refusal label or resting state.

My estimate says 640 is generous. The archive's dumps are written with `-Fc` (compressed). Its payloads are ciphertext (`objectstore.py` docstring). The only compressible part is the log, at up to 32 MiB. So the decoded tar should stay within about the compressed size, plus the log, plus about 15 MiB of tar headers and padding for 10,032 members. That is under about 560 MiB. But this is my estimate, not r3's derivation.

**Repair.** Add a short derivation in r3's own terms. Name the refusal (for example, `capture_content_capacity_unproved`). Put it in §3's list of post-launch content checks, with the same fenced PREPARED hold. Or allow a streaming decrypt-and-decompress count pass that writes nothing, run before READER.

### F-CAP3-08 · Low · Is the control leaf's 1 GiB enforced or only measured?

**Location:** r3 §5, "Give the control leaf a separate combined 1 GiB qualification budget".

**Failure scenario.** The supervisor, the key holder and the helper share the control leaf. If `memory.max` is set there, an over-budget client fetch could OOM-kill the key holder mid-capture. If it is not set, the 1 GiB is only a measured allowance, and the host OOM killer is the real limit. r3 does not say which. The breach handling in the same section covers only the attempt leaf.

**Repair.** State whether the control leaf has `memory.max` (and `memory.oom.group`). State the breach outcome for a key-holder loss: hold, policy incident or ordinary refusal. If the budget is only measured, say that, and say who checks it.

### F-CAP3-09 · Low · Owner question 1 asks what is already decided; question 2 bundles three rules

**Location:** Owner questions 1 and 2.

**Failure scenario.**
- Question 1 asks whether the source can read without temporary files. The sort-free traversal and the 4 MiB setting are already decided at D4 under delegated authority. That the verification databases spill only into their own scratch is already §B3 text. A "yes" could be read as approving the 8 MiB contingency (F-CAP3-04).
- Question 2 joins three separate approvals. They are the file counters, the process placement rule (a B-0d revision) and the disk quotas (an owner-tool and formatter change).

**Repair.** Drop question 1 or turn it into a note. Split question 2 into its three parts, or say plainly that approving it commissions a B-0d revision that will come back for ratification.

## Closure of r2 findings

| Finding | State in r3 | Evidence and residue |
|---|---|---|
| SC-CAP-02 | **Reframed; open for the owner, as it should be** | The Q-1-style reading, the decision with SC-8, positive READER held and the check before START intent all match my r2 refinements and the model. Residue: the RESCIND wording and the plain-words note (F-CAP3-06). |
| F-CAP2-01 (High) | **Closed, subject to owner question 4** | Content checks run after read-only startup and before the first image byte. They use streaming aggregates with no sort. Dump size is counted by a discard pass on the same snapshot and options, then rechecked during sealing. Expanded fields are checked before de-TOASTing. Refusal labels are named (`capture_identifier_unproved`, `capture_content_capacity_unproved`). The resting state matches a READER refusal. Startup writes are already reserved at READER. |
| F-CAP2-02 (Medium) | **Closed** | 512 + 640 + 40 + 24 = **1,216 MiB** recomputed. 10,032 × 4 KiB = 39.2 MiB of rounding, so the 40 MiB term holds. The decoder-boundary byte, header and member limits are now a D4 obligation. Residue: the 640 MiB derivation and its refusal point (F-CAP3-07), and the sink (F-CAP3-01). |
| F-CAP2-03 (Medium) | **Closed for data and temp; residue for WAL** | 1,024 (`L_max`) + 128 + 384 = **1,536 MiB**. 80,000 + 12,000 = 92,000 inodes. `temp_file_limit` 655,360 KiB = 640 MiB, plus 128 = 768 MiB. One temp backend at a time, with a sort-run proof owed. r3 honestly says anchor equivalence gives no physical size theorem, and it requires full-bound qualification. Residue: WAL lines (F-CAP3-02). |
| F-CAP2-04 (Medium) | **Closed in design; routing to finish** | A control leaf beside `upms-alloc` keeps B-0d's recursive `populated 0` proof valid (`gateb_b0d_launch.Parent` reads only `upms-alloc/cgroup.events`). The settings are pinned on all three clusters. Memory recomputed: 3 × 144 = 432; 3 × 14 × 12 = 504; 128 + 64 + 64 = 256; 432 + 504 + 256 + 256 + 512 + 88 = **2,048 MiB**. When `memory.swap.max` is absent, a fresh host-wide zero-swap reading under OD-2 is a sound substitute, and r3 correctly refuses to reuse the old applied-check record. Residue: lock table (F-CAP3-03), vehicle (F-CAP3-05), control leaf (F-CAP3-08). |
| F-CAP2-05 (Medium) | **Closed** | All four query families I named are inventoried, plus the archive suffix, catalog, identity and tool SQL. Each needs a bounded plan or a proved bound. Collation check, keyless-table rule and oracle versioning are included. Residue: the 8 MiB contingency (F-CAP3-04). |
| F-CAP2-06 (Low) | **Closed** | Main-fork file counting from the same stopped walk. It can only over-count under the checked layout. The exact SQL count after launch is kept for reconciliation, and an undercount holds. |
| F-CAP2-07 (Low) | **Closed** | 760 × 2^20 = **796,917,760** bytes (nine digits, so the 138-byte descriptor still holds). Components 384 + 32 + 4 + 320 = 740 MiB; with the manifest, under 744 MiB. The 520 MiB archive line is separate from the 512 MiB file cap. |
| F-CAP2-08 (Low) | **Closed** | The owner tool sets the quotas. Rename, link and exchange domains stay whole. Grouped guards have stated conditions. A WAL panic at a quota is charged to the source and handled as a crash with no automatic recovery. Residue: the formatter is a B-0d-bound file (F-CAP3-05). |
| F-CAP2-09 (Low) | **Closed for the anchor** | Question 5 is a separate §B3 question, and the anchor line is conditional. Residue: the selection workdir is missing from it (F-CAP3-01). |

**Totals recomputed** (MiB / inodes, nominal slack):

| Allocation | Budget | Inodes | Nominal | Slack |
|---|---:|---:|---:|---:|
| `instance` | 6,856 | 184,144 | 8,192 | 1,336 |
| `scratch:verify` | 6,336 | 223,680 | 8,192 | 1,856 |
| `scratch:decompress` | 2,176 | 19,080 | 4,096 | 1,920 |
| `scratch:diag` | 320 | 5,120 | 4,096 | 3,776 |

All match r3. The manifest arithmetic is unchanged from r2: 11,353 maximum, 3,696,384 bytes at `P_max`, 497,920 bytes of margin.

## Answers to the brief's checks

1. **r2 findings and totals.** All nine are closed in substance (table above). All four totals, the 1,216 MiB opener and the 1,536 MiB restore lines reproduce exactly. The restore and temp lines derive from `L_max`, `N_max` and `temp_file_limit`. The opener derives from the archive cap and `P_max`, except for the 640 MiB decoded term (F-CAP3-07). The WAL lines do not derive (F-CAP3-02).
2. **Memory design and routing.** Sound. The control leaf must sit outside `upms-alloc`, or B-0d's last-use proof would never see an empty parent. r3 gets this right. The 2 GiB derivation adds up. The lock table is missing (F-CAP3-03). The no-swap fallback is correct. A B-0d text amendment is the right home. 0.42 §B3.2 leaves placement to B-0d, and B-0d r4 says nothing about where the supervisor, key holder and helper live. Because r4 is ratified, it must be a new revision with review and owner ratification, and the formatter's quota features reopen a hash-bound file (F-CAP3-05). No 0.42 change is needed.
3. **8 MiB contingency.** It does not break no-spill: the temp limit stays at zero. But it conflicts with the decision to keep 4 MiB, and "measured" is not a bound (F-CAP3-04).
4. **SC-CAP-02.** Lawful as a proposal. The START intent claim is right. The RESCIND alternative is never available at that boundary (F-CAP3-06).
5. **Owner questions.** See below.
6. **New items.** F-CAP3-01, -02, -03, -07 and -08. I found no claim of authority r3 lacks. It says plainly that it grants no launch, write, cleanup or deployment authority.

## Owner questions, with my recommendations

1. **Source reads without temporary files.** *Mostly already decided.* The sort-free digest and the 4 MiB setting were decided by the integrating session at D4. **Recommendation:** drop this question or turn it into a note. If it stays: yes to bounded reads tested at full size, keep 4 MiB, and no advance approval of 8 MiB.
2. **Who checks and enforces the limits.** Clear, but it bundles three rules. **Recommendation: yes, in three parts.**
   - The supervisor counts files on the stopped source: yes.
   - Processes are placed in a control group beside the launch group, with a memory cap on each attempt: yes. This comes back as a B-0d revision for your ratification.
   - The owner tool sets hard disk quotas: yes. This changes the ratified disk formatter, so it rides the same revision.
3. **Reserve now, measure recovery steps later at Gate C.** Clear. **Recommendation: yes, decided together with SC-8, with two refinements.**
   - The check happens before a migration is marked as started.
   - If the measurement does not fit, the only exit is the no-write abandon route.

   Plain-words note for the owner: once a migration has started, the current rules give it no way out without writing to the target. That is why the check must come first.
4. **Check dump, row, key and identifier sizes just after read-only startup.** Clear and separate from question 3. **Recommendation: yes.** Startup writes are small and already reserved. The refusal leaves the same safe hold.
5. **The archive comparison database on the verification scratch disk.** Not yet complete. It must also cover where the decrypted archive is unpacked (F-CAP3-01). **Recommendation: yes for the comparison database, under the key-free helper.** For the decrypted archive, either disk fits. I lean to the verification disk, as in B-3 r5's option (a): the comparison database and its inputs then stay in one class, and no child reaches two disks. That leaves about 640 MiB of nominal slack on that disk. The capacity draft and B-3 r5 must agree before you are asked.

The questions do not overlap, except that question 1 duplicates a decision already taken.

## Disclosures

1. **Material findings.** SC-CAP-02 (open, agreed, now lawfully framed) and F-CAP3-01 to F-CAP3-09 above: three Medium and six Low. I launched no agents. My tools were file reads, grep, SHA-256 and small pure-Python arithmetic.
2. **Realized results and gate evidence.** This is a static review. It produced and ran no realized results and prepared no gate evidence. I ran no PostgreSQL, tests, cgroup operations, mounts, sudo or owner-tool actions.
   - **Examined:** all r3 totals, inode sums, slack, the opener, restore, temp, memory and manifest arithmetic. Also all 52 r3 input bindings against S (all match), and S against commit `9b18b69` for the files I relied on (all match). In the model: the START, ABANDON, RESCIND and settle paths. In the code: the cluster launch settings, restore options, archive open, payload store form and formatter call. In the texts: 0.42 §B3, B-0d r4 and its ratification, the no-spill decision and clarifications, OD-2, the r2 review and the B-3 r4 review.
   - **Not examined:** real query plans, lock counts, WAL volumes or memory use; real ext4 geometry or quota behaviour; real cgroup delegation; archive sizes; B-3 r5 work in progress; the live worktree.
   - **Estimates, not measurements:** the lock-slot counts in F-CAP3-03, which come from PostgreSQL's sizing formula and default values; the WAL peak in F-CAP3-02, which comes from PostgreSQL's checkpoint rules; and the decoded-archive estimate in F-CAP3-07.
   - **Materiality basis:** 0.42 §§B3 and B5, Q-1, r8 §1.1, C2, the no-spill decision and B-0d r4.
3. **Variants.** I evaluated no analysis or parameter variants on realized data. On paper I compared two placements for the decrypted archive (verify against decompress), by bytes and by class reachability. I also compared two WAL remedies (pin WAL settings against `wal_level=minimal`) by which owner each touches. I did not choose for the owner in either case, beyond stating a lean. I used no held-out data. Earlier unrecorded work by others is unknown.

This check relies on ratified D3/D4 texts, not on D1 or D2 authority, so no D1/D2 tension search applies. It changes nothing that is retained or projected. This file is the only file I wrote.

## Inputs bound by SHA-256

`R` is the repository root. Paths without `R/` are in the read-only snapshot S (`R/.dev/wip/i16c/snap-b3r4`), an export of commit `9b18b690a3e8f4915c10c7fcfffc851ad3f66925`. The files below match that commit.

| Input | SHA-256 |
|---|---|
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r3_2026-12-20.md` (subject) | `b8760d6b2dd56619f3c81a8696dd654478bc3134eb6b891fdc4fe57629fb149f` |
| `R/.dev/runs/s16ccap3/findings.md` (author findings; identical copy at `R/.dev/wip/i16c/capacity/s16ccap3-author-findings.md`) | `c2fc8cf387eb468f331afe339f56ab14d65cfcbaebb354bdb70c0725c35d3574` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_Draft_r2_2026-12-20.md` | `1cff5e9b10d840ef83ed81a44fbea2c0316965209f0fe9fb86aa75a6e56756ff` |
| `R/.dev/wip/i16c/capacity/UPMS_Pilot_Profile_0_60_Gate_B_Capacity_Amendment_R2_Claude_Review_2026-12-20.md` | `0c696f116cba7006d775d25e78e3d87ad8a6118256b824bd360b2496656d25c1` |
| `R/.dev/wip/i16c/reviews/UPMS_Gate_B_B3_Glue_R4_and_R13_Sidecar_R1_Claude_Review_2026-12-20.md` (SC-R4-1, F-R5-01) | `df040da0aa1757ebb71d06611fb4d2121636cdc7dbc06fc1c9bccda3c4d2fbd6` |
| `workplans/active/UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_42_Gate_B_Allocations.md` | `8c6448e987eea2c984cfec499baf5266835f45a38cc6f2bc81d40e018337ca86` |
| `workplans/active/UPMS_Gate_B_B0d_D4_Amendment_Draft_r4_2026-12-19.md` | `0fa52c46f464251e0fb14526b512566bc842236a87124e3531d53dab45beca27` |
| `workplans/active/UPMS_Owner_Ratification_Gate_B_B0d_R4_2026-12-20.md` | `a9f8e8b035d15e06505853bcac81209bb7998fdbc6a8461ad3f9436ccb78e669` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_2026-12-19.md` | `029741fca703422645b8a177479afcee65a36c1f8a3a55901a8e7841134a97a1` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_B32_Source_No_Spill_Clarifications_2026-12-19.md` | `e799c9964fcc3e658cacbc503557f3c40f61996230a1035d06ad6fdacfea81f0` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_OD2_Host_Memory_Policy_2026-12-19.md` | `15dbb9f4cadb66a58fa925de81aa4f6f98d9749f187e8cc7eb37be3cc1580166` |
| `workplans/active/UPMS_Owner_Decision_Gate_B_OD2_Applied_Check_2026-12-19.md` | `d0c53ff0d9c1797805fa95d7002e8fbe6aa33aa54ccf731fe8d8e38e62828653` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `src/upms/gateb_b3_workload.py` | `dad988751a6d91028f792b346c9c9af4065fdb150426d50148904e39262e1cfb` |
| `src/upms/gateb_b3_glue.py` | `8c245c8646ba4d7dea8845e4da3e49533d4fb257b0652c88420fcd5a5535eb2d` |
| `src/upms/gateb_b0d_launch.py` | `c9da1463aafa4b11df02fe4c841627ed73285d651f23bea518c7580f3729401d` |
| `src/upms/archive.py` | `d478bb90412e4c8cfe74b1df11ac8a4e4527b99c18735319bec4288b8fac536b` |
| `src/upms/objectstore.py` | `4fa6c69324907ea35ff8932081375d77e71caceee4bd1d3f6f2db55f4e6b9527` |
| `src/upms/upgrade_capture.py` | `712b5189d418041b8d1852c22a1bfe8ecfdb111e82a8a5e7e3b987e4d205bafe` |
| `src/upms/upgrade_source.py` | `f0883ba462df225dc9dabf0fde8f531f7dec810594d874e99fb64055c60f4952` |
| `src/upms/db/migrations/0001_canonical.sql` | `ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03` |
| `ops-draft/upms-luks.sh` (read only; not run) | `c6365c3c3d5a28fb69fcde271a55ceb832cafc29fc32a3fe0a2f61dc745c7692` |
