# UPMS Slice 1a-core Increment 16b Review (Claude)

## 1. Reviewer, harness, date

- **Family and model:** Anthropic Claude, Opus 5.5 (`claude-opus-5-5`). This review comes from outside the author's family: GPT-6.2 Sol (OpenAI) wrote the implementation.
- **Harness:** Claude Code (Agent SDK), as a subagent. Read-only: I used only file reads, grep, `sha256sum` and read-only `git` (`log`, `diff`, `status`). I ran no tests, no compilers, no PostgreSQL and no mutants. I launched no agents. I did not read `UPMS_Slice_1a_Core_Increment_16b_Astra_Review.md`.
  - One search glob over `workplans/active/*Review*.md` was refused by the harness's permission classifier before it ran. I did not retry it in any form. That glob would also have matched the Astra review I must not read. I then searched only the named files listed in §7.
- **Governing protocol:** SSDP 7.2.1. No `protocol_version` is assigned, and `AGENTS.md` names 7.2.1.
- **Date:** 24 November 2026.
- **Subject:** `.dev/wt16b`, branch `upms-increment-16b`, `8e05a79..ea7fa9b` (`dddff56` is the build, `ea7fa9b` the X23 fixture fix).

## 2. Files and hashes checked

- **Review request:** `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b.md` `306cc6c6e803eee91820453e94664294feb1c9494145610a663b9f7150530df6`. It matches.
- **Package:** all 60 files in the request's §3 table match the listed SHA-256 exactly:
- `AGENTS.md` `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744`
- `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8`
- `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b`
- `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3`
- `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc`
- `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df`
- `workplans/active/UPMS_Owner_Questions_13_2026-11-24.md` `6ed2e5d1f3c56090cc888a3f4201d4385ce14356d3ea9527d1405700b8c17279`
- `.dev/runs/s16b/brief.md` `4e83ac87ee0eed42d1cbc106f0117534c0a4c8548626ce26d966cf71998caa7f`
- `.dev/runs/s16b/report.md` `b15e3becaec20a9d9306422da89e441dc960ee6a4442b4eef5ae2a29718f7803`
- `.dev/runs/s16bf1/brief.md` `7094451a144f9ecb30185dd7d83a0fb796326c40b3f5e4fb9a329e55b16567eb`
- `.dev/runs/s16bf1/report.md` `d487d3dfcc3a58b9066f22b7e7f72ebb9bda74aebdfb1ce803c82bdbc5bbba0a`
- `.dev/wip/c16b/inplace.py` `4b9037902628d99807e30e74ff5a53a89af67283400de7a55afe0b2d3047236d`
- `.dev/wip/c14s/mutdriver.py` `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b`
- `.dev/wt16b/src/upms/README.md` `fe835f0d975d0b769c0652749534ea4c706ffaa652e2eb2a83493bed55aadd8a`
- `.dev/wt16b/src/upms/_hostcheck_tool.py` `2abb5be648bfbfbf7e1ed512c3cd3b8acae05e514b992ec6027d72e2386a5c18`
- `.dev/wt16b/src/upms/archive.py` `94c98a97b680dd4395be0485827e77922ba02da90775d5348ff51173df807a43`
- `.dev/wt16b/src/upms/archive_ops.py` `ef2d381345057a2bb071927cb6063c5a02f8b7354eb6a567fdabc6c6985dfc15`
- `.dev/wt16b/src/upms/authz.py` `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc`
- `.dev/wt16b/src/upms/backup.py` `cf54275be2e8d29a74b2d6836ee86cf5e4b6f71459ca623afefa0994fbb06274`
- `.dev/wt16b/src/upms/backup_worker.py` `9d7fb501674decb8a3b37fb8a5d618e6bce268dc0098cf43508d4e673f7a1d47`
- `.dev/wt16b/src/upms/capture.py` `ee548eda6e88f4190bd13ce1dc621a99da12347534a36ca19f36daaae2f3bc3a`
- `.dev/wt16b/src/upms/cli.py` `cc19f6b8ccc14ac5825afb7a76d98779c78f642a3bbf5dc91b56e7f042773575`
- `.dev/wt16b/src/upms/client.py` `a90c946c4459bcc0ad0fab3034f3459d3fb87555090c00c2f9a23889bea9674b`
- `.dev/wt16b/src/upms/committer.py` `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276`
- `.dev/wt16b/src/upms/config.py` `fd5d24b8a9b1762b05f1a1e7b9a3dfc1bf92f8ebd310e6b5881e3bb59c6b195c`
- `.dev/wt16b/src/upms/coordination.py` `8f81a918e70f00194d1e6a4f90051bbf92c1043a332c4734fd987c6996d7bf9d`
- `.dev/wt16b/src/upms/daemon.py` `00a8bf16b1e4ff01bd8808330d7f9a910f5ec88d9356f9a350e5c833f1512a88`
- `.dev/wt16b/src/upms/deletion.py` `7ea13500cd0e53652932838937ebfc95e0bd6727992d7454ec6e747a8767b83e`
- `.dev/wt16b/src/upms/egress.py` `ba4d5266aa371e17fef7ab92d4137e9604319650f9983da6459a9f4b976f06c1`
- `.dev/wt16b/src/upms/errors.py` `f9a8d7c3c373a240ce2f70a2037eed245d1abd59c77b495673bccb6821e0295d`
- `.dev/wt16b/src/upms/graph.py` `798e882c08d310cfd9069230ea5a04415a8b3313341c64631745b4462a48581f`
- `.dev/wt16b/src/upms/history.py` `60c83567bd600fb002ec1e97f09e0f37f3dafa96083c71ad77465f80da35ba0a`
- `.dev/wt16b/src/upms/hostcheck.py` `5984d6fe12be850a9c5d38f83cd3c27025de0ae9aff158fce11cc63db6cf74a3`
- `.dev/wt16b/src/upms/index_jobs.py` `8eac7aa360528006fe3e10edd96f19f8e5de36a20aa2b331c6dc03797a45eb03`
- `.dev/wt16b/src/upms/process.py` `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0`
- `.dev/wt16b/src/upms/protocol.py` `7e6e7ccea4c5b5314be59ae95c75f8a13a346e742cefd03b857a2314016d2585`
- `.dev/wt16b/src/upms/reads.py` `f216c0b6aa96b12bafd50f7c5d133309b5449aea73a256339bedffaa820fe624`
- `.dev/wt16b/src/upms/release.py` `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7`
- `.dev/wt16b/src/upms/rendering.py` `311370f89f3613bfe1014c67595c2ead299ca55958efec115c62defe4b747003`
- `.dev/wt16b/src/upms/replica_backup.py` `80931975ee5d320f5ac453e9c113358f24c56f56b57373fe27af3594a63ddd59`
- `.dev/wt16b/src/upms/resources.py` `b4eb8d940f6759b13859a15784b5a57f18e091c62a94c5941c41f75774d5c743`
- `.dev/wt16b/src/upms/worker.py` `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef`
- `.dev/wt16b/tests/README.md` `ed3819326e12387e14c6e3dd1b7f6e3afa0f685709e16f16fe5f0703c5174328`
- `.dev/wt16b/tests/review_mutants.py` `b32772585023dfd14212611e594b3a2be234a93acea987e222c695461dd3a064`
- `.dev/wt16b/tests/test_deletion.py` `f8f0f26f578a5ecf8fd5ea892144270d763acf814cd36ad82422e63e26b1f030`
- `.dev/wt16b/tests/test_increment16b.py` `f30545a834a6cad074295f6ffa542af6583a9c4ba4d434b8c48afa1621295f3b`
- `.dev/wt16b/tests/test_increment16b_db.py` `c23d5d72af40c6d5749ab728e89e29d05c699af5b9bd9674a3e8221f0804a852`
- `.dev/wt16b/tests/test_index.py` `713fa1d352f0e4b86a7ff9f4888ee3cf581fce92ee97b22845c13085ab84edab`
- `.dev/wt16b/tests/test_restore_assembly.py` `a09a70b361494d517ddd87daef83d09390679f0354b0dbc1a83bd762baa74079`
- `.dev/wt16b/tools/egress/README.md` `afb849520b7369046edbfaaeb25894d16c5fc252041eff6f261a32b91f4f7d4c`
- `.dev/wt16b/tools/egress/endpoints.bpf.c` `f24bbaf2c80be530ed06bf129bf90b9b5c7d1fbb885e674f407054a680c51977`
- `.dev/wt16b/tools/egress/guard.c` `45c81528cfbd38441eddd1f7747873a20ac1f96ec89557d3f35190ea1e8daa92`
- `.dev/wt16b/tools/hostcheck/README.md` `5ca3debc726ff2d62515b33bfea7aedfb02900f64bfef0097f80d737e5485485`
- `.dev/wt16b/tools/hostcheck/mutants.py` `ba393d02e24d534ff1d81a56aeb0849e0a8c7cf5323bd88b13bb9dcf1070ca3f`
- `.dev/wt16b/tools/hostcheck/test_upms_hostcheck.py` `c7689b8a9a47c360f8677b934ce02d6e4d810404c6b5cdc4dfebc4e44caf96e8`
- `.dev/wt16b/tools/hostcheck/upms_hostcheck.py` `2abb5be648bfbfbf7e1ed512c3cd3b8acae05e514b992ec6027d72e2386a5c18`
- `.dev/wt16b/src/upms/purge.py` `494f92c56d8af9b9a61ff90ec48c753a021a6e8e75e3a5fc938f3fe3db5fcff7`
- `.dev/wt16b/src/upms/lifecycle.py` `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5`
- `.dev/wt16b/src/upms/overview.py` `12194c627db8a51aa180ffff8b842128b4da112b80b25d8deeb0df9f001e1546`
- `.dev/wt16b/tests/base.py` `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a`

