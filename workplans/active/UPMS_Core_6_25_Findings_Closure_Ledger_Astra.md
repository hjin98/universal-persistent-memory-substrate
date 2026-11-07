# UPMS Core 6.25 Findings Closure Ledger (Astra)

**Reviewer:** Astra (`gpt-6-astra`), OpenAI family, running in the Codex CLI.  
**Date:** 7 November 2026, America/Chicago.  
**Repository:** `upms-candidate-6-d1-formulation`, HEAD `6b73e7489397f68214737dbecd3891262aee0b72`.

This is an outside-Claude-family review of the accepted architecture, but a **same-family check of the OpenAI-authored review records**. It is not blind review or independent-family corroboration of those records. Reading their counterexamples also creates anchoring risk. No subagents were used.

## Input identities and reading limits

The request’s own SHA-256 and all 31 file hashes directly bound by it matched `sha256sum` before substantive work. They matched again at completion. The five historical cores used for direct comparison also matched the hashes recorded in the bound reviews. No file was created, edited, renamed or deleted; no writing Git command was run.

In the following tables, repository document names are relative to `workplans/active/`. These keys identify sources throughout the ledger.

| Key | File | SHA-256 |
| --- | --- | --- |
| Request | `UPMS_Review_Request_Core_6_25_Findings_Ledger.md` | `025a08f9760d435eed6c7bc7d13717afcc7a52d13e014d43ac6e04a1c44e0526` |
| C | `UPMS_Architecture_Manual_Review_Candidate_6_25.md` | `9af75831770f0a8d7d64323ae13e24abbbbfdfa8c4b7c5f321d1979143c7915e` |
| R | `UPMS_Architecture_Manual_Review_Candidate_6_21_Annex_Retrieval_Scale.md` | `1e12a4313742426b12bda5b1df5f94c86a39d41318e56f42b94c4661da2f284f` |
| A | `UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md` | `ae4485e45a0e9d495c58a6b135729e966e9ac866ae03df2936bb13425aac5d9e` |
| D1 | `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_20.md` | `d8bc3558d64e627b739189a6a92d1e42c4c2df2d47dd9bc42b927ad9dec72eab` |
| D2 | `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| Rat25 | `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| Rat21 | `UPMS_Owner_Ratification_D1_1_20_D2_1_3_Core_6_21_2026-11-05.md` | `ff6a4493b4cf44f55d8488bb22ae9ea9bbe096ea66db0afa08e60847c0c29866` |
| P | `UPMS_Theory_Evidence_Proposal_v0.1_Independent_Review.md` | `cf7433bf6fe7225ef096971ce2ec3e6b4c4af7c2f7776a66fc9b891da79b79b1` |
| Q64 | `UPMS_Candidate_6_4_Independent_Review.md` | `82941db24d9213921e03b6732d4101d4a58984891bd109d6da53fc4de645d5b6` |
| Q65 | `UPMS_Candidate_6_5_Independent_Review.md` | `92ddcda5861711af8cdcdbd43a1b938767ab871cadd7ab6dbfbc8a8c8f2eb515` |
| Q66 | `UPMS_Candidate_6_6_Independent_Review.md` | `ac282071dbe79aa61262b70237a5f6e981ddb156a44e652dfb422eb1f0cc39f4` |
| Q67 | `UPMS_Candidate_6_7_Independent_Review.md` | `2daf7af963f31508166e180ebd5d5a7db0024885a984d270525e976edac06168` |
| Q68 | `UPMS_Candidate_6_8_Independent_Review.md` | `a5afb292830c940b3234caedec0e0827d5e5ba4ed266b076e0a28b5b0e2593ad` |
| Q69 | `UPMS_Candidate_6_9_Independent_Review.md` | `6c46d9aa8b6179ad8b91df4cfbcfa51cf3ffbe2aca257ed555c902659bfd2b12` |
| Q610 | `UPMS_Candidate_6_10_Independent_Review.md` | `2645faef1aed615b859decb02074724c0175ebb4bed9fb689eb4141e3b8258fb` |
| Q611 | `UPMS_Candidate_6_11_Independent_Review.md` | `9dc7622e2e81393fcb039e1076dbbfbb62f43b1d870047658eb50213f0742ab4` |
| Q612 | `UPMS_Candidate_6_12_Independent_Review.md` | `796d87bbb33d48f79176f15a6dee5c8d71e0e04c1bd292df8577f313a2330e26` |
| Q613 | `UPMS_Candidate_6_13_Independent_Review.md` | `0b2b2c66a38c6aef87af16518876ed90e59f424ff3a49cf82c950ac418944f7b` |
| Q614 | `UPMS_Candidate_6_14_Independent_Review.md` | `ecb8d25b7f1254b168ee1563eb9d4930afe2a70e015d9aee438d7d1b8ec7a7a2` |
| Q615 | `UPMS_Candidate_6_15_Independent_Review.md` | `195d27b21f2917e010a732bb15740b43ea617d7a3349421ba5b159f38de7f251` |
| Q616 | `UPMS_Candidate_6_16_Independent_Review.md` | `727afb383999fdd89c1f4103041be2a4bb86104d62855690059d34d9aa17afa4` |
| Q617 | `UPMS_Candidate_6_17_Independent_Review.md` | `b31cf91f8581cda5929c7dff7ff868a8924c7106e0a0e8d157e23ebbf3835029` |
| Q618 | `UPMS_Candidate_6_18_Independent_Review.md` | `9fbe6ed485cf84cae6afa1f4795ddb488660d2bb04b28e636a61c82cd5679108` |
| Q619 | `UPMS_Candidate_6_19_Independent_Review.md` | `35be5d6e4131d9f884ecea427102936105e9b6cc6b38ec9f1025c63c6dc9a766` |
| Q620 | `UPMS_Candidate_6_20_Independent_Review.md` | `7bbbb2ae480bc96e0ef1bf01754929dec39a3a2198a8227c0e128940530f2229` |
| Q621 | `UPMS_Candidate_6_21_Independent_Review.md` | `8f2b567b177e38da3938ac95d6dc443293d606de60012616b595b63d7f888c23` |
| Q622 | `UPMS_Candidate_6_22_Independent_Review.md` | `08748521f703917776b297d3592f26f8e9d872519151a36f0c1a44b2c9f607b0` |
| Q623 | `UPMS_Candidate_6_23_Independent_Review.md` | `49bb0f61ed80a5c4a134f7f93b640cfee78702c1ef205dc63f6df2af91cbcaac` |
| Q624 | `UPMS_Candidate_6_24_Independent_Review.md` | `789aa7c4f02f8cfe6fd4d6880d8f9542ea39d35742edf090e48ecaeb4cc108c9` |
| Q625 | `UPMS_Candidate_6_25_Independent_Review.md` | `9d7f92b564f1b65e1d0b07e4f5a275efb96dde45b77fb518db22655f873af55f` |
| CC | `UPMS_Candidate_6_11_Codex_Cross_Check.md` | `068d3f6365616253ad2558ffa86c2f13853e64ed07c938924cf3f87cd67c0fa3` |
| H617 | `UPMS_Architecture_Manual_Review_Candidate_6_17.md` | `ce47552ea99870c5f02514abeade55e186082e4ca341f4ff1cdccc1517c8c976` |
| H618 | `UPMS_Architecture_Manual_Review_Candidate_6_18.md` | `9a42794b35059165ac7e3d83d5a842b4aa33c54bf06f60b003a3aa38b8fd8373` |
| H619 | `UPMS_Architecture_Manual_Review_Candidate_6_19.md` | `c0fc446c4493aab2c2dd6b6f4611e3cd34b991cbcfa36235891ca73921fef3c3` |
| H620 | `UPMS_Architecture_Manual_Review_Candidate_6_20.md` | `15aaee9a8930d468dd678c4ec9a044cf98a563b18b1a5a6a7fde24bbce1043fc` |
| H621 | `UPMS_Architecture_Manual_Review_Candidate_6_21.md` | `e1f28af693ae8805acf2ed2d8cccbca5a1f90038440b7de9a3d3e93d53464f8c` |

Additional files read:

| File | SHA-256 |
| --- | --- |
| Repository-root `AGENTS.md` | `a860fc970c00ee4a8a676fd7cadee620f0510e42ae791db6e73553e4eede50bb` |
| `/home/samjin/.codex/skills/software-design/SKILL.md` | `d5f0d045ee6af2db72dfd1cd5da86362b48512cc6e6bc4d293ad363747ee2364` |
| `/home/samjin/.codex/skills/software-design/references/architecture-and-design.md` | `06a7f931935ae84f11d3fd9ec52124333489d5c162fe1de6996535cee839cfd6` |
| `/home/samjin/.codex/skills/software-design/references/scientific-formulation.md` | `246cef460328c85c6d9ca4c0d2d45586486b70ecbf76308c7b7318f7df706f99` |
| `/home/samjin/.codex/skills/software-design/references/numerical-algorithm-design.md` | `f41f73eb5d3acb09ce7138e3f18ca5cb9c26e90a651f13548b8eee3fa7ecf267` |
| `/home/samjin/.codex/skills/software-design/references/semantic-definition-and-traceability.md` | `584af70c51e2e0a58a2ed432be0c71546c84824e635c47492cdf1ee67d30de3c` |
| `/home/samjin/.codex/memories/MEMORY.md` | `6ae0d4cb824d42e8b92db98d6bff34362970e6a43d3c850f3ffffc6db9887a4b` |

**Coverage.** Request, AGENTS, ratifications, both accepted annexes and D2 were read directly. The review records were inventoried for identifiers; their substantive new findings, relevant counterexamples and inherited disposition tables were inspected. C and D1 were read by finding-relevant section, including the standing, objection, custody, anonymity, retrieval, context, evaluation and remaining-closure contracts. Historical cores were compared directly across all bytes, with operative differences inspected; their unchanged bodies were not separately reviewed in full.

