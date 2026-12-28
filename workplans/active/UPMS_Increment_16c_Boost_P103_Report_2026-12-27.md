# UPMS increment 16c · P103 · Checkpoint references and decisions

SSDP 7.2.1. D-249 binds Amendment 7 draft 3 at
`cd4e96fbf4b1a41317bd9f95f0329fc31e7c466e9711eeda54fdd5ea4f3c8b21`.
This candidate implements points 1–3. Source gained 280 lines and lost 102 across 20 files against the supplied P103 base.

## Changes

- **W-115.** Checkpoints keep their authored JSON. New canonical spans cover every byte and split at each reference
  member, including an empty list. Only retained spans go to retrieval and its language statistics. This lets purge
  and restore keep the canonical links and bytes they need. Redaction already refuses structured checkpoints. The
  opening path checks canonical coverage, and waiting counts use the retained fields. Legacy staged
  replacements retain their old geometry on replay and stay out of retrieval.
- **W-115.** E1, E2, both embedding layouts and retrieval plans have new versions. The worker chunks only retained
  runs and Amendment 6 border signs stop at omissions. The existing split between current indexes and the delta
  rejects old postings and vectors. Pre-change checkpoint payloads can still be opened through the projection.
- **W-115.** Search and context hits cite the revision with an orientation excerpt. Evidence cites the whole
  checkpoint. Expand ignores span selectors and pages projected bytes. Search adds the fixed sentence beside each
  absence. Language correction uses retrieval-span numbers. Discover's separate checkpoint census and its
  language lower bound are gone. Evidence no longer lists stored checkpoint spans as skipped. Deletion still omits
  checkpoint span rows because canonical rows include private geometry. Fresh and retried save receipts
  suppress the canonical span count.
- **W-116 and W-117.** The decision projection checks the authority separately from its form and binds a displayed
  authority into the release. The fixed fallback covers unavailable and malformed rules. The existing release fence
  stops an unsent page after a right ends. The existing evidence direction already covers every decision, and its
  witness now exercises readable, hidden and empty bases.

## Evidence

84 retrieval, checkpoint and E2 tests passed, including the previously failing P91 search hit. [Retrieval run](../../scratch/logs/checkpoint-retrieval-final.log)

140 lifecycle, overview and replay-oracle tests passed. [Lifecycle and overview run](../../scratch/logs/lifecycle-overview.log)

44 P91 and embedding contract tests passed. [Embedding run](../../scratch/logs/p91-increment10b.log)

All five final P103 witnesses passed, including legacy staging and both embedding layouts. [P103 rerun](../../scratch/logs/p103-final.log)

The 80-test manifest, storage, restore and deletion run passed. [Manifest and deletion run](../../scratch/logs/increment16c8a-final.log)

Three supplemental checks passed. The older T64/X26 terminal fixture failed on both trees at the paste step,
before the checkpoint step ran. [Supplemental run](../../scratch/logs/receipt-and-layout-final.log) · [Unchanged base](../../scratch/logs/paste-baseline.log)

[Updated test and fault oracles by sentence](../../scratch/logs/oracles.txt).

The five faults failed on their intended assertions. The checkpoint faults exposed list bytes to the census or
removed the absence sentence. The decision faults dropped the authority dependency, returned a raw unavailable
identity, or omitted the empty-basis direction. All 4,955 anchors matched. [Faults](../../scratch/logs/mutants-final.log) · [Anchor check](../../scratch/logs/anchors-final.log)

**Material findings and null envelope.** Review found the raw context re-open, the structural chunker's full-payload pass, and the checkpoint
receipt count. The first worker trial hit the existing channel grant. The worker uses span markers within the grant.
The synthetic comparison covered serialized orientation, history and evidence, retrieval geometry, language statistics
and discovery. Other witnesses covered extraction, similarity, preview and status, old tiers and release fencing.
The comparison omitted volatile envelope metadata. No agents were delegated. The repository-wide suite,
production restore, real storage custody, exhaustive timing and independent acceptance are outside this run.

**Variants.** Seven whole P103 witness runs trace the supplied implementation through fixes to span insertion, worker
authority, fixture oracles, receipts and legacy staging. The fixtures include four reference variants, six rule cases,
three basis cases, delta and rebuilt tiers, and two embedding layouts. Five single-fault copies derive from the
final source. The terminal check has one unchanged-base control. The environment and model paths resolved one
parent above the supplied shorthand.
Tests also distinguish an authorized deletion marker from an unreadable deletion.

**Open and recorded tensions.** F-B78-03, F-RP100-04, F-GB80-04 and F-B78-09 are addressed by the candidate. The existing
F-RP100-02 deletion guard stays. W-115 through W-117 await independent acceptance and an affected-tier rebuild
in deployment. Searched local D1 F-46/F-49, D2 1.18, the ratifications, semantic history and the B79, GB80 and RP100
reviews. Codex Sol's B79 review records F-B79-01 against evidence 1.90 T145 under D-248. That Serious Challenge
and F-B79-02 remain with the D4 evidence owner. The other GB80 findings remain outside P103. Hosted issues, private discussions and live
instances were outside the inquiry. No test was skipped for socket permissions.
