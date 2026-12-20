# UPMS Gate B R13 scratch scope amendment r2 · Sol delta review

## SERIOUS CHALLENGES

**SC-B1-1 remains open.** Route to the R13 and B-3 D4 owners. The ratified direct-root sidecar and launch placement leaves writers at project 0 when PREPARE uses a non-inheriting mount root. The two-level layout can resolve that conflict. It requires a coherent successor and owner ratification. R13 r7 as a whole is reviewed baseline. Retain the existing quota-backed scratch and installed holds. The evidence here does not reopen contract 0.42.

**F-SCR1-01 remains an owner question.** Route to the capacity owner. Line 107 survived the adopted line 228 and 232 errata. It assigns anchor WAL 384 MiB and 512 inodes and specifies a hard quota. Lines 193 and 230 and Q8 allow a competing reading of that guarantee. With space available in the cluster project, WAL can exceed its own line between samples. A 288 MiB sampled ceiling supplies neither a kernel stop nor an inode guard. Q1(a) needs an explicit owner-ratified capacity erratum. Q1(b) needs the work in F-SCR2-08.

## Verdict

**NO-PASS.** SSDP 7.2.1. Sol independently reviewed the Claude-written r2 dated 20 December 2026. Subject SHA-256 is `4b239f12845b2647c6d51ac625e930dc3b78570c8cdeae185929e06c6f968ecc`. W is pinned to `afce68bd143d553d4c81aaf4eb5453944f2dc4f5`. All 25 r1 binding rows and 12 additional r2 rows match. W reads used committed blobs. Line references below identify those bytes.

## r1 closure

| Finding | Status | Basis |
|---|---|---|
| F-SCR1-01 | Owner question | Q1 now presents the guarantee change openly. The capacity decision is pending. Q1(b) also has a path-authority conflict. |
| F-SCR1-02 | Still open | §5.2 removes resumed quota writes and covers fresh setup and boot open. Publication authority, durability cuts and exact exits still need repair. See F-SCR2-01. |
| F-SCR1-03 | Still open | T7 and T15 specify a conservative scratch adoption hold for unsupported inodes. The normative adoption path at §§5.2 and 6.2 checks scope roots only. See F-SCR2-02. |
| F-SCR1-04 | Closed | §§1–2 retract accepted-current status for all of R13 r7 and identify the clauses proposed for incorporation. The B-3 and sidecar carry sources and staging manifest match. The helper delta still needs a successor code binding. |
| F-SCR1-05 | Still open | §§3 and 9 preserve the basename and add scoped discovery and ancestor/descendant conflict checks. The owner-side setup/teardown scan and archive writer entry still need successor bindings. See F-SCR2-05 and F-SCR2-06. |
| F-SCR1-06 | Still open | §7 preserves the allocation locks. §8.1 distinguishes birth and running cwd. Its temp rule is contradictory. The ratified launch contract still needs an exact operand and caller binding. See F-SCR2-03 and F-SCR2-04. |
| F-SCR1-07 | Still open | Real descriptors, same-generation identity, v1 refusal and separate physical/project fit are sound directions. The v2 contract, exact read set and readiness boundary need repair. See F-SCR2-07. |
| F-SCR1-08 | Owner question | The Q2 numerical conditions and §10 serialization hold are present. Q2 still needs a lawful co-residence trajectory. The Q3 trace supports deferral if the hold is limited to independent unplaced scratch writers. See F-SCR2-06 and F-SCR2-09. |
| F-SCR1-09 | Closed | §8.2 derives the address from the held allocation pin and rechecks the visible chain. The carried B-3 check limits the complete socket pathname to 107 encoded bytes. The fixed paths are 59 bytes at port 65535. The separate lock pathname is 64 bytes. T12 must measure the complete address on both routes. |
| F-SCR1-10 | Still open | §13 adds causal negatives, mutants and kernel-backed tests. Several tests still lack reachable controls or precise cuts. See F-SCR2-10. |

## New findings

### F-SCR2-01 · High · Owner-tool and R13 · §§5.1–5.2, §§12–13

The no-resume reading is within owner-tool r4 §2 lines 47 and 55. An otherwise usable current-boot mapper and mount with missing or unproved scope evidence is an identified incomplete prefix. D2 r2 §B7.4 line 78 already holds that case. A proved complete set still rolls forward at the existing lawful publication edge. The scratch owner decision should bind this classifier. It needs no separate D2 or owner-tool amendment for the fail-closed reading. Refusing an otherwise exact lawful prefix would require a different decision.

