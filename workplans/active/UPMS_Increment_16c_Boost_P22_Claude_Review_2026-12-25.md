# Increment 16c · P22 · Claude review

SSDP 7.2.1 · D4 0.85 and evidence 1.89 with Amendments 1–6 and 8 · reviewer Claude, author Codex (Sol) · tree: merged copy, 27 pieces · D4 implementation review only.

**PASS, with limits to state.** The three findings of P18 are repaired at the places they name. I found no broken ratified sentence and no new risk to the owner's data or privacy. The walk past 64 sources works, but on this host the real 200 ms scan never reached it (F-RP22-01).

## Findings by weight

**F-RP22-01 · limit to state · With the real scan clock, a line with more than 64 sources is never served here, so its source walk is never offered.** The tests of the walk freeze the scan clock. I ran the same hub (one key, every record in conflict, level L1, index) with the real clock, five or six calls each:

| Open records on the key | Real 200 ms scan | Scan limit raised to 30 s |
|---|---|---|
| 20 | whole | whole, about 160 ms a call |
| 40 | whole, one of five calls with the received code partial | whole, about 240 ms |
| 66 | every call partial, no line shown | whole, about 340 ms |
| 100 | every call partial, no line shown | whole, about 460 ms |

The received `overview.py` and `coordination.py` give the same times (20, 40 and 66 records), so P22 did not cause this. §11.3 allows the partial answer. For a user it is a dead end of the overview: no line, no token, and a retry ends the same way. `expand` on one record still answered at 66 records with the full count. The host was loaded (16–23 on 32 threads), so the numbers are not a qualification. *Repair:* say in I-118 that a deadline cut offers no source walk, that this happened from about 40 to 66 open records in a development measurement, and that `expand` is the way out. The speed itself is the open measurement that I-118 already names.

**F-RP22-02 · limit to state, two-line repair · A scan cut inside the walk is reported as a changed hub.** `overview.get` answers `position_unsatisfied`, reason `hub_projection_changed`, when only the 200 ms ran out. I forced the cut: that error came with no next call, and the same token then served the next eight sources. So the token is not dead, but the error tells the agent to start over. *Repair:* give the cut its own reason (for example `scan_budget`) and say that the same token can be used again. A real change, such as any unrelated new record in the hub, does end the walk (tested). That is the rule for ordinary pages too, and belongs in the same README sentence.

**F-RP22-03 · limit to state, or a one-line repair · The new token costs room on every line with more than eight sources, not only past 64.** One token is about 55 to 100 tokens. With 20 records on a key, the L1 index page I sampled held one line where the received code held two; with 66 it held five instead of seven. The leading checkpoint of a context is served whole or not at all: with twelve sources, the largest one that fits an L0 page fell from 299 to 269 words in a synthetic text. A checkpoint between the two now gets `budget_limited` and the index call. *Repair:* give the token only to lines with `more_sources`, which returns both sizes to what they were. Lines with 9 to 64 sources would then count the rest without a walk, as before P22. If the walk is wanted for them, leave it off the checkpoint when the checkpoint would not fit.

**F-RP22-04 · limit to state, older than P22 · A context or search hit counts rivals that its release does not name.** `search._coordination_details` keeps the up to eight displayed peers as `conflict_sources` and passes on `conflicts_omitted` for the others. From the ninth rival on, the count depends on records that are not in the release. This is F-B12-01's pattern on another way. §11.2 speaks of hub lines, and the hit shows no identity, class or text of those records, so I do not call it a broken sentence. The key offer (`coordination.py`, about line 465) does the same. Read from the code, not run. *Repair:* return the dependencies from `same_key_relations` and add them to the release, or state it in the README. The report does not mention it.

**F-RP22-05 · limit to state · The cancellation rule needs a server that writes English messages.** With another language, no lease end is renewed, and an overview or search that runs out of time fails instead of answering partially. UPMS creates its databases with `--locale=C` (first start and restore), and the test server reports `lc_messages = C`, so an ordinary installation is safe. I-97 says "unknown diagnostics propagate" but not that the language matters. *Repair:* one sentence in I-97, or a check of `lc_messages` at start.

