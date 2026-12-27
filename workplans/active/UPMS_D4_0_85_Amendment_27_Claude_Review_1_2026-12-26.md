# D4 0.85 · Amendment 27, draft 1 · Claude review 1

26 December 2026 · SSDP 7.2.1 · Claude (AI, Opus 5.6), cross-family: Codex wrote the draft. Input SHA-256 `6617647a52ac7cf589254d40267f3ee007ec563e91b8a360d5b11a731074a793`. Its 46 listed inputs match.

**A: NO-PASS**. **Leaving out B: PASS.**

**The problem is real.** Core §14.2 (“renew nothing”) and U3 refuse a rebuild whose first part is over a minute old. D4 §9.5 requires one switch for the whole set. A large scope cannot meet both. This amendment repairs that: no separate SERIOUS CHALLENGE.

## Findings

**F-A27-01 · must · One unrelated removal can restart everything.** “Check … affected barrier epochs … If proof fails … withhold the part and rebuild.” The epoch belongs to the scope. Any deletion or permission change advances it. Rotation works this way: after an unrelated deletion, the next batch dropped both staged parts (probe). With regular removals it may never end. “Every contributing input is unchanged” also rebuilds a part for a corrected note, while a published E1 part stays. A language change returns only its span to the delta (§§9.3, 12.1). Replace the “Add under Effects” text with:

> **Staged index parts.** A rebuild or key rotation stages a part by a commit that passes the clock and removal rules for all its inputs, rendering sources and referents, in every scope. The committer records its spans, analysis generations, program, key version and sealed summary and statistics digests. A later commit may publish staged parts without reopening their inputs. In that transaction the job's catalog, program, key and processor permission are current, every body and wrapped key is present, and no part is due for rewriting by a removal or, for A, a correction. Rotation checks both exact tiers. A part that fails is discarded and its surviving spans are built again. Other parts stay, also after a removal that does not touch them. Later text, corrections and language changes follow §§9.3, 9.4 and 12.1. Reconcile an uncertain commit before a retry.

**F-A27-02 · limit · The switch can hold up removals.** “Prove the required population at the switch.” Synthetic, 100,000 spans, 782 staged exact parts, busy host:

- Open removals and bodies present: under 0.02 s.
- Every contributing span survives, one join: 0.3–0.5 s per tier.
- Hash all staged bodies: 0.6–1.2 s.
- Today's coverage query: 4.0–4.3 s per tier.
- Today's switch, two runs: 3.3 and 5.4 s.

Deleting old E1 bodies took 3.1 s of the 3.3 s. Without that and today's query, the checks fit. No population proof is needed: an uncovered span is delta. Add: “This commit holds a removal back for at most 2 s at the bound size. Retired bodies may leave in later commits, before a deletion that concerns them is reported finished.”

**F-A27-03 · limit · A referent can be removed while a batch is open.** “Before admitting staging, check …” names no removal. Probe: a note names a record in another scope, deleted before the E2 commit. The published part still held the deleted record's keyed term at `managed_complete`. I used an append and inserted the declaration by SQL. This is a code defect today, against V-6. Appends need the check too.

**F-A27-04 · limit · U12 is too heavy and misses cases.** Drop byte substitution: authenticated encryption exposes it at reading. Add: “Remove a note outside a staged part, and separately correct one inside an E1 part: the part is published without rebuilding. Remove a referent in another scope before staging. At the bound size, measure how long a removal waits for the switch.” Its deletion case catches F141, which published the removed note's staged part in E1, E2 and A..

**F-A27-05 · limit · “Finished parts” is undefined.** A sealed append whose time has passed could claim it. Core: “parts staged by a commit that was in time”.

**F-A27-06 · limit · The page.** Add: “If you say no, a rebuild or key change that needs over a minute can never finish.” For B: “Such a note is usually several megabytes long. A search has 2 seconds, so its words will nearly always be a gap. Until it is indexed or removed, a word search that includes it cannot say ‘nothing found’.”

**F-A27-07 · wish · Smaller text.** Keep the D4 sentence “A submission must pass the clock rule …”: the publishing commit passes it with its own attempt. Leave out purge: it stages nothing.

## Code

The commit already checks epoch, catalog, requests, key, policy and A's bodies and wraps. Segment rows suffice as binding. New: open removals, exact-tier bodies (F141 published parts without them), referents. About 20 lines (estimate), plus later body deletion.

**B, in between.** Using some of the 15 s reserve, or hashing each term once (6–14 % less CPU), helps little.
