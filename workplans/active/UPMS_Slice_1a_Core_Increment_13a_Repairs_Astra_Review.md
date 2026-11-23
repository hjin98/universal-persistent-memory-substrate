# UPMS Slice 1a-core Increment 13a Repairs Review (Astra)

## 1. Reviewer, scope and identity

- **Reviewer:** Astra, GPT-6, OpenAI family, through the Codex harness.
- **Date:** 23 November 2026.
- **Independence:** This is the **additional, same-family review**. I share the OpenAI family with Sol, the implementation author. This does not supply outside-family independence.
- **Governing protocol:** SSDP **7.2.1**, bound by the approved workplan.
- **Candidate:** `f7099b080d9de91eca42a4d31e1e774b31bb046d`.
- **Baseline:** `dfff846bc9fcb2e476e8c26d1fb001b1fbaf4c5a`.
- **Worktree and branch:** `.dev/wt13`, `upms-increment-13a`; clean at inspection and final recheck.

**Decision: NO-PASS within increment 13a’s stated scope.** The authorization and archive repairs address the original counterexamples. Two new projection counterexamples remain, and deadline enforcement still permits population-sized operations between checks.

This is a delta review. Unchanged portions retain the first review’s dispositions and limitations. I created, modified, renamed and deleted no files; ran no tests, implementation programs or database operations; and launched no agents.

## 2. Files and hashes checked

All **30 supplied hashes matched**, initially and at completion.

Exact repository-relative prefixes:

- **W:** `workplans/active/`
- **S:** `.dev/wt13/src/upms/`
- **T:** `.dev/wt13/tests/`

| File | SHA-256 |
|---|---|
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` |
| W `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| W `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| W `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| W `UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` |
| W `UPMS_Owner_Decisions_Gate0_2026-11-06.md` | `47b107fa8ed7f70b6310a504dde4081aaae26e52367188175dff4c72a95efac4` |
| W `UPMS_Review_Request_Slice_1a_Core_Increment_13a.md` | `4623a355e23c971bdd0d5a9cadcf02cc6333869de211ca62a35b8dc7e1cc9f4f` |
| W `UPMS_Slice_1a_Core_Increment_13a_Claude_Review.md` | `ff254cb2be9f154f2b6dfe57057e22ed86a4009f141ac39d5ae93f8cf4fbc937` |
| W `UPMS_Slice_1a_Core_Increment_13a_Astra_Review.md` | `24f493c7fde3d99794297400933228d9eb6fc0106da6fe383ee791faab098a0b` |
| `.dev/runs/s13ar1/brief.md` | `b58395819f9f00e31232e45fc682af7eca58445f3b0aaa11e54fd5620882b1df` |
| `.dev/runs/s13ar1/report.md` | `700bfb21199f94f9ddb5a71de8738f709082bb8ae63123e0a7738fba325f9c18` |
| S `README.md` | `b64f096e868c6be16c2833cd6975d31bc83ea3b3c9be0dba03b89af38b69cc7d` |
| S `checkpoint.py` | `a616a4dfb55a800e1a10a7d014f25d1b3c1d486f9c56513b95565bdbc33572bc` |
| S `committer.py` | `a26ddfd51d1ab4fe4e1398f99fb0d80b9816388ce637cd6c199cd7aa63d0e1bc` |
| S `coordination.py` | `365595e9f0c15402692b55ab4160377ef73660f6b518ee9d6243fd53c1bddeb4` |
| S `daemon.py` | `f414921299eef9c45b2724203f9e10d776b51d1832b259a888845ffbd390172e` |
| S `db/migrate.py` | `639a3c5bdd318c7449f96727f237ff43d4d3e22e26c5d15a3e4c7e166f0a480b` |
| S `db/migrations/0013_overview_as_of.sql` | `9799c4047724cfdda50984cc9762bb1f6b66f2e7fd117e4b16ddbb6d9e2b3fa4` |
| S `mcp.py` | `f7196dabf6f0edf8b2e5b7cf8a90c226fd781f32e7a7249b8177102865390124` |
| S `overview.py` | `41d6597dd0d436d058fcca67621cd67b63fe481875f98e599500548974dcfa5a` |
| S `reads.py` | `5c2bac30902cb4d3f4e69aaa118c88a313b5d296b4b5725a70d44d96499d7069` |
| T `README.md` | `04c2ef155300ab2e3a5d52710a9dd7da8acecd9e427388388a37d10695a9ff69` |
| T `review_mutants.py` | `962038a713a4b5298e23203bc193dafff1aa7ad31f9d4d6782d0ca51abc74e5f` |
| T `test_coordination.py` | `88ebbb2d67734b062ea27d5509fb07a240a249551bf6d18b864cad907f82426e` |
| T `test_overview.py` | `80db4a39d0122e42bb805c446437e78f8bfcfc4dd16aed1beba17e9c440693be` |
| S `outbox.py` | `a60cd08c25075b6f17e486e37c1225c2fdd0af5730f2169ec6febb7e2ef519ea` |
| S `tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` |
| S `delivery.py` | `d09cbd05d8dfefd660d86dc8c3d575c76a98eb3a02082fd26b925791c0962d6e` |
| S `authz.py` | `8acc972e71dc69e1bc6198f252a55b655716351ce85b200c16e743be383e0851` |
| S `db/migrations/0012_coordination_overview.sql` | `7bb4fe05d96b31ef8cb20b2e69e34c070c1852ab00c31f9a31a34d4d7c97ff66` |

