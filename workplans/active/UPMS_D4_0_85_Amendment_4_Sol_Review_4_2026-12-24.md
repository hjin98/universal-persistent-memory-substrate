# Amendment 4, Draft 4 · Sol Review 4

**NO-PASS for owner ratification.** Point 1 loses the binding of a worker’s drop acknowledgement and leaves two paths untested. Point 9’s lookup check is repaired, with one existing compiler assertion left out.

SSDP 7.2.1 · Export baseline `940e88f` · Draft 4 SHA-256 `16ff5aab427c12abb90a6c96da058386d5e4ae0970700e80de127768d01a9c8a`

| Finding | Verdict | What the simplified wording preserves or loses |
| --- | --- | --- |
| F-A4-19 | **NO-PASS** | Atomic authorization and registration, the S-7 key-kind correction, late replies, and blocking through retry and restart are all present. The explicit acknowledgement binding and named-input exercise were lost. The authorization race has no distinct witness. See F-A4-23 and F-A4-24. |
| F-A4-20 | **PASS** | Requires the exact-route hit on the expected revision, canonical `key_ref`, protected field equality, and exclusion of a same-label decoy. F-A4-25 covers the separate X31(i) compiler assertion. |
| F-A4-21 | **PASS** | Holds the eligible population and resource outcome fixed. Separately checks the readable dependent’s aggregate, missing absence, resolver boundary, and permission failures in DENY-1. |
| F-A4-22 | **PASS** | Restores the surviving-result or recorded-receipt oracle and retains RL-1(l), the coordination cut split, and the accounting check. |

## Required replacements

**F-A4-23 · NO-PASS · Point 1 · SERIOUS CHALLENGE, D4.** Draft 3 tied the acknowledgement to the bound worker and barrier epoch. Without an explicit binding, a delayed acknowledgement for one barrier can be taken as clearance for the same worker’s leases at a later barrier. Replace the first sentence of the drop-acknowledgement paragraph with:

> `upmsd` accepts a drop acknowledgement only from the bound worker process and only for the identified barrier epoch and its affected leases. The worker acknowledges after discarding those leases and their dependent plaintext and preventing installation or use of all late replies for those leases.

**F-A4-24 · NO-PASS · Point 1 · Evidence.** Holding an already registered reply can pass while authorization and registration still straddle the barrier. The inherited one-unit S-7 stimulus also leaves unnamed derived inputs untested. After the existing S-7 and ENC-1(i) addition, add:

> In S-7, request an unnamed data input and an unnamed input for each derived key kind. Require each request to be refused. In ENC-1(i), race lease authorization and registration against the barrier commit. Require either a pre-commit registered lease included in revocation or a refused older-epoch authorization. Present a drop acknowledgement for the wrong process or an earlier barrier and require the affected fence to stay in force. Retain the independent late-reply and sender cases.

**F-A4-25 · NO-PASS · Point 9 · Evidence.** “The other E2 fixtures stay” preserves lookup fixtures. X31(i) also supplies the residual `compiler_version` assertion credited by C-10.2-1. Replace that retention sentence with:

> Retain every other ENC-1(h) fixture. In X31(i), add the coordination witness to the existing assertions that the plan records `compiler_version` and resolves the path and issue as exact identifiers.

Optional wording for F-A4-21 is “require equality under the same resource outcome” in place of “compare.” The existing T148/T167 oracle already requires equality and covers estimates.

## Examination and limits

Read Drafts 3 and 4, Review 3 and the verified diff, and checked the affected D4 0.85 and evidence 1.89 clauses against D-209–D-212. Read relevant portions of D1 1.22 and its accepted waiting-span reading, D2 1.18, core 6.34, annex 6.32, profile §3.7, and the resolver and schema excerpts. Compared two Claude text revisions in one lineage. The verdict applies to Draft 4. There were zero executed variants and zero held-out data.

Searched owner decisions and predecessor reviews for D1 F-43/F-46, D2 §§3.4, 5 and 7.2, and B20/I-208. Found the same-stop and readable-keyless coverage issues F-I11AR2-01/02 and their recorded 11a repairs, the F-11B-R2-09 evidence gap, F621-01’s T148/T167 resource qualification, and D-209’s disposition of SC-16C8C-01. D-208 ends the comparative-method suspension and retains F-D207-R3-01 as editorial. No new conflict with accepted D1 or D2 was found. Live issues, private correspondence and the full predecessor archive were outside reach.

The verdict table and F-A4-23–25 contain all material findings from this review, including the read-only tool checks. No agents were used. I produced, ran and reviewed no realized results. The null envelope covers tests, mutants, runtime and timing, worker eviction and restart, installed behavior, and full-size qualification. The local review skill was outside the authorized read scope. The report is the only file written.
