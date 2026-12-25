# Amendment 8 draft 3 · Sol review 2 · 25 December 2026

**NO-PASS overall.** SSDP 7.2.1 as directed. Codex (OpenAI, AI) reviewing Claude's proposal. D-218 permits losing the exact return path. A full rehearsal is optional. The command still understates what can be lost, and the proposed checks can certify an unsafe commit.

| Earlier finding | Verdict | Remaining issue |
| --- | --- | --- |
| F-A8-01 | NO-PASS | F-A8-09, disclosure and checkability |
| F-A8-02 | NO-PASS | F-A8-10, source of comparison and rollback |
| F-A8-03 | NO-PASS | F-A8-11, orphan and retry |
| F-A8-04 | NO-PASS | F-A8-09, 12, 13 |
| F-A8-05 | NO-PASS | F-A8-14, source loading and compatibility |
| F-A8-06 | PASS | Refused start, containment, recorded outcomes and stored retry now distinguished. New X10 defects below. |
| F-A8-07 | PASS | The exception requires admission and excludes outstanding Gate B state. |
| F-A8-08 | NO-PASS | F-A8-15–17 |

Points 1 **NO-PASS** (offline, plans, fallback, validation, interruption, serving and table NO-PASS, no downgrade PASS), 2 **PASS**, 3 **NO-PASS**, 4 **PASS**, 5 **PASS**, 6 **NO-PASS** (all three rows NO-PASS, X23 cross-reference PASS). Brief questions 1–3 all NO-PASS.

## Serious challenges and minimum edits

**F-A8-09 · SERIOUS CHALLENGE, D4 §5.4.3.** After the cut a correction commits, then dies before its decision. The complete authentic log and live outcome pass. Restore from the archive plus log without that row contains the scope. Even decided work can lack payload. The prompt mentions only records absent from the log. An authentic prefix can also omit a trailing decision with no corresponding store pointer. §14.5 signs identity and bytes, keeps the manifest encrypted and permits several targets. Stopping the only transfer helper removes the named reader.

> Under exclusion start a transfer-only backup helper and an isolated non-serving daemon for key operations. Verify the newest current copy by cut (tie by identity) against its recorded identity and trusted signature at its target. Authenticate the local chain and check every stored reference and outcome against its entry. Refuse missing or conflicting evidence. Show the recorded cut and time and count distinct surviving post-cut canonical commit positions. Before confirmation say “This checks neither the recovery key nor restorability or freshness. Recovery may fail entirely. Even logged work can lose results, payloads or keys. Undecided work may contain a scope and credentials will be replaced. Restore still requires §§14.4–14.7 including Amendment 4.”

**F-A8-10 · SERIOUS CHALLENGE, D3 §9.6 and D4 §5.4.2,4.** A comparison over the intersection of identities misses a deleted tombstone and a spurious replacement. Comparing a table through its changed access policies can hide the same row on both reads. A clean sequence definition misses a reset allocator. A misdeclared sequence advance survives abort. “Every row” on refusal includes the registry whose addition is required on success and whose committed state survives failed cleanup.

> Before execution admit only reviewed digest-bound steps with no nontransactional effects. Freeze a complete privileged source image for comparison within the transaction, bypassing row filters and retaining original table and column identities. Exclude only the migration registry and serving data from row equality. Require identical identity multisets and old values in both directions, unchanged existing sequence state and safe next allocations. Validate serving compatibility or durably invalidate before use. The unchanged-state guarantee covers precommit refusal relative to this attempt's source.

**F-A8-11 · §5.4.5.** Kill the parent while the child holds exclusion. Every retry can return busy forever. A later build retrying the old side has a different target. Normal success also lacks an explicit clear. An older build can serve through a surviving mark, contrary to T16(a).

> Supervise shutdown independently of the client and verify owned child exit before reacquisition. Under exclusion, after crash recovery, resolve the durable instance-bound mark before table dispatch. On source match durably clear for abandonment or replace with a fresh mark after full readmission. On target match durably clear before normal dispatch. Clear likewise after durable success. On unknown binding or uncertain commit keep fenced until resolved. Keep legacy launchers disabled throughout marked maintenance.

**F-A8-12 · Serving and §§14.2,18.** The proposed replacement row does not exist. Step 4, §18 and X31(f) say `schema_unsupported`. A mismatch at admission can precede append, leaving nothing to void. A physically incompatible outcome table can prevent a void.

> Retain `schema_unsupported` throughout, adding a reason for upgrade refusals. Before append refuse mismatch and exit without a decision. After append roll back on mismatch and persist §14.2 step 4's void under a live guard only where the receipt can safely be stored. Otherwise fence and leave recovery to §14.2. Exit in either case.

**F-A8-13 · Serving and Amendment 4.** A worker can lose its guard with plaintext retained and a reply in flight. Closing SQL sessions neither clears the lease nor proves exit. A check on a different cluster also passes with identical steps.

> Bind every work session to the guarded instance and postmaster. On guard loss stop work and release immediately, close sessions and exit. Preserve Amendment 4 fences until acknowledged discard or verified exit. Grant workers registry schema usage and registry SELECT only in addition to existing rights.

**F-A8-14 · Table and restore.** §5.4 requires READ/MIGRATE/REJECT. A missing 43 on a 44 branch is legal, but loading directly into the final constrained table can fail before the named transformation or check. A failed archive load after live replacement cannot leave the source intact. A genuine archive with an unknown step also passes point 3.

