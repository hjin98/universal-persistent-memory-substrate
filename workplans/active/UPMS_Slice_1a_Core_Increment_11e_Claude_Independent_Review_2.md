# UPMS Slice 1a-core increment 11e: independent review, round two

**Reviewer:** Claude (Anthropic, Opus 5.5), from another model family than the author (GPT-6.2 Sol, OpenAI). SSDP 7.2.1. 3 December 2026.
**Subject:** commit `7ab91bf`, the repairs on `9cb5e31`, branch `upms-increment-11e`.
**Authority:** as in round one: D4 0.69, evidence 1.71, D2 1.14, core 6.30.
**Verdict: NO-PASS.** Most of round one is repaired. There are four new High findings, three Medium and two Low. No SERIOUS CHALLENGE.

**Two of the High findings, R2-02 and R2-03, were already in `9cb5e31`, and I missed them in round one.** I had only stubbed code then. The other two come from this round's repairs.

## What ran

PostgreSQL ran this time, over loopback TCP (`UPMS_PG_TCP=1`), one process at a time, `nice -n 19`, an 8 GB memory cap, in a copy of the commit. The MCP and command-line paths were driven through the daemon's connection handler, not through sockets.

| Run | Result |
| --- | --- |
| Sol's two 11e modules | 36 tests passed |
| `test_increment11c_db`, `test_migrate`, two 11a classes and the 16b sentinel (edited or related existing tests) | 63 tests passed |
| My scenarios, `test_r2.py` and `test_r2restore.py` | Results below |
| Three of those scenarios on `9cb5e31` | Comparison in R2-01 to -03 |

Everything is under `.dev/wip/i16c/review11e/r2/`. **Demonstrated** means on that database. **Reading** means from code and text only.

## New findings

### High

**F-11E-R2-01. A search that matches a decision with a retracted basis always fails.** `search.py`, `shown.extend(meta[…]["decision_sources"])`. *Demonstrated.*
- **Scenario:** an agent records a decision citing an event, and the event is later retracted. Every search that matches the decision returns `release_unavailable`, even when it also matches unrelated records, and for the owner's direct search too. On `9cb5e31` the same search succeeds.
- **Cause:** the repair of F-11E-15 adds the records behind a decision's labels to the release. The release requires each to be readable on the ordinary route, where a retracted record is not.
- **Breaks:** evidence DEC-1 requires the label "cites a withdrawn record" in search results after exactly this retraction. The DEC-1 test withdraws a coordination record, which stays readable, so it passes.
- **Repair:** check the supporting records on the inspection route, as the hub does, and test a retracted event.

**F-11E-R2-02. `get_context` crashes when a coordination record is among its hits.** `overview.py`, the hit fingerprint in `pack`. *Demonstrated; the closed connection is reading.*
- **Scenario:** a commitment shares a word with the task's objective. `get_context` raises `KeyError: 'selected_span'`, because such a record has no span and the field was dropped. The daemon logs an internal error and closes the agent's connection.
- **Reach:** the defect is older, but this round's change to match any word of the objective makes it far more likely.
- **Breaks:** D4 §10.8 and the usage procedure, which tells agents to start a task with this call.
- **Repair:** use `.get("selected_span")`, and test a coordination hit at both layers.

**F-11E-R2-03. `get_context` gives retrieval none of the first pages.** `overview.py`, the fitting loop in `pack`. *Demonstrated.*
- **Scenario:** eight matching records and a task with a checkpoint. The first three pages at `index`, and four at `excerpt`, hold hub lines and no hit. In two layouts 12 pages at `index` held none.
- **Cause:** the page's fixed structure is not subtracted before the split, and when the page is too large hits are dropped before hub lines.
- **Breaks:** D4 §10.8, "retrieval 75%", at either layer; CM-6, which requires all three components. The CM-6 test was changed this round to walk up to eight pages until the hit appears, which hides this.
- **Repair:** split what remains after the fixed structure, drop the component over its share first, and restore the first-page assertion.

**F-11E-R2-04. Ordinary declarations can use up a search's whole engine cap.** `search.py`, `_declared_referents`. *Demonstrated.*
- **Scenario:** declared referents are looked up by their first word only. With 1,200 that begin with "the", a search containing "the" finds nothing at `recall` or `decision_basis`, although a record matches. At 200, `orientation` finds nothing. One agent session can write that many in 48 notes.
- **Also, by reading:** every declaration written before migration 25 has no lookup key, so it is read for every search. If the second lookup cannot finish, the search is refused.
- **Breaks:** D4 §10.3 step 7, where the cap bounds the search, and F-11E-09's repair.
- **Repair:** key each declaration by its whole phrase and look up only the phrases present in the request. Give the lookup a small fixed share of the cap. Key older declarations once in the background.

