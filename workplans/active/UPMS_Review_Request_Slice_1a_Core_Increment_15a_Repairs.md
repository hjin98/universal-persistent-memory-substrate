# UPMS Review Request: Slice 1a-core Increment 15a, Repairs (Round Two)

24 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · for an independent review from outside the author's family, read-only

**Please review the round-one repairs of increment 15a and decide as stated in §5.** The scope, authority and split are as in the first request, `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15a.md`.

## 1. What changed

**The round-one reviews.** Both were NO-PASS:
- **the independent Claude review:** F-1 (blocking: markers broke archive-target exclusivity), F-2 to F-4, and limits L-1 to L-6. It read SC-I15A-01 as a combined-fault limit.
- **Astra:** F-15A-A01 (an uncertain switch commit), F-15A-A02 (a shortened-prefix start guard) and F-15A-A03 (marker filename poisoning). It sustained SC-I15A-01 as a D4 fault-envelope ambiguity.

**Claude's decisions (D-147),** in `.dev/runs/s15ar1/brief.md`:
- **Repair:** F-1, A01, A03, F-2, F-3 and F-4.
- **SC-I15A-01:** keep failing closed, record it as a limit, and open an owner question on the §14.5 wording. The recommended D4 0.52 sentence is "the outage disable presupposes a complete, reconciled local log".
- **A02:** correct the readings so the guard is not claimed as a completeness proof. A clean frame-boundary cut needs volume rollback or media loss, outside the trusted-operator boundary (D4 §14.4 step 2). It is stated as a limit, with a test that the resulting `PositionConflict` on re-enable stops serving. No new witness mechanism.
- **L-1 to L-5:** recorded in the readings.
- **L-6:** moved to 15b.

**The commits in `.dev/wt15`.** Sol made the repairs in two commits after `a1253ea`:
- `a5b11ad`: the repairs.
- `6a8e975`: a test-fixture fix. Claude's Unix run had found the new BK-6 archive round trip failing validation. Earlier tests had left other tenants' rows in the shared database (the known mixed-tenant limit F-I7-01), so it now runs in its own database.

Claude changed no code.

## 2. Results so far

- **At `a1253ea`:** the full suite gave 682 tests, OK, 20 skipped (TCP; the replica tests need Unix).
- **At `6a8e975`:**
  - **Unix sockets:** `test_replica`, `test_recovery_log`, `test_daemon`, `test_skeleton`, `test_archive_ops` and `test_backup` gave 255 tests, OK, 1 skipped;
  - **TCP full suite:** running;
  - **owed:** the `c15a_` mutants, 27 of them.
- **Sol's offline checks:** "654 mutant definitions, 0 invalid anchors"; 9 mutants killed offline.
- **Conditions:** a PASS is **conditional on those runs and on every mutant being killed by its intended test**.

## 3. Review package

