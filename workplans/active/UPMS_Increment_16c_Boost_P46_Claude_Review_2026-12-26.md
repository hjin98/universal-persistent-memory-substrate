# UPMS P46 · Claude review of Codex's piece · 26 December 2026

**NO-PASS**, for one finding with a short repair (F-RP46-01). The other three repairs hold.

SSDP 7.2.1. Measured against D4 0.85 and evidence 1.89 with Amendments 1–10, 12 and 13. Reviewer: a Claude agent; author: Codex. Tree: the merged copy (P46 with P42R3).

## Findings by weight

**F-RP46-01 · material · containment is still judged by the scope owner in the batch check.**
Place: `src/upms/authz.py`, `_BATCH_INPUTS`, column `outside_containment` (`c.owner = %(principal)s`), used by `readable_revisions`. Its users are `index.Snapshot` (search), `overview.prefetch` and `discover`.
P46 changed `containment()` only, so the two checks now contradict each other. Measured on the acknowledged-restore fixture, for a note that the tenant owner captured in the second person's contained scope:

| Caller, direct entry | `readable` | `readable_revisions` |
| --- | --- | --- |
| Tenant owner | yes | **no** |
| Scope owner, not tenant owner | no | **yes** |

- What goes wrong: `expand` serves the note to the tenant owner, but `search` leaves it out and does not say so. The reported population was exactly 2 spans of 3, and no lexical part of the second scope was named as unread. Before P46 both checks used the scope owner (by reading).
- The other direction did not leak. `search`, `discover` and `get_overview` refused the scope owner with `scope_contained` at the scope check, before the batch check. The batch check alone would let them in.
- Reach today: a product instance has one human (`principal_one_human`), so tenant owner and scope owner are the same person. The fault needs the synthetic two-person fixture, as F-P36R3-01 itself does. No present owner loses data.
- Shortest repair: compare `%(principal)s` in that column with the tenant's owner, by the same rule as `tenant_owner`. In a scratch copy with this one edit both checks agreed for both callers, the population became 3, and the second scope was named `e1_unbuilt`. Add to the P46 fixture that `readable` and `readable_revisions` agree for both people, and one `search` by the tenant owner.

**F-RP46-02 · low · a capture made under containment cannot be retried after the review.**
Place: `capture._authorize`. The tenant owner's committed capture in another person's scope is replayed while the scope is contained. After containment is cleared, the same request gets `not_found_or_unauthorized`, not its first result (D4 §6.2). Containment was cleared by SQL in this check, not by a real review. Also needs two people. Repair: record it as a limit in I-47, or let a decided request of the same caller replay.

**F-RP46-03 · low · the "at commit" half of the offer repair has no test.**
Place: `coordination._offer`, `missing = {...} | unavailable`. The report says that gaps "at preparation or commit" are recorded. My mutant that keeps only the gaps seen at preparation survives both offer tests. The code itself reads correctly. Repair: in one of the two tests, open a similar record without a vector between preparation and commit.

**F-RP46-04 · low · "current revision" is only the next one.**
Place: `coordination._revision_conflict`. If A was superseded by B and B by C, a stale write on A is told B, which is stale too. After a close it is told the closing action. Close behaved so before; supersession now does too, and README I-112 states it. By reading, not run. The caller reaches C with a second try. D4 §6.2 says "the current revision"; whether that means the end of the chain is a question for the D4 owner, not a reason to hold P46.

**F-RP46-05 · low · tests and their index.**
- `tests/README.md`, rows F-I10B4-A02 and F-I10B5-A01, still names `test_T55_R4A02_retried_offer_reports_current_vector_availability`, which P46 replaced with a test that demands the opposite. The rows need the new name and rule.
- In `assert_refusals`, the session's third target was an existing note in another scope. It is now a second random identity, the same case as `absent`. The restricted note still covers "exists but unreadable" in the owner's scope.

## Answers

**1. Repaired at the cause?** Stale revisions: yes, on both writes. Repeated offers: yes. Context hint: yes, in data and text. Containment: only for single-record checks and capture (F-RP46-01), and the report does not say so.

**2. Anything weakened?** The new disagreement in F-RP46-01. The replaced offer test follows F-B39-08; the texts do not demand that a repeated offer lose its warning.

**3. Tests.** Four P46 mutants that I ran failed on their intended assertion. The tests use no wall-clock limit of their own that I found. The gap is F-RP46-03.

**4. Smallest change?** Nearly. `authz.tenant_owner` repeats the query of `backup._owner`; one of them can go, and `restore._tenant_owner` with it. `| unavailable` must stay: it covers a stored vector that cannot be opened.

**a. Conflicts.** I found no disclosure. The revision is looked up under current read rights, and read access is checked again in the accounting transaction of every reply, so a retry after narrowing loses the identity (test passed, its mutant failed). `readable` includes containment. The explicit precondition is accepted by D4 §6.2: every mutating call that changes an existing record carries `expected_revision`, and supersession changes the old record's status. Without a target it is refused.

