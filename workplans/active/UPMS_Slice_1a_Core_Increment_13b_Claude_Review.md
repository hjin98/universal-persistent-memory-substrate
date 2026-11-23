# UPMS Slice 1a-core Increment 13b Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude (Anthropic family), Opus 5.5. This is the independent review named in §6 of the request. The implementation is by GPT-6.2 Sol (OpenAI family).
- **Harness:** Claude Code, as a read-only subagent. I wrote, created, renamed and deleted no file. I ran no test or other program that writes. I used `sha256sum`, `grep`, `sed` and read-only `git -C .dev/wt13b diff/log/status`. I did not open Astra's review of 13b.
- **Date:** 23 November 2026.
- **Subject:** `.dev/wt13b`, branch `upms-increment-13b`, commit `77f86d4` (parent `def7a8c`). The worktree is clean. The diff is 25 files, +1815/−105.

## 2. Files and hashes checked

Every hash matches the request's table.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13b.md` | `b5594e9be4ed9c049a611c8d4478d72c8b57620266c73a4d11aa8328a3d41632` |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Fourth_Repairs_Claude_Review.md` | `24def5fb6b8276c02500f985096faa42f2eed919b63aa9c839ff70f8d2273446` |
| `.dev/runs/s13b/brief.md` | `320dac8b352d5d3702ff462bcbb2f6ba932156c9d86e1f952d58e4f9f1c5f4b9` |
| `.dev/runs/s13b/report.md` | `a7c63b320e88adef58e7de4c7e7344bc9ce8db11b5ee8ca2caee9c620142f4d0` |
| `.dev/runs/s13bf/brief.md` | `2e1db2af224e94b7af5406ea66d871bf64b3ffa8caa51e9ab5c0199dedcee377` |
| `.dev/runs/s13bf/report.md` | `9eaa6da5eae080631d3d4cac79a6b1100a1fe94f4e02431e587a25e3702d0f05` |
| `.dev/runs/s13bf2/brief.md` | `8d10ef93f282f982def70b051733340d1c0d7f79337e350a022327e6416ec67b` |
| `.dev/runs/s13bf2/report.md` | `11b719181727ffa9d7bce88d594c95b2d629df5777f5123723cbb94adb11919d` |
| `.dev/wt13b/src/upms/README.md` | `3aa2a288382ea38c00ae13b04c69cf86f3ddfebf4bfac2b9b8d2ea648b9145c1` |
| `.dev/wt13b/src/upms/authz.py` | `cff04b6daa160ec73f689d6a019a740e3621d196508b811897e7c1defc6f2d33` |
| `.dev/wt13b/src/upms/cli.py` | `435fb5dfb72b905e6d6d87e3cc36a5ab1e96320d896fa4fbe236f1dc84230d90` |
| `.dev/wt13b/src/upms/coordination.py` | `a12345e8eb97145154abb1299b067fde9469540a978b100418433bfb51b7d757` |
| `.dev/wt13b/src/upms/daemon.py` | `53dc7cfe6073e92b2aa05940fc37f2c9a2672ed67598d569cd018e26fe723146` |
| `.dev/wt13b/src/upms/db/migrate.py` | `0977bbcd8ac8dd210e782b04347f71208b8220ddcbad0fc30a373646d4035cfe` |
| `.dev/wt13b/src/upms/db/migrations/0014_lifecycle.sql` | `9c0d5c4088ef594d254e6ee8eb52beb1f0e919ce64e883be3b8312b53b298780` |
| `.dev/wt13b/src/upms/delivery.py` | `9e92505a59496009b685ff5fd2f736010ddb61f83251be97b63a8af6ebaf90d7` |
| `.dev/wt13b/src/upms/history.py` | `d4f6fa14e7aedabd1e7a7e2564cae176ebb26f70de90ec72f9b9ea4f1d7cacff` |
| `.dev/wt13b/src/upms/keys.py` | `15527e3cb74ae214fdfd24f06a067c33be15f2509bb96e7d0c0c40312dba910b` |
| `.dev/wt13b/src/upms/lexical.py` | `261a62d176482d15568b2bb7af0ad6703ae95765a692bc7331fb020d752af2e6` |
| `.dev/wt13b/src/upms/lifecycle.py` | `efd29754607c27e096ac0e18b4faf6cdde1748978310ac8b8759464dc7963833` |
| `.dev/wt13b/src/upms/logged.py` | `5c4937df4f0a4c013ca119d545878f274a875db524b4d6e72f5726c50f08a727` |
| `.dev/wt13b/src/upms/mcp.py` | `c1c3728478817b4d3518ae114f8f92362c9d9787f2fe0150c86ad3e3598e734c` |
| `.dev/wt13b/src/upms/overview.py` | `c899d5a64d369b45967b64872b44c9573291e4c3ce8bcd89188ae42a137ab953` |
| `.dev/wt13b/src/upms/reads.py` | `e0f3c122eac7132d83f6b2bc62895a6d95b75acaccdd1d970f92d6578b7ea2e1` |
| `.dev/wt13b/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |
| `.dev/wt13b/src/upms/restore.py` | `14fd7b382d929caa7c42af1866ead99461aab96844a0439024284e5b7c1413f1` |
| `.dev/wt13b/tests/README.md` | `fac94b0675894cea31ec3dba60d0a2990f0bd717d23e64016ef93924075c7988` |
| `.dev/wt13b/tests/review_mutants.py` | `f62f5d219d23ff27eb0e8aa7281ca70e8b72ac6c56a86c43503ffe23748694dd` |
| `.dev/wt13b/tests/test_index_e2.py` | `07b4dd92997cf8a86f955dfb3959b2f968363b79d2cd37cd341f2627a3080aff` |
| `.dev/wt13b/tests/test_lifecycle.py` | `922eec2436c6638f35e24c4953be86476ae726f42704c138a53aeb8de9bdf428` |
| `.dev/wt13b/tests/test_migrate.py` | `a71a312e58dfa954d9f9a43759932322e51e1cbac3980d5787654f1d11cd90e3` |
| `.dev/wt13b/tests/test_overview.py` | `954a5a24c01028a216a056138807073f4173fa4d1b9b1ff5b9c7aded17b05c4b` |
| `.dev/wt13b/tests/test_skeleton.py` | `c8c4ade5e868c6e13b3ae37aaf91b64c1e9639b4aec9096efd6a84909efe9deb` |
| `.dev/wt13b/src/upms/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| `.dev/wt13b/src/upms/rendering.py` | `d33f9c389b4c01df4518b94a2c80319caeaa37633728b847bf17d87899dbc3da` |
| `.dev/wt13b/src/upms/e2.py` | `f1530ea70d53563da2b2762c26d0e70b02e4979fb4e2870755edc4fa7a04f465` |
| `.dev/wt13b/src/upms/index.py` | `5b44571a12c1e3bcfeef83e3c596a87eb540bf9281aabf58952254c958fa0804` |
| `.dev/wt13b/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |

I also read these for the tension search, beyond the request's table:

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` (matches its ratification record) |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |

