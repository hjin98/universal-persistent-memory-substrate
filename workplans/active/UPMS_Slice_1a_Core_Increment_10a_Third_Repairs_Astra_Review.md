# UPMS Slice 1a-core Increment 10a Third Repairs Review (Astra)

**Reviewer:** Astra, GPT-6, OpenAI family, through the Codex API harness.  
**Date:** 23 November 2026, the review environment’s date; the request is dated 24 November.  
**Governing protocol:** SSDP 7.2.1, assigned by implementation workplan candidate 4.

This is the **additional, same-family review**. Sol and I share the OpenAI family; this record does not satisfy the outside-family review requirement.

This review was read-only. I wrote no files, ran no tests or application programs, imported no UPMS modules and launched no agents. I performed source inspection, byte comparisons, hashing and in-memory static analysis.

## 1. Files and hashes checked

All **17 supplied hashes matched**, including at the final recheck.

The repair is commit `1b8f316`, following the third-review record at `97acecd`. During review, HEAD advanced from `b8812c8` to `bc3b2c4`, adding only Claude’s fourth-round review. I did not rely on that new review; the supplied package and source digest remained unchanged.

Below, `W/` means `workplans/active/`, `U/` means `src/upms/`, and `T/` means `tests/`.

### Supplied package

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  W/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  W/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
ed1ad61cfd9f9c9d5f6ce1c65c5bf4128ae1f89cc832bdb8e7caa6b065250e83  W/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Second_Repairs.md
633f38dabd3153138af4b14463c8bcc926e2067dd7b087af2535961e470eacb8  W/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Claude_Review.md
3c7379ecdc8b1d99f3f8b20302e4bcb4568e66c77c5c35a1e3ad17fd29a1210c  W/UPMS_Slice_1a_Core_Increment_10a_Second_Repairs_Astra_Review.md
27b88e96df6cf40b2ef31cc0a818008798e8fec13c6409a419eca832895796cc  .dev/runs/s10ar3/brief.md
e1b858de228b1f68124bfd5a93a6b7d86fb4f214974ced99269982996cf05484  .dev/runs/s10ar3/report.md
e7b19a70d153eb3c58ae3a5511e212730d5b7b8799aa1964c0716e3522a42a37  U/README.md
338efa7a84cd1123402b9efe7b802c3bddf57fe8387b66e4ccea4596cbbc5a65  U/reads.py
5b44571a12c1e3bcfeef83e3c596a87eb540bf9281aabf58952254c958fa0804  U/index.py
f1530ea70d53563da2b2762c26d0e70b02e4979fb4e2870755edc4fa7a04f465  U/e2.py
ca9d249e1a0fb808257680cda7f4f411d4a1162987ba7dc95e55c18cbe6ddfd7  U/index_reference.py
51cb0a53663ac5f21ac74d91ffd9b8c01fa3f3c75d5d7cf3b0438cffda61d52c  U/db/migrations/0010_rendering_extent.sql
c3c88c25ff5ea2a3fb0a4c31428b7aada4ea000013ddc3875aaa81f3c99cb8f8  T/test_index_e2.py
d493009ecb69ac0c0f714a4e8960103910a53955c5a8d70165c8017acdd87e02  T/review_mutants.py
bc62b0883f54ce2c1c60ae65551ab1445c30586c3b98db86c166068c3d5debf1  T/README.md
```

### Additional authority and evidence bindings

```text
59a0b6c018d7b3e9eadc6d7e45f68a93ef56d10240519707a9ed80a5d1fd2516  W/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Third_Repairs.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  W/UPMS_Retrieval_Method_D2_Candidate_1_11.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  W/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  W/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  W/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  W/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  W/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
6a8902de734e4a43436caa7009538ba6ce83b8bf14f36e4fa85951df2bcf1a4d  W/UPMS_Owner_Questions_10_2026-11-23.md
a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9  W/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md
7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28  W/UPMS_D1_1_22_Astra_Review.md
438110d7be7f7ec8808e2daad0671d832604c63de448c1da3a6ec04ccf94716c  W/UPMS_Slice_1a_Core_Increment_9_Repairs_Claude_Review.md
f3e096c6a07a7e6243ab1005da4282f204991ee40b2a785afa49061e7804efb6  W/UPMS_Slice_1a_Core_Increment_9_Second_Repairs_Claude_Review.md
22fec2123030841d569141dd4fc32dc82d385c3a21e31679ba09c63c66efda08  W/UPMS_Slice_1a_Core_Increment_10a_Repairs_Astra_Review.md
8ccc68fa2434379483637f8005bfc50c28ae3f34b885696d2f5412c3e0d71d41  W/UPMS_Slice_1a_Core_Increment_10a_Repairs_Claude_Review.md
024873261b435d08f780d28d8b4d4828943262689b1a879fc64ca2f64e938153  W/UPMS_Review_Request_Slice_1a_Core_Increment_10a_Repairs.md
d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a  history/SEMANTIC_EVOLUTION.md
```

The independently recomputed source-tree digest, using the runner’s path/content algorithm, matches the reported suite’s subject:

```text
9b7ae7f7d6ea64505a049f5a334baf4d8e048ea5ff0631a1f667d34ed206c509
```

Hash agreement establishes identity, not successful execution or acceptance.

## 2. SERIOUS CHALLENGES

**No new SERIOUS CHALLENGE is established.** Withdrawing the incomplete rendering-expansion capability preserves Definition 16.10 rather than weakening it.

The third review’s existing dispositions remain:

- **SC-I10A-01 / SC-I10AC-01:** implementation uses the accepted `via` enumeration; the recorded schema/enumeration reconciliation remains with the owner.
- **SC-I9-01 / SC-I9C-01:** competing delta definitions remain with the owner.
- **SC-I9-02 / SC-I9C-02:** the unconditional publication-cadence bound remains with the owner.

This review closes none of those authority questions.

## 3. Disposition of third-review findings

| Finding | Disposition |
|---|---|
| **F-I10AR2-01 — rendering expansion omits original and insertion distinction** | **Resolved for this increment by withdrawing the capability.** The offending response is no longer reachable through `expand`. Full rendering presentation remains deferred. |
| **F-I10AR-01 — false original attribution** | Third-review source-level repair disposition preserved. `index.py`, `e2.py` and `index_reference.py` match their third-review hashes. |
| **F-I10AR-02 — canonical provenance rewritten by migration** | Third-review source-level repair disposition preserved. Migration 10 matches its third-review hash. |
| **F-I10AR-03 — targeted rendering span classes** | The third-review correction remains: the original counterexample was unreachable before widening. Restoring refusal does not reintroduce a delivered scalar-class defect. |

Claude’s corresponding **F-I10AC3-01** is also resolved by withdrawal of the offending surface.

### Revert and remaining surfaces

`src/upms/reads.py` is **byte-for-byte identical** to `git show e75e98a:src/upms/reads.py`, not merely equivalent by inspection.

At `reads.py:96–110`, `target()` authorizes the revision, then requires `r.kind = 'event'`. A readable rendering produces no target row and raises `not_found_or_unauthorized`. `expand()` calls this eligibility path before payload access and before acquiring its release right. Continuations also return through that eligibility path.

The other inspected caller, `capture.add_rendering`, already requires an event source through `Edit.authorize`; restoring the event-only target does not remove an admissible rendering-source capability.

I found no remaining instance of the previous flattened rendering response in the inspected increment surfaces:

- E1’s text-bearing rendering facts at `index.py:418–425` include original `text`, `rendered_text` and `insertion_ranges`.
- E2’s rendering facts at `e2.py:128–136` likewise pair the rendered text with its original and insertion ranges.
- Witnessless fallback facts at `index.py:261–264` carry identity, citation and interpretation labels, but **no rendering text**.
- `add_rendering` acknowledgements return identities, status and counts, without echoing rendering text.

This establishes the bounded withdrawal and preservation of the existing route-fact representation. It does not qualify the deferred full presentation, including insertion links and bases.

## 4. New findings and regression

**No new material finding or concrete regression was established within this delta.**

### New refusal test

`tests/test_index_e2.py:395–418` discriminates the intended behavior:

1. It creates a rendering through the real write path.
2. It verifies that the rendering is readable and the comparison event is unreadable.
3. It calls the real daemon `expand` operation.
4. It requires null result, null content and no send right.
5. It compares refusal envelopes after removing only release identity and size accounting, and explicitly requires `not_found_or_unauthorized`.

The readability precondition prevents the test from passing merely because both objects are unauthorized. Removing per-response accounting fields is appropriate for comparing refusal semantics; this is not a test of identical accounting values or timing.

The inherited R-source class test remains on the lexical snapshot surface.

### Replacement mutant

At `tests/review_mutants.py:1485–1488`, `c10a_expand_serves_rendering` changes the event-only predicate to admit events and renderings. It targets the new refusal test.

The mutation changes no selected columns or Python data shapes. Renderings have the shared payload rows needed by this restored path. Source tracing therefore predicts a content-bearing expansion, violating the fixture’s explicit null-result/content assertions.

An intended assertion failure on that response would demonstrate discrimination of this re-enabling defect. It would **not** prove that every possible rendering-serving implementation is excluded. The runner also counts an intended test’s error as a kill, so a kill label alone must not be mistaken for proof of the expected behavioral failure.

### Static regression evidence

Without importing or executing the mutant runner, I checked:

- **345 mutant definitions; zero invalid sequential anchors.**
- All mutated Python source texts parse.
- The stated changed-file rule selects **176 mutants: 62 `c10a_`, 114 earlier**, relative to increment 9’s PASS.
- Every selected intended test exists in the stated eleven modules.
- The five-file repair diff passes `git diff --check`.

The reported **469-test suite, 133-test owner-terminal run and Sol’s 28 offline tests** remain reported development evidence. I did not independently execute them.

At the final check, **`tests/review_mutants_result_increment_10a_repair3.md` was absent**. I reviewed no realized round-three mutant kills.

## 5. Revised readings I-99 and I-100

| Reading | Disposition |
|---|---|
| **I-99** | **Supported within the stated scope.** The effective record-class union is explicitly limited to lexical and E2 surfaces; the stored scalar M marker is disclosed. The removed expansion assertion no longer claims a reachable rendering-class behavior. |
| **I-100** | **Supported within the stated scope.** `expand` serves event revisions. Existing text-bearing route facts pair original and rendered text with insertion ranges. Content-free fallback citations do not contradict this presentation statement. |

The added deferred-work entry correctly leaves full rendering presentation through `get_evidence` outstanding. This is a capability limit, not a waiver of Definition 16.10.

I-101 through I-104 retain the third review’s dispositions.

## 6. Decision

**PASS for increment 10a within its stated scope, conditional on every required mutant being killed by its intended test on this hash-bound candidate.**

I checked the exact revert, its eligibility and delivery consequences, the remaining rendering-text surfaces, revised readings, refusal fixture, replacement mutant and static regression properties. No surviving counterexample to this repair was established. The rest of the increment retains the third review’s findings and limits.

**The mutant condition is not yet verified.** The result record must cover all 176 required mutants and bind this candidate; static anchor and syntax checks do not satisfy it.

This is a bounded review PASS. It grants no implementation acceptance, complete contract-case closure, qualification or deployment authority.

## 7. Material findings, null envelope, variants and tension search

**Material findings:** none new. F-I10AR2-01 is resolved by capability withdrawal; the correction of F-I10AR-03 remains in force.

**Realized results and null envelope:** I reviewed reported development results and prepared review evidence. My own realized observations were hashes, byte equality, source differences, source-tree identity, mutant-anchor/syntax checks and selection accounting. I produced no UPMS execution results.

The examined envelope covers the changed targeted-read behavior, relevant callers, text-bearing route facts, refusal assertions, mutant definition and documentation. Materially unexamined areas include live PostgreSQL behavior, actual refusal bytes, socket transport, runtime mutant failures, concurrency and release races, deployed databases, tokenizer qualification, performance, and deferred `get_evidence`. Materiality was judged against preserved original/interpretation distinctions, truthful provenance, confidentiality and the increment boundary.

**Variants:** I compared three source states statically: the pre-widening baseline, the widened predecessor and the repaired candidate; the candidate’s `reads.py` equals the baseline. I also checked 345 hand-mutated source variants in memory. I executed zero application/model/parameter variants and selected no implementation experimentally. Sol’s report describes one repaired implementation and its offline checks. Earlier author/integrator search history was not reconstructed; no held-out or independent qualification claim follows.

**Recorded-tension search:** I searched local active/archive workplans and semantic history using current and predecessor D1/D2 identities, Definition 16.10, F-50, rendering-presentation terms and the increment-9/10a finding identifiers. I followed relevant entries into ratifications, owner questions, reviews and the core-6.25 closure ledger.

| Record and content-stated asserter | Binding and recorded entries retained |
|---|---|
| Increment-9 reviews and owner questions 10 / Astra and Claude | Delta-definition challenges concern D2 1.11 §2, D4 §§2/9.3 and annex R6; cadence challenges concern D4 §9.3 and annex R15. They remain owner questions; proposed amendments are not ratification. |
| Increment-9 repair reviews / Claude | F-I9CR-01 concerns D2 §4.3/§4.5 and D1 exactness/coverage semantics. Recorded first as nonblocking, later “closed as a stated limit.” Increment 11 still owes query-run tagging before agent-facing absence. |
| Core-6.25 closure ledger / Astra | SC618-02, SC619-01 and SC-D2110-01 are recorded closed through cost, budget and unit repairs. F625-01 remains owner-decided editorial debt under D-135. |
| D1 1.22 review and ratification / Astra; owner decision recorded by Claude | F-D122-01 remains editorial debt. The ratification binds the accepted formulation, not implementation correctness. |
| Prior increment-10a reviews / Astra and Claude | False attribution and rendering presentation were implementation deviations. Their recorded repair dispositions are preserved or updated above; the enumeration/schema questions remain with the owner. |

These are reported historical dispositions, not fresh closure of their homes. No additional unraised contradiction in the relied-on D1/D2 authority was established. Remote native issues, private channels and original owner conversations were not accessed; the historical search was selective.

Historical memory was used only for review orientation; decision-bearing facts were checked against the current repository. This message is the review record. Repository persistence remains with the integrator under the read-only instruction.

