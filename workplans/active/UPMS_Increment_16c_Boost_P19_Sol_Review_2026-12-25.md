# P19 review · 25 December 2026

**NO-PASS overall. Q1 NO-PASS · Q2 NO-PASS · Q3 NO-PASS · Q4 NO-PASS · Q5 PASS with deletions suggested · Q6 NO-PASS for sufficiency.** SSDP 7.2.1, cross-family D4 review of Claude’s change in the merged export. F-B13-05 and the serving gate are outside this review.

## Must repair before use

**F-B18-01 · Q1 · A delivered key can outlive its deadline.** At `worker.py:426–431,566–568` the reply and decoded key precede the first watchdog deadline. I stopped the real acquisition at entry to `Attempt.received` with a short synthetic lease. After 450 ms against 250 ms the key was still in the frame, with zero exit calls. Drop stayed unset, then succeeded on unwind. The drop repair works here, but §9.6 and Amendment 4 point 1 also bound lifetime. Arm an independent conservative deadline before requesting key material, covering transport and cleanup. Bind it to the actual unwrap deadline before delivery or refuse the grant. Test expiry with no barrier and the first reply stalled.

**Exit-only fails the evidence rule.** Confirmed exit is sufficient for that process. S-7 and ENC-1(i) also require a cooperating drop, plus separate late-reply and invalid-ack cases. Keep per-lease registration. Lost-reply, wrong-epoch, simulated PID reuse and daemon restart checks showed no premature clearance. 

**F-B18-02 · Q2 · The transaction clock can reject an on-time clearance.** At `committer.py:445–479` the sample precedes each scope’s marking SQL and the final serving check. Delaying that check by 1 s and dropping 1.22 s after the commit reply gave `barrier_deadline_failed`. Scopes in one commit can get different starts. A refused commit left the right sending but populated `ended`. The later real drop replaced that mark and correctly failed late. Timestamp the actual commit once, associate every scope with it and publish end evidence only after confirmed commit. Resolve ambiguous commits against durable state. Replacing the timestamp with reply time would recreate F-B9-03.

**F-B18-03 · Q2 · Restart loses clearance and competing waits can rewrite the first answer.** In the PostgreSQL fixture I dropped promptly, waited 2.1 s and emptied the same cache the restart test clears. The first wait failed. Only the start and an answer marker survive. A normal timeout then retry preserved failure, but two direct calls of `release._answer` for one epoch stored failed then clear. The SQL merges the newer value over the old. A timed-out waiter can keep running while another starts. A join timeout sets only memory (`release.py:698–705`). With overlapping waits, the same late right can be timely for the newer epoch. A controlled two-epoch wait failed where the newer epoch alone cleared. Persist each committed end, compare each barrier with its own deadline, and atomically insert its first outcome once. Keep retry eligibility separate. Test two waiters in opposite orders and restart before the first wait. I saw false failures. A live fence still blocked release.

**F-B18-04 · Q3 · The library accepts a saved yes.** With fixture owner verification intact I answered once, copied the authenticated log to a second file, used a fresh restore ID and supplied the recorded string via `LiveOwner.ask`. Both decisions were proven. At `restore.py:312–394` the library supplies the question to a caller-selected function. It attaches the current file and head to whatever string comes back. The second read catches a changed log but cannot establish who answered. At 594–603 only type and ID are checked before writing the stage log. No private constructor or database change was needed for the replay. Have the trusted entry verify, display, prompt and consume once for the restore, tenant, file and head. Leave the private upgrade proof confined to its source stage. The command fixtures use the real prompt. This witness targets the library boundary of F-B9-02 and §14.4 step 2, where a stale copy can bypass containment.

**F-B18-05 · Q4 · A log write can still stop replacement.** `worker.py:55–68,900–949` polls then writes a blocking descriptor in the shared parent. I let a second writer fill the pipe after readiness. The real logger blocked until I drained it. Both lanes share this restart path. A full pipe at poll time misses the race. Move diagnostics off the restart path with a bounded nonblocking queue and test the intervening write. Keep separate lane lifetimes, the unwinding watch and division of suspect batches.

