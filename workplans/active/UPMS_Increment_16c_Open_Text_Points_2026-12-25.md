# UPMS increment 16c: open points in the ratified texts

25 December 2026 · SSDP 7.2.1 · Written by Claude (AI, Opus 5.6) · A list for the owner; not reviewed, decides nothing. The proposed wordings are in `UPMS_D4_0_85_Amendment_9_Draft_1_2026-12-25.md`.

**Texts:** D4 0.85 (SHA-256 `6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b`) and evidence 1.89 (`deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8`), read with Amendments 1 to 6 and 8. "D4:645" is line 645 of D4, "E:216" line 216 of the evidence, "A4" Amendment 4 in its ratified draft. **Code** means the tree with twenty merged pieces (F27). **Sources** are the reports and reviews `UPMS_Increment_16c_Boost_*` (named by piece, as P13) and `UPMS_Increment_16c_Closure_Tests_*` (CT).

**Result:** 20 points for Amendment 9 (13 corrections, 7 questions), 7 that wait for work under way, 6 for other owners or later, 15 already settled.

## 1. Corrections that take nothing from the owner (Amendment 9, part A)

| No. | The sentence today | What is wrong | Found by | The code |
| --- | --- | --- | --- | --- |
| L1 | D4 §9.6 (D4:361): "All four UPMS processes … disable crash dumps"; ENC-1 (f) (E:423): "for all four processes"; C-9.6-9 (E:961) | The language identifier is a process of its own and receives notes. No text names it | P1, F-P1-03 | Follows the stricter reading: that process disables dumps before it reads text |
| L2 | D4 §18 (D4:1008, 1009): `payload_unavailable{reason}`; `processing_deferred` … "nothing was started" | No row fits a busy, lost or late identifier. P1 took one code, P15 the other | P1, F-P1-03; P15 | A capture returns `payload_unavailable` with the reason, and can be repeated |
| L3 | D4 §24 R-28 (D4:1126): "from a closed set: the cap's cut, a capture in progress, a saturated worker or a model error" | The set lacks "no part of tier A can be used", though §10.3 step 7 (D4:442) asks each page to repeat the reason | P13 (SERIOUS CHALLENGE); its review calls it a gap | Repeats the reason. It also calls a built tier unbuilt when the filters admit nothing (F-RP13-01, a fault of the code, in P18) |
| L4 | D4 §10.7 (D4:495): "lists unexplored parts with their sizes"; T159 (E:191): "with sizes" | A count that a cap stopped has no size. D1 F-54 and annex R14 item 4 say "known sizes" | P13 (SERIOUS CHALLENGE); P3 review; F-FS7-02; T3 x6 | States `unknown`, but with 0 for a scope that was not counted |
| L5 | D4 §9.1 (D4:310), T60 (E:183), C-9.1-11 (E:916): "`degraded: n-gram only`" | §10.5 (D4:467) gives other fields; no answer has this string | P3 | Follows §10.5: a number and the names of the languages |
| L6 | D4 §10.5 (D4:467) says nothing on quantities of surfaces that are not built | `expand` states 0 deletion markers, `search` "not evaluated" | W-26 checklist, F-W26-02; P5 | Both ways |
| L7 | D4 §10.8 as A6 point 2 writes it: "An answer that is the envelope alone … states `detail: null`"; CM-6 (E:420) asks for `index` from `explain_access` | The answer of `explain_access` is always inside the envelope | CT 5A, F-CT5A-03 (SERIOUS CHALLENGE) | Always states the layer |
| L8 | D4 §14.4 (D4:788): scope "contained (closed, `restore_unresolved` …)"; §14.6: "Only the tenant owner's direct entry is served" | Not said whether the owner may read such a scope | CT 3, second open point | Refuses everything, the owner's read too |
| L9 | D4 §18 (D4:1005): `replica_unavailable` for a capture only | After a restore the product gives it with reasons that no text names | T5 review, F-RT5-02 | Gives `replacement_standby_required` or `secondary_kms_unavailable` |
| L10 | BK-11 (E:457): "O₂ and every new service secret authenticate" | Purge, projection and recovery open no connection, so their secrets cannot be tried on one | CT 4 | Tested at the library's authenticator |
| L11 | T97 as A4 point 6 writes it: "spread evenly"; core T97 on "delete suggested" | Not said: evenly within what. This slice has no such offer | T3 x3, x9; T1/T3 review, F-B3-06 | The small test spreads over the days (T4) |
| L12 | T155 (E:221), T168 (E:222) | No size of the store. D-217 settled it after the rows were written | T3 x4 | Small runs exist; the full ones have not run |
| L13 | Evidence §8 (E:619) has no row for T169 to T173; S-8 (E:142) cites D1 1.20; §8.1 (E:659) names D4 0.41 | Missing rows and stale citations | T3 x8; W-22 map, F-W22-08, -10; F-W26-05 | No code |

