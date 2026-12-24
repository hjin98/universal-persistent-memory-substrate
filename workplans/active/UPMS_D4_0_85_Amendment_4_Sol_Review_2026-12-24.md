# Amendment 4, draft 1 · independent review

24 December 2026 · SSDP 7.2.1 · Codex review of Claude's draft

**Overall NO-PASS.** Point 4 passes. Points 1–3 and 5–8, and “Not changed,” are NO-PASS. The verdicts are on the proposed text. Fixture closure and owner ratification are separate decisions.

Draft SHA-256 `fc71dd7c52e67eca26721e5b2d0401c822d5b209524b5f2d8342bea9b631ed58`. Implementation baseline `940e88f98926159fbd247249f2aa55c4cce136d0`. Authority is D-209 through D-212, D1 1.22, D-208 core 6.34 and D2 1.18, D-206 annex 6.32, and profile 0.60. The draft's two base hashes and the reviewed owner pins matched. D-211 and D-212 bind the `Draft_4` files. The unsuffixed Amendment 2 and 3 files are earlier drafts.

## Findings

### F-A4-01 · Point 1 · NO-PASS · High · SERIOUS CHALLENGE SC-16C7-01

S-7 says keys “are dropped at any barrier on their unit.” ENC-1(i) says “from every cache before the next release.” D4 §3.2 gives worker data keys a 60 s maximum. §15 expressly names `upmsd` for data-key eviction and leaves the derived-key cache owner implicit. Core §14.2 says “Plaintext and key caches” with “barrier invalidation before any new release.” The draft narrows that protection. A worker that cannot send can still retain plaintext or a key. `release.fence` drops daemon caches, `index_jobs.lease` and publication check the epoch, and the worker watchdog enforces its lease deadline. A lease authorized just before the barrier can still be delivered afterward. The draft also overstates eviction by saying “the caches” and understates worker capabilities by describing only per-unit data keys.

**Choice.** Keep the stronger reading and repair worker revocation in code. Fence publication at commit and gate the next affected release on confirmed eviction or process exit. The D3 owner must decide whether a live worker lease is outside core §14.2's invalidation rule. If the owner chooses that alternative, bind the exception in core first, then carry it into D4.

> At a barrier commit, fence publication and further lease authorization for affected older-epoch attempts. Before a new release for the affected scope, `upmsd` evicts the affected cached keys and decrypted copies and confirms that affected workers have dropped their leased keys and dependent plaintext or exited. Workers receive only keys needed by their current attempt. A lease and its dependent plaintext expire by the earlier of the end of use and 60 s from the authorizing unwrap. A worker still holding them at expiry exits.

Stage a real worker before the barrier and hold it through a release attempt. Observe daemon eviction, worker eviction or exit, refusal of renewal and stale publication, the TTL from unwrap, and shutdown. The daemon barrier-drop and stale-publication mutants still fail on their respective assertions. The draft alone permits the worker-retention behavior that the accepted case rejects. Update S-7, ENC-1(e,i), C-3.2-9/10, C-9.6-5b, C-15-4/11, R-14 and the worker lease reading. Preserve ENC-1's refresh, shutdown and wrapped-copy checks.

### F-A4-02 · Point 2 · NO-PASS · High

BK-3(viii) and §14.4 already agree. A copied volume log is “not a witness,” even with the highest head. The gap is in `restore_command._run_archive` and `_stage_archive`, which pass `replacing` as `in_place`. `restore.select_head` can distinguish provenance when supplied. An existing directory and successful owner reauthentication do not establish log continuity.

**Choice.** Add affirmative, head-bound owner provenance to the CLI. Reuse the existing restore guard and closed-state flow. Always treating a local log as unproven would lose BK-3(i)'s legitimate recovery path. This is a D4 enforcement decision under core §§12.7 and 14.3.

> Before selecting a surviving local log as proof, ask the re-authenticated live owner whether this exact candidate is the uninterrupted live writer's log, with no reinstatement from a copied log or volume. Show the candidate's head. Only an explicit yes establishes local provenance. No, unknown, invalid input or unavailable attestation withholds local proof. Record the answer, restore identity and authenticated head identity and position. Revalidate the candidate before use. A copied or unknown log may supply an authenticated replay prefix. Apply all existing head, marker and replica rules independently. If no witness proves latestness, use the existing closed-unproven flow.