## Limits and economy

**F-B18-06 · Q4 · README limit.** Exits 124/125 can repeat indefinitely with capped pauses. The child reports recent ends only when it schedules again. With 120 s of ordinary requests and no sweep request, `resources.py:218–230` showed zero silence and zero sweep ends.  Document the reporting window, supervisor restart reset, missed pre-schedule deaths and external supervision for other exits. Track last contact per lane and expose stale or unknown state.

**F-B18-07 · Q5 · Wish.** No ratified sentence fixes a process count, 300 s history, reason pipe or status field. Keep useful diagnostics but remove the duplicate global silence inference once lane times exist. Replace the 600 s in-memory barrier mirror, per-right completion scan and thread-local first-answer fallback with one durable outcome path. Remove the caller-supplied answer hook from public restore. Preserve attempt, process, epoch and lease checks. The 593 additions and 362 removals describe the patch.


## Checks and limits

**Q6.** All 109 selected tests passed. Worker leases 48, restore 49, surviving-log answers 4, revoked vector 1, PhysicalCutYes 1 and CopiedLogCommand 6. Unix commands ran in isolated clusters. No selected socket skip. I corrected fixture path length and initialization errors, a test selector and a probe counter. Initial mutation setup failed before substitution. I excluded those control-only runs.

Five individually anchored `p19_` mutants failed their named tests. `first_key_unannounced` left one key, `count_not_its_own_acknowledged` added an acknowledgement, `failure_frames_kept` retained a lease and `unread_answer_kept` missed a cleanup call. `ends_of_both_lanes_counted` errored unpacking rows. Assert the rows directly. The cleanup spy cannot establish expiry, the slow-commit delay follows commit and the restore substitution changes the ID. Add the cases above.

I ran and reviewed synthetic fixtures and fault probes, including the deliberately failing replay refusal. Six product variants comprised the merged control and five independent single-edit descendants. The null envelope was the original focused tests on the same data and host. The key probe intercepted exit, overlap stubbed database I/O, and the rollback and answer probes injected calls. I read the author’s measurements. No agents, production data, CLI bypass, same-tick PID reuse, power cut, full suite or other mutant claim.

I checked owner hashes for D4 0.85 and evidence 1.89 with Amendments 1–6 and 8, focusing on §§9.6, 13.2, 14.2, 14.4, Amendment 4 draft 6 points 1–2, S-7, T02, ENC-1 and BK-3. I read the patch, P19 report, P11/P16 reviews, merged code, tests and mutant anchors. Local history, owner records and reviews were searched for D1 correction and deletion confidentiality, containment and waiting-span disclosure, D2 exact coverage, retries and cost. D-209 settles F-46.3 by counts. SC-16C7-01 was routed to D4. No new D1/D2 tension surfaced. External issues, private decisions and the complete predecessor trail were unavailable.

**Input binding, SHA-256.** Ten of 24 P19 report rows still match the merge. Merged set digest uses sorted relative name, space, lowercase file SHA-256 and LF for each listed source and test.

- `P19.diff` · `e4fb2a6855aaddaa8459b997713ebf8a4575c25498ffbc4e8e07869912b2de05`
- `UPMS_Increment_16c_Boost_P19_Report_2026-12-25.md` · `b05939cfa5461976e921910c5e82905a16e5c4b1bcc31b2130a53f4fcf63b463`
- `UPMS_Increment_16c_Boost_P11_Sol_Review_2026-12-25.md` · `060b64aedf6801cb957c7a887fe78b870697fd1947f107773e32608f884a2fed`
- `UPMS_Increment_16c_Boost_P16_Sol_Review_2026-12-25.md` · `285ef548010c8d169e0d956886f9af69e7bec5b18e688fcf7f873589d38d6f12`
- Merged set · `976e2e67125a28b2402d279676e66780efeee1bf480609205577bf7b632c16aa`
