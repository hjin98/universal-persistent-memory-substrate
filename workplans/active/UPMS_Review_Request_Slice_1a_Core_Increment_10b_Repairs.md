# UPMS Review Request: Slice 1a-core Increment 10b, Repairs (Round Two)

25 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-one repairs of increment 10b and decide as stated in §5.** The scope, authority and pending owner rulings are as in `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md`.

## 1. What changed

**The round-one reviews were both NO-PASS:**
- **Astra:** F-I10B-A01 to A04.
  - Restriction tags were ignored on the label path.
  - Correction cleanup missed abandoned A staging.
  - Sentence breaks did not follow UAX #29 SB5.
  - Foreground E5 bypassed admission inside a canonical transaction.
  - SC-I10B-01 to 03 were sustained, and 04 reclassified as a policy limit.
- **The independent Claude review:** F-C10B-01 to C10.
  - C01 (High): one tagged record halted A publication for its whole scope.
  - C02 to C04: Medium.
  - SC-I10B-01 and 04 upheld for D4.

**The repairs.** Claude decided them under D-147 (`.dev/runs/s10br1/brief.md`). GPT-6.2 Sol made them in `48535e6`, in a new worktree `.dev/wt10b2`, branch `upms-increment-10b2`, from `af1cd50`:
- **C01:**
  - A jobs exclude processor-ineligible revisions and their renderings;
  - they record the exclusions in coverage;
  - they publish the rest.
- **A01/C04, A04/C02:**
  - incoming and stored labels pass explicit processor-tag checks;
  - stored labels are embedded by background jobs with committed manifests (`label_index.py`);
  - the caller's own label is embedded before commit, under processing admission and a 1 s deadline, and revalidated at commit (reading I-196, routed to D4 with SC-I10B-02).
- **A02, C06:**
  - correction clears abandoned A bodies and retires their keys;
  - CH-3 and V-6 now use rendering vectors in a later APPEND segment.
- **A03, C05, C10:**
  - SB5 is applied both ways, using the `regex` package 2026.9.29 (Unicode 18.0.0) from the environment;
  - table rows are kept across blank lines and at end of text;
  - comments are corrected.
- **C03:**
  - same-version MERGE and REBUILD carry vectors forward;
  - the projected size is checked before inference, with APPEND as the fallback.
- **C07 to C09:**
  - per-chunk coverage for oversized renderings;
  - the version-1 manifest;
  - the processor binding by model SHA-256.
- **Records:** migration 21; readings I-196 to I-198, which retain SC-I10B-01 to 04 for D4 and the evidence owner, T111 included.

**Sol's own runs:**
- PostgreSQL 16.15 over Unix sockets with the model bound: 85 focused tests passed.
- All 47 `c10b_` mutants and four re-anchored regression mutants reached their intended behavioral assertions.

Claude changed no code.

## 2. Results so far

- **The first run at `af1cd50` was stopped** before it finished, superseded by these repairs.
- **Running at `48535e6`, over Unix sockets with the model bound:**
  - the whole suite alone;
  - then all 47 `c10b_` mutants, class-scoped.