The first replay row includes `status` and directs continuation from step 4 or 5. Owner-tool r4 §4 permits status to verify readiness and perform existing owner-history reconciliation. It grants no open or readiness publication. Step 3 sync is also ambiguous. A private record can survive before durable directory, inode and quota metadata. W currently syncs the mounted filesystem path and mapper at the generation-publication edge (owner tool lines 1767–1775). The new durable scope claim comes earlier.

Bind durable order and readback for scope metadata and quota state, the private scope record, generation publication, the public record and readiness. Put namespace and quota durability before the private record can certify a complete set. Define the cuts on both sides of those syncs. Restrict roll-forward to authorized setup/open. Status reports absent or held for an unpublished prefix even when its private rows verify. Preserve interrupted-close priority, current-boot absence for an interrupted opening only, and earlier-boot absence for restart accounting. State that the missing-rows case applies to a present generation under verification. Keep F-RB1-01 repair as a dependency. The pinned preflight at lines 981–1010 still has the earlier-boot exposure defect identified by Claude.

### F-SCR2-02 · High · Owner-tool and R13 · §§5.2, 6.2 and T7

A valid scope root can contain an allowed sidecar directory with a surviving pathname socket. The replay rule refers only to §6.2. That section checks the root and leaves descendant attribution unspecified. T7's hold cannot supply that rule. A live writer's ordinary sidecar inventory and owner adoption have different predicates.

Add an explicit scratch-only, pinned adoption walk before replay or adopted readiness. Check project identity, directory inheritance and descriptor mount continuity. Reconcile link counts, resident charges and unexplained reservations under the owner exclusions. Hold on a socket, unsupported alias or other special inode without an approved attribution proof. Keep the ordinary launch and inventory sidecar checks. Keep the instance F-RB1-06 disposition separate.

### F-SCR2-03 · High · B-3 launch and capacity · §§4.1, 8.1, Q4

From `scope-anchor`, `../../scope-tmp` reaches the allocation's sibling namespace. From `scope-anchor/anchor-data`, it reaches the intended pin. The verifier row has the same geometry. The mandatory birth-time comparison fails for both postmasters. PostgreSQL changes cwd during startup. The proposed supervisor `gettempdir` check can also create and unlink a test file before it returns a directory. A denied first choice can make CPython probe a fallback before the comparison. The check therefore introduces a write the text assumes absent. [PostgreSQL 16.15 startup](https://github.com/postgres/postgres/blob/REL_16_15/src/backend/postmaster/postmaster.c#L843-L866), [CPython 3.12 tempfile](https://github.com/python/cpython/blob/v3.12.0/Lib/tempfile.py#L144-L209)

Specify which cwd applies at each use. Prove a consumer uses the path only after the verified cwd transition, change the held birth cwd and rederive every operand, or prove the relevant consumer does not need the sink. Use a read-only descriptor comparison in the supervisor. Any authorized probe needs a named writer, bounded namespace, failure-residue rule and through-stop accounting. Keep PostgreSQL's internal executor spill in its existing cluster project and capacity line.

### F-SCR2-04 · High · B-0d and B-3 · §§7, 8.1–8.2

B-0d r8 §5 lines 103–111 already commissions the new pin producer, launcher and glue rebindings and revised R13 interface. A separate B-0d revision is unnecessary if the scratch decision explicitly binds descendant operands as subpaths of their original roles and preserves retained Rule 2. Section 5 is a rebind commission. The retained Rule 2 and r3 mechanism still govern path derivation and first access.

Have the owner bind §7 as that rule's exact scratch specialization. Derive each operand from a reachable role and its verified descendant. Keep the original canonical allocation pin and lock, held cwd, last-use census and post-launch first-access check. Rebind every touched caller, witness and manifest row, including the endpoint constructor's direct-parent check at `gateb_b3_workload.py:224–237`. Define exact operands for configuration probes and distinguish connected restore from selection streaming. Carry the socket chain checks to in-process libpq connections as well as child birth. A change to the retained lock, lifetime, mount or first-access rules needs B-0d owner text.

### F-SCR2-05 · High · Owner-tool/R13 · §§3, 4.2, 7 and 9

The authorized disposable setup path creates names that the owner-side checker rejects. At W, `check_setup_roots` expects only `lost+found` on scratch (`ops-draft/upms-luks.sh:1976–2019`). Merely whitelisting the new names would allow a named scope with retained children to pass that level. Teardown consumes this check before withdrawing readiness and deleting backing files.