## 2. Questions with a choice (Amendment 9, part B)

| No. | The sentence today | What is wrong | Found by | The code |
| --- | --- | --- | --- | --- |
| L14 | D4 §12.6 (D4:645): "or when it deletes a whole scope"; R-12 (D4:1116) | Does a rendering that goes with its note count as something left? If yes, the hour to cancel is lost | P4, F-P4-03; its review, F-B5-01 (SERIOUS CHALLENGE) | Counts it as left and deletes at once |
| L15 | D4 §14.4 step 3 (D4:798): "A redaction whose replacement is in neither still applies … and the replacement is listed as missing". U4 of A8: "served where a copy survives" | They contradict each other when the archive written at step 1 holds the replacement. D4 §14.1 (D4:709), X12 (E:279), core T04 and A6's note on T04 stand with U4 | P12b (SERIOUS CHALLENGE). The four further places: this list | Follows §14.4: always missing |
| L16 | Annex 6.32 R13: "An acknowledged commit does bounded work under the bound workload" | "Bounded" has two meanings, and no evidence row names R13 | T3 x7, F-T3-01; W-22 map, F-W22-09; P8; P4, F-P4-02 | The work grows a little with the store; the statements do not |
| L17 | D4 §9.1 (D4:305): "`zh-Hans` (and `zh` with script `Hans`)" | Text in characters that both scripts share gets script `Hani` and only n-grams. A two-character word is not found exactly, and the index is large | CT 5A, F-CT5A-02 (SERIOUS CHALLENGE to W-23); F-FS7-03; T3 x10 in part | Follows the sentence |
| L18 | D4 §10.3 step 7 (D4:442) and R-28 | Not said whether they hold for the hits of `get_context` | P13 review, F-RP13-06 | `search` repeats the reason; `get_context` refuses its next page after a publication |
| L19 | D4 §11.1 (D4:581–586) | Six open readings: a hidden newest checkpoint, whose last checkpoint, events with mixed classes, whose rights changes, the number of earlier changes, and what the text of a line repeats | CT 2; P5 section 6 | See the table in B6 |
| L20 | D4 §20 (D4:1037), the list of `status`; A4 point 6: "the live inventory are reported" | No command reports the live inventory. Nothing asks for a sign that no worker runs | T3 x2; F-M-01 (P11) | Neither in this tree; the second is built in P11 |

## 3. OPEN: depends on work under way

| Point | Texts | Found by | Waits for |
| --- | --- | --- | --- |
| Worker's exit as the proof; the leases and cached copies in the inventory; who restarts a worker (P11 proposes a sentence for §3.1) | D4 §§3.1, 5.2, 9.6, 13.2 (D4:686), 15 (D4:929); A4 point 1; S-7, ENC-1 | P16 review, F-B9-01, -04, -05; F-M-01 | P19 |
| When the 2 s begin, for the target and the deadline; one lasting outcome | D4 §13.2; A4 point 1; core §14.2 | P16 review, F-B9-03; P17 | P19, P20 |
| Where a restore takes the owner's answer | D4 §14.4 step 2; A4 point 2 | P16 review, F-B9-02 | P19 |
| A withdrawal of rights is no barrier in §13.2, though it advances the epoch | D4 §13.2 | P6, limit 7; P15 review, F-RP15-03 | P19 |
| Redaction of a text with more than about 12,000 spans: §12.5 (D4:637) asks for one transaction, §13.2 for 2 s | also core §§12.5, 14.2 | P15 review, F-RP15-01; P17 (SERIOUS CHALLENGE); F-B10-01 | P20. Its unfinished report says that preparing the spans first does not hold 2 s and proposes a pending state |
| A capture may give way without end; it has no promised time | D4 §§6.2, 8.2, 16 (D4:949), 18 | P1 review, F-B6-03 (SERIOUS CHALLENGE); P15 | P20 |
| T145: 1,000 plans for each sequence over F-ENV cannot be run (T3 x5); the languages of F-ENV (T3 x10) | E:180, E:110 | F-FS7-04; T145 trial | Amendment 7 |

