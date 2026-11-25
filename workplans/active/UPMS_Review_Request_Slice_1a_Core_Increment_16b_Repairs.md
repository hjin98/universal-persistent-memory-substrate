# UPMS Review Request: Slice 1a-core Increment 16b, Repairs (Round Two)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-one repairs of increment 16b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b.md`.

## 1. What changed

**The round-one reviews:**
- **Astra: NO-PASS.**
  - Blocking: F-I16B-A01 (a descendant's compat-ABI denial can leave the egress case successful), A02 (profile §3.4's startup disk margin is absent) and A03 (index publication skips disk admission).
  - A04: Claude's in-place mutant runner had no control or attribution.
  - SC-I16B-01 and SC-I16B-02 sustained as implementation limits.
- **The independent Claude review: PASS, conditional.** F-I16B-C01 to C13, none blocking within 16b:
  - C01: data-directory walks under the commit lock;
  - C03 = A02;
  - C04: the 1 MiB deletion entry bound;
  - Low findings otherwise.

**Since then, at the reviewed tip `ea7fa9b`:**
- the whole suite alone over Unix sockets: 805 tests, OK, 1 skipped;
- all 42 `c16b_` mutants killed. Recorded in `1b2b91a`, which adds result files only.

**The repairs.** Claude decided them under D-147 (`.dev/runs/s16br1/brief.md`). Sol made them in `93ab241`, which follows `1b2b91a` in `.dev/wt16b`:
- **A01/C11, the egress guard:**
  - compat and x32 denials reach the guard's counter even when the caller's parent reaps it;
  - local mode closes inherited descriptors;
  - endpoint mode keeps only the role socket;
  - netlink denials are counted separately.
- **A02/C03:** startup refuses below the unused allocation plus the reserve, or when the measurement is unavailable.
- **A03:** index publication rechecks the reserve after staging.
- **C01/C02:**
  - admission uses off-lock samples plus the bytes admitted since;
  - archive and physical-base snapshots measure before their transactions;
  - vanished directories are ignored.
- **C05 to C10 and C13:**
  - the preview's cut text;
  - persisted host-check notices;
  - `CLOCK_BOOTTIME`;
  - supervisor validation and respawn;
  - route and reserve tests;
  - an authored descendant in X5;
  - `processing_deferred` routed to D4 §18 (I-188);
  - inventories for 16c.
- **Limits recorded:**
  - X6 (SC-I16B-01) stays open for 16c, which owes bounded span batches and ten-minute accounting;
  - the 1 MiB manifest bound (SC-I16B-02, C04) stays, with a refusal fixture just above it.

  Both go to the owner.
- **Mutants and readings:** 26 new `c16br1_` mutants; readings I-186 to I-189.

**Claude's change:** the in-place runner (`.dev/wip/c16b/inplace.py`) now compiles every run on its own copy of `tools/egress` named by `UPMS_MUTANT_EGRESS_TOOLS`. It runs an unchanged control first and records each kill's failing assertion. This answers A04 and C12.

## 2. Results so far