Additional authority and disposition identities checked:

| File under W | SHA-256 |
|---|---|
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |

Hash agreement establishes identity, not conformance.

## 3. SERIOUS CHALLENGE

### SC-I13A-A01 — Remains open; narrowed reach supported

The repair preserves the challenged admission behavior. A tagged registry identifier can remain unreadable while an exact `new` request distinguishes its existence through uniqueness refusal versus successful creation.

The revised account correctly distinguishes:

- **Reachable now:** tagged registry keys.
- **Deferred:** surviving identifier digests after deletion, for increment 14.
- **Not this trajectory:** write-only callers, who cannot obtain the required released offer.

The owning question remains D3/core confidentiality and contributor rights, concretized by D4 §§5.2 and 12.1. Neither the repair brief nor the updated reading ratifies an exception to confidentiality.

I retain the first review’s objection to **unqualified acceptance of this admission behavior**. I respect the requested repair boundary: admission was expressly left unchanged, and this review does not demand an unauthorized policy change. The NO-PASS below rests independently on implementation counterexamples.

**No additional SERIOUS CHALLENGE to accepted authority is raised.**

## 4. Disposition of the first Astra findings

“Repaired by inspection” below remains conditional on execution of the required tests and intended mutant kills.

| Finding | Disposition |
|---|---|
| **F-I13A-A01 — authorization before routing** | **Repaired by inspection.** `daemon.py:642–649` validates arguments before lookup and short-circuits the coordination query behind `authz.readable`. `overview.py:290–293` rechecks before delivery’s zero-budget path; its builder checks again. The paired hidden/absent tests cover span/neighbors, chunk, zero budget, exhausted allowance and write-only sessions. The routing mutant also encounters `coordination_route.assert_not_called()`, so it discriminates routing even where the later authorization check masks the old output difference. |
| **F-I13A-A02 — archived explicit expansion** | **Repaired by inspection.** `Projection(..., proactive=revision is None)` preserves explicit eligibility for the target and supporting records. The test archives both coordination and registry records, checks hub exclusion and successful expansion. The mutant restores proactive filtering. |
| **F-I13A-A03 — Python deadline enforcement** | **Partially repaired; remains open.** Enumeration, relationship loops, JSON iteration and transitions between token counts now check the deadline. The tests advance the clock during those operations. Population-sized joins, encoding/hashing and a whole candidate’s tokenization remain uninterrupted; see F-I13AR-A03. |
| **F-I13A-A04 — compact decision index** | **Ordinary index repaired by inspection.** `Line.public` retains decision status and labels while omitting purpose/display. The long-purpose fixture and mutant discriminate the defect. The new fallback bypasses this preservation, producing F-I13AR-A01. |
| **F-I13A-A05 — UTC display** | **Repaired by inspection.** Display uses normalized bounds and preserves interval brackets, with `open` for an unbounded endpoint. The test checks structured and rendered output under `America/Chicago`; the mutant restores the original range display. |
| **F-I13A-A06 — mutant evidence claims** | **Repaired at the evidence-design level.** Refusal-code mutants now claim code fidelity. New admission mutants substitute valid stored kinds/statuses, allowing the no-committed-row assertion to discriminate application admission rather than relying on database enum rejection. The legacy-budget test now charges 137 against 999, checks subsequent spending and exhausts the combined allowance. Actual kills remain unverified. |

### Remaining `expand` limits

