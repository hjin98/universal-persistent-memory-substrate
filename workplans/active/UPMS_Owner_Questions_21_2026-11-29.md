# UPMS Owner Questions, Set 21: D4 0.60, Evidence 1.62 and Increment 11b (29 November 2026)

29 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

You ruled on set 20 §1 and §2 (D-193, D-194). Since then:
- **Claude drafted D4 0.59 and evidence 1.61** to state D-193 and D-194, and realized them in 11b.
- **Astra's round three** recommended NO-PASS on four Medium findings, all repaired:
  - F-I11BR3-01: the recovery clipped the allowance requirement to the class's limit;
  - F-I11BR3-02: a stored plan's filters bypassed the bound;
  - F-I11BR3-03: Q3-8 did not discriminate every clause it covered;
  - F-I11BR3-04: the boundary fixture followed the implementation.
- **Astra's round four** (`UPMS_D4_0_60_Evidence_1_62_Increment_11b_Independent_4_Astra_Review.md`, sha `8784eeaa…`):
  - found all four resolved;
  - recommends **PASS for D4 0.60 and evidence 1.62 as fit for you to ratify**;
  - recommends NO-PASS for 11b at this boundary, pending three things: a completed whole suite (now done, §4), SC-11B-01 (§2), and ratification (§1).
  - Her one new finding, F-I11BR4-01 (Low, nonblocking), is repaired at `90ad9e3`: the cross-task test now asserts the second task's own key and allowance draw.

## 1. Ratify D4 0.60 and evidence 1.62?

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_60.md` | `e87c56c02c6c3924f24b877a8f3166d68d776616a0aa705e38ab172542c3a1be` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_62.md` | `f614735403548a28eefbeca99043bbb222f5abec72c481ff5807620bf76804d0` |

- **What they change from the accepted D4 0.58 and evidence 1.60.** Only §10.7 (`discover`) and readings R-33, R-37 and R-38; and in the evidence, case Q3-8 and rows C-10.7-6 to -8 and C-10.3-21.
  - `plan_ref` re-issue, as D-193 ruled;
  - the 256-token filter bound, as D-194 ruled, judged again for stored plans;
  - every offered `discover` call within the bound.
- **Review.** Astra reviewed D4 0.59 to 0.60 and evidence 1.61 to 1.62 independently. Each change map replays byte for byte.
- **Question:** ratify both, replacing D4 0.58 and evidence 1.60 as accepted-current?
- **Recommendation:** ratify. SC-11B-01 and the other open items stay open, as Astra notes.

## 2. SC-11B-01: `discover`'s similarity proposals and hub orientation (repeated from set 17 §1 and set 20 §3)

- **The gap.**
  - D4 §10.7 and X31(n) ask for up to 5 similarity proposals.
  - A similarity proposal is defined only against a query vector, and `discover` has no query text.
  - Annex R14 item 1 adds hub orientation.
- **What exists.** No proposals, stated as `not_evaluated` with reason `no_query_text`. Hub orientation is left to `get_overview`.
- **What depends on it.** X31(n) and C-10.7-3 are unevidenced. Astra will not recommend 11b's acceptance until you rule, or set an acceptance scope that keeps these obligations open.
- **Options:**
  - (a) Revise D4 §10.7: no similarity proposals without query text, stated as not evaluated; hub orientation through `get_overview`. Claude drafts the small D4 0.61 and evidence 1.63 for Astra, then asks you to accept 11b.
  - (b) Define a query-less sample, for example the most recent records per cell. It is new D4 behavior with its own design, review and implementation.
  - (c) Accept 11b with SC-11B-01 as a stated open limit: X31(n) and C-10.7-3 stay open and owed, and are excluded from 11b's acceptance.
- **Recommendation:** (a). Without query text, a similarity proposal has nothing to be similar to, and `get_overview` already serves hub orientation. (c) is faster but leaves a contract that nothing realizes.

## 3. 11b's acceptance: not asked yet

It follows §1 and §2:
- after (a), once Astra confirms D4 0.61 and 11b;
- after (c), on Astra's confirmation within that scope.

## 4. For your information: 11b's state

- **Code:**
  - tip `25d413d` on `upms-increment-11b`;
  - 11a merged at `5583336`;
  - nothing pushed.
- **Runs:**
  - at `6475c9d`: affected modules 478 tests OK; 14 targeted mutants, all killed (one after its test was widened);
  - at `20ec19f`: the whole suite, 1,043 tests OK, with no leaked directories;
  - at `25d413d`: the 11b module, 56 tests OK at `90ad9e3` (`25d413d` adds only `tests/README.md`).

## 5. Still open

- **Owner Questions 19 §3.** May Claude repair the other operations' routed recovery defects (C-10.3-22) in their own "recovery fit" increment after 11b?
- **Owner Questions 16 §8:** SC-I11A-01 to -03.
- **Owner Questions 16 §11:** core §7.4 for tagged records in the E2 index.
