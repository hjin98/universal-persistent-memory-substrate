# Amendment 4, Draft 3 · Sol Review 3

**NO-PASS for owner ratification.** Draft 3 restores the accepted exact-ID lookup rule and fixes the A-delta coverage claim. Four issues remain in the worker fence and the evidence for coordination lookup, disclosure, and restore retries.

SSDP 7.2.1 · Export `940e88f` · Draft 3 SHA-256 `9da18450760304f6843124e746df3d002b5e2990dcb80b8c3435f5853e602365`

| Finding | Verdict | What the simplified wording preserves or loses |
|---|---|---|
| F-A4-11 | **NO-PASS** | Preserves the shared deadline and exact-process exit proof. Leaves a lease registration race and keeps an obsolete S-7 clause. See F-A4-19. |
| F-A4-12 | **PASS** | Separates staged parts from query-visible vectors, limits the evidence credit, and preserves conditional delta scoring. |
| F-A4-13 | **NO-PASS on evidence** | Preserves B20 and the §10.2 route. The positive oracle loses the canonical association check. See F-A4-20. |
| F-A4-14 | **NO-PASS on evidence** | Preserves the readable-record aggregate and separate DENY-1 case. The absent/hidden comparison leaves the readable population and resource outcome underspecified. See F-A4-21. |
| F-A4-15 | **PASS** | Keeps the fixture-only tag and entitlements, clean-world comparison, entitled union, and fixed-line withholding. |
| F-A4-16 | **NO-PASS** | Keeps the cut split and accounting witness. “The missing one recreated from the log” changes the required receipt. See F-A4-22. |
| F-A4-17 | **PASS** | Identifies the release record, removes its delivery right, and checks that the same record survives the later processing commit. |
| F-A4-18 | **PASS** | Keeps both bounds, separate label assertions, eligible-only omissions, and archive restoration. |

## Required replacements

**F-A4-19 · Point 1 · SERIOUS CHALLENGE, D4 and evidence.** Registration “before delivery” permits authorization before the barrier and registration after the revocation set is taken. S-7 also retains its data-key-only wording while adding derived leases. Replace the opening lease rule and the affected S-7/ENC-1(i) instructions with:

> Authorize and register each lease as one operation ordered against the barrier commit. Record its attempt, process identity and epoch before any reply can be delivered. From commit, block affected new releases until both fences clear. Accept a drop acknowledgement only once the worker has discarded the affected leases and dependent plaintext and can no longer install or use a late reply from that epoch. Confirmed exit of the bound process also clears its leases.
>
> Workers may receive data and derived keys only for their attempt’s named inputs. In S-7 and ENC-1(i), hold an authorized reply across the barrier and verify that it cannot be installed after clearance. In the unconfirmed-worker case, verify `barrier_deadline_failed`, pending state and blocked affected releases on retry and after daemon restart, until clearance is proven. Keep T02’s independent sender cases.

**F-A4-20 · Point 9 · Exact lookup witness.** The plan can recognize an ID even when lookup finds no record. Matching protected text alone also permits a wrong record with the same label. Replace the ENC-1(h)/X31(i) instruction with:

> Submit the literal key ID through §10.2. Require an exact identifier hit on the expected eligible coordination revision, verify its canonical `key_ref` equals the submitted ID, and compare the released protected field with the canonical field. Exclude a same-label record under a different key. Retain the other E2 fixtures.

**F-A4-21 · Point 9 · Disclosure witness.** The canonical foreign key prevents constructing a dangling dependent through ordinary writes. Comparing against a world that also removes the readable dependent changes what the reader may know. Replace the comparison instruction with:

> Under T148/T167, submit the same identifier in absent-key and hidden-key worlds with the same eligible population and resource outcome. Compare results, coverage, explanations, continuation offers and absence. Separately keep a coordination record readable while withholding its key. Require one aggregate unevaluated-record count, no key or match signal, and no absence over that part. Exercise an absent dependency at the resolver boundary with the same readable input. Keep the unavailable-directory and corrupt-permission cases in DENY-1.

**F-A4-22 · Point 5 · Restore retry oracle.** D4 §14.4 returns a receipt when the original result record is missing. Replace the `delete_confirm` sentence in RETRY-1(c) with:

> For a decided `delete_confirm`, return the original result record if it survives the cut. If it is missing, return the recorded terminal receipt with the original result identity marked “missing since restore”, without recomputing the result or repeating the write. Apply the same oracle in C-14.4-11 and retain RL-1(l).

Optional wording for Point 3 is “same resource outcome” in place of “same use of resources”, matching T148/T167.

## Examination and limits

Read Drafts 2 and 3, Review 2 and the verified delta, the implicated D4 and evidence clauses under D-209–D-212, accepted D1 1.22, D2 1.18, core 6.34, annex 6.32, profile §3.7, and targeted resolver, schema and test-source excerpts. Compared two Claude text revisions in one lineage, including their structural-atom and exact-ID alternatives. Adjudicated Draft 3 only. Zero executed variants or held-out data.

Searched the local owner decisions and prior reviews for F-43/F-46, D2 §§3.4, 5 and 7.2, and B20/I-208. Found the F-I11AR2-01/02 and F-11B-R2-09 coverage issues and the recorded 11a repairs, F621-01’s resource-outcome qualification in T148/T167, and D-209’s disposition of SC-16C8C-01. D-208 resolves the comparative-method suspension and records F-D207-R3-01 as editorial. Live issues, private correspondence and the full predecessor archive were outside reach.

F-A4-19–22 are all material findings from the review and its read-only tool checks. No agents were used. I produced, ran, and reviewed no realized results. The null envelope covers tests, mutants, timing, worker eviction and restart, installed behavior, and full-size qualification. No files changed. This reply is the requested report under the read-only instruction.