**Other authority read for reconstruction (not in the hash table):**
- annex 6.28 R15 (`UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md`), the "processing sweep share" row;
- D2 1.11 §8 (`UPMS_Retrieval_Method_D2_Candidate_1_11.md`);
- the D4/evidence/profile ratification record of 20 November 2026, for the status of the profile's "Proposed" rows.

## 3. SERIOUS CHALLENGES

**I raise no new SERIOUS CHALLENGE.**

### SC-I16B-01 (X6 age-sweep time): not sustained as a SERIOUS CHALLENGE

**Disposition:** a D4-delegated scheduling obligation plus an evidence-measurement clarification. It is carried as a limit: X6 cannot be realized at 16b.

Reasons:
- **The authority is realizable as written.** D4 §16 asks for at least 20% of processing capacity for the age sweep. X6 measures that in worker-seconds per 10-minute window, under "sustained higher-priority capture and indexing". D4 §23 delegates both "worker scheduling" and "the segment-size rule" to D4. A design with bounded work units (D4 §12.7 already requires bounded segments for purge) and a reserved lane meets the requirement. So does the lane split as built: the sweep and ordinary lanes take different (scope, tier) jobs (`index_jobs.py` `lane()`), and the worker lock is per (scope, tier). An ordinary whole-prefix rebuild therefore does not hold the sweep's lock. Long sweep rebuilds are the sweep's own worker-seconds. Sol's counterexample is a possibility; it is not shown to occur under this build or under the X6 stimulus.
- **The one genuine tension is between X6 and purge.** X6 says "barriers and purge keep priority". The implementation refuses `index_begin` on a scope with a purge pending (`index_jobs.py:347-351`). A purge occupying the single pilot scope for a whole window would therefore give the sweep 0% in that window. That refusal is a D4 implementation choice: D4 §12.7 gives purge priority, not exclusive use of a scope. The evidence owner should still state what X6 counts when purge is active (excluded from capacity, or excused) and whether lock-wait time counts. That clarification goes to the evidence owner; it is not a D3 defect.
- **What makes X6 unrealizable at 16b is scope.** D2 1.11 §8 says tier 0 (the lexical index and rule-based extractors) "runs on every committed span". The reserved sweep is the lowest queue class for the deeper tiers (embeddings at tier 1). The 16b "sweep lane" runs over E1/E2, which are tier 0, so it is a placeholder. X6's subject arrives with 10b.
- **Recommendation:** keep X6 open for 16c, define the scheduling unit and the accounting in a D4 reading, and ask the evidence owner for the measurement rule.

