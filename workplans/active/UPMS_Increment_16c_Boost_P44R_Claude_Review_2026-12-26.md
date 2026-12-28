# P44R review · PASS

26 December 2026 · SSDP 7.2.1 · Reviewer: Claude (AI, Opus 5.6). Builder: Codex (GPT-6.2 Sol). Measured against D4 0.85 and evidence 1.89 with Amendments 1 to 10, 12 and 13. Amendment 16 is used only for the list under d.

F-RP44-01, the one finding that stopped P44, is repaired on every page that is built to the end. One "should" and two "low" findings remain. None shows a wrong statement to a reader.

## Findings

**F-RP44R-01 · should · A page that the deadline cuts early still does not name a start that is already known.** `overview.py`, `assemble`.
- *What goes wrong.* The start is known after `latest_rows`. The program then opens the latest checkpoint of every other task before it writes the start's line. If the 200 ms end in between, the first `get_context` page has a position, no row and no start.
- *How I know.* A store with 30 open tasks of another author and a closed start: this step alone took 326 ms at `index` and 370 ms at `excerpt`, so by the real clock the page would be cut there each time. The host was busy (load 25 to 30) and the run at low priority, so the times say nothing about the pilot host. With a set clock, each of three cuts inside the step gave no start; each of ten after it named the start in data and text.
- *Text.* W-63 (e): "Each `get_context` with a start names it". The README says "once the start is established"; here it is. It is not a "must", because such a page shows no row, so nothing is dated wrongly.
- *Shortest repair.* Read the start's task first, write the lead (if open) and the start, then open the other checkpoints one by one. I tried this in a scratch copy: the step took 13 ms, and `TasklessCheckpoint` and `CheckpointPageMarks` pass. The test should let the clock run out while another task's checkpoint is read.

