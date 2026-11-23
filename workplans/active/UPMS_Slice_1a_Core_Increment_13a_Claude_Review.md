# UPMS Slice 1a-core Increment 13a Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family, model Opus 5.5 (`claude-opus-5-5`). This is the independent review the request's §6 names "(Claude)". I am outside the implementer's family (GPT-6.2 Sol, OpenAI).
- **Same family:** I share a family with the author of Claude's two integration fixes. My assessment of those two lines is therefore not independent; Astra covers them independently.
- **Harness:** Claude Code (Claude Agent SDK), running as a read-only subagent. I used file reads, grep, `sha256sum` and read-only `git -C .dev/wt13`. I wrote no files, ran no tests and ran no program that writes.
- **Date:** 23 November 2026.
- **Independence:** `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Astra_Review.md` exists. I did not open it.

## 2. Files and hashes checked

Every hash below matched the request's table. The worktree `.dev/wt13` is at `dfff846`, whose parent is `8a9f796`, and `git status --short` was empty. I reviewed the full diff `git diff 8a9f796 dfff846` (23 files, +2417/−76).

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a.md` | `4623a355e23c971bdd0d5a9cadcf02cc6333869de211ca62a35b8dc7e1cc9f4f` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_12_Repairs_Claude_Review.md` | `9baeb7eca9019df55d9b5a0a49626e571ad4c8664c8fdca8e5334a31d3d6379b` |
| `.dev/runs/s13a/brief.md` | `6a7ce2daaaa424f8c33426108eb73f71b07615fa2f89a4d1513e9207df2a2f22` |
| `.dev/runs/s13a/report.md` | `22034bcf1e616e0b8fef7b96878e77bf6db105f29987af53cba60fad8376ed0e` |
| `.dev/wt13/src/upms/README.md` | `547c4ad8c8b12c7e9516e0e8b675c679be8ace7dbef1416eebffe3c714e3afc8` |
| `.dev/wt13/src/upms/authz.py` | `8acc972e71dc69e1bc6198f252a55b655716351ce85b200c16e743be383e0851` |
| `.dev/wt13/src/upms/capture.py` | `a9b19ae85fd7ab6d993fc2d70aba796e6b0e9541c850d0c35b8d3c73795692de` |
| `.dev/wt13/src/upms/checkpoint.py` | `e323ac0458af81e152aea207366fae0b8ec91ed5e81dfe8c229bd820e31072db` |
| `.dev/wt13/src/upms/cli.py` | `a5aede9282df14ac152d3872369cfa2110a0a56abc92e82cb6d3135c4e00bdb3` |
| `.dev/wt13/src/upms/coordination.py` | `0e40c320e61f042d125b9342993fa11ceb0b7ef7b56b83d8469ea6b19e60bb11` |
| `.dev/wt13/src/upms/daemon.py` | `4fd0a1aa41bdf6f8bb652c41b0fd9b54f155172eb556bb77481f103ecac49ecf` |
| `.dev/wt13/src/upms/db/migrate.py` | `af527bb10559ce9fc52ca19130d5e7b83357bb28517095061e5680fc2ae2200d` |
| `.dev/wt13/src/upms/db/migrations/0012_coordination_overview.sql` | `7bb4fe05d96b31ef8cb20b2e69e34c070c1852ab00c31f9a31a34d4d7c97ff66` |
| `.dev/wt13/src/upms/delivery.py` | `d09cbd05d8dfefd660d86dc8c3d575c76a98eb3a02082fd26b925791c0962d6e` |
| `.dev/wt13/src/upms/index_jobs.py` | `9da19201ebd1a2d4393216689d731b4d31f44101f3dec905d3c40cd8506fce04` |
| `.dev/wt13/src/upms/mcp.py` | `5a4489a9cddde6d26886adb3c44204684a3bf22afe89dc8a7e0a0cf5ab037ce1` |
| `.dev/wt13/src/upms/overview.py` | `fffac0b0ad81be477c091f38ed2ac2e91d802934ab2cd66f9ff7aa70fd8f14c7` |
| `.dev/wt13/src/upms/reads.py` | `4dfff0ea9de3ed76960e68c803a8598d4ad476b86f9daabe55396f3f7b9157c5` |
| `.dev/wt13/src/upms/release.py` | `2eebf734c6b04a595aa4c5eeeb0b340a091f5d83df8a93111cb66b6e8e6f5947` |
| `.dev/wt13/src/upms/rendering.py` | `d33f9c389b4c01df4518b94a2c80319caeaa37633728b847bf17d87899dbc3da` |
| `.dev/wt13/tests/README.md` | `a1e8a5fc8d6039734810cbfde68cf5d70f93a49a42a38411c4705b21f9bf023e` |
| `.dev/wt13/tests/review_mutants.py` | `3b4deb9d95c1dd6f2a2e6b1d965c0f782cf737c94a23d43e6f8069e1e376d3a7` |
| `.dev/wt13/tests/test_coordination.py` | `9de243f19da02285d0f113d30434463b5d988adf90ce3d36bdbdbf0a8612cc31` |
| `.dev/wt13/tests/test_migrate.py` | `819f8421f39678a914fb5c71ca8017bd6b3ca6b6b60035219a1391d0facfa9fe` |
| `.dev/wt13/tests/test_overview.py` | `43066fa536ccb1b1a4d269d4f89f309296c7974ecb68d24c059039eb0705e566` |
| `.dev/wt13/tests/test_session_capture.py` | `0cf12b1c2629f9f7e151c8a71f17caf399e97e4539beb3afcf8271a20620018f` |
| `.dev/wt13/tests/test_skeleton.py` | `e48b1eb360619742a13c4fc769f8a8b543b61c115268243403974f76a45d4e47` |
| `.dev/wt13/src/upms/committer.py` | `af34d7cf6435dab5fa94524a0c98a4a3ff00bf609589eb1c26e4c633f74023e5` |
| `.dev/wt13/src/upms/outbox.py` | `a60cd08c25075b6f17e486e37c1225c2fdd0af5730f2169ec6febb7e2ef519ea` |
| `.dev/wt13/src/upms/tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` |
| `.dev/wt13/tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` |