### SC-I16B-02 (large deletion manifests): not sustained as a SERIOUS CHALLENGE to accepted authority

**Disposition:** a pre-existing D4 implementation limit, carried as finding F-I16B-C04. It is not a blocker for 16b; it is a blocker for whole-scope deletion at the corpus envelope before BULK-1, X5 and T84 close.

Reasons:
- **The 1 MiB bound is the implementation's, not D4's.** It is `recovery_log.MAX_ENTRY_BYTES = 1 << 20`, enforced at `deletion.py:559` and present since `f3f68d1` (14a). D4 §14.1 requires the `deletion_barrier` and `deletion_schedule` entries to carry "target unit identities" and sets no entry size. Serialization is D4-delegated. The contract is realizable with a larger per-kind bound (about 40 MB of identities at the 1-million-record envelope) or a chained representation.
- **A chained representation needs a D4 reading.** D4 §14.2 says each decision decides "exactly one operation entry", so splitting one barrier across several entries has to be specified by the D4 owner. Raising the bound for deletion kinds does not; it stays within delegated space, subject to the 5 s off-site copy deadline.
- **I-141's private-effect question:** see F-I16B-C05. A constant, content-free statement resolves it without any private-dependent signal. It needs no change to authority.

## 4. Findings

Severity scale: Medium means repair or bound before the cases it touches close (16c, or 20 for qualification). Low means repair or record. **None is a blocker within 16b's stated scope.**