> Use §5.4’s MIGRATE and REJECT labels throughout. Below 40 require a nonempty complete prefix. Apply the table to each database image before loading. In a private stage map source rows by source version, apply missing transformations once in order, then validate target constraints, rights and identities before publication. Name the failing step and preserve the live instance on failure. For a rejected registry offer only a separately supported archive.

## Evidence edits

**F-A8-15 · T16(a).** “Every other case” after “Also” rejects valid restores and session-loss cases. Killing during unlink can leave no mark and a current schema, so abandonment cannot always be refused. Same-host process death misses a mark surviving only in cache. A product accepting just 40 and the special 44 case escapes.

> Limit “every other case” to negative upgrade inputs. Enumerate every admitted registry and each single-hole rejection outside that set. After durable restart inspect mark and database independently before service, including parent death with child alive, commit acknowledgement loss and a later build on both sides. Abandon only a marked source, complete a marked target, dispatch normally without a mark, retain a foreign mark and refuse. Check both processes at incompatible unmarked starts. Compare restored source-derived data independently before §14.4 replay and credential changes, then verify missing references, containment and decisions against the fixture.

**F-A8-16 · V-54.** Denying the erased record can pass while a surviving derivative leaks its text. The pending purge can concern another unit. A held purge need not advance while held.

> Include a still-stored barred target with an indexed derivative and a separately erased unit. At every admitted cut require denial of both and no release of the derivative, including through an old cursor. Verify the survivor, hold until release, then drive an eligible purge through completion against its original deadline and check late reporting.

**F-A8-17 · X10.** The replacement drops target deletion. A retry can also return the wrong stored error or a restore apply a void while matching a faulty live result. The first retry after a schema mismatch needs a compatible restart.

> Restore the live deletion cut with `not_found_or_unauthorized` and use `schema_unsupported` for the live schema cut. Restore compatibility before retry. For each void inspect the durable receipt, require that exact stored error on retry and independently assert zero effects live and after restore. Compare logical canonical state and log bytes across refusal, excluding database engine housekeeping.

## Basis and limits

One variant, Claude's draft 3 of the same single-transaction proposal. Draft 2's review supplied the objections. No alternative build, agent, realized result produced, run or reviewed. Null envelope empty, no tests, mutants, live data or performance claims. All material tool findings are above. The brief governs the protocol. Installed skills were inaccessible under the explicit read restriction.

Read the inputs below in relevant part, especially D4 §§3, 5–6, 14–15, 18, 20, evidence rows and coverage, amendment texts and ratification bindings, D3 decision and custody, core 6.34 §9.6 and D-218. Inspected registry definitions in `src/upms/db/migrate.py`, SQL 41, 43–45 and backup inventory notes. Searched semantic history, the 16c closure review and Astra's 6.25 ledger for deletion, recovery, retrieval equality F621-01, SC-16C7-01, SC-D205-R3-01 and F-D207-R3-01. Found the older T148 resource qualification issue, the worker fence repair and closure references to the study and editorial dispositions. The D-208 package record was unavailable under its cited name, as were remote issues and private deliberations. No applicable recorded tension against accepted D1 1.22 or D2 1.18 found in reach.

### Reviewed inputs · SHA-256

~~~
1c9b08f4a197e535e9ccbec0f936acbe3c79042e75bc35bb6c1c0f34cf42ff1f  UPMS_D4_0_85_Amendment_8_Draft_3_2026-12-25.md
3c4a0e1fec614f25490fd327c48b0aeb89934c0e32ef5932183669a0a0788e57  UPMS_D4_0_85_Amendment_8_Sol_Review_2026-12-25.md
6e3a640c0b76b9c8d40ea2e5ac620af959b934e9be4354eb6d647a8a3ef0dc8b  UPMS_D4_Specification_Slice_1a_Core_Candidate_0_85.md
deaeb988cd091965ebdbd38826ff6e374c6e2f8f73e56cd205412e05072abde8  UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_89.md
024e4a2b61ed78417b328e4717194066a146f2a30b7110ac7e30bd5abf20a661  UPMS_Increment_16c_Recovery_Image_D3_Proposal_0_3.md
bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6  UPMS_Architecture_Manual_Review_Candidate_6_34.md
b3b70e2e71471b961bcb8f387893ecd251b97dd09c5db9f47d17fd9c22b61d1e  UPMS_Owner_Decision_Upgrade_Route_2026-12-24.md
ba80a79eac29ed06bd129aa750cc21ba120576aa5f628c822437503fff796820  UPMS_D4_0_85_Amendment_1_2026-12-23.md
2ab45d85ae7f554bb49e78e1e6ce75930690cef3c8b631f47a1cee99764e7c9c  UPMS_D4_0_85_Amendment_2_Draft_4_2026-12-23.md
62ecb59b56471b890db9d2a37e4b0814bf34c61eb8ef6fbb3849514dc76af826  UPMS_D4_0_85_Amendment_3_Draft_4_2026-12-23.md
790e2d73ee92f234cfb67bb37c10a5bdd6073c5d77cd40c80ed358788868a485  UPMS_D4_0_85_Amendment_4_Draft_6_2026-12-24.md
89d6ffb651de1db49183c12db98289339b2d10816acf33188c0234de530a49af  UPMS_D4_0_85_Amendment_5_Draft_4_2026-12-24.md
530e708b59207f6f44001d493cec6673dc1230376be56546a82ae32af946a12f  UPMS_D4_0_85_Amendment_6_Draft_2_2026-12-24.md
~~~
