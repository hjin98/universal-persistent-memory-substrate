# P79 · Claude review · 2026-12-27

**Whole: NO-PASS.** Two musts, both small, both regressions against the state before P79. Governing SSDP version: none
assigned; method 7.2.1. Subject: `scratch/P79.diff`, SHA-256
`6a608dfb5da859a29e44475774c8fa8cf80459aa58065f98f7c972487a283d23`. Built by GPT-6.2 Sol, reviewed by Claude. This review
accepts nothing for the owner.

| Question | Verdict |
| --- | --- |
| 1. Request binding | **NO-PASS** · F-RP79-01; limits 04, 05 |
| 2. Shared dependency check | **NO-PASS** · F-RP79-02; limit 06 |
| 3. Walk back | PASS · limit 03 |
| 4. A tag that stands | PASS · limit 07 |
| 5. `_settled` / `settle_log` | PASS |
| 6. Tests | PASS · limit 08 |
| 7. Code that can go | PASS · 09 |

## Musts

**F-RP79-01 · After a restore, the retry of a rebuild is refused for good.** `index_jobs.py`, `queue`, the refusal at
`binding is None`. The binding is in `canonical`, the job row in `serving`. An archive carries only `canonical`, and
`physical_restore._invalidate_serving` truncates every serving table. After either restore the same request answers
`processing_deferred{index_not_due}` every time, and `status` answers `not_found_or_unauthorized`. Before P79 the same retry
queued the job again. The answer is untrue: §18 says of this code that nothing was started, but the request was accepted
and its result is stored. It breaks §6.2 (Amendment 13): a retry "delivers the recorded result if available and authorized".
The owner can only guess that a new request ID is needed; the command line does not say so.
*Witness:* queue, truncate `serving.e1_rebuild` as the restore does, repeat twice. P79 refuses both; the parent answers
`pending`. A whole restore was not run.
*Smallest repair:* drop the refusal in `queue` and store the receipt only `if binding is not None`. The job is then queued
again under its own identity and the answer is the recorded one. Checked in a copy (`scratch/rp79-repair.diff`).

**F-RP79-02 · A readable rendering leaves E2 and A when a rendering it links to is deleted.** `index_jobs.barred_units` takes
`kind = 'rendering'` from `canonical.record`. A purge deletes the row in `canonical.rendering` and keeps the record, so
`dependencies_allow` finds no row and answers "barred". A reader still gets the text: `authz.deleted_link` allows it, and the
view `serving.rendering_retired` leaves such a link out on purpose. §12.6: authored descendants are not deleted.
From the purge on, each new E2 or A part (rebuild, merge, rotation) omits the rendering, and notes that name it lose the name
in E2. The manifest gives the untrue reason `tags_unsatisfiable`. No fault is needed, only an ordinary deletion.
*Witness:* rendering R links to rendering B; delete B. R is readable throughout. `barred_units` says no before the
deletion and while B is tombstoned, and yes after the purge, for E2 and A. The next E2 rebuild excludes R. The parent does not.
*Smallest repair:* decide "is a rendering" by the row that is there: `n.revision_id IS NOT NULL` in both queries of
`barred_units`, with a join in the second. Checked in the same copy. With both repairs the witnesses and nine present tests
(`p79`, `rb71`, `p77_a`, `U12_a_tag`) pass.

## Limits

- **F-RP79-03 · Cost of the walk back.** Both edges have an index (`rendering_source`, `rendering_links`). With about 1,000
  references PostgreSQL leaves them for a scan that compares every pair. Under the commit lock, with 100,000 other
  renderings: 3 ms for a text with 100 renderings, 0.6 s with 1,000, 6.0 s with 10,000; 162 s with 103,000. One indexed
  lookup of the links for each reference takes 23 ms for 10,000. Use that form.
- **F-RP79-04 · Older jobs.** A job that the older code queued is recognised on retry. Its identity is still not
  reserved, so another tier, a rotation or a note can take it. The older check stopped the first two. Storing the receipt
  when the job row exists and the binding does not would close it.