Bind the equivalent setup/teardown checker at the original authority boundary. Verify exact scope identities and empty setup-only contents through held pins. Hold on nonce, unexpected content, missing or unknown scope, or retained copy. Preserve the enrolled and post-seal gates. Exercise a disposable positive and a populated-scope refusal before any teardown effect. Include the scope descriptors in the existing close and last-use accounting.

### F-SCR2-06 · High · B-3 and R13 · §§8.3, 10 and Q3

The narrow Q3 trace is supported. Capacity r6 lines 133–151 charge the sealed key part and framed log in line 117. W writes the compressed intermediate and extracted parts through the selection descriptor (`archive.py:1078–1136`). Reopened reads check their digests. Unwrapped keys and log verification stay in process (`archive.py:735–755, 1333–1336`). Restored SQL data, including wrapped-key rows, consumes the anchor cluster's lines. The held image-restore publisher and any independent scratch key/log copy still need placement.

Section 10's blanket rule can also bar assigned writers and independent operations outside verification scratch. Section 8.3 moves `prepare_selection`, while `archive.validate` still requires the direct-root workdir at lines 1068–1075. Bind the archive entry, returned path, downstream consumers and actual directory descriptor to the scoped selection. Limit the Q3 hold to independently unplaced scratch sinks for lines 112–113 and other unassigned scratch writes. Keep both physical lines and require an actual-writer and failure-path check. Keep separate serialization or narrower writer budgets for spool and diagnostics before their admission.

### F-SCR2-07 · High · Storage producer and readers · §§6–7, 12

Section 6.3's exclusive call list cannot produce the mandatory inode-generation or mount-ID witnesses in §6.2. At W the generation witness uses `FS_IOC_GETVERSION` (`gateb_host.py:623–634`). Linux raw `statfs` does not supply `f_favail`. The current held-descriptor `fstatvfs` interface does. A valid v2 record also needs a precise distinction between provisioning charge and fresh headroom. [Linux 6.8 ext4 inode-generation read](https://github.com/torvalds/linux/blob/v6.8/fs/ext4/ioctl.c#L1165-L1169), [Linux statvfs interface](https://www.man7.org/linux/man-pages/man3/statvfs.3.html)

Bind the canonical v2 field grammar and units, strict order and exact cardinality, and the private-to-public generation and record join. Retain strict v1 refusal. Classify an absent record as unproved for the new quota-backed path. Preserve genuine legacy and restricted POLICY/disposition behavior at their own boundaries. Permit the existing read-only topology, descriptor mount-ID and inode-generation producers. Use held-descriptor `fstatvfs` with the discriminating project-view proof. Keep privileged quota reads limited to setup/open and follow the owner-bound fallback for a nondiscriminating view. Test the owner `status`, `authorize` and `activate` consumers as well as PREPARE and actual launch.

### F-SCR2-08 · High · Capacity, contract and B-3 owners · Q1(b)

