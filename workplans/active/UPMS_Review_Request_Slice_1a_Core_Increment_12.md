# UPMS Review Request: Slice 1a-core Increment 12, Session Capture and Declarations

23 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review increment 12 against D4 0.51, annex 6.28, profile 0.60, evidence 1.53 and the approved workplan, and decide as stated in §6.**

## 1. The increment and its scope

Workplan increment 12 is "Session capture and declarations":
- **D4 scope:** §8.1 `capture_turn` and `save_checkpoint`; §8.2 start-up recovery of interrupted publishes; §4.4 per-session grant revisions.
- **Main cases:** T64-sum, C-1, T150 (capture part).
- **Also touched:** T55, GRANT-1 and C-2.
- **Done when:** "Captured turns carry frames and declarations, and interrupted publishes recover at start".

Under §4.1 no case closes here; the increment realizes branches.

**Increment 11 comes after 12, by a regular decision (D-147).** The workplan's execution dependencies (§5) let 12 go first: only 13 needs 12. Increment 11 (retrieval) needs increment 10b's tier A in part, and the owner's answers on the delta's definition and the `via` values.

**Claude's scoping decisions (D-147), in the brief `.dev/runs/s12/brief.md` §2:**
1. **`capture_turn`:** profile 0.60 binds MCP-only capture (D-141). `capture_turn` is built as an `upmsd` operation callable only by a session-log adapter principal named in configuration, **off by default**. No Codex session-record parser is built; the adapter is qualification work.
2. **T64-sum's coordination branch** waits for increment 13.
3. **GRANT-1's lifecycle branches** (correct, redact, delete) wait for increments 13 and 14.
4. **C-2's mirror branch** waits for increment 15.

## 2. Who wrote what

- **Implementation:** written by GPT-6.2 Sol (OpenAI family, Codex) from Claude's brief. Sol worked in the worktree `.dev/wt12`, branch `upms-increment-12`, commit `e007ea3`, which follows `1dd9fa6` (increment 10a's final state).
- **Integration:** Claude changed nothing.
- **Reviewers:**
  - **This review (independent):** a Claude reviewer, outside Sol's family.
  - **Additional, not independent:** Astra (GPT-6, OpenAI family, the same family as Sol).

**The subject is the worktree.** Every `src/` and `tests/` path in §3 is under `.dev/wt12/`. The main checkout's `src/` is increment 10a's, still under its mutant run.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file.** Do not run tests or programs that write. Return your review record as your final message.

**Reported results:**
- **Run so far:** `tests.test_session_capture` and `tests.test_migrate` gave 36 tests, OK, 1 skipped, with PostgreSQL over TCP in Claude's sandbox.
- **Not yet run:**
  - **the full suite and the owner's-terminal Unix run:** they wait for increment 10a's mutant run to finish, so that two heavy runs never share the machine;
  - **the mutants:** the 46 new `c12_` mutants and every earlier mutant on a file 12 changed, run after that.
- **Filing:** the results go with your review, as `tests/review_mutants_result_increment_12.md` and a suite note.
- **Conditions:** a PASS is **conditional on the full suite, the Unix run and every mutant being killed by its intended test**.
- **Sol's own checks:** `py_compile`, 54 offline tests, and an anchor preflight: "391 mutant definitions, 0 invalid anchors". Sol rebound seven earlier anchors that its edits had moved.

