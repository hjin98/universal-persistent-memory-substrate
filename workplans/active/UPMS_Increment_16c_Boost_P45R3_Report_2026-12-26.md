# UPMS increment 16c · Boost P45R3

26 December 2026 · SSDP 7.2.1 · Codex implementation candidate for Claude review

This repair starts at merged F89 and addresses the P45R2 PASS-with-findings review, SHA-256 `545e0c59271438fbcb0a21999c6396655f305c6d1bf5cd4681f6927686e1cfef`. The available D4 0.85 and evidence 1.89 files match D-209. The governing amendment set is 1–10, 12–17, 19 and 20. The brief and repository instructions supply the D-226 through D-231 binding, whose record was unavailable in this copy.

| Finding | Judgment and repair |
| --- | --- |
| F-RP45R2-01 | Confirmed. Under D4 §12.6 and the work-area hold, a symlink at a former data locator establishes neither clearance nor ownership of its target. I chose the explicit owner action over a sweep of an unproved target. Direct deletion status names the former path and says to account for copies at the target and in the former work areas before running `unlink --` on that path. The sweep leaves the link and both places alone. Once the owner removes the link, the existing check still visits former sibling work. |
| F-RP45R2-02 | Confirmed for page processing. Advancing cursors alone still leaves healthy neighbors stranded whenever they share a batch with the same failing row. The sweep advances both cursors before applying the selected pages and retries a failed batch as individual transactions under the same custody fence. The failed row stays pending and is retried on wraparound. Failure diagnostics carry the error kind and any allowlisted code fields. The ordinary path still batches work, and a typed KMS outage keeps its existing deferral. |
| F-RP45R2-03 | Confirmed. Configuration resolves the parents of the owner and service credential directories before checking whether the paths lie inside the resolved data directory. Restore then preserves the in-instance service files at cutover. Gate B receives the original spellings as well, and restore scratch clears the original instance's aliases. |
| F-RP45R2-04 | Confirmed. Configuration errors now show the resolved data path and tell the owner to choose a location whose resolved path uses supported characters. |

The change adds 29 net product lines. The one-line `restore_command.py` edit clears credential aliases in scratch configuration. The parallel pieces' named product files were untouched. The state model, exit bases and custody fence remain the same. The removed-target file without a row and disconnected-disk cases remain for Amendment 22. The page budget is cooperative. A filesystem operation, database operation or a failed page's singleton attempts may finish past it. A sweep-wide failure before there is a page to apply still retries as a sweep.

## Evidence and limits

I produced, ran and reviewed disposable filesystem and PostgreSQL results. The four findings above were reproduced on F89 by five checks. A separate regression run exposed a stale F89 worker fixture that omitted the new `observe_seconds` argument. The fixture now explicitly requests the ordinary transfer mode. No agents were delegated. The null envelope excludes real providers and rclone, actual disk disconnection, power loss, paused Gate B effects, production and capacity qualification.

I ran two unmutated product variants on the same synthetic witnesses, F89 (`22a81698dfd6c84ac68c662d61dc0931daf65653045c062858d66160f6e0418e`) and the derived P45R3 (`d65c0f02a2e86766088fe84555812d3f22dfa828154d3cbd6fffe3a997988303`), using the observed failures to guide the repair. I applied ten distinct registered single faults to isolated copies of P45R3. The batch fault was checked against both streams.

I searched local ratification records, semantic history, and the P45R and P45R2 reports for D1 1.22 F-3b and F-46.3, D2 1.18 §§3.5 and 10.8, T84 and the deletion workload. D-209 records the owner's F-46.3 waiting-spans reading. The P45R report records F-D207-R3-01 as a D2 §10.8 wording residue. Neither bears on filesystem custody or page progress, and I found no applicable D1 or D2 tension. The D-208 package branch, external issue records and private review transcripts were unavailable within this copy. I found no Serious Challenge to the D4 clauses used here.

- F89 failed all five new checks for their intended reasons (`p45r3-f89.txt`).
- The first 104-case candidate run passed 103 cases, including P47, P51 policy and the new checks. The single error was the worker fixture's missing argument (`p45r3-candidate.txt`). After that fixture correction, all 51 backup-work, BK4 and BK5 attestation cases passed (`p45r3-custody-final.txt`). The nine worker, bounded-work and restore integration cases passed, including the linked-parent physical restore, BK11g and X12. Both Gate B routing checks passed. No named socket test was skipped (`p45r3-integration.txt`, `p45r3-routing.txt`).
- The registry has 3,488 definitions and zero invalid anchors (`p45r3-anchors.txt`). All ten targeted mutants failed their intended checks, including the five P45R3 faults, the re-anchored completion fence, and the worker abort fault after the fixture correction (`p45r3-mutants.txt`, `p45r3-worker-mutant.txt`).

## Changed files

| File | SHA-256 |
| --- | --- |
| `src/upms/backup_work.py` | `658ec51aab8a9930d8d5abbb6cd3465f9589d57bd1dfc09a7031d780f771acce` |
| `src/upms/config.py` | `651ef728167b6a0595adc422fe52a989cedb341109a0cb8816a3d2c6e6b157c2` |
| `src/upms/gateb_entry.py` | `99af09f6ccfbef16cba882219812800f5b0214771c6cbee001104eb36a4339db` |
| `src/upms/purge.py` | `1754183b9f8c921e7ca7b4cf921a63c979d6710184604ea20d165fd9eb1e0014` |
| `src/upms/restore_command.py` | `8cfdc8fae4581fb5a7bb31caab525fcf0b8a19ea325faef14aefd9454bf105b9` |
| `tests/review_mutants.py` | `24fd333cd8d481672d7eb23620eb7d60c330e10617cabfeff60b2f9ed0a102c0` |
| `tests/test_backup_work.py` | `e2f5041f79448ee9a4801ae957ff49fcc68f29379d102371704d0f2b4c81aa1f` |
