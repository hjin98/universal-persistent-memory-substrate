# UPMS Gate B R13 scratch scope amendment r3 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 · Still open · R13 and B-3 D4.** The ratified direct-root placement leaves those writers in project 0 when PREPARE requires a non-inheriting mount root. The two-level layout resolves that conflict in principle. The round A binding §Conditions carried leaves the challenge open. r3 still needs the repairs below and owner ratification. The reviewed parts of R13 r7 have the limited incorporation stated in §2. Contract 0.42 need not reopen.

**F-SCR1-01 · Still open in text · Capacity owner.** The owner settled Q1 as one hard cap per cluster. A WAL burst can exhaust shared cluster headroom before the sampler detects it. §5 correctly changes the scope of the kernel guard. It does not give a single qualification rule for the measured WAL share. See F-SCR3-01. The Q1 direction stands.

## Verdict

**NO-PASS.** Independent review of Claude's r3 under SSDP 7.2.1. Subject SHA-256 is `3e658887b631dcb8daf5d85f37fe662ff9d0d585f41d5f9a72749a3f05f7e4aa`. W is `c87cec4bd7bbc4fe90234fe417369e1f3fb03710`. All 25 r1, 12 r2 and 14 r3 binding rows match. W reads used committed blobs. The three findings below block ratification.

## r2 closure

| Finding | Status | Basis |
|---|---|---|
| F-SCR2-01 | Closed | §6 orders namespace and quota sync before private identity, then generation, v2 and the marker. It gives only authorized `setup` and `open` the scratch roll-forward. D2 r2 §B7.4 preserves interrupted-close priority, current-boot `abandoned-open` and earlier-boot `restart` on their exact conditions. F-RB1-01 stays a dependency. F-SCR3-02 addresses the command-wide wording for `status`. |
| F-SCR2-02 | Closed | §7 checks empty scopes on replay and requires a stopped, descriptor-based walk before adoption. It reconciles each project's usage and refuses special inodes before opening them. Ordinary sidecar checks and the instance disposition retain their own boundaries. |
| F-SCR2-03 | Still open | The data-directory cwd fixes the r2 `TMPDIR` geometry. The read-only comparison removes the probe write. Its directory-only final open makes the required file operands impossible. See F-SCR3-03. |
| F-SCR2-04 | Still open | §§10–11 retain role locks and first access and name the necessary callers, including endpoint parents. The in-process path carries preconnect and postconnect checks. The launch pin and operand rules need F-SCR3-03. |
| F-SCR2-05 | Still open | §8 checks the right namespace, identity, empty state and retained-copy refusal before teardown. The same checker reaches enrollment via `first_scope` at `upms-luks.sh:1872–1892`. Its quota read exceeds that command's authority. See F-SCR3-02. |
| F-SCR2-06 | Owner question | The technical repair is in §11.5. The scoped workdir and same-descriptor write, reread, stream and restore feed match `archive.py:735–755, 1068–1144, 1240–1249` and `gateb_b3_helper.py:682–698`. Q3 now holds only unplaced scratch writers. The spool and diag holds remain. |
| F-SCR2-07 | Still open | §9 supplies a strict v2 grammar and private/public join. It keeps unproved quota-backed paths separate from legacy and restricted routes. The read list and consumer authority conflict. See F-SCR3-02. |
| F-SCR2-08 | Closed | Q1 drops `--waldir` and keeps W22b's WAL-link refusal. The verifier also gets one cluster quota. The remaining peak wording belongs to F-SCR3-01. |
| F-SCR2-09 | Owner question | §§4, 12 and 13 debit the roots, name the socket producers and hold controls and registrations. Q2 closes co-residence. Q4 remains the decision on the line 114 split. The old Q2 fit defect is gone. |
| F-SCR2-10 | Still open | T1–T15 cover the requested cut, identity, placement and fault families. T4–T5, T11 and T15 still inherit the three specification conflicts below. The new kernel witnesses remain D4 work. |

## Ratification blockers

### F-SCR3-01 · High · Capacity owner · §5 and T15

