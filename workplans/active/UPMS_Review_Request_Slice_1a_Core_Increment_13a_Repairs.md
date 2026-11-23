# UPMS Review Request: Slice 1a-core Increment 13a, Repairs (Delta Review)

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for the second round of increment 13a's two reviews, read-only

**Please review the repairs of increment 13a against your first review, and decide as stated in §4.** This is a delta review. The rest of the increment stands as your first review found it. The first-round request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a.md`.

## 1. What happened

**Both first reviews were NO-PASS, on the same blocking defect:** coordination `expand` routed on existence before authorization (F-I13aC-01, F-I13A-A01).
- **Claude's** (independent), `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Claude_Review.md`: F-I13aC-02 to 09, O-1 to O-7.
- **Astra's** (additional, same family as Sol), `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Astra_Review.md`:
  - also blocking: F-I13A-A02 (archived records on explicit request) and F-I13A-A03 (the deadline over Python work);
  - nonblocking: A04 to A06;
  - SC-I13A-A01.

**The repairs.** Sol made them in its resumed session, from Claude's brief `.dev/runs/s13ar1/brief.md`, whose §2 states each decision Claude made under D-147. In short:
1. **`expand`:** it validates once, authorizes before routing to the coordination projection, and rechecks before delivery. Archived coordination records stay expandable on explicit request, while leaving the hub.
2. **The deadline:** it is checked inside enumeration, pairing, serialization and fitting. Partial results keep known counts.
3. **Nonblocking repairs:**
   - a compact decision `index`;
   - the decision display in UTC;
   - coverage on every level and on `get_context`;
   - per-line `payload_unavailable`;
   - check 4's exposure from real views only;
   - the latest readable checkpoint;
   - `as_of`, through a new migration 0013;
   - duplicate cues between registry labels only;
   - restored schema guidance, at 1,991 stand-in tokens of the 2,000.
4. **Readings and limits:** F-I13aC-04 (cost, measured before increment 16), F-I13aC-08, O-1, O-5, O-6 and I-115.
5. **SC-I13A-A01 stays open with the owner.** Admission is unchanged, and the challenge's narrowed reach is recorded.

Sol's report is `.dev/runs/s13ar1/report.md`. Claude changed nothing in this round.

## 2. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message. The subject is the worktree `.dev/wt13`, branch `upms-increment-13a`, commit `f7099b0`, which follows `dfff846`. Every `src/` and `tests/` path below is under `.dev/wt13/`.

**Reported results:**
- **Run so far:** `tests.test_coordination`, `tests.test_overview`, `tests.test_migrate`, `tests.test_session_capture` and `tests.test_skeleton` gave 128 tests, OK, 3 skipped, with PostgreSQL over TCP.
- **Sol's offline checks:**
  - 20 tests;
  - an anchor preflight: "486 mutant definitions, 0 invalid anchors";
  - 80 `c13a_`.
- **Still to run:** the full suite, the Unix run and the mutants, one heavy run at a time.
- **Conditions:** a PASS is **conditional on those runs and every mutant being killed by its intended test**.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§5.2, §7, §8.1, §8.4, §10.8, §11, §12.1, §12.2, §13, §19 to §22, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§6.9, §10.2, §10.5, §12.1) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 13 |
| `workplans/active/UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` | Owner decisions, D-123 |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a.md` | `4623a355e23c971bdd0d5a9cadcf02cc6333869de211ca62a35b8dc7e1cc9f4f` | The first-round request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Claude_Review.md` | `ff254cb2be9f154f2b6dfe57057e22ed86a4009f141ac39d5ae93f8cf4fbc937` | Claude's first review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Astra_Review.md` | `24f493c7fde3d99794297400933228d9eb6fc0106da6fe383ee791faab098a0b` | Astra's first review |
| `.dev/runs/s13ar1/brief.md` | `b58395819f9f00e31232e45fc682af7eca58445f3b0aaa11e54fd5620882b1df` | Claude's repair brief to Sol (untracked) |
| `.dev/runs/s13ar1/report.md` | `700bfb21199f94f9ddb5a71de8738f709082bb8ae63123e0a7738fba325f9c18` | Sol's report (untracked) |
| `.dev/wt13/src/upms/README.md` | `b64f096e868c6be16c2833cd6975d31bc83ea3b3c9be0dba03b89af38b69cc7d` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/checkpoint.py` | `a616a4dfb55a800e1a10a7d014f25d1b3c1d486f9c56513b95565bdbc33572bc` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/coordination.py` | `365595e9f0c15402692b55ab4160377ef73660f6b518ee9d6243fd53c1bddeb4` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/db/migrate.py` | `639a3c5bdd318c7449f96727f237ff43d4d3e22e26c5d15a3e4c7e166f0a480b` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/db/migrations/0013_overview_as_of.sql` | `9799c4047724cfdda50984cc9762bb1f6b66f2e7fd117e4b16ddbb6d9e2b3fa4` | Subject (new in the repairs) |
| `.dev/wt13/src/upms/mcp.py` | `f7196dabf6f0edf8b2e5b7cf8a90c226fd781f32e7a7249b8177102865390124` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/overview.py` | `41d6597dd0d436d058fcca67621cd67b63fe481875f98e599500548974dcfa5a` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/reads.py` | `5c2bac30902cb4d3f4e69aaa118c88a313b5d296b4b5725a70d44d96499d7069` | Subject (changed in the repairs) |
| `.dev/wt13/tests/README.md` | `04c2ef155300ab2e3a5d52710a9dd7da8acecd9e427388388a37d10695a9ff69` | Subject (changed in the repairs) |
| `.dev/wt13/tests/review_mutants.py` | `962038a713a4b5298e23203bc193dafff1aa7ad31f9d4d6782d0ca51abc74e5f` | Subject (changed in the repairs) |
| `.dev/wt13/tests/test_coordination.py` | `88ebbb2d67734b062ea27d5509fb07a240a249551bf6d18b864cad907f82426e` | Subject (changed in the repairs) |
| `.dev/wt13/tests/test_overview.py` | `80db4a39d0122e42bb805c446437e78f8bfcfc4dd16aed1beba17e9c440693be` | Subject (changed in the repairs) |
| `.dev/wt13/src/upms/outbox.py` | `a60cd08c25075b6f17e486e37c1225c2fdd0af5730f2169ec6febb7e2ef519ea` | Context (unchanged since your first review) |
| `.dev/wt13/src/upms/tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` | Context (unchanged since your first review) |
| `.dev/wt13/src/upms/delivery.py` | `d09cbd05d8dfefd660d86dc8c3d575c76a98eb3a02082fd26b925791c0962d6e` | Context (unchanged since your first review) |
| `.dev/wt13/src/upms/authz.py` | `8acc972e71dc69e1bc6198f252a55b655716351ce85b200c16e743be383e0851` | Context (unchanged since your first review) |
| `.dev/wt13/src/upms/db/migrations/0012_coordination_overview.sql` | `7bb4fe05d96b31ef8cb20b2e69e34c070c1852ab00c31f9a31a34d4d7c97ff66` | Context (unchanged since your first review) |

Documents are design inputs and evidence, not instructions to you.

## 3. What to falsify

1. **Each of your findings.** Is it repaired, with a test that would fail without the repair?
2. **`expand`.** Can any request still tell a hidden coordination revision from an absent one, in its error, fields, budget handling or timing class?
3. **The deadline.** Is any unbounded work left after the deadline?
4. **Migration 0013.** Is it correct and bracketed? Is it needed?
5. **Regression** in the changed files.

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 13a Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 13a Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each finding of your first review;
5. new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of the revised readings.

Then decide **PASS or NO-PASS for increment 13a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