## 4. For another owner, or not for this amendment

| Point | Where it goes |
| --- | --- |
| Core T56 "across 50 scopes" (T3 x1, F-W22-07); the lists of core §§15 and 16 (F-W22-08) | D3, next revision. Evidence T56 (E:207) already states the slice's form |
| F-W26-01: is the status `deleted` one of D1 §11's "deletion and withdrawal markers"? D4 §§10.8 and 12.6 ask for what is built | D1's text owner. No D4 sentence is needed if the answer is no |
| F-W26-03: the restore line names "objections", which this slice has not. The words are those of core §12.7 | D3; harmless today |
| D4 §14.3 (D4:744) does not say what the archive command does with PostgreSQL's timeline history file after a promotion. The code refuses it. Whether archiving then stops was inferred in the V-16 report and not tested | D4, after a test. **I could not settle this** |
| No command starts Gate B's PREPARE any more (P12b) | When Gate B goes on |
| Nine more readings of the overview in `tests/reference_overview.py`, `OPEN`, without effect on stored data; among them the author of an event, a cue after its key closes, and how an unreadable cited record is shown | Left open; the tests neither ask for nor forbid them |

## 5. Settled already: no text needed

| Point | Why it is void |
| --- | --- |
| F-S1-01: cached key copies missing in the inventory | The code lists them since P6 and P16; the text stands (but see section 3) |
| F-S1-02, F-S1-03: V-16's gaps of at most 60 s | Amendment 5 |
| F-S1-04: X10 and an undecided entry under an unknown schema; T16(a) "roll back"; no upgrade procedure (CT 4) | Amendment 8 |
| P7: may a restore refuse rows that do not fit; the wording of draft 2 | Amendment 8 §5.4: it ends and names the step |
| F-P10-01, P12 finding 3: an archive with a step left out | Amendment 8's table; the tests follow it (F-B8-04 in P18) |
| P12 finding 1: Gate B instances in `upms upgrade` | §5.4 point 1 decides; P12b follows it |
| CT 6: §20 lacks 11 commands | Amendment 8 point 4 |
| CT 2: which events are "recent"; F-CT5A-01 | Amendment 6 point 3; the code is repaired |
| CT 3, first open point: a search in a contained scope embeds its query | P3: it no longer does |
| F-T1-02: replica switch-off while a scope is closed | §14.5 already allows it; the code is repaired (P9) |
| F-T1-01: is the order in §16 strict | Read strictly; the code is repaired (P9) |
| P2 point 2, F-B2-05: text of tier A older than 60 s | §9.6 stands; the code is repaired (P9) |
| P5: `deletion_status` line only in the JSON | Amendment 4 point 4: an answer without memory text returns its JSON |
| CT 6: interpretations in `get_evidence` and `get_history` | TE-02 as Amendment 4 point 8 writes it already asks for the mark on every surface; to be checked in the code |
| P12 finding 2: a restored instance whose log contradicts its store admits no upgrade | §5.4 point 3 is clear; the way out is another restore |

Pure faults of the code are left out.

## 6. What was read

The findings, open points and challenges of all `Boost` and `Closure_Tests` files in this directory, by section and by search, not every line; the W-26 checklist, the W-22 map's findings and the scaling findings; the texts of Amendments 1 to 6 and 8 where they touch a point; P11's report and P20's unfinished one in their own trees. No test was run.
