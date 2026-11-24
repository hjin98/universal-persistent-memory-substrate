# UPMS Slice 1a-core Increment 14a Review (Claude)

## 1. Reviewer, harness, date

- **Reviewer:** Claude Opus 5.5 (Anthropic family). This is independent of the implementer, GPT-6.2 Sol (OpenAI family).
- **Harness:** Claude Code agent, as a read-only subagent. I wrote no files and ran no tests or programs. I used only reads, grep, `sha256sum` and read-only `git` (`git -C .dev/wt14 diff 07be746 f3f68d1`, `log` and `status`).
- **Date:** 23 November 2026.
- **Instructions:** the review request `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_14a.md`, SHA-256 `d94c3b9948d4bb831dec9390221056e69bbab0ffe3296c72ffd187835b8dbdfe` (verified), and `AGENTS.md`.
- **Subject:** worktree `.dev/wt14`, branch `upms-increment-14a`. HEAD is `f3f68d1` and its parent is `07be746`. `git status` is clean, so the files on disk are the committed subject.

## 2. Files and hashes checked

All 47 hashes match the request's table.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `.dev/runs/s14a/brief.md` | `b3787994d1d1a54b5f4b1829dc17e8b0acc0c47f9ad1a9b404351f8cad2b8ad7` |
| `.dev/runs/s14a/report.md` | `2a7574c58e067c79df47a0bc53d48e883946b8926ae1b22ceb4bf9673465ebe1` |
| `.dev/runs/s14af/brief.md` | `520b499925cb79dc8926fb4e49f15f4fc1af6e834d26bb459fa5bfd71e1b79a8` |
| `.dev/runs/s14af/report.md` | `218137284f782080741187fcfbbd2841371f10a8add1f4f3683ef3bf999936e6` |
| `.dev/wt14/src/upms/README.md` | `4a835645a9627cb8d4f9d450795735a3a48bbb158e40d3b19872bd08807db0ac` |
| `.dev/wt14/src/upms/authz.py` | `87fea6bcede08513d8b3864c8e3a8c14b042232edc0239b5ff053a4cefa879cb` |
| `.dev/wt14/src/upms/capture.py` | `b375106d6bba3c242958c5e9c54c94f5aea81acf5865e4a6ac633f9c90042408` |
| `.dev/wt14/src/upms/checkpoint.py` | `100469ea600b17aa1903b07d74688883ca8922bf4b43b648bfc685ae616be0b7` |
| `.dev/wt14/src/upms/cli.py` | `40815b203772b9a65b0674f20027412fef622e9a8fbdc37c812bfd8337c060a3` |
| `.dev/wt14/src/upms/committer.py` | `56ab54af5a3380032197540bf4c19ae5060caea0c56adf5dafd85bbae0f10c87` |
| `.dev/wt14/src/upms/coordination.py` | `eda158e82278d83da59d7524cdbe8f0769454ed58e6a09c39270ce5ae166c5bd` |
| `.dev/wt14/src/upms/daemon.py` | `46109e5e30dcee0717007b7a92d419950ca38f348d01a19ba47279b8992d3c6d` |
| `.dev/wt14/src/upms/db/migrate.py` | `bb641f154fff470d18525da206988adc395e45fcfc5856666a19903bbcd8c6d5` |
| `.dev/wt14/src/upms/db/migrations/0016_deletion.sql` | `bb032948e9dca634d37f0d50f94af06f8c9c4cf9839ae743775a1545721d02ee` |
| `.dev/wt14/src/upms/deletion.py` | `90610ae572c1629429fc227388aeb0b123295bb42566a2733f3fda3249a498be` |
| `.dev/wt14/src/upms/delivery.py` | `12f693c56fadb0665cd553ee418a7cac99e09c3ba8fc65d82d17e3cb09e0a19c` |
| `.dev/wt14/src/upms/e2.py` | `5bed082e991018d0dc6d9b5ff88c33d4567fae7804ef4b85a307895f48946fac` |
| `.dev/wt14/src/upms/errors.py` | `a039b2539b2a638fa83f423368ec8710f48212060a0a965d142b349e4e5ec240` |
| `.dev/wt14/src/upms/history.py` | `feb1cf40bf608079e8382a7bacf25dcd144d973f27d9cd956a117ff4aabf1d90` |
| `.dev/wt14/src/upms/index_jobs.py` | `7ac82dabaef571ecedff95061d290ce2eebb8560b4cfd00862d4c6f093aef1a4` |
| `.dev/wt14/src/upms/keys.py` | `4477d879c1807673027d1a97b288fd2e1efada43db0d40c401bba4f95811a07c` |
| `.dev/wt14/src/upms/lifecycle.py` | `3ee8f5772a15ef02219c3e48ce4d13437577d69d8306771d0f9b8470025798bf` |
| `.dev/wt14/src/upms/logged.py` | `ce8f68ea8de9e135a84e1c6e956f946917a3f36388b5d8031ec9573bb0e7c380` |
| `.dev/wt14/src/upms/mcp.py` | `b344c206069b22e8ba3817a2f1d9ba6e8d393dce1e17d2b158caedbdb56008ca` |
| `.dev/wt14/src/upms/objectstore.py` | `ba86791967090d5b612740da87ab2ec19b35c68ceee0b965de362a760efd4209` |
| `.dev/wt14/src/upms/overview.py` | `861e01de6c07a86b4d8405dafe5757073b60176c27d5c18343537c44b047d97b` |
| `.dev/wt14/src/upms/purge.py` | `aeffb15e9a48014448711a09a5d2db593b900913b7e82a4c56de4051cff61bc2` |
| `.dev/wt14/src/upms/recovery_log.py` | `fc7970dfbfe12d458da3793fafac3bf6b67a23e8a031736b4217b09dbbca95ee` |
| `.dev/wt14/src/upms/restore.py` | `93c1a917e87633c408be93b4136afc40877457ac23933ffd214d62ecc6f4525c` |
| `.dev/wt14/src/upms/tokens.py` | `e4b8454a7c182c5190e21affc3405827383c8351d5ac0c92e3580a9af3b08005` |
| `.dev/wt14/src/upms/worker.py` | `7cd565fccd25332aa06d5c9a622e9e92125d13f2b2400f3c034959d618b6f7a6` |
| `.dev/wt14/tests/README.md` | `410a4d7ef56997cd2d9da570fe1be5d0c673fbdc9ef985a3f10dbf5155b59d99` |
| `.dev/wt14/tests/review_mutants.py` | `fba52c3f9f9c754d5f72f3ab3d0520ce753ac34bfca5b55e826b88a84c80fe69` |
| `.dev/wt14/tests/test_deletion.py` | `01999af5b7e801b357be841a78ceab37060874b5d09e9644903e19c38cdecae9` |
| `.dev/wt14/tests/test_lifecycle.py` | `fb75d30c99374651489c84eb9798d521047c50fb1b872c67d13593b2524577a2` |
| `.dev/wt14/tests/test_migrate.py` | `fe7646ae8122b3027d7703a71417898c20182e74f0134f2552a937a10694b079` |
| `.dev/wt14/tests/test_skeleton.py` | `d91e6eee020391b0686511ae2d168cb56e3ab5117777f873db4bacf7b215b34f` |
| `.dev/wt14/src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` |
| `.dev/wt14/src/upms/release.py` | `8d62da4228d2d8620555a74c53659ef7020c20bfe832e2e0e88bce50ef45c719` |
| `.dev/wt14/src/upms/backup.py` | `37020f7814ac4a04cb8f7df07f38da2a372bac348a688eb1744aa24c8a53f294` |
| `.dev/wt14/src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |

**Authority sections read:**
- D4 0.51: §5.1, §5.2, §6, §7, §9.2 to §9.6, §12 (all), §13, §14.1, §14.2, §15, §16, §18 to §21, and the §24 readings R-12 and R-14.
- Core 6.29: §12.3 to §12.6.
- Annex 6.28: R8 and R10 to R12.
- Evidence 1.53: T02, T03(a), T04, T55, T84, T112, T150, T153 to T155, T168, T17, BULK-1, GRANT-1, KMS-1, OV2, CH-3, BK-1, BK-2, BK-4, BK-7, BK-8, X8, X11, X30, X31, V-6, V-57, V-58, V-65, D2-status, and the C-12.6-1 to C-12.6-30 rows.
- Workplan: increment 14's row and §4.1.

## 3. SERIOUS CHALLENGE

**I raise none of my own.**

**Disposition of Sol's challenge ("deletion confirmation can disclose a hidden dependency change"): not sustained as a SERIOUS CHALLENGE. It is sustained as an implementation defect (F-1).**

The authority is consistent and realizable under a reading that both texts support:
- **D4 §12.6, first paragraph:** the preview returns its effects "limited to what the caller may read". The token binds "the plan, the digest of the target revision set, the caller's authorization context and the preconditions".
- **"Any effect" in the confirm paragraph** is therefore an effect of that preview, which is by construction a readable effect. The authorization context is the caller's own.
- **Core §12.3** requires that "a preview discloses nothing about scopes the requester cannot read".
- **Evidence X11** separates the two cases:
  - a readable added note must give `preview_changed`;
  - a dependent "under a tag the requester lacks" must only "never appear in the preview".
  - Nothing requires `preview_changed` for a hidden change.
- **D1 F-53** binds "the set the command would act on". Hidden authored descendants are not acted on, because they survive.
- Comparing hidden descendants buys no safety. The fresh preview cannot show them, and the next confirmation proceeds regardless.

The reading should be recorded as a D4 reading for the owner to ratify. It does not need a D3 or D4 change.

One residue does need D4: renderings that the deletion does act on but that the requester cannot read (F-5).

## 4. Findings

### F-1 (blocking, high): the confirmation digest binds effects and rights the caller cannot read, so `preview_changed` discloses hidden activity

**Location:**
- `deletion.py:167-183`: `snapshot()` builds `digest` over `selected` and over:
  - `affected`, including derived units the caller cannot read;
  - `effects`, every result of `_descendants`, readable or not;
  - `rights` for every scope in `scopes`, including scopes reached only through hidden effects.
- The digest is compared at `deletion.py:238`, `:431` and `:481`, and at `purge.py:247` (execution of a due bulk deletion).

**Counterexample (in this slice, F-MULTI):**
1. Owner P1 sets `other r` on scope S1. P2's agent session reads P1's record X and saves note N1 in P2's scope S2 with a referent declaration to X. P1 cannot read S2.
2. P1 runs `upms delete X`. The preview shows X and the fixed line; N1 is in `effects` but not in `visible`.
3. P2 saves a second note N2 that cites X.
4. P1 confirms and gets `preview_changed`, with a fresh preview whose visible rows are byte-identical.

P1 has learned that someone wrote a record citing X in a scope P1 cannot read. The same signal appears for a bulk deletion as a `cancelled`/`preview_changed` status at `execute_at`. Repeating "preview a bulk deletion, confirm, cancel" turns it into a repeatable oracle on another principal's activity.

**Repair (bounded):**
- Compute the comparison digest over:
  - the targets;
  - the units acted on (see F-5 for the hidden-rendering residue);
  - the visible rows;
  - `bulk`;
  - the caller's rights on the target scope and on the scopes of the visible rows.
- Drop hidden descendants, and the rights of scopes reached only through them.
- Keep replaying `fresh["units"]` as now (`deletion.py:434`).
- Add X11's "separately" branch as a test: add a hidden dependent between preview and confirm, and the confirmation commits. Keep X11 (i) and (ii) refusing.
- Add a mutant that puts hidden effects back into the digest.

### F-2 (major): capture admission uses a code D4 does not define and refuses captures indefinitely once a deadline has passed

**Location:**
- `purge.py:22-27`: `admission` matches any deletion in `LIVE_STATES`, `purge_failed` included, with `barrier_at + 23 h <= now`.
- It is called at `capture.py:557-558` and `capture.py:644-645`.
- The code is registered at `errors.py:13`.

**Counterexample:**
1. A deletion's E1 body fails authentication, so `_rewrite` raises `InvalidTag`. Each tick then records `purge_failed` (`purge.py:282-300`).
2. From 23 hours after its barrier, every capture returns `purge_backpressure`.
3. That continues for as long as the failure lasts, which can be indefinitely. The status gives the owner no remedy; a rebuild that retires the segment would clear it.

This conflicts with the authority in two ways:
- D4 §12.7 (and D2 §13's maintenance row) throttles ingestion *before* purge would miss its target. Once the target is missed, the refusal serves no purpose.
- `purge_backpressure` is not among D4 §18's codes, and no reading records it. I-136 names the throttle but not the code. I-14's precedent uses `capture_rejected{reason}`.

**Repair:**
- Admit against deletions that are not `purge_failed` and whose `barrier_at + 24 h > now`.
- Return `capture_rejected{reason: "purge_backpressure"}`, or record a reading and route the new code to D4.
- Add a test: a `purge_failed` deletion past its deadline does not block capture.

### F-3 (major, may be scoped as a limit): the preview omits checkpoints that cite a target through their reference lists

**Location:** `deletion.py:99-130`. `_descendants` finds citations only through:
- `prior_revision`;
- ancestry edges, including exposure;
- declarations;
- `key_ref`;
- decision `basis_records`.

A checkpoint's `decision_refs`, `obligation_refs`, `artifact_refs` and `confirmed_work[].evidence_refs` exist only inside its encrypted payload (`checkpoint.py:13-38`). No row or edge records them.

**Counterexample (single user):**
1. `upms save-checkpoint` with `confirmed_work: [{"text": "...", "evidence_refs": [X]}]` and `artifact_refs: [X]`. Direct entry carries no exposure edge.
2. `upms delete X`. The preview lists X only, although D4 §12.6 requires "checkpoints … citing" X.
3. After purge, the checkpoint's projection shows "input deleted" (`checkpoint.py:134`). That proves the dependency existed and was never previewed.

The same gap applies to an agent checkpoint that cites an identity never released to its group.

**Repair:** either of these.
- Record the non-protected reference lists (`decision_refs`, `obligation_refs`, `artifact_refs`) as identity rows at capture, and decrypt checkpoints in the preview only for `evidence_refs`.
- Or discover checkpoint citations at preview by decrypting the checkpoints of the affected scopes, under core §14.2's traversal bound, with a truncation treated as affected (D4 §16).

Add a T84 sub-stimulus. If the owner prefers, record it as a stated limit of 14a and name the increment that owns T84's checkpoint branch.

### F-4 (minor, may be scoped as a limit): `deletion_status` lists only the requester's own releases

**Location:** `deletion.py:594-601` filters `r.principal = caller.principal`.

**Counterexample:** P2's session expands X under `other r`. P1 then deletes X. The status's `releases` omits that exposure, although D4 §12.6 and D2-status require "releases outside UPMS by session", and core §12.4's honest claims "name" it.

**Repair:** list every release over the units by identity (release, session, state, time, with no content), or state the limit in the status.

### F-5 (major, route to D4): renderings are cascaded without authorization on them, and link-only renderings are deleted

**Location:** `deletion.py:71-84` cascades renderings through `of_revision`, through `edit_link_refs ?|`, and through ancestry. `deletion.py:165-167` checks the deletion right on targets only.

**What is justified, and should be recorded as a reading:** cascading through `of_revision`. A rendering's payload is the original span with insertions (`capture.py:539`), so it is a copy of the target's bytes.

**What is not justified:** deleting a rendering of *another* record merely because an insertion links to the target. Its payload holds none of the target's bytes, and core §12.3 keeps authored items and restricts who may delete.

**Counterexample (single user):**
1. Session B renders its own note Y, with an insertion linked to X, a record written by session A.
2. Session A, with the default `write_own` grant, deletes X.
3. B's rendering of Y is deleted. GRANT-1's protected property ("a session cannot delete another session's record") is bypassed.

Under F-MULTI, P1's deletion also acts on P2's renderings in P2's scope, which P1 cannot see. That conflicts with D1 F-53's "shown before confirmation".

**Repair:**
- Cascade only through `of_revision` (and the `renders` edge).
- List link-only renderings as authored descendants marked "input deleted".
- Record the `of_revision` cascade as a reading.
- Route to D4 the case of a cascaded rendering the requester cannot read. Choose one: refuse with indistinguishable handling, retire its representations through `serving.rendering_retired` while purging its payload, or accept it as a stated limit.

### F-6 (minor, limit): the whole-scope test counts records the caller cannot read

**Location:** `deletion.py:58-59`, `:149-150`, `:180`. `bulk` is shown at `deletion.py:247`.

**Counterexample:** an explicit selection of at most 100 records covering every record the caller can read returns `bulk: false` exactly when hidden records exist in the scope. That is a one-bit existence signal.

**Repair (conservative):** classify as bulk when the targets equal the *readable* population.

### F-7 (minor, limit): a confirmation token is neither single-use nor expiring

**Location:** `deletion.py:203-209`; `tokens.py` (`LIFETIMES["deletion_confirmation"] = None`).

**Counterexample:** confirming a bulk preview with two different `request_id`s schedules two deletions. Cancelling one leaves the other to execute. No privilege is gained, because the session could preview again.

**Repair:** one deletion per preview result. A second confirmation returns the first's `deletion_id`.

### F-8 (minor, limit): a failure in one due deletion stops all purge work

**Location:** `purge.py:225-226` and `:252-255`.

**Counterexample:** a scheduled deletion falls due in a `restore_unresolved` scope. `ops.run` raises `restore_unresolved`. The exception aborts every tick before `_live` and `_completion`, so no other deletion is purged or marked missed. They are then reported as `purging`, which is T168's named failure.

Separately, `daemon._purge_deletions` lets any exception outside its caught tuple end the thread.

**Repair:** catch and record per-deletion errors in `_execute` and continue. Log, then continue, on unexpected exceptions.

### F-9 (minor, belongs with BK-5 in 14b): the untracked-copies line is conditional

**Location:** `deletion.py:615-620` shows the line only when an archive, staging copy or unresolved copy exists. D4 §12.6 and C-12.6-28 carry it "until `complete`". An archive can still be written before `purged_live`.

### F-10 (minor, tests and mutants): four gaps

1. No mutant isolates the commit-time recheck (`deletion.py:480-482`). `c14a_preview_stale_selection` removes the prepare-time check and makes the commit-time check pass, so its kill shows only that some check exists.
2. No test or mutant reaches the not-before-`execute_at` guard (`deletion.py:477-479`, C-12.6-16). The restart test shows only that the controller selects nothing early.
3. No hidden-dependent stimulus exists (X11's "separately" branch).
4. BULK-1's 1,000-revision stimulus is absent, as stated. `c14a_bulk_due_changed` shows the cancel path, not non-execution, which `apply_live` provides.

The other 26 `c14a_` mutants would, if killed by their named tests, show their stated claims.

### F-11 (limit, I-134): the ingestion identity ignores `source_revision` at lookup

**Location:** the tombstone binds `source_revision` (`deletion.py:94`), but `_ingested` looks up with `None` (`capture.py:300-304`).

This is latent today, because every capture path stores a null `source_revision`. A revision-bearing adapter would bypass I-131. I-134's claim of the full "message/revision tuple" is overstated until this is fixed.

### What I checked without findings

- **Preview paging and the final-page token:**
  - the token is issued only on the completing page, and its release must be `sent`;
  - continuations chain through sent releases;
  - the binding is written only on the final page.
- **Confirmation:** re-evaluated in `prepare` and again under the canonical transaction.
- **Bulk:** scheduling at plus one hour, cancellation and its too-late refusal, and re-evaluation at `execute_at`.
- **Barriers:** log-first barriers; tombstones and the fence in one transaction; acknowledgement only after a durable `commit` decision and the end of the fence.
- **Fencing:** held and committed rights are fenced. `sending` and `uncertain` rights hold the acknowledgement, through T02 (a) to (d) on the delete path.
- **Status access:** grant-checked by principal, by session (V-65) and by scope read.
- **E1/E2 rewrite:**
  - publications begun before the barrier fail the epoch check;
  - later builds exclude tombstoned spans;
  - non-published bodies are removed at the final step.
  - Filtering is equivalent to a rebuild over the same range and versions, so D2 §3.4's covering summary holds.
- **Primary payload, staging, canonical fields and the registry HMAC:** removed.
- **Redelivered sources:** refused, including after replay.
- **Key destruction:** blocked by an archive pin, open unresolved copies, archive and staging holders, non-archive backups and derived in-use versions.
- **Start-up:** `complete_destructions` runs at start (`daemon.py:145`).
- **KMS outage:** the interim receipt is restricted to `{deletion_id, status}`.
- **Regression:** the shared-module changes in authz, history, checkpoint, coordination, overview, committer, lifecycle, mcp, cli and tokens are consistent with 1 to 13b. The redaction route now acknowledges through `deletion.finish`.
- **MCP descriptions:** they still state that memory is data (§19).

## 5. Readings and the split

**Readings:**

| Reading | Disposition |
| --- | --- |
| I-132 | Accepted, amended by F-1. F-7 is a limit. |
| I-133 | Accepted. |
| I-134 | Accepted, with F-11 as a limit. |
| I-135 | Accepted. |
| I-136 | Not accepted as written (F-2). The one-hour margin is acceptable as a default. |
| I-137 | Accepted. |
| I-138 | Accepted. During an outage the caller receives `payload_unavailable{kms}` for a barrier that is enforced, so the status is authoritative. |
| I-139 | Accepted as a limit. |
| I-140 | Accepted. |

Readings that are missing and should be recorded:
- the cascade to renderings (F-5);
- the release filter in the status (F-4);
- the population used for whole-scope classification (F-6);
- the throttle's error code (F-2);
- the visible-effects reading of D4 §12.6 (§3 above).

**Split:** acceptable under D-147 and §4.1, with three conditions.
1. Increment 14's exit criterion moves explicitly to 14b or later: every deletion surface reported, with P-9 and T168 recorded against 24 h under D-128.
2. Tier A purge has no owner, so it needs one named: the A surface, CH-3's vector branch and the A part of V-6. The README places it "when those stores exist", but neither 14b nor 15 lists it.
3. X8's "result records among the surfaces" branch and BK-5's standing line (F-9) are listed for 14b.

## Decision: **NO-PASS** for increment 14a within its stated scope

The decision rests on F-1's concrete counterexample. It is a disclosure that core §12.3 states as a guarantee ("discloses nothing") and that X11 and C-12.6-5 own, and its repair is a few lines. I do not think it is better stated as a limit.

F-2, F-3 and F-5 should be repaired in the same round. F-3 may instead be scoped as a stated limit with a named owner. F-4 and F-6 to F-11 may be stated as limits.

A delta review of the repairs should suffice. Any later PASS remains conditional on the full suite, the Unix run and every mutant being killed by its intended test.

## Closing answers

1. **Material findings:** F-1 (blocking); F-2, F-3 and F-5 (major); F-4 and F-6 to F-11 (minor or limits). My disposition of Sol's challenge is in §3.
2. **Realized results:** I produced and ran none. I reviewed reported results only, as reported and not reproduced: 267 PostgreSQL tests OK with 5 skipped; 115 offline tests; 580 anchors; 5 of 30 mutants killed offline. P-9 was not run.
   - **Null envelope, examined:** the full diff `07be746..f3f68d1`, all of `deletion.py`, `purge.py`, `0016_deletion.sql` and `test_deletion.py`, the diffs of the other modules and tests, the mutant table, and the context code paths listed in §4.
   - **Null envelope, not examined in depth:** `delivery.read` internals; restore replay beyond the handler wiring; overview projection internals; unchanged 1 to 13b modules outside their call sites; the Appendix B rows other than those cited; and all runtime behaviour (performance, P-9, concurrency under load).
3. **Variants:** I evaluated no analysis or parameter variants. I compared two readings of D4 §12.6's "any effect" (literal versus visible) and chose one, with the reasons given in §3.
4. **Recorded tensions against D1 and D2:**
   - **Searched:** D1 1.22 F-53 and F-7a; D2 1.11 §3.4 item 2 (summaries under deletion) and §13's lifecycle and maintenance rows; `history/SEMANTIC_EVOLUTION.md`; and `workplans/active` for "preview_changed", hidden dependents and F-53.
   - **Not reached:** the owner decision records D-128 and D-179 in full; the predecessor review records of D1 and D2; and anything outside the repository.
   - **Found:** no recorded tension. F-53 supports the visible-effects reading for dependents that survive. It is in tension only with deleting renderings the requester cannot see (F-5, routed to D4). D2 §3.4 is satisfied by the rewrite, which rebuilds the summary from surviving content.
