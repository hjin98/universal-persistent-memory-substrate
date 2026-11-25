# UPMS Review Request: Slice 1a-core Increment 16b, Command Line, Resources, Host Check and Egress-Deny Machinery

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 16b against D4 0.51, core 6.29, evidence 1.53, profile 0.60 and the approved workplan, and decide as stated in §6.**

## 1. Scope

**Workplan increment 16** is "Command line, resources, remaining restore, study machinery". Increments 10b and 11 wait on the owner's permission to download the embedding model and the pinned tokenizer, so Claude split 16 under D-147. 16a, the remaining restore branches, has both its round-three PASSes and its evidence.

**16b, this review: the parts whose operations already exist:**
- **the command line (D4 §20)** for every built operation: `init` defaults (XDG), `add` with declared-file capture (class R), owner-authenticated inspection commands, terminal-only deletion confirmation with its UTC `execute_at`, and `hostcheck`;
- **resources and backpressure (D4 §16)** for the limits whose owners exist:
  - disk admission against the directory and host-volume reserve, at capture and indexing;
  - queue priority with the age sweep;
  - a bounded optional-rebuild queue;
  - deferred-work status;
  - bounded ancestry traversal;
- **the host check (D4 §16.1, D-144)** wired to `upmsd`: at start, every 24 h and on `upms hostcheck`, with status counts and `--json`. It reuses `tools/hostcheck/`;
- **the egress-deny machinery (profile 0.60 §3.1):** `tools/egress/`'s seccomp and cgroup guard, endpoint binding, and `ORT_DISABLE_TELEMETRY` in every process.

**Not here:**
- `search`, `discover`, `context`, the candidate cap, the work budget and the page limit (retrieval, increment 11);
- embeddings (10b);
- the study machinery (16c, with 11);
- the assembled closure with Appendix B's reconciliation;
- the egress-deny qualification case itself (20).

**No case closes at 16b** (workplan §4.1). Claude's brief is `.dev/runs/s16b/brief.md`.

**Sol raises two possible SERIOUS CHALLENGES.** Claude has not dispositioned them; please do. Both are in `src/upms/README.md`, after the 16b readings:
- **SC-I16B-01 (X6 age-sweep time):** X6 and Appendix B C-16-14 require 20% of worker-seconds in each ten-minute window. Sol argues that a reserved worker slot cannot establish this while whole-prefix index work or a scope lock can occupy a needed resource for a whole window. On that view, D3/D4 need bounded work units and a measurement rule.
- **SC-I16B-02 (large deletion manifests):** a valid deletion selection whose exact purge set exceeds the recovery log's 1 MiB frame is refused (`deletion_manifest_limit`) before the barrier. On that view, D4 needs a replayable multi-frame or bounded representation before claiming X5 unqualified.

## 2. Who wrote what, and the commits