**F-RP22-06 · wishes.**
- `walk` puts the search cursor `c` into the token. Nothing in a source walk uses it: retrieval is skipped. Without it the token is about a third shorter in a context.
- `restore_coverage.required(retry_query_cancel=True)` no longer leads to a retry, because the scan now turns its own timeout into `ScanExpired` first. The flag only lets a foreign cancel through. Rename or remove it.
- The use of `source_continuation_token` is explained only in the README. The first source page is reached without a next call that names it.

## The four points of the request

1. **Lines with more than 64 sources.** Classes, tags, release items and the fingerprint come from every distinct source. Only citations are bounded. Every step of the walk releases the whole line. All sources pass the reader's own check (`usable`, or `inspect` for decision support) before they enter the line, so counts, order, token and errors are computed from readable records only. The token is sealed, and a lost right changes the fingerprint and ends the walk. **Oversized citation:** not a dead end by itself. The largest citation (eight spans, five classes) fits: eight per L0 page, one per page with ten restore notices. With twenty notices the walk fails, but the overview's own page already fails with ten. **Scan cut:** F-RP22-01 and -02.
2. **Cancellation.** The rule holds. The server's timer starts after the remaining time was read, so it cannot fire with a whole millisecond left, and load only makes it later. 300 native timeouts under load all became `LeaseEnded`. 1,500 more leases of 2 to 3.5 ms ended among short statements: 107 `LeaseEnded`, 1,393 without a timeout, no raw cancel. Deciding before the cleanup is safer than before. A renewal that worked before is lost only in another server language, or when the caller's own limit was equal or shorter, which is intended. In theory the savepoint cleanup itself could be cancelled in the last millisecond. I did not see it.
3. **Key leases.** I searched the product code for every keyed hash, seal and open. In the loops of `index`, `similarity`, `e2`, `lexical`, `worker`, `purge`, `index_jobs`, `hub_storage` and key lookup in `coordination`, each use asks the lease first. In the merged `worker.py` all three tiers do so, and the worker's own lease also checks for revocation. In `purge.py` the referent hash and the three seals do. No further loop with an unchecked key found. Not followed: keys unwrapped for a single payload, and archive, backup and upgrade code.
4. **Simplifications.** Same answers by reading old against new: order of rows, the partial status of an unusable tier, part counts, zero counts and the forms tried when a row is shortened. One difference on replay is an improvement: a scope that is not read again keeps the first page's reason. The saving is small (four and three lines). Counting with integers is clearer. The joint `shorten` branches three times on `hit` and is no simpler than the two it replaces, but it is correct.

## The brief's questions

1. Repaired at the cause for hub lines, renewal and key reuse. Open: F-RP22-04, not named by the report. The report names the scan cut, but not that it is the normal case past 64 sources here.
2. Nothing that held before is weakened, apart from the page room in F-RP22-03. The changed tests demand more (the full union and the full release), not less.
3. Five mutants were rejected, each by the test named for it: `p22_source_right`, `p22_conflict_prefix`, `p22_scan_cancel`, `p22_earlier_timer`, `p22_word_key`. The tests use fixed clocks, so load should not fail them. For the same reason they cannot show F-RP22-01.
4. See F-RP22-06 and point 4.

No SERIOUS CHALLENGE.

## Evidence, variants, limits

**Runs.** `tests.test_overview` and `tests.test_index`: 96 run, one skipped, no failure. `test_ENC_1_only_the_end…` (16c8b): passed. `HubReachesItsEnd` and `ContextStatus` (16c8d): 4 passed. The `P22` tests of deletion and long text: 3 passed (the changed 10b test was read, not run). Probes on synthetic records in the tree's `scratch/` (`rp22_probe*.py`, `size.py`, `bench.py`, `b2/`). Realized results produced, run and reviewed: only these. A few probe starts failed through my own errors (wrong class name, missing argument, an endless loop that I stopped) and were corrected; no result comes from them.

