# UPMS 16c staged capture repairs: disposition of the Claude review

16 December 2026 · Claude (Anthropic, AI, Opus 5.5), integrating under D-147 · SSDP 7.2.1.

The tool-free Claude Opus 5.5 review of Codex's repair (`bb6c9f9`, reviewed as the uncommitted delta over `1da942f`, packet `.dev/runs/claude-16cm31/bundle.md`, SHA-256 `33212ebfdfbc2ff85d1897f523590220b5c570ecfbdfc61773187eb0a9b1a563`, checked before the run) gave **PASS for a narrowed staged claim** and **NO-PASS for the C5 file-settings statement as worded**. No High. Review verbatim: `UPMS_Increment_16c_Capture_Review_Repairs_Claude_Opus_5_5_Review_2026-12-16.md`, SHA-256 `cd27f478c3a8d5d7448e9aba1b62f4008ada6edb66c7d530423ebd1ed9085c63`. Run as for the previous round (one turn, no tools, neutral directory; `modelUsage` shows `claude-opus-5-5` and the CLI's auxiliary `claude-haiku-5-5`).

## Decisions (routine under D-147)

| Finding | Decision |
|---|---|
| **S1** `applied` drops overridden postmaster parameters | **Repair**: project the last assignment per case-folded name by `seqno`, without the `applied` filter; refuse rows with an error other than restart-pending; add a negative using an overridden postmaster parameter (`listen_addresses`). Correct the code comment. Match the maintenance-setting exclusion case-insensitively. |
| **S2** the narrowed C1 claim omits two anchor-supplied items | **Narrow**: the claim adds the anchor's server configuration files and the pre-launch archive locator as caller obligations. Add a test that a forged anchor locator is still refused (now at the projection). |
| **S3** verify-side target re-proof untested; optional argument | **Repair**: negative with zero scratch bytes; make `archive_target` a required keyword. |
| **S4** stage shares the anchor's cluster in the fixture | **Repair**: refuse a stage whose system identifier equals the anchor's; run the positive path once on a separate cluster. |
| **S5** catalog residuals | Add the default-privileges and event-trigger negatives; record `pg_catalog` objects and extension members as excluded until Gate A. |
| Lows | Counterfactuals for the six new guards; restore the dropped launch-record assertion; bind the affected-log header and the counterfactual tree by digest. |
