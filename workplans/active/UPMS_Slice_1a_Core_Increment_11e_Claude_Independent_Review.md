# UPMS Slice 1a-core increment 11e: independent review

**Reviewer:** Claude (Anthropic, Opus 5.5), from another model family than the author (GPT-6.2 Sol, OpenAI). SSDP 7.2.1. 3 December 2026.
**Subject:** commit `9cb5e31` on `6a333a8`, branch `upms-increment-11e`.
**Authority:** D4 0.69 (`0b4aa1f0…`), evidence 1.71 (`b18c1cdf…`), D2 1.14 §7, core 6.30.
**Verdict: NO-PASS** for the increment's stated scope. Seven High, five Medium and three Low findings. No SERIOUS CHALLENGE.

## Limits of this review

**No database test ran.** My sandbox refuses Unix sockets, so PostgreSQL did not start (`could not create any Unix-domain sockets`, `tests.test_increment11e_db`: 0 tests run). As the brief directs, I reviewed by reading. I also drove the real functions in pure Python, with the database layer stubbed. Sol's 395 passing tests and 26 killed mutants are Sol's claim; I did not rerun them.

Each finding says how it was established:
- **Demonstrated (stubbed):** the real function ran and showed the stated behavior; the database and the daemon did not run.
- **Reading:** from the code and the accepted text only.

Scripts and output: `.dev/wip/i16c/review11e/d1_envelope.py` to `d7_later.py`, `review-demonstrations.log` (SHA-256 `4a206ab8ad3dbe479126d12d641b5bf47f9332f09234e8378c81ae2a431cefe7`). Line numbers are the commit's, under `src/upms/`.

## High