**Parts not read or not independently re-reviewed:** substantial portions of C §§2–3, peripheral record/interface descriptions, and acceptance scenarios unrelated to the findings; D1 §§8–10.2 and §12 beyond targeted searches; repeated narrative and historical appendices in the reviews. The original 6.1, 6.2, mathematics, candidate-5 reconciliation and SCIRE reviews were not opened separately: their findings are assessed as carried in the bound records, chiefly Q64 §4. Original owner conversations, change-history files, SCIRE/SSDS source packages, deferred checking/mathematics/Slice-4 annexes, D4 specifications, profiles, raw probe reports, runtime code and deployment evidence were not reviewed. No operational experiment or executable acceptance test was performed. The method references and memory registry supplied review discipline, not current closure evidence.

Rat25 and Rat21 establish accepted status despite frozen “proposed” headers. Rat25 §1 also governs retained-parent references to earlier core/D2 versions. An author’s change history, a previous reviewer’s verdict and a planned test are not used as proof that a product works.

## 1. Serious Challenges

**No new SERIOUS CHALLENGE to the bounded accepted contract is established by this ledger.**

That does **not** support universal findings closure. Seven identifiers remain open below. Four concern explicitly unfinished semantic/integration scope, two lack a sufficient whole-finding disposition in the bound evidence, and one is an unreconciled acceptance-oracle qualification. The core already identifies unfinished scope; its existence alone is not a newly discovered contradiction.

In particular:

- D1’s target-directed bearing and root-witness repairs resolve concrete counterexamples without completing every type-specific propagation or terminal-warrant obligation.
- Accepted disclosure choices resolve some historical requirements by changing the promised boundary. They are identified as owner decisions or supersessions, not technical elimination of the old risk.
- C §18.2’s reconciliation list is not a closure oracle in either direction. Several precise inherited trajectories now have operative answers even though their identifiers remain listed there.
- This record does not pass Gate 0, qualify an implementation, ratify deferred packages or change accepted authority.

## 2. Findings ledger

**Counting and interpretation.** There is one row per distinct finding identifier, including inherited identifiers carried by the bound reviews. Repeated citations are not additional findings. Sources follow the request’s order; inherited families follow their substantive source ledgers. Compound findings such as R-19 a–m, F62-06 a–e and R615-01 retain one identifier and one status.

**Closed** means the quoted operative contract resolves the finding’s applicable documentary defect. It does not mean its implementation tests ran. **Not applicable** preserves work outside the accepted package; it does not pass the excluded source. For every non-closed row, the consequence and responsible owner are stated.

### 2.1 Proposal review and its transferred findings

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC-TE01 | P §1 | Freshness and circularity are insufficiently defined for standing. | **closed** — D1 §6.1 Definition 6.0 fixes effectiveness; well-foundedness says “never through their projected standing”; Definition 6.2 says “a support cycle with no exit roots nothing.” |
| SC-TE02 | P §1 | Sealed attribution can leak through the agent/oversight architecture. | **closed** — A §7.8 excludes agent-principal sessions and says “An agent review chair's model never receives a sealed identity in its inputs.” Its sealed area is outside ordinary scope permissions. The separately accepted appointment inference is ledgered under SC64-02. |
| SC-TE03 | P §1 | Screening cannot guarantee omission-free dissent. | **closed** — C §10.5.1 makes mandatory lists deterministic and paginated: “Archive filtering, budgets and synthesis never remove an entry.” D1 F-7a adds access-based coverage rather than an omission oracle. |
| SC-TE04 | P §1 | Anonymous objection, invalidity and decision refusal are conflated. | **closed** — A §7.8: “An anonymous objection marks routes challenged like any objection”; “no decision is refused because of the objection.” Attributed judgments own assessed results. |
| SC-TE05 | P §1 | Joint signatures and policy results lack exact revision binding. | **closed** — D1 F-11: “A signature binds one exact decision revision.” C §6.9 distinguishes awaiting signatures from complete validated decisions and binds policy evidence to the revision. |
| TE-R01 | P §2 | Judgment applicability lacks a complete currentness contract. | **closed** — D1 §6.1 Definition 6.0 requires current target/evidence, validity, registered ruleset and no pending obligation; “activity elsewhere in the scope does not affect effectiveness.” |
| TE-R02 | P §2 | True attribution and anonymous operational records lack a separate trust boundary. | **closed** — A §7.8: “The sealed per-pseudonym area is a record class outside scope permissions, not a scope.” It excludes scope-management, export and administrator access paths. |
| TE-R03 | P §2 | A prose overview can omit relevant dissent. | **closed** — C §10.5.1: “Archive filtering, budgets and synthesis never remove an entry.” Mandatory lists survive narrative selection and pagination. |
| TE-R04 | P §2 | Anonymous evidence of invalidity needs a non-veto route. | **closed** — A §7.8 separates challenged status from assessed results and says “no decision is refused because of the objection”; anonymous judgments are refused. |
| TE-R05 | P §2 | Decision authority and signatures can drift across revisions. | **closed** — D1 F-11’s “one exact decision revision” and C §6.9’s new revision on policy re-evaluation prevent signature reuse across changed decisions. |
| TE-R06 | P §2 | The proposal silently reduces derivative containment. | **superseded** — D-24’s boundary is operative in C §7.3.5: “direct access control over stored records plus attributable sharing, not derivative containment.” Consequence: default UPMS does not supply the former containment guarantee. Owner: product/security; stricter containment requires separately accepted scope. |
| TE-R07 | P §2 | Capture and blind-context claims exceed observable inputs. | **closed** — C §8.1 calls externally obtained content “outside UPMS's knowledge” and a “declared coverage gap”; §10.6.4 bounds blind attestations to UPMS-controlled context. |
| TE-R08 | P §2 | Archiving can hide counterevidence and dissent. | **closed** — C §12.2: “Mandatory dependence and counterevidence traversal ignores archive state.” Live objections, effective judgments and decision dissent are protected by the liveness predicate. |
| TE-R09 | P §2 | Deletion, history and restore guarantees are incomplete. | **closed** — C §12.4: “Appending a tombstone without removing the text is not erasure”; restore names missing dependencies and stays closed without the latest recovery position. C §11.2 makes reconstruction conditional on surviving inputs. |
| TE-R10 | P §2 | Typed targets and meaning dependencies lack one owner. | **closed** — C §5.5: “no relation carries an editable assessment status of its own.” D1 Definition 5.1 constrains targets; C §9.11 traverses meaning dependencies for impact. |
| TE-R11 | P §2 | Generic standing does not define all type-specific propagation. | **open** — Bearing and root witnesses resolve concrete subcases, but C §18.2 explicitly retains “type-specific propagation beyond §9.9 and D1 §6.1's bearing.” Consequence: no claim of complete propagation for plausibility, adequacy, probability and other kinds. Owner: D1, then D3. |
| TE-R12 | P §2 | Person assessment can reappear through proxy records and rankings. | **closed** — C §9.13 excludes person claims from assessment/ranking inputs and acknowledges “this guard is partly a norm.” D1 F-20 keeps role membership separate from inferred quality. This closes the overclaim, not semantic detection of every proxy. |
| TE-R13 | P §2 | Counts and independence labels can reveal sealed identity. | **owner-decided** — D-79/D-85, operative A §7.8: public pseudonyms/open attribution determine counts and labels, with the disclosed appointment-refusal exception. Consequence: critic count is visible and some relationship inference remains accepted. Owner: product/security; reopen before changing that promise. |
| TE-R14 | P §2 | Chair conflict and appeal failure lack defined outcomes. | **closed** — A §7.8: “If no eligible human can hear an appeal, it stays pending”; a conflicted chair is replaced without losing review-owned sealed attribution. |
| TE-R15 | P §2 | Truth/provenance mechanisms are overstated as security protection. | **closed** — C §7.7 limits them to helping investigate and records partial/out-of-scope threats; A §7.8 expressly accepts operator, front-end and transport residuals. C §7.3.5 promises “direct access control” rather than semantic containment. |
| TE-R16 | P §2 | Indefinite retention has no finite resource boundary. | **closed** — C §8.6: new nonessential capture is “refused before acknowledgement, never accepted and dropped.” R R10–R13 adds tiers, deletion units, purge scheduling and backpressure. |
| TE-R17 | P §2 | Capability transfer leaves scientific and integration obligations undisposed. | **open** — C §18.2 retains terminal-warrant scope and the SSDS vocabulary; D1 §15 retains upstream limits. Consequence: no blanket transfer closure. Owners: D1 and SCIRE/SSDS integration, with D3 carrying the boundaries. |
| TE-R18 | P §2 | Delivery sequencing can expose incomplete theory/anonymity behavior. | **closed** — C §16 puts inquiry and impact obligations in Slice 2 and separately gates anonymous review; A §7.8: “Until Slice 3 qualifies this contract, anonymity is unavailable.” |
| TE-R19 | P §2 | Evaluation lacks decision-relevant comparisons and cost evidence. | **closed** — C §15.2 requires “Every applicable scenario of the bound core and annex inventories” before same-slice comparison; E1–E5 retain baselines, dissent/replay, exclusion and effort measures. These are required experiments, not results. |
| TE-R20 | P §2 | Historical reconstruction promises exceed retained evidence. | **closed** — C §11.2 makes exact reconstruction possible only while referenced revisions, fragments and transforms survive; deletion makes it “explicitly unavailable.” D1 F-31 pins historical projection semantics. |
| SC-41 | P §6 | A disputed resolution can disappear from consequential views. | **closed** — D1 F-4 reopens dispute state; Definition 2.5 says a dispute “applies through that resolution.” F-7 uses the same open-in-view rule. Front-end permission consequences remain outside UPMS. |
| SC-42 | P §6 | Hidden objections defeat unqualified complete-dissent claims. | **closed** — For the accepted default, D1 F-7a uniformly states “objections you cannot read may apply”; C §5.11 computes it from possible homes/access, not hidden existence. A §7.8 explicitly returns mixed attacks for resubmission. This does not close the deferred strict-profile rule. |
| SC-43 | P §6 | Unknown lineage is incompatible with the former containment promise. | **superseded** — D-24 and C §7.3.5 reduce that promise; C §5.5 still says missing provenance is “never proof of independence.” Consequence: no global containment or clean-input certification. Owners: product/security and provenance. |
| V4-08 | P §6 | Unknown external input is treated as an affirmative empty set. | **closed** — C §8.1 declares external-input gaps; D1 F-19: “Missing provenance never establishes independence.” Unknown remains unknown. |
| V4-09 | P §6 | Strict and blind exclusion need two-sided over-restriction evaluation. | **owner-decided** — D-27 defers the strict profile (C §7.9); C §15.2 E3 retains exclusion-cost evaluation. Consequence: neither strict containment nor acceptable blind over-exclusion is empirically established. Owners: product/security and evaluation. |
| V4-16 | P §6 | A merged store can still duplicate semantic authority. | **closed** — C §5.5: “no relation carries an editable assessment status of its own”; D1 §6.1 owns standing and C §4.4 leaves decision permission to SCIRE. |
| V4-17 | P §6 | UPMS cannot manufacture SSDS receiving authority. | **closed** — C §9.14: “UPMS references it and never re-authors it.” Foreign qualification remains attributed and bounded to its source. |
| V4-04 | P §6; Q64 §4.6 | Mandatory decision basis versus optional source review needs a front-end contract. | **not applicable** — C §4.4 assigns process policy to SCIRE. Consequence: storage of a basis is not proof of objection handling; the SCIRE specification remains required before its gate. Owner: SCIRE. |
| V4-05 | P §6; Q64 §4.6 | Consequential-use coverage and exemptions are unspecified. | **not applicable** — These are front-end policy decisions under C §4.4. Consequence: accepted UPMS does not certify all consequential reliance. Owner: SCIRE/product. |
| V4-06 | P §6; Q64 §4.6 | Bounded applicability omits necessary cited prerequisites. | **closed** — D1 F-6 includes assessment-basis “`renders` link and tool check” endpoints and historical sharing/binding closure. Coverage limits remain explicit rather than semantic completeness claims. |
| V4-10 | P §6; Q64 §4.6 | Processing extent is mistaken for extraction recall. | **closed** — D1 §16.1 F-43: “Processing extent … is not extraction recall.” R R4 reports capture, execution, processing and interpretation separately. |
| V4-11 | P §6; Q64 §4.6 | Informal external reliance lies outside mediation. | **closed** — C §8.1 identifies externally obtained content as “outside UPMS's knowledge”; §11.1 bounds attestations to UPMS assembly and processing. No external reliance guarantee survives. |
| V4-14 | P §6; Q64 §4.6 | Materiality, overlap and decision permission need policy ownership. | **not applicable** — C §4.4: “The core never evaluates whether a decision is permitted, whether an objection is material”. Consequence: the front end must define and qualify these rules. Owner: SCIRE. |
| V4-19 | P §6; Q64 §4.6 | Evaluation omits human effort, blocks and overrides. | **closed** — C §15.2 E4 includes effort, blocks and overrides, with frozen comparisons. The operative evaluation requirement exists; no cost-benefit result is asserted. |
| V4-07 | P §6; Q64 §4.6 | Review obligations need attributed closure and traveling qualifications. | **closed** — D1 F-34 permits closure “only through an attributed reassessment”; C §9.11 binds causes and affected revisions, including new adverse inputs. |
| V4-12 | P §6; Q64 §4.6 | Transfer loses conditioned status, uninstrumented labels, de-attribution and terminal-warrant meaning. | **open** — The first three have operative repairs; C §18.2 still names “V4-12 (iv), where an argument may stop.” D-100 defines finite root mechanics, not every domain’s warranted terminal. Consequence: no whole-finding closure. Owner: D1. |
| V4-13 | P §6; Q64 §4.6 | A historical SSDS snapshot is presented as current qualification. | **closed** — D1 F-18 requires “as of the snapshot; later changes unknown”; C §9.14 preserves external authority. |
| V4-15 | P §6; Q64 §4.6 | The versioned SSDS exchange vocabulary is absent. | **open** — C §18.2 explicitly retains “the versioned exchange vocabulary with SSDS.” Consequence: no accepted mapping proves null/failed/unknown execution distinctions across systems. Owners: UPMS D1/D3 and SSDS integration. |
| V4-18 | P §6; Q64 §4.6 | The old source-owner disclosure manifest silently disappears. | **superseded** — D-24; C §11.1 retires runtime invocation manifests while retaining UPMS processing/release records. Consequence: no first-product obligation to reconstruct the former runtime-wide manifest. Owner: product/security; new mediation scope would reopen it. |
| V4-20 | P §6; Q64 §4.6 | Signatures, retention revocation and history limits need explicit disposition. | **closed** — D1 F-11 binds “one exact decision revision”; C §12.3 applies erasure obligations to authored copies; C §11.2 makes lost reconstruction “explicitly unavailable.” The former containment guarantee is not reinstated. |