Run BK-3(i,iv,v,viii) through the CLI. In (viii), match or exceed all discovered heads, supply copied and unknown provenance separately, and assert closure before acknowledgement and containment afterward. An absent provenance answer cannot waive the command's existing confirmation or live-owner authentication. The copied-log mutant fails only if the CLI actually passes the available candidate as unproven and the test checks the result. BK-3's named replica mutant still needs (ii)/(iii)/(vi)/(vii). Update C-14.4-29 and the restore record inventory C-14.4-16/25. Keep the replica attestation separate from the local one.

### F-A4-03 · Point 3 · NO-PASS · High

§11.2 requires the union of a line's sources' tags and serves it “only to readers who satisfy them.” V-13 withholds that two-source line. Overview code filters eligible records for assembly. `Projection.line` accepts its supplied references and `Line.public` unions their tags. The public V-13 event fixture checks separate eligible and ineligible events. It does not prove a mixed-source line's public behavior. Core §10.5.5 composes readable sections. OV2 still binds each line to its inputs' tags, including inputs omitted from citation display.

**Choice.** Keep the union rule for a fixed line. Build a separate line from eligible sources when it can be independently derived. This avoids declassifying a mixed-source line by stripping citations. D3 owns any weaker dependency rule. D1 F-46.2 also rules out counts that reveal hidden inputs.

> Each served line carries the union of tags of every source used to compute it. The reader must satisfy that union. A line assembled for a reader from eligible sources is computed from those sources alone, including its fields, ordering, counts and pagination. For that reader its observable result equals the same assembly with the ineligible sources absent, up to opaque token values. An indivisible line with an ineligible source is withheld.

Use an older tagged and newer untagged input. With a fixture tag binding, require both inputs and the union for the entitled reader. Require the clean-world result for the other reader, with matched public state and scan conditions. The draft's “or no line” lets blanket withholding pass even if the clean world has a line. The newest-source mutant fails on the entitled reader's union assertion. Test fixed-line withholding separately. Update T111, V-13, C-11.2-2 and the overview, release-dependency and X21 coverage mappings.

### F-A4-04 · Point 4 · PASS · High · SERIOUS CHALLENGE to accepted D4 and evidence

§19 and C-19-1 say every tool returns JSON plus a rendering. V-64 allows an envelope-only acknowledgement, in line with §10.10. `mcp.Server.tool_call` forwards the envelope and adds result and rendering parts when present. The draft repairs the conflict without changing the accounting or send rules. Apply the replacement to C-19-1 and cross-reference X13, V-64 and C-10.10-2. Exercise an actual acknowledgement with exactly one JSON envelope and a deletion preview with envelope, result JSON and prefixed rendering. The preview-JSON-only mutant still fails. The current V-64 test covers the preview branch.

### F-A4-05 · Point 5 · NO-PASS · High · SERIOUS CHALLENGE to accepted retry evidence

RETRY-1(c) asks for the missing-result receipt for both operations. §14.4 recreates it for decided log entries. §14.1 excludes ordinary coordination writes. `coordination._write` uses the canonical committer. A restore before the write loses both its binding and result. Even a restore with a proven recovery-log head can lose that coordination write. `restore_coverage.gap_lines` reads the canonical gap under D-123. Test that line in an affected search or history read alongside the retry. `record_coordination` also serves content-bearing key offers. Only the committed write acknowledgement is size-only.

> In (c), retry a committed coordination write under the same principal and logical binding. If the restored cut kept its binding and result, return the original outcome and identities without a second effect. If the cut predates the write, treat the call as fresh under current authorization and preconditions. Report the canonical restore gap where applicable, even if the log head was proven. For a decided `delete_confirm`, retain both the surviving-result and log-recreated missing-result receipt tests. In (e), for the committed coordination acknowledgement only, fire `account.before_commit`. Assert `release_unavailable`, no committed accounting entry for the failed acknowledgement, unchanged stored outcome and identities, and successful retry with zero content charge. Exercise exhausted allowance and `release.before_commit` on the content-bearing confirmation retry as before.

The tests can discriminate the logical-digest and outcome-changing mutants with changed delivery context and stored before/after comparisons. Also assert the final effect count. Update §§6.2 and 14.4 if the cut boundary is made explicit there. Reconcile C-6.2-1/5–8, C-10.10-7, C-13.1-2/7, C-14.4-11/17, RL-1(l) and V-5. Changing the durability of coordination writes would require the D3 owner.

### F-A4-06 · Point 6 · NO-PASS · Medium