**F-11E-01. The owner's approval never reaches a later page.** `delivery.py:339`, `daemon.py:513`. *Demonstrated (stubbed) for `expand` and `get_history`.*
- **Scenario:** an agent has read eight pages of a long record and its task allowance is spent. It follows the continuation and is offered `escalate`, sized for page nine. The owner approves. The replay is `expand{revision, detail}` with no continuation, so it re-sends the start of the record, in a page of at most the approved 253 tokens. The next continuation escalates again, and the next approval sends the same start again. `approval_ref` beside a continuation token is refused.
- **Also affected, by reading:** `search` (the replay is the plan's first item), key offers, and deletion previews, which can then never reach the completing page that `delete_confirm` needs.
- **Breaks:** D4 §10.10, "never offers a call that cannot progress", and its later-page rule (the estimate "is that later page's"); evidence Q3-2, "following the approval releases it".
- **Repair:** let the approved call carry the continuation the request was made with, bound by a digest in the approval record. Test it on page two of each operation.

**F-11E-02. Thirty seconds of ordinary reading disables retrieval for the task.** `escalation.py:205`, `search.py:1776`. *Demonstrated (stubbed): with the ledger spent, `execute` gets 0.0 s in all four classes. That a zero budget then finds nothing is reading.*
- **Scenario:** every ordinary `search`, `discover` and `get_context` draws on the 30 s. Calls without a `task_ref` share one session task. After about 30 recall searches that use their whole cap, each later search evaluates nothing. It offers a re-issue at a larger class, which also gets zero. Only a `decision_basis` search whose estimate is over its cap reaches the owner, one search per approval. An approval gives `get_context` and `discover` no engine time, because `engine_window` ignores it. Fifteen concurrent 2 s reservations starve the sixteenth call even when none is used.
- **Breaks:** D4 §10.6, "engine cap = min(class engine cap, 2 s)", with no task term; escalated plans draw on the task budget, and X20 says it "decreases by each escalated plan's use".
- **Repair:** charge only escalated plans to the engine ledger.

**F-11E-03. An approved search that is assembled twice gets no engine time, and the approval is spent.** `search.py:1785`. *Demonstrated (stubbed): builds get 4.0 s, then 0.0 s.*
- **Scenario:** a barrier or another session's write forces a reassembly. The new `_release_epochs` check forces one on any write when a decision or a declared referent is involved. The second build finds nothing, and that empty answer is released under the one-use approval. `escalate: true` has the same defect.
- **Breaks:** D4 §10.3 step 7, "each build of a response, a reassembled one too, runs under the whole cap".
- **Repair:** give each build the whole approved budget, or subtract measured time instead of the reservation.

**F-11E-04. Reads now depend on the recovery log.** `delivery.py:348`, `search.py:1759`. *Demonstrated (stubbed): with the off-site copy unreachable, a spent-allowance `expand` is refused `recovery_log_unavailable` instead of getting its envelope. The rest is reading.*
- **Scenario:** every spent-allowance read, and every `decision_basis` search estimated over its cap, writes a log entry and waits for its copies. During a replica outage these reads fail after up to 5 s. An agent that retries at a zero allowance adds two permanent log entries, a result record and an idempotency row each time. If a restore finds an undecided offer, it contains the owner's whole scope until the owner resolves it, because of a read.
- **Breaks:** core 6.30 §13, "recall continues"; D4 §10.10, the envelope "is always sent". D4 §14.1's table has no such log kind, and I found no rule that requires one.
- **Repair:** keep requests and approvals in the canonical store only, and end every open approval at restore. If the log is kept, D4 §14.1 needs a revision first, only the owner's approval and its use should be logged, and repeated requests should reuse one reference.

**F-11E-05. One note can remove a word from later searches.** `search.py:384`, `search.py:445`. *Demonstrated (stubbed) at the compiler. The false absence is reading.*
- **Scenario:** any readable note declares the mention "deployment" for record X. A search for "deployment" then has no lexical route and looks up only X. "deployment failed on staging" becomes "failed on staging". If the request's filters exclude X, the answer can state that no item satisfies the plan, although records contain the word. Declarations name what a word means in their own text, so pronouns such as "it" are natural mentions.
- **Breaks:** D1's and D4 §10.4's absence rule in effect, and the principle that stored text does not steer other requests. D4 §10.2 asks for resolution, but not for dropping the words.
- **Repair:** keep the words in the lexical route and add the referent beside them. Whose declarations may resolve a request is a D4 question; state the reading.

**F-11E-06. The interim estimate marks complete answers `budget_limited` and blocks searches.** `escalation.py:52`, `search.py:1752`, `search.py:1854`. *Demonstrated (stubbed): for a one-phrase query, 23 readable records exceed recall's cap, 48 exceed every class's, and 200 give 8.1 s.*
- **Scenario:** on any store of 48 records, every agent search is `budget_limited` whatever it found. Once a task has used about 22 s, every `decision_basis` search is refused until the owner approves, however fast it would be.
- **Breaks:** D2 1.14 §7.2 item 1: without a fitted predictor "elapsed-time prediction is unavailable: admission compares only `T` and `C`". The commissioning brief asked for "a stated conservative estimate"; that instruction conflicts with D2, which governs.
- **Repair:** state no time estimate at cold start and admit on `T` and `C`. Keep the predictor replaceable and inject it in T158 and T166.

**F-11E-07. `get_context` sends stored text to the embedding model without the processor gate.** `search.py:1950`, `overview.py:437`. *Reading.*
- **Scenario:** after an unproven restore the owner runs `upms context` on the contained scope, or a scope's embedding processor has been removed. The checkpoint's objective, which is scope content, is embedded anyway. The scope's policy is checked only later, for the stored vectors.
- **Breaks:** D4 §14.6, "The processor gate admits no processor for the scope's content, local or not". The key-offer path already checks policy and tags first (`coordination._prepare_offer`).
- **Repair:** check `embedding.policy` and the checkpoint's tags before computing the vector, and report the route unevaluated otherwise.

## Medium

**F-11E-08. `get_context` ignores the next hit when it decides the recovery.** `overview.py:775`. *Demonstrated (stubbed).* When the hub is finished and only hits remain, `later_page_size` returns 0 because `start == total`. With 280 to 840 tokens left at `excerpt`, the agent is offered a restart that re-sends what it holds; D4 §10.10 (D-202, R-41) requires the owner's escalation. **Repair:** measure the next hit as the later row.

**F-11E-09. New work runs outside the engine cap and grows with the store.** `escalation.py:42`, `search.py:384`, `search.py:1908`. *Demonstrated (stubbed): one authorization check per session turn (3,000 for 3,000 turns), and 50,000 when none of 50,000 records is readable. Declaration cost is reading.* Every session search also checks and decrypts all referent declarations. Each check is several SQL queries, and an unreadable population changes the time taken. Breaks D4 §10.3 step 7's hard caps. **Repair:** select only rows with a gap, look declarations up by a keyed hash, and run all of it under the cap.

**F-11E-10. A refused search is charged its whole reservation.** `search.py:1779`. *Demonstrated (stubbed): 30 immediately refused recall calls spend the 30 s.* `spent` is set only after `execute` succeeds. **Repair:** measure in `finally`.

**F-11E-11. `get_context`'s exact route finds mostly old checkpoints.** `search.py:1956`, `search.py:1988`. *Reading.* The whole objective becomes one conjunction, so a normal sentence matches only text that repeats it: the task's earlier checkpoints. Only the latest is excluded. The CM-6 test uses a one-word objective. Weakens §10.8's 75% retrieval share. **Repair:** exclude all of the task's checkpoints and use a query form that can match other records.

**F-11E-12. The tests miss the defects above.** *Reading.*
- No test follows an approval from a later page, reassembles an approved search, exhausts the engine ledger on an ordinary read, or makes the log copy unavailable during a read.
- T158 and T166 replace `escalation.estimate`, so nothing asserts what the shipped estimate does. No mutant covers F-11E-01 to -07.
- The T166 replay test deletes only the escalation row and keeps the idempotency rows, so it is not a restore.
- `test_increment16b_db` now asserts only that a coverage `status` key exists, under a name that still says "not evaluated". It is weaker.
- `test_increment11c_db` replaced whole-call equality with field checks. That is justified by the random reference, but extra fields now pass. The 11a and migration edits are sound.

## Low

- **F-11E-13.** Migration 25 is the only one without `SET LOCAL ROLE upms_owner`, so the superuser owns its table, and a later migration run as `upms_owner` cannot alter it. Fix it before acceptance, since a recorded migration cannot change. *Reading.*
- **F-11E-14.** `search` with `min_position` is refused when the 200-candidate cap stops generation (`search.py:1221`). D4 §6.4 speaks of the budget, and §16 promises a continuation there. *Reading.*
- **F-11E-15.** The records that support a decision's labels are shown in `source_refs` but are missing from the release record (`search.py:2349`); the hub path records them. *Reading.*

## What held

By reading, unless marked:
- **Authority.** Only the `cli` transmitter can approve. A request is bound to principal, session, task and operation, and expires. Phase changes are checked again under the log lock, so concurrent use, replay and another session or task are refused. Self-service references cannot be approved, and owner requests cannot be self-served. I found no way for an agent session to forge, extend or transfer an approval. `approve` shows the owner the budget only after approving.
- **Authorization.** The own-record entitlement still passes the session grant and the per-record check. Estimates count only readable records. Ambiguous aliases use only readable declarations. I found no disclosure to another principal. `get_overview` lists session grants for any admitted scope without a record check; with one human user this reaches only the owner.
- **Envelope.** With `task_ref` at its bound, every escalation envelope stays within 256 tokens (largest 215). *Demonstrated (stubbed).*
- **Context pages.** Walks over eight layouts returned each line and hit once, with no stall. The one refusal used a hit larger than the product can produce. *Demonstrated (stubbed).*
- Rendering matches cite the original span and show both texts. Decision labels come from the same function the hub uses.

## Sol's three possible challenges

| Challenge | Assessment | Safe while open? |
| --- | --- | --- |
| Cold-start estimate, D2 §7.2 against D4 §§10.3, 10.6 | **Not sustained.** D4 cites D2 §7.2, and T158 and T166 presuppose a plan that has an estimate. Both can hold. | **No:** F-11E-06 |
| X31(c)'s adapter-outage interval | Real. The store holds no such fact, so the evidence row marked "covered" is not. Owner of D4 and evidence. | Yes: no interval is invented |
| V-56 and V-1: `other` never applies to the owner | Real error in the evidence's reason. `authz._scope_evaluation` applies both entries, which fits D4 §7.1's union. Evidence owner. | Yes |

## Not covered

PostgreSQL behavior of any kind: migration 25's upgrade from 24, real concurrency, crash, restart, physical restore, real MCP and CLI sessions, and the pinned model. Also CM-7's definition size, the mutants' kills, and the whole suite. I did not review 16c-2's parallel branch for merge conflicts.

## Changed files (SHA-256)

```text
3f5b2dc819f3a64aea236cee471e8d609b5bfcc40729c700dee48086b2300865  src/upms/README.md
8fda8f773966c79133960bd9f1e8c41db90bffa2d5dd4e2055158f721c9ddbe3  src/upms/authz.py
4e1eb52ee67b424702b7d44f3978bac78079e53e3094c2d3775bbcb515cfb7ad  src/upms/cli.py
616238902e8cb62099f397e284cbdb4cc7c2b79c0481289a1eae73bb3ea0b1de  src/upms/config.py
989f43b978af10f32d0540d3b8ba8fb522c5e700a58397a91d3e613ac9e0d4ae  src/upms/coordination.py
fe97741637aec59b02db7172fb887343f25bbbb8bc6d54802a06da8ff9454acc  src/upms/daemon.py
e8cca66eec94fc4114002335291aa673e12a324b8236f19f0ea644d7132abcb7  src/upms/db/migrate.py
d2a917015d832af4876036a91e03fab79ccc25795de4a9a0286793ae6ef1f858  src/upms/db/migrations/0025_retrieval_escalation.sql
1006232a83ab48648026df797597c1a6e97c4f84db7f1a4977592e4fbc30237a  src/upms/delivery.py
6cb320e5ae2a6f36318488c4833a47efd28c8dc70a0e4909ecbb195b432b37ab  src/upms/discover.py
b5c2be6c6e84d3c693c2ecf13f5efbf8b376ab9f5afd4de1506e59be1cb20126  src/upms/escalation.py
364b13e2087a994aa50094828d33d6482c5a84d58a981db2d1d2e6fc9b1e61f0  src/upms/history.py
dd35447edc495cfe86355a1cba928c5cd25a87e4226064847cd12d38f9c2c98b  src/upms/mcp.py
c5f7101f3900c0db00b104d0107758651bc42599245eeeb9aae2ccddf8cb0e19  src/upms/overview.py
9e258935944d22dbc60a454b4eb25a51ff594bef2a2ecb662a65801056e5b5a9  src/upms/reads.py
447962ec6df984eb49fa40fedd0d3c98dba30fa2fadd49bbec58454e029875b7  src/upms/recovery_log.py
0c17a6504d5719b936319ab20ef61f97cd51c4e45589104f842ca98765ae4af7  src/upms/release.py
bbf265178d0da62e5dd6a40122aebf2d36c2aa7f0bbee0d40f556dde86e13a1a  src/upms/restore.py
8c6a4ad297667dc1a09b0cddb834ac22ac5e362c4c22e2dd4fe49ff7e8bf0dd8  src/upms/search.py
45e6f52a88eda8c6e56d2c68bf547c7d471449ca4a85f4d4b679d84d775fd3e2  src/upms/similarity.py
a82ecf11be81efc2e695c54ab170c5944190f128215b98d5638953ee2204a604  tests/README.md
401d90e3e0f8a174f88ba22927c1fced8d0fb6486023b132e305424220463b28  tests/review_mutants.py
eb3fbd377a96c91a81c57fc22b434caaef2c0d654c1e8bf2e41ba73234e2e5b2  tests/review_mutants_result_increment_11e.md
2dc1c9e23bb11a6d54b93dc77715238fb6f7bdfe758142ad56e97e368e5b1338  tests/test_increment11a_db.py
b92470fd8fc994ddafe011567591ac6754164a0faf0f0d0fc59665ac97724b34  tests/test_increment11c_db.py
f824db13e29a4300d73bfbac976287ad10f40bfacdaa314df973d99394eebbd6  tests/test_increment11e_db.py
4a99df607bda749f8b81587b6708debba1fd5852482e987aebe4475e9f9b932b  tests/test_increment16b_db.py
6e12e85bb8e669943c3df66a3a5864cdcf582ca3eaded94e7873efbd32c30aed  tests/test_migrate.py
```