**b. Containment.** Still judged by the scope owner: the batch check above. Capture outside containment also asks for the scope owner, which is right (§8.1). A readable non-owner now gets `scope_contained`, as §14.6 says. The unresolved closure holds for the tenant owner: with the scope marked unresolved, capture and `expand` both answered `restore_unresolved`. I set that mark in the running fixture.

**c. Repeated offer.** The new lists hold revision identities only, inside the sealed result record, and go when that record's content goes. The answer builds its fields by name and never copies the lists. The warning appears only while an affected candidate, and the named key if that was the gap, is readable, so it does not reveal a hidden one (mutant failed as intended).

**d. The `AttributeError`: settled, a test fixture only.**
- Cause: `DaemonCase` builds an `Instance`, takes its serving session and never calls `Instance.start()`, so `instance.logged` is `None`. A test that then runs `serve_forever` reaches `start_workers`, and the publication thread fails on its first line. I reproduced exactly this error with that fixture and `start_workers`. The log's order (`serving`, the error, then host checks) fits the socket test `ProcessExit` in `tests/test_skeleton.py`; the sandbox skips that test, so its identity is by reading.
- Product: not reachable by the paths I read. `upmsd` starts the instance before it serves. A start that leaves a restore waiting starts no workers. `restore_opened` starts the instance first, and a failed start raises before the workers. Shutdown never clears `logged`.
- Loss for the user: none. Not from P46: the function is unchanged by its diff. Optional repair: start the instance in the fixtures that serve.

## What was run, and what was not

- Realized results, all synthetic: 14 tests of the touched classes passed on the merged tree (12 for coordination, offers and context; 2 for contained restores). Four P46 mutants failed as intended: `p46_ignores_expected`, `p46_conflict_retry_reveals_hidden_revision`, `p46_capture_needs_scope_owner`, `p46_offer_names_hidden_limit`. One mutant of mine survived. Probes covered the two read checks, search, overview, discovery, capture retries and the thread error.
- Variants: two product states, the merged tree and one scratch copy with the repair of F-RP46-01, compared on the same fixture by whether the two checks agree. No scores or parameters.
- Some first attempts of my probes failed for reasons of the probe (an import, a sandbox limit on Unix sockets, a broken link in a copy) and were run again.
- Not checked: `get_context` in a contained scope (my call had a wrong argument), `discover` with a query, a real restore review for F-RP46-02, Unix-socket runs, the other seven P46 mutants, the 3,240 anchors, the whole suite, and multi-page offers under the new rule.
- D1 and D2: no judgment here rests on them. I did not search their recorded tensions; the report's own search was not repeated.
- No SERIOUS CHALLENGE.

## Hashes (SHA-256)

| File | SHA-256 |
| --- | --- |
| `scratch/P46.diff` | `6ab66b3d1a92d24c86e8e571a6dc8aee47007c03fbea902a1516c0f17d5c8de6` |
| `workplans/active/UPMS_Increment_16c_Boost_P46_Report_2026-12-26.md` | `3b31f2b15c344eeb77e27a2d936003f07825280a528f17da65f4bdad486a9325` |
| `src/upms/authz.py` | `275c3962b36319907c35e029650ef1bc1b0b8546ccecc098fbc40252476f1c7a` |
| `src/upms/capture.py` | `3300622e129dfb7bb284b881fea1fca1037f1baa1dad8cba3f98f647d38b3103` |
| `src/upms/coordination.py` | `e05bd64ab68833a0426fb8b0a150e74696072c4f8743259fb835af560187c869` |
| `src/upms/delivery.py` | `51368bca222462a6a401aad940ca232322ec28a8f10113a6cf99e62be01a8d43` |
| `src/upms/mcp.py` | `7d9c5bdb3891f3a645bff5959633b70c22975c71991dac53c63d4fafd6e5796e` |
| `src/upms/overview.py` | `45f2fc9388a7ac1e315e1c8c1b69637983d569cbda3afbf4619285dc6a2edda0` |
| `src/upms/README.md` | `80fb6b555dcc69bc7c7e84a778e63604763de48b9cb4e022d9a4e5c18651c491` |
| `src/upms/search.py` | `57518c965c220b7ad57daeb502400578f507481a9b1d6649e97ef489d331af3c` |
| `tests/review_mutants.py` | `09fbba7d6d05dff16a2a076b49cdc150a747cd1c480920db048355853353b8b1` |
| `tests/test_contained_restore_db.py` | `e00ad687da57a2eaf3c860aec25a13abe0768c8d1e333db39daf03c900ee134d` |
| `tests/test_coordination.py` | `5d3f13dfe2d9da95b31b4c4db52a16b39033a292d8f189e15af7cad095c820ff` |
| `tests/test_increment10b_db.py` | `10059d5b5e4e3de117a14ca15fb9dce103789644895e55fe3f196422780746d9` |
| `tests/test_increment16c8a_db.py` | `0941ce0ba4eb6658ddc73b9076963bfc913d36063996eb3668a1436eb02f07a2` |

Two hashes differ from the report, `src/upms/README.md` and `tests/review_mutants.py`. This tree also holds P42R3, which I take to be the reason; I did not compare the two versions. The probes and their logs are in `scratch/exp`.