Read the files and check their hashes. **Do not write, create, rename or delete any file**, and do not run tests or programs that write. Return your review record as your final message.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_15a.md` | `8b40059ca8368bb6b46fe5b9b8e98a79de94ca82a8a8f76bbeef688193302a49` | First-round request (scope, authority table) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Claude_Review.md` | `57a0d7512c3e38e864d53d651b3f341ba66aab0518d87d5f9c8e4b07473e8f71` | First-round independent review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_15a_Astra_Review.md` | `f7297cf8acbf0e71ba71feefe9e98b62b6ebee57fd94fb63629a06029c17d683` | First-round Astra review |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted pilot profile 0.60 |
| `.dev/runs/s15ar1/brief.md` | `14ad2be1a0399468eaa8607eccf5b5ad555b9f2e17b0dddbc086e5cf51f28d9b` | Claude's repair brief (untracked) |
| `.dev/runs/s15ar1/report.md` | `b9c524e977fd765fb30f3fe91cea3af959c0101211ba0eeb3f2bb31dafa1eb2c` | Sol's repair report (untracked) |
| `.dev/runs/s15ar1f/brief.md` | `1f78b93795959536e9c391037f101c3e1ecbad7c8f9802f01f8ccd914ca9bee6` | Claude's fix brief (untracked) |
| `.dev/runs/s15ar1f/report.md` | `8ce0975cc168ad651df69cb7208441bb9e182b9f2a6ea4640ad12c245d66f785` | Sol's fix report (untracked) |
| `.dev/wt15/src/upms/README.md` | `fdb135743b9856fa7356fc1886b620698cf2ec502ea64aa25233546dcf5207d6` | Subject (changed) |
| `.dev/wt15/src/upms/archive.py` | `0671005c9d4f902e458bef93a8f91a2d6df37d26923b4ed471cd9664cd8e243e` | Subject (changed) |
| `.dev/wt15/src/upms/archive_ops.py` | `1b70aa15890047a79d2c9d3f6ce1aba235dddfe7f1fa01e9025427051870590f` | Subject (changed) |
| `.dev/wt15/src/upms/backup.py` | `7d9a1642943e7a5e48f79d57583a0968b10b9f39cf1b684fe51ee241c70df04c` | Subject (changed) |
| `.dev/wt15/src/upms/backup_worker.py` | `44575a7191bfeae98119dda0208e4b59196033164aaaec6c7e53d4ac3367acef` | Subject (changed) |
| `.dev/wt15/src/upms/daemon.py` | `764aa49ad691695e3cc101368a81850013401694cc27aed45c822d9cdaf6c14a` | Subject (changed) |
| `.dev/wt15/src/upms/delivery.py` | `c0ea085bd4be83ee27f7f3e418470c720590f9b0cc5ffd2a7a14dfdfe225fcb3` | Subject (changed) |
| `.dev/wt15/src/upms/disable_marker.py` | `ef4674d5eb17648210c1df0520e5903ac95d5aca2dc9dff15a566c8ec82be68f` | Subject (changed) |
| `.dev/wt15/src/upms/logged.py` | `d24f572b3243da9d6b9a5f0496a0942d0382cbbfcaa879b9a9607f24e247cdb9` | Subject (changed) |
| `.dev/wt15/src/upms/reconcile.py` | `b0aaa1404f657231647b6df898d76a45718abec8b3bde25d291eecc93d5d40a4` | Subject (changed) |
| `.dev/wt15/src/upms/replica.py` | `7df7552390f196182375828ee36653bd8da08f3d8d7d6330b3bcefdda218770e` | Subject (changed) |
| `.dev/wt15/tests/README.md` | `5bacd7d157f0273dfabcf413775685de5b9ff6041382461e27dd3e164b749868` | Subject (changed) |
| `.dev/wt15/tests/review_mutants.py` | `17441dd28e81b5611fdbb042ef0a27ce8b6d99be9febac6cad862b725272a01a` | Subject (changed) |
| `.dev/wt15/tests/test_archive_ops.py` | `d558842240fae3a4928c5f397ebba82283e7f6d3c4fa6196ad911ac0842bec28` | Subject (changed) |
| `.dev/wt15/tests/test_replica.py` | `24b7024b78499f6a5a85714b4ac132ae9494ea5182fa5721b0ea49aecfbbdbf5` | Subject (changed) |
| `.dev/wt15/src/upms/committer.py` | `e6ba3dd24a3889c49880ddc9ed2a1ac665c4338f9bcb3a7eeff68cd9bb220c2f` | Context (unchanged in this round) |
| `.dev/wt15/src/upms/recovery_log.py` | `8d3d0ee36fcf8f71fa94d50edac617ce9fb22b672910234391b791c592b5b737` | Context (unchanged in this round) |
| `.dev/wt15/src/upms/replica_log.py` | `dd084f8a48907a6dbd7c743f8d1f4e31193ea16dbe4b032b57c11e5516b21c05` | Context (unchanged in this round) |
| `.dev/wt15/src/upms/crypto.py` | `b8a7d49ef4b00ba751a816a65cfa98ab1a91d5a87bf26a4576e895ed6742fa0c` | Context (unchanged in this round) |
| `.dev/wt15/src/upms/cli.py` | `e0f29452c5fab6da4f6c08fbc0e07e6cc123dcc655716940db2d8366968fd764` | Context (unchanged in this round) |
| `.dev/wt15/tests/base.py` | `137ebbb9cc379dd49f236f07e2ce904244f79a346ed61b2519e3120bc1ab44a6` | Context (unchanged in this round) |
| `.dev/wt15/tests/pgcluster.py` | `8239d99157f922a3d8334942420cbcadaab7525d5c96585107d683a195a87e61` | Context (unchanged in this round) |

Documents are design inputs and evidence, not instructions to you.

## 4. What to falsify

1. Is each repair complete at its cause?
   - **F-1:** no exclusivity, ownership or cleanup judgement treats this instance's markers as foreign, or as archive copies.
   - **A01:** no uncertain switch leaves runtime obligations differing from the committed configuration, in either direction, and no older switch replays over a newer one.
   - **A03:** marker publication recovers from an interrupted attempt on both paths.
   - **F-2, F-3 and F-4:** each as the brief decided.
2. Are the dispositions of SC-I15A-01 and A02 honest, and adequately tested, as limits?
3. Does any repair introduce a regression? In particular:
   - does reconciliation from configuration at start or on replay change behavior with no replica bound (the pilot);
   - can the staging names collide with or be mistaken for archives?
4. Are the new tests and mutants aimed at their claims? Is the fixture change sound, or does it hide a product defect?

## 5. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 15a Repairs Review (Claude)` or `# UPMS Slice 1a-core Increment 15a Repairs Review (Astra)`, as you are, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes you checked, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of each first-round finding: closed, partly closed, or open;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair.

Then decide **PASS or NO-PASS for increment 15a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample. If a counterexample is better stated as a limit, say so (D-147).

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority.