I found no remaining **coordination-dispatch** distinction between an absent revision and a revision lacking read eligibility in the inspected argument, error-field or budget paths.

This is not a constant-time claim. The shared `authz.rights_on` path still performs additional policy queries for an existing record compared with an absent one. That is inherited authorization behavior, not repaired or timing-qualified by this delta. The new tests establish routing and refusal behavior, not empirical timing indistinguishability.

## 5. New findings

### F-I13AR-A01 — Medium, blocking: deadline fallback removes required decision qualifications and conflicts

**Owner:** D4 implementation.

**Locations:** S `overview.py:413–426`, especially `419–421`; contrast `59–78` and `518–528`.

**Contracts:** D4 §§11.1 and 12.1; core §6.9; evidence DEC-1; D-123. The withdrawal-label instance also concretizes D1 1.22 F-3b.

**Concrete counterexample:**

1. A readable, open `reported` outcome decision cites a readable coordination record that its author withdrew.
2. Normal assembly computes its decision status and labels, including `cites a withdrawn record` and `evidential routes: none recorded in Slice 1`. With one withdrawn basis, its source set can remain below the fallback’s eight-source limit.
3. The deadline expires during packing, after this line has been assembled.
4. `partial_page` retains the line but replaces its fields with only `kind`, coordination lifecycle `status`, and `availability`.
5. The released locator says `kind: decision`, `status: open`; it carries neither `reported` nor the required labels.

No confidentiality reconciliation explains this omission: the reader can read the decision, basis and withdrawal, and the labels were already computed. `stale` and `partial` describe freshness/completeness; they do not restore the missing decision qualifications.

The same field filter removes already-computed same-key conflicts. It also removes the qualification of a fulfilled commitment lacking a receipt.

**Bounded repair:** Define a bounded fallback projection that preserves mandatory status and qualifications. If those cannot fit within the fallback’s work/content limits, omit the affected line and return the partial marker/counts rather than presenting a stripped coordination record. Do not recompute relationships after expiry.

**Missing discriminating evidence:** Expire after assembling a labeled decision and a conflicted coordination record. Assert that every retained line keeps its required qualifications, or is omitted. The current fallback tests use a checkpoint or generic coordination lines without these semantics.

### F-I13AR-A02 — Medium, blocking: an unavailable payload erases a known ownership conflict

**Owner:** D4 implementation.

**Locations:** S `coordination.py:664–672`, `731–732`, and `736–750`.

**Contract:** Core §6.9: any two open ownership claims on the same key conflict; the attributed conflict appears wherever either appears. D4 §12.1 item 4 carries that rule.

**Concrete counterexample:**

1. Create two readable, open ownership claims, `A` and `B`, reusing the same registry key.
2. Make only `B`’s coordination payload unavailable—for example, retire its unit-data key, as the new unavailable-payload fixture already does for a coordination record.
3. Read the hub, or explicitly expand healthy `A`.
4. `projection_rows` retains `B` with `availability: payload_unavailable` but places `None` in its key slot.
5. `_relationships` excludes `B` because `row[3] is None`.
6. Healthy `A` consequently reports `conflicts: []`. Explicit expansion of `A` need not carry any indication of `B`’s availability failure.

This conflict does **not** require the missing value: both records’ kind, open state, author and canonical `key_ref` remain available. The code’s own ownership-claim branch expressly avoids comparing values.

**Bounded repair:** Preserve the canonical key identity separately from decrypted labels/value. Continue computing ownership conflicts from readable canonical metadata. For conflict predicates that actually require missing values, represent the evaluation gap instead of silently treating the missing record as non-conflicting.

**Missing discriminating evidence:** Extend the unavailable-payload fixture with two same-key ownership claims. After losing one payload, require the conflict on the healthy claim and the unavailable locator, including through explicit expansion. The current test checks availability and continued service, not relationship preservation.

### F-I13AR-A03 — Medium, blocking remainder of A03: checks do not bound whole-line aggregation and tokenization

**Owner:** D4 implementation.

**Locations:** S `overview.py:432–456`, especially `442` and `456`; S `reads.py:157–176`. The tokenizer consumes its entire input in S `refsize.py:77–79`.

**Contract:** D4 §11.3’s whole-assembly budget; the repair brief’s requirement for checks at bounded work intervals.

**Concrete counterexample trajectory:**

