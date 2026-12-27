# Amendment 18 draft 2 · Sol review 1 · 26 December 2026

**NO-PASS.** SSDP 7.2.1. Claude’s candidate SHA-256 `4ac118e682694863a848887a617f5527f7589ad3c76f261785a7cdb225d9d92e`. D-223 Q1 awaits D4 and evidence ratification. The owner decides.

| Question | Verdict |
|---|---|
| 1. Core fidelity | NO-PASS · 01–05 |
| 2. Counterexamples | NO-PASS · 01–05 |
| 3. Small code change | NO-PASS · 08 |
| 4. Exact, consistent edits | NO-PASS · 02, 04, 06 |
| 5. Smallest rule | PASS · 10 |
| 6. Evidence | NO-PASS · 07 |
| 7. Open doubts | NO-PASS · 02, 09 |
| 8. Owner’s price | NO-PASS · 11 |

**F-A18-01 · must. §12.5 “read at delivery”; §10.5 “rules below.”** A caller loses access after assembly. An opening count without a named item, a retry’s age or an oversized page’s recovery estimate can disclose the replacement unless the same guards cover every output. “Bind opening fields, count-only scopes and any derived recovery metadata to current eligibility, bounds and §§13.1–13.2 through send. Rebuild or omit as those rules require. Preserve §6.2 and §14.4 receipts.” Compare hidden and absent at equal work with independent removal effects held fixed.

**F-A18-02 · must. §§10.4–10.5 “not evaluated”; “total.status.”** A waiting note has zero rows. Segments and delta finish empty. Changing only the total still allows the absence sentence or an empty evaluated population. “For any eligible opening gap, including unknown coverage, report unevaluated coverage and withhold absence in JSON and rendering. Count opening revisions per scope, exact or unknown, separately from D-209’s indexing and embedding span counts. A prepublication revision is the D-223 unit. Indexing gaps after publication remain separate. Use the snapshot’s eligibility and filter facts, including a defined time basis, even after the plan is freed.”

**F-A18-03 · must. §§12.5, 16 “checks again”; “taking turns.”** A batch passes its initial check, then containment takes effect or a barrier queues before publication. A competing worker can also resume the same prefix. “At admission give queued barriers precedence. Under commit serialization recheck effective controls, containment, progress and the verified generation. Cancellation is terminal. Treat 60 seconds as a retry check, subject to admission. A second redaction uses the same semantic span facts whether the first opening wins the race or is still waiting. Preserve Amendment 15’s use checks and Amendment 21’s holder and send fences, including on a further redaction.”

**F-A18-04 · must. §§5.2, 12.5 “all other fields”; “rows equal the plan.”** A pre-entry plan cannot predict batch commit positions or timestamps. Precedence between the span coverage invariant and the new row is implicit. “Plan semantic fields, including independently checked offset-map provenance. Assign physical commit metadata per §5.1. Exempt waiting rows explicitly from full coverage. In serving and change projections use the opening position for spans, retaining the earlier waiting view.”

**F-A18-05 · must. “No change needed” §§5.4, 14.5 and outage limit.** An archive can pass today’s payload/key checks yet lack valid waiting state. A log outage after canonical commit blocks acknowledgement while the original remains blocked. “Register and validate the revision, plan and progress at the same cut on archives and replicas. Resume after replay and containment checks. Apply Amendment 14’s precise refusal and durability rules before and after commit.”

**F-A18-06 · must. Old anchors.** The fourteen anchors match their cited source text at the stated places. §10.4’s literal also occurs in A13 §9.1. Base T04’s action fragment survives, but A11 also changes its oracle. “Anchor §10.4 with its preceding absence sentence. Extend A11 T04’s proved-cut oracle to distinguish pending at cut from a protected gap.”

**F-A18-07 · must. W-93(f), I-5.** Repairing bytes leaves a corrupted span row corrupt. A replay tag on a waiting cut must originate after live opening, because live waiting tags are refused. “Fork missing bytes, damage and row corruption. Require byte repair to reopen only the first two. Cut while waiting, open live, then log tags and restore. Test replica/log outages on both sides of commit and withdrawal during delivery. Keep U4’s stopped-start and loss controls. Reject valid UTF-8 with incorrect retained-byte provenance. Use a positively excluded language and an unknown-count branch.” I-5 needs the real off-site path and separate timings for admission, publication and a barrier queued during the final batch. Small fixtures suffice for state and mutation checks.

**F-A18-08 · must. §4 “Code.”** Beyond `lifecycle.py` `_publish`, `_copy_spans` and `_apply_language_tag`, map `purge.py:_clean_fields`, `deletion.py:units/_block`, `index.py:published/coverage` with `lexical.py:SURVIVING` and `index_jobs.py` consumers, `search.py:_waiting/_content`, `overview.py:Projection.events/changes`, `delivery.py:acknowledge` and read release, `restore.py:replay` and `archive.py:_check_cut`. The outbox change join currently requires a record at the outbox commit, so an opening event alone disappears. “Add shared waiting eligibility to reads/history/discover/export and workers, schema registration and daemon scheduling/status.”

**F-A18-09 · limit. §§10.5, 12.5 “4,000” and “queues.”** The 0.78 s observation supports a provisional default. Qualify first-commit and batch sizes separately, including a stale-plan rebuild and final verification at 10 MiB. A per-span enqueue would move the long lock hold to publication. “Publish one durable revision work item and fan out in bounded work.” Charge the third count to structure. The existing one-item orientation fixture already exceeded 2,500 tokens. Measure maximal lists, count-only pages and reissue.

**F-A18-10 · limit. Alternatives.** Original rows disappear on purge. Holding them ties opening to deletion debt. Missing rows also mean empty or damaged. Private prepare/switch prolongs exposure and P20 missed 2 s. No smaller safe variant established. A compact plan can preserve identical facts.

**F-A18-11 · must. Owner text “a little later”; “gone at once.”** Faults or priority traffic can hold opening indefinitely. A second removal still needs a readable saved payload, durability and fences. “The old text remains eligible before commit. After restore, the no-return guarantee reaches only as far as the applied log. A selected restore can miss the cleaned copy even when a different archive holds it. An opening can delay the next removal by one batch. The plan-only timing excludes end-to-end work. Reopen Q1 if the 10 MiB first step misses 2 s or cheaper private preparation meets it.”

**Basis and limits.** Read draft, cited hash-checked inputs, D-223/D-236, affected ratified amendments, D1 1.22/F-46.3 reading, D2 1.18 and the cited F137 paths. Read author attempts after independent traces. Material findings are 01–11, including static tool comparisons. No agents. Reviewed reported P17/P20 timings and plan-only observations as secondary realized results. No product runs or new behavioral results. Null envelope excludes candidate execution, production latency, live replicas, restore and tokenizer fit.

**Tensions.** Searched exported active/archive reviews, ratifications and semantic history by F-46, F-46.3, D2 §§2–3/7 and predecessor findings. Found Sol’s F-080-01 and Astra’s SC-16C8C-01 review, resolved for span listing by D-209, Codex’s hidden-count SC-R2-01 closed in R3, Codex’s SC-R10-A/B accounting dispositions in D-186/D-188, and the repaired D2 stale-generation F-D205-R2-02, as reported by Sol in A7 review 4. No new upstream Serious Challenge. Authority branches, hosted issues and private records were unreachable.