### F-I16B-C01 · Medium (scaling and priority; introduced in 16b; stated as a limit, since the counterexample is an estimate, not a measurement)

**Location:**
- `archive.py:266-277` (`tree_size`) via `resources.py:22-40`;
- called at `capture.py:598` (pre-check), `capture.py:673` (staging, under `Disk.lock`) and `capture.py:694` (inside `apply`, under the committer's `_commit_lock`, `committer.py:487`);
- also `coordination.py:523` (in-transaction), `index_jobs.py:352` (inside `begin`'s committer transaction), `index_jobs.py:458`, the 1 s monitor (`daemon.py` `_monitor_disk`) and `op_status`.

**Problem:** every admission check walks the whole data directory and calls `lstat` on every file. That covers the PostgreSQL cluster (`cfg.pg_data` is under `data_dir`) and one object per unit in 256 shards (`objectstore.py:173`).

**Counterexample (estimate):**
- At the core §14.2 envelope (100,000 live event revisions plus renderings, PostgreSQL files), one walk is O(10^5) system calls. I estimate several hundred milliseconds warm and more cold.
- One capture makes three walks, and one of them holds `_commit_lock`.
- A barrier commit (2 s serving-block target, "barriers and purge" first in D4 §16's priority order) queues behind an ingestion transaction's walk.
- `Disk.lock` serializes staging walks across captures. That caps capture rate well below core §14.2's "bursts of 10/s for 60 s". The monitor and `status` add more walks.

This inverts the priority D4 §16 and core §13 require ("reserve capacity for barriers"), and it is untested at size.

**Bounded repair:**
- Measure the tree off-lock: the 1 s monitor, or incremental accounting from known writes.
- Admit against the cached measurement plus the bytes admitted since it was taken.
- Remove the walk from inside `_commit_lock` and from `IndexJobs.begin`'s transaction.
- Add a W-18/T168 size probe.

### F-I16B-C02 · Low (availability; introduced in 16b)

**Location:** `archive.py:268-271`. The new `onerror` re-raises every `os.walk` error, including `FileNotFoundError` for a directory that vanished between listing and descent.

**Counterexample:** an archive build or a PostgreSQL shared fileset (`base/pgsql_tmp/*.fileset`) removes a directory while a capture's admission walk is running. `tree_size` raises, `Disk.status` returns `measurement_unavailable` (`resources.py:25-26`), and the capture is refused `disk_reserve` with ample space. The monitor also logs a spurious `disk_admission: disk_reserve` transition.

**Bounded repair:** in `onerror`, ignore `FileNotFoundError` and `NotADirectoryError`; a vanished directory holds no bytes. Keep raising other errors, which preserves the fail-closed intent for unreadable directories.

### F-I16B-C03 · Medium (accepted binding not realized and not inventoried)

**Location:** profile 0.60 §3.4, row "Free-space margin of the host": "The instance refuses to start if the host volume has less free space than the allocated capacity still unused plus the reserve". The ratification record makes the profile accepted-current and says the record governs over the Status lines.

`grep` finds no start-time check in `daemon.py`, `resources.py` or `archive.py`. Reading I-181 cites "profile §3.4" as its authority, and neither `src/upms/README.md` nor `tests/README.md` lists the check as owed.

**Counterexample:** allocation 64 GiB, data directory 8 GiB, host volume 30 GiB free. `upmsd` starts and serves, but the binding requires refusal, since 30 < (64 − 8) + 12.8.

**Bounded repair:** check at start, before serving, with a typed refusal and a test. Otherwise record it as owed, with an owner, in the 16c inventory. It must not gate the host check, which is separate.

### F-I16B-C04 · Medium (pre-existing limit; the disposition of SC-I16B-02)

**Location:** `deletion.py:557-560`, with `recovery_log.py:37`.

**Problem:** each unit in the replay state is about 190–250 bytes (`deletion.py:94-98`: `ref`, `kind`, `scope`, `created`, a 64-hex `ingestion` value, plus the `targets` and `selection` lists). So one `deletion_barrier` or `deletion_schedule` entry holds about 4,000–4,700 units.

**Counterexample:** a plan-selected whole-scope deletion of the pilot's single personal scope at the envelope (100,000 event revisions) is refused with `plan_invalid{deletion_manifest_limit}`, although D4 §12.6, R-12 and core §7.3.6 require it to be a cancellable bulk deletion. BULK-1's 1,000-revision fixture fits, about 250 KB, so BULK-1 does not detect this.

**Bounded repair:** a per-kind entry bound for deletion entries sized to the envelope, inside D4-delegated space, with the off-site deadline rechecked; or a D4 reading for a chained representation. Add a fixture above 1 MiB.

### F-I16B-C05 · Low (statement of a traversal cut)

**Location:** `deletion.py:192`, `318-320`.

**Problem:** `ancestry_truncated` is set only when the readable `visible` list reaches `graph.NODES`. When unreadable or inactive derived units fill `displayed`, or unreadable effects fill `rooms`, the preview reports only `"bounded"`, and "bounded" does not say that unreached derivatives are treated as affected.

**Counterexample:** a target with 1,200 renderings, the first 999 of them inactive (`_rendering_blocked`). Nothing beyond the bound is displayed, and the preview does not say the traversal was cut.

The purge set itself is complete (`units()`), so nothing is under-deleted. The problem is D4 §16's "and says so".

**Bounded repair:** make the constant value say, for example, "bounded at 1,000; anything beyond the bound is treated as affected". This is content-free and independent of private state, so it meets §16 without the I-141 disclosure.

### F-I16B-C06 · Low (host-check notices)

**Location:** `hostcheck.py:25` and `79`. `previous` exists only in memory.

**Counterexample:** the host has the swap warning. `upmsd` restarts. The first report treats every existing warning and unknown as new, and the next CLI command shows them again. D4 §16.1 says a finding "new since the previous check is shown once".

**Bounded repair:** persist the content-free key set (check, level, summary, or a digest of them) in an owner-private file in the data directory.

### F-I16B-C07 · Low (the 24 h period)

**Location:** `hostcheck.py:19` uses `time.monotonic`, and lines 106 and 118 schedule from it. On Linux this is `CLOCK_MONOTONIC`, which does not advance during suspend.

**Counterexample:** a workstation that sleeps 12 h a night runs the "every 24 h" check about every 48 h of wall time.

**Bounded repair:** schedule from `time.clock_gettime(time.CLOCK_BOOTTIME)`, keeping the injectable clock for tests.

### F-I16B-C08 · Low (robustness of the daemon-side supervisor)

**Location:** `hostcheck.py:120-133` and `46`.

**Problem:**
- The report check is shallow (`set(report) == {"findings","run"}`, findings non-empty). A finding missing a key raises `KeyError` in `_publish` or `status()`, outside the `try`, and the `_serve` thread dies.
- `check()` waits with no bound (`wait_for(...)` without a timeout).
- `readline` on the serve process has no bound either. A stopped or wedged serve process ends all later reports and hangs every `upms hostcheck` call indefinitely.

D4 §16.1 allows the report to be late by the time "the supervisor itself is not scheduled", so this is a limit on the trusted child, not a contract break. The only route to it is the checker's own output.

**Bounded repair:**
- validate each finding's fields inside the `try`;
- bound `check()` by the deadline plus grace plus a margin, returning an all-`UNKNOWN` "supervisor unavailable" report;
- respawn on a stalled read.

### F-I16B-C09 · Low (tests weaker than their case names)

**Location:** `tests/test_increment16b_db.py`.

- **V-66** names `context` and `set-permissions`. Neither route is asserted among the 12 split route tests, although `tests/README.md` lists V-66 and C-20-1 as covered branches.
- **X31(w)** asks for "a log-writing narrowing". The test (line 155) uses `suppress`, which writes no recovery-log entry. Only the tag addition is log-writing.
- **C-16-6** (barriers, deletion and purge continue at the reserve) is not exercised in 16b's reserve test.
- **X5:** the "authored sentinel" (line 221) is an unrelated record, not an authored descendant of the source. X5's "authored descendants stay" is therefore not asserted.

**Bounded repair:** add route tests for `set-permissions` and for `context`'s route; at the reserve, add a `set-permissions` narrowing and a non-bulk deletion barrier; and in X5, a note citing the source, asserted not tombstoned and rendering "input deleted".

### F-I16B-C10 · Low (error surface)

**Location:** `errors.py:15`, `resources.py:71`, `index_jobs.py:315`.

**Problem:** a new error code, `processing_deferred`, reaches the owner (`upms rebuild` at saturation). It is not in D4 §18's table, and no reading records it. I-182 records the 32-entry limit, not the code.

**Bounded repair:** add a reading, routing the code to D4 §18, or report saturation through an existing §18 form.

### F-I16B-C11 · Low (egress guard: what it lets through, and false alarms)

**Location:** `tools/egress/guard.c:148-156`, which checks only descriptors 0–2, and `guard.c:43-48`.

- **Inherited sockets:** when the guard is started directly rather than through `egress.py` (whose `subprocess.run(..., close_fds=True)` protects only its own path), an inherited `AF_INET` descriptor numbered 3 or higher reaches the workload untouched. `connect` and `sendmsg` on it are not seen by seccomp. The cgroup egress hook covers it only in the endpoint-gate roles.
- **Over-broad counting:** every non-Unix family is counted as an egress attempt, including `AF_NETLINK`, which glibc's `getaddrinfo` uses for address-configuration and sorting checks. That raises false failures, and it mixes non-egress with egress counts.

**Bounded repair:**
- in `local` mode, `close_range(3, ~0U, CLOSE_RANGE_CLOEXEC)` before `execvp`;
- in `endpoint-gate` mode, keep only the declared role descriptor;
- count `AF_NETLINK` separately (deny it, but report it as a separate class), or state in the README that it is counted.

### F-I16B-C12 · Low (inspectability of the mutant evidence)

- **`.dev/wip/c16b/inplace.py`:**
  - it has no unmutated control of its own; the kills rely on the separate whole-suite run at `dddff56`;
  - it edits the reviewed worktree's tracked `tools/egress/guard.c` in place, so any concurrent shard that compiles it could read the mutated file;
  - this was unnecessary, because the test already honours `UPMS_MUTANT_EGRESS_TOOLS` (`test_increment16b.py:26`), so a copied tree would have isolated the run.
  - The file is restored now: its hash matches the package.
- **The rerun record** (`tests/review_mutants_result_increment_16b_rerun.md`) says "Control run: … recorded by shard 1 of this run". That rerun has no shard 1. The control is `tests.test_increment16b_db` passing at `ea7fa9b`, which the review request states.
- **The checker's 95-mutant result** at `ea7fa9b` rests only on Sol's offline report. No retained run is in the package, although HC-1 says "its run is retained with the bytes it ran against".

**Bounded repair:** run in-place mutants against a copy through the environment variable; correct the control line; retain a checker mutant run at `ea7fa9b`.

### F-I16B-C13 · Low (inventory)

- **HC-1(c)**, the whole-entry-point tracer "realized with `upmsd`", is neither built nor listed as owed in `tests/README.md`, `src/upms/README.md` or `tools/hostcheck/README.md`. Its HC-1 row cites only "Unix-socket integration and assembled runs".
- **Owner Questions 13 §4** still says 16b builds "the study machinery" and "the assembled closure". The 16b/16c split under D-147 moved both to 16c, so the owner's record is stale.

**Bounded repair:** list HC-1(c) as owed to 16c or 20, and tell the owner about the split in the next question set.

### Limits confirmed, not defects

- **Terminal-only confirmation is a property of the `upms` front end.** Any client holding the owner credential can call `delete_confirm` without a terminal, and so can MCP sessions within their grant. The daemon cannot verify a terminal, and D4 §12.6 and §20 require only preview, confirmation token and re-evaluation. Stale previews are refused at confirm (`deletion.py:537-539`, and the `apply_live` re-check).
- **T64's typed-text branch (A)** stays open under reading I-72 and needs a paste-detecting terminal. It is inventoried.
- **Egress development check:**
  - The only denial exercised is a synthetic `getppid(PROBE)` from a descendant. Real `AF_INET` denial, cgroup BPF attachment, packet enforcement and backup-role migration are not exercised on this host, as disclosed.
  - Unix-socket proxies (resolver daemons, avahi, D-Bus), descriptor passing from outside the tree, and processes outside the guarded tree are not observable, as the README states.

## 5. Disposition of readings I-179 to I-185

- **I-179 (defaults and direct entry): accepted.**
  - The XDG defaults and the `/tmp/upms-UID` fallback are safe. `runtime_lock` and `pg_start` recreate the directory and check its owner and mode (`daemon.py:1866-1893`).
  - The CLI no longer connects twice: `_client` now returns an unconnected client and `with` connects it.
  - `get_context`'s partial projection is owed to 11.
- **I-180 (file input and deletion confirmation): accepted.**
  - Base64 is bounded correctly (`daemon.py:787`).
  - The 16 MiB frame is reachable only on an authenticated CLI connection, for `capture_direct` with `file_bytes` (`protocol.py:31-57`). The pre-authentication `hello` frame keeps the 8 MiB bound.
  - Files are class R, and `input_modes` are refused for files.
  - The UTC *estimate* at the prompt is an acceptable reading of X30's "prompt showing `execute_at`", since `execute_at` is fixed only at confirmation. The receipt carries the committed value.
- **I-181 (allocation and quotas): accepted, with F-I16B-C01, C02 and C03.**
  - The reserve formula and both measurements match D4 §16 and R-1.
  - Restrictive controls, purge and log writes are not gated: purge does not use `IndexJobs.begin`.
  - A `disk_reserve` refusal is non-terminal and stores no void row (`committer.py:60-66`), so a retry after space frees succeeds.
- **I-182 (processing and status): accepted as a development realization.**
  - The capture > indexing priority holds at dispatch.
  - Purge's scope gate precedes indexing.
  - Saturation is reported through `processing.deferred` and `queue_depth`.
  - The status fields cover D4 §20's list.
  - X6's share is not established; see SC-I16B-01 and F-I16B-C10.
- **I-183 (bounded ancestry): accepted, with F-I16B-C04 and C05.**
  - I verified the one-hop purge set: `rendering.Edit.authorize` requires `of_revision` to be a `kind = 'event'` record, and `renders` edges point to `of_revision`. The new single join is therefore equivalent to the earlier fixed point.
  - That equivalence rests on a write-time invariant with no database constraint. Recommend a `CHECK` constraint, a trigger or a defensive assertion. This is not a separate finding.
  - The rendering-eligibility budget fails closed: it returns no rights beyond 3 hops or 1,000 visits. The evidence-row cuts are reported.
- **I-184 (host supervisor and owner display): accepted, with F-I16B-C06, C07, C08 and C13.**
  - The checker is started `-IB`.
  - It runs at start (`due = clock()`), every `INTERVAL`, and on demand with a fresh generation.
  - It is owner-only: the operation is CLI-only and checks `_backup_owner`. MCP gets `forbidden`.
  - Status counts `WARN` and `UNKNOWN` separately, and the supervisor note is `INFO`, so it is not counted.
  - Logs carry only check names and levels.
  - The checker's changes are `--serve` mode, non-daemon reapers in serve mode, `print_findings` and one test fixture. They keep its deadline and read-only structure, and `jobs_for` touches no host file before the fork. I did not run its 95 mutants.
- **I-185 (network guard): accepted as development machinery, with F-I16B-C11.**
  - The seccomp jump offsets are correct, and the x32 and non-x86-64 handling is sound.
  - The map-key layout matches the BPF `struct endpoint`: native family, network-order port in the low two bytes, address padded to 16 bytes.
  - The IPv4 and IPv6 packet offsets are correct (destination at 16 and 24, TCP destination port at 22 and 42).
  - Fragments, IPv4 options and IPv6 extension headers are rejected.
  - `ORT_DISABLE_TELEMETRY=1` is set in `disable_dumps()` before any subprocess in every entry point, in the backup helper's and every rclone environment, and by the guard on exec.

## 6. Decision

**PASS for increment 16b within its stated scope, conditional on the request's two stated conditions:**
- the whole suite passes over Unix sockets at `ea7fa9b` (at review time `.dev/logs/wt16b_unix2.log` was still running);
- every `c16b_` mutant is killed by its intended test.

**What I checked:** every item of the request's §4 against my own reconstruction of D4 0.51 §§3–4, 8.1–8.2, 12.6–12.7, 14.1–14.2, 16, 16.1, 17–24; core 6.29 §13 and §14.2; evidence 1.53 HC-1, W-18, X5, X6, X23, X25, X30, X31, T17, T64, C-1, V-66, BULK-1 and the C-16 and C-20 Appendix B rows; profile 0.60 §3.1 and §3.4; annex R15; D2 1.11 §8; and workplan candidate 4 §4 and §4.1.
- **Code:** the whole subject diff, plus the unchanged context: `committer.commit`, `purge` and `lifecycle` rendering paths, `recovery_log` bounds, and the checker's `run` and `reap`.
- **Tests and mutants:** both 16b test modules and the 42 `c16b_` mutant definitions.
- **Mutant tooling:** the in-place runner, the rerun record and the shard records.

**Required before the cases these touch close:**
- **16c:** repair or bound F-I16B-C01, C03 and C04; inventory C13; resolve SC-I16B-01's evidence clarification.
- **20:** qualification-level egress evidence (C11 and the limits above).

The Low findings can be repaired or recorded in the 16c round.

## 7. Closing questions

- **Material findings:** F-I16B-C01 to C13 above, and the dispositions of SC-I16B-01 and SC-I16B-02. I launched no tools beyond read-only shell commands and no agents.
- **Realized results:** I produced and ran none. I reviewed the realized results the package records: the whole-suite outcome at `dddff56` (794 tests, 2 failures, 1 skip), the 2-test reruns at `dddff56`, the mutant shard, rerun and in-place records, and Sol's two reports.
  - **Null envelope:** I found no other material finding in those records. The SUPP1 failure, an overview that missed a revision under load, is consistent with "load-sensitive". I could not test whether 16b's added walks (F-I16B-C01) contribute to it.
  - **Not examined:** the ea7fa9b whole suite (still running); the logs' full contents beyond tails and failure blocks; pilot-scale timing; any qualification host; and the checker's own 95-mutant run (none retained in the package).
  - I prepared no gate evidence.
- **Variants:** I evaluated none. My work selected no analysis, pipeline, model or parameter variant and made no post-result change. The package's own mutant reruns are lineage I reviewed, not variants I ran. Its records show the 3 X23-targeted mutants rerun after the `ea7fa9b` fixture fix, alongside the original 42.
- **Tensions against accepted D1/D2 authority:** my disposition of SC-I16B-01 relies on D2 1.11 §8 (tier 0 runs on every span; the reserved sweep is a queue class).
  - **Searched:** `history/SEMANTIC_EVOLUTION.md`; `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_1_Astra_Review.md`; `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md`; `UPMS_Owner_Questions_13_2026-11-24.md`; the listing of owner-decision records; evidence 1.53's X6 and C-16-14 rows; annex 6.28 R15; and the file names containing "sweep" across `workplans/active`.
  - **Found:** no recorded tension against D2 §8. The only related record is that X6 "remains required" (workplan candidate 1 Astra review, line 167) and that C-16-14 is "covered" by X6.
  - **Could not reach:** external issue trackers, the not-to-be-read 16b Astra review, and the review records the refused glob would have covered, which I did not search by name.
  - I relied on no D1 authority.
