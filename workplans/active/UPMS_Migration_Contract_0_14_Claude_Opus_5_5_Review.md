# Review of UPMS 16c D4 migration contract proposal 0.14

**Candidate:** `UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_14.md`, declared SHA-256 `4be9d229fc9fc2cd11094ff6c486c7bc775c0cfc8b3faf68d250ed1f8183392a`. This session had no tools, so I reviewed the supplied text under that declared digest. I did not compute any hash myself.

**Verdict: NO-PASS** as the D4 specification basis for staged implementation and qualification of the ratified 0.3 pilot.

The design direction is faithful to 0.3 and the two ratified interpretations, N3-01 and N3-02. The operative replacement of M3, M4 and M7, however, is not clause-addressable. In three places it leaves inherited 0.13 text in direct conflict with the new authority or silent where 0.3 was explicit. Each fix is small.

Continuing Gate A and B fixture work on disposable instances is safe meanwhile, because the command stays disabled with zero qualified profiles and the 0.13 refusal remains active. That disposable work is not runtime or profile qualification, D4 ratification or increment acceptance, and this review grants none of them.

## Decisive counterexamples

**F14-01 (High). 0.13 publication by intent unlink survives in conflict with "absence never selects", and the forward path has no specified selection.**

The 0.14 preamble replaces the "named starting-cut, recovery and publication rules" without naming the clauses. Inherited 0.13 M3 text still says that unlinking the attempt intent "is the one visibility transition". The 0.13 M7 table still serves on "settled absence … registry current". 0.14 says journal absence never selects.

Counterexample: the forward migration completes and validates. An implementation following the surviving M3 publication bullet unlinks the intent, then crashes before the authority records durable selection. On restart:

- The authority shows `migration_started, no selection`, and "a healthy registry after lost selection is insufficient".
- The original allocation now has settled journal absence and a current registry, so the inherited 0.13 M7 row serves.

Whether the instance serves therefore depends on which text the implementer followed.

0.3 stated that forward success "select[s] the original allocation through the same durable publication decision". 0.14's durable-selection row is generic and never says this.

Fix:
- Add a clause-level disposition table for 0.13 M3 (Journal, Verification, Publication, Failure), M4, the M7 table, M7.1–M7.4, stage-local finalization, credential publication and retained-original exchange. Mark each clause carried, replaced or replaced-for-enrolled.
- State the forward ordering explicitly: validate, then durable selection of the original allocation, then retire the image, then seal terminal facts, then unlink the intent.

**F14-02 (High). Contract-aware 0.13 builds lose their fence before final release.**

Only "pre-enrollment" builds are excluded, and only by supervision. 0.13 builds do honor the journal and the private-stage marker. 0.13 M7.4, which is not clearly replaced, removes the stage marker right after a durable exchange and recheck.

Counterexample on the corrected path:
1. The exchange and durable selection complete.
2. The marker is removed.
3. A crash occurs during credential activation.

The new allocation has no intent and no marker, and its registry is current. A 0.13-contract binary admitted by mistake serves an allocation whose credentials are incomplete and whose copy accounting is unmatched. The positive startup anchor exists only in a namespace that build does not read.

Fix:
- Keep the private-stage marker on the selected corrected allocation, and keep the intent on a forward-selected original, until the terminal seal.
- Remove them as the final step, after the seal.
- State that the authority reconciles a leftover marker or intent after release.

**F14-03 (High). Reverse log coverage was dropped with M3.**

0.13 M3 refused "any other operation … gap, unlogged write" between the archive cut and the starting cut. 0.14 M3.4 checks only one direction: from log decisions to rows. The oracle in M3.3 is built from the source itself, so it certifies whatever the source contains.

Counterexample: a canonical position above the authenticated log's last decision, produced by an unlogged maintenance write before the fence. It passes the oracle, the load comparison and the row matching. The corrected stage then preserves it as exact original history, with no log decision under the §14.4 latest-position proof.

The 0.3 evidence shows that cut and log head legitimately differ: canonical position 15 against a last log decision at 13. The rule must therefore classify which positions may be unlogged, not merely forbid them.

Fix: require a profile-enumerated bijection between canonical positions in the cut and either an authenticated decision or a typed admitted unlogged transition class. Refuse any canonical position that is neither.

## Further material findings

**F14-04 (Medium). Two records, no ordering.**

0.14 places `prepared` in the outside authority. "`migration_started` before opening a writable connection" does not say which record carries it. The 0.13 journal, inside the exchanged allocation, still carries `migration_started` under the inherited rule.