## 3. SERIOUS CHALLENGE

**I raise none of my own.** F-I13aC-01 below is an implementation defect against unambiguous authority, not a defect in the authority.

**My disposition of Sol's challenge (I-120): sustained in a narrowed form, routed to D4, with a D3 question. It does not block 13a.**

1. **The oracle is real.**
   - A `new` key choice whose identifier equals an unreadable registry entry's identifier is refused: `coordination.py:170-171` returns `revision_conflict{duplicate_key}`.
   - For a system key the same collision gives `not_found_or_unauthorized` (`coordination.py:165-168`).
   - The same request against an absent identifier creates the key.
   - The caller therefore learns that a protected identifier (italic in D4 §5.2) exists. Core 6.29 AC1 and F3 allow existence to be released only with current `read` and within restriction tags.
2. **What is actually reachable in this build is narrower than the challenge states.**
   - **Write-only callers cannot reach it.** A caller with write but no read (core §7.3.3) never gets as far as `_new_key`: `offer_result` requires scope `read` (`coordination.py:572`), so no offer page is ever released, and `_admit_offer` refuses `key_offer_incomplete`.
   - **Tagged keys remain.** They exist because `_new_key` copies the writer's restriction tags onto the new key (`coordination.py:176`, `tags=tags`). This choice is not stated in I-113. No tag has semantics in this slice, so a tagged key is unreadable to everyone, its writer included.
   - **Deleted keys are latent.** An `identifier_hmac` that survives a key's deletion would let a caller test for a deleted identifier. This is increment 14's.
   - **Materiality in Slice 1a-core is low.** There is one human user and a personal scope. The disclosure reaches only the owner's own sessions, about the owner's own unreadable entries.
3. **The authority question is genuine.**
   - D4 §5.2 makes `(scope, system, identifier)` unique without regard to readability.
   - Core §5.4 lets "any `write` holder" extend the registry.
   - AC1 and F3 forbid existence leaks.
   - Neither D4 nor D3 says whether a caller may test equality against restricted or deleted identifiers. Core does take such a position elsewhere: for objections, D-92 says existence is "not promised confidential".
4. **Route.**
   - **D4 §5.2 and §12.1 must choose one of:**
     - (i) uniqueness among the entries the caller can read, so a collision with a hidden entry gets a distinct identity;
     - (ii) registry keys carry no writer-set tags in this slice;
     - (iii) an explicit statement that write holders may test identifier equality, the D-92 pattern.
   - **D3 must say** whether core §5.4's contributor right reaches the registry.
   - **13a needs no repair.** The implementation keeps the explicit D4 constraint and does not patch around it, which is correct. I-113 should state the tag inheritance, and increment 14 must purge `identifier_hmac` with the key.