**F-RP44R-02 · low · The short form of the start is long, and can cost the leading checkpoint its page.** `overview.py`, `pack`, `starting_checkpoint`.
- *What goes wrong.* If the lead is not the start, the fixed part of page one takes 125 to 153 tokens for the start: author, time and task stand in data and again in text. The name alone would take 28 to 34. A checkpoint of about 90 words of objective at `excerpt`, under the full limit of 1,500: the base sent it whole (without the start's name), P44R sends no content and offers recovery. The data form also leaves out the start's source classes and tags, which its full row carries; the text has the classes.
- *Why only low.* Amendment 2 keeps the lead whole when it fits after the page's fixed content, and vote 8e makes the name part of the content, so recovery is allowed. A lead that is not the start needs a second author. This slice has one human, whose sessions share one principal; the tests make the second author by a direct change in the store.
- *Shortest repair.* Name only `revision_id` (and `availability`) in data and "changes since checkpoint …" in text. The full row follows on the next page.

**F-RP44R-03 · low · A first `expand` is still refused after 0.2 s of a barrier, and the README says otherwise.** The report names this as kept. But I-118 now says "An initial read still waits within the release barrier's own bound". With a barrier of 0.5 s and of 1.2 s, `expand` of a coordination record ended after 0.21 s with a bare `release_unavailable`; the overview and the context waited. Repair: say "an initial overview or context read" in I-118, or let the first `expand` wait too.

## Answers

**a. The start on the first page.**

| Case | First page |
| --- | --- |
| Closed start | First row, at both layers, at each size that carries content |
| Payload unavailable | First row, as a locator with `availability` |
| Almost full page (13 limits from 100 to 1,500) | Named in data and text on each page with content; otherwise recovery without content |
| The start is itself the lead | The lead's own row names its revision in both forms. The words "changes since" come with row two, always before the first change |
| Another checkpoint leads | Short form while row two is pending, otherwise the full row |
| Named task | The leading checkpoint is the start, also when closed; unchanged |
| Cut by the deadline | Named once its line is written; otherwise F-RP44R-01 |

The short form reveals nothing that the full row does not: it takes a selection of that row's fields, and the row exists only after the reader's rights were checked. A start with a tag that the session may not read was not named. The release counts the start's revision as an item, so the same checks apply; the mutant that leaves it out is caught.

**b. What the new place pushes out.** With a closed or unavailable start: nothing that a text puts first. One small row leads the hub's quarter, the split is computed as before, and total, remaining and cursor still count the full row. With a distinct lead: F-RP44R-02. The short form is taken from the page before the split, so both shares lose in proportion; Amendment 2 says "after allowing for the page's fixed content". Hits do not displace it.

**c. The barrier wait.** Yes, it is what the texts say, and it is bounded. §11.3 answers a spent budget with a stale and partial page, W-65 names expiry before the snapshot, and §13.2 still demands the right first.

| Barrier | Overview, context (first page) |
| --- | --- |
| 0.1 s | Page after 0.25 to 0.27 s; cut by time, position given |
| 0.5 s, 1.2 s | After 0.56 and 1.27 s: no time, position "unavailable", no row |
| 4 s | `release_unavailable` after 2.01 s, no content |

Within one attempt the bound is measured from its start, so new barriers do not start it again; a page that must be built anew asks for a new right. The last check for processes that have ended can add up to about 2 s in a bad case; that is older than P44. A continuation keeps its token and gets `scan_deadline`.

**d. For the piece that builds Amendment 16.** Not findings against P44R.
1. `cut` counts all commits but hidden checkpoints toward the 1,000. Only commits with an eligible change may count, and the cap of 10,000 eligibility checks is missing. `cut` also reads all waiting checkpoints without a bound.
2. The clock starts when the read begins, so a barrier wait uses it up and the page is empty. Amendment 16 counts from the start of the build. `test_p44r_first_page_outwaits_the_scan_at_a_release_barrier` fixes the empty page and would have to change.
3. The refused continuation names the cap (`scan_deadline`). It must be one generic refusal for every cap, source pages included. Tests of P44 and P44R and I-118 fix the name.
4. The caps look different from outside: too many commits give the last cut with rows and a continuation, the deadline gives up to eight short rows without one. `overview_scan_stopped` in the search part also hints at the cause.
5. `_accounting_check` compares the epochs of whole scopes, so any commit there can start the page again, also a hidden one or an unrelated grant.
6. The notice has one sentence; two are needed, also with recovery when nothing fits. The smallest cut page now requires the start's row and otherwise falls to a bare envelope.
7. Status comes from the stored closes, also hidden ones. The earlier count is not computed last, and the overlay judges changes without a cap.
8. Pages are measured with the tokens as sealed, whose size varies. A changed position may not move a page boundary. The owner's two numbers are missing.

**Findings of P44.** -01 repaired, with -01 above as a rest on cut pages. -02 repaired for overview and context. -03 repaired, except the sentence in F-RP44R-03. -04 answered as asked: the long-hit case has ordinary handles, and the report names what stays untested. No right, deletion or restore rule got weaker.

**Tests.** The four that I tried by mutant fail for the reason they name. They use set clocks, so load and date do not matter. The two-short-hit case of X21 depends on random words; the report says it once lost its precondition. It passed twice here, which does not exclude a rare repeat. The changed P44 test now asks for what the texts say.**Smallest change?** Nearly; F-RP44R-02 shortens it. Nothing else can go.

## Evidence and limits

- Read: the whole diff, the functions around it, the report, the P44 review, D4 §§10.8, 11, 12.2, 13.2, X21, Amendment 2 on the checkpoint, Amendment 12 votes 8b, 8d and 8e, Amendment 16 draft 11 texts A to D.
- Ran, on artificial data in throwaway stores: five probes (three also on the base, one also on the repaired copy); `TasklessCheckpoint`, `ReadTime` and `LineLogic` (35 tests, all pass); the X21 tests twice (6 each, all pass); four mutants (all caught); the anchor check (3,285 definitions, none invalid).
- Variants: three. The piece, its base `overview.py` for comparison, and one scratch repair of F-RP44R-01. None was chosen by its results. Not checked: full modules (the report has none on the final code either), other suites on the merged tree, the other pieces in it, a real upgrade or restore, times on the pilot host, the long-tail rate of the X21 fixture. The list under d comes from reading, not from runs.
- I judged nothing on D1 or D2 authority and searched no tensions there. SHA-256, as in the tree. README and `review_mutants.py` differ from the report's table because the tree is merged.

| File | SHA-256 |
| --- | --- |
| `scratch/P44R.diff` | `0f00db43a86d273702547e4facdf91989b93c792f564fe07fd886b2a6330473f` |
| `workplans/active/UPMS_Increment_16c_Boost_P44R_Report_2026-12-26.md` | `42f6da6edc5479a029fed920c53c04cde9fa1ea1f47d9e62bafd5dd0fd2491cc` |
| `src/upms/overview.py` | `49ddff0699d1addcf2b712e9fb307bb3f07f337a130ca6eab11aac832c2bd129` |
| `src/upms/release.py` | `689a69e2d897abbfe1ecd93286e8c660c0a0418583ecce12862fa7094a477250` |
| `src/upms/README.md` | `fe5ea6c83398da4a711aa7fdcbe2fca18de39d5b777460cf147212e65dd586ae` |
| `tests/test_overview.py` | `e1d09cddbfcfc81561e655c19573e7d0681373d5830d88e0560cbf3cc88c5553` |
| `tests/test_increment16c8c_db.py` | `8ca4343c5a5d384029cf2b4cbc97ace015ec34de86c789f38c8c4d6d28651448` |
| `tests/review_mutants.py` | `0f4ee8e2a458862a47a51f5bc8075e4ea8c3a4b993aa9173d8b2fd1de611e1bf` |
