# UPMS Slice 1a-core Increment 13a Repairs Review (Claude)

## 1. Reviewer, harness and date

- **Reviewer:** Claude, Anthropic family, Opus 5.5 (`claude-opus-5-5`). I am the "(Claude)" reviewer of the request's §4.
  - I am independent of Sol (OpenAI), who made every repair in this round.
  - Claude changed nothing in this round.
- **Harness:** Claude Code (Claude Agent SDK), as a read-only subagent. I used file reads, grep, `sha256sum` and read-only `git -C .dev/wt13` (`log`, `status`, `diff dfff846 f7099b0`). I wrote no files and ran no tests or programs that write.
- **Date:** 23 November 2026.
- **Astra's reviews:** as the coordinator instructed, I did not open them. I only computed the hash of Astra's first review, which the package lists. I assessed Astra's findings A02 to A06 only through Claude's brief (`.dev/runs/s13ar1/brief.md` §2) and against the code.

## 2. Files and hashes checked

Every hash below matches the request's table. The worktree is at `f7099b0`, whose parent is `dfff846`, and `git status --short` is empty. I reviewed the full `dfff846..f7099b0` diff: 14 files, +710 −171.

| File | SHA-256 |
| --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a_Repairs.md` | `4c7cf70e44a9c49278d4fd34d01c8e21c6d3d97abfe9573f90e0e9109d76431a` |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| `workplans/active/UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_13a.md` | `4623a355e23c971bdd0d5a9cadcf02cc6333869de211ca62a35b8dc7e1cc9f4f` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Claude_Review.md` | `ff254cb2be9f154f2b6dfe57057e22ed86a4009f141ac39d5ae93f8cf4fbc937` |
| `workplans/active/UPMS_Slice_1a_Core_Increment_13a_Astra_Review.md` | `24f493c7fde3d99794297400933228d9eb6fc0106da6fe383ee791faab098a0b` (hashed, not opened) |
| `.dev/runs/s13ar1/brief.md` | `b58395819f9f00e31232e45fc682af7eca58445f3b0aaa11e54fd5620882b1df` |
| `.dev/runs/s13ar1/report.md` | `700bfb21199f94f9ddb5a71de8738f709082bb8ae63123e0a7738fba325f9c18` |
| `.dev/wt13/src/upms/README.md` | `b64f096e868c6be16c2833cd6975d31bc83ea3b3c9be0dba03b89af38b69cc7d` |
| `.dev/wt13/src/upms/checkpoint.py` | `a616a4dfb55a800e1a10a7d014f25d1b3c1d486f9c56513b95565bdbc33572bc` |
| `.dev/wt13/src/upms/committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| `.dev/wt13/src/upms/coordination.py` | `365595e9f0c15402692b55ab4160377ef73660f6b518ee9d6243fd53c1bddeb4` |
| `.dev/wt13/src/upms/daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` |
| `.dev/wt13/src/upms/db/migrate.py` | `639a3c5bdd318c7449f96727f237ff43d4d3e22e26c5d15a3e4c7e166f0a480b` |
| `.dev/wt13/src/upms/db/migrations/0013_overview_as_of.sql` | `9799c4047724cfdda50984cc9762bb1f6b66f2e7fd117e4b16ddbb6d9e2b3fa4` |
| `.dev/wt13/src/upms/mcp.py` | `f7196dabf6f0edf8b2e5b7cf8a90c226fd781f32e7a7249b8177102865390124` |
| `.dev/wt13/src/upms/overview.py` | `41d6597dd0d436d058fcca67621cd67b63fe481875f98e599500548974dcfa5a` |
| `.dev/wt13/src/upms/reads.py` | `5c2bac30902cb4d3f4e69aaa118c88a313b5d296b4b5725a70d44d96499d7069` |
| `.dev/wt13/tests/README.md` | `04c2ef155300ab2e3a5d52710a9dd7da8acecd9e427388388a37d10695a9ff69` |
| `.dev/wt13/tests/review_mutants.py` | `962038a713a4b5298e23203bc193dafff1aa7ad31f9d4d6782d0ca51abc74e5f` |
| `.dev/wt13/tests/test_coordination.py` | `88ebbb2d67734b062ea27d5509fb07a240a249551bf6d18b864cad907f82426e` |
| `.dev/wt13/tests/test_overview.py` | `80db4a39d0122e42bb805c446437e78f8bfcfc4dd16aed1beba17e9c440693be` |
| `.dev/wt13/src/upms/outbox.py` | `a60cd08c25075b6f17e486e37c1225c2fdd0af5730f2169ec6febb7e2ef519ea` |
| `.dev/wt13/src/upms/tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` |
| `.dev/wt13/src/upms/delivery.py` | `d09cbd05d8dfefd660d86dc8c3d575c76a98eb3a02082fd26b925791c0962d6e` |
| `.dev/wt13/src/upms/authz.py` | `8acc972e71dc69e1bc6198f252a55b655716351ce85b200c16e743be383e0851` |
| `.dev/wt13/src/upms/db/migrations/0012_coordination_overview.sql` | `7bb4fe05d96b31ef8cb20b2e69e34c070c1852ab00c31f9a31a34d4d7c97ff66` |

## 3. SERIOUS CHALLENGE

**I raise none.**

My round-one disposition of the registry membership oracle was "sustained in narrowed form, routed to D4 with a D3 question". It is now recorded in I-120 as SC-I13A-A01, open with the owner, and admission is unchanged. I-120 states the narrowed reach:
- tagged keys;
- deleted keys at increment 14;
- not write-only callers.

That matches my analysis, and I have nothing to add.

## 4. Disposition of my first-review findings

### F-I13aC-01 (blocking): repaired

**Repair.** At `daemon.py:642-657`:
- `reads.check_args(args)` now runs first, for both paths. `check_args` was removed from `reads.expand`, whose only caller is `op_expand`.
- Routing to the coordination projection now requires `authz.readable(conn, caller, revision)`, which short-circuits before the coordination lookup.
- Only `detail`, `task_ref` and `max_content` are forwarded.
- `overview.get` calls `authz.require(conn, caller, revision, "r")` before `delivery.read`, so the zero-bound `budget_limited` branch can no longer precede authorization.

**Each of my four pairs now gives one answer for hidden and absent:**

| Request | Answer for both |
| --- | --- |
| `span` with `neighbors` | `not_found_or_unauthorized` |
| `chunk` | `plan_invalid{chunk_unavailable}` |
| `max_content: 0`, or an exhausted allowance | `not_found_or_unauthorized`, through `_eligible` |
| a session with `write_own` and no `read` | `not_found_or_unauthorized` |

**Request classes I could not separate:**
- **Fields:** both answers come from `reads.expand` and the same `_refusal`.
- **Budget handling:** `_eligible` always precedes `delivery.read`.
- **Timing class:** a hidden coordination revision now costs one failed `readable` plus a failed `_eligible`. That is the same work as for a hidden event; the absent case keeps its fast path. This is the pre-existing residual of T167, and no constant-time claim is made.
- **Continuations:** these bypass routing and use the token's own revision.

**Tests.**
- `test_F01_hidden_and_absent_expand_requests_take_the_same_route` asserts equal errors, no right, and that the coordination route is never called. It would fail on the old code, which returned `plan_invalid{argument}`.
- `test_F01_pre_delivery_recheck…` isolates the zero-budget short circuit.

**Mutants.** `c13a_r1_expand_routes_on_existence` and `c13a_r1_expand_pre_delivery_auth`. With only one of the two layers mutated, the other still keeps the answers indistinguishable. Each mutant is killed through its own spy or short-circuit assertion, which is the right design.

### F-I13aC-02: repaired

- **Repair:** `coverage` now appears when `operation != "expand"` and the level is L0 or a coordination line is present.
- **Test:** `test_F02_…` covers L1 and `get_context`, in both JSON and text.
- **Mutant:** `c13a_r1_coverage_l1`.

### F-I13aC-03: repaired, with a residual (N-3)

- **Repair:** events, checkpoints and coordination lines each catch `payload_unavailable` and become locators with `availability`. A targeted `expand` of the unavailable record still refuses, which is correct.
- **Related:** `reads._text` and `coordination._open` now map unwrap failures (`ScopeKeyAbsent`, `InvalidTag`, `ValueError`) to `payload_unavailable`. A KMS outage already maps to `payload_unavailable{kms}` in `committer.unwrap_with_time`.
- **Test:** `test_F03_…` removes an event object and a checkpoint object, and retires a coordination unit key.
- **Mutant gap:** only the event branch has a mutant. The checkpoint and coordination branches have none, though the test would catch a regression in either.

### F-I13aC-04: accepted as a stated limit

- **I-118 now states:**
  - that cost scales with retained state, with quadratic pairing;
  - that this is to be measured at pilot size before increment 16;
  - that a deadline fallback has no continuation;
  - that a known exact total is reported, or else `enumerated` with the total unknown.
- **The fallback** (`partial_page`) is up to 8 bounded locators.
- **Test and mutant:** `test_A03_page_fitting…`; `c13a_r1_fallback_count`.

### F-I13aC-05: repaired

- **Repair (Sol's, so I am independent of it):** the display is built from the UTC `bounds`, with `open` for an unbounded end and the range's own bound characters.
- **Test:** `test_DEC1_command_line…` runs under `SET LOCAL TIME ZONE 'America/Chicago'` and asserts the structured field, the display and the text.
- **Mutant:** `c13a_r1_interval_local`.

### F-I13aC-06: repaired

- **Repair:** `_VIEW_ITEMS` counts only releases with revisions or hub lines. Both columns are `jsonb NOT NULL DEFAULT '[]'` (`0001_canonical.sql:488-489`), so the predicate is sound.
- **Scope:** it applies to session exposure and to direct-entry citations. A direct citation that includes one empty view is refused, which is conservative.
- **Test:** `ExposureViews` covers the CLI and MCP.
- **Mutant:** `c13a_r1_empty_offer_exposure`.

### F-I13aC-07: repaired

- **Repair:** `latest_rows` yields the first eligible revision per task in descending order.
- **Test:** `test_F07_…` hides a newer closing checkpoint.
- **Mutant:** `c13a_r1_hidden_checkpoint_masks_old`.
- **Consequence (no finding):** a reader who cannot read a closing checkpoint sees the task as open. I-116 states this implicitly ("cannot mask a readable older one"), and it is consistent with core AC1.

### F-I13aC-08: accepted as a reading

I-119 now states it, and the not-yet-implemented list carries it to increment 11.

### F-I13aC-09: repaired

- **Repair:** `as_of` is the UTC commit time of the cut.
  - A current read takes the time from `upms_meta.tenant.last_committed_at`, read in the same snapshot as `last_position`.
  - A stale cut takes the time of its outbox row.
- **Test:** `test_F09_…`.
- **Mutant:** `c13a_r1_as_of_unknown`.

### Observations

- **O-1:** stated in I-113.
- **O-2:** repaired. Cues compare registry labels only, and only when both keys have `system IS NULL`. Test `test_O2_…`; mutant `c13a_r1_system_duplicate_cue`.
- **O-3:** unchanged, and remains a liveness limit (continuations fail on any change between pages).
- **O-4:** not stated as a limit. I-120 says write-only callers cannot reach admission, but not that they cannot record coordination at all. This is a reading gap only.
- **O-5:** stated in I-113.
- **O-6:** stated in the not-yet-implemented list.
- **O-7:** restored, with `minItems`, the item schema and required fields, at 1,991 stand-in tokens. Mutant `c13a_r1_declaration_guidance`. The restoration introduces N-1.

**Astra's items, as the brief states them and as I checked them in code:**
- **A02:** explicit `expand` uses an explicit-route `Projection` (`proactive=False`), and the hub stays proactive. Test `test_A02_…`; mutant.
- **A03:** see §5.
- **A04:** the compact decision `index` carries `{status, labels}` only. Test `test_A04_…`; mutant.
- **A06:**
  - the code-fidelity mutant claims are narrowed;
  - the new admission mutants reach the prohibited branch, and `test_DEC0_prohibited_requests_commit_no_coordination_row` first creates a real view, so the mutated admission would commit;
  - the legacy-charge test now seeds a nonzero historical debit of 137 and checks exhaustion.

## 5. New findings

**N-1. Low to medium; non-blocking. Verify at the next Codex integration check (I-1). The new top-level `anyOf` in a tool schema may be refused by Codex's model API.**
- **Location:** `mcp.py`, the `upms_record_coordination` `inputSchema`:
  ```json
  "anyOf": [{"required": ["kind", "key", "value", "declarations"]},
            {"required": ["continuation_token"]}]
  ```
- **Risk:** OpenAI's function-tool schema validation is known, at least in some modes, to refuse `anyOf`, `oneOf` or `allOf` at the top level of a function's parameters. Whether Codex 0.166.0 forwards, sanitizes or rejects this MCP schema is unverified in the package. The offline test checks only the schema's shape and the stand-in size.
- **Consequence if refused:** the coordination tool, or the whole UPMS tool list, would be unusable in the profile's runtime.
- **Bounded repair:**
  - confirm with the scripted Codex client that the tool list registers and that the tool can be called;
  - otherwise drop the top-level `anyOf`, keep `declarations` described as required for writes, and leave enforcement to the daemon, as before.

**N-2. Low; a limit to state. The deadline bounds the work but does not tightly bound wall time.**

*Location.* `overview.py:320` sets the deadline inside `build`, and `delivery.read` retries `build` up to `MAX_REASSEMBLY = 4` times on `Reassemble`. Inside one interval, a single item's work runs unchecked:
- `reads.fit_page` tokenizes a whole candidate page in one `sizer.count` call;
- a coordination value at `excerpt` can be up to `MAX_INLINE_BYTES` (1 MiB);
- each payload decrypt also runs whole.

*Counterexample.*
1. An L1 read whose first line is a 1 MiB coordination value tokenizes about 1 MiB before the next `check()`.
2. Concurrent writes then trigger reassembly.
3. Each rebuild starts a fresh 200 ms deadline.

So one read can take several times 200 ms. No work is unbounded: everything after the deadline is bounded by 8 locators with at most 8 sources each, so at most 64 release rechecks plus one epoch check.

*Bounded repair:*
- set the deadline once in `get` and pass it into `build`;
- cap hub `excerpt` values, for example as checkpoint and event excerpts already are, or tokenize in checked chunks;
- or state both points in I-118 for the pilot-size measurement.

**N-3. Low; non-blocking. An unavailable coordination record drops out of conflict computation.**
- **Location:** `coordination.py`, `_relationships`. Rows with `key is None`, that is with an unavailable payload, are excluded from `open_rows`.
- **Counterexample:** take two open `ownership_claim` records on key K, and retire one's unit key.
  - Their conflict is computable from `key_ref` alone (core §6.9: "any two open ownership claims on the same key conflict").
  - Yet the readable record's line shows no conflict, contrary to "shown wherever either appears".
- **Bounded repair:**
  - Keep `key_id` for unavailable rows and compute value-independent ownership conflicts.
  - For value-dependent kinds, mark the conflict state unknown on the paired line ("conflict unknown: payload unavailable").
  - Add a test.

**Regression check of the changed files.** I found nothing else.
- `committer._begin` now also writes `last_committed_at` and returns the same `clock_timestamp()` value as before.
- The `projection_rows` sources are no longer deduplicated there, but `Projection.line` and `pack` deduplicate them.
- Line order for `get_overview` and `get_context` without `task_ref` is unchanged.
- The overlay's long line is now formatted.
- `reads._text` now maps more unwrap failures to `payload_unavailable`, which also improves event `expand`.
- `upms_expand` and the other read tools still say that retrieved content is data, not instructions.
- The 128 tests run so far now include `test_skeleton`, which closes my round-one note that it had not been run.

**Migration 0013.**
- **Correct and bracketed:** `SET LOCAL ROLE upms_owner;` … `RESET ROLE;`. It adds a nullable column, so it is cheap and needs no backfill. It is registered as version 13.
- **Grants:** `upms_core` holds table-level `UPDATE` on `upms_meta` (`0001_canonical.sql:670`), which covers the new column.
- **Writers:** the only writer of `last_position` is `committer._begin` (`committer.py:341`), so the time stays paired with the position.
- **Archives:** they dump `upms_meta.tenant` as data (`archive.py:475`), and the column is nullable.
- **Is it needed?** It is justified, not strictly necessary. Not every transaction writes a timestamped row, and this records the snapshot position's time atomically. It is reasonable.

## 6. Disposition of the revised readings

| Reading | Disposition |
| --- | --- |
| I-113 | **Accepted.** It states the writer-tag inheritance, the rekeying needed on rotation, and registry-only cues. |
| I-115 | **Accepted.** It covers real views only, the UTC display, and the F-3b/AC1 reconciliation. |
| I-116 | **Accepted.** It states the latest readable checkpoint per task. |
| I-118 | **Accepted, with N-2** to add (reassembly, and single-item overrun). |
| I-119 | **Accepted.** It covers the compact index, coverage, explicit archived reads and the `task_ref` omission owed to increment 11. |
| I-120 | **Accepted.** The challenge is open with the owner, with its reach narrowed. O-4 may be added as its consequence for write-only callers. |
| I-121 (new) | **Accepted, subject to N-1's verification.** |

## Decision

**PASS for increment 13a within its stated scope.**

**Conditional on:**
- the full suite;
- the owner's-terminal Unix run;
- every `c13a_` mutant, including the 18 `c13a_r1_` mutants, being killed by its intended test;
- N-1 being verified at the next Codex integration check.

N-1, N-2 and N-3 are non-blocking. N-3 should be repaired with increment 13b. N-2 belongs in I-118 or should be repaired before increment 16.

**What I checked:**
- each of my round-one findings against its repair, test and mutant;
- every `expand` request class for absent/hidden distinguishability: errors, fields, budget, write-only grants, continuations and timing class;
- every deadline site and the post-deadline work;
- migration 0013, its grants, its writers and its archive interaction;
- the changed files for regressions.

## Closing answers

1. **Material findings.** None blocking. There are three new non-blocking findings:
   - **N-1:** the top-level `anyOf` Codex risk, to verify;
   - **N-2:** the deadline's wall-time bound, a limit;
   - **N-3:** an unavailable record dropping out of conflict computation.

   All my round-one findings are repaired or accepted as stated readings or limits. O-3 remains a limit, and O-4 is not yet stated.
2. **Realized results and null envelope.** I produced and ran none. I took the reported results as reported: 128 tests OK with 3 skipped; 20 offline tests; 486 anchor definitions with 0 invalid; 80 `c13a_` bodies compiled.
   - **Examined:**
     - the full `dfff846..f7099b0` diff;
     - the routing in `daemon.op_expand`;
     - `overview.get`, `build`, `assemble`, `pack` and `partial_page`;
     - `checkpoint.latest_rows` and `checkpoint.project`;
     - `coordination.projection_rows` and `_relationships`;
     - `reads.fit_page` and `reads._text`;
     - `committer._begin` and `unwrap_with_time`;
     - the `release` column definitions, and the `tenant` grants and writers;
     - migration 0013;
     - all 18 new mutants and the 5 changed ones, against their tests.
   - **Not examined:**
     - live PostgreSQL behavior, real timing, and the pinned tokenizer;
     - how Codex handles the MCP schema;
     - restore internals beyond the `tenant` dump;
     - Astra's reviews (not opened).
3. **Variants evaluated.** None. For N-1 and N-2 I gave alternative repairs, chosen from no results.
4. **Recorded tensions against D1 and D2.**
   - **Where I relied on them:** D1 1.22 F-3b, through I-115's reconciliation with core AC1, and D2 1.11 §2's reference tokens for the budgets.
   - **What I searched:** I relied on my round-one search (D1 1.22 F-2, F-3b, F-17 and D-83; `history/SEMANTIC_EVOLUTION.md`; the D1 1.22 Astra review's tension table; D2 1.11's reference-token definition). I did no new search this round.
   - **What I could not reach:** native issues and owner conversations.
   - **What I found:** no tension affecting the repairs.