### 2.2 Candidate 6.4: new findings

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC64-01 | Q64 §1 | Tool-check/rendering objections challenge routes but miss decision applicability. | **closed** — D1 F-6 includes every cited “`renders` link and tool check” from effective assessment bases in the footprint; the same footprint feeds standing and decision applicability. |
| SC64-02 | Q64 §1 | Conflict-based appointment outcomes reveal sealed relationships. | **owner-decided** — D-79, operative A §7.8: “This refusal may depend on sealed attribution, and it is the only released fact that may.” Consequence: the singleton-relationship inference remains possible and must be disclosed before submission. Owner: product/security. |
| SC64-03 | Q64 §1 | Creation-time homing does not maintain audience coverage. | **closed** — C §5.11 and D1 F-7a use access to every possible home, including own-record reads, to emit “objections you cannot read may apply” independently of hidden objection existence. They no longer promise universal visibility. |
| R64-01 | Q64 §3 | Usable adverse or neutral evidence is misclassified as support. | **closed** — D1 §6.1: “A usable adverse or neutral route is reported as a usable route of its own kind and never as support”; F-28 requires supporting bearing. |
| R64-02 | Q64 §3 | A favorable compatibility judgment can override concurrent disagreement. | **closed** — D1 §6.1 requires no effective opposing comparability judgment; disagreement renders “compatibility disputed” and “neither is chosen, by recency, count or order.” |
| R64-03 | Q64 §3 | Withdrawn basis records lack a recording-versus-reliance boundary. | **closed** — D1 F-3b and C §6.9 preserve historical recording with “cites a withdrawn record”; only a complete validated decision can make a position current. |
| R64-04 | Q64 §3 | Recovery lacks payload erasure, dependency closure and outage rules. | **closed** — C §12.4 requires erasure from both log copies, identifies missing render dependencies, and says outage commits are not acknowledged on the canonical store alone. “Appending a tombstone without removing the text is not erasure.” |
| R64-05 | Q64 §3 | T98 wrongly invalidates scientific standing on unrelated epoch advance. | **closed** — C §15.1 T98: “an unrelated scope-epoch advance changes nothing”; D1 Definition 6.0 supplies the scientific currentness rule. |
| R64-06 | Q64 §3 | The domain determination names an obsolete D1 parent. | **closed** — C §1.4 names D1 1.20; Rat25 §1 says “D1 1.20 stays accepted-current” and governs retained-reference interpretation. |

