# UPMS Slice 1a-core increment 11e: independent review, round three

**Reviewer:** Claude (Anthropic, Opus 5.5), from another model family than the author (GPT-6.2 Sol, OpenAI). SSDP 7.2.1. 3 December 2026.
**Subject:** commit `511863e`, the repairs on `7ab91bf`, branch `upms-increment-11e`.
**Authority:** D4 0.74 (`0035a9d6…`), evidence 1.76 (`113e83fd…`), for what this increment touches.
**Verdict: NO-PASS, on one finding.** At its default bound, `get_context` does not do its job (R3-01). Everything else from round two is repaired or may stay as a recorded limit. No SERIOUS CHALLENGE.

## What ran

PostgreSQL over loopback TCP, one process at a time, `nice -n 19`, an 8 GB memory cap, in a copy of the commit. MCP and command-line paths went through the daemon's connection handler, not through sockets. Everything is under `.dev/wip/i16c/review11e/r3/`. **Demonstrated** means on that database; **reading** means from code and text only.

| Run | Result |
| --- | --- |
| Sol's three 11e modules | 47 tests passed |
| `OwnerD187`, `test_increment11c_db`, `test_migrate`, the 16b sentinel, my archive-restore test | 61 tests passed |
| My round-two scenarios | 16 of 17 pass. The other, S02, expected an escalation offer that the revised decision withdraws |
| New: context at default bounds, item-kind walk, referent lookup | Below |

## Blocking finding

**F-11E-R3-01 (High). At default bounds, `get_context` puts the task's checkpoint last and serves no ordinary paragraph.** `overview.py`, the fitting loop in `pack`. *Demonstrated.*
- **The checkpoint comes last.** With eight matching records, the checkpoint first appears on page 9, at both layers. Each page before it holds one hit and no hub line. In accepted `6a333a8` the checkpoint is on page 1.
- **Paragraphs are not served.** At the default layer (`excerpt`), four matching records of about 98 words give no hit at all. The walk shows hub lines, then stops `budget_limited` on page 3 and offers a restart at `index`, which does serve all four. Records of about 22 words are served.
- **Cause:** fixed page structure takes roughly half to two thirds of the 1,500-token bound. An excerpt of up to 240 tokens, sent in JSON and in text, does not fit the rest.
- **Breaks:** D4 §10.8 (the hub and the latest checkpoint fill 25%, retrieval 75%, at either layer); X21 and CM-6, which require the retrieval hits at both layers. Reading R-33 records that `get_context` can overflow the limit. It does not cover a checkpoint served last, or excerpts this increment chose to make too long.
- **Why the tests pass:** Sol's CM-6 test and the table test raise the bound to 2,200 and 2,400. The test at 1,500 uses short records and does not require the checkpoint.
- **My part:** my round-two repair advice, to split only what remains after the fixed structure, led to the checkpoint's delay.
- **Repair:**
  1. Put the checkpoint line on the first page before any hit.
  2. Shorten an excerpt to the room left, instead of dropping the hit.
  3. Send the snapshot token once per page, not in every hit.
  4. Test at 1,500, at both layers, with records of about 100 words: page 1 holds the checkpoint and at least one hit, and every hit is reached by continuation.
  5. If both cannot fit 1,500, the bound is a D4 question for the owner.

## Round-two findings