## 4. Findings

### F-I13aC-01. Medium, **blocking**. Coordination `expand` routes on existence before authorization, so refusals tell an unreadable coordination revision apart from an absent one (D4 §7.2; core AC1, F3; T14).

**Location:**
- `.dev/wt13/src/upms/daemon.py:642-657`: `op_expand` checks `canonical.coordination` for the revision with no authorization, then sends coordination revisions to `overview.get`.
- `overview.py:252-256`: `get` validates arguments against its own set.
- `overview.py:258-268`: `get` applies a scope-level `require_scope` before any record authorization.
- `delivery.py` `read`: the zero-bound branch returns `envelope_only` before `build`, and so before `authz.require` (`overview.py:304`).
- By contrast, `reads.expand` runs `check_args` and then `_eligible` (`reads.py:290`, `:306`) before `delivery.read`.

**Counterexample.** Let C be a coordination revision the caller cannot read. Under this slice's no-semantics rule, one with a restriction tag will do, or any record at all for a session without `read`. Let N be `new_id()`.

| Request | Answer for C | Answer for N |
| --- | --- | --- |
| `upms_expand{revision, span: 0}` (also `neighbors: 1`) | `plan_invalid{reason: argument}` | `not_found_or_unauthorized` |
| `upms_expand{revision, chunk}` | `plan_invalid{reason: argument}` | `plan_invalid{reason: chunk_unavailable}` |
| `upms_expand{revision, max_content: 0}` (also once the task allowance is spent) | `budget_limited` envelope | `not_found_or_unauthorized` |
| From a session granted `write_own` without `read` (I-110; core §7.3.3): `upms_expand{revision}` | `forbidden` (`overview.get` finds no readable scope and calls `require_scope(home, "r")`) | `not_found_or_unauthorized`, as for any event revision |

D4 §7.2 requires "the same error … with the same fields, for any caller without `read`". The repository has treated `expand`'s uniform refusal as a repair item before: increment 10a's third repairs restored `r.kind = 'event'` for this purpose.

**Bounded repair:**
1. In `op_expand`, run `reads.check_args(args)` first, for both paths.
2. Route to the coordination projection only when `authz.readable(conn, caller, revision)` holds in the routing snapshot. Otherwise take `reads.expand`, which refuses uniformly.
3. In the coordination path, check `authz.require(…, "r")` before `delivery.read`, mirroring `_eligible`.
4. Add a test that compares the four pairs above, and a `c13a_` mutant that routes on existence alone.

### F-I13aC-02. Low to medium; non-blocking (repair with F-01). The L1 overview omits the identical-key coverage statement.

- **Location:** `overview.py:375`, `coverage = COVERAGE if level == "L0" and operation != "expand" else None`.
- **Authority:** core 6.29 §6.9 says "every overview that shows coordination records states that conflict detection covers identical keys only (§10.5.1)". D4 §11.1 requires it on L0 and is silent on L1, so the code must meet the core's wider rule.
- **Counterexample:** `get_overview{level: "L1"}`, with any open coordination record, returns coordination lines with `coverage: null` and no statement in the text.
- **Repair:**
  - State the coverage on every `get_overview` level, and on `get_context`, whenever a coordination line is present.
  - Assert it in an L1 test, and add a mutant.

### F-I13aC-03. Medium; non-blocking, to repair before increment 16. One unavailable payload fails the whole overview.