### 2.3 Candidate 6.4: inherited 6.1 findings

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC-R1 | Q64 §4.2 | A minor revision can launder unresolved objections. | **closed** — D1 F-3a: “Carrying and rebinding add a binding and remove none.” C §6.10 preserves target history. |
| SC-R2 | Q64 §4.2 | Scientific judgment effectiveness is undefined. | **closed** — D1 §6.1 Definition 6.0 gives seven conditions and says “activity elsewhere in the scope does not affect effectiveness.” |
| SC-R3 | Q64 §4.2 | Anonymous work leaks through ordinary agent/operational paths. | **closed** — A §7.8 makes the anonymous role “a distinct session type”; its operational area is “outside scope permissions, not a scope,” and persistent agent-principal submission is refused. The appointment exception is separately owner-decided. |
| R-01 | Q64 §4.2 | Applicability omits route endpoints. | **closed** — D1 F-6’s footprint includes premises, conditions and effective assessment-basis “`renders` link and tool check” endpoints. |
| R-02 | Q64 §4.2 | A converse step or conflicting assessment destroys a valid independent route. | **closed** — D1 §6.1: “One root witness avoiding `κ` keeps a premise from being circular”; concurrent positive/negative assessments instead produce disputed status. |
| R-03 | Q64 §4.2 | Historical standing is recomputed using present semantics. | **closed** — D1 F-31 and C §9.9 bind historical projection versions; C §11.2 makes unavailable reconstruction “explicitly unavailable.” |
| R-04 | Q64 §4.2 | An objection becomes a core procedural veto. | **closed** — C §6.9: “The core never refuses because an objection exists or arrived”; the late delta is derived. |
| R-05 | Q64 §4.2 | Incomplete signatures can make a decision current. | **closed** — C §6.9: “Only a complete `validated` decision can make a position current for its purpose.” |
| R-06 | Q64 §4.2 | A manager can substitute the policy owner and reuse authority. | **closed** — C §6.9 requires “an attestation from the outgoing owner” or recorded administrator fallback; re-evaluation creates a new revision. |
| R-07 | Q64 §4.2 | Uninstrumented sole backing incorrectly causes core refusal. | **closed** — D1 F-17 and C §6.9 require the uninstrumented-backing label; C §4.4 says the core never evaluates whether a decision is permitted. |
| R-08 | Q64 §4.2 | The applicable set or late delta is an editable signed field. | **closed** — C §15.1 T100 requires late objections to “change neither the decision revision nor any signature”; C §6.9 derives the delta from history. |
| R-09 | Q64 §4.2 | Critic-side conflict checking is an identity oracle. | **owner-decided** — D-79 and A §7.8 explicitly disclose the secret-dependent refusal. Consequence: generic wording does not eliminate inference; this residual is accepted. Owner: product/security. |
| R-10 | Q64 §4.2 | Chair appointment lacks a bounded authority path. | **closed** — A §7.8: “Only the front end that opened the review holds `manage`”; A T88 refuses appointment by another front end and displays appointer/chair. |
| R-11 | Q64 §4.2 | Anonymous quota behavior identifies the principal. | **closed** — A §7.8 charges “per pseudonym, never on the sealed principal's own limits.” |
| R-12 | Q64 §4.2 | Renderer discretion can reveal sensitive review metadata. | **closed** — A §11.5 enumerates participant fields and states: “No other field of these records is shown.” |
| R-13 | Q64 §4.2 | Decisions/resolutions can disappear without markers. | **closed** — C §12.3 allows complete marker-free removal only for a record “that is neither a decision nor a resolution,” also requiring no live dependents. |
| R-14 | Q64 §4.2 | Restore can lose restrictions and dissent. | **closed** — C §12.4 includes “every restrictive or sealing control” and dissent in the synchronous recovery log; restore applies it before serving and exposes missing dependencies. |
| R-15 | Q64 §4.2 | De-attribution removes accountability identities. | **closed** — C §12.3: “Accountability renderings are exempt”; deciders, signers, resolvers, administrators and chairs remain named. |
| R-16 | Q64 §4.2 | Deletion previews reveal hidden dependent existence. | **closed** — C §12.3 uniformly says “records you cannot see may depend on this,” whether or not any do. |
| R-17 | Q64 §4.2 | Author search becomes a person-quality ranking. | **closed** — D1 §7.2 F-39 and C §9.13 exclude assessment values from author search; role membership is “not inferred quality” under F-20. |
| R-18 | Q64 §4.2 | A self-declared person tag is presented as complete enforcement. | **closed** — C §9.13 explicitly says “this guard is partly a norm”; unmarked person claims rely on fallible checks rather than a guaranteed classifier. |
| R-19 | Q64 §4.2 | Thirteen wording/contract subitems require individual reconciliation. | **open** — The bound inherited row summarizes a–m without preserving all individual obligations; D-39 disposes of the judgment-on-judgment subitem, but aggregate “repaired” history is insufficient proof for the whole identifier. Consequence: whole-finding closure is not established here. Owners: D3 documentation/review, routing semantic subitems upstream. |
| R-20 | Q64 §4.2 | Simplification recommendations are only partly adopted. | **open** — C §9.10 removes `judgment_basis[]` and A removes persistent assisting agents, but Q64 preserves “no blanket closure”; no accepted disposition settles the entire residual recommendation set. Consequence: retain documentary/design debt rather than infer completeness. Owner: D3/product. |

### 2.4 Candidate 6.4: inherited 6.2 findings

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| S62-1 | Q64 §4.3 | Withdrawing a target automatically settles its objection. | **closed** — D1 F-3b preserves unresolved objections; C §12.3 shows an author-deleted record “with its unresolved objections.” |
| S62-2 | Q64 §4.3 | Published and operational anonymous records share unsafe homing. | **closed** — A §7.8 separates published review records from operational records in the “sealed per-pseudonym area.” |
| S62-3 | Q64 §4.3 | A valid inference can appear sound with unestablished premises. | **closed** — D1 §6.1 explicitly reports “premises not established”; assessed-sound requires “every premise is established.” |
| F62-01 | Q64 §4.3 | One assessor can supersede another’s judgment. | **closed** — D1 Definition 6.0: “only `J`'s own assessor can supersede it”; other assessors’ heads coexist. |
| F62-02 | Q64 §4.3 | Anonymous sessions can submit judgments. | **closed** — A §7.8: “It never submits a judgment”; `submit_sealed` refuses judgments. |
| F62-03 | Q64 §4.3 | Compatibility lacks a computable, disagreement-aware rule. | **closed** — D1 §6.1 requires identical condition identity or an effective unopposed comparability judgment; disagreement is “compatibility disputed.” |
| F62-04 | Q64 §4.3 | Cross-scope premise judgments cannot be used coherently. | **closed** — D1 §6.1 counts the premise-home judgment when both scopes “register the same ruleset identity”; otherwise it reports another ruleset. |
| F62-05 | Q64 §4.3 | `supersedes` bypasses objection carrying. | **closed** — C §5.5 treats a replacement as a revision “when it keeps its conclusion, or its observation and targets.” |
| F62-06 | Q64 §4.3 | Validity defaults, ruleset versions, exposure and applicability endpoints are underspecified. | **closed** — D1 Definition 6.0 makes validity “unbounded unless `J` states one,” defines version continuation and records prior exposure; F-6 supplies endpoints. These operative owners cover the carried a–e defects. |
| F62-07 | Q64 §4.3 | The recovery log cannot promise zero loss without off-site acknowledgement. | **closed** — C §12.4 requires a “synchronous off-site copy”; log-writing commits wait/fail during outage and are not acknowledged canonical-only. |
| F62-08 | Q64 §4.3 | Late objections mutate signed decision content. | **closed** — C §15.1 T100: late objections “change neither the decision revision nor any signature”; C §6.9 derives their display. |
| F62-09 | Q64 §4.3 | Policy-owner handover strands or silently validates pending signatures. | **closed** — C §6.9: “The change names every decision of the scope still awaiting signatures”; the incoming owner re-evaluates each as a new revision. |
| F62-10 | Q64 §4.3 | Front-end registration authority is implicit. | **closed** — C §6.9: “Registering a front-end principal is an operator act,” recorded and displayed with validated decisions. |
| F62-11 | Q64 §4.3 | Conflict refusal leaks the sealed reason or relationship. | **owner-decided** — D-79/A §7.8 removes reason-class disclosure but explicitly accepts outcome inference. Consequence: do not claim identity noninterference for appointment refusal. Owner: product/security. |
| F62-12 | Q64 §4.3 | Front-end/transport trust and logging are omitted from sealing. | **closed** — A §7.8 names both in the trusted computing base and requires operational/transport logs to record “the pseudonym or nothing, never the principal.” |
| F62-13 | Q64 §4.3 | Closed reviews leave sealed-authored obligations without a safe assignee. | **closed** — A §7.8: “every pending and later obligation” goes to review-scope curators when the review closes, uniformly for all sealed authors. |
| F62-14 | Q64 §4.3 | Blind omission reports expose sealed ancestry. | **closed** — A §7.8 treats “every sealed record of a review as derived from every excluded lineage”; the uniform omission count does not depend on actual sealed ancestry. |
| F62-15 | Q64 §4.3 | Signing, persistent assistants and review grants unseal operational identity. | **closed** — A §7.8 says operational records “stay sealed after signing,” refuses persistent agent-principal assistance, and gives `manage` only to the opening front end. |
| F62-16 | Q64 §4.3 | Effective judgments can be archived/deleted without standing visibility. | **closed** — C §12.2 makes “an effective judgment” live; §12.3 preserves markers for deletion of standing-bearing records. |
| F62-17 | Q64 §4.3 | Recovery markers/reasons retain erased payload. | **closed** — C §12.4: “A marker's free-text reason lives only in the canonical store, never in the recovery log”; objection grounds and resolution bases must also be erased from both log copies. |
| F62-18 | Q64 §4.3 | Acceptance scenarios retain superseded contracts. | **closed** — C §15.1 T100 now separates awaiting signatures and derived deltas; A T86/T105 enforce sealed storage and temporary assistance; C §12.3 supplies the uniform preview and C §6.9 the non-veto rule. The specifically carried stale oracles have operative replacements. |

### 2.5 Candidate 6.4: mathematics findings and accepted hooks