## 3. SERIOUS CHALLENGE

**I raise none of my own.**

**Sol's challenge (I-127, V-12's restart oracle): upheld as an evidence wording defect, not a SERIOUS CHALLENGE.**

**The reasoning:**
- D4 §14.2 decides every unresolved operation entry at ordinary start-up. One with no idempotency row runs steps 3 and 4 against current state.
- For a redaction interrupted at `commit.mid_canonical_transaction`, three things survive the restart:
  - the operation entry is durable;
  - the protected stage survives, because `upms_meta.lifecycle_stage` is committed before log admission (`lifecycle.py:226-243`, `logged.py:213-214`);
  - the precondition holds: the target is still current.
- Start-up must therefore install both halves.
- Read literally, V-12's "neither present after restart" contradicts D4 §14.2 at that observation point.
- V-12's intent is unambiguous: C-12.5-4's one-transaction atomicity, against a two-transaction mutant. That intent is realizable and is realized. `test_T04_V12_staging_and_atomic_interruption` (`tests/test_lifecycle.py:345-367`) checks two things:
  - before restart, after the rolled-back transaction: neither half, with the epochs unchanged;
  - after an ordinary restart: both halves together, with the epochs advanced once and the stage consumed.
- A two-transaction implementation would show two revisions before the restart, so the fixture kills it.
- No accepted text is materially false or unrealizable. The texts disagree only on wording.

**Routing:** to the evidence owner, for the next evidence revision. V-12 should read: "after the interrupted transaction, neither half is present; after an ordinary restart, both or neither, both when §14.2 completes the entry."

