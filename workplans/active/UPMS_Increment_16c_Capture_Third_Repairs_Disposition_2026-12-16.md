# UPMS 16c staged capture third repairs: disposition of the Claude review

16 December 2026 · Claude (Anthropic, AI, Opus 5.5), integrating under D-147 · SSDP 7.2.1.

The tool-free Claude Opus 5.5 review of Codex's third repair (`e577aef`, reviewed as the uncommitted delta over `b5406ea`; packet `.dev/runs/claude-16cm33/bundle.md`, SHA-256 `6f137a3a96f0bfee25009dac4e99c85ffa9c21ae84e3a124d8296d42a4786ad8`, checked before the run) gave **PASS for the narrowed staged claim**: N1 resolved as narrowed to the TCP listener, N2 to N5 resolved, no High. Review verbatim: `UPMS_Increment_16c_Capture_Third_Repairs_Claude_Opus_5_5_Review_2026-12-16.md`, SHA-256 `3910fa96f0170e9691d2dc6dfdd5740c9010a11f14bac887226eaaf5451a2428`. Claude's re-run of the image suite at the committed tree: 42 OK in 161.7 s. At integration the evidence record's command lines had the machine path replaced by `R` (pre-redaction SHA-256 `655d6419…c8a4`, committed `c04d482c…fd3b`); the packet carries the pre-redaction text.

The proposed operator procedure (`UPMS_Increment_16c_Staged_Capture_D4_Operator_Procedure_Proposal_2026-12-16.md`) is **not yet sufficient as D4 text**. The staged-only verdict authorizes no attempt, gate, allocation, migration or exchange.

## Carried into the next implementation round (routine under D-147)

| Finding | Decision |
|---|---|
| **T1** a copied `data_directory` assignment can start the anchor or stage on the fenced source | Procedure: always pass `-c data_directory=` on the anchor's and stage's own command line, and resolve it before start. Code: recheck the source's stopped identity (lock file absent, `postmaster.opts` and `pg_control` digests) in `verify_prepared` and before `migration_started`, refusing on change; a witness with the stage pointed at the source. |
| **T2** maintenance-excluded settings unconstrained on anchor and stage | Code: require the maintenance values on the stage before import and on the anchor before launch, with an `archive_mode=on` negative. Procedure: name them plus `ssl_passphrase_command` and `dynamic_library_path`. |
| **T3** listener check stage-only | Add the anchor check in `capture_prepared` and `verify_prepared`, each with a negative. |
| **T4** socket and authentication specifics | Procedure: forbid abstract sockets, require a 0700 socket directory owned by the cluster user, a replacement `hba_file` with only `local all <bootstrap superuser> peer`, state the locality obligation unconditionally, name the further parameters. Optional code check on `pg_settings.source`. |
| **T5** hygiene | Docstrings say "must use"; record that the image suite needs Unix sockets; spy-pin the N3 parser branch; digest the mutant runner; README rows (added here). |