“Not applicable” below means the complete mathematics behavior belongs to the separately reviewed package. It does not erase the finding there.

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SM-1 | Q64 §4.4 | Tool divergence and prerequisite objections fail to reach impact/applicability. | **closed** — D1 F-32 includes divergence; F-6 includes cited “`renders` link and tool check” endpoints. C §9.11 implements the impact owner. Asynchronous enforcement still needs qualification. |
| SM-2 | Q64 §4.4 | Model relations and assumptions disappear from carried conditions. | **closed** — D1 §6.1: “A carried condition is never shown as established, and never silently dropped.” C §5.5 computes them per conclusion. |
| SM-3 | Q64 §4.4 | Hypothesis discharge is not path-specific. | **closed** — D1 §6.1 says a hypothesis on a bypassing branch “stays a carried condition”; C §5.5 computes discharge by reachability in the owning derivation. |
| SM-4 | Q64 §4.4 | Inspection and mandatory-brief semantics are insufficient. | **not applicable** — C §4.3 repairs the human-inspection hook, but mandatory-brief behavior belongs to the excluded mathematics package. Consequence: no full mathematics disposition. Owners: mathematics D1/D3. |
| FM-R01 | Q64 §4.4 | Numerical-check/use-history semantics need definition. | **not applicable** — Excluded mathematics method/contract. Consequence: unqualified here. Owners: mathematics D1/D2. |
| FM-R02 | Q64 §4.4 | Inspection designation intervals and scope lifecycle need review. | **not applicable** — Full lifecycle lies outside the accepted annex pair. Consequence: no interval/lifecycle closure. Owner: mathematics D3. |
| FM-R03 | Q64 §4.4 | Derivation verification, premises and conditions are conflated. | **not applicable** — The complete mathematics verification contract is excluded. Consequence: core hooks do not qualify it. Owners: mathematics D1/D3. |
| FM-R04 | Q64 §4.4 | Expression context and conventions are incomplete. | **not applicable** — Excluded mathematics formulation. Consequence: no accepted expression-context adequacy claim. Owner: mathematics D1. |
| FM-R05 | Q64 §4.4 | Numerical disagreement needs an accepted method. | **not applicable** — D2 here governs retrieval only. Consequence: no numerical-disagreement method is qualified. Owner: mathematics D2. |
| FM-R06 | Q64 §4.4 | Mathematical assumptions and validity limits need review. | **not applicable** — Excluded mathematics D1. Consequence: limits remain its obligation. Owner: mathematics D1. |
| FM-R07 | Q64 §4.4 | Mathematics parent identities may be stale. | **not applicable** — Current core/parent binding is checked, but the mathematics D1 text was not part of the accepted package. Consequence: its own identity reconciliation remains separate. Owner: mathematics D1/D3. |
| FM-R08 | Q64 §4.4 | `faithful_under` is used with inappropriate meaning. | **not applicable** — Full mathematics records are excluded. Consequence: no source-package closure inferred from core fidelity hooks. Owner: mathematics D1/D3. |
| FM-R09 | Q64 §4.4 | Statement kinds and modalities have invalid combinations. | **not applicable** — Excluded mathematical statement contract. Consequence: combinations remain unqualified here. Owner: mathematics D1. |
| FM-R10 | Q64 §4.4 | The brief’s subject is unclear. | **not applicable** — Brief semantics are excluded. Consequence: no brief-subject closure. Owner: mathematics D3. |
| FM-R11 | Q64 §4.4 | Synthesis ordering can distort verification/inspection. | **not applicable** — Excluded mathematics workflow. Consequence: ordering still needs its own review. Owner: mathematics D3. |
| FM-R12 | Q64 §4.4 | Project roles are mistaken for competence or quality. | **closed** — D1 F-20 records roles as membership, not inferred quality; C §9.13 prohibits person ranking. The operative guard remains explicitly “partly a norm.” |
| FM-R13 | Q64 §4.4 | Tool/rendering objections are accepted but not propagated to decisions. | **closed** — D1 F-6 includes effective-assessment “`renders` link and tool check” prerequisites, closing the core applicability hook. |
| FM-R14 | Q64 §4.4 | Inquiry rulesets omit fidelity/inspection constraints. | **closed** — C §7.6’s inquiry ruleset covers those assessment kinds; §4.3 requires “an `inspection` judgment only from a human principal” and records fidelity authorship. |
| FM-R15 | Q64 §4.4 | Typed mathematical operations and human-only inspection lack core guards. | **closed** — C §4.3 enumerates the typed operations and requires “an `inspection` judgment only from a human principal.” This closes the core hook, not the complete mathematics lifecycle. |
| FM-R16 | Q64 §4.4 | Derivation structure permits ambiguous ownership or cycles. | **closed** — C §5.5: “A step belongs to at most one derivation”; C §4.3 applies structural validation. D1 §6.1 separately requires assessed-valid witness steps, so structural validity is not scientific validity. |
| FM-R17 | Q64 §4.4 | The number and ownership of added record kinds are inconsistent. | **closed** — C §5 states “exactly four typed records”: expressions, symbol contexts, derivations and inspection scopes; models are a symbol-context kind. |
| FM-R18 | Q64 §4.4 | Tool checks/renderings are misused as evidence relations. | **not applicable** — Full mathematical recording semantics are excluded; accepted F-6 only supplies the dependency hook. Consequence: no full recording-path closure. Owner: mathematics D1/D3. |
| FM-R19 | Q64 §4.4 | Binding/rendering meanings and impact ownership are unclear. | **closed** — C §5.5 puts bindings in the Meaning family as “an authored interpretation until confirmed or adopted”; C §9.11 traverses meaning dependencies. Full mathematics confirmation UX remains separate. |
| FM-R20 | Q64 §4.4 | Self-assessment labels and mandatory inspection membership are incomplete. | **not applicable** — Core authorship fields do not settle the mathematics workflow. Consequence: no membership/self-assessment qualification. Owner: mathematics D3. |
| FM-R21 | Q64 §4.4 | Mathematical acceptance tests are incomplete or unexecuted. | **not applicable** — The TM suite is outside this package. Consequence: core T116/T117 do not qualify it. Owners: mathematics D3/D4/evaluation. |
| FM-R22 | Q64 §4.4 | Tool identity needs an exact versus description-only distinction. | **not applicable** — Complete mathematics tool-record contract is excluded. Consequence: no tool reproducibility claim. Owner: mathematics D3. |
| FM-R23 | Q64 §4.4 | Tool registration authority is unspecified. | **closed** — C §4.3 makes `register_tool` an operator act, “recorded as a control and shown wherever a tool check of that tool appears.” |
| FM-R24 | Q64 §4.4 | Parsing/dimensional screening needs disposition and qualification. | **not applicable** — D-76’s deferred mathematics choice is not an accepted retrieval/core capability. Consequence: no parsing or dimensional-screening qualification. Owners: mathematics D2/D3. |
| FM-R25 | Q64 §4.4 | Parses and screening cues are omitted from purge surfaces. | **closed** — C §12.3 explicitly includes “parses and screening cues” among representations withheld and purged/regenerated. |
| FM-R26 | Q64 §4.4 | SCIRE mathematics extension bindings need reconciliation. | **not applicable** — External extension excluded. Consequence: no interoperability closure. Owner: SCIRE/mathematics integration. |
| FM-R27 | Q64 §4.4 | SCIRE mathematics role-table behavior is unreviewed. | **not applicable** — Front-end package excluded. Consequence: recorded choices do not qualify role behavior. Owner: SCIRE. |
| FM-R28 | Q64 §4.4 | Seeded-error study design and analysis are absent. | **not applicable** — Mathematics evaluation excluded. Consequence: no efficacy result. Owners: mathematics D2/evaluation. |
| FM-R29 | Q64 §4.4 | Mathematical qualification and travel rules need review. | **not applicable** — Excluded SCIRE/mathematics contract. Consequence: no qualification transfer is established. Owners: mathematics D1 and SCIRE. |
| FM-R30 | Q64 §4.4 | Script/artifact execution needs a bounded path. | **not applicable** — Excluded execution capability. Consequence: no execution authorization or safety claim. Owner: mathematics D3/D4. |
| FM-R31 | Q64 §4.4 | Brief time estimates need removal or justification. | **not applicable** — Brief product contract excluded. Consequence: no timing claim is accepted here. Owner: mathematics D3/product. |