### Medium

**F-11E-R2-05. A `recall` search can be refused instead of run.** `search.py`, `deep_offer(…, refuse=True)`. *Demonstrated with the token limit lowered to 2.* When a query exceeds its class's token limit and the task's escalation time is spent, any class gets `escalation_required`. D4 §10.3 step 2 allows that only for `decision_basis`; X20 requires a `recall` plan to run under the hard caps. **Repair:** refuse only at `decision_basis`.

**F-11E-R2-06. Escalation after a stop contradicts an accepted rule, and an existing test was reversed to match.** *Demonstrated.* D4 §16 says of a terminal window, "At the largest cap no next call is offered" (D-187). `test_D187_2` asserted that and now asserts an offer. The cause is decision 3 of the repair brief, not Sol. In the other direction, a `decision_basis` search that stops with a continuation carries no escalation, which that decision asked for. **Repair:** restore D-187's behavior and its test, or have the owner revise D4 first. This touches authority, so it should not be left as a recorded limit.

**F-11E-R2-07. Without a `task_ref`, the task's own checkpoints still count as hits.** *Demonstrated in the totals* (four matches, three of them checkpoints). F-11E-11's exclusion applies only when a `task_ref` is given. **Repair:** exclude by the selected checkpoint's task.

### Low

- **F-11E-R2-08.** The capture-gap scan checks every record with the same gap: 251 ms for 300 records against 2 ms with no gap. It uses the search's cap, so a long session's answers become `budget_limited`. Stop checking a kind once found. *Demonstrated (time); the effect on long sessions is reading.*
- **F-11E-R2-09.** Each approval is sized for the smallest page: `expand` needed 21 owner approvals for 7,889 bytes. Each spent-allowance search also adds a registry row that nothing removes. Both may stay as recorded limits. *Demonstrated.*

## Round-one findings

