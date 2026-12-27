# Amendment 18 draft 4 · Sol review 3 · 26 December 2026

**PASS.** SSDP 7.2.1. Draft SHA-256 `dd6c5fcc4d9fe3b6bd21371075ba99372fe4c52ce9b94236cf73beed3d0e1519`. D-223 Q1 remains for owner ratification.

**F-A18-12 withdrawn.** D4 §5.2 and F137’s `canonical.span` schema constrain shape and coverage. `lifecycle.py:_copy_spans` maps provenance in the redaction transaction. Neither supplies an independent integrity binding for a committed span’s class, origin or language. D-223 Q1 requires the provenance check at opening. Draft 4 checks the original and offset map when forming the authoritative plan, then checks materialized rows against that plan and the saved bytes. A valid-looking change to committed metadata remains a shared limit. The payload and archive digests provide no separate per-row guarantee.

**F-A18-13 to -15 settled.** Earlier snapshots can use equivalent metadata under continuation revalidation. The time and language fixture distinguishes first commit from opening. C-16-13 stays open pending the queue witness, and W-93 adds the replica fault branches. Bounded row rebuilding repeats validation. The truncated-plan case remains closed. No wording change is required.

**Basis.** Compared drafts 3 and 4, review 2, D-223 Q1, D4 §§5.2, 8.2, 12.5 and 14.5, and F137 schema and copy paths. All seven source hashes matched. Each of the 17 Old anchors occurs once in its designated source.

**Material findings.** The dispositions above include static tool comparisons. No agents.

**Realization and null envelope.** Read the draft’s reported timing limits. Ran no product tests and reviewed no draft-4 execution results. Replica execution, crash recovery, fit and latency remain unverified.

**Variants.** Compared canonical plan trust with an independent integrity binding and checked row repair against unreadable-plan refusal.

**Tensions.** Carried forward review 2’s D1 F-46 and D2 coverage and accounting search. D-209 and D-186/D-188 dispositions still apply. No new tension or Serious Challenge in the delta. Authority branches, hosted issues and private records were unreachable.
