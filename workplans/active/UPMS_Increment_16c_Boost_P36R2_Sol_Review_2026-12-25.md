# UPMS increment 16c · P36R2 and P29R2 review

25 December 2026 · SSDP 7.2.1 · Codex in the Sol review role. Claude authored both repairs.

| Question | Verdict |
| --- | --- |
| P36R2 Q1 · test discrimination and independent expectations | **NO-PASS.** F-B30-03 through F-B30-06. |
| P36R2 Q2 · five parked failures | **NO-PASS.** The five observed failures have the named causes. F-B30-03 shows another fault that can pass or be folded into those failures. |
| P36R2 | **NO-PASS.** |
| P29R2 · F-B29-07 barrier | **NO-PASS.** The original stale lookup is repaired. F-B30-01 reaches the other failure write. |
| P29R2 · F-B29-08 worker | **NO-PASS.** The original custody-before-registration ordering is repaired. F-B30-02 leaves a loss path without a functioning watcher. |
| P29R2 and whole review | **NO-PASS.** |

## Findings

**F-B30-01 · must · A timely end can still get a durable `failed`.** At `release.py:709–737`, let the first blocking read and the deadline check complete before cutoff. While `settle_exited` is in flight, another thread commits the right's end and records it before cutoff. Settlement returns false after cutoff, as it can when its process scan finds nothing to settle. The final branch uses the old blocking result. The SQL witness persisted `aborted` with first verdict `failed`. The wait returned `barrier_deadline_failed`. Re-read blocking rows and use recorded end times at the final decision as well, then exercise both deadline crossings. Amendment 4 §13.2 binds the shared deadline.

**F-B30-02 · must · The guard's exit can depend on stderr.** At `worker.py:133–145,350–364`, let custody wait in a reply and the lane remain blocked. The guard observes actual session loss, then prints synchronously before exiting. The guard/custody probe raised `BrokenPipeError` with custody and the simulated lane still waiting and no exit call. A blocked stderr can also keep it from reaching exit. Give the guard the same unconditional fenced exit as custody, with diagnostics off the exit path. Add the loss-during-reply test with failing diagnostics. Amendment 8 §5.4 requires the process to stop at session loss.

**F-B30-03 · must · U4 can accept a content-bearing refusal.** At `test_upgrade_serving.py:557–574,595–612`, the missing-text assertion treats “the expected line is absent” as “nothing was served.” It even acknowledges a supplied right. A synthetic refusal carrying different plaintext passes the no-copy branch and has the same observed tuple in the archive-only branch. A successful reply can likewise contain the wanted line alongside extra plaintext. Require a bodyless refusal and no release right, compare the complete relevant body on success, and compare the exact missing-reference list. The scope-refusal oracle still follows `bool(status)`. Bind it independently to the fixture's scope and entry, and bind the `unknown` acknowledgement ID to the canonical restore record.

**F-B30-04 · must · W-37 discards the pairing of revision and size.** At `test_large_capture_db.py:213–249`, separate JSONPath projections concatenate the revision IDs and lengths. The split-input mutant put the right revision and length in different entries and passed. Compare the single input object's revision and size together and check the start and failure rows against that manifest. The allocation slot still comes from a successful product response. Supply the expected revision at the allocation boundary.

**F-B30-05 · must · TE-02 misses a wrong status in text.** At `test_increment16c8d_db.py:827–838`, only the JSON row's status is compared. The text row is picked by kind and checked for identity and anonymity. The response probe changed the text-only status to `active` and passed at all three details. Parse the rendered row and assert the same identity, kind, status and anonymity in both forms.

**F-B30-06 · must · T17 can discard an unusable retry token.** At `test_increment16c8c_db.py:508–512,577–594`, the first concurrent retry's token is overwritten before confirmation. The response probe passed with unusable nonempty tokens on that lane. Keep and validate each completed token against its released preview, replaying on isolated fixtures where confirmation would change the target set.

## Closure and evidence

