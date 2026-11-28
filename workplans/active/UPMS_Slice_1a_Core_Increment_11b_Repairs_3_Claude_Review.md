# UPMS Slice 1a-core Increment 11b Repairs Review, Round Four (Claude, not independent)

28 November 2026. This is a read-only review of increment 11b's repairs `c0b0547..8abdc0a` (branch `upms-increment-11b`, worktree `.dev/wt11b`), and of the merge of 11a at `fdf9689` (`5583336`) where it combines with 11b. I checked the code against the accepted D4 0.58 and evidence 1.60. The request is `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Repairs_3.md`, and I verified its SHA-256 as `55723c04633b51fa7c3b3e2a9e75f54d0431dd22104fcecaadeb754a26a159c9`.

**This review is not independent.** The author and the reviewer are both Claude. It is a recommendation only, not a PASS of record.

## 1. Model and harness

- **Model:** Claude Opus 5.5 (`claude-opus-5-5`).
- **Harness:** a Claude Code subagent (Claude Agent SDK) with a Bash sandbox. I used only `git log/show/diff/rev-parse`, `sha256sum`, `grep`, `sed`, `awk`, `cat` and file reads.
- **Not done:** I ran no tests, databases, mutants or repository code, and I launched no agents.

## 2. Files read, with SHA-256

**Authority and coordination** (paths from the repository root; every authority hash matches the D-191 record):

