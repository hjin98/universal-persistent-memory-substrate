# UPMS Slice 1a-core Increment 16b Review (Astra)

## 1. Reviewer and scope

**Reviewer:** Codex, GPT-6-based, OpenAI family, in the requested Astra review role. The precise serving-model suffix is not exposed to me. **Harness:** Codex CLI/API tools. **Date:** 24 November 2026, America/Chicago. **Protocol:** SSDP 7.2.1.

This is **additional same-family review**, not independent review outside Sol’s family. Claude prepared the request and evidence, but Sol authored the implementation.

**Decision: NO-PASS within 16b’s stated scope.** Findings F-I16B-A01 through A03 concern implemented machinery. They do not depend on closing X6, X5, or increment 20’s qualification case.

I performed static source, contract, diff and evidence-record inspection. I ran no tests, compiled nothing, executed no UPMS program, and created or modified no files.

## 2. Checked identities

The subject is:

- Baseline: `8e05a795bdfab2646b2440b35c67d08c1b1c2522`
- Candidate: `ea7fa9bd52b8090493dc46c76db371c732654685`
- Product build: `dddff56`; subsequent candidate changes are tests and their documentation/mappings.

**All 60 supplied file-content hashes match.** The candidate’s tracked worktree is unchanged. The eight untracked mutant-result files were present and were inspected separately.

Path prefixes below are exact:

- **W/** = `workplans/active/`
- **S/** = `.dev/wt16b/src/upms/`
- **T/** = `.dev/wt16b/tests/`
- **E/** = `.dev/wt16b/tools/egress/`
- **H/** = `.dev/wt16b/tools/hostcheck/`

### Supplied authority and coordination files

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W/`UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W/`UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| W/`UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| W/`UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| W/`UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| W/`UPMS_Owner_Questions_13_2026-11-24.md` | `6ed2e5d1f3c56090cc888a3f4201d4385ce14356d3ea9527d1405700b8c17279` |
| `.dev/runs/s16b/brief.md` | `4e83ac87ee0eed42d1cbc106f0117534c0a4c8548626ce26d966cf71998caa7f` |
| `.dev/runs/s16b/report.md` | `b15e3becaec20a9d9306422da89e441dc960ee6a4442b4eef5ae2a29718f7803` |
| `.dev/runs/s16bf1/brief.md` | `7094451a144f9ecb30185dd7d83a0fb796326c40b3f5e4fb9a329e55b16567eb` |
| `.dev/runs/s16bf1/report.md` | `d487d3dfcc3a58b9066f22b7e7f72ebb9bda74aebdfb1ce803c82bdbc5bbba0a` |
| `.dev/wip/c16b/inplace.py` | `4b9037902628d99807e30e74ff5a53a89af67283400de7a55afe0b2d3047236d` |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` |

### Implementation and context

| File | SHA-256 |
|---|---|
| S/`README.md` | `fe835f0d975d0b769c0652749534ea4c706ffaa652e2eb2a83493bed55aadd8a` |
| S/`_hostcheck_tool.py` | `2abb5be648bfbfbf7e1ed512c3cd3b8acae05e514b992ec6027d72e2386a5c18` |
| S/`archive.py` | `94c98a97b680dd4395be0485827e77922ba02da90775d5348ff51173df807a43` |
| S/`archive_ops.py` | `ef2d381345057a2bb071927cb6063c5a02f8b7354eb6a567fdabc6c6985dfc15` |
| S/`authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` |
| S/`backup.py` | `cf54275be2e8d29a74b2d6836ee86cf5e4b6f71459ca623afefa0994fbb06274` |
| S/`backup_worker.py` | `9d7fb501674decb8a3b37fb8a5d618e6bce268dc0098cf43508d4e673f7a1d47` |
| S/`capture.py` | `ee548eda6e88f4190bd13ce1dc621a99da12347534a36ca19f36daaae2f3bc3a` |
| S/`cli.py` | `cc19f6b8ccc14ac5825afb7a76d98779c78f642a3bbf5dc91b56e7f042773575` |
| S/`client.py` | `a90c946c4459bcc0ad0fab3034f3459d3fb87555090c00c2f9a23889bea9674b` |
| S/`committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` |
| S/`config.py` | `fd5d24b8a9b1762b05f1a1e7b9a3dfc1bf92f8ebd310e6b5881e3bb59c6b195c` |
| S/`coordination.py` | `8f81a918e70f00194d1e6a4f90051bbf92c1043a332c4734fd987c6996d7bf9d` |
| S/`daemon.py` | `00a8bf16b1e4ff01bd8808330d7f9a910f5ec88d9356f9a350e5c833f1512a88` |
| S/`deletion.py` | `7ea13500cd0e53652932838937ebfc95e0bd6727992d7454ec6e747a8767b83e` |
| S/`egress.py` | `ba4d5266aa371e17fef7ab92d4137e9604319650f9983da6459a9f4b976f06c1` |
| S/`errors.py` | `f9a8d7c3c373a240ce2f70a2037eed245d1abd59c77b495673bccb6821e0295d` |
| S/`graph.py` | `798e882c08d310cfd9069230ea5a04415a8b3313341c64631745b4462a48581f` |
| S/`history.py` | `60c83567bd600fb002ec1e97f09e0f37f3dafa96083c71ad77465f80da35ba0a` |
| S/`hostcheck.py` | `5984d6fe12be850a9c5d38f83cd3c27025de0ae9aff158fce11cc63db6cf74a3` |
| S/`index_jobs.py` | `8eac7aa360528006fe3e10edd96f19f8e5de36a20aa2b331c6dc03797a45eb03` |
| S/`process.py` | `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0` |
| S/`protocol.py` | `7e6e7ccea4c5b5314be59ae95c75f8a13a346e742cefd03b857a2314016d2585` |
| S/`reads.py` | `f216c0b6aa96b12bafd50f7c5d133309b5449aea73a256339bedffaa820fe624` |
| S/`release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` |
| S/`rendering.py` | `311370f89f3613bfe1014c67595c2ead299ca55958efec115c62defe4b747003` |
| S/`replica_backup.py` | `80931975ee5d320f5ac453e9c113358f24c56f56b57373fe27af3594a63ddd59` |
| S/`resources.py` | `b4eb8d940f6759b13859a15784b5a57f18e091c62a94c5941c41f75774d5c743` |
| S/`worker.py` | `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef` |
| S/`purge.py` | `494f92c56d8af9b9a61ff90ec48c753a021a6e8e75e3a5fc938f3fe3db5fcff7` |
| S/`lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` |
| S/`overview.py` | `12194c627db8a51aa180ffff8b842128b4da112b80b25d8deeb0df9f001e1546` |

The `_hostcheck_tool.py` hash is the dereferenced file-content hash; it matches the checker.

### Tests and tools

| File | SHA-256 |
|---|---|
| T/`README.md` | `ed3819326e12387e14c6e3dd1b7f6e3afa0f685709e16f16fe5f0703c5174328` |
| T/`review_mutants.py` | `b32772585023dfd14212611e594b3a2be234a93acea987e222c695461dd3a064` |
| T/`test_deletion.py` | `f8f0f26f578a5ecf8fd5ea892144270d763acf814cd36ad82422e63e26b1f030` |
| T/`test_increment16b.py` | `f30545a834a6cad074295f6ffa542af6583a9c4ba4d434b8c48afa1621295f3b` |
| T/`test_increment16b_db.py` | `c23d5d72af40c6d5749ab728e89e29d05c699af5b9bd9674a3e8221f0804a852` |
| T/`test_index.py` | `713fa1d352f0e4b86a7ff9f4888ee3cf581fce92ee97b22845c13085ab84edab` |
| T/`test_restore_assembly.py` | `a09a70b361494d517ddd87daef83d09390679f0354b0dbc1a83bd762baa74079` |
| T/`base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` |
| E/`README.md` | `afb849520b7369046edbfaaeb25894d16c5fc252041eff6f261a32b91f4f7d4c` |
| E/`endpoints.bpf.c` | `f24bbaf2c80be530ed06bf129bf90b9b5c7d1fbb885e674f407054a680c51977` |
| E/`guard.c` | `45c81528cfbd38441eddd1f7747873a20ac1f96ec89557d3f35190ea1e8daa92` |
| H/`README.md` | `5ca3debc726ff2d62515b33bfea7aedfb02900f64bfef0097f80d737e5485485` |
| H/`mutants.py` | `ba393d02e24d534ff1d81a56aeb0849e0a8c7cf5323bd88b13bb9dcf1070ca3f` |
| H/`test_upms_hostcheck.py` | `c7689b8a9a47c360f8677b934ce02d6e4d810404c6b5cdc4dfebc4e44caf96e8` |
| H/`upms_hostcheck.py` | `2abb5be648bfbfbf7e1ed512c3cd3b8acae05e514b992ec6027d72e2386a5c18` |

### Additional authority bindings checked

| File under W/ | SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |

### Additional result records checked

All paths are under T/.

| File | SHA-256 |
|---|---|
| `review_mutants_result_increment_16b_inplace.md` | `f3386f1f35ba1298cad2202a94120fb2c2b4661fd9041ad1858f290fd45ae011` |
| `review_mutants_result_increment_16b_rerun.md` | `b925e87b996fc67ca5a754b37aa76356c8ad9a501c29c435d7f293fa9952788e` |
| `review_mutants_result_increment_16b_shard1.md` | `692b6b42a45a3103dd2e55b84a0464a218b798ef83c90dd5ebf1331799ce2182` |
| `review_mutants_result_increment_16b_shard2.md` | `cb9e7f1b8604dd936c96a45f70f32baf45650a741b855432ce6225d0765f0d52` |
| `review_mutants_result_increment_16b_shard3.md` | `c63c4ded215613988d56d4a0f345ccc527c5301adb0d974ac69c99985f1a055f` |
| `review_mutants_result_increment_16b_shard4.md` | `3d424ada48c43069c8af3614f48a1bd8220481faf7145507e1dcc09de6358463` |
| `review_mutants_result_increment_16b_shard5.md` | `0013b5ac1a4811e0112d60cb84b4b17531d4fcc9f7185a2f0fa2ab9da209b56d` |
| `review_mutants_result_increment_16b_shard6.md` | `f9a7743e932bbc2b5766ce3e6821af1fa82926a6c7597f16099a313cd474e6c9` |

## 3. SERIOUS CHALLENGES

### SC-I16B-01 — Sweep capacity: implementation limitation sustained; upstream impossibility not established

**Locations:** S/`worker.py:103`, S/`resources.py:68`, S/`daemon.py:1328`; D4 §16; evidence X6/C-16-14; D2 §8; annex R15.

The reserved lane does not establish the required share.

**Counterexample trajectory:** an ordinary job acquires a scope/tier worker lock. That scope subsequently becomes the oldest pending sweep candidate. The ordinary whole-prefix build occupies the lock across a ten-minute window. The sweep repeatedly fails `_lock_scope()` and returns before `index_begin`; it receives no accounted service despite remaining eligible work.

The accounting also cannot decide X6: it accumulates completed-job elapsed durations, includes waiting within those durations, omits ongoing jobs until they leave, and retains no ten-minute window history.

**Disposition:**

- Sustain the observation that X6 is unestablished.
- Do **not** infer that D2’s reserved-share requirement or D3 is unrealizable. This implementation’s scheduling granularity is not the accepted abstraction.
- Bounded/resumable work and suitable accounting can be D4 implementation choices. A change to the denominator, priority exceptions, or qualifying workload belongs to the D4/evidence owner, with D2/D3 consultation where it changes their meaning.
- I-182 truthfully discloses a limitation. It cannot count as X6 conformance.
- Under this explicitly partial review, the disclosed limit is not, by itself, my NO-PASS basis.

### SC-I16B-02 — Large deletion manifests: D4 implementation gap sustained

**Locations:** S/`deletion.py:73`, `:519`, `:559`; S/`recovery_log.py:37`; D4 §§12.6, 14.1, 16; evidence X5.

**Counterexample:** one valid source with 20,000 small materialized renderings has an exact purge set whose serialized identity records exceed 1 MiB. Preview truncation does not reduce that exact set. Confirmation reaches `deletion_manifest_limit` before installing the barrier. The source and its derivatives therefore remain available.

The one-hop inverse join is a sound way to include byte-copy renderings beyond the preview frontier because their `of_revision` must identify an original event. It does not solve the serialization ceiling.

**Disposition:**

- This is a real limit of the implementation, not evidence that accepted authority requires an impossible operation.
- The 1 MiB ceiling is an implementation choice; the checked D4 text does not authorize this maximum deletion population.
- Repair at the D4 recovery representation: preserve one logical operation, exact targets, authenticated completeness and crash/replay behavior across a bounded representation. Simply increasing the ceiling postpones the problem.
- If a permanent selection limit is proposed instead, that changes the public contract and needs owner action.
- No acknowledged deletion silently loses targets, but “refused before the barrier” is not X5 success.
- The disclosed limitation may remain outside the realized small-manifest branch; it cannot close X5 or assembled increment 16.

The private-effect cut-reporting question associated with I-141 also remains unresolved. A generic `bounded` label does not establish that every actual cut is reported. I do not resolve the privacy/completeness tension by inventing a new disclosure rule.

## 4. Findings

### F-I16B-A01 — High, blocking: a denied descendant attempt can leave the egress case successful

**Location:** E/`guard.c:33–35`, `:104–108`, `:127–142`.

The unsupported-architecture branch returns `SECCOMP_RET_KILL_PROCESS` without notifying the supervisor. The fallback failure detection sees only children that the supervisor itself reaps.

**Concrete counterexample:** on an x86-64 Linux configuration supporting compatibility syscalls:

1. The guarded workload forks.
2. Its child attempts socket creation through the compatibility syscall ABI.
3. The architecture check kills that child with `SIGSYS`; no notification increments `attempts`.
4. The workload parent reaps its child, ignores that failure and exits zero.
5. The guard reaps only the successful workload parent. `attempts == 0` and `child_failed == 0`, so it returns zero.

Network access remains denied, but the qualification case can falsely succeed after the attempt. Subreaper status does not recover a child already reaped by its own parent.

**Bounded repair:** make every denied ABI path observable by the guard’s authoritative counter, or otherwise ensure that such a denial cannot yield success. Add a descendant test whose parent consumes the child’s termination status and exits zero. This is a machinery defect in 16b, even though the assembled qualification run belongs to 20.

This counterexample is source-derived; I did not execute it.

### F-I16B-A02 — Medium, blocking: the profile’s startup disk-margin check is absent

**Location:** S/`daemon.py:2014` (`_run_instance`), `:1658` (`serve_forever`); S/`resources.py:18–34`; profile 0.60 §3.4, “Free-space margin of the host.”

The profile requires refusal to start when host free space is less than unused allocation plus reserve. The implementation measures ingestion headroom after startup, but does not enforce that startup condition.

**Concrete counterexample:** allocation 64 GiB, measured directory size 1 GiB, host available space 20 GiB. The required startup margin is approximately 75.8 GiB. The current admission calculation instead reports approximately 7.2 GiB available above the ingestion reserve; startup continues.

This is not a race between measurement and writing. The required comparison is missing entirely.

**Bounded repair:** implement the profile comparison at the startup owner, before normal service begins, with explicit handling of unavailable measurements. Test the interval where host space exceeds the ingestion reserve but fails the startup margin. Keep the host confidentiality checker advisory.

### F-I16B-A03 — Medium, blocking: index publication ignores a reserve breach already observable at publication

**Location:** S/`index_jobs.py:460–506`; S/`daemon.py:1364–1372`; S/`worker.py:131–138`.

Index begin and body staging check disk admission. Publication does not.

**Concrete counterexample:**

1. An index job begins and stages its body with sufficient headroom.
2. Host space subsequently falls below the reserve.
3. The worker submits `index_publish`.
4. `publish_()` checks barriers, prior segments and keys, then publishes the segment and its canonical processing records without consulting disk admission.

The monitor only logs the changed state. Thus indexing can continue after the breach is observable. This is distinct from I-181’s unavoidable interval between a final measurement and a write: there is no final measurement here.

**Bounded repair:** check admission at the publication owner before its nonessential mutations, preserve typed refusal and retry/cleanup behavior, and test a reserve breach between staging and publication. Restrictive controls and purge must retain their bypass.

### F-I16B-A04 — Medium, evidence limitation: the in-place runner does not establish causal kills by itself

**Location:** `.dev/wip/c16b/inplace.py:18–26`.

Restoration in `finally` is appropriate for ordinary exits, and the checked `guard.c` bytes are restored. But the runner classifies any failure bearing an intended test’s name as a kill, without an unchanged control or failure-location comparison.

**Concrete counterexample:** compilation fails because of an environmental compiler failure. Compilation occurs inside the intended egress test. The runner records that test as failing and labels the mutant killed even though its changed behavior was never exercised.

**Bounded repair:** retain an unchanged control and the actual failure traceback/assertion for each native mutant, with a differential rerun when attribution is uncertain. Run in isolation from other readers of the mutated file; prefer an isolated copied tools tree.

I found no evidence that this environmental counterexample actually occurred in these two runs. Their edits plausibly target the intended assertions. Accordingly this is an evidence-strength limitation, not an assertion that the reported kills are false.

## 5. Coverage, regression and readings

### Command line

The inspected live routes use registered daemon operations and authenticated connections. Removing `_client(...).connect()` avoids connecting twice through the context manager.

Declared files have a separate authenticated frame bound, preserve bytes, reject invalid UTF-8 and specified disallowed forms, and use class R. Typed-versus-pasted classification remains unbuilt and explicitly owed.

Deletion releases every preview page before prompting, requires terminal input and output, and confirms with the server-bound token. Confirmation recomputes the selection/effect digest; the CLI does not bypass stale-preview handling. The pre-confirmation UTC time is explicitly an estimate; the receipt contains the committed `execute_at`. It must not be described as an exact pre-confirmation timestamp.

### Resources and ancestry

The allocation and host-volume checks are separate, and inaccessible measurement fails admission. Capture rechecks at staging and commit; ordinary indexing defers at dispatch during active capture. The optional rebuild queue’s 32-entry bound is a delegated implementation choice.

The resource tests establish these branches, not full concurrent reserve preservation or X6. F-I16B-A02/A03 remain.

Ancestry authorization fails closed at its bounds. The deletion fixture demonstrates that omitted preview renderings still join the actual barrier for a small manifest. It does not exercise the large-manifest refusal. Evidence Appendix B explicitly leaves lineage-exclusion C-16-17 to the later team slice.

### Host check

The wiring reuses the checker, starts it with `-IB`, schedules startup/daily/on-demand work, separates warning and unknown counts, and restricts host findings and notices to owner direct entry. The daemon does not wait for a report before serving.

The shared formatter retains safe findings’ details. The persistent supervisor retains collection ownership across reports. Replacing polling with `waitid(...WNOWAIT)` leaves collection to the checker.

I found no concrete regression in these changed checker paths. This is static review, however: the claimed **196 tests and 95/95 mutants remain author-reported execution evidence**, not a rerun by this reviewer.

### Egress

The inspected machinery separates provider endpoints from secondary/KMS endpoints, binds numeric addresses and ports, and propagates telemetry disabling through the principal runtime and backup subprocess paths. F-I16B-A01 prevents accepting its complete attempt-accounting claim.

The documented environment limits are appropriate: outer seccomp can mask attempts; local tests do not establish BPF attachment, packet enforcement, real role migration, endpoint reachability or ONNX behavior. Unix proxy/descriptor-transfer exclusions are deployment preconditions, not properties proven by this guard.

### Tests and regression evidence

Read-only AST/text checks found **42 `c16b_` definitions and no invalid anchors**. The result files cover all 42 unique labels and report each killed. Three labels have replacement rerun records after the fixture repair.

The split X23 tests remove the known shared-test masking problem. The fixture now loads real TOML and tests the digest comparison at the daemon owner. The retained focused log records **19 tests, OK**.

The first whole-suite log records **794 tests, two failures, one skip**. At my final inspection, `.dev/logs/wt16b_unix2.log` had no `Ran …`, `OK`, or `FAILED` completion marker. Therefore the required whole-suite condition was **not established during this review**.

The shared-module diff inspection included archive-mode capture, lifecycle/deletion interactions, history and release, indexing, backup allocation propagation, subprocess environment handling and daemon dispatch. It cannot substitute for the pending assembled regression.

### Readings I-179 onward

| Reading | Disposition |
|---|---|
| **I-179** | Supported for the inspected defaults and live authentication routes. Offline restore authority is retained, not requalified here. |
| **I-180** | Supported for declared-file capture, terminal confirmation and direct expansion paging. Typed classification remains owed. Distinguish estimated and committed `execute_at`. |
| **I-181** | **Incomplete:** omits the missing startup-margin check and publication admission gap. Observed-headroom wording cannot excuse those missing checks. |
| **I-182** | Supported as a description of lane reservation and completed-job elapsed counters. **Not evidence of X6’s windowed service share.** |
| **I-183** | Supported for the bounded preview and exact one-hop byte-copy set within the manifest ceiling. Large manifests and private-effect cut reporting remain open; no unqualified X5 claim. |
| **I-184** | Supported within static coverage. Preserve the checker’s deadline exceptions and execution-evidence limits. |
| **I-185** | **Needs repair for F-I16B-A01.** Retain the deployment preconditions and explicit deferral of endpoint qualification. |

## 6. Decision

**NO-PASS for increment 16b within its stated scope.**

The decisive counterexamples are:

- a denied descendant ABI path can yield a successful egress-case exit;
- startup admits a host that fails the bound profile’s free-space margin;
- index publication proceeds after a reserve breach without checking admission.

These are bounded repairs to implemented machinery. A passing whole-suite rerun would not close them.

SC-I16B-01 and SC-I16B-02 remain disclosed limitations of realized branches, with the routing above. Neither is accepted as an amendment to D2, D3 or D4. No contract case closes, no implementation is accepted, and no deployment or merge is authorized by this review.

## 7. Findings, null envelope, variants and tension search

**Material findings:** F-I16B-A01 through A03 are blocking implementation findings; A04 is an evidence limitation. The two supplied challenges are dispositioned above. I established no new empirical scientific result.

**Realized results and null envelope:** I reviewed reported test/mutation outcomes and the recorded language-tagging timings; I produced only static inspection/hash/anchor results. I did not run database, socket, concurrency, timing, hostcheck, compiler, kernel, network, model or qualification workloads. No conclusion here establishes scientific utility, pilot latency, full reserve preservation, physical recovery or egress qualification. Materiality was judged against the accepted operational contracts and whether a defect could invalidate their evidence.

**Variants:** I compared the baseline and the two candidate-stage states, inspected 42 distinct mutant definitions and their reports, and reviewed three repeated mutant results after the fixture repair. I executed none and selected no implementation, model, preprocessing or parameter variant. No held-out data was used by me. Earlier author experiment history beyond the supplied records remains unknown; these counts are local review counts.

**Recorded-tension search:** I searched the local accepted owners, ratifications, workplan, implementation README, semantic history, increment-9 review records and core-6.25 findings/closure ledgers. Terms included current and predecessor D1/D2 identities, F-39/F-44/F-45, delta/watermark, cadence, sweep, X6, reserve and manifest bounds.

Relevant recorded entries were:

| Record and native asserter | Binding and recorded status |
|---|---|
| Increment-9 Astra and Claude reviews | SC-I9-01/SC-I9C-01: conflicting delta definitions across D4 §2/§9.3, D2 §2 and annex R6; recorded open. SC-I9-02/SC-I9C-02: cadence bound versus outage/build duration; recorded open, with narrower branch-review limits. These bear on the whole-prefix scheduling concern. |
| Core-6.25 closure ledger, Astra | SC618-02 and SC619-01 recorded closed through D2 cost/budget corrections; SC-D2110-01 recorded closed through unit separation. F625-01 remains owner-decided editorial debt under D-135. These entries do not establish sweep timing. |
| D1 1.22 ratification, owner decision recorded by Claude | F-39 refinement accepted; D2 1.11’s stricter retrieval remains a conforming concretization. F-D122-01 remains editorial debt. |
| Language-tagging cost finding, Claude | Open finding against D4 capture/language tagging and core latency, originally bound to D4 0.48/evidence 1.50. Synthetic timings and an extrapolation are explicitly distinguished. Increasing accepted file size does not close that performance concern. |
| Current README, Sol | SC-I16B-01/02 explicitly unresolved; inspected against the current owners rather than treated as authority. |

I found no additional unraised contradiction in the relied-on D1/D2 clauses within that local search. I did not search remote/native issue services, external conversations or unprovided run histories; this is not a project-wide absence claim. The recorded statuses above are reported, not independently ratified by me.

Persistence is limited to this final review record, as requested. No repository finding record was written. Prior memory was used only for review-format and authority-boundary guidance; current project facts were checked locally.