1. Many readable open ownership claims share one key. A projected line therefore carries a conflict/source list growing with the population.
2. Checked enumeration completes, and the deadline is nearly exhausted.
3. `_render` performs its final check, then joins the entire accumulated serialization.
4. `pack` encodes that entire string and hashes it before its next check.
5. During fitting, a check likewise precedes `sizer.count(parts[0])`, but that call tokenizes the entire candidate line. It is not bounded by the response limit: the count is what determines that the oversized candidate does not fit.
6. If expiry occurs inside either operation, work proportional to the whole relationship list continues before expiry is observed.

Thus the repair prevents continuing through all subsequent pairs or pages, but does not establish bounded work intervals within a large individual line.

The fitting test at T `test_overview.py:428–447` confirms **one whole count completes before the next check stops processing**. Its small candidate cannot distinguish bounded versus population-sized individual counts.

**Bounded repair:** Feed the fingerprint incrementally from checked serialization chunks, and bound candidate materialization/tokenization work before invoking an uninterrupted whole-string operation. Oversized relationship projections should take an explicit partial/omission path that preserves mandatory qualifications, rather than first constructing and tokenizing the entire line. Add an adversarial large-source/conflict fixture at this boundary.

**Claim limit:** I measured no overrun and claim no latency magnitude. Total-state assembly cost, useful progress at pilot size and ordinary scheduling/I/O overhead remain qualification limits under F-I13aC-04. This finding concerns the remaining population-sized work between checks, not a demand for hard real-time scheduling or a replacement architecture.

## 6. Migration 0013 and regression assessment

**Migration 0013 is justified and structurally correct by inspection.**

- It is additive and registered as migration 13.
- `SET LOCAL ROLE upms_owner` and `RESET ROLE` bracket the alteration.
- The existing migration runner executes the DDL and migration record in one transaction.
- `Committer._begin` updates `last_position` and `last_committed_at` atomically and returns that same timestamp for transaction records.
- A fresh overview uses the snapshot’s canonical timestamp; a stale catalog cut looks up its corresponding outbox timestamp.
- A pre-migration timestamp remains unknown rather than being fabricated. Normal content delivery obtains a release right through a new canonical transaction before assembly.
- Existing archive machinery dumps `upms_meta.tenant`, so the added column is included by that table-level mechanism.

The column supplies a direct timestamp for the current canonical position, including positions without an outbox entry. It is a reasonable minimal implementation choice; it is not the only theoretically possible design.

The new `as_of` test checks the current-cut path against the release-right transaction’s position and timestamp. I found no dedicated new test for upgrading a populated version-12 database, rollback of this alteration, or stale-cut timestamp selection. Those remain execution/coverage limits, not an established migration defect.

Other inspected changes are coherent within their stated scope:

- L1 and context coordination coverage now use the shared coverage statement.
- Latest-checkpoint selection applies eligibility before choosing the task’s latest revision.
- Empty offers no longer satisfy decision exposure.
- UTC display, registry-only duplicate cues and MCP declaration guidance follow the repair decisions.
- The timeout result now receives the epoch validator when epochs were captured, addressing the first review’s early-return observation. Real lifecycle/release races remain with 13b.

## 7. Disposition of revised readings and limits

| Reading or item | Disposition |
|---|---|
| **I-112** | Unchanged; prior bounded disposition stands. |
| **I-113; O-1, O-2, O-5** | Supported as documentation of tag inheritance, registry-label-only cues and the rekeying obligation. These do not resolve SC-I13A-A01 or qualify future rotation. |
| **I-114** | Prior offer-custody disposition stands. An empty offer proves enumeration but no longer supplies decision-view exposure. |
| **I-115** | UTC display and real-view exposure are supported. Withholding the withdrawal label when its supporting records are unreadable is a defensible confidentiality reconciliation. It does not authorize removing readable, computed labels in fallback; F-I13AR-A01 remains. |
| **I-116** | Latest-readable selection now matches the reading. Historical spending has a materially stronger test. Execution remains conditional. |
| **I-117** | Canonical reconstruction description stands. Relationship fidelity under unavailable payloads is contradicted by F-I13AR-A02. |
| **I-118; F-I13aC-04** | Known totals survive completed enumeration; incomplete enumeration reports an enumerated count and unknown total. The eight-locator fallback is explicit. Deadline enforcement is incomplete under F-I13AR-A03, and fallback semantics need F-I13AR-A01. Pilot-size cost and the absence of fallback continuation remain stated limits. |
| **I-119; F-I13aC-08** | Ordinary compact indexes, coverage, authorized dispatch and explicit archive access are supported. The task-context omission is accurately retained as work owed to increment 11. Fallback must preserve the required index semantics. |
| **I-120** | Accurate statement of an open challenge and its narrowed reach; not a policy disposition. |
| **I-121; O-7** | Restored schema guidance is present. The 1,991 count is a reported development stand-in result; pinned-tokenizer compliance remains unverified here. |
| **O-6** | The dependency of the `db-choice`/`database` example on 10b’s embedding criterion is correctly stated. |
| **13b / 10b / 11 / 16 boundaries** | Retained. No deferred contract case closes through this review. |

