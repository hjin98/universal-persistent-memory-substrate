# Amendment 4, Draft 2 · Sol follow-up review

24 December 2026 · SSDP 7.2.1 · Codex review of Claude’s revision

**NO-PASS.** Worker revocation needs a complete fence contract. X27’s revised waiting oracle is sound, but its A-delta note overstates the implementation and its coverage. Point 9 changes an adopted search rule and leaves the disclosure boundary ambiguous.

Draft 2 SHA-256 `b4cbeedc1bf503d6ccda68278620c1dc76964b71b5205bbe025aeb2cb5ecc7db`. Prior review SHA-256 `32b1b20afeb1c5afd0920fe9c51a08507c6dff2fba0dd3990d8aa3ed1dac0016`. Export baseline `940e88f98926159fbd247249f2aa55c4cce136d0`.

| Prior finding | Draft 2 verdict | Reason |
| --- | --- | --- |
| F-A4-01 · 1 | NO-PASS | Stronger protection retained. The shared deadline, proof of exit or drop, and failure behavior need F-A4-11. |
| F-A4-02 · 2 | PASS | Affirmative, head-bound owner evidence and revalidation preserve the existing proof conditions and closed-unproven branch. |
| F-A4-03 · 3 | NO-PASS on evidence | The union and clean-world rules pass. T111/V-13 need the fixture binding in F-A4-15. |
| F-A4-04 · 4 | PASS | The JSON-only acknowledgement and content-bearing preview exercise both response forms. |
| F-A4-05 · 5 | NO-PASS on evidence | Cut and accounting rules pass. C-14.4-11 and RETRY-1(e) need F-A4-16. |
| F-A4-06 · 6 | NO-PASS on evidence | The 100,000 gross arrivals and monthly oracles are now specified. The cleanup witness still needs F-A4-17. |
| F-A4-07 · 7 | NO-PASS | E1, E2, waiting and saturation oracles pass. The A-delta assertion and coverage claim need F-A4-12. |
| F-A4-08 · 8, V-10 | PASS | The pinned detector, byte ranges, threshold and same-script fixture replace the unsupported language assertion. |
| F-A4-09 · 8, TE-02 | NO-PASS on evidence | The qualifier and priority rules pass. The witness needs both bounds in F-A4-18. |
| F-A4-10 · 9 | NO-PASS | The conflict is recognized. The proposed exception to B20 and the disclosure ambiguity remain. See F-A4-13 and F-A4-14. |

## Required replacements

**F-A4-11 · Point 1 · SERIOUS CHALLENGE SC-16C7-01, D4 and evidence.** Terminating a confirmed worker identity is sound. A kill request or socket closure proves no exit. A pre-commit lease reply can arrive after the epoch advances, and §13.2 currently waits only for send owners. The 2 s acknowledgement target permits a pending failure. Separate waits can consume two budgets.

Add to §13.2 and reference it from §§3.2 and 15.

> At barrier commit, fence affected older-epoch publication and lease authorization. Register each lease against its attempt, process identity and epoch before delivery. Include in-flight replies in the revocation. A drop acknowledgement covers the barrier epoch, the affected leases and their dependent plaintext, including any late replies. Accept it from the bound worker, or confirm exit of that exact process. upmsd may terminate that process. A closed connection or a signal sent is insufficient. At the barrier commit, start one monotonic 2 s fence deadline shared by the sender and worker waits. Start worker revocation promptly, without waiting for the senders. Include durable decision and acknowledgement work in I-5’s measured latency. A missed target never permits acknowledgement of an unfinished fence. If either fence is unfinished at the deadline, return barrier_deadline_failed, leave the request pending and the committed restriction in force, and keep affected releases blocked until clearance is proven, including on retry or restart. Lease expiry remains measured from the authorizing unwrap.

> In S-7 and ENC-1(i), exercise data and derived leases only for the attempt’s named inputs, a late lease reply, a cooperating worker, confirmed termination, and an unconfirmed worker at the shared deadline. Assert no affected release or success while blocked, including after retry. Preserve T02’s independent sender witnesses and measure the combined path in I-5. Map the worker deadline branch to C-13.2-14 and the lease checks to C-3.2-9/10 and C-15-4/11.

**F-A4-12 · Point 7 · D4 and evidence.** X32(g) and `index_jobs.py` allow staged A parts. Search reads the published catalog. Annex R6 and D2 §3.4 permit uncovered delta reporting, and D2 §5 gives similarity no absence authority. C-10.3-6 cannot credit a nonempty vector-delta scan from X27.

> No unpublished A vector is query-visible in this slice. Rebuild parts may exist in staging without serving. X27 checks that uncovered eligible spans are reported under §10.5, staged parts are excluded from results, and the incumbent serves until cutover. C-10.3-6 credits the published-vector scoring witness and records the nonempty query-visible A-delta branch as unexercised. Retain §10.3 step 4’s conditional scoring duty.