| File | SHA-256 | Read |
| --- | --- | --- |
| `AGENTS.md` | `0ac5a72b191b17775b3823db9f1983582a292f7cb47ac3ed47146e7e68122a98` | whole |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_11b_Repairs_3.md` | `55723c04633b51fa7c3b3e2a9e75f54d0431dd22104fcecaadeb754a26a159c9` | whole |
| `workplans/active/UPMS_Slice_1a_Core_Increment_11b_Repairs_2_Claude_Review.md` (round three) | `5a128186baa730af47a54f9227d0d4ad9e17842e1207809b14fc4355fb3a79e1` | whole |
| `workplans/active/UPMS_Owner_Ratification_Core_6_30_D2_1_14_D4_0_58_Evidence_1_60_2026-11-28.md` | `dea6863cde420e9c1726eeba9fc3d71d8e48e30e2c40f307661efd65b216cf61` | whole |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_58.md` | `e431d4759c71f2a5ad0173a97c78ef51392880375db0d55d6411df643a9f56a7` | §5.2 (scope row), §10.1, §10.3 "Next calls keep the task", §10.5–§10.10, §19, R-33 to R-37, §25 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_60.md` | `53ba601e5c8a1d73da1053a39e7bc4e6bda79a108ad19e7227b419d35b84bdd2` | rows T159, T17, X31, V-46, CM-6, CM-7, EXP-1, C-10.7-1 to -5, C-10.8-1 to -9, C-19-2 |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_52`…`0_58_Change_History.md`, `…0_53_Change_History_Corrected.md` | as bound in D-191 (re-verified, e.g. 0.58 `14d8efb7…f41534`) | grep for discover, expand, §10.7, §10.8, R-33, R-37 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_54`…`1_60_Change_History.md`, `…1_55_Change_History_Corrected.md` | as bound in D-191 (re-verified) | grep for the 11b rows, C-10.3-21 and C-10.3-22 |
| `workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_14.md` | `77f1adfc81d068662c09c4d71f9a442880903d975c912ea8b12965c53cb2928a` | §7.3 class table (grep) |
| `workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` | F-54 (grep) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | hash only |
| `workplans/active/UPMS_Owner_Questions_17_2026-11-28.md` | `4c23be6cbbe9554a2f67f82f36d47c6d5dc75c7500fa7f60bad4bded90278809` | grep (§1 SC-11B-01, §2) |
| `workplans/active/UPMS_Owner_Questions_18_2026-11-28.md` | `0ebd1a6025401b1a8d991020e7ee2365a2e1fd20d916a8ba4c1e338d444d4922` | grep |
| `workplans/active/UPMS_Owner_Questions_19_2026-11-28.md` | `bec18839173783dafe91741de1a1d71a44abac5e652ae44d171bae8de7b73c4b` | grep |
| `workplans/active/UPMS_Owner_Decisions_Increment_11a_Search_2026-11-28.md` | `a1487fd28cb56dece75e4874a76613f46264adb91aa6bb430de59f22d5a83e7c` | hash only |
| `history/SEMANTIC_EVOLUTION.md` | `e5f5b3e6b6a14c01bf500f816b80b11ee12717e202d47e5b1cccdcb3e375ae60` | grep: F-54, F-46, SERIOUS, discover |

**Code at `8abdc0a`** (under `.dev/wt11b/`; source unchanged from `e361e07`):

| File | SHA-256 | Read |
| --- | --- | --- |
| `src/upms/discover.py` | `0c63587dda0c3b560210b6121a981706c474b8fce4f9dab058ec62ea7b9ac613` | whole |
| `src/upms/search.py` | `1a2a5f92d443a5535882d3729360a739182e72d4bac41dd65461156c742509d2` | `_filters`, `_string_list`, `execute` head and tail, `_coordination_population`, `_refined`, `load_plan`, `search`, `_reissued`, `_total`, `_content`, `_recovery`, `_memory_result`, `_rendering` head and tail; diffs `fdf9689..8abdc0a` and `e361e07` |
| `src/upms/reads.py` | `ed4f1bb652a1a84337907706e6066671ba67f294d7b76489475a4e5dc29fd6b0` | `expand`, `_chunks`, `fit_page` diff |
| `src/upms/delivery.py` | `e202f9acf80a06a0655d943433a013c16221c9e6d84ee9ebfabe9cdaf5c76630` | merge diff, `allowance` |
| `src/upms/mcp.py` | `4effa3597d79755ac0effdb0beb584c0fa9da890bb96c96a194fc005489d8258` | diff against `fdf9689` |
| `src/upms/daemon.py` | `eaa04703ed6f6731c6561fcfd259fef09ebb704a6adc00674633dd5cc749780c` | `op_discover`, the `task_ref` guard |
| `src/upms/tokens.py` | (not hashed) | `issue`, `verify` |
| `src/upms/release.py`, `src/upms/embedding.py` | (not hashed) | merge diff |
| `src/upms/README.md` | `f7da89b7659eaaba013f4e018c4f18fd0720082f8c990f42f5bfadc4b9142d6e` | I-207 (end), I-211, I-212, I-213 |
| `tests/test_increment11b_db.py` | `38de6a0f74a67b3e8dbe3ebf7dfe79698732b0a397765491b5e14a3ff1fd0d19` | the `4a37bd4`, `e361e07` and `8abdc0a` diffs |
| `tests/review_mutants.py` | `8c8e31d816b40f19ae82ee32fb953d149cefff9d96c976cd6117c658f1b09b46` | the `c11b_r3_`, `c11b_r3s_` and re-anchored entries |
| `tests/README.md` | `92eee73a084a6e0aa74ea15dbed319d0a509401e7a05f2df1e64ea63a3ab0045` | the 11b round-three and round-four rows |
| `tests/base.py` | `27063c4cca45f9027ca67bfe60e568dd19507bbd25ec777ac4ed4937ff7f1fa3` | `TenantCase`, `second_tenant` |
| `tests/test_backup.py` | `b53ae7989600e7dc313ba9d90ac3e58652481feb2170d5b53abf401200079070` | teardown diff |
| `tests/test_skeleton.py` | `e57d3c9abe9bb278ed954ad3e94fa24f5944ccb05370f43fa470ad7d21e3ec05` | CM-7 stand-in and `Tokenizer` tests |

**Realized results I reviewed** (I ran none):

| File | SHA-256 | Content |
| --- | --- | --- |
| `.dev/logs/wt11b_r3s_unix.log` | `6d792f00ec6ac2ea7a4d425c23b3f33ace6994c3384ed3bcd951b52d00431215` | `e361e07`: 1,022 tests, `OK` with no skips; "leaked: upmskeys 4" |
| `.dev/logs/i11b_r3s_mod.log` | `91af6a5b94c85392e9e7903b75805a0e2da1c69f4b22cbccdb9e68f66e64e19c` | `5583336+wt`: 457 tests OK |
| `.dev/logs/i11b_exp1_mod.log` | `a11e6675ccd4ce37401de0f45644f3a2237205ef465671c408b50b9fca206067` | `e361e07+wt`: 38 tests OK |
| `tests/review_mutants_result_increment_11b_r3.md` | `cfaf14f6b7c46bb2fc9b8e917319fd7982c89b9cc951de649cf6fdb079c4a34b` | 8 of 8 killed |
| `tests/review_mutants_result_increment_11b_r3s.md` | `cdf5df2fa0c77311644fb01ab90a279d653f86b4587ebf664ea199d76845a4a7` | 12 of 12 killed; source digest `3b4ecc98…` |
| `tests/review_mutants_result_increment_11b_exp1.md` | `a671df3babfd5af056a3f3fe50219921ccb1513c27573e098c16f040a9d75d59` | 2 of 2 killed; the same source digest |

## 3. SERIOUS CHALLENGE

**None new.**
- SC-11B-01 stays with the owner. What depends on it is in the answers to §1 below.
- **R-33's reopen trigger** ("a `discover` … answer overflows its class's limit through its structure") is reached by trace only through oversized, caller-supplied filters (F-11B-R4-02).
  - Through the number of scopes it is unreachable in this slice. D4 §5.2 has one personal scope per user.
  - I judge it an implementation bound to repair, not a defect of R-33. If the author chooses not to bound the filters, it should go to the owner under R-33's trigger.

## 4. Findings

Severity scale:
- **Blocking:** contradicts accepted text. Stated as High or Medium.
- **Non-blocking:** a stated limit or a quality issue.

### F-11B-R4-01 — Medium, blocking: calls offered by `discover`, and by a narrowing `search`'s unexplored part, drop the task reference

**This is D4 0.58's rule unrealized:** §10.3 "Next calls keep the task" (F-I11AR4-01). 11b was built under 0.51, before the rule existed.

**Locations:**
- `discover.unexplored` (`discover.py` lines 260–263). Its two `upms_discover{filters}` calls are put into a search answer's `coverage.execution.unexplored.next_calls`.
- `discover.discover` → `build` (lines 358–362):
  - the `NothingFits` recovery `upms_discover{filters, max_content: need}`;
  - the continuation `upms_discover{continuation_token}`.
- `_page` (line 276): the `upms_search{refines_plan}` template.

None of them carries `task_ref`. `delivery.allowance(caller, None)` then charges the session's `"default"` task.

**What this contradicts:**
- D4 0.58 §10.3: "Every next call a `search` answer offers (a continuation, a re-issue or the recovery of §10.10) carries the request's `task_ref`". The unexplored calls are offered by a `search` answer, under a key named `next_calls`.
- I-207 and I-212 claim this "as every next call of a search answer does". That claim is now false.
- R-37 classes the same behavior in event `expand`, the overview and `explain_access` as "defects of those operations' own realizations". `discover` is new in 11b and adds a further unlisted instance. Evidence 1.60 C-10.3-22 does not list it.

**Counterexample.**
1. Session S, task T with 300 reference tokens of allowance left.
2. The agent calls `upms_discover{task_ref: "T"}`, which gives bound = min(1,500, —, 300) = 300.
3. A one-cell page, with its snapshot and continuation tokens, measures about 500–600 by estimate. So `NothingFits` answers envelope-only and offers `upms_discover{filters: {}, max_content: ~550}`.
4. The agent follows it. The call carries no `task_ref`, so the allowance is `"default"` (50,000), and the page is released and charged outside T.
5. So T's returned-context bound (§10.6, §10.10) is bypassed by the server's own offered call. Search's `_recovery` would have offered the owner's escalation instead (§10.10, "the remaining task allowance first").
6. Likewise, `search{query_text, refines_plan, task_ref: "T"}` offers two `upms_discover` calls without T, and every later page of a `discover{task_ref: "T"}` reached through its continuation call is charged to the default task.

No 11b test passes a `task_ref` to `discover` or to a narrowing (grep of `test_increment11b_db.py`).

**Bounded repair.**
- Carry `{"task_ref": task_ref}`, when given, in every call `discover` offers:
  - the continuation;
  - the recovery;
  - the `upms_search` template.
- Thread the search's `task_ref` into `discover.unexplored`, so its two calls carry it too.
- Test each with a `task_ref`, including a nearly spent allowance (T17), and add one mutant per call site.
- Either correct I-207 and I-212, or state the unexplored calls' position explicitly in I-211.

### F-11B-R4-02 — Low, non-blocking: `discover`'s recovery can be non-executable, and caller-supplied filter strings are unbounded in its structure

**Location:** `discover.discover` → `build`, lines 355–359. `need` is the one-cell page's whole size, and the call sets `max_content: need`.

**What goes wrong:**
- **When `need` exceeds orientation's 1,500,** the call cannot succeed, since the bound is min(class limit, `max_content`, remaining). `discover` has a fixed class.
- **When the remaining task allowance is what failed,** the call ignores that allowance; F-11B-R4-01 covers this.
- **On a continuation page,** the call restarts at page 1 with a new plan, which round three already noted.
- **Unbounded filter strings.** `search._string_list` bounds `channels` and `languages` to 64 entries but not each string's length. `_page` echoes `filters` into the JSON.

**Counterexample.**
1. `upms_discover{filters: {channels: [64 strings of 500 characters]}}`. The echoed filters alone come to several thousand reference tokens, so no page fits 1,500.
2. The recovery sets `max_content` above the class limit, and copies the same filters, so it exceeds the 256-token envelope and is dropped (`next_calls_omitted`).
3. The answer is envelope-only with no usable call. This is R-33's reopen condition reached through input.

The answer is honest (`budget_limited`), so this is Low.

**Bounded repair.**
- Bound filter string lengths (channels by their closed set, languages by tag length), or do not echo the filters.
- When `need` exceeds the class limit, offer nothing. When the remaining allowance is the bound, offer the escalation notice, as `search._recovery` does.
- On a continuation page, offer the continuation rather than a fresh plan.

### F-11B-R4-03 — Low, non-blocking (tests and documentation): R3-06's discrimination is partial, and the README misdescribes it

**What the tests do not discriminate:**
- **The unexplored counts' own `within`** has no test. By trace, the mutant `within=frozenset(readable)` → `within=None` in `search.build`'s `discover.unexplored` call survives: `test_R3_06_search_counts_only_the_scopes_its_right_holds` makes no narrowing. The request concedes this.
- **No record is counted outside the right.** Both R3-06 tests inject a fictitious scope name (`scope-readable-late`), which holds no records. They discriminate the reported scope lists (`effective_scope`, `coverage.execution.scopes`). They do not show that no record in a scope outside the right is counted. In this slice this is unavoidable, since D4 §5.2 has one personal scope per user.

**The README.** `tests/README.md` line 902 says "R3-06's test holds the right over no scope while the home scope is readable". The tests in fact hold the right over the home scope, and the late scope is a name only.

**Bounded repair.**
- Add a narrowing variant of the R3-06 search test, with a mutant on the unexplored call's `within`.
- Correct the README sentence, and state that the window is not reachable with one scope per user.

### F-11B-R4-04 — Low, non-blocking (test hygiene)

**What still leaks.** The whole-suite log still reports "leaked: upmskeys 4". `tests/base.py:109` (`second_tenant`) creates a `upmskeys` directory that nothing removes.

**An ordering risk.** `BackupCase.tearDownClass` removes `cls.tmp` before `super().tearDownClass()` closes the committer. A close that writes under `cls.tmp` would fail or leave residue. The suite passed, so this is not observed.

**Bounded repair:**
- remove `second_tenant`'s directory (`addClassCleanup`);
- in `BackupCase`, close first, then remove.

### Notes that are not defects

- **The shared deadline holds by trace.** `execute` has a single return, after `out.elapsed = clock() - started`. `search` calls it with the monotonic clock, so `cap − outcome.elapsed` is in the same units. Each build gets the whole cap (D-188).
- **Event `expand`'s task-dropping recovery is still routed.** 11b adds `chunk` to that call; it is Owner Questions 19 §3 and C-10.3-22, not 11b's.
- **R3-05 is conservative for `search`.** The structure limit grows by 600 per scope, which is more than the about 100 tokens per scope the summary adds.

## 5. Disposition of F-11B-R3-01 to -06

| Finding | Disposition at `8abdc0a` |
| --- | --- |
| R3-01 | **Resolved**, except the `within` sub-gap (F-11B-R4-03). By item: (1) The filtered root uses a root time filter: `merge = b` makes the early record count as pursued, and the cell disappears. Killed. (2) UTC months: a unit test on `_month` at −06:00 and +05:00, killed. (3) The shared deadline: `elapsed = 1e6` stops both counts, and `elapsed = 0` keeps them complete, so whole-cap, own-clock and zero-deadline variants are discriminated. (4) The partial paths: both mutants killed. (5) `bound`: a write into the October cell between pages, killed. (6) `key_unavailable`: 11a's test, merged. (7) The three EXP-1 branches: tested, with two mutants killed. (8) The README row is corrected |
| R3-02 | **Honestly stated** in I-211 (a budget-limited page can be refused at another checkpoint). Not repaired |
| R3-03 | **Resolved within the answer.** Both the root and the merged `upms_discover` are offered, and I-211 says they are not envelope calls. Residual: they drop the task reference (F-11B-R4-01) |
| R3-04 | **Resolved.** Every field is present, the unexplored part carries `status`, and the envelope is `budget_limited`. The search's own `evaluated` (`own`), `events` and `budget.omissions` are kept, as I-211 states. `_total`, `absent` and `_unknown_so_far` are unaffected by the `route: unexplored` parts (traced). All mutants killed |
| R3-05 | **Honestly stated**, and now conservative for `search`. `key_unavailable` is one counted part after the merge |
| R3-06 | **Resolved in code** for `execute`, `discover.count` and the unexplored counts, all `within` the right's scope set (`readable`, or `discover`'s pre-check `scopes`). Tests are partial (F-11B-R4-03) |

## 6. Answers to §4

| Item | Verdict |
| --- | --- |
| §4.1 Repairs | As in §5 |
| §4.2 Merge | `refines_plan` sits beside `plan_ref`. `REISSUE_ARGUMENTS` excludes `refines_plan`, so a re-issue with it is refused. A re-issue inherits `refines_plan` and `root_plan`, so `_recovery`'s and the terminal re-issues still count what the narrowing leaves out. `execute` takes 11a's window arguments plus `within`, and `unexplored` runs on `execute`'s connection after it. The single `key_unavailable` part is 11a's (`records: keyless`), and no 11b per-record remnant is left. MCP: `upms_search` lists `refines_plan` and `plan_ref` with `query_text` optional (`check` still refuses its absence on a new search); `upms_expand` adds `chunk`; `upms_discover` is added. CM-7: `mcp.py` is unchanged since `e361e07`, and the whole suite there ran with no skips, so the pinned-tokenizer `Tokenizer` test (≤ 2,000) ran and passed. I did not measure it |
| §4.3 Conformance to D4 0.58 and evidence 1.60 | **Structure part:** `discover` counts its whole content as `C_ref` with `G_ref = 0`, which §10.10 allows for non-`search` results; it is under 1,500 by estimate with one scope. **R-33's limit:** reachable only through unbounded filter strings (F-11B-R4-02). **R-34:** `discover` is in `READ_OPERATIONS`, so its envelopes carry `scope_note`. **R-37:** the dispatcher's `task_ref_fits` covers `discover`. **Unrealized:** §10.3's task-keeping for the unexplored calls, plus the same defect class in `discover`'s own calls (F-11B-R4-01) |
| §4.4 Regressions | None found by trace in `search`. A search without `refines_plan` has `unexplored: null` and no new text line. `test_overview` is unchanged since round three. The teardown change has no use-after-remove (F-11B-R4-04 is residue only) |
| §4.5 Tests and mutants | The 22 new mutants discriminate what their rows claim, by trace. Exceptions: the unexplored `within` (it survives), and the R3-06 record-count property (F-11B-R4-03). EXP-1: the "section does not fit" mutant (`chunk is None`) and the version-one mutant are discriminated. The "unreadable" test asserts four refusals alike, with no mutant (stated as "—") |

## 7. Recommendation

**NO-PASS for increment 11b within its stated scope**, on F-11B-R4-01 alone. This is a recommendation, not a PASS of record.
- The repair is bounded: thread `task_ref` through four call sites, with tests and mutants.
- Everything else, R3-01 to R3-06 included, is resolved or honestly stated.
- F-11B-R4-02 to -04 are Low.
- SC-11B-01 stays with the owner.

## Required answers

**Material findings.** F-11B-R4-01 (Medium, blocking) and F-11B-R4-02 to -04 (Low), all above. I launched no tools or agents beyond my own read-only commands.

**Realized results, and my null envelope.**
- I produced and ran no results and prepared no gate evidence. I reviewed the author's logs and mutant records listed in §2.
- **Not examined:**
  - the mutant driver `.dev/wip/c14s/mutdriver.py`;
  - `i11b_merge_mod.log`, `wt11b_merge_unix.log` and the mutant `.log` files beyond their hashes;
  - whether the `+wt` working trees of the module runs equal the committed trees (I relied on the matching source digests of the `r3s` and `exp1` records);
  - any measured reference-token size: every size here is an estimate, `discover`'s one-cell page included;
  - timing under load;
  - 11a's code beyond the merge points;
  - core 6.30 itself.

**More than one variant.** None. I evaluated no analysis, pipeline, preprocessing, model or parameter variant. The mutant outcomes I cite are the author's runs, and my predictions of mutant outcomes are traces, not runs.

**Recorded tensions against relied-on D1/D2 authority.** I relied on D1 1.22 F-46.2, F-49 and F-54, and on D2 1.14 §7.3 (orientation's 1,500 reference tokens) and §2's `C` and `G`.
- **Searched:**
  - `workplans/active/` records naming F-46, F-49 or F-54, candidate texts and change maps excluded;
  - Owner Questions 17, 18 and 19;
  - the D-191 ratification;
  - `history/SEMANTIC_EVOLUTION.md` (F-54, F-46, SERIOUS, discover);
  - D2 1.14's class table.
- **Found:** no unraised tension against them. The entries that bear on them are already raised:
  - **SC-11B-01** (Owner Questions 17 §1, raised by Claude's 11b review, binding none until the owner answers). It bears on D4 §10.7 and annex R14 item 1, not on D1 or D2.
  - **SC-R10-A** (Owner Questions 17 §2, Claude, sustained by Astra in Owner Questions 18). D-186 disposed of it; the ratification binds D2 1.14 with `G`.
- **What depends on SC-11B-01:**
  - T159's "similarity samples labeled" and X31(n);
  - C-10.7-3, which evidence 1.60 still marks `covered`, though 11b cannot evidence it;
  - the `proposals: []` and `similarity: not_evaluated` fields;
  - hub orientation, left to `get_overview`;
  - `discover`'s size: up to 5 proposals with excerpts would add memory text to an orientation answer counted whole as `C_ref`. A sample would likely need R-33's "conversion of `discover`" to a content and structure split.
- **Not reached:**
  - the full texts of core 6.30 and annex 6.28;
  - the Astra reviews of 11a, beyond the D-191 summary;
  - any pending independent review of 11b;
  - private correspondence.