| Finding | Disposition |
| --- | --- |
| 01 Later-page approval | **Repaired.** I walked `expand` by approvals to its end, contiguous. Sol's tests take previews to the confirmation token and key offers to the last page. Search, history, evidence, discover, overview, context and deletion status were tested only to page two |
| 02 Engine ledger | **Repaired.** 32 slow searches over 32 s in one task all answered; the ledger stayed at 0 |
| 03 Reassembled approved search | **Repaired** (Sol's test, run here) |
| 04 Recovery log | **Repaired.** Refusal, approval and use all work with the log copy unreachable, with no log append |
| 05 Declared alias | **Repaired** for the words; see R2-04 for its cost |
| 06 Cold start | **Repaired;** see R2-05 and R2-06 for the new admission |
| 07 Processor gate | **Repaired** for a removed processor (Sol's test). The contained scope is reading |
| 08 Next hit in recovery | **Repaired** (Sol's test) |
| 09 Work outside the cap | **Partly.** It is under the cap now, and can consume it: R2-04, R2-08 |
| 10 Refused search charged | **Repaired** (Sol's test) |
| 11 Old checkpoints | **Partly:** R2-07 |
| 12 Tests | The two weakened assertions are **restored** and pass. Two others got weaker: CM-6 (R2-03) and D187_2 (R2-06) |
| 13 Migration owner | **Repaired** |
| 14 Candidate cap | **Repaired** |
| 15 Decision sources in the release | **Repair broke search:** R2-01 |

## What held

All demonstrated:
- **Races:** of four concurrent approvals one succeeded. Of six concurrent uses of one approval, two from another session, one succeeded.
- **Restart:** an approved reference works once after a restart, and not twice.
- **Restore:** after a real archive restore, unproven or with the surviving log, open requests and approvals are ended and used ones stay used.
- **Failure:** if the release fails after an approval is used, the agent can ask again and the new approval works.
- **Growth:** 15 identical spent `expand` calls share one reference.
- **Smaller layer at the same offset:** Sol's `get_history` test, run here, serves the later row at `index`. I found no defect in the reading.

## Not covered

Sockets, real MCP and command-line processes, the physical replica restore, the pinned model in my scenarios, Sol's mutants and the whole suite. Merging with 16c-2 and migration renumbering.

**Left behind:** one of my runs was stopped and left two folders in `.dev/wip/i16c/review11e/r2/tmp/` (`upmspgzrip2bql`, `updn2vbbkme`). Deleting them was blocked, so they remain.

## Changed files at `7ab91bf` (SHA-256)

```text
074aaada08edd51c4538b63f24029e08edea559cd1bc17c5c275b6d9b9aed861  src/upms/README.md
fe86cb87a1ce080b42dcf539f85355625bd19de89f9117dc5bf47e9bd419915a  src/upms/capture.py
2b19c4c959308f18c00524c683f963a4912a67b7c870c9a77c04297fdf556e89  src/upms/coordination.py
b8f5898992253a4a2a8a1ccdeafeae3f6feba372d15daa2265ccc1b49f8a6f1b  src/upms/daemon.py
9259f2b166b27fb7716f5569ca0d44d71a191d40432dacbf8765e1e541ef9b4a  src/upms/db/migrations/0025_retrieval_escalation.sql
6bd3a32561737812520a334e1759e210bbc212e21c2a660df5509fa62518c389  src/upms/deletion.py
d556264ce067eb90a7b0d674ccdcee13d53e7bbda32aa7e428ef5f9c351713cc  src/upms/delivery.py
bda7369401cb205f8e0aa8b0fff920326ec8a247ab292f278159d68114d3d1af  src/upms/escalation.py
7de1fe06c392f408d8e9e8cb618ebda71fc9ace5b8ffcd411bfb9a1b14566835  src/upms/history.py
ccb83535baf705b4cb4865d249fb88a4fe9dee82729d77ff936f83f68b9c6eb2  src/upms/overview.py
1c5596bf3f9bf80550440d83a45c210bfea33b78019a385ae7174929b48b2dc4  src/upms/recovery_log.py
7b8fef67df87e0b9ecb2ac6cf3ae04a032698a50abd43571989d422808ee7b4d  src/upms/restore.py
96806de4237620e997e8081de66dbff8d22f873495b7bc24185caf1e0296691b  src/upms/search.py
6033dab974f342e9b94d52c97c946555d7b59c622f071b81bf7e2eb9dcb277b9  tests/README.md
ff2f61d54c4f53f3056131ca6b067b2487299f11ff432ffad097b507290d0e82  tests/review_mutants.py
7c479f016ca205774cc86f232aab23499118040e9c0907d7b3d48922789d4307  tests/review_mutants_result_increment_11e_repair_round1.md
24df4696304c26ede458f4a2fb98b4a170218e4746c3f99f9dd075908f28633f  tests/test_increment11a_db.py
7a95f6a500cd7ea3fcbcac0ad58d128290d064899e5a94b2b7148c12f9626563  tests/test_increment11c_db.py
afdf08bf133d0b7e9534df7459b736b2e414abffce19782a5584401bd35e7747  tests/test_increment11e_db.py
19ced353cda3cd6f82011c8cbdb8b208a99be43fea277b0c4e059af864c6e6c4  tests/test_increment11e_repair_db.py
3de69ddbb079690253958766a24ed9bd45fceb18ab3e87867e6221aeeaa21cbe  tests/test_increment16b_db.py
```

## Evidence (SHA-256)

```text
cfbbba2ab599742e062ec050d0c2edbbf17d03961cb1893a8b2825ecf3fa4ced  old.log
f4a7f1908dee9d3a5e79fdfbb8e631c1797249be139b61a92f0ad617ed4933d3  r2a.log
b35ae0bf1bfcc2b5d766fe17afb901648de5e78a7cdf409747f4ca26c7b7a510  r2b.log
833933c8bf1aa31c200d94a133e726829fbf17faee40d0bb2ca92644af9d1761  r2c.log
e7830d8858f87a8dcf7bd0609cfda1222b4e959bf479e0e52413ca52bcb4e6ba  r2d.log
4811448505079132e0c4c3be02e43442491764841bdc9a2348145017f1ea92ec  r2e.log
e6623555493f87c7905ceb38f58dcce5f41d8b14d6751e2a2037f67903305e46  r2f.log
fe611017b09395ee902c66d4e8e4499e199b1a7ad116a7e58de7dd58928062f0  restored.log
31e279513e2b1e4a013c02f5b233a00eb25c140c24b1d32973fd1d372c4ba6df  sol-modules.log
0f7427fff570a3ab5f6ee2e0d213ca7c7730b5e39f0c2a571b33325354fdd84f  tree/tests/test_r2.py
e86bd8a5334df161086dba5a3bcdedbafd49876d16a1b53c16745e9420593dce  tree/tests/test_r2restore.py
0fdfb55a6f53d530068741555e957e1484eda2e99c02a0d11826788a794aabef  old/tests/test_r2old.py
```