**F-A4-13 · Point 9 · SERIOUS CHALLENGE, D3 owner and D4/evidence.** Annex 6.32 R2 assigns exact key lookup to the retrieval inventory. It does not prescribe the `key:` syntax. D-205 adopts Set 25 B20, which imports Set 16 §10/I-208’s explicit structural exclusion. D4 §10.2 and `search.py` already have a distinct exact identifier path. Use that path. Normalized label equality under `key:` would require a superseding owner decision and a defined predicate and mixed-formula semantics.

> In §9.2, read coordination-key lookup through the exact identifier resolver in §10.2. A request naming a recorded key ID can find eligible coordination records by canonical key reference. Retain §10.3 step 10 and R-44 for structural formulas. In ENC-1(h) and X31(i), submit the literal key ID through §10.2 and check exact resolution and the released protected witness against the canonical reference. Keep the other E2 fixtures. In X16 and C-10.1-7, verify that a structural-only key: query leaves eligible coordination records unevaluated and makes no absence claim over them.

**F-A4-14 · Point 9 · SERIOUS CHALLENGE, D1 F-46.2 disclosure.** Counting a readable dependent record can be legitimate. A skipped part keyed to a hidden match would reveal existence through coverage or absence. DENY-1 separately governs unknown permission state.

> Apply §7.1 to both the coordination record and registry key before resolving or releasing protected fields. Hidden records contribute nothing to observable lookup or coverage. For an independently readable record whose key is absent or unreadable, report only the aggregate unevaluated readable records, with no key identity, text or matched-key signal, and withhold absence over that part. Require the same response for absent and hidden targets under the same resource outcome (T148/T167). Separately exercise DENY-1 with unavailable directory or corrupt permission revision and require denial.

**F-A4-15 · Point 3, T111/V-13.**

> Bind embargo and both reader entitlements in the fixture only. Compare the unauthorized reader’s response with the older source absent at the same public state and resource outcome. Also assert the entitled reader’s source union and withholding of the indivisible line.

**F-A4-16 · Point 5, C-14.4-11 and RETRY-1.**

> C-14.4-11 applies the original-result or missing-result receipt rule to decided recovery-log entries. RETRY-1(c) checks the nonlogged coordination branch under the same principal and logical binding, and checks the applicable gap in search or history. In (e), observe the accounting failpoint and the bytes sent, and assert one durable write effect after the successful retry.

**F-A4-17 · Point 6, T97.**

> Seed an identified release record with no surviving delivery right. Trigger an ordinary processing commit more than 90 simulated days later and assert that the same release record survives.

**F-A4-18 · Point 8, TE-02.**

> Exercise both a fitting bound and a just-too-small bound. At the fitting bound assert recorded and the applicable interpretation label separately. At the smaller bound assert the operation’s priority or fallback and eligible-only omissions. Treat the listed surfaces as examples covering every applicable copy, including restoration from the archive.

## Examination and limits

Read Draft 2 against the prior findings and Draft 1 delta. Checked the matching owner pins for D1 1.22, D2 1.18, core 6.34, annex 6.32, D4 0.85, evidence 1.89, the D-209 waiting reading and Amendments 1–3. Read profile §3.7, the D-205 decision and register lineage, the implicated evidence rows and the relevant search, worker, publication and fence code. The enclosing HEAD is `1a866b3`. The selected source files matched the export baseline.

**Material findings and null envelope.** The table and F-A4-11–18 contain the material findings from this review and its static tool reads. No agents, tests, mutants, host probes or owner tool ran. Prior probe summaries supplied provenance only. I produced, ran and reviewed no realized results and prepared no execution or qualification evidence. Timing, actual process termination and memory eviction, installed behavior and full-size closure remain outside this examination.

**Variants.** Two Claude text revisions in one lineage, with only Draft 2 adjudicated here. Two Point 9 designs compared on paper: Draft 2’s structural exception and the existing exact-ID route retained under B20. The latter preserves the accepted boundary. Zero executed variants or held-out data.

**Recorded D1/D2 tensions.** Searched the local authority, predecessor 11a/11b reviews and owner records, D-205/D-207 reviews, closure notes and semantic history for F-43/F-46, I-208, uncovered delta and hidden-key coverage. Astra’s F-I11AR2-01/02 and Claude’s F-11B-R2-09 concern D1 F-46 and D2 §7.2. Claude’s 11a round 13 records the same-stop and readable-keyless repairs, within the accepted `fdf9689` lineage. Astra’s F621-01 was open in the older ledger. Annex T148/T167 now bind the resource qualification. D-209 dispositions SC-16C8C-01 for F-46.3 waiting counts. D-208 ends the comparative-method suspension and leaves Astra’s F-D207-R3-01 editorial residue in D2 §10.8. No reached tension changes the A-delta judgment. Live issues, private correspondence and the full predecessor archive were outside the search.