## 4. Findings

### F-13B-C01 (Medium, blocking): the scope quota refuses correction and redaction barriers, and logs the refusal as a `schema` void

**Location:**
- `src/upms/lifecycle.py:345`: `capture._quota(txn.conn, scope, len(raw))`, in `Barrier._event`, which runs for redaction copies as well as corrections;
- `src/upms/lifecycle.py:327`: the same check, for coordination corrections;
- `src/upms/logged.py:79-80`: `"capture_rejected": "schema"` and `"quota_exceeded": "schema"` added to `VOID_REASON`.

**What the authority requires:**
- D4 §16's scope-quota row cites core §8.6.
- Core 6.29 §8.6: "Capacity is reserved for deletion, correction and quarantine barriers and purge." A reached quota refuses "new nonessential capture".
- D4 §12.5 defines redaction as committing "the original revision's deletion barrier".
- D4 §16's disk row: "barriers, deletion, purge, recovery-log writes and restrictive controls continue".
- D4 §14.1's void reason classes are a closed set: `revision_changed`, `authorization_changed`, `target_absent`, `preview_changed`, `schema`. A quota refusal is none of them.

**Counterexample:**
1. The personal scope has `quota_bytes = 1000` and holds 990 bytes, among them a 500-byte event E that contains a secret.
2. `upms redact` sends `{event_revision: E, remove_spans: [{byte_start: 0, byte_end: 10}]}`.
3. Step 1 passes and the entry is logged. Step 3 computes `used + adding = 990 + 490 > 1000` and raises `quota_exceeded`.
4. The canonical transaction rolls back, and a `void` decision with reason class `schema` is appended to the durable recovery log.
5. E stays active and served. The removal the owner asked for is refused because the instance is full, the case in which core §8.6 reserves capacity for barriers.

The same happens to `correct` at quota, on an event or on a coordination record.

**Bounded repair:**
- Remove the `_quota` calls from `Barrier._event` and `Barrier._coordination`. Barrier commits draw on the reserved capacity, and the disk-reserve rule of §16 still bounds them.
- Remove `quota_exceeded` from `VOID_REASON`.
- Either remove `capture_rejected` from `VOID_REASON`, or record a reading for the step-3 revalidations that can raise it.
- Add one test: a redaction and a correction at a full quota both apply.
- Add a `c13b_` mutant that restores the quota check.

### F-13B-C02 (Medium, blocking): a redaction copy does not carry the original's provenance frame

**Location:** `src/upms/lifecycle.py:379-384`, together with `lifecycle.py:338`. `Barrier._event` writes a fresh `context_frame` for every replacement, including redaction copies (`copied=True`):
- the speaker is the redactor: `principal`, or `session:<actor_session>`;
- `session_id` is the actor's session;
- `frame_time` is the redaction's commit time;
- task, addressees, project and files are all `unknown`.

Meanwhile the `event` row copies the original's `witness_principal`, `session_id` and `observed_at` (`lifecycle.py:353-357`).

**What the authority requires:**
- Core 6.29 §12.5: the replacement is staged "with mapped provenance", and "No model, arbitrary program or caller can use it to strip provenance".
- D4 §5.2: one context frame per event revision (R7.1). Capture writes speaker metadata from the authenticated path: user turns as the principal, tool turns as `unknown` (`capture.py:693-714`).
- D4 §12.5: the copy differs from the original only in removed bytes.

**Counterexample:**
1. An agent session S, with a grant the owner has widened (`write_others`), redacts one byte from a captured user turn U, or from a direct entry D.
2. The replacement's canonical frame states speaker `session:S`, session S, the redaction time and task `unknown`.
3. Its event row still says the human witnessed it, at the original `observed_at`.
4. The canonical store now attributes the user's retained words to the agent session.

Even an owner redacting their own direct entry changes `frame_time` from the original commit time to the redaction time. The frame is append-only and cannot later be corrected. It is latent in 13b only because no product surface reads frames yet; FRAME-1 and later retrieval will.

Related: the copy sets `declarations_state: not_required` (`lifecycle.py:358`) and drops the original's declarations. Dropping them is defensible, since a mention may repeat removed bytes. But `not_required` misstates an agent note whose declarations were `present`. Record a reading: keep the original's state, or use a value that says "dropped by redaction".

