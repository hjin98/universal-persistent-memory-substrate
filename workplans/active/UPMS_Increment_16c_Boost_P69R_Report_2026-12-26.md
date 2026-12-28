# UPMS increment 16c · P69R

26 December 2026 · SSDP 7.2.1 · D4 repair on merged F151 · For independent Claude review

## Findings and repairs

- **F-RP69-01/02.** The compact fitter tried a full page for each finished row, and the release hook could repeat that work while holding the commit lock. P69R takes the `small2` release path on F151. The ordinary fence and dependency checks protect the fixed page, with the original attempt's key clock checked at commit. A fenced final safety attempt gives the ordinary refusal. The repair keeps P72’s reader registration, discard and key-cache attempt, and P71’s removed-item check.
- The fit first checks a row against the remaining room, then measures each candidate page it can serve. The starting checkpoint can displace its separate locator in both forms. W-75 says “Fail a dropped row that qualifies and fits.” The checkpoint case therefore gets an exact fit even when the standalone size exceeds the room. Vote 8d and W-65 keep the original known position, null read time, coverage and no current token. Vote 8e keeps the actual start. Amendment 16 permits the bounded reply and safety checks after expiry and says “Keep the existing refusal if the release fence cannot be satisfied.” Amendment 21 supplies the withdrawal and fence rule. Amendment 15 requires a renewed deadline check after the wait.
- **F-RP69-03/04/06/07.** The old `rp61_lost_rows_stay` fault lost its hook. It and the two P69 faults that required an extra right were removed. A compact reply that cannot fit uses the index recovery, with the selection preserved. I-87 gives a supervised child exit 125 when a revoking stage remains active after 1 s and 126 when lease cleanup is unconfirmed. A compact row still counts omitted citations and releases its complete dependency set. Amendment 25 B says “a compact reply from unfinished work carries no continuation.” A fresh ordinary view can issue a source walk.
- **Material findings.** The standalone row-size gate in the proposed fit overlooks the room returned by removing the starting-checkpoint locator. The preliminary fixture also exposed P72's confirmation wait for the still-registered overview reader. The deletion test now observes the committed restriction, the filtered reply and confirmation after the reader clears, using the same request identity. The other preliminary failures were final-fence fixture expectations. No new domain challenge emerged. No agent ran in this author turn.

**Size and open items.** Product Python shrank by 18 lines from F151 (`delivery.py` −18, `release.py` −2, `overview.py` +2). F-RP69-05 remains open for same-kind reissue attachment. Near-bound candidates still need exact page trials. Independent review, owner acceptance and pilot timing remain open.

## Evidence

**Variants and realized results.** I produced, ran and reviewed synthetic results. I ran three fit variants on the same rows. They were the F151 baseline, Claude's `small2` fit from F144, and P69R on F151. The preliminary modules also exercised one earlier P69R integration snapshot before the oversized-row guard. At a 560-token context bound with the pinned tokenizer, F151 and P69R kept the checkpoint and `small2` dropped it. The stand-in reproduced the split at 614. With 4,000 finished L1 rows all three returned 19 rows at 2,962 tokens. The tokenizer saw 49.57 million characters on F151 and 2.35 million on P69R. The fits took 6.00 s and 0.37 s in this shared-host draw (`p69r-pack.log`).

**Null envelope.** Disposable PostgreSQL, synthetic records, fixture-only owner calls, patched projection and key clocks, isolated fault variants, and the pinned local assets. The pack probe exercises rendering and counting without PostgreSQL. No production store, real suspend, retrieval-quality study, pilot-scale workload or full W-90 matrix was exercised.

**D1/D2 search.** I checked hash-bound D1 1.22 F-46.1–.3, D2 1.18 §§2, 7.3–7.4 and 10.8 under D-208, both W22 maps, semantic history, and the P32R, P61 and P69 records for false absence, hidden work and coverage, and reference-token and evaluation tensions. I reached F-B28-01/02 (D-228), F-A4-14/21 (D-214), and SC-16C8C-01/F-080-01 (D-209). The registers also record D1 F-D122-01's editorial debt and the P14/P24 deletion-preview finding, and D2 SC-D205-R3-01 as answered, with F-D207-R3-01 and F-FS7-04 outside this repair. Hosted issue records and the underlying study or pilot runs were outside the available review. I found no new D1 or D2 conflict in the changed paths.

**Whole modules.** 390 passed across the eight requested module runs with `nice -n 19` and at most two test launchers. Unix fixtures ran. Each module's log uses the module name. The opening run included the Unix required-copy test.

| Module | Passed |
| --- | ---: |
| `test_hidden_changes` | 49 |
| `test_release` | 22 |
| `test_overview` | 97 |
| `test_overview_replay_db` | 2 |
| `test_increment16c6a_db` | 84 |
| `test_opening` | 23 |
| `test_coordination` | 24 |
| `test_deletion` | 89 |

The eight focused controls and the retained pre-snapshot recovery control passed. The preliminary hidden-change run had four fixture failures from the final fence and P72 custody expectations described above. The preliminary overview run passed 97. The final module results supersede those runs.

**Planted faults.** All six new `p69r_` faults and three retained faults were caught at their intended assertions. They are nine single-fault derivatives of P69R. Two witnesses initially errored on missing output. Their final assertions identify the missing recovery call and missing start row directly. The other new faults exercise lock-time repacking, expired keys at release, an extra final right and whole-page sizing for oversized rows. The retained faults exercise withdrawal, pre-snapshot recovery and key-clock renewal. Each fault has a text log under its label. All 4,093 definitions matched their anchors and all mutated Python forms compiled (`p69r-anchors-compile.log`).

## Changed-file SHA-256

| File | SHA-256 |
| --- | --- |
| `src/upms/delivery.py` | `94e9353f61ebe525a28ef3a497e102f7fbb809b8d3751aaaf1e18ddd271c94fc` |
| `src/upms/overview.py` | `5693d209621d4c19d3c29c03e4990c8d7a733ccd1062d8509b7e9fda74778d64` |
| `src/upms/release.py` | `ed2f2b7ef938c44887391a18363df0f83d499be84800e7cb5014fda5ca048ac0` |
| `src/upms/README.md` | `c79228fda6a72975046dbb8ebcef561838736b506468fab30d8eb50b5e343b8c` |
| `tests/test_hidden_changes.py` | `08a2e6ecb405586d0aa835b50b9f2dc7531aa41cd7a5e0f1cbd28f4c6379b218` |
| `tests/review_mutants.py` | `bf36af311d4ba42c57c14de964f66e9a78080e80f17487a4bb86c3e49490c3ef` |
| `tests/README.md` | `bc17c4ae2d1a3fdd2c2d9c2efe99a9a169a5f6e548ef4d8a842ab031ddf93fbe` |