Counterexample: the authority shows `prepared` while the journal shows `migration_started`, after a crash between the two syncs. The `prepared` row then permits "verified no-write abandonment" on unspecified "positive proof that no migratory write occurred".

Fix:
- Make the authority's synced `migration_started`, with the image pin, the sole precondition for the first write. The journal follows it.
- Define the no-write proof as "authority never reached `migration_started`", plus the registry and oracle recheck.

**F14-05 (Medium). The terminal accounting mirror has no writer and no log binding.**

"Mirror terminal … facts idempotently per attempt into the selected instance" is a canonical write to the migrated or restored instance outside ordinary service. The amendment does not name:
- the owner,
- the log decision and its position relative to the restore record,
- the idempotency key,
- the phase separating "terminal sealed" from "released".

A crash between the authority seal and the mirror is only implicitly closed by "matched terminal accounting".

Fix: name the writer, require an authenticated log decision keyed by attempt, and add an explicit `released` phase after the mirror is verified.

**F14-06 (Medium). The "frozen host epoch" is unverifiable as written.**

Payload, log and key observations are tied to an undefined epoch. The writer fence is the only real guarantee.

Fix: define the epoch as a two-sided observation. Take digests of the payload enumeration, the log head and the key inventory before snapshot export and after the verified postmaster stop, and require them to be equal.

**F14-07 (Medium). No explicit ban on removing the image while unselected.**

0.3 said unselected state "cannot consume retirement as evidence". 0.14 implies this only through the final-release row, while "other images … are tracked residue".

Fix: forbid removing the admitted image before durable selection or verified abandonment. State that capacity pressure never frees an image.

**F14-08 (Low-Medium). Liveness gaps without a stated route.**

- A crash after a clean forward migration but before selection admits only the 0.13 interruption witness. That witness covers rolled-back batches, not completed plans. Corrected recovery "refuse[s] the suspected failed plan", so a non-faulty plan has no stated route.
- Revalidation failure after selection, once the image is gone, has no stated route either, because "repeat restore [is] inadmissible" and the retained original blocks in-place replacement.

Both outcomes fail closed. D4 should state the route, or record each as an owner-accepted hold.

**F14-09 (Low).** 0.3's test for "possible key rotation before fence release" is absent from Gates B and C.

## Survived falsification

- **Missing terminal row:** refused in M3.4 and witnessed by the decision-cut fixture.
- **Erased log text without proof:** refused, with no substitute log.
- **Tombstoned or orphan payload:** refused.
- **Excluded or unknown storage, sealed store, hooks:** refused before write.
- **Exchange interruption on both placements:** both sides stay fenced until selection.
- **Credential activation:** happens only after selection and is repeatable against it.
- **Original credentials on the new allocation:** barred.
- **Signing continuity:** comes only via the ordinary archive.
- **Unrepresentable committed intermediate state:** refused before write. The forensic guard reader is still required.

Capacity is stated as a reservation, not a free-space observation. Whether the 44→45 plan is free of non-transactional statements depends on M7.1 surviving, which F14-01 must make explicit.

## Uncovered D4 qualification

No supplied evidence exists for any of the following:
- role, ACL or RLS reconstruction under restricted peers;
- a disposition history;
- log-field erasure;
- erased-unit page or WAL remnants;
- the real capture entry point;
- authority and journal crash ordering;
- marker and old-build interaction;
- interruption on either side of selection, credential activation or image retirement;
- the enforced capacity-reservation mechanism;
- storage-protection parity;
- second-image refusal;
- reverse coverage;
- the mirror write.

The decision-cut fixture is one void history from a feasibility checker. The logical fixture supports representability only.

## Scope

**Examined:**
- 0.14 in full;
- 0.3 and the ratification record;
- the 0.13 M3, M4, M7, M8 and M9 excerpts;
- the decision-cut report.

**Variants walked:**
- capture through the first write;
- authentication;
- a missing row;
- erased payload or log material;
- alternate journal, marker and authority states;
- interruption around selection, credential activation and image retirement on both sides;
- forward success;
- abandonment.

**Unexamined:**
- the full 0.13 text and the 0.13 M1, M2, M5 and M6 bodies;
- D4 0.77 and core 6.34;
- the 0.3 review and disposition, including the exact N3 wording beyond the ratification record;
- all code, logs and runtime artifacts.

D1 and D2 were out of scope and not judged.