### 2.6 Candidate 6.4: inherited custody and reconciliation findings

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| U1 | Q64 §4.5 | Restore loses restrictive controls. | **closed** — C §12.4 logs “every restrictive or sealing control” and applies the log before serving or new derivation. |
| U2 | Q64 §4.5 | Sealed state and controls restore inconsistently. | **closed** — C §12.4: “the sealed store restores to the same consistent point as the canonical store; otherwise the restore stays closed.” |
| U3 | Q64 §4.5 | Latest acknowledged controls are not durably recoverable. | **closed** — C §12.4 requires a “synchronous off-site copy” and proof of the latest position before reopening. |
| U4 | Q64 §4.5 | Retained metadata can retain erased payload. | **closed** — C §12.4: surviving records hold “identities, kinds, times and reason classes only,” excluding payload, sensitive reasons and plaintext hashes. |
| U5 | Q64 §4.5 | Input manifests omit provenance-critical fields. | **closed** — C §5.4 records processor, input revisions/classes/tags, versions, exclusions, policy, snapshot and coverage; “It is committed before submission.” |
| U6 | Q64 §4.5 | Endorsements survive revocation or changed authority. | **closed** — C §7.5: “Runtime resolution checks current endorser authority and revocation.” C §13 treats unknown revocation as not endorsed. |
| U7 | Q64 §4.5 | Administrator mode creates lasting self-access. | **closed** — C §7.3.6 bounds the mode; §15.1 T51 refuses self-grants, self-oversight and sharing personal records into an administrator-readable scope. |
| U8 | Q64 §4.5 | Preview counts reveal unseen dependents. | **closed** — C §12.3 uses the invariant sentence “records you cannot see may depend on this.” |
| U9 | Q64 §4.5 | Derived representations shed input restrictions. | **closed** — C §7.4 applies the union of input restriction tags to UPMS-derived representations; §12.3 includes all such representations in deletion propagation. |
| U10 | Q64 §4.5 | Bounded traversal silently permits unsafe commit/use. | **closed** — C §13: “nothing beyond it is reported as sound or absent”; C §5.5 says a timeout is “never proof of independence.” Unsafe validation cannot be bypassed. |
| U11 | Q64 §4.5 | Scope deletion or curation erases access accountability. | **closed** — C §11.4: access records are deleted “never by a scope deletion, a transfer, a descendant purge or `curate`.” |
| U12 | Q64 §4.5 | Redaction cannot request erasure of authored copies. | **closed** — C §12.5: “A requester may mark a redaction as an erasure”; authored quotations then get §12.3 deletion obligations. |
| M1 | Q64 §4.5 | Whole-event deletion omits redaction replacements. | **closed** — C §12.5 includes “every revision, redaction replacements included” in discovery and treats a replacement as part of its event. |
| M2 | Q64 §4.5 | Unknown dependency coverage or independent sources permits false erasure completion. | **closed** — C §12.4 says unknown coverage “prevents an unqualified completion claim”; independent sources survive and require subject discovery. |
| M3 | Q64 §4.5 | Purge controllers gain unnecessary content access. | **closed** — C §12.4: “The purge controller reads only what cleanup needs,” neither recall nor model processing. |
| M4 | Q64 §4.5 | Backups become an uncontrolled retrieval path. | **closed** — C §12.4: “The backup service never serves retrieval”; restore access is protected and audited. |
| M5 | Q64 §4.5 | Sensitive links remain after their last dependency disappears. | **closed** — C §12.4: “Once no descendant remains, sensitive links and labels are stripped”; opaque links remain protected metadata. |
| M6 | Q64 §4.5 | Missed purge deadlines are reported as success. | **closed** — C §12.4 defines `purge_failed` when cleanup “failed or missed the live-surface target”; barriers remain. |
| M7 | Q64 §4.5 | Storage exhaustion consumes restrictive-control capacity. | **closed** — C §13 reserves capacity for “barriers, purges and every restrictive control”; §14.2 includes recovery-log space. |
| M8 | Q64 §4.5 | Provider submission can precede manifest durability. | **closed** — C §13: “Input manifest commit fails” requires “No provider submission.” |
| M9 | Q64 §4.5 | The repaired default ruleset lacks a positive admission case. | **closed** — C §15.1 T43: “The default ruleset with a valid fidelity endorsement admits the attributed statement.” Scientific judgments separately follow Definition 6.0. |
| X1 | Q64 §4.5 | Own-record and oversight entitlements disappeared. | **closed** — C §7.3.4 and §15 AC1 retain those entitlements; C T128 expressly exercises an “own-record entitlement” after scope access is lost. |
| X2 | Q64 §4.5 | The old runtime-wide release fence is described as unchanged. | **superseded** — D-24 and D-48; C §8.2 retains current recipient checks, while D1 Definition 6.0 owns scientific freshness. Consequence: the former runtime/requirement-closure fence is not promised. Owners: product/security and D3. |
| X3 | Q64 §4.5 | Surviving-descendant retention appears to require a specific counter. | **closed** — C §11.2 retains ancestry “while any descendant survives.” This is the required invariant; a particular counter implementation is not required. |
| X4 | Q64 §4.5 | Barrier and purge intermediate-state semantics are missing. | **closed** — C §12.4 defines `serving_blocked`, `purging` and `purge_failed`; “Cancellation or timeout does not lift an established barrier.” |
| X5 | Q64 §4.5 | Mixed-policy splitting and physical-log coverage were lost. | **superseded** — D-24 reduces the old mixed-policy capture obligation. Retained C §12.3 explicitly covers “logs and journals, replicas and managed exports”; §18.1 still requires a concrete inventory. Consequence: old splitting is not promised, and actual WAL/redo/log enumeration remains D4 evidence work. Owners: product/security and infrastructure/D4. |
| X6 | Q64 §4.5 | Assessment improperly changes imported historical source class. | **closed** — C §12.6: “Imported records keep source class X or R”; assessment changes usability/admission, “never their historical source class.” |
| X7 | Q64 §4.5 | Runtime egress rights disappear without a boundary decision. | **superseded** — D-24; C §11.1 says UPMS “no longer seals agent-runtime invocations.” Consequence: only UPMS’s own releases/processing are mediated here. Owner: product/security/D3. |
| X8 | Q64 §4.5 | Shared copies, deletion and retired expiry rules are conflated. | **superseded** — D-24/D-25 retire containment/expiry. C §15.1 T50 requires surviving copies to be found/excluded or their gap reported; §12.3 creates erasure obligations. Consequence: deleting the original does not automatically erase authored copies. Owners: product/security and D3/D4. |
| X9 | Q64 §4.5 | Acceptance ranges omit newly added scenarios. | **closed** — C §15.2 requires “Every applicable scenario of the bound core and annex inventories,” avoiding an obsolete fixed upper number. |
| X10 | Q64 §4.5 | Offboarding reads as independent authorization to erase a personal scope. | **closed** — C §7.3.7 says the scope is “not deleted on a schedule”; transfer is under §7.3.6 and deletion follows an explicit request plus §12.3 rights. |
| SC-61 | Q64 §4.5 | A curator silently removes dissent. | **closed** — C §12.3 requires a “deletion marker” wherever the standing-bearing record would have appeared, with controlled marker-free exceptions. |
| SC-62 | Q64 §4.5 | Anonymous operational metadata identifies the critic. | **closed** — A §7.8 places operational records in the sealed per-pseudonym area and logs “the pseudonym or nothing, never the principal.” |
| V4-01 | Q64 §4.6 | Disputed resolution loses visibility or applicability. | **closed** — D1 Definition 2.5: a dispute “applies through that resolution”; F-4/F-7 retain its open state in applicable views. |
| V4-02 | Q64 §4.6 | Hidden objections defeat a complete-view assertion. | **closed** — D1 F-7a’s uniform “objections you cannot read may apply” and C §5.11 qualify the accepted default. The strict-profile rule remains deferred, not qualified. |
| V4-03 | Q64 §4.6 | Unknown provenance violates the former containment contract. | **superseded** — D-24/C §7.3.5 replace that guarantee; D1 F-19 still forbids positive independence from missing provenance. Consequence: no global clean-lineage claim. Owners: product/security and provenance. |
| C6-4 | Q64 §1, §4 | Hidden applicability was wrongly treated as dissolved. | **closed** — C §5.11 and D1 F-7a supply uniform possible-home coverage; “objections you cannot read may apply” does not disclose whether any hidden objection exists. |
| C6-6 | Q64 §5; Q68 | Premature drafting/authority sequencing needs owner disposition. | **owner-decided** — C §1.3 records the owner’s acknowledgement of the premature draft; Rat21/Rat25 bind current authority separately. Consequence: acknowledgement does not retroactively validate earlier work or pass a gate. Owner: product owner. |

### 2.7 Candidates 6.5–6.11

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC65-01 | Q65 §1 | Applicability loses dissent across time and repeated sharing. | **closed** — D1 F-6 uses interval footprints and says “The closure over originals follows a chain of copies to its first original”; F-3a never removes earlier bindings. |
| SC65-02 | Q65 §1 | Coverage checks fewer endpoints/restrictions than applicability. | **closed** — D1 F-7a and C §5.11 apply the same footprint and possible-home/access boundary; the warning is “objections you cannot read may apply,” independent of hidden contents. |
| R65-01 | Q65 §3 | Bearing lacks a target-arity contract. | **closed** — D1 Definition 5.1: “A relation whose targets do not match its kind is refused when it is recorded.” Binary comparison and singleton kinds are distinguished. |
| R65-02 | Q65 §3 | Registered review homes do not ensure current audience compatibility. | **closed** — C §5.11 rebind guards check current target readers and coverage accounts for own-record access; D1 F-7a explicitly allows qualified partial visibility. |
| R65-03 | Q65 §3 | Operative stubs select obsolete anonymous annexes. | **closed** — C §§7.8 and 11.5 both name `UPMS_Architecture_Manual_Review_Candidate_6_7_Annex_Anonymous_Review.md`; Rat25 binds that exact annex. |
| SC66-01 | Q66 §1 | Coverage omits resolution-dispute branches. | **closed** — D1 Definition 2.5 makes a dispute apply through its resolution; C §5.11 puts resolution/dispute chains in the objection’s home and includes those possible homes in coverage. |
| SC66-02 | Q66 §1 | Carry/rebind semantics fail to preserve historical decisions. | **closed** — D1 F-3a: “Carrying and rebinding add a binding and remove none”; F-6 evaluates historical footprints and target history. |
| R66-01 | Q66 §3 | Late-delta calculation refers to a decision before it exists. | **closed** — C §6.9 defines the baseline from `N(F(B, [e,e]))`, using basis `B` at the policy position rather than a nonexistent decision’s set. |
| R66-02 | Q66 §3 | Comparative-study prerequisites stop at T121. | **closed** — C §15.2 requires “Every applicable scenario of the bound core and annex inventories” before same-slice comparative reporting. |
| SC67-01 | Q67 §1 | Recursive disputes escape the homing construction. | **closed** — C §5.11 requires resolutions and disputes to “all live in the objection's own home scope `h`”; recursion adds no new uncontrolled home. |
| SC67-02 | Q67 §1 | Independent refutation is mislabeled independent confirmation. | **closed** — D1 §5.2 Definition 5.3 restricts confirmation to `entails`/`prediction-succeeded` with positive effective assessment; §6.1 says adverse routes are “never as support.” |
| SC67-03 | Q67 §1 | One resolution settles unassessed target bindings scientifically. | **closed** — D1 Definition 2.5 separates global workflow closure from settlement at the assessed target. C T129 keeps K1 open while omitting settled O from K2’s active projection. |
| R67-01 | Q67 §3 | D-92’s existence policy is misread as universal visibility. | **closed** — D1 F-7a still warns “objections you cannot read may apply”; C §5.11 preserves access filtering despite not promising confidential existence. |
| SC68-01 | Q68 §1 | Open-in-view status is undefined for recursively added disputes. | **closed** — D1 Definition 2.5 says a dispute “applies through that resolution”; its single open-in-view test governs the recursive case. |
| SC68-02 | Q68 §1 | A resolution of another binding escapes the original home. | **closed** — C §5.11: resolutions/disputes “all live in the objection's own home scope `h`,” regardless of the binding assessed. |
| SC68-03 | Q68 §1 | Missing provenance can establish an independent test. | **closed** — D1 F-19: “Missing provenance never establishes independence”; Definition 5.3 requires the relevant provenance and known coverage. |
| R68-01 | Q68 §3 | Identity-only late deltas hide new applicability of an existing objection. | **owner-decided** — D-95, C §18.2: “The late-objection delta compares objection identities.” Consequence: it is not a binding-change notification; applicability/target history must be read separately. Owners: product/D1/D3. |
| SC69-01 | Q69 §1 | F-7 conflicts with resolved cross-target objection display. | **closed** — D1 F-7 omits objections settled for every applicable record but retains their history; C T129 shows the unassessed K1 binding while D2 “no longer lists O.” |
| SC69-02 | Q69 §1 | Global workflow resolution falsely repairs scientific standing everywhere. | **closed** — D1 Definition 2.5 limits scientific settlement to the assessed target; C T129 requires `has-sound-support(K1)` to remain false after assessment only at K2. |
| SC69-03 | Q69 §1 | Resolved/withdrawn disputes never clear disputed state. | **closed** — D1 F-4: “when every such dispute is withdrawn or resolved, it is no longer disputed.” Historical states remain recorded. |
| R69-01 | Q69 §3 | F-28 applies an ill-typed unresolved predicate. | **closed** — D1 F-28 now tests whether an objection “is open in κ's view,” using Definition 2.5. |
| R69-02 | Q69 §3 | Ordinary-home objections cannot be rebound across scopes. | **closed** — C §6.10 permits cross-scope rebinding only when the existing home is admissible for both; otherwise a fresh attributed objection is required. F-3a preserves earlier bindings rather than moving them. |
| R69-03 | Q69 §3 | T128 contradicts homing and own-record entitlements. | **closed** — C T128 expressly gives a reader with an “own-record entitlement” the coverage statement, identically whether the hidden dispute exists. |
| SC610-01 | Q610 §1 | Disputes cannot be settled for the underlying claim. | **closed** — D1 Definition 2.5: a dispute “applies through that resolution”; settlement is assessed at that resolution rather than requiring an impossible direct claim binding. |
| SC610-02 | Q610 §1 | F-7 omits settled objections while T129 requires active display. | **closed** — D1 F-7 says “they stay in `D`'s history”; C T129 now says D2 “no longer lists O,” preserving its resolution in history. |
| R610-01 | Q610 §3 | Old unresolved predicates drop predecessor challenges. | **closed** — D1 F-8, F-28, C §10.5.1 and §12.2 consume the open-in-view rule; C §12.2 expressly protects an objection “open for a record it applies through.” |
| R610-02 | Q610 §3 | Definition 2.5 confuses workflow closure with scientific and decision views. | **closed** — D1 Definition 2.5 distinguishes global workflow closure from per-assessed-target settlement and applies the same view-relative test; C T129 provides the K1/K2 discriminator. |
| R611-01 | Q611 | A claim-level objection is wrongly described as necessarily challenging every route. | **closed** — D1 §6.1 derives route challenge from `N(F({R}, [p, p]))`, while F-28 separately tests claim-view objections. A route and its conclusion therefore have distinct footprints. |