**Variants.** Two product variants compared for time and page size (P22, and P22 with the received `overview.py` and `coordination.py`), plus five one-edit mutants. Mutants were chosen to cover release, union, cancellation and key use. Nothing was selected by result.

**Accepted D1 and D2.** No judgment here rests on them. I did not search them for tensions.

**Not checked.** The daemon and delivery path after a foreign cancel. 11b, 16c6a, the full deletion and worker modules, and the full suite. The walk through `get_context` on a real database. Real tokenizer sizes for the checkpoint (stand-in counter used). Another server language. A quiet host.

## SHA-256

- `P22.diff` — `936e9df64ea7b2d04491601911b818a3266be7692276f6e12065323b775d1da9`
- `workplans/active/UPMS_Increment_16c_Boost_P22_Report_2026-12-25.md` — `29286723f2ca0fb1d979f7604355f70c82c391c9b4b5556938acec0ba38e5143`
- `src/upms/coordination.py` — `2ff2a77610808a4e4ec0b82975a95f64241acc907dc2ab175e430836913098ec`
- `src/upms/discover.py` — `6a07ab88a26d3d3e4b1b2f6788e1d7dbc1575a037a5960838e56b3b51c5fe506`
- `src/upms/index.py` — `65327202a1be9224db162869db93755186ae5562874e98b1a02b461301b81e36`
- `src/upms/lexical.py` — `88a6f5704dcc0cac728d8bc018e92ca4426b52cc4b22c9c04a1c081e2b7a6d03`
- `src/upms/overview.py` — `ffd46feda3e3bc69ac8288fe38fb06300a5d3bcaf2afb4f79633d2a308b73a21`
- `src/upms/purge.py` — `3ab53335a135d8dd5e624cdefe2057cfe5d63f30ff6283d4df125100474ce2c8`
- `src/upms/README.md` — `c80b6253fad7da4f7d3df10cf687df0a9f2ee3f3f74d8fc505cba0ac794e6a29`
- `src/upms/reads.py` — `147c24c7e9c4551e1da555230968401df9eea40e2037613e7cf0e5b98254e01f`
- `src/upms/search.py` — `2d05f45b8d35a149d8f354f6e81f18e76c820247ed5a04406af3e385f3f898c6`
- `src/upms/similarity.py` — `3a379f2a4406091330d7bde912f23265be1c90d85981215de981a93848bc3f42`
- `src/upms/worker.py` — `cf6f9ca43abc50c566b80f1ccbc05b683db7568fc78ffa4695370287852e82a3`
- `tests/review_mutants.py` — `8ef48019569ed5934df764c90ca7aa23ecc7b07fcb0860d02b018992385f3fa8`
- `tests/test_deletion.py` — `fd911d5a7ed2e69b55967e345a2f0fffa457b3bdbdbbe41ca3ea886a7fb7ec4a`
- `tests/test_increment10b.py` — `bf683e6d27486613e93d7b09a06e05aaba8872f64075e5f31821520c8ff17106`
- `tests/test_increment11b_db.py` — `359ec7030865d9fc5e18956d092b3daf01b069c163b7d154e4f7fae407506242`
- `tests/test_increment16c6a_db.py` — `76d010e13e196e76721c73d4fe61b877b20bf5f2d24af19707c5fa8a0021f466`
- `tests/test_increment16c8b_db.py` — `2e71c61eca2b0ffa71d192c581cdee0fbfc502c60302492207d2889991bc3a91`
- `tests/test_increment16c8d_db.py` — `532ae711e3badea8fb9f7c9206deef322a6b8cfcf5de5980d459536f449af8d5`
- `tests/test_index.py` — `a8d8a094cd34aae24cbf4a15ea0fbe87dc3ab33038f2f9e3018437bc397fad1e`
- `tests/test_long_text_index_db.py` — `1381f7e2a4c782a7fad11b5273ff3cc68c81317ce643a4d78526bb7c0dab5cfe`
- `tests/test_overview.py` — `e644d0af3485d217073c2195f772a84386398c8aea0413acab4668ac93e15141`