T97 asks for a year “at the pilot workload.” Core §14.2 bounds **live** revisions, canonical records and protected bytes. It assigns no arrival rate. Profile §3.7 binds churn and maintenance. `PilotYear` defaults to 200 arrivals a month, two deletions, one correction or redaction, and no burst. “Bring the store to” and “spread evenly” leave gross arrivals versus final live inventory unresolved. The draft also drops T97's explicit retention and measurement oracle.

> From an empty store, simulate twelve months. Admit 8,334 new event revisions in each of months 1–4 and 8,333 in each of months 5–12, evenly spaced within each month. These are gross fixture arrivals. Against each monthly arrival cohort, round down the profile §3.7 deletion and combined correction/redaction counts, alternating the latter two operations. In month 7 add one burst of 1,000 deletion requests in a simulated hour using already admitted, eligible revisions outside the ordinary deletion set. Apply the profile's annual rebuilds and maintenance concurrency. At each monthly boundary, assert retention of release and processing records, ancestry edges and tombstones absent an authorized removal. Report storage growth and live inventory by month.

The profile and evidence owners must approve that fixture or bind a different one. Seed a release with no surviving delivery right and check its identity after a processing commit more than 90 simulated days later. That kills the named cleanup mutant. Carry the workload and oracle into T97 and its H1/TE-12 trace. Record achieved events, bytes and record counts. Envelope qualification still needs its own evidence.

### F-A4-07 · Point 7 · NO-PASS · High · SERIOUS CHALLENGE to accepted X27's oracle

X27's generic unpublished-span assertion is wrong for a span with no usable vector. §§10.4–10.5 already report it as waiting. D4 §10.3 step 10 also leaves unextracted E2 delta unevaluated. Ratified X32(a) makes that E1/E2/A distinction for uncovered survivors. The draft wrongly promises an exact hit through every exact route. Step 4 still requires scoring eligible vectors in the A delta. The inspected search path enumerates published A vectors. A worker's staged vector does not become searchable before publication. The draft supplies no query-visible A-delta owner or witness. Preserve that obligation pending an owner ruling if such a population is intended. Dropping it needs D3 review against annex R6 and D2 §§3.4 and 5.

**May a query get `worker_saturated` during rebuild? Yes, in similarity coverage when its query embedding is deferred.** §§10.4 and 16 allow unavailable query embedding and deferred nonessential work. §9.5 keeps the incumbent published set selected. It does not reserve inference capacity. The literal reason is implemented by the ordinary lane and passed through by search. §18's `processing_deferred` row does not itself authorize refusing the whole search.

> Before the new vector is published, assert the §10.5 embedding-waiting count and the fixture span's name when it falls in the named subset. A matching E1 query finds the span through its delta. A structural query reports unextracted E2 work as unevaluated. Exercise any eligible query-visible A-delta vector separately under §10.3 step 4. During rebuild, with query embedding available, assert incumbent results and catalog selection until atomic cutover. With the ordinary lane held, assert similarity `unevaluated` with `worker_saturated`, preserved exact results, and no absence statement. After release of the lane, assert incumbent similarity results before cutover.

Atomic publication, window overlap and partial-set mutants retain independent assertions. The draft misses the saturation-reason mutant. Reconcile Q4-4/7/8, X25, X32, C-9.3-2/3/7, C-9.5-2, C-10.3-5/6, C-10.4-4, C-10.5-10 and I-188. Keep the 10,000-span, 60 s and temporary-cleanup checks.

### F-A4-08 · Point 8, V-10 · NO-PASS · Medium

V-10 fixes `en` where §8.3 binds detection and fallback. `lang.tag` and the F-MIX fixture separate scripts and record confidence. “Never tagged Chinese” adds a detector outcome that the contract does not independently specify.

> For the unchanged F-MIX string, assert UTF-8 spans `[0,10) Hans`, `[10,21) Latn`, and `[21,33) Hans`. Assert the recorded tags and confidence against the pinned detector on those runs, with `und` below 0.8. In a separate case control confidence on both sides of 0.8.

The one-span majority mutant fails on offsets alone. Keep a same-script language-run witness for the broader C-8.3-3 claim. Align ML-1, V-42 and C-8.3-1–3.

### F-A4-09 · Point 8, TE-02 · NO-PASS · High

Core §6.1 and D1 F-1 cover every derivation and preserve status, modality and attribution. The draft's list can read as exhaustive and its withholding clause drops interpretation state. Existing code preserves kind and status in overview text and can withhold a targeted projection at a tight bound. Ratified Amendment 2 gives the latest checkpoint its own page if it fits alone, and invokes §10.10 recovery if it does not. A generic omit-and-count rule would undo that priority and can reveal an ineligible item.