### 2.8 Candidates 6.12–6.17

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC612-01 | Q612 §1 | Nonempty citations manufacture grounded support without roots. | **closed** — D1 Definition 6.2 requires a finite root witness through eligible judgments and valid steps; “a support cycle with no exit roots nothing.” |
| SC612-02 | Q612 §1 | An incompatible terminal judgment conceals actual circular support. | **closed** — D1 §6.1 excludes an “ineligible judgment” from rooting and says “nothing that cannot root a premise clears its dependence on `κ`.” |
| SC612-03 | Q612 §1 | An empty effective-assessment set vacuously makes a route broken. | **closed** — D1 §6.1’s broken branch requires “at least one effective assessment.” Other independent broken causes remain applicable. |
| R612-01 | Q612 §3 | The anonymous annex overstates absence of any refusal. | **closed** — A §7.8 narrowly says “no decision is refused because of the objection”; it expressly permits the objection to keep its target live. |
| SC613-01 | Q613 §1 | An empty-premise inference manufactures an event root. | **owner-decided** — D-100 accepts valid-argument roots, with D1 Definition 6.2’s mandatory label “rooted in a valid argument, not in an event.” Consequence: the old event-only requirement is deliberately broadened, without claiming an event occurred. Owner: D1/product. |
| R613-01 | Q613 §3 | `reaches` omits immediate self-dependence. | **closed** — D1 §6.1 defines reaching to include “when `Y` is `κ`”; a rootless judgment still reaches nothing. |
| R613-02 | Q613 §3 | Stress case 41 overstates the empty-assessment repair. | **closed** — D1 §10.3 case 41 qualifies the conclusion to emptiness alone; §6.1 retains independent broken causes. C T137 uses evidence relations with the stated empty/ineffective assessments. |
| SC614-01 | Q614 §1 | Multi-step witness compatibility prevents hypothesis discharge. | **closed** — D1 §6.1 checks each supporting step against its consumer’s context: “beyond it the hypothesis no longer applies.” Bypass branches still carry the hypothesis. |
| R614-01 | Q614 §3 | Case 36/T135 omit intermediate validity assessments. | **closed** — D1 §10.3 case 36 supplies assessed-valid intermediate steps; Definition 6.2 requires steps “valid for” their consumers. C T135 binds the revised case. |
| SC615-01 | Q615 §1 | T138 rejects a discharge that D1 and T140 permit. | **closed** — C T138: “whether a hypothesis counts is decided by the consuming step's context”; C T140 prevents a discharged hypothesis becoming a condition of the discharged conclusion. |
| R615-01 | Q615 §3 | Inherited scenarios omit circularity and traversal preconditions. | **closed** — C T75 distinguishes cycles reaching the conclusion from external rootless cycles; T135 says a stopped traversal is “not reported assessed-sound.” These repair both carried scenario defects. |

Q616 reports no new identifier beyond SC615-01/R615-01. Q617 introduces no finding identifier. Their prior PASS verdicts are not substituted for the operative checks above.

### 2.9 Candidates 6.18–6.21

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC618-01 | Q618 §2 | Translation can self-reinforce through unconfirmed resolutions. | **closed** — D1 §16.3 F-51: “A resolution never rests on another resolution that its speaker has not confirmed.” Adoption creates a separate claim and does not confirm the original resolution. |
| SC618-02 | Q618 §2 | Pruning cost excludes work needed to establish pruning. | **closed** — D2 §7.1: an absent-term query costs “`W_route + W_delta + W_elig`, never zero.” Routing/pruned-segment inspection is charged. |
| SC618-03 | Q618 §2 | Required declarations have an unbounded capture exception. | **closed** — R R7.2 refuses intentional agent writes missing declarations; capture exceptions are recorded as integration defects with a qualification limit, not silently compliant writes. D1 Definition 16.9 says agents “make declarations with their writes.” |
| F618-01 | Q618 §3.1 | Lexical matching lacks a named representation target. | **closed** — D1 Definition 16.1 names “either the original text or a named rendering revision”; Definition 16.2 forbids reporting inserted rendering words as original-text matches. |
| F618-02 | Q618 §3.2 | Predecessor/tension metadata contradict accepted D1 authority. | **closed** — D1 §0.1 identifies 1.16 as “the accepted predecessor of this revision”; Rat21 binds 1.20 and Rat25 preserves it. |
| F618-03 | Q618 §3.3 | Parameter selection contaminates final held-out evaluation. | **closed** — D2 §5.3 separates development tuning from frozen final evaluation; §10.6 requires independent qualification episodes. Selection does not reuse final outcomes. |
| F618-04 | Q618 §3.4 | Answerability depends on the system’s chosen plan; class requirements are incomplete. | **closed** — D2 §10.1: “Answerability is judged against the request and its one budget, not against the plan.” §10.3 supplies class-specific acceptance obligations. |
| F618-05 | Q618 §3.5 | Scale qualification lacks lifecycle workload and a conditional ladder. | **closed** — D2 §§11, 13 require peak concurrent maintenance/lifecycle workloads; §10.4: “Pilot qualification measures at the pilot envelope only.” Larger claims require their own profile. |
| F618-06 | Q618 §3.6 | Class budgets conflict with pilot caps and count semantics. | **closed** — R R9 uses the smaller applicable class/pilot bound; D2 §6 separates candidate, page and execution counts. D1 F-54 requires “their counting unit” and count qualification. |
| F618-07 | Q618 §3.7 | Delivery omits author renderings and early translation prerequisites. | **closed** — R R17 puts the early deterministic subset and author renderings in the first slice; D1 Definition 16.10 explicitly recognizes “the speaker's own” rendering. |
| F618-08 | Q618 §3.8 | New coverage fields omit capture extent. | **closed** — D1 Definition 16.5 separately requires “what of the source history was captured, and known capture gaps”; R R4 carries capture extent and known gaps. |
| SC619-01 | Q619 §2 | Work, elapsed time and token caps lack a complete comparison. | **closed** — D2 §§2, 7.1–7.3 separate CPU work, predicted elapsed time and token units; §7.2 reports “elapsed-time prediction is unavailable” when it cannot be supplied. Hard caps remain distinct. |
| SC619-02 | Q619 §2 | Answerability and partial-answer rules do not determine evaluation. | **closed** — D2 §10.1 uses one request budget and a jointly reachable reference answer; §10.2 uses overlapping indicators and says “an unknown `k*` never removes a known error.” |
| F619-01 | Q619 §3 | D1 still denies prior accepted authority. | **closed** — D1 §0.1: “Until D1 1.16 was ratified on 5 November 2026, no accepted D1 authority existed”; it identifies 1.16 as the predecessor. |
| F619-02 | Q619 §3 | T168 confuses honest purge failure with successful qualification. | **closed** — R R16.2 T168 says “any miss fails the case” within the qualified envelope; overload separately requires barriers and honest failure reporting. |
| SC620-01 | Q620 §2 | Zero-sample admission fabricates elapsed-time prediction. | **closed** — D2 §7.2 explicitly reports “elapsed-time prediction is unavailable”; the unknown case uses stated hard caps without inventing a predictor. |
| SC620-02 | Q620 §2 | Individually reachable parts need not fit one answer budget. | **closed** — D2 §10.1 uses “the request and its one budget” and defines `k*` by jointly reachable parts, requiring a witness/reason or unknown. |
| SC620-03 | Q620 §2 | Unknown remainder erases a known confident error. | **closed** — D2 §10.2: “an unknown `k*` never removes a known error.” Error and answerability indicators may overlap. |
| F620-01 | Q620 §3 | T167 promises identical execution coverage despite different resource outcomes. | **closed** — R R16.2 T167 conditions comparison on the same resource outcome and distinguishes authorized-content invariance from honest resource-boundary differences. D1 F-46 requires material limits to be stated. |
| F621-01 | Q621 | T148 still lacks T167’s resource-outcome qualification. | **open** — R R16.2 T148 retains the unqualified coverage comparison; T167 contains the narrower discriminator. Rat25 §4 explicitly preserves F621-01. Consequence: the T148 acceptance oracle needs reconciliation before executable use. Owner: D3/evidence specification. |