**Location:**
- `overview.py:189-190` (`reads._text` for recent A/M events at `excerpt`);
- `overview.py:146` (`checkpoint.project` reads each open task's latest checkpoint);
- `coordination.py:648-649` (`_open` for each coordination record and key).

None of these catches `payload_unavailable`. The exception leaves `build`, `delivery.read` cancels the right and re-raises it, and `_view` returns it as the refusal.

**Counterexample.**
- Take an event at most 7 days old, of class A or M, whose committed object is missing at startup with no stage, so I-109 lists it in `status.payload_repairs`.
- Every `get_overview` and `get_context` at the default `excerpt` layer then returns `payload_unavailable{object}` for 7 days.
- The same holds indefinitely for an open task whose latest checkpoint has lost its object.
- It also holds for any coordination record whose unit key is no longer live, which is what increment 14's key destruction will produce.
- Core 6.29: "a missing committed payload causes explicit unavailability and repair". That means the affected item is marked unavailable, not the whole hub.

**Repair:**
- Catch `payload_unavailable` per line, and render that line as a locator with `availability: payload_unavailable`.
- Add a test with a removed object.

### F-I13aC-04. Medium; limit for qualification. Overview cost is proportional to total state, not to the gap, and the deadline fallback cuts the hub without a count or a continuation.

**Location:**
- `overview.py:197-219`: the overlay issues a `set_config` and a `record` query per outbox commit, plus `usable` (several authorization queries) per revision. With no checkpoint it walks the whole outbox history (it stops only at a checkpoint cut, `:204-205`) in order to count earlier changes.
- `overview.py:189-190`: `excerpt` decrypts every recent A/M payload, one unwrap and one object read each.
- `overview.py:312-324` and `:378-381`: on deadline the response holds at most 8 lines, with `total` and `remaining` null and no continuation.

**Counterexample.**
- An instance with no checkpoint has a few thousand historical commits.
- `cut()` reports a gap of zero (`:130-140`), yet assembly exceeds 200 ms.
- Every L0 read is then `stale: true, partial: true`, holds at most 8 lines, and cannot be paged.
- D4 §11.3 ties stale results to the case where "the budget cannot cover the gap". OVL-1 names "a hub cut without a count" as a failure.
- The 200 ms bound does include "a whole L0 assembly", so the outcome is arguably within the letter. That is why I state this as a limit.

**Repair:**
- Compute the overlay and its earlier count with set-based SQL: one join over `outbox` and `record`, eligibility in bulk, or a count kept in `hub_change`.
- Where the count is known, return it with a continuation from the fallback.
- Measure L0 assembly at pilot size before increment 16.

### F-I13aC-05. Low; non-blocking. The decision display still renders the effective interval in the database session's time zone. Claude's UTC fix is incomplete (same-family assessment).

- **Location:** `coordination.py:674`. `display` interpolates `{interval}`, a psycopg `TimestamptzRange` whose `__str__` uses `str(datetime)` in the session zone and prints `None` for an open bound. Line 668 renders the structured `effective_interval` through `_utc`, correctly.
- **Counterexample:** with session `TimeZone=America/Chicago` and the interval `["2025-01-01T00:00:00Z", null]`:
  - the structured field is `["2025-01-01T00:00:00+00:00", null]`;
  - the display is "… effective [2024-12-31 18:00:00-06:00, None)".
- **Consequence:** the projection is not deterministic across database configurations, which affects the fingerprint and the token count.
- **Repair:**
  - Build `display` from `bounds`, using UTC and the word "open" for `None`.
  - Assert the display in `test_DEC1_…`.

### F-I13aC-06. Low; reading needed. An empty key offer is committed as a content release and then counts as exposure for check 4.

**Location:**
- `coordination.py:298-302`: any `content` release in the group counts as exposure.
- `coordination.py:610-618`: `offer_result` releases an empty offer as a content release with `released_revisions = []` (I-114).
- D4 §13.1 and §10.10 treat a response without memory text as a size-only entry.

**Counterexample.**
- Under the per-session binding, or on a fresh instance, session S has had nothing released.
- S sends `record_coordination{kind: decision, key: <unique>, decision: {status: recorded, …}}`.
- The offer is empty and is released as content. On the second call, `_decision_exposure` finds that release and sets `releases:G@p`.
- The `recorded` decision is accepted, although UPMS released no memory record to S.
- D4 §12.1 says: "A decision taken without any UPMS view is recorded as `reported`". Under the conservative binding, check 4 is almost always met anyway.

**Repair, one of:**
- count for check 4 only releases with released revisions or hub lines;
- state a reading that a key-offer page is a UPMS view.

### F-I13aC-07. Low; documentation. I-116 says "latest readable"; the code shows the latest checkpoint only if it is readable.

- **Location:** `checkpoint.py:100-110` (`DISTINCT ON` picks the latest regardless of eligibility) and `overview.py:339-342` (the latest is then filtered by `usable`).
- **Counterexample:** checkpoints c1 then c2 for task T, with c2 unreadable to the reader. `get_context{task_ref: T}` returns no checkpoint and the overlay of the last 7 days. It does not return c1, as I-116 states.
- **Consequence:** increment 14's deletion of a latest checkpoint will hide its task the same way.
- **Repair:** choose one behavior, state it in I-116 and test it.

### F-I13aC-08. Low; reading needed. `get_context{task_ref}` omits the L0 hub's other lines.

- **Location:** `overview.py:344-358`. With a `task_ref`, only that task's checkpoint, the coordination lines and the overlay are assembled. Controls, recent events and other open tasks are left out.
- **Authority:** D4 §10.8 gives the 25% share to "the L0 hub and the task's latest checkpoint".
- **Repair:** state this in I-119 as owed to increment 11, or include the L0 lines.

### F-I13aC-09. Low. The overview carries no as-of time.

- **Authority:** core §10.5.1 lists "coverage and as-of" among L0's contents. D4 §21 answers "how old is it?" with the watermark.
- **Problem:** the watermark is opaque (`overview.py:372`), so a person cannot read an age from it.
- **Repair:** add `as_of`, the UTC `committed_at` of the cut position.

### Observations (non-blocking; limits or notes)

- **O-1, writer-set tags.** `restriction_tags` is newly accepted on coordination writes from MCP and the CLI (`mcp.py` `_WRITE_OPTIONS`; `coordination.py:213-217`), and new keys inherit it.
  - No tag has semantics in this slice, so a tagged record or key is unreadable to everyone permanently.
  - This also widens I-120. Either state it as a reading or refuse writer tags in this slice.
- **O-2, cues on system keys.** `possible_duplicate_key` is also derived between system-of-record keys (`coordination.py:689`), for example between identifiers `#41` and `#42`. §12.1 item 2 speaks of a "new registry key whose label" is similar. This is within §23's heuristic latitude, but I recommend restricting cues to registry labels.
- **O-3, page continuation.** Overview and offer continuations recompute at the current snapshot and refuse on any fingerprint change (`overview.py:369-370`). The token's position is not used. Any commit between pages, or a line crossing the 7-day or overdue boundary, forces a restart. This is a liveness limit, consistent with I-106's earlier design.
- **O-4, write-only callers.** A session with write but no read cannot record coordination at all, since `offer_result` requires scope `read`. Core §5.4 lets "any write holder" extend the registry. This is a limit for D4 to settle together with I-120.
- **O-5, index-key rotation.** The uniqueness digest uses the live `scope_index` key (`coordination.py:157-159`). Rotating that key would silently defeat both duplicate detection and system-key reuse. Whoever builds rotation must rekey or revalidate these digests.
- **O-6, T55's `db-choice`/`database` pair.** None of the three lexical criteria match this pair: their edit distance is far above 2 and they share no token. That part of T55 depends wholly on 10b's embedding criterion and should be named as such, not only "translated labels".
- **O-7, MCP descriptions.** The tool descriptions were shortened to fit 2,000 tokens. `_DECLARATIONS` lost `minItems` and its item schema, and `upms_record_coordination`'s schema has no `required` list. The server still enforces both, so this is guidance only.

## 5. Dispositions of readings I-112 to I-120 and of the split

| Reading | Disposition |
| --- | --- |
| I-112 | **Accepted.** Session-level authorship follows D4 §4.1 ("attributed to … the agent session acting for the user"). As a consequence, a `write_others` grant never lets a non-authoring session close or supersede; only `curate` does. That is conservative, since it produces more conflicts and never a wrong closure. |
| I-113 | **Accepted, with O-1, O-2 and O-5.** The tag inheritance onto keys must be stated. |
| I-114 | **Accepted, with F-I13aC-06.** The empty offer's content release needs a reading or a narrowed check 4. |
| I-115 | **Accepted, with F-I13aC-05.** The rule that a recorded decider must be the caller, and the decider-as-ID constraint, are sound. Hiding "cites a withdrawn record" from a reader who cannot read the basis or the withdrawal is a defensible reconciliation of D1 F-3b ("every projection") with core AC1; it should be stated as such. |
| I-116 | **Accepted, with F-I13aC-07** to correct. |
| I-117 | **Accepted as a correct design.** Lines are recomputed from canonical state, and the catalog is progress bookkeeping only. Its cost is F-I13aC-04. |
| I-118 | **Accepted, with F-I13aC-03 and F-I13aC-04.** The 13b obligations are correctly stated. |
| I-119 | **Accepted, with F-I13aC-02 and F-I13aC-08.** The kebab-case CLI writes beyond D4 §20's list are a reasonable concretization: direct-entry coordination is needed for V-22. |
| I-120 | **SERIOUS CHALLENGE sustained, narrowed (§3).** |
| **Split** | **Accepted.** Together, 13a and 13b cover increment 13's row. Correction, suppression, redaction, the barriers and T02, OV2, SUPP-1, T04, HIST-1 and I-2 (b) go to 13b; the embedding criterion goes to 10b (add O-6); retrieval, search and history projections go to 11. The README's not-yet-implemented list states these honestly. T36 is honestly labeled as driven by synthetic correction metadata. Nothing unbuilt is claimed. |

## 6. What I checked, against the request's §4

1. **Coordination.**
   - **Kinds and states.** They match D4 §5.2 and core §6.9. Closure uses attributed `coordination_action` rows, and the projection reads status at the cut.
   - **Decisions.** Status is limited to `reported` and `recorded`, with D-123's labels. Checks 1, 2 and 4 refuse as X19 lists. Check 3's "evidential routes: none recorded in Slice 1" label appears for `outcome`, and nothing is rendered "in force".
   - **Conflicts.** Same-key conflicts are attributed on both records. Ownership claims conflict whatever their values.
   - **Non-author attempts.** A non-author's supersession or close is recorded as an unsuccessful action and conflict, and the target stays open (V-21). A direct-entry curator applies (V-22).
   - **Lexical criteria.** Normalized equality, distance ≤ 2 and shared tokens behave as stated, with a distance-3 near miss.
   - **Shared rules.** Declarations are required, and their refusal is equal for absent and unreadable referents. Classes are M plus the release union. There is one exposure edge per write. Value, purpose, labels and declarations are sealed. The digest covers logical arguments only. Acknowledgements are size-only.
   - **Key offer.** It creates no record, key or action, and is accepted only after every still-eligible candidate has been released.
2. **Checkpoint continuation.**
   - Continuation returns the latest checkpoint and the change entries strictly after its commit position, with the evidence-less work labeled "claimed by".
   - The raw position does not reach a client by any path I traced: `watermark_position` is popped (`checkpoint.py`, `project`), watermarks are tokens, change handles are HMACs, and offers carry position 0.
   - `add_rendering` refuses every span of a `task_checkpoint` (`rendering.py:36-41`). F-I12C-R1 is closed.
3. **The overview.**
   - **Lines.** Hubs project only explicit records. Lines carry per-source classes and the union of their sources' tags, and every source is eligibility-checked.
   - **Recent events.** R- and X-class events are locators only.
   - **Hub and overlay rules.** Only open tasks' latest checkpoints are shown. Controls appear by opaque identity, and grant lines by token. The overlay runs since the reader's last checkpoint, or covers 7 days with a count of earlier changes.
   - **Staleness and budgets.** Stale results are whole-hub and carry no consistency token. L0 and L1 budgets are enforced with exact counts outside the fallback.
   - **Release.** `get_overview` is released through §13, with exact revisions, hub-line handles and an epoch revalidation.
   - **Exceptions:** F-02, F-03, F-04 and F-09.
4. **Hooks for 13b.** They are stated (I-115, I-118, the README list). The eligibility hook is `rendering.inactive` (correction and redaction controls, `prior_revision`, `redaction_of`). Suppression is not yet in it, and the README says so.
5. **Sol's challenge.** Dispositioned in §3.
6. **Tests and mutants.**
   - **Mutants.** I traced all 62 `c13a_` definitions against their intended tests. Each would, if it is killed, show its claim. `c13a_offer_no_release_check` is killed through the release recheck forcing `release_unavailable`, not through a leak; that is still a meaningful kill.
   - **Missing mutants:** F-01's routing; the coverage line (C-11.1-10); closed-record exclusion (T46 tests it, but no mutant); the symmetric conflict entry; the L1 limit of 3,000.
   - **Reported run.** The 76 tests run so far exclude `tests.test_skeleton`, whose changes (keyed task-allowance spelling, the tool list) are therefore untested until the full suite runs.
7. **Regression.** Nothing breaks an accepted rule apart from F-01:
   - `authz._target` now coalesces the writer session for coordination and action records;
   - `capture._quota` now counts coordination and registry bytes;
   - the `index_jobs` key helper is an equivalent refactor;
   - `delivery.allowance` is keyed, with legacy charges counted, and the advisory lock is taken before the select;
   - the new `c_ref > bound` guard is consistent, because every `delivery.read` caller measures JSON plus text;
   - `release` gains `hub_lines`, `key_offer_ref` and `validate`;
   - `begin_send` and `end_send` are now open to the CLI, which matches D4 §2's send owner.

   **Claude's fixes** (same-family assessment):
   - **UTC fix:** correct where applied, incomplete at `display` (F-05).
   - **Test bound 20 → 40:** acceptable. It slightly weakens the test, since a regression that produced 21 to 40 pages would now pass.

## 7. Decision

**NO-PASS for increment 13a within its stated scope.**

- **What it rests on:** F-I13aC-01 alone, a concrete §7.2 counterexample newly introduced in `daemon.py:642-657`.
- **The rest of the increment:** I found coordination, checkpoint continuation and the overview otherwise faithful to D4 0.51, core 6.29 and evidence 1.53 within the stated split. Their remaining defects (F-02 to F-09) are non-blocking findings or limits.
- **Path to a PASS:** repair F-01 as bounded above, with its test and mutant. F-02 should be repaired at the same time, since it is a single condition.
- **A later PASS stays conditional** on the full suite (including `test_skeleton`), the Unix run, and every `c13a_` mutant being killed by its intended test.

## Closing answers

1. **Material findings.** One blocking finding: F-I13aC-01 (an existence oracle in coordination `expand`). Non-blocking:
   - F-I13aC-02 (the L1 coverage statement);
   - F-I13aC-03 (one unavailable payload fails the hub);
   - F-I13aC-04 (cost and fallback, a qualification limit);
   - F-I13aC-05 (the display time zone; same family as the fix's author);
   - F-I13aC-06 (empty-offer exposure);
   - F-I13aC-07 to F-I13aC-09 (documentation and surface gaps);
   - observations O-1 to O-7;
   - and Sol's SERIOUS CHALLENGE, sustained in narrowed form.
2. **Realized results and null envelope.** I produced and ran no realized results. I took the reported results as reported, without re-running them: 76 tests OK with 1 skipped; 13 offline tests; 468 anchor definitions with 0 invalid; 8 offline mutants killed.
   - **Examined:**
     - the full `8a9f796..dfff846` diff;
     - the context code it relies on (`authz`, `committer.commit_bound`, `delivery.read`, `release.commit`, `reads.expand`, `reads.target`, `reads._text`, `rendering`, `checkpoint`, migrations 0001 and 0012);
     - every `c13a_` mutant against its intended test;
     - the accepted texts' D4 §§2, 4–8, 10.5–10.10, 11–13, 18–24, core §§6.9, 10.2, 10.5, 12.1 and AC1/F3, evidence rows and Appendix B, D-123, and F-I12C-R1.
   - **Not examined:**
     - the internals of `tokens`, `outbox.Consumer`, `sessions`, `release.releases_covered` and `release.exposure_edge`, the capture helpers and `logged.py`;
     - restore paths;
     - live PostgreSQL behavior, concurrency and timing, and the pinned tokenizer;
     - Astra's 13a review.
3. **Variants evaluated.** None. For F-01, I-120 and F-06 I gave alternative repairs or authority options; I chose none of them from results.
4. **Recorded tensions against D1 and D2.**
   - **Where I relied on them:** D1 1.22 F-2, F-3b, F-17 and D-83 (through core §6.9), and D2 1.11 §2's reference tokens.
   - **What I searched:**
     - D1 1.22 for those clauses;
     - `history/SEMANTIC_EVOLUTION.md` for coordination and withdrawal (only D-83's entry matched);
     - the D1 1.22 Astra review's §6 tension table;
     - D2 1.11 for its reference-token definition.
   - **What I could not reach:** native issues, owner conversations, and records outside the local repository.
   - **What I found:** no recorded tension that affects this increment. One thing to state as a reading: D1 F-3b's "every projection … shows 'cites a withdrawn record'" against the implementation's withholding of that label from readers who cannot read the basis. I read this as reconciled by core AC1, not as a tension.