Capacity r6 line 189 sets a 288 MiB qualification high water. Line 193 applies it to an admitted fixture and requires a transient-peak observer. Q8 uses peaks through the longest checkpoint and largest statement. Under r3's ceiling rules, an over-ceiling sample or a peak above the full line through stop fails qualification. A 300 MiB transient between 280 MiB samples can satisfy those rules and violate Q8. Calling the measured obligations unchanged leaves both outcomes in force. The verifier row has the same split. The Gate C requirements in line 197 and Q8 still apply to Gate C.

The arithmetic works. Lines 106–108 sum to 2,688 MiB and 93,536 inodes. Lines 109–111 sum to 2,816 MiB and 95,072 inodes. For the anchor, 288 MiB and 384 entries leave nominal margins of 96 MiB and 128 inodes inside 384 MiB and 512 inodes. For the verifier, 384 MiB and 1,536 entries leave 128 MiB and 512 inodes inside 512 MiB and 2,048 inodes. These are margins from the thresholds. A first crossing at 320 MiB leaves 64 MiB to the anchor WAL line and already fails the sampled criterion. The 64 MiB pacing allowance in lines 189–191 is inside the planned 288 MiB peak.

**Repair.** Replace the applicable Q8 peak clause explicitly for both clusters, with a conforming reading of lines 189 and 193. State which transient peaks must meet the three-quarter ceiling and when any through-stop allowance starts. Cover missed transients, ordinary shutdown and failed stop. State the same accounting basis for samples and peaks. Count the WAL directories, regular and temporary files and archive-status contents once in the inode charge. Specify how the observer accounts for allocated blocks and any still-charged unlinked WAL inode. The committed sampler counts allocated blocks for named WAL files only (`gateb_b3_capacity.py:93–127`). It needs a successor witness. Preserve the verifier's structural metadata ledger and the Gate C rule.

Line 230 supports hard guards on the two whole PostgreSQL trees. The adopted line 232 keeps independent writers isolated and the adopted line 228 requires physical and project fit. Make the containment claim in §5 lines 100 and 106 conditional on that physical proof. An anchor overrun can reduce free space at the shared mount root. Separate quotas prevent it consuming another project's quota headroom. Adequate physical fit protects the other admitted writers. Preserve line 234's fence, positive drain and stopped-state evidence, charged residue and separate recovery authority. A sampled crossing gives no guarantee that shutdown can finish normally.

### F-SCR3-02 · High · Owner tool and reader · §§6.2, 7.2, 8, 9.3–9.4 and T4–T5

§8 requires `Q_GETQUOTA` in the shared setup-root checker. Teardown calls it before readiness withdrawal. `authorize` and `activate` call it through `first_scope` (`upms-luks.sh:1872–1892, 2072–2079`). §9.4 and D-B0d-3(i) reserve privileged reads to setup and open. A clean enrollment can either make the forbidden read or fail the required check. Root execution supplies capability. It supplies no new authority.

The literal read list also omits directory enumeration for §7.2 and ordinary verified reads of the public record. `status` can enter existing owner-history reconciliation at `upms-luks.sh:579–580, 691–722`. Owner-tool r4 §4 carries that route. A command-wide no-write condition conflicts with it.

**Repair.** Keep the checker predicates and bind the permitted observation for each consumer. Use verified project-view limits and exact root-only usage under exclusion for enrollment and teardown, or obtain explicit authority for a different observation. Hold a nondiscriminating view. Specify the read list for scope observation. Include pinned enumeration and bounded verified file reads. Preserve the existing history reconciliation where authorized. A scratch roll-forward at S4–S7 remains restricted to authorized `setup` and `open`. Keep the existing policy incident route and apply the v2 check before an enrollment effect. Test `status`, `authorize`, `activate` and teardown through their actual call paths.

### F-SCR3-03 · High · B-0d and B-3 D4 · §§10.1–10.2, 11.1–11.2 and T11

