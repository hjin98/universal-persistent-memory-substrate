# D4 0.85 · Amendment 27, draft 3 · Long index work

26 December 2026 · SSDP 7.2.1 · Codex (GPT-6.2 Sol) · **Candidate, not in force.** Claude reviews. The owner decides.

## Text

**Old, core §14.2, Amendment 15 Text 1:** “Sealing, verification and committing an intermediate staging record renew nothing.”

**New:** Sealing, verification and committing an intermediate staging record renew nothing. Under D4 §15 a rebuild or index-key rotation may publish the exact sealed parts without reopening their inputs if an earlier staging commit was admitted in time. Start a fresh attempt immediately before the first covered act or, for a sealed-only switch, at admission. Check that attempt at admission. Every covered act keeps its applicable input deadlines.

D4 cannot grant an exception to the core’s submission rule. D4 §15’s existing Effects sentence stands.

**Add under D4 §15, Removals and opened material, Effects:**

> For a rebuild or index-key rotation, apply the clock and removal rules at staging admission to the part and its inputs in every scope. Bind the exact sealed bodies to the existing segment row, with the part’s ranges, analysis generations, program, key version and recorded input identities. Include rendering sources and E2 referents. The exception requires that admitted row.
>
> In the publishing transaction check each staged part against current authority in every contributing scope. Require its bound bodies and authorized wraps, current job and catalog, applicable program, key and processor permission. Check durable removals and restrictions, including after cleanup has been credited. Suppression alone does not bar index publication (§12.4). Compare the recorded inputs and dependencies to what may be published now. Withhold unproved parts. An unrelated epoch advance leaves the part usable. Discard invalid parts and reoffer eligible survivors. Order the check with changes through commit. On rotation check both exact tiers, then switch atomically. Reconcile an uncertain commit before retrying.
>
> Later notes and renderings follow §§9.3–9.5. A text replacement or retraction, or withdrawal of a rendering or its source, bars publication of affected entries. After a language tag changes, the old exact entries keep their generation and give no coverage, statistics or result for that span. The current generation goes to the delta under §12.3. Keep the existing rebuild coverage rule. Give waiting barriers priority and qualify the switch under I-5’s existing acknowledgement target.
>
> At the switch durably record pending body removals and resume them after restart. Retired bodies never serve searches. Delay extends no key use or retention (core §14.2, D4 §15). Retired bodies may leave in later commits, before any deletion in their scope or one they affect across scopes reaches `purged_live`.

**Evidence 1.89 §4.5, T180 U3, Amendment 15 Text 4.** Old oracle sentence: “A new submission for publication of the expired output is refused.” Replace it as below. Add U12 after U11 and append “Require evidence U12.” to core T180.

| Part | What is done | Required | Fault caught |
| --- | --- | --- | --- |
| U3 Renewal | While the inputs are live, separately verify, reseal and commit an intermediate staging record as renewal controls. Let the earlier input deadline pass before the new publication submission. Separately try verification or resealing after expiry wherever that act needs the expired material. Rebuild from reopened inputs, once with one input removed. Reopen a published record | Except under U12, refuse a new submission for publication of the expired output. Refuse any newly checked verification or resealing that needs an expired input. Sealing, verification or an intermediate commit supplies no new lifetime. The rebuilt output is published, nothing of the removed input is, and the record opens | A new key, seal or staging commit renews old work |
| U12 Sealed parts | **1. Keep.** In X27 and ENC-1(d) let the staging attempt expire. Publish after an unrelated same-scope deletion and, separately, an E1 language-tag change. **2. Refuse.** In each tier delete, and separately correct by replacing, a staged input before the switch. Retry its stale selection after purge credit. Separately remove an E2 referent in another scope before staging admission. **3. Time.** At the bound workload queue a deletion during the switch | **1.** Same eligible parts publish atomically without reopening. Old analysis gives no coverage. **2.** No withdrawn bytes or coverage enter. Inspect bodies and catalog. **3.** Apply I-5, timing queue wait and acknowledgement separately. Keep U2 for covered admissions | Restart of survivors, resurrection, hidden barrier delay |

## Review answers

| Finding | Answer | Reason |
| --- | --- | --- |
| F-A27-08 | Scope to indexing | §12.4 excludes suppressed notes from some reads. |
| F-A27-02 | Take with guards | V-6 and A22 §12.4 require physical removal. Check restart after the switch and between cleanup commits. |
| F-A27-09 | Take | Cover expired appends and corrected inputs. |
| F-A27-10 | Take | Disclose the gap. |

**Code.** `index_jobs.py:181–191,733–776,950–971,1284–1468,1533–1542`: preserve unaffected parts. Protect staged bytes and validate their bindings with canonical dependencies (`deletion.py:609–634`, `e2.py:28–36`). Prepare checks outside the switch and prove they still hold inside. `committer.py:445–455,672–695`: check at admission. Rotation’s protected registry and hub work can still stall.

**Alternatives.** Dual generations need dual-key lookup, deduplication and retirement and give up the atomic switch. Longer attempts mostly change the deadline and watchdog and allow longer use of opened copies.

**Old-text check.** Each Old stands once at its named place after Amendments 16–23, 25 and 26. D-223’s activation checks still apply.

## Inputs · SHA-256

Files are in `workplans/active/`. Earlier inputs retain draft 2’s hashes.

```
6b4982e00063e6000e19155dec544530049ea42bde4e76a090c15cafe5d49893  UPMS_D4_0_85_Amendment_27_Draft_2_2026-12-26.md
9e2e9e431422e81a81a501c4a9c09db4a00de22404b7278985b6c0f844084bcf  UPMS_D4_0_85_Amendment_27_Claude_Review_2_2026-12-26.md
```

## For the owner

**A: Yes.** A big rebuild can take minutes. Opened text keeps its minute. The price is sealed staging and checking each part before the switch. **No** keeps today’s rule. A rebuild or rotation that needs expired staging still cannot switch.

**B: Defer.** A long file in one language must be indexed within a minute. In single measurements on a busy test computer, 10 MiB of English, the file limit, took 25 seconds. With detection off, building the same size alone took 70 seconds. Other languages tested suggest trouble above about 6 MiB, sooner on slower machines. Two 10 MiB files indexed before the minute rule failed every recorded retry under it. They stay saved and readable, with unfinished word indexes. Search has two seconds and usually reports them unchecked. Searches including unchecked files cannot say “nothing found”. Revisit B if faster code leaves the gap. Hashing each distinct word once saved about a third of CPU time for “unknown” text in one trial.