**Bounded repair:**
- For redaction copies, copy the original's frame instead of synthesizing one: open the original's sealed frame and reseal it under the replacement, and copy `session_id`, `session_unknown`, `frame_time`, `time_zone`, `frame_scope` and `preceding_turn_refs`.
- Keep the synthesized frame for corrections, whose text the corrector authored.
- Add a frame-equality assertion to `test_T04_X23_boundaries_exact_bytes_map_and_lineage`, and a mutant.

### F-13B-C03 (Low, a reading to record): redaction of a checkpoint is refused

**Location:** `src/upms/lifecycle.py:170-171`: `selected.channel == "task_checkpoint"` raises `capture_rejected{redaction_target}`.

**What the authority says:** D4 §12.5's `redact{event_revision, …}` applies to event revisions, and reading R-2 makes a checkpoint an event. Byte removal from a canonical-JSON payload can break the document, so refusing is a reasonable narrowing. It is unrecorded, though: I-122 does not state it.

**Consequence:** in this slice, a secret in a checkpoint can only be corrected. The old revision then stays readable at `get_history`'s `full` and `excerpt` layers until deletion arrives in increment 14.

**Repair:** record it as a reading, and route the question of how redaction applies to structured checkpoint payloads to D4. Field-level redaction is one possibility. No code change is needed for 13b.

### F-13B-C04 (Low, a limit to record): only the current revision can be corrected or redacted

**Location:** `src/upms/lifecycle.py:81-87` (`_current`).

**Effect:**
- After `v1 → correct → v2`, `redact{v1}` returns `revision_conflict`.
- v1's bytes stay in `get_history` `full` and `excerpt` for every reader who can read the scope.
- D4 §12.5 does not require the target to be current, and core §12.5 treats a whole-event erasure as deletion.

**Repair:** state in I-122 that redaction and correction act on the current revision, and that removing bytes from older revisions needs deletion (increment 14). Carry it as a limit into HIST-1's and T04's closing evidence.

### F-13B-C05 (Low): two mutants remove or move a failpoint instead of modelling their claim

**Location:** `tests/review_mutants.py`:
- `c13b_before_stage_validation` deletes the `redact.after_stage` hook;
- `c13b_redaction_failpoint_after_commit` moves `commit.mid_canonical_transaction` into `finish`.

**The problem:**
- Killing the first shows only that the failpoint fires. It does not show its claim, "interrupted staging cannot publish the replacement".
- The second is closer, but it is not V-12's named mutant ("two transactions").
- I traced `test_T04_V12_staging_and_atomic_interruption`: it would kill the real mutants (two committed revisions before restart; a stage that survives a restart). The tests are adequate. Only the mutants are weak proxies.

**Repair:**
- Replace the first with `expire_stages` made a no-op, so the `stage_count() == 0` assertion catches it, or with the log appended before the stage.
- Replace the second with `_publish` committed through `committer.internal` before the hook, which is the true two-transaction split.

### Observations (non-blocking)

- **O-1 (limit). Overview release check.** `overview.py:403` releases the overview under `route="inspection"`. Its final eligibility check at release commit (`release.py:_commit`) therefore no longer re-checks suppression or inactivity.
  - This is sound only because every such restriction fences first: barriers fence all held and committed rights, and suppression fences proactive rights before assembly could observe the old state.
  - Any later proactive-only restriction that does not fence, such as an archive transition, would bypass it.
  - I-123 should say this.
- **O-2 (limit). Pending acknowledgement in history.** After `barrier_deadline_failed`, the control row already reads `applied`, and `get_history` shows it so. D4 §12.3 calls the request pending.
  - The restriction has taken effect; only the fence wait is incomplete.
  - History cannot tell "acknowledgement pending" from "acknowledged". State it in I-124.
- **O-3 (an unrecorded reading). Checkpoint fallback under suppression.** `checkpoint.latest_rows` picks the first eligible checkpoint, so suppressing a task's latest checkpoint makes `get_context` and `get_overview` surface the previous one.
  - That is sensible after a retraction.
  - After a suppression, it can present a stale checkpoint as the task's state, against §12.2's "the latest checkpoint … is the one projected".
  - Record it, or route it to D4.