| Finding | Disposition |
| --- | --- |
| R2-01 Retracted basis | **Repaired** for an agent's search, the owner's search and `get_context` |
| R2-02 Coordination hit | **Repaired** |
| R2-03 Retrieval share | **Changed, not solved:** hits now lead and the checkpoint is delayed (R3-01) |
| R2-04 Declaration lookup | **Repaired:** 1,200 declarations starting with "the" no longer hide matches |
| R2-05 `recall` refused | **Repaired** |
| R2-06 D-187 | **Exactly restored.** The `OwnerD187` tests are identical to `6a333a8`'s and pass |
| R2-07 Own checkpoints | **Repaired** |
| R2-08 Capture-gap scan | **Repaired** (Sol's test, run here) |
| R2-09 Small approvals, registry growth | **Recorded limit** |

## Item kinds and states

Sol's table test covers events, renderings, every coordination kind and status, and decisions with withdrawn, missing and unreadable bases. I added the cases it lacks:
- renderings of corrected, retracted, deleted and suppressed spans;
- suppressed, corrected, redacted and retracted events;
- superseded coordination records;
- decisions whose basis was purged, deleted, redacted, suppressed or corrected.

`search` (three intents), `get_context` (both layers, with the bound raised to 3,500) and `discover` all ended normally, with no repeated item, the expected labels and no redacted or deleted text. **The table misses no defect I could find.** In `expand`, six items stopped because my script had spent its default task's allowance, so I did not judge them.

## The referent lookup

- **Correctness:** whole phrases resolve. Two readable targets stay ambiguous, and a hidden declaration does not affect the answer. *Demonstrated.*
- **Privacy:** the stored key is a keyed digest. A deleted note stops resolving at the barrier, and its row is gone after purge. *Demonstrated.*
- **Legacy rows:** the background pass keys them in batches and passes over one it cannot open. *Demonstrated.*

## Recorded limits

- **Long or popular mentions.** The lookup's 50 ms share runs out on queries of about 60 words at `orientation` and 80 to 120 at `recall`, or with 400 and 1,000 declarations of the same word. Matches are still found, but the answer is labeled incomplete and cannot state absence. *Demonstrated.*
- **Later pages.** If that lookup times out on a continuation, the page is refused and the search must restart. *Reading.*
- **R2-09**, as above.

## Not covered

Sockets, real MCP and command-line processes, the physical replica restore, Sol's mutants, the whole suite, and merging with 16c-2. One context run on a store with no built index returned no hits; I did not print its coverage.

## Changed files at `511863e` (SHA-256)

```text
a4271f72da72525eecc63d2ddda422136db6898b234f85111e0aa718b22302b9  src/upms/README.md
4c365bffe70642c65f289d5a9ae3908c7d60912e57666f5e7645b169bb52e850  src/upms/capture.py
f95f6dfd5e56d8443ed97bc715b88b6b625a1ae537135524eaf403c06d1dbc14  src/upms/daemon.py
e43b85aeec6aeef24b539ad8c5b3948cc7c2134c643f6c51961ca41e07687442  src/upms/db/migrations/0025_retrieval_escalation.sql
4ea2ae4fda16f27ceed56d4051346fa3dee19faec68da59022a740c56977a015  src/upms/delivery.py
d82e6786c75c729fbd04e1f2babf8526afd36cebd127e3ad5eeaa34da688fe85  src/upms/overview.py
0a6336eb276141e162f7f2f5db62e4d0282c5c1876924735cb4f045cffb5fe5a  src/upms/referents.py
e4bdc2d1e0d8e9c200d4ce9ac9021ab9a641a462bdbcdc6c8e796b04fcc956f1  src/upms/release.py
8ce53a284076bcd0679a5e2cd9eae5575f89f2718d7774f005dfd1f9bd78165a  src/upms/search.py
468544adf20e90ca8c95fca935185f29354f438bb755886e4264002a311bf36e  tests/README.md
3f0d02ea167a74d8da0d5421d298941c641f3330d8e227283aa4471c0147f324  tests/review_mutants.py
c52835bcfed65189de62461035274d5e6636d6b003d0b978f965855bfa20c66a  tests/review_mutants_result_increment_11e_repair_round2.md
8bf65a24aba1064c163ea04cee7c2b9f2beeffbb9fd48b567798c61b6282e6c8  tests/test_increment11a_db.py
062825d5e1eca7b23b0d85a469e1c554fe9f068648972a458dc9d73de21c6cef  tests/test_increment11e_db.py
ae0ea69c30f431b03732d8a41827f3dddec20542e7b48c8d8a3e3a3cc96972fc  tests/test_increment11e_repair2_db.py
f8b7955a7d771592a728bf9afcd00da94f157f51b795a20fe74518b8da3bc811  tests/test_increment11e_repair_db.py
```

## Evidence (SHA-256)

```text
973c93b57042e658f305365e37b252a30d6b9c66fa3f25f1865527626f606709  ctx.log
a4af6cb85666beab34326d28c29aee81c834bf9f8f6d805da1556736d52d5fa3  first-base.log
583f554e5ab0163a68327b2bd74f4675e56aaa99e263124db7a0d941eec9f857  first-tip2.log
5d1770df6038e6f5210b2158fd9ec661e95e3bde61e9593ab0578ba8117a9989  first-tip.log
0cd675a73347ea4e703190da394a29b0efa6134502d0ca2eb3335cb2a416c1b5  matrix.log
893ce4e0c22a8ed0afc8e5f1306902af3deee3ed17f14bef627e37e8222cccd7  r2rerun.log
5b0d8a8297118d1258589f84cccaa8c097c18e59c2db4e67e4639de6243659c1  ref.log
ca2e3026ba325048a0b1eda38151e8494734a0d748b4e339a76189838f739f69  restored.log
4e79ca35e2f9a67854e1743cb757ff5b037adbe252250ff2ec701a0b2df005c4  sol.log
8484a6cdb23e27f5b019e922d1998c550af5adc30f7aa0b48757e0b7785d6c2a  tree/tests/test_r2.py
e86bd8a5334df161086dba5a3bcdedbafd49876d16a1b53c16745e9420593dce  tree/tests/test_r2restore.py
42c7dce38c91f583a352aa177af8f0bb3fc161900a4a0f411d4efbf22b0e8eb5  tree/tests/test_r3base.py
77bea31295cdda81fc957ee0451e12d88fe54066342ebee7d6e8a6dfcea006c5  tree/tests/test_r3ctx.py
e01b6d5d2285a8e9860b4178f61f6126723cf18973115da7c33532c8ca0fd6b5  tree/tests/test_r3matrix.py
df00846f883f807dc24ee78fa1babf77ba6fb4c7d95d8a0ac491cf3c690c5c92  tree/tests/test_r3ref.py
38553a9575e4afd5a410be8bae093f9f287f1ad57c30b9771efd804c67dc730b  base/tests/test_r3base.py
```