PostgreSQL 16.15 requires an absolute `--waldir` argument and creates a `pg_wal` symlink. The 19 December exception permits absolute socket operands only. W22b rejects a WAL link. T7 also holds on it. The hypothetical scope in §4.1 has no complete legal root, link, cleanup or verifier counterpart specification. [PostgreSQL 16.15 initdb](https://github.com/postgres/postgres/blob/REL_16_15/src/bin/initdb/initdb.c#L2745-L2810)

Present Q1(b) as a return to design. It needs a reviewed relative-path-compatible mechanism or owner amendment to the path contract. Bind the namespace, link attribution, protected cleanup and current-inode proofs. State which WAL guarantee applies to the verifier in either choice. Preserve the measured qualification obligations regardless of the kernel guard choice.

### F-SCR2-09 · High · Capacity and R13/B-3 · §§4.1, 8.3 and Q2–Q4

The 60 MiB and 4 MiB split preserves 64 MiB. The inode split preserves 1,024. The verify totals remain 6,912 MiB and 206,656 inodes for scoped lines, and 7,552 MiB and 239,680 physically with lines 112–113 and the reserve. The numbers are planning checks. Section 8.3 omits the scope root from its 12-inode illustration and reduces line 114 to socket children. That line also names controls and registrations. An inventory check can detect an extra write after it happens. It does not enforce independent writer headroom before the effect as the adopted line 232 erratum requires.

Name each control, registration, sidecar and temp producer and its live and failed output. Bound file growth, overlap, replacements, namespace and stop tails or explicitly hold a producer. Debit each scope root once inside its hard limit. Justify the 60/4 split from the resulting bounds. For Q2, bind a legal earlier-attempt survivor and an exact fresh admission with the old tree positively immutable. Allocate the scope root's overhead within the 2,816 MiB / 95,072 fresh envelope or make an explicit deduction. A full fresh writer plus full residue and a separately charged scope root cannot fit the cap. Give no co-residence credit before that proof.

### F-SCR2-10 · High · D4 evidence · T1–T15

T1's blanket later-cut replay claim conflicts with pending-close, status and torn or inconsistent publication cases. T3 combines per-quota-effect policy injection with an earlier-boot preflight incident. That incident happens before those effects. T7 cannot establish the missing adoption rule. T11 currently has no passing scratch postmaster control under §8.1. T13's positive lacks a lawful co-residence trajectory.

Split T1/T2 by command, publication edge, and exact durable outcome. Split T3 into a preflight reboot witness and same-boot cuts before each quota effect. Extend T4–T7 to malformed and missing records, the exact read allowlist, adoption and the readiness-independent policy branch. Extend T8–T10 to the owner teardown scan and actual archive workdir/descriptor join. For T11–T12 test the real operand at its use cwd, fallback-free temp behavior, config/socket replacement, in-process connections, and the full generated socket name at 107 and 108 encoded bytes. T13 needs a legal producer trajectory or remains held. T14 must preserve the fence and prove positive drain and stopped state wherever an admitted failure requires them. Keep T15 separate. Measure actual project and physical observations and cross-scope isolation. A fixture double cannot qualify kernel behavior or crash durability.

## Owner decision readiness

- **Q1.** Option (a) is a capacity erratum requiring owner ratification. It is a reasonable preference if the owner accepts the loss of a WAL-specific kernel stop. It needs block and inode sub-budgets, bounded overshoot through stop, and the retained 288 MiB qualification ceiling. The claim of equal protection applies at the enclosing allocation budget. A guarded WAL subtree has materially different fault containment. Option (b)'s cost is understated.
- **Q2.** The numerical split is reasonable as a conditional design. Keep the co-residence path closed until the exact lawful trajectory and independent headroom are bound. A new ordinal alone confers no authority.
- **Q3.** Agree with holding independent unplaced scratch writers after the scope of that rule is corrected. Retain lines 112–113 in the physical proof. The current archive selection trace is sufficient for placement only.
- **Q4.** A dedicated bounded temp sink is reasonable in principle. The numbers conserve line 114. A yes recommendation needs the cwd and writer-budget repairs first.

The owner can decide the intended WAL guarantee now. The r2 text is unsuitable for package ratification. Return an exact revised clause set, decision record and test plan for delta review. Keep SC-B1-1, installed setup/open, SC-R5-INIT, full verifier restore and READER at their existing holds.

## Review envelope

The material findings are the two carried challenges and F-SCR2-01 through F-SCR2-10. No agents were launched. Read-only tools verified hashes and committed sources, traced callers, and checked arithmetic and path resolution. The B1 review's reported policy counterexample informed F-SCR2-01. The local committed workplan review, decision and findings records contained SC-B1-1 and the earlier-boot and incomplete-prefix concerns. The B1 counterexample is attributed to Claude's B1 review, lines 82–90, on the B1 candidate against parent `7bac3ef`. D2 r2 §B7.4 and the B-0d carry preserve the incomplete-prefix hold. No native issue or external review system was consulted.

This file is text-review evidence for an owner decision. The review examined r2, the r1 findings, committed authority and reader/writer paths, selected upstream source, and the reported B1 counterexample. It produced no operational result and supplies no qualification witness. Raw B1 runs, installed host state, mounted ext4 behavior, crash durability, PostgreSQL workloads, cleanup and Gate C remain outside the envelope. Materiality was a change in authority, first effect, recoverable accounting, enforced fit or detection of a missing guard.

One current amendment candidate was evaluated. The r1 review supplied historical comparison. The paper comparison covered two choices for each of Q1–Q4. The criteria were conformance to bound authority, realizability, attributable recovery and independent writer fit. Claude's r2 follows r1 and replaces r1's prefix resume and shared temp placement after review. This review ran zero executable, workload or parameter variants and selected no successor from results. It used no held-out data.
