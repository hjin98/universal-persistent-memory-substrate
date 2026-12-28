# UPMS increment 16c · P99 repair of P96

27 December 2026 · SSDP 7.2.1 · Implementation candidate for independent review

The P96/P97/P98 combined tree is the baseline. D-242–D-248, D-208 and the D1 ratification of
9 November bind the work. All twelve designated texts matched their hashes. The `src` delta
is **66 added, 35 removed**. `index.py`, `index_jobs.py`, `borders.py` and `purge.py` match the
baseline byte for byte. [Authority checks](../../scratch/logs/p99-authority.log) ·
[Candidate hashes](../../scratch/logs/p99-candidate.log)

## Repairs and findings

- **F-RP96-01.** The baseline committed the deletion of a tagged note and then refused confirmation,
  retry and status because a surviving rendering linked to it. The owner-only metadata check now follows
  deleted edit links. Pre-restore confirmation replay also needed the owner exception when the scope
  permits writing alone. Restricted entries stay out of the ordinary status list after the purge clears
  rendering fields. The witnesses exercised preview re-delivery, confirmation, stored receipts, status,
  retry, restart, a second tag and three restore cuts. The linked rendering, note reference, checkpoint
  references and coordination basis took their respective paths. Agent and unentitled CLI requests were refused.
- **F-RP96-02.** Logical selection purged an unnamed tagged rendering and omitted a tagged surviving
  dependent. §12.6 now authorizes effect metadata independently of selection. Logical and tag plans choose
  ordinarily readable records. A test-only readable tag exercised the tag selector's effect path.
  Scheduled execution, cancellation and its retry returned the expected identities.
- **F-RP96-03.** Status reuses the set-based authorization walk for units and surviving dependents.
  It still checks the full projection at release commit. One save starts when that check begins.
  The seconds below are single trials on paired synthetic canonical rows on the shared host. Each
  status listed exactly the stated population. [Before](../../scratch/logs/p99-cost-paired-before.log) ·
  [After](../../scratch/logs/p99-cost-paired-after.log)

| Records | Status before → after | Save before → after |
| ---: | ---: | ---: |
| 1,000 | 3.282 → 0.172 | 2.118 → 0.545 |
| 4,000 | 12.938 → 0.437 | 6.829 → 0.602 |
| 15,000 | 48.404 → 1.576 | 24.637 → 1.111 |

- **F-RP96-05, -08, -09.** A superseded revision gets `revision_conflict` before W-111's exact consent
  warning. The baseline accepted the old revision while its successor remained readable. The MCP write
  schemas no longer offer tags W-111 refuses. W-102's key notice is withheld when the key is selected.
- **F-RP96-06, -07.** X27 and D4 §9.5 permit a partial switch after two text-open failures in this
  rebuild, with a freshly readable peer in the same scope and a recheck of the omitted text.
  Six repeated `index_input` failures left the rebuild pending. It completed after the fault was removed.
  The CLI polls for up to 60 seconds. Tenant status shows queued work and its age, and the rebuild
  query shows `pending`. The retry row records the cause. The owner-facing status gives no cause for
  that rebuild. Separate witnesses distinguish an unisolated retry and a peer that stops opening.
  Each guard was necessary in its witness.
  [Baseline probes](../../scratch/logs/p99-before.log)
- **OV2/T55.** A forced later-page timeout on the baseline returned the generic `incomplete` refusal
  required by §11.3. The same continuation succeeded with budget. T55 now gives its erasure check a
  fixture scan budget. That test had coupled its erasure assertion to the shared host's wall clock.
  [Baseline cap, schema and key probes](../../scratch/logs/p99-before-overview-schema-key.log)

## Evidence and limits

**Whole modules.** P96 (27), deletion (99), coordination (24), session capture (55), restore (63),
hidden changes (55) and authorization (8) passed, as did index rebuild (105). [Test logs](../../scratch/logs/)

**Faults and lineage.** One combined baseline and one P99 implementation descendant, with measurement
fixtures on each. An intermediate integration run caught a cursor-call incompatibility, corrected before
the final runs. All 11 P99 single-rule faults failed at their intended assertions. Of 33 older moved
faults, 27 failed at their assertions, four ended in witness errors with passing controls, and two survived. Both P84 faults
survived the original witness on the baseline and failed the new assertions. The 4,912 anchors pass.
[Individual results](../../scratch/logs/p99-fault-results.log) · [Anchors](../../scratch/logs/p99-anchors.log)

**Open.** F-RP96-04's effect field is for the texts. F-RP96-06's missing per-rebuild cause remains with
D4. F-RP96-07's wider campaign found surviving `c11b_r2_language_case` and
`c16c_r4_treat_outage_failures_as_isolated`. F-CG-06 and F-CI-02 remain at their existing owner
boundaries. F-A4d-01 still needs independent review.

**Null envelope.** Synthetic fixture records, disposable databases and controlled faults. No production
owner data, real remotes, custody qualification, reference chunker suite or new independent review.
No agents ran. An early helper search glob included `tests/test_reference_chunker.py` and returned
no text from it. Later searches excluded the reference files. `tests.test_p84` is absent. The intentional P91 failure stayed outside
the requested runs. Unix fixture sockets worked for every required module.

**Recorded tensions.** Searched D1 F-46/F-49/F-53, D2 §8, the named ratifications and drafts, the
semantic history and conformity reports CE, CG and CI. Found D-205 B8's rendering-purge limit,
F-CE-02's narrowly qualified switch, the first-retrieval and overdue-work gap, and the retained
search words addressed by the warning. The full decision register, hosted issue history and private
discussions were outside the search.