**Implementation.** GPT-6.2 Sol (OpenAI family, Codex) wrote it in a fresh session in `.dev/wt16b`, branch `upms-increment-16b`, from `8e05a79` (16a's passed state). **The subject is `8e05a79..ea7fa9b`:**
- `dddff56`: the build;
- `ea7fa9b`: Sol's fix of a test-fixture defect from Claude's Unix run. X23's fixture replaced `config.load()` with a bare mock, so `upms config apply` sent a mock as its digest. It now loads a real TOML file. X23 is split into 12 route tests so that a failing route cannot mask a mutant aimed at another. Tests only.

**Claude's changes.** No product code. Claude ran the suites and mutants. Two `c16b_` mutants edit `tools/egress/guard.c`, which their test compiles from the repository, so Claude ran them in place (`.dev/wip/c16b/inplace.py`).

**Reviewers:**
- **This review (independent):** a Claude reviewer.
- **Additional, not independent:** Astra (GPT-6, OpenAI family).

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/`, `tests/` and `tools/` path below is under `.dev/wt16b/`, at `ea7fa9b`.

**Reported results:**
- **At `dddff56`, over Unix sockets:**
  - **the whole suite:** 794 tests, 2 failures:
    - `test_SUPP1_…`, a load-sensitive overview deadline under concurrent mutant shards, which passes alone;
    - X23's `config apply` route, fixed in `ea7fa9b`;
  - **mutants:** all 42 `c16b_` killed by their intended tests (40 class-scoped, 2 in place). The kills of the three mutants aimed at X23 were not evidence while X23 failed without mutation.
- **At `ea7fa9b`:** `tests.test_increment16b_db` over Unix sockets: OK. The three mutants aimed at X23 (`c16b_init_ignores_xdg_data`, `c16b_no_direct_expand`, `c16b_wrong_evidence_route`), class-scoped: all killed by their intended tests (`tests/review_mutants_result_increment_16b_rerun.md`, written by the run). **Running:** the whole suite alone over Unix sockets.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c16b_` mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§4, §12.6, §14.1, §16, §16.1, §17 to §22, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§13, §14.2) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (HC-1, W-18, X5, X6, X23, X25, X31, T17, T64, C-1, V-66) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 (§3.1, §3.4) |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 16 and §4.1 |
| `workplans/active/UPMS_Owner_Questions_13_2026-11-24.md` | `6ed2e5d1f3c56090cc888a3f4201d4385ce14356d3ea9527d1405700b8c17279` | Owner questions 13, not decisions (§4: what comes next) |
| `.dev/runs/s16b/brief.md` | `4e83ac87ee0eed42d1cbc106f0117534c0a4c8548626ce26d966cf71998caa7f` | Claude's brief to Sol (untracked) |
| `.dev/runs/s16b/report.md` | `b15e3becaec20a9d9306422da89e441dc960ee6a4442b4eef5ae2a29718f7803` | Sol's report (untracked) |
| `.dev/runs/s16bf1/brief.md` | `7094451a144f9ecb30185dd7d83a0fb796326c40b3f5e4fb9a329e55b16567eb` | Claude's fix brief (untracked) |
| `.dev/runs/s16bf1/report.md` | `d487d3dfcc3a58b9066f22b7e7f72ebb9bda74aebdfb1ce803c82bdbc5bbba0a` | Sol's fix report (untracked) |
| `.dev/wip/c16b/inplace.py` | `4b9037902628d99807e30e74ff5a53a89af67283400de7a55afe0b2d3047236d` | Claude's in-place mutant runner for tools/egress/guard.c (untracked) |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` | Claude's mutant driver (untracked) |
| `.dev/wt16b/src/upms/README.md` | `fe835f0d975d0b769c0652749534ea4c706ffaa652e2eb2a83493bed55aadd8a` | Subject (changed) |
| `.dev/wt16b/src/upms/_hostcheck_tool.py` | `2abb5be648bfbfbf7e1ed512c3cd3b8acae05e514b992ec6027d72e2386a5c18` | Subject (new) |
| `.dev/wt16b/src/upms/archive.py` | `94c98a97b680dd4395be0485827e77922ba02da90775d5348ff51173df807a43` | Subject (changed) |
| `.dev/wt16b/src/upms/archive_ops.py` | `ef2d381345057a2bb071927cb6063c5a02f8b7354eb6a567fdabc6c6985dfc15` | Subject (changed) |
| `.dev/wt16b/src/upms/authz.py` | `3e986dceadb64e116239b241e7cf0a9bcba87c5cf4dd7ab4a70c10d5230507bc` | Subject (changed) |
| `.dev/wt16b/src/upms/backup.py` | `cf54275be2e8d29a74b2d6836ee86cf5e4b6f71459ca623afefa0994fbb06274` | Subject (changed) |
| `.dev/wt16b/src/upms/backup_worker.py` | `9d7fb501674decb8a3b37fb8a5d618e6bce268dc0098cf43508d4e673f7a1d47` | Subject (changed) |
| `.dev/wt16b/src/upms/capture.py` | `ee548eda6e88f4190bd13ce1dc621a99da12347534a36ca19f36daaae2f3bc3a` | Subject (changed) |
| `.dev/wt16b/src/upms/cli.py` | `cc19f6b8ccc14ac5825afb7a76d98779c78f642a3bbf5dc91b56e7f042773575` | Subject (changed) |
| `.dev/wt16b/src/upms/client.py` | `a90c946c4459bcc0ad0fab3034f3459d3fb87555090c00c2f9a23889bea9674b` | Subject (changed) |
| `.dev/wt16b/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Subject (changed) |
| `.dev/wt16b/src/upms/config.py` | `fd5d24b8a9b1762b05f1a1e7b9a3dfc1bf92f8ebd310e6b5881e3bb59c6b195c` | Subject (changed) |
| `.dev/wt16b/src/upms/coordination.py` | `8f81a918e70f00194d1e6a4f90051bbf92c1043a332c4734fd987c6996d7bf9d` | Subject (changed) |
| `.dev/wt16b/src/upms/daemon.py` | `00a8bf16b1e4ff01bd8808330d7f9a910f5ec88d9356f9a350e5c833f1512a88` | Subject (changed) |
| `.dev/wt16b/src/upms/deletion.py` | `7ea13500cd0e53652932838937ebfc95e0bd6727992d7454ec6e747a8767b83e` | Subject (changed) |
| `.dev/wt16b/src/upms/egress.py` | `ba4d5266aa371e17fef7ab92d4137e9604319650f9983da6459a9f4b976f06c1` | Subject (new) |
| `.dev/wt16b/src/upms/errors.py` | `f9a8d7c3c373a240ce2f70a2037eed245d1abd59c77b495673bccb6821e0295d` | Subject (changed) |
| `.dev/wt16b/src/upms/graph.py` | `798e882c08d310cfd9069230ea5a04415a8b3313341c64631745b4462a48581f` | Subject (new) |
| `.dev/wt16b/src/upms/history.py` | `60c83567bd600fb002ec1e97f09e0f37f3dafa96083c71ad77465f80da35ba0a` | Subject (changed) |
| `.dev/wt16b/src/upms/hostcheck.py` | `5984d6fe12be850a9c5d38f83cd3c27025de0ae9aff158fce11cc63db6cf74a3` | Subject (new) |
| `.dev/wt16b/src/upms/index_jobs.py` | `8eac7aa360528006fe3e10edd96f19f8e5de36a20aa2b331c6dc03797a45eb03` | Subject (changed) |
| `.dev/wt16b/src/upms/process.py` | `45e7c2dbdb6e0ab0e8f5b850f005924799a7aa1b2a0913f1067cc764ed80b7d0` | Subject (changed) |
| `.dev/wt16b/src/upms/protocol.py` | `7e6e7ccea4c5b5314be59ae95c75f8a13a346e742cefd03b857a2314016d2585` | Subject (changed) |
| `.dev/wt16b/src/upms/reads.py` | `f216c0b6aa96b12bafd50f7c5d133309b5449aea73a256339bedffaa820fe624` | Subject (changed) |
| `.dev/wt16b/src/upms/release.py` | `f28e60e1987fc0769d0ce933e3f5a16fa8d34d626df664f6f677043163eff3c7` | Subject (changed) |
| `.dev/wt16b/src/upms/rendering.py` | `311370f89f3613bfe1014c67595c2ead299ca55958efec115c62defe4b747003` | Subject (changed) |
| `.dev/wt16b/src/upms/replica_backup.py` | `80931975ee5d320f5ac453e9c113358f24c56f56b57373fe27af3594a63ddd59` | Subject (changed) |
| `.dev/wt16b/src/upms/resources.py` | `b4eb8d940f6759b13859a15784b5a57f18e091c62a94c5941c41f75774d5c743` | Subject (new) |
| `.dev/wt16b/src/upms/worker.py` | `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef` | Subject (changed) |
| `.dev/wt16b/tests/README.md` | `ed3819326e12387e14c6e3dd1b7f6e3afa0f685709e16f16fe5f0703c5174328` | Subject (changed) |
| `.dev/wt16b/tests/review_mutants.py` | `b32772585023dfd14212611e594b3a2be234a93acea987e222c695461dd3a064` | Subject (changed) |
| `.dev/wt16b/tests/test_deletion.py` | `f8f0f26f578a5ecf8fd5ea892144270d763acf814cd36ad82422e63e26b1f030` | Subject (changed) |
| `.dev/wt16b/tests/test_increment16b.py` | `f30545a834a6cad074295f6ffa542af6583a9c4ba4d434b8c48afa1621295f3b` | Subject (new) |
| `.dev/wt16b/tests/test_increment16b_db.py` | `c23d5d72af40c6d5749ab728e89e29d05c699af5b9bd9674a3e8221f0804a852` | Subject (new) |
| `.dev/wt16b/tests/test_index.py` | `713fa1d352f0e4b86a7ff9f4888ee3cf581fce92ee97b22845c13085ab84edab` | Subject (changed) |
| `.dev/wt16b/tests/test_restore_assembly.py` | `a09a70b361494d517ddd87daef83d09390679f0354b0dbc1a83bd762baa74079` | Subject (changed) |
| `.dev/wt16b/tools/egress/README.md` | `afb849520b7369046edbfaaeb25894d16c5fc252041eff6f261a32b91f4f7d4c` | Subject (new) |
| `.dev/wt16b/tools/egress/endpoints.bpf.c` | `f24bbaf2c80be530ed06bf129bf90b9b5c7d1fbb885e674f407054a680c51977` | Subject (new) |
| `.dev/wt16b/tools/egress/guard.c` | `45c81528cfbd38441eddd1f7747873a20ac1f96ec89557d3f35190ea1e8daa92` | Subject (new) |
| `.dev/wt16b/tools/hostcheck/README.md` | `5ca3debc726ff2d62515b33bfea7aedfb02900f64bfef0097f80d737e5485485` | Subject (changed) |
| `.dev/wt16b/tools/hostcheck/mutants.py` | `ba393d02e24d534ff1d81a56aeb0849e0a8c7cf5323bd88b13bb9dcf1070ca3f` | Subject (changed) |
| `.dev/wt16b/tools/hostcheck/test_upms_hostcheck.py` | `c7689b8a9a47c360f8677b934ce02d6e4d810404c6b5cdc4dfebc4e44caf96e8` | Subject (changed) |
| `.dev/wt16b/tools/hostcheck/upms_hostcheck.py` | `2abb5be648bfbfbf7e1ed512c3cd3b8acae05e514b992ec6027d72e2386a5c18` | Subject (changed) |
| `.dev/wt16b/src/upms/purge.py` | `494f92c56d8af9b9a61ff90ec48c753a021a6e8e75e3a5fc938f3fe3db5fcff7` | Context (unchanged in 16b) |
| `.dev/wt16b/src/upms/lifecycle.py` | `168dea0dfd6a7111126e40836e8ac94a84efc977d4a1b331f3f170bf656af9d5` | Context (unchanged in 16b) |
| `.dev/wt16b/src/upms/overview.py` | `12194c627db8a51aa180ffff8b842128b4da112b80b25d8deeb0df9f001e1546` | Context (unchanged in 16b) |
| `.dev/wt16b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in 16b) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **The command line (§20, §4).** Does every command go through its operation's registered owner connection with direct-entry authentication? Can a deletion be confirmed without the terminal prompt, or with a stale preview? Is a declared file class R and refused as specified?
2. **Disk admission (§16, W-18, X25, X31).** Can capture or indexing proceed below the reserve? Do restrictive controls (barriers, purge) continue at the reserve? Is the reserve measured as D4 says?
3. **Queue and sweep (§16, X6, SC-I16B-01).** Is the priority order right? Is the 20% claim stated truthfully, as built and as limited?
4. **Bounded traversal (§16, core §13, X5, T17, SC-I16B-02).** Is what a truncated traversal did not reach treated as affected for deletion and excluded for lineage, and said so? Is the 1 MiB refusal a conforming bound, or a defect?
5. **The host check (§16.1, HC-1).**
   - Read-only?
   - Never blocking?
   - Owner-only?
   - Does `UNKNOWN` mean what it should?
   - Does it run at start, every 24 h and on demand?
   - Are the status counts right?
   - Did the checker's own changes keep its contract and its 95 mutants?
6. **Egress (profile §3.1).** Does the guard deny what it claims, for descendants too? Is telemetry disabled in every process? What can it not observe on this host?
7. **SC-I16B-01 and SC-I16B-02.** Is each a real defect in accepted authority, a design choice the implementation can make, or a limit?
8. **Tests and mutants.** Do they test what their case names claim? Is the in-place mutant runner sound?
9. **Regression** in the shared modules (`capture`, `daemon`, `deletion`, `history`, `reads`, `index_jobs`, `archive`, `backup`, `release`, `worker`, `committer`), in archive mode (the pilot).

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 16b Review (Claude)` or `# UPMS Slice 1a-core Increment 16b Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of the new readings (I-179 onward).

Then decide **PASS or NO-PASS for increment 16b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
