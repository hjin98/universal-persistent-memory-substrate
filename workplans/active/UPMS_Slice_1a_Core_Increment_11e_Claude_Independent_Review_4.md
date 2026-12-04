# UPMS Slice 1a-core increment 11e: independent review, round four

**Reviewer:** Claude (Anthropic, Opus 5.5), from another model family than the author (GPT-6.2 Sol, OpenAI). SSDP 7.2.1. 3 December 2026.
**Subject:** increment 11e as a whole, at `cbf8016` (last change on `511863e`), branch `upms-increment-11e`.
**Authority:** D4 0.74 and evidence 1.76, for what this increment touches.
**Verdict: PASS** for increment 11e within its stated scope, with the recorded limits below. No SERIOUS CHALLENGE. Acceptance is the owner's.

## F-11E-R3-01: repaired

All demonstrated on PostgreSQL (loopback TCP), at the default 1,500-token bound, at both layers:
- The task's checkpoint is the first line of page 1, with two or three hits beside it.
- Records of about 22, 98 and 288 words are all served. In round three, none of 98 words or more was served at the default layer.
- With 12 records of up to about 720 words and 8 hub lines, every hit and every line appears exactly once, in 5 pages at `index` and 8 at `excerpt`. The largest page was 1,490 tokens.
- Every excerpt is exact text of its record. `expand` from the citation returns it, and a record with several spans is cited and quoted at the right place.
- A long checkpoint falls back to its headings, as in accepted `6a333a8`.

## The change itself

I read it once for defects that endanger authority, data or correctness and found none.
- **Compact tokens:** tenant, principal, session and plan are bound by the encryption. Tokens in the old format still verify.
- **Shared snapshot:** a separate one is sent whenever retrieval and the hub were read at different positions.

## What ran

My round-three item-kind walk and Sol's new tests pass. Of 95 tests in four related modules, 94 passed. The other, `test_F08_context_recovery_measures_a_hit_only_page`, is **unstable: it failed 5 times in 60**. Its page is so close to the limit that the varying length of opaque tokens decides whether one or two hits fit. Both outcomes stay within the bound, so the product is right and the fixture is not. **Fix it before merging**, by making its second hit clearly too large.

## Recorded limits that stay

- **Approvals are small.** Each covers the smallest page, so reading a long record can take many. Each spent-allowance search also adds an approval row that nothing removes (R2-09).
- **Declared mentions.** On long queries, or with hundreds of declarations of one word, the lookup runs out of its time share. Matches are still found, but the answer is labeled incomplete and cannot state absence. If this happens on a later page, the search must restart (the restart is from reading).
- **Excerpts** in `get_context` can begin in the middle of a word.
- **Many scopes or a restore gap** add fixed structure to `get_context`. Their effect at 1,500 tokens is unmeasured (reading R-33).
- **No time estimates** until increment 17 fits a predictor (D2 §7.2).
- **Evidence text, for its owner:** X31(c) asks for an adapter-outage interval the store does not hold. V-56 and V-1 misstate which access entries match the owner.
- **Sol's proposed readings,** such as the one-hour approval lifetime, still need the owner's disposition.

## Not covered in any round

Sockets, real MCP and command-line processes, the physical replica restore, production load, the whole suite and Sol's mutants. Merging with 16c-2 and renumbering migration 25 remain.

## Changed files at `cbf8016` (SHA-256)

```text
4ebeea6d21deae192c9ccc900d01902be471721c346433460f58c2bd8faae423  src/upms/README.md
5a806d77f47c7924a9f188e9cb561fcb25c6308df35ed3da1925739531eff18b  src/upms/overview.py
73011a6b9eae530fb16ae2d07d5846d9cb2f4daa84243592e71f4c6bb34e0d71  src/upms/search.py
b67734d63554eaf384a456adb1e63d64d7d3e6a261e40e730f851d07f072407f  src/upms/tokens.py
58d1b5c28af157f42307ff7432a7515966e089f74cfc23987c364d317d446e4e  tests/README.md
369071315786d1b452002f6502c4768b10bb6efd8a64e1c51c2bbbdaf30b5d62  tests/review_mutants.py
ca835233b6dbcbff77eb95a47c030f80e554b92f637018bf8c1ca7588c5ec9de  tests/review_mutants_result_increment_11e_repair_round3.md
1907cd3025cd0f116e1c56b90abefbcdcccf99324eb48ca901b730ba977c495a  tests/review_mutants_result_increment_11e_repair_round3_final.md
e7b04329d8abbb09d4b898e30df390d5089bc53b8936b082534c97d45ed0c942  tests/test_increment11e_db.py
4f8213339cfe6c8aee549ff813d53a30a3da54b7641cae970a61ddeb78ff2fc1  tests/test_increment11e_repair2_db.py
12136a24c037cde0e932f02b32a9c2eba5d68a39c407e953892cdce49e9f4919  tests/test_increment11e_repair3_db.py
4ee952be5a3d02868def64cb62654d413d215b3584a22a793d95bfd894cbbb3b  tests/test_increment11e_repair_db.py
```

## Evidence under `.dev/wip/i16c/review11e/r4/` (SHA-256)

```text
85f4110fe7bf9df6f58da47713781c810d943c5bcf90a06c328f7f83dc09f5ed  cp-base.log
3b4f189f8d09f462f73838fbb50f9f62c6816ab75cbbcbcc76acf4b3f403e73f  cp-tip.log
f85ecc45f9f96582cf5927a3ce3c484b3c154a22683b7e3189868f9edfeb290b  flaky.log
cefa14672a16a454a31846749f8af6259cdaa779a8ee074c80c5fff6348adcc5  modules.log
12fbf93e5b5dff3d5a51506408897a5c18e15c7274646816bac20b8a03c82712  r4.log
281ce56cade593e118d06a51adf1281cf975f72b794fe3eecb04b92b38bb0884  rerun1.log
5423ef744294766167aefc3f91c49c8fc0c909fbdae0797c785a6530821e5b62  rerun2.log
f3c7e1918179d0d8c997bd654659be69e8e67332fafae3c9ec20fe24583cf299  rerun3.log
42c7dce38c91f583a352aa177af8f0bb3fc161900a4a0f411d4efbf22b0e8eb5  tree/tests/test_r3base.py
77bea31295cdda81fc957ee0451e12d88fe54066342ebee7d6e8a6dfcea006c5  tree/tests/test_r3ctx.py
e01b6d5d2285a8e9860b4178f61f6126723cf18973115da7c33532c8ca0fd6b5  tree/tests/test_r3matrix.py
42d4b8461326f8f80da6d517f087ed5a06e57aa4805595cd143c3992ae519845  tree/tests/test_r4cp.py
df4fe65b8ed3a8064271ba16bca8e5b95878c815db3c01b5916b9b0ce1da368e  tree/tests/test_r4flaky.py
815cca7f3d52af20e347cb07f3fee45ecf5ce0884767eaacb24d3a437cc2354e  tree/tests/test_r4.py
```