F-B27-02 now separates archive-only and destroyed-copy fixtures, checks the purge at its held failpoint, names missing result receipts by identity, and opens a valid agent session before the containment checks. F-B27-03 catches a wrong same-size revision. F-B27-04 catches a missing or unusable token in the confirmed follow-ups. F-B27-05 catches a deleted-history author. F-B27-06 reads write order from independent request identities and catches a premature new offer. F-B27-07's frozen wording was corrected in the P36R2 report. A changed projection invalidates the cursor on every reuse (`history.py:41–50,87–89`).

The real Unix socket run had 14 tests and exactly five failed subtests. Both SC-P36R-01 subtests found the correction applied and its scope open after the ordinary safety-archive start. All three strict F-B11-05 subtests reported the fixture's replacement as missing even though its only surviving copy was in the safety archive. The former remains with the D4 and evidence owners. The latter remains with D4, D3 T04 and the evidence owner. Amendment 11 is parked.

D-209–D-212, D-214–D-216 and D-219–D-222 bind the checked hashes of D4 0.85, evidence 1.89 and Amendments 1–10. Read the applicable clauses and evidence rows, P36R2 report, P36R and P37R2 Sol reviews, F-B11-05, Amendment 11 draft 3 and its review, both diffs and the affected source and tests. P36R2 `d4ab8185ff9b7248aea3ee243a8408bcdabc54eb6275be3c3cbbe59fd1d5d9ee`. P29R2 `d3099059a2b06887a42a7ed8df4027b6a6c91431e7a8ebf0b90134602a563585`. P29R2 reverses at zero fuzz. P36R2's test and README hunks reverse at zero fuzz. The merged registry hunk does not reverse. The assembled registry and large-capture test have different whole-file hashes from the author report. All 2,936 assembled registry anchors validate.

I checked D1 1.22 F-31, F-45–46, F-49–50, F-53 and §11, and the hash-bound D2 1.18 from the parent checkout, including §§7.3–7.4, 9.4, 10.7–10.8 and 13. Searched W22 and its revision, W26, the amendment reviews and ratifications, and semantic history. Found F-W26-01 open on the status versus the D1 deletion marker, SC-G0-01 settled for the three D-123 surfaces, and F-D122-01 and F-D207-R3-01 open as wording. D-209 settles SC-16C8C-01/F-080-01 and D-214 settles F-A4-14/21. D-208 settles the D2 study rule SC-D205-R3-01. W22 records the Amendment 6 single-span limit, F-FS7-04 and P14’s hidden-preview challenge under F-46.2, addressed by P24. The earlier F-B24-12 and F-B29-04/06 remain outside these repairs. Found no further recorded D1 or D2 tension in these two repairs. External issues, private discussions and unexported predecessor history were outside reach.

## Runs and limits

I produced, ran and inspected synthetic results. F-B30-01 through F-B30-06 are the material findings from source and tool checks. No agents or qualification evidence. `upgrade.txt` has the five parked failures. `focused.txt` and `p29-control.txt` passed all 20 focused controls. `witnesses.txt` records the durable wrong verdict and the missing exit request. `oracle-neighbors.txt` records the retry-token and text-status false passes. The barrier probe extended the caller's observation window and kept the two-second barrier deadline.

Fifteen source states were evaluated from the furnished 42-piece tree. The assembled control, nine registered P36R2 mutants, four registered worker/barrier mutants from P29R/P29R2, and one review-authored split-input mutant. All 13 registered mutants triggered their intended failure. Split-input survived. Three additional response probes exercised the assembled tests without changing product source.

I stopped the broader exploratory run during unrelated T97 work and finished the requested controls in the focused run. The null envelope excludes the full suite, full-size workloads, production data and timing, physical recovery, other donors, and a real worker blocked during serving-session loss. Unix sockets ran on the fixture host with synthetic data. The restore child uses its fixture tokenizer stand-in. The T17 controls used the pinned reference tokenizer.
