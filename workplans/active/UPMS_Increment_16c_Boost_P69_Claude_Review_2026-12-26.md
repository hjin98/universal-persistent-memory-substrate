# UPMS increment 16c · P69 · Claude review

26 December 2026 · SSDP 7.2.1 · D4 review of the merged F144 · Claude (AI)

**NO-PASS**, for F-RP69-01 and -02. One change repairs both. The late cut disclosed or misstated nothing in my probes.

## Findings

**F-RP69-01 · must · The cut reply is not bounded, and is packed again under the commit lock.** `overview.py:1339–1353, 781–788`, `release.py:494–495`.
- Each finished row is now tried in a whole rendered and counted page. With the pinned tokenizer, 4,000 rows took 6.3 s at L1 (`pack_cost.txt`).
- Any commit in the scope before the release, a hidden one too, packs the page again inside the release transaction. With 600 rows this held the commit lock for 0.67 s (`lock-F144.txt`).
- Amendment 16 allows a "bounded incomplete reply" after the cutoff.
- **Repair:** skip a row whose own size exceeds the room left (three lines, `make_fit.py`). Row counts and page sizes stayed equal in ten cases; 4,000 rows took 0.38 s. F-RP69-02 ends the packing under the lock.

**F-RP69-02 · must · The second release path is not needed.** `delivery.py:216–217, 386–391, 493–506, 518–523`, `release.py:494–495`, `overview.py:781–788, 913`.
- In the code that I read, tags, deletions, corrections, redactions, session grants and suppressions fence the held right, and the next attempt compacts again. The release's check of each item catches a permission change. So `refresh` repacks mainly for commits that take no row.
- **Form that passes,** 30 net lines less:

```
delivery.py, release.py: the F143 text
overview.py, compact():  … crypto.check(); return result   # no refresh
overview.py, build_page: without result.cut_if_late
overview.py, pack():     the three lines of F-RP69-01
```

- It gives up the extra attempt after the last one. Amendment 16: "Keep the existing refusal if the release fence cannot be satisfied." W-65, W-75, 8d and 8e do not ask for more.
- Still smaller forms break a text. Only the notice: W-75, "Fail a dropped row that qualifies and fits". A fresh cut: Amendment 16, "Stop projection work at expiry". No position: 8d and W-65.
- Two test expectations return to the older rule: withdrawals run with the product's four reassemblies, and a fence at the last build is refused. The faults `p69_cut_loses_the_last_right` and `p69_cut_fenced_before_validation` go.

**F-RP69-03 · limit.** The re-anchored fault `rp61_lost_rows_stay` disables the check in `refresh` and survives its named test (`mut-rp61.txt`). It goes with -02.

**F-RP69-04 · limit.** `overview.py:933–935`: if the compact page does not fit here, the reply says `page_over_limits` without the index call that `build_page` adds. From reading. Repair: the same wrap.

**F-RP69-05 · limit.** `restore.py:1576–1635`: another operation of the same kind under the allocated identity is still attached, except for confirmed deletions. The caller must reuse the identity on purpose. From reading.

**F-RP69-06 · limit.** I-87 still says exit 125 for an unconfirmed clean-up. A supervised child uses 126.

**F-RP69-07 · limit.** A compact row with more than eight sources counts the omitted ones without a token to read them.

## Answers

1. I found no withdrawn row, late use, wrong time, count or commitment, and no loop. After a withdrawal the total is null, as in other cuts.
2. Yes: F-RP69-02.
3. True. My draw: index 484, excerpt 495, first page 1,340 tokens. The repair is right.
4. Yes. All 16 ordered pairs gave the winning reason; the time was unknown only when both reports name the same reason. A child killed from outside ends the supervisor with 137 or 143 and no reason.
5. Tenant, person and kind are checked on all three paths. F-B62-10 is covered in part: no binding is stored in canonical replay. A receipt-only restore lasts, so one later log outage is enough; that is no true double fault. The reply is then a true but less exact refusal: limit.
6. Whole. The F143→F144 delta equals P69's. Only P65 touched `delivery.py` (one line, present); neither touched `release.py`. The intended assertions catch all ten faults.

## Basis

- **Realized results.** I ran synthetic fixtures on local PostgreSQL with patched clocks. The recommended form passed `test_hidden_changes`, `test_release` and `test_overview` (160 tests). Not examined: whole suite, owner stores, real suspend, log outage or restore, pilot load. No natural cut occurred with up to 1,200 notes; the 600-row case forces the expiry.
- **Variants.** Three forms of one lineage: F144, a smaller form with a second check at release, and the recommended one without it. The second failed four assertions at first: one missing key check, restored, and three in one real-clock test that then passed twice, which I put down to load. Also 13 single faults.
- **D1/D2.** Only F-46.2 bears on answer 1. Searched: semantic history and D1 1.22 reading records. Found: SC-16C8C-01 (D-209), not relevant. Not searched: W22 maps, the D-208 package, hosted issues.
- Files: `scratch/rp69-probes` (`small2.diff`, `make_small2.py`, `make_fit.py`).