## 8. Evidence and decision

I independently checked the mutant catalog through read-only AST extraction and in-memory literal substitutions:

- **486 definitions**
- **80 `c13a_` definitions**
- **18 `c13a_r1_` definitions**
- **0 missing or nonunique anchors**

I inspected the changed tests and mutant definitions. I executed none of them. Anchor validity does not establish an intended semantic kill.

The reported **128 tests, OK, 3 skipped**, offline results and previously executed mutants remain author/integrator reports; I did not inspect raw execution traces or reproduce them. Sol’s report describes the pre-commit worktree at `dfff846`; Git and the supplied hashes establish the reviewed committed subject as `f7099b0`.

**NO-PASS for increment 13a within its stated scope.**

F-I13AR-A01 and F-I13AR-A02 independently provide concrete projection counterexamples. F-I13AR-A03 leaves part of the original deadline finding unresolved. Passing the outstanding runs alone would not repair these behaviors.

After repair, any PASS remains conditional on the required full suite, Unix run, inherited conditions and every required mutant being killed by its intended test for the intended reason. No implementation acceptance, deployment authority or Gate 1a-core passage is granted.

## 9. Findings, realized results, variants and recorded tensions

**Material findings:** F-I13AR-A01 through A03 above; SC-I13A-A01 remains open. No empirical scientific discovery is claimed.

**Realized results and null envelope:** I produced documentary review evidence, hash comparisons and static anchor-check results. I reviewed reported development results as reports, without verifying their runtime traces.

Examined: the repair delta, affected routing/authorization/delivery paths, projection and checkpoint construction, timestamp migration and committer change, tests, mutant definitions, revised readings and relevant accepted contracts.

Materially unexamined: PostgreSQL execution, full regression, Unix transport behavior, actual mutant kills, pinned-tokenizer results, measured timing or memory use, migration/restore execution, concurrent lifecycle/send races, deferred retrieval/embedding behavior and scientific-use outcomes. Materiality was judged against confidentiality, faithful status/conflict projection, authority preservation and bounded assembly/delivery.

**Variants:** I compared one repaired candidate with its baseline and inspected supplied fault-injection variants. Static anchor checking applied substitutions in memory for all 486 definitions; no mutant was executed or selected as an implementation. Sol reports three schema drafts and 14 executed fault variants in this repair round. Those are reported lineage, not independently verified totals; overlap with earlier runs was not reconstructed. This review used no held-out data and performed no benchmark-based selection.

**Recorded tensions:** I checked current D1 1.22 and D2 1.11 hashes and ratifications; read the relevant withdrawal, decision-status and reference-token provisions; searched local active/archive workplans and semantic history for their recorded identifiers and predecessor issues; and inspected the relevant closure and owner records.

- **R64-03 and S62-1:** Astra’s closure ledger records documentary closure against D1 1.20 F-3b and core withdrawal semantics. D1 1.22’s ratification preserves those rules while changing F-39 and metadata. These entries do not establish implementation closure.
- **SC-TE05:** Astra’s item-closure record records owner-decided retention of `reported` versus `recorded` in ratified core §6.9. F-I13AR-A01 violates that retained distinction in fallback.
- **F625-01:** Astra records the D2 unit-cell defect; owner D-135, recorded by Claude, carries it as editorial debt, with the defining equation governing.
- **F-D122-01:** Astra records predecessor-label debt; the D1 ratification recorded by Claude carries it forward.
- **Withdrawal-label confidentiality:** Claude’s first review and Sol’s I-115 record the reconciliation with core AC1. F-I13AR-A01 concerns readable supporting records and therefore falls outside that reconciliation.

These are the records’ stated asserters and dispositions, not new closures by me. Native issues and unpublished owner discussions were not searched; no relevant connected issue tool was available. The local search was focused, not a complete re-audit of historical findings.

Historical memory supplied review discipline only; current identities and authority were checked locally. This final message is the requested review record. Repository persistence remains with the requesting integrator because this review was expressly read-only.