**Sol raised two possible SERIOUS CHALLENGEs**, given here in its words. Claude has not dispositioned them; please do.
1. "Checkpoint expansion. D4 §12.2 requires the canonical payload to carry its numeric commit position, §5.1 requires opaque client-visible watermarks, and §10.8 calls for the whole revision at full detail. ... Public `expand` refuses checkpoint revisions pending a D4 ruling on their presentation."
2. "Newest-backup recovery. D4 §8.2 step 7 calls for startup recovery from the newest backup holding the payload. §§14.4–14.5 require a recovery private key supplied for an authorized restore. ... This increment recovers local stages and reports unrecoverable local payloads."

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§4.3, §4.4, §5.2, §7, §8.1, §8.2, §8.4, §10.8, §12.2, §13, §19, §20, §24) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | Accepted retrieval annex 6.28 (R7.2) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted profile 0.60 (§3.2) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 12 |
| `.dev/runs/s12/brief.md` | `8263b61419395f9c9d7a69da2592a1f8c4b5529ba84ca2b0f32f7655ae5671be` | Claude's brief to Sol (untracked) |
| `.dev/runs/s12/report.md` | `a2a2dea9f7dc0fd93553f0ac44ffcc6ef50d314db62f3f7e9b661e9e59ab29df` | Sol's report (untracked) |
| `.dev/wt12/src/upms/README.md` | `86d7d0e388a3cf0e6656940b45640d94bc2ba47868a14731b2d83d7a3dddff4f` | Subject (changed) |
| `.dev/wt12/src/upms/authz.py` | `ec12cbc8840e6fb7d770f4ab032835d5fcc84bff19c4fdb707359bad905924e1` | Subject (changed) |
| `.dev/wt12/src/upms/capture.py` | `7ffad4379c04a14a5678e5b8f39f26ac3e1d264eedfe6564d6dd12935560e617` | Subject (changed) |
| `.dev/wt12/src/upms/checkpoint.py` | `ef110a791e15d422525e80f9611fddaa3939c1efccb7eeb9ec66f327c36fdd3a` | Subject (new) |
| `.dev/wt12/src/upms/cli.py` | `63292d958525537147db84a613b44ccab9b6aa3b876c3e8e0b29b56b5b811a05` | Subject (changed) |
| `.dev/wt12/src/upms/config.py` | `2e453db44d24aa519bbb7b70f6f57557c7178196ad88a23234c78f5d73eea893` | Subject (changed) |
| `.dev/wt12/src/upms/daemon.py` | `bd1f8fcff40d7726595ded020348eed5119e84e291b64e2ef6719177f5883366` | Subject (changed) |
| `.dev/wt12/src/upms/db/migrate.py` | `878544d33c5f87b04e99fd58d5e565909bb032d77816418040bcd788b1986475` | Subject (changed) |
| `.dev/wt12/src/upms/db/migrations/0011_session_capture.sql` | `9369fd8b6a94d75ff9c9bad76d34bf473f6b641f3c110548f652945f89a7d6e2` | Subject (new) |
| `.dev/wt12/src/upms/delivery.py` | `9d97924638f12e3dda2abda56ca6c7df1b86a459c04df3a47531b55a00b1dba7` | Subject (changed) |
| `.dev/wt12/src/upms/logged.py` | `5233f34f01ff4b41cd3cf9a6a13f450acc3015a22e0d4e141f1cdf5960d0383d` | Subject (changed) |
| `.dev/wt12/src/upms/mcp.py` | `0dae083a0c8f94019d743e3ff9e856df470b769d47f9d717021b462359a27280` | Subject (changed) |
| `.dev/wt12/src/upms/objectstore.py` | `dde6c8fc999f59fb2bbacb70f4378b925783c0ca6b1a9c6d37ad0e264992c855` | Subject (changed) |
| `.dev/wt12/src/upms/reads.py` | `91184b19f863847412e2db2d2440be231e930f180ba9045bbdca6b2c905002e4` | Subject (changed) |
| `.dev/wt12/src/upms/restore.py` | `07047d0b3ee17fc04f5aa1477b68554e4c2afe1c1450087b7d5223cc66979f68` | Subject (changed) |
| `.dev/wt12/tests/README.md` | `d1a85521241f8322aaeb385124693aa927c41c75dba73b7e14f0ef21aa886f94` | Subject (changed) |
| `.dev/wt12/tests/review_mutants.py` | `30abaa70f8c82b1b07acd533587ac1bf422930f0b7794bc28ec07e3e320a6fe6` | Subject (changed) |
| `.dev/wt12/tests/test_migrate.py` | `c366d7399348997517ced62fb357f7abade9b1a922ae3f4d8fda2b8518293fda` | Subject (changed) |
| `.dev/wt12/tests/test_session_capture.py` | `41c00de9c1e41b78b1fd0c358002bf9ae538c1b74de8dc1baa22a15e1c772760` | Subject (new) |
| `.dev/wt12/tests/test_skeleton.py` | `13f1c3da4c42f3a9ea32b398324334c3f2b47580bd704d40329188c470d6dbb2` | Subject (changed) |
| `.dev/wt12/src/upms/release.py` | `316a7578a2b555ce461a2602c7786c2ab9c76f39e148c52e51a6608e864c2dd0` | Context (unchanged) |
| `.dev/wt12/src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` | Context (unchanged) |
| `.dev/wt12/src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` | Context (unchanged) |
| `.dev/wt12/tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` | Context (unchanged) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. **`save_checkpoint` (§8.1, §12.2, R-2; I-105 onward).**
   - Are declarations required on every path (X1)?
   - Are the model-derived classes, the exposure edge, encryption and the accounted acknowledgement as `save_note` has them?
   - Is direct entry class A per typed span?
   - Is the latest checkpoint per task the projected one, and is unevidenced `confirmed_work` marked as claimed?
2. **`capture_turn` (§8.1, R7.2 case 2, profile §3.2).**
   - Can it be reached when the adapter is not configured, or by any other principal?
   - Are the classes R, M by the model-derived rule, and X as stated?
   - Is a turn without declarations committed as `missing` and counted, never refused?
   - Are frames carried?
3. **Start-up recovery (§8.2; C-2, V-29, W-14).**
   - Can an acknowledgement precede the rename?
   - Does recovery complete the rename and serve the payload?
   - Are staging names run-owned, and is cleanup limited to expired runs?
   - Is a lost payload `payload_unavailable` and listed, never invented?
4. **Grants (§4.4, §7; GRANT-1, V-18, V-21, W-5).**
   - Is the default grant as §4.4 states?
   - Can a grant change through MCP, or a session gain `manage`?
   - Are revisions append-only and log-first?
   - Does `explain_access` name the grant?
   - Does authorization precede revision checks?
5. **Sol's two challenges.** Are they serious, or readings and limits?
6. **The tests and mutants.**
   - Do the tests test what their case names claim?
   - Would each `c12_` mutant, if killed, show its claim?
   - Are the seven rebound anchors faithful?
7. **Regression** against increments 1 to 10a, in particular in `capture.py`, `daemon.py`, `authz.py`, `mcp.py`, `reads.py`, `delivery.py`, `objectstore.py`, `logged.py`, `restore.py`, `cli.py` and `config.py`.

## 5. The reviewer's procedure

Apply independent implementation review as SSDP 7.2.1 describes it. Reconstruct what the authority requires, without relying on the readings' rationale, then compare the assembled code with it.

## 6. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 12 Review (Claude)` or `# UPMS Slice 1a-core Increment 12 Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE, including your disposition of Sol's two;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of the new readings and of the scoping in §1.

Then decide **PASS or NO-PASS for increment 12 within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