- **Conditions:** a PASS is **conditional on the whole suite passing and every `c10b_` mutant being killed by its intended behavioral test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message. Every `src/` and `tests/` path below is under `.dev/wt10b2/`, at `48535e6`; the subject diff is `af1cd50..48535e6`.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_10b.md` | `158be2bfc8e686c0b6c2f5d7a6a6af7827365a71e616a92af6c0c369bac68edc` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Claude_Review.md` | `91d5f411f80cdfbaf9ee0e14444572fc53d4ecf8eaea49439dde31366696bc7a` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_10b_Astra_Review.md` | `2dac37b4860ff84816d27b33aa297eca2a640ae21210782e19cf4aa2459022a4` | First-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `.dev/runs/s10br1/brief.md` | `7503f58f3aa00bdd78a5e3c38bcd541f715f89ff7c8f9c42e29f188b046beffd` | Claude's repair brief (untracked) |
| `.dev/runs/s10br1/report.md` | `c5902f42f69302807b6efec5127a99763a75941718fb2b09feb0b0666f26c4b9` | Sol's repair report (untracked) |
| `.dev/wt10b2/src/upms/README.md` | `96f6bde324cb38168eef4728e62db49f4c470f3321b92138d89f92f7a02829ff` | Subject (changed) |
| `.dev/wt10b2/src/upms/chunks.py` | `f76b0b241cc99043928f168b15b7b13415ab5180c823df5d0b1aa6cbc7384784` | Subject (changed) |
| `.dev/wt10b2/src/upms/coordination.py` | `1ee42c4404ab9d49dfb69f354bf5f9114912619c31f3867d67dfe4dba0b7f91f` | Subject (changed) |
| `.dev/wt10b2/src/upms/daemon.py` | `cf3e8e00d7b6534ad61b6ebcec960ab3c5ad7833ffad4a6ac60edae4af2d9342` | Subject (changed) |
| `.dev/wt10b2/src/upms/db/migrate.py` | `4bb54107a6fbfa0590148a72ee83ee62fd43cbb3b3891bfd8d212c2106dc8582` | Subject (changed) |
| `.dev/wt10b2/src/upms/db/migrations/0021_embedding_coverage.sql` | `ec2b451858bdf1d2700248731f899572b7acfd6f31cb1ecd4414d59272a05334` | Subject (new) |
| `.dev/wt10b2/src/upms/deletion.py` | `ad4bbe6bebe42b8606680bdc088a8b7cd3bead3eeb8b7a44335f3bf6f7dfe8f3` | Subject (changed) |
| `.dev/wt10b2/src/upms/embedding.py` | `76a19276dd1a1301cd5e7de13021beaed92ffa192ff6a9cfa7ec14c14030d338` | Subject (changed) |
| `.dev/wt10b2/src/upms/index_jobs.py` | `f62d3c1d7bc0b8305e6157e0af3e3d3d7eca792f255933488d259b0d23708164` | Subject (changed) |
| `.dev/wt10b2/src/upms/label_index.py` | `b6cb34ed0631cdc23f3b19dc6b6b5a4b01018b2559c411fa1b11a0c98eddca08` | Subject (new) |
| `.dev/wt10b2/src/upms/purge.py` | `9aa85ca5d463e432e0497c2bc97d98c78ba84a3a2c861ba47ee3ba0e187207a7` | Subject (changed) |
| `.dev/wt10b2/src/upms/reads.py` | `7bc283140daf77dd47193256c47a3ce62b58ee13a5151536412d0e404283ae2e` | Subject (changed) |
| `.dev/wt10b2/src/upms/similarity.py` | `0457f6459b8f7e515dc3812213b356aee8a4ac1754722121e37f3e6a703694a7` | Subject (changed) |
| `.dev/wt10b2/src/upms/worker.py` | `e26ccc954f4eae5803084a2d3d0a561c561b4185a4083e377ae2d38cf7bd0df5` | Subject (changed) |
| `.dev/wt10b2/tests/README.md` | `0d152e1dd7e504874d7cb8f375c45ca15650c4111304d7e2c6f4584eb4d9bc4f` | Subject (changed) |
| `.dev/wt10b2/tests/review_mutants.py` | `3e6ff99315b8b1f6d4d2181c9d43abc83f2b2914fe7082f5af82602912071946` | Subject (changed) |
| `.dev/wt10b2/tests/test_increment10b.py` | `28e6da25b619fdd9955b4f16b74f83eb9d444aa9167ce8912a0a4ca9fb188745` | Subject (changed) |
| `.dev/wt10b2/tests/test_increment10b_db.py` | `205eccbbba829455e49e8b958baceb9e257c45231d942597d4363e03f02ae69f` | Subject (changed) |
| `.dev/wt10b2/tests/test_index.py` | `d381e1e30f9fa048c7fc436853ce4974d7133be32a63b60dbf612ec45e27c559` | Subject (changed) |
| `.dev/wt10b2/tests/test_migrate.py` | `f371433d6edbfcb7353b5a611dbbfaec9cf992a194ad10485a9dcd6c752780f6` | Subject (changed) |
| `.dev/wt10b2/src/upms/committer.py` | `f06f6a5dd66a7dd02b316a7d06d52f4af7381eb832a249410be7d788ae3bf276` | Context (unchanged in this round) |
| `.dev/wt10b2/src/upms/resources.py` | `64c075f4814f9bd064b256d768f54b093ffb045bb3a513d863b6571031cedae5` | Context (unchanged in this round) |
| `.dev/wt10b2/src/upms/keys.py` | `4fd7224591da9135522c1f20dd110148b7dbc95bbcf151c8cceee07d85db584f` | Context (unchanged in this round) |
| `.dev/wt10b2/src/upms/index.py` | `92e03972c57133fab43581c03ffcb13ea8d963199cf3260d61cb303a0a5a8f7e` | Context (unchanged in this round) |
| `.dev/wt10b2/tests/base.py` | `57768bdd130ea21e415f387b98381a4dd0a0fbc28212d57909340160f4fc8f0a` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **C01.** Can any processor-ineligible revision, or a rendering of one, still reach E5 or a published A body? Is the exclusion reported in coverage? Can it halt publication?
2. **A01/C04 and A04/C02.**
   - Can a label reach E5 against its tags?
   - Can foreground inference still block the commit path or bypass admission?
   - Is every stored-label input covered by a committed manifest before E5 receives it?
3. **A02.** Can any abandoned A body or its key outlive a correction?
4. **A03 and C05.**
   - Do the sentence boundaries now follow UAX #29 for the pinned Unicode version?
   - Is a table's row rule kept?
5. **C03.**
   - Is carry-forward sound across versions, deletions and corrections?
   - Is the cap projected before any inference?
6. **C07 to C10.** Are they repaired truthfully?
7. **The readings I-196 to I-198.** Do they state SC-I10B-01 to 04 truthfully?
8. **Regression** in E1 publication, `reads`, `deletion`, `purge`, `worker` and `daemon`.

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 10b Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 10b Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each round-one finding from both reviews;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 10b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