- **F-RP79-05 · Recorded and present answer.** The stored `pending` is never read; a retry reports `published` when it is so.
  That is true and useful, but §6.2 says that the recorded result is delivered. The text needs a sentence, or the code the
  recorded answer. F-B76-02 raised this and P79 leaves it open. A final refusal (`processor_ineligible`) is still not stored.
- **F-RP79-06 · Cost of `barred_units`.** None for E1. One statement for a batch without renderings. For 1,000 renderings
  1,003 statements and 0.08 s at one hop, 5,003 and 0.39 s at three; 0.01 s before. `begin` runs it under the commit lock.
  Its own batches hold at most 256 spans. Reading source and links in the first query would save most of it.
- **F-RP79-07 · Upgrade.** Parts staged by older code past an indirect link are no longer withdrawn by repeating the tag.
- **F-RP79-08 · Tests.** `test_p79_tag_reaches_an_indirect_rendering_name` passes when the walk back ignores sources
  (`of_revision`): its first rendering also links to its source. Also undetected by the selected tests: no check of
  a pending log entry in `_bind_request`; a reached budget or hop limit read as "allowed"; an ignored conflict of the job row.
  Four of the 16 mutants change the test file, not the product (`p79_owner_recovery_has_checkpoint_notice`,
  `p79_envelope_has_status_notice`, `p79_survivor_open_is_wrong`, `p79_send_recalls_the_key`): they show that an
  assertion can fail, not that it guards the product.

## Answers without a finding

- **1.** Both directions refuse a conflict; the digest covers scope and tier (both faults were caught). `op_rebuild` is the
  only caller of `queue` in the product. The receipt holds no content, is sealed under the scope's key and lives as others do.
  Rotation has its job row in `canonical` beside the binding, so a restore keeps both. The upgrade check of log rows skips
  receipts without a log position. A rebuild request now needs the key service, to seal its receipt.
- **2.** A reader's decision is unchanged by inspection: same order, budget, hop limit, `inspection` and deleted links. In
  `barred_units` a reached bound reads as barred.
- **3.** The walk back covers three hops, as far as the walk forward allows; what lies beyond is barred by the bound. No
  missed rendering was found.
- **4.** Staging checks tags at `begin` under the commit lock, and the first tag's fence refuses a batch that began before.
  So no part staged by this code between the two tags needs withdrawal.
- **5.** The argument was unused. Both lock sites and the order at reconnection stay.
- **6.** The count of one per function in `custody()` is right; the W-90 holder test passes. Receivers named `self` stay
  outside the count, as before.
- **7 (F-RP79-09).** Can go: the refusal at `binding is None` in `queue` (with 01) and in `rotate`, where no path was found
  that reaches it.

## Basis

- **Material findings:** F-RP79-01 and -02; the limits above. No SERIOUS CHALLENGE. No agents were started.
- **Realized results, null envelope.** Produced and read: synthetic witnesses on a PostgreSQL fixture over TCP, timings on a
  shared machine (one run each), selected present tests. Not examined: a whole archive or physical restore, an upgrade
  of an older store, whole modules, the full suite, the 16 mutants of P79 (only their anchors: 4,463, none invalid), a real
  key service or model, search answers after F-RP79-02, and Sol's logs. The large-capture, long-text, p47 and hidden-change
  tests were read in the diff only. P79's failing long-text test was not run again.
- **Variants.** Eleven product states: P79, its parent (the diff reversed), one repaired copy written after the witnesses,
  and eight single faults of P79 (three caught, five not). One witness file, extended once for sizes of 100, 1,000 and
  10,000 after the first run at 103,000. Nothing was selected by result; all are reported. No scientific variants.
- **Recorded tensions.** No judgment here rests on D1 or D2 alone. Searched by identifier and by "input deleted", "deleted
  link" and "restriction" in D1 1.22, D2 1.18, the active workplans of two trees and the semantic history. Not reached:
  hosted issues and private deliberations. Found: only the records that P79's report names (F-W26-01, F-GB71-02, F-D122-01,
  F-D207-R3-01, SC-D205-R3-01); none bears on these findings, and their entries were not examined one by one.
- **Files:** `scratch/test_rp79.py`, `scratch/mut79.py`, `scratch/rp79-repair.diff`, `scratch/logs/rp79-*.txt`.