> Exercise every applicable copy, projection, summary, rendering and export in the slice, including search, overview, checkpoint and its retrieval, continuation pages, content-bearing retries, and an archive round trip. Each output retains applicable kind, status, interpretation state and attribution. A permitted shorter form retains the same qualifiers. If no permitted form fits, follow the operation's existing paging, checkpoint priority or envelope-only rule. Count only eligible omissions that its coverage can report.

Use both a fitting and a just-too-small bound. The named hub mutant fails only if the fitting text explicitly asserts `recorded` for an applicable record. The inspected commitment fixture asserts `open` and `fulfilled`. Assert `recorded` on its own fixture and assert the interpretation label separately. Reconcile X21, CM-6, C-9.4-3, C-10.5-6/13 and C-11.1-2. Distinguish a faithful archive round trip from a public rendering.

### F-A4-10 · “Not changed” · NO-PASS · High · SERIOUS CHALLENGE to accepted lookup authority

§9.2 lists coordination keys in E2. §10.3 step 10 says structural atoms “do not reach” coordination records, under R-44 and D-205 B20. I-208 and `search.py` explicitly return that part as unevaluated. A code-only change to reach those records would break the adopted reading. D4 and evidence owners must settle which surface owns exact key lookup. Involving a changed retrieval invariant would also require D3 and D2 review.

> ENC-1(h) and X31(i) remain open for coordination keys. Name the surface that resolves a recorded coordination key and distinguish it from structural search over coordination records. Until that ruling, verify the existing unevaluated coverage and absence withholding for the unsupported branch. Preserve exact identifier and protected witness checks for the supported branches.

Reconcile §9.2, §§10.1/10.3, R-44, I-102/I-208, X16, ENC-1(h), X31(i), C-9.2-4 and C-10.1-7. The supported branches still catch omitted behavior and wrong witness bytes. The coordination-key positive oracle and its mutant remain undecided. BK-3's nonlocal branch remains explicitly open. Core T176 actually calls for it, while the pilot binds local processors only. Keep a separately bound nonlocal fixture or obtain a D3 disposition and update BK-3 and F-REMOTE together. The migration, pending readings and full-size exclusions are appropriate boundaries for this amendment.

## Examination and limits

Read the named draft, accepted clauses and case inventories, Amendments 1–3, their owner bindings, the closure status note, and the cited implementation and fixture bodies. Searched source, the mutant registry, relevant reviews and semantic history. Used file hashes and read-only Git object inspection to bind the export. The enclosing checkout's HEAD differs from `940e88f`. The 2,197 compared source, test, tool and workplan paths matched the export base after checking the one symlink by link target. The draft and closure notes are supplemental inputs. No product tests, mutants, host operations or agents ran. The F-A4 findings include the material findings from those static tool reads.

**Null envelope.** Produced a static review and no realized results. Fixture and mutant source was inspected. No execution artifacts or retained test and mutant logs were used as evidence. The envelope excludes installed behavior, real process timing, memory residency, external endpoints, full-scale runs and the rest of the closure ledger. Mutant judgments are predicted discriminations.

**Variants.** One realized code baseline and one Claude draft. Six alternatives compared on paper across points 1–3, two per point, using the draft's approach and the competing worker eviction, conservative local-proof or fixed-line policies. No executed analysis, pipeline, model or parameter variants. Selection used the accepted boundary and a discriminating oracle. No held-out data or inherited run selection was used.

**D1/D2 tensions.** Searched local review, ratification and history records by F-1, F-43, F-46, R-44, waiting spans, delta/absence, D1 1.22 and D2 1.18, with predecessor and D-205/D-207 references. The 16c review's SC-16C8C-01 over F-46.3 is dispositioned by D-209's owner-bound counts reading. D1's next text still owes the wording. D1 1.22 records SCIRE's V4-12 attribution lineage, with D-44's de-attribution decision and the separate open argument boundary. D-205 round three records F621-01 on confidentiality/resource oracles as open in the older ledger, with T148/T167 later carrying the resource qualification. D-208 ends the comparative-study suspension for SC-D205-R3-01 and carries Astra's F-D207-R3-01 editorial residue. Those comparative-method records do not decide the X27 execution oracle. No further material tension was found in the reached records. Live issue trackers, private correspondence and a full predecessor review archive were outside the search.