### 2.10 Candidates 6.22–6.25

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC-D218-01 | Q622 §2 | Context-cost acceptance has no closed qualification rule. | **closed** — D2 §10.7 defines task populations, startup assignment, observed/unknown compaction costs, reference/model totals and exceedance qualification under the frozen lineage; §10.6 supplies the confidence procedure. |
| SC622-01 | Q622 §2 | A universal response bound conflicts with mandatory exhaustion reporting. | **closed** — C §10.4.2 separates bounded content from always-sent bounded control envelopes; Rat25 D-134 confirms that allowances “bound content and exclude control envelopes.” A zero-content response can still report exhaustion. |
| F-D218-01 | Q622 §3 | `X` omits session-start context and overstates savings. | **closed** — D2 §§2, 10.7 include session-start content in task accounting, assigning it to the first task; C §10.4.2 bounds startup separately. Savings cannot silently omit that source. |
| F622-01 | Q622 §3 | Unchanged window identity is mistaken for source availability. | **closed** — C §10.4.2 requires evidence that the exact source remains available before reuse; window identity alone is insufficient. R R9 preserves availability-conditioned reuse. |
| F622-02 | Q622 §3 | P-11 is treated as qualification of the assembly boundary. | **closed** — C §14.1 identifies OMP as “candidate, not qualified”; §10.4.1 requires complete pre-send accounting and direct-message non-persistence across all permitted paths. |
| SC-P6-01 | Q622; carried through Q625 | Private runtime assembly makes per-input allocation unrealizable. | **owner-decided** — D-133/D-134 and Rat25 adopt assembled/tool-mediated modes; the latter bounds content release, not model-input share. Consequence: operational closure still requires runtime/profile/D4 evidence; no assembled-mode qualification follows. Owners: product, runtime and D4/evaluation. |
| F-G0-65 | Q622; carried through Q625 | Codex hooks have not been shown authoritative for the proposed release boundary. | **not applicable** — C §18.3 does not adopt the hook-bounded option. Consequence: this record grants no hook authority; any future use must reopen the runtime contract. Owner: runtime/D3. |
| SC-D219-01 | Q623 §2 | Content-only limits conflict with definitions and uses of `C`. | **closed** — D2 §§2, 7.3 separate content cost from envelope cost; C §10.4.2 and Rat25 D-134 state that envelopes are additional. The same distinction governs qualification totals. |
| SC623-01 | Q623 §2 | Always-sent envelopes violate the retained hard task-total guarantee. | **closed** — C §10.4.2 limits content and each envelope separately; D2 §10.7 measures total cost. Rat25 D-134 explicitly says “envelopes are additional and each bounded.” |
| F623-01 | Q623 §3 | P-11’s observation still asserts unsupported non-persistence. | **not applicable** — The defect is in the external probe report, not the bound accepted texts; that report was not read here. Consequence: its correction is unverified and cannot be cited as qualification. Owner: probe/evidence author and runtime reviewer. |
| SC-D2110-01 | Q624 §2 | `C + E` mixes reference tokens with model tokens across modes. | **closed** — D2 §2 separates `C_ref`, `C_mod`, `E_ref`, `X` and `X_mod`; §10.7 evaluates reference-token and model-token totals separately. The remaining unit-cell omission is F625-01. |
| F624-01 | Q624 §3 | §14.2 overstates the task bound. | **closed** — C §14.2 now describes “content released per task”; §10.4.2 keeps envelopes and session-start push separately bounded. |
| F625-01 | Q625 | The grouped unit cell omits model tokens for `X_mod`. | **owner-decided** — Rat25 D-135: “F625-01 is editorial debt,” to be fixed in the next D2 revision. Consequence: the cell remains defective; the correct defining equation governs meanwhile. Owner: D2. |

### 2.11 Candidate 6.11 Codex cross-check

| Identifier | Source | Finding | Status and operative disposition |
| --- | --- | --- | --- |
| SC-CC611-01 | CC §1 | Anonymous objections both change route status and are forbidden to change it. | **closed** — D1 F-8 and A §7.8 expressly allow challenged status while reserving assessed results to attributed judgments: “An anonymous objection marks routes challenged like any objection.” |
| SC-CC611-02 | CC §1 | An unrelated relation can count as an independent test of a claim. | **closed** — D1 §5.2 Definition 5.3 includes `κ ∈ T`; independence and confirmation therefore operate only on a relation targeting the claim. |
| SC-CC611-03 | CC §1 | Empty or ungrounded basis is confused with circularity and valid support. | **closed** — D1 §6.1: “A rootless judgment reaches nothing” and “An empty basis is never a cycle.” Root witnesses separately require eligible terminal bases or valid arguments. |

## 3. D-101 check

**PASS for the bounded documentary claim that the accepted package now contains a governed design beyond the pilot envelope. No scale-performance or implementation qualification is established.**

The answer rests on operative owners, not C §18.3’s assertion that it has been answered:

| Required part of the answer | Operative evidence | Assessment |
| --- | --- | --- |
| Define what retrieval may claim | D1 §16.1 separates exact facts from assessments; F-43 says “No exact fact implies an assessment.” | Matching, relevance, fidelity and scientific support are not collapsed. |
| Bound absence claims | D1 §16.2 F-45 permits absence only for the stated population/routes/versions with complete execution; it “never states that the memory, or the world, contains no such thing.” | Large-memory incompleteness cannot become an unqualified absence finding. |
| Supply a scalable storage/search design | R R1–R3 separate complete canonical fidelity from rebuildable serving structures, with exact lexical/structural routes and approximate proposal routes. | The package supplies mechanisms and owners beyond merely raising the pilot quota. |
| Govern pruning and publication | D2 §3 establishes the conditional no-false-negative pruning rule; R R6 binds summaries, versions, watermarks and delta handling. Invalid/uncovered summaries require search or explicit unevaluated coverage. | Pruning is conditional on demonstrated covering inputs, not semantic similarity. |
| Account for real work | D2 §7.1 charges routing, delta and eligibility work: an absent-term query is “never zero.” §§7.2–7.3 distinguish work, elapsed prediction and token caps. | The earlier omitted-cost and unknown-predictor counterexamples are resolved textually. |
| Preserve capture/interpretation limits | D1 Definition 16.5 separates capture, execution, processing, availability, interpretation and answer support; F-46 forbids turning skipped work into findings. | “Complete execution” is not complete capture or correct interpretation. |
| Govern translation and commands | D1 F-51 forbids chaining through unconfirmed resolutions; F-53 requires the exact confirmed target set and renewed confirmation if it changes. R R7–R8 implement those boundaries. | Translation does not silently gain authority to mutate arbitrary records. |
| Cover lifecycle cost | R R10–R13 cover storage tiers, deletion units, purge scheduling, recovery and single-committer backpressure; D2 §§11, 13 include concurrent maintenance and lifecycle workloads. | Scale design includes retention/deletion/recovery obligations, not only lookup throughput. |
| Keep scale claims conditional | D1 §16.5 qualifies first at the pilot profile; D2 §10.4 says “Pilot qualification measures at the pilot envelope only.” C §14.2 requires a bound larger profile for larger claims. | No GB-to-TB latency, purge deadline or capacity achievement is inferred. |

**Preservation of the other 6.17 core rules.** Direct comparisons of H617→H618→H619→H620→H621 found the substantive 6.18 core additions in the retrieval D2 determination, terminology, declaration/command hook, retrieval eligibility/plans/coverage, scale-related storage and backup references, profile, evaluation and delivery gates. The other operative core rules were retained. Subsequent 6.19–6.21 core changes were version references, review/authority metadata and related coordination text rather than unrelated new core rules. This conclusion comes from the files’ differences, not their change maps. It does not assert that every historical parent or annex version was unchanged; those revisions intentionally repaired retrieval meanings and methods.

**Outstanding D-101 evidence.** R R18 and C §18.1 still require pruning implementation evidence, translation error measurements, declaration reliability, concrete workload/limits, key hierarchy and purge feasibility, and qualification of any larger profile. F621-01 also leaves a test-oracle wording debt. These prevent an operational scale PASS, but do not negate the existence of the governed design requested by the challenge.

## 4. Counts and decision

The §18.1 set comprises the proposal and 6.4–6.16 review findings, their inherited identifiers, and the 6.11 cross-check. Reviews 6.17–6.25 add 33 distinct identifiers; Q617 itself adds none.

| Status | §18.1 set | Additional 6.17–6.25 identifiers | Total |
| --- | ---: | ---: | ---: |
| closed | 165 | 28 | 193 |
| open | 6 | 1 | 7 |
| superseded | 8 | 0 | 8 |
| owner-decided | 8 | 2 | 10 |
| not applicable | 26 | 2 | 28 |
| **Total** | **213** | **33** | **246** |

**NO-PASS** for the claim that every finding of the §18.1 set is closed, superseded, owner-decided or not applicable.

The six identifiers preventing that claim are **TE-R11, TE-R17, V4-12, V4-15, R-19 and R-20**. They are not six independent architectural failures: TE-R17 includes transfer obligations also represented by other rows. The extended set additionally retains **F621-01**.

The ledger distinguishes unresolved scope from unresolved evidence. TE-R11, V4-12 and V4-15 require substantive domain/integration disposition. R-19 and R-20 are not established closed by the bound summaries and operative checks; that is a closure-evidence limitation, not a new assertion that all their subitems still fail.

This NO-PASS addresses the requested universal closure claim. It does not revoke the hash-bound owner ratifications or retroactively change earlier review verdicts.

## 5. Questions for the owner

1. **Type-specific propagation and terminal warrants:** should the first product retain the presently bounded generic bearing/root-witness semantics with those broader capabilities explicitly deferred, or must additional claim kinds and terminal-warrant rules be accepted before their use? This is a D1 scope decision; D3 should not fill it implicitly.
2. **SSDS exchange vocabulary:** is interoperable exchange within the next accepted slice? If so, the UPMS and SSDS owners need to accept the versioned vocabulary and mappings; otherwise the capability should receive an explicit deferred disposition.

No new owner decision is needed to repair F621-01, carry out D-135, enumerate R-19’s subitems, or prepare a concrete residual disposition for R-20. Those are specification, evidence and review tasks under existing ownership. Previously accepted anonymity and context-mode tradeoffs are not reopened by this ledger.