- **O-4 (qualification risk). Tool budget (I-126).** The schemas were stripped of types and most descriptions; `upms_expand`'s description is only the data notice. They fit 1,981 of 2,000 stand-in tokens, a 19-token margin, unmeasured with the pinned tokenizer.
- **O-5 (latency).** `authz.rights_on` now runs `rendering.inactive`, three subqueries, on every explicit and proactive evaluation. `lexical.SURVIVING` anti-joins a view that expands `target_refs` of every applied control. Both belong in the pilot-size latency checks before increment 16.
- **Regression notes.**
  - `logged.py` now opens fresh autocommit connections in `run`, `_refuse_unlogged` and `_resolve`. I found no behavioral change.
  - `restore.handlers(tenant_id)` builds `Barrier` handlers without a committer or store. I traced the restore paths:
    - `replay` uses only `apply_decided`;
    - undecided entries are contained;
    - `_reissue` refuses non-permission kinds.
  - So `_publish` is not reachable without a committer in this slice. If increment 14 or 16 makes `apply_live` reachable from restore, pass the committer and store.

## 5. Disposition of the new readings and the scope

| Reading | Disposition |
| --- | --- |
| I-122 | **Accepted with amendments:** it must add the frame copy (F-C02), the checkpoint-redaction refusal (F-C03) and the current-revision rule (F-C04). The staging design holds: stage before log admission, log content-free, one canonical transaction consuming the stage, stage expiry under the operations lock. |
| I-123 | **Accepted.** It must add O-1. Suppression fencing proactive rights goes beyond D4 §13.2, conservatively; D4 §11.2 requires synchronous regeneration for suppression. |
| I-124 | **Accepted.** It must add O-2. I found no leak: a redacted original's body is withheld at every layer, its evidence omits spans and declarations, and unreadable endpoints show as `private source`. |
| I-125 | **Accepted. It settles R4-3 soundly.** A formerly cited interpretation keeps "cites an interpretation" while the reader can inspect it. This agrees with D1 F-31 ("a later correction is never reported as what was held earlier") and D-83. Under D1 F-3b, the author-retraction label applies to the earlier and the later decision. |
| I-126 | **Accepted as a limit** (O-4). |
| I-127 | **Upheld as an evidence wording defect, not a SERIOUS CHALLENGE** (§3). |

**Scope (§1): accepted.** The deferrals match workplan row 13 and the late-dependency table:
- to 14: deletion and purge;
- to 11: SUPP-1's search intents;
- to qualification: the real Codex client for I-2 (b).

CH-3 is realized only for E1 and E2 retirement. Rendering vectors wait for §9.7, and tests/README says so. Under the workplan's §4.1, no case closes here.

## Decision: **NO-PASS** for increment 13b within its stated scope

The decision rests on two concrete counterexamples, each with a small, bounded repair:
- **F-13B-C01:** a redaction or correction refused at quota, against core §8.6 and D4 §16, and logged as a `schema` void.
- **F-13B-C02:** a redaction copy that rewrites the provenance frame.

F-C03 to F-C05 and O-1 to O-5 are limits or records, not blockers.

**What I checked and found sound, so that a delta review can be narrow:**
1. **Barriers (T02 (a)–(d), I-2 (b)).**
   - The correction or redaction control, the barrier-epoch advance, the outbox and `release.fence` commit in one canonical transaction (`lifecycle.py:258-273`), so a barrier and its fence cannot disagree. `apply_decided` fences too.
   - Fenced rights cannot `begin_send`.
   - `wait_for_senders` blocks on `sending` and `uncertain` rights older than the barrier's cutoff.
   - Acknowledgement follows the log's `commit` decision, payload publication and the fence wait.
   - A deadline failure keeps the request retryable against the stored cutoff.
   - A hold always precedes the build's snapshot, so a release assembled before a barrier is fenced and one assembled after it sees it.
   - I found no path by which a committed but unsent release is sent after acknowledgement.
   - The tests capture send-owner bytes for all four branches.
2. **Controls.**
   - `UPDATE` and `DELETE` on `canonical.control` are revoked, and no code updates controls. Suppression and its lifting append rows.
   - Authorization: `authz.require(..., "w")` with the writer-session grant, then `curate` for others' records by direct entry. It precedes `_current`, so a forbidden caller gets no `revision_conflict` and no current revision (V-18).
   - `actor_session` cannot be supplied by a client.
   - Logical arguments exclude delivery context (X31).