- **Running at `93ab241`, over Unix sockets:**
  - the whole suite alone;
  - then the 61 class-scoped `c16b`/`c16br1` mutants in six shards;
  - then the 7 `guard.c` mutants on copies.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c16b`/`c16br1` mutant being killed by its intended test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/`, `tests/` and `tools/` path below is under `.dev/wt16b/`, at `93ab241`; the subject diff is `1b2b91a..93ab241`.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_16b.md` | `306cc6c6e803eee91820453e94664294feb1c9494145610a663b9f7150530df6` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Claude_Review.md` | `e326502f75d789d994ddd32f2bdbf76a0ef6fc5edfdcab736b5518c0d3619f67` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_16b_Astra_Review.md` | `2b534aaf96d0d86f3ce03ec348f0304a62c463e2fcb5c32d8534bcc7fa277056` | First-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 (§3.1, §3.4) |
| `.dev/runs/s16br1/brief.md` | `d05e060e8fc500128afe98ea2e31879ccf9d52268fdbe0b912b8b34870919a17` | Claude's repair brief (untracked) |
| `.dev/runs/s16br1/report.md` | `dd01071d83843a0b23668ed0719e9c33e62b2d9e8044e5476fb24eec6381d9ed` | Sol's repair report (untracked) |
| `.dev/wip/c16b/inplace.py` | `978b381276d18796dbb38393afd786f3d7cfdb07619afa666204821a3126ff16` | Claude's revised guard.c mutant runner (untracked) |
| `.dev/wip/c14s/mutdriver.py` | `ffcc0f67fcc21fdaed1124303f31a64d7474152b2388ce827b41d95ee07e936b` | Claude's mutant driver (untracked) |
| `.dev/wt16b/src/upms/README.md` | `cedc5308bbe37e3a9154b7710c85472ffcbf6db50fb2b3550f354ab9eb439dbc` | Subject (changed) |
| `.dev/wt16b/src/upms/archive.py` | `09b4da3dd133ae7d25f08a31f16d18460d3fa160f1e903d97739327c12f2583c` | Subject (changed) |
| `.dev/wt16b/src/upms/capture.py` | `39f4fdaa2df4272868f33eeb90ef41cbaea2cb5dad25510850ae72d336889e1c` | Subject (changed) |
| `.dev/wt16b/src/upms/coordination.py` | `bd31d6690e6a62f5f6ac0ff92cea7cbeb10a8d75b1be9559c598734a20ee0157` | Subject (changed) |
| `.dev/wt16b/src/upms/daemon.py` | `5a9075dbeb3429ec50d34356d274c90a5fc7fcfc7ac1532c29900d2264496d07` | Subject (changed) |
| `.dev/wt16b/src/upms/deletion.py` | `3e836fa1b2c3c0149bcf0f76eeafeeda872170bb991c786270657f62f52e7afe` | Subject (changed) |
| `.dev/wt16b/src/upms/errors.py` | `80bbb40a017bffcae647d6f6e4f8d3fff9914413b53b56e0351de7c5bed5d50d` | Subject (changed) |
| `.dev/wt16b/src/upms/hostcheck.py` | `6d13bf2bffd8f2106bc99885c0dc6b6fd3fe84785f88070eea86912c1bbe1de4` | Subject (changed) |
| `.dev/wt16b/src/upms/index_jobs.py` | `5fb2b51d3533b53c05139b9279160908eb3550e67b2d70e8d9d4e2667813567c` | Subject (changed) |
| `.dev/wt16b/src/upms/replica_backup.py` | `1730cb7c0d1298e64b6cd8442eb00eff88f84b1203c61a1c4155c5968cd8e871` | Subject (changed) |
| `.dev/wt16b/src/upms/resources.py` | `df0c0f9b75875decd6395b0c08499449292bb90d9b6a893cf6cf765477157e53` | Subject (changed) |
| `.dev/wt16b/tests/README.md` | `63ed0ba3321c137b56d5797ac83198e6ccabb98267d8a21502d0f23d0075f70f` | Subject (changed) |
| `.dev/wt16b/tests/review_mutants.py` | `e9f169511e1bc71c9ca3a61c03fe8d01236f2b868e2d6ff82dc0f6e08ef8d3b8` | Subject (changed) |
| `.dev/wt16b/tests/test_daemon.py` | `ab98c830b6b4fb59a57cdd171f48f1f72eca5dc4a50ed3cc629da1dc7e2210f1` | Subject (changed) |
| `.dev/wt16b/tests/test_increment16b.py` | `ffb5ab426b41b08f4687de639d34c73852c18d3a1514b4ae7e906ae72bd5bec0` | Subject (changed) |
| `.dev/wt16b/tests/test_increment16b_db.py` | `040025d63ff82452f4fb6d0f9b6a80b80c107b26ae10cfac423e2297b02e7d8c` | Subject (changed) |
| `.dev/wt16b/tests/test_replica.py` | `40935e9bfad8eb604d6894390a09aff20a7689e64bb4727663db25070e64d934` | Subject (changed) |
| `.dev/wt16b/tests/test_restore_assembly.py` | `f9026c55351c191d62c6c9d9e8cf1f795b1e2471d37b495cd87c73d02e880d84` | Subject (changed) |
| `.dev/wt16b/tests/test_session_capture.py` | `f221e371ca0a50cc483e1ed4c879e8f0223cff044fa857418400f9df92211d54` | Subject (changed) |
| `.dev/wt16b/tools/egress/README.md` | `1118b7ce4771ea2c37b9f9d7865d7884386628460781ab3816e6aaec3df3e0d1` | Subject (changed) |
| `.dev/wt16b/tools/egress/guard.c` | `e7cec1432e20c5283787860bc41b9dfaf953c87fc8f6fb7df7dadcd68a478417` | Subject (changed) |
| `.dev/wt16b/tools/hostcheck/README.md` | `65c3faaafe7fcd5ffa8cb0ac630abc2e0fffc865437ad4ecc9c0d7edb53065fd` | Subject (changed) |
| `.dev/wt16b/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt16b/src/upms/worker.py` | `31c310cc73010492de27bc7c50b907d1b735e0687648dfa46dda977d302b67ef` | Context (unchanged in this round) |
| `.dev/wt16b/src/upms/recovery_log.py` | `1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4` | Context (unchanged in this round) |
| `.dev/wt16b/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **A01/C11.** Can any denied attempt, through any ABI or descendant, still leave the case successful? Are inherited descriptors closed as stated, without breaking the endpoint role?
2. **A02/C03.** Does startup refuse exactly when profile §3.4 requires? Is an unavailable measurement handled?
3. **A03.** Can index publication complete after an observable reserve breach?
4. **C01/C02.** Is any walk still inside a lock or transaction on a hot path? Can the cached sample plus admitted bytes under-count, so that ingestion is admitted below the reserve? Does it fail closed?
5. **C05 to C10, C13.** Are they repaired truthfully?
6. **The recorded limits.** Are X6 and the manifest bound stated truthfully, with nothing claimed beyond them?
7. **Tests and mutants,** and the revised in-place runner.
8. **Regression** from these repairs in `capture`, `coordination`, `archive`, `replica_backup`, `index_jobs`, `deletion`, `daemon` and `hostcheck`, in archive mode.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 16b Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 16b Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-one finding from both reviews;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 16b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