Birth at the data-directory pin with `-D .` is feasible. PostgreSQL resolves startup configuration paths before the postmaster changes to the same data directory. The bound `-C data_directory` probe exits before that change. The defect is in the proposed comparison. §11.2 opens every operand component with `O_DIRECTORY`. The final component of `postgresql.conf` and `pg_hba.conf` is a regular file. A valid launch fails before birth. §10.1 also describes each table child as a launch pin even though children are provisioned on demand and a diagnostic child is a held regular-file destination. [PostgreSQL 16.15 path selection](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/utils/misc/guc.c#L1638-L1784), [PostgreSQL 16.15 probe and startup](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/postmaster/postmaster.c#L815-L865)

**Repair.** Bind the closed set of permitted descendant identities and require the pins used by each operation when those targets exist. Walk directory components from the held cwd. Verify regular-file leaves through their held parents with a type-appropriate no-follow check. Use the existing HBA identity check at `gateb_b3_workload.py:274–298`. Keep the parser invocation distinct from the postmaster invocation. Its current `-C data_directory` route need not depend on a sidecar created by a later postmaster launch (`gateb_b3_helper.py:235–243`, `gateb_b3_workload.py:365–384`). Keep the socket chain and peer checks for the connected routes. T11 needs reachable file, directory and probe controls.

## Owner decision readiness

- **Q1 and Q2.** Keep the one-cap direction and the closed residue path. Line 115 remains charged in the physical proof. An earlier verifier entry earns no fresh admission or cleanup credit. Ratify the corrected WAL rule after delta review.
- **Q3.** Ready for a decision. Recommend yes to the narrowed hold. Keep lines 112–113 physically charged. A new scratch writer needs a scoped sink, actual-writer trace and failure path before admission.
- **Q4.** Ready in principle as a split of 64 MiB and 1,024 inodes. The socket namespace totals 13 inodes including the root. Four directory blocks, three HBA blocks and three lock blocks total 40 KiB on the stated geometry. Exclusive directory creation and one postmaster per directory support the count. The hard project limit gives protection before writes. T15 must verify actual allocated charges and failure residue. The 4 MiB / 24-inode sink admits no temp writer. The package still needs a lawful operand check before the split can govern launch. [PostgreSQL 16.15 socket lock creation](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/utils/init/miscinit.c#L1330-L1405), [PostgreSQL 16.15 socket binding](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/libpq/pqcomm.c#L541-L570)
- **Fail-closed consequences.** A surviving socket or other special inode blocks adoption of that ready scratch generation. A presence or attribution failure grants no removal. A crash during provisioning before durable S4 holds while the mapping is present. Later-boot `restart` requires verified absence. An interrupted opening with verified current-boot absence uses the distinct `abandoned-open` row. Pending close has priority. Copy disposition is separate. These consequences are sound with those conditions.

The scope-root deduction is explicit and charged once. Verify totals are 6,784 MiB and 205,632 scoped inodes, and 7,552 MiB and 239,680 inodes physically with the held lines and reserve. The root charge reduces available writer headroom inside each cap. D4 owns the actual independent fit proof. It also owns the durability witnesses at each sync and at the existing `boot-settled` cut before the marker. Keep the v2 join, full adoption walk, readback, table-driven caller rebindings, launch and stop evidence, and exact failure witnesses in D4. Installed setup/open, SC-R5-INIT, full verifier restore and READER stay held.

## Review envelope

Material findings are the two carried challenges and F-SCR3-01 through F-SCR3-03. Read-only workspace tools checked hashes, arithmetic, committed authority and producer/consumer paths. Upstream source reads checked the PostgreSQL and ext4 premises. No agents were launched. Materiality was a changed qualification outcome, publication authority, pre-effect isolation or an unreachable permitted route.

The review used the reported F-RB1-01 fixture result in Claude's B1 review, lines 82–90, for dependency provenance. It examined the statement and pinned call path. It did not inspect raw runs, requalify B1 or round A, examine installed state, measure ext4 or PostgreSQL behavior, execute crash cuts, or assess Gate C qualification. This is evidence for text review only. There is no new realized product result or operational gate witness.

One current text candidate was evaluated. The two predecessor texts served as closure baselines in the r1 → r2 → r3 lineage. Q1's two historical paper options were traced to the owner's one-cap choice. The criteria were authority, realizability and bounded fault containment. No code, workload or parameter variants ran. No successor was selected from observed results.