3. **Redaction.**
   - Boundaries are validated on UTF-8 character boundaries; overlaps and empty ranges are refused before staging.
   - Retained bytes are byte-identical (a strict UTF-8 round trip).
   - The offset map is `[new_start, new_end, original_start]`, and spans are remapped disjoint and covering.
   - The `redaction_of` edge is recorded.
   - The recovery log carries offsets and identities only.
4. **Effects.**
   - Through the `inactive_revision` view, inactive revisions leave E1 (`lexical.SURVIVING`) and E2 (`index.py:304`). They also leave renderings, through `rendering_retired` and `_rendering_blocked`.
   - The overview lines are recomputed at read time with current eligibility.
   - The checkpoint replacement takes over as latest.
   - Coordination corrections supersede through `_act`.
   - `expand` of a corrected or redacted original is refused, and a suppressed item returns `status: suppressed`.
5. **History (HIST-1).**
   - Every readable revision is listed, each paired with its controls and replacement.
   - An unreadable replacement or referent shows as `private source`.
   - A redacted body is withheld at `full` and `excerpt`; at `excerpt` the changed region pairs old with new.
   - The renderings, declarations and edges in evidence carry no text from redacted originals.
6. **Mutants.** I traced each of the 29 `c13b_` mutants to its intended test. The 27 not named in F-C05 would be killed and show their claims. The count of five killed offline matches the five pure tests.
7. **Regression.** The changes to `authz`, `release`, `delivery`, `overview`, `coordination`, `reads`, `logged`, `restore`, `keys`, `lexical` and the front ends are covered in O-1, O-5 and the regression notes. The old behavior is unchanged where no lifecycle control exists.

Any PASS after repair stays conditional, as the request states, on the full suite, the Unix run (the `SocketBarrier` T02 (c) and (d) branches skip without `pidfd`) and every mutant being killed by its intended test.

## Closing answers

1. **Material findings.** Two blocking:
   - F-13B-C01: quota blocks barrier commits, and the refusal is logged as a `schema` void;
   - F-13B-C02: a redaction copy misattributes its provenance frame.

   Three low: F-C03 (checkpoint redaction refused, unrecorded), F-C04 (current-revision-only rule, unrecorded) and F-C05 (two proxy mutants). Five observations, O-1 to O-5. Sol's V-12 challenge is upheld as an evidence wording defect.
2. **Realized results.** I produced, ran and reproduced none. I reviewed the reported results as documents only:
   - 190 PostgreSQL tests, OK, 5 skipped, over the seven modules;
   - 112 offline tests;
   - the anchor preflight, "539 definitions, 0 invalid anchors";
   - 5 of 29 mutants killed offline.

   **Null envelope:** I examined static source, the diff, the tests and the mutant definitions against the accepted texts. Not examined:
   - live PostgreSQL behavior and timing (the 2 s barrier target, the 1 s write bound);
   - the Unix socket branches;
   - the full suite;
   - mutant execution;
   - the pinned-tokenizer budget;
   - the real Codex client;
   - restore over lifecycle entries beyond the code paths I traced.
3. **Variants.** I evaluated none. I compared alternative readings where the texts allow them:
   - V-12's two observation points;
   - R4-3 keeping versus dropping the label;
   - checkpoint fallback after retraction versus after suppression.

   None was selected by results.
4. **Recorded tensions against D1 and D2.** I relied on D1 F-3b (the label on a withdrawn citation), D1 F-31 (as held then) and D-83.
   - **Searched:**
     - D1 1.22 for F-3b, F-31, correction, redaction, suppression and "tension";
     - D2 1.11 for correction, redaction, suppression, history and withdrawal;
     - the recorded-tension table in §6 of Astra's D1 1.22 review;
     - `history/SEMANTIC_EVOLUTION.md` for F-3b, withdrawn, redaction and suppression;
     - the core and D4 texts for D-83.
   - **Found:**
     - SEMANTIC_EVOLUTION's D-83 entry, "citable, labeled withdrawn records";
     - D2's lifecycle workload row (corrections and redactions at 0.5% per month), a bench parameter.

     I found no recorded tension that defeats F-3b's author-withdrawal label, F-31, or 13b's use of them.
   - **Not reached:** GitHub issues, original owner conversations, and terminology I did not search for.
