# UPMS Slice 1a-core Increment 7 Repairs and P-8 Probe Review (Astra, Second Round)

**Reviewer:** Codex, OpenAI GPT-6 family; requested model designation GPT-6 Astra (`gpt-6-astra`). The supplied invocation identifies the model; I have no separate runtime attestation.  
**Harness:** Codex, read-only source inspection. No tests, probes or mutants executed; no files modified.  
**Date:** 21 November 2026, America/Chicago.  
**Method:** No task-specific `protocol_version`; SSDP 7.2.1 applies. Software-design and software-implementation skills used.

This review is outside the Claude author family, but not independent-family corroboration of the earlier OpenAI review. It is informed by that review and carries anchoring and common-mode limits. No subagents were used.

## 1. Files and hashes

Reviewed HEAD: `18e4f85c0b34832b51c8c95350deb0cde6fc3382`.

First-round comparison baseline: `57cfe6e707caaa28a83a81df5e184197da5d97a7`.

**All 29 supplied hashes matched, including at completion.** Existing unrelated untracked files were untouched. In the tables below, document filenames without another directory prefix are relative to `workplans/active/`.

| File | SHA-256 |
| --- | --- |
| `AGENTS.md` | `63ca3044d46227f28511484a49fe9b969d57791cac31832e9218f941f8ebcc22` |
| `UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md` | `d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934` |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` |
| `UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` |
| `UPMS_Owner_Decision_P13_Counts_For_Gate0_2026-11-21.md` | `3bbcd25aeb5cf2fce3b432e736c98119da6ec2674cd9476dd9e065ff12fe8f48` |
| `UPMS_Slice_1a_Core_Increment_7_And_P8_Probe_Astra_Review.md` | `d036bc0002355f220c28c5779f318be0a974e18af45318c236a89ba02c017283` |
| `UPMS_Review_Request_Slice_1a_Core_Increment_7_And_P8_Probe.md` | `e83fa5f090255e864b1dcef22a6a9d0bb9910fe6949efc13c8c7ccec15226a60` |
| `src/upms/README.md` | `83cfed227b43a728cba18627d7aaf6a898b2426d92740f377653b8a545b0c41d` |
| `src/upms/keys.py` | `c16cb4f7ab6d66bb42185d1b8ca0e9c75ca53c0347f5bdc31010f8dd1798369a` |
| `src/upms/db/migrations/0005_scope_keys.sql` | `4a7354326ca0bf1a7a3650e29bfb6a8715e7c273d5768fc4afe14f363f02a848` |
| `src/upms/db/migrate.py` | `55e52983c78ffc38f1f70e922b69f4a690d3ccf59f7be47194deab86b9b278fa` |
| `src/upms/crypto.py` | `51480226322350e2643584758860b83b5b4d391ba2bb5fb0b67149a471b1883a` |
| `src/upms/capture.py` | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` |
| `src/upms/bootstrap.py` | `c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9` |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` |
| `src/upms/archive.py` | `a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6` |
| `src/upms/backup.py` | `df6f6468413ab9c7448fe80083243425d9a3cc89bcc22df7c9f40c3124d81f54` |
| `src/upms/release.py` | `79c34a1fd136522b3caf0843ada23b9b3c43453f4083696203d14cb7bc8ef15b` |
| `tests/test_keys.py` | `29200cb6088788d6ed3335b545c1b3cd92efdb4d118fa7a301b0c3a314d9c546` |
| `tests/test_migrate.py` | `0080413b05e281e750527151393b6153bef0726a93ee445913b400011130633a` |
| `tests/README.md` | `1c54baca6f18d094d024ecbe514e14e2e5da14f7bf21a8c479b14959bd51272a` |
| `tests/review_mutants.py` | `34bf60a248093b941c0980e2ced99b531deaa89ab9d3b5934224d476dfdf59c9` |
| `tests/review_mutants_result_increment_7a.md` | `f4dede2c64a3ac648306d80e87be4a6038469fbd95f6e9b825bb565564a6eca5` |
| `probes/gate0/p8_kms.py` | `7f64054a0ddf29725fd883fa0cf54ca96127bf412aa3454cfecf0e1f634c3c32` |
| `probes/gate0/test_p8_kms.py` | `8b97b4d0766334a4c13abbed97937f526a8a4d5576e4304644b3f56873db5cf8` |
| `probes/gate0/p13_stage1_round_trip.py` | `39f72b3c6d940c49a2081a7c1173a9b1143497cfc212b0eecd59e2e66fc06348` |
| `probes/gate0/README.md` | `4b4d65faadcde3c72d20311bdc1c6224f851c4542babadc7aef44460b5bd47a7` |

Additional authority, request and evidence records consulted, with relevant sections read rather than an exhaustive re-review:

| File | SHA-256 |
| --- | --- |
| `UPMS_Review_Request_Slice_1a_Core_Increment_7_Repairs_And_P8_Probe.md` | `58021ad504b23f2aa80ee4e7aece26489611c7d7e2e8706ad10f1d29fd5d98a9` |
| `UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| `UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `UPMS_Finding_Language_Tagging_Cost_2026-11-19.md` | `2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51` |
| `UPMS_Gate0_Probe_P13_Full_Profile_0_60_2026-11-21.md` | `b0a1f52778243d933a542bb63fb47f78658b3ef79d42ab74c216a800e5b86819` |
| `history/SEMANTIC_EVOLUTION.md` | `d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a` |

The mutant report’s source aggregate also matches the current source, recomputed using its recorded runner’s pathname-and-content algorithm:

`477bf7ffba2e95ac4e6284ef0c3d31684904bbadd2377ab2408f88048a8d5de0`

This verifies source applicability, not the reported execution outcomes.

## 2. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to accepted D1, D2, D3 or D4 authority is established.**

The remaining defects concern D4 implementation and evidence under coherent requirements: retain ownership of surviving staging copies, inventory possible remote holders, and distinguish explained database representations from unexplained files.

The new candidate and staging representations are admissible delegated machinery under D4 §23. Their correctness still depends on their actual lifecycle. No upstream revision is needed to repair the findings below.

## 3. Dispositions of F-I7P-01 through F-I7P-06

| Finding | Disposition |
| --- | --- |
| **F-I7P-01: aborted rotation** | **Repaired by inspection within the stated library scope.** The candidate is recorded before KMS creation; activation checks `pending`; all wraps precede rewrites; failed activation leaves a recorded candidate. Abandonment and activation serialize through the committer fence. An activation committed before abandonment is observed as live and is not removed. Abandonment committed first prevents activation. Completion likewise updates only `pending` rows and removes only terminal versions. Failed cleanup retains inventory coverage. |
| **F-I7P-02: build-to-publication gap** | **Original same-root trajectory repaired; finding not fully closed.** Staging protection now spans build, publication and incomplete cleanup. However, successor cleanup can remove the record without removing its actual staging directory when the admitted staging root changes: **F-I7R-01**. |
| **F-I7P-03: expired cache copies** | **Repaired by inspection.** `held()` now reports retained occupancy, including expired entries. `inventory_copies()` marks expiry; P-8 inspects `_entries` independently. This closes the specific strongly referenced cache omission, without asserting allocator zeroization. |
| **F-I7P-04: comparison** | **Partially repaired; remains blocking for P-8.** The four earlier comparison fixtures are addressed, and wrap recording is substantially more independent. Two concrete false passes remain: omitted inaccessible holders and unexplained files classified solely by directory, **F-I7R-02/03**. |
| **F-I7P-05: target population** | **Honestly limited, with a remaining oracle defect.** Both target classes and remote replacement deferral are exercised. The rclone local backend is an explicit stand-in, not Google Drive evidence. Reporting a listed provider-held copy as inaccessible is honest. It does not establish profile P-8’s full search condition, and omitted provider-held entries currently escape detection. Gate applicability remains an owner decision; D-174 does not transfer. |
| **F-I7P-06: deferral changes state** | **Repaired.** The docstring and I-63 correctly distinguish unchanged keys/copies from the transaction’s position advance and lease renewal. |

For F-I7P-01, a cleanup call racing KMS creation may leave a terminal candidate requiring another completion attempt if execution is interrupted again. It does not make that candidate activatable or remove its record. I found no trajectory in the inspected state transitions that abandons a committed live candidate.

## 4. New findings

All counterexamples below are **source-derived, not executed**. Their asserter is this reviewer. Their status is open.

### F-I7R-01 — High, blocking for increment 7: cleanup can forget staging in another admitted directory

**Owner:** D4 implementation of §§14.5 and 15, with §5.2/R11 copy completeness.

**Locations:** `src/upms/backup.py:1012–1024`, `1264–1274`, `1428–1434`, `1457–1459`; `src/upms/keys.py:269–271`; `src/upms/README.md:199`.

The constructor permits any staging root inside the instance’s data directory. `_clear_staging()` removes directories only beneath its current root, then deletes **every staging record for the tenant**. The table records no root binding.

**Concrete counterexample:**

1. Use one tenant, one host and one data directory `D`, with staging root `D/S1`. No published archive holds scope version V1.
2. Writer A completes an archive under V1. Its staging row exists and its archive remains in `D/S1/<archive_id>`.
3. The connection used to update the staging cut fails at line 1457. This is before the cleanup `try/finally` beginning at line 1459. The outer cleanup retains the row because the directory exists. No target transfer need have started.
4. After database access resumes, rotate V1 to V2. Destruction correctly defers while that staging row remains.
5. Construct successor writer B with the **same tenant, host and data directory**, but staging root `D/S2`. This passes the constructor’s containment check and uses the same writer lock.
6. B clears `S2`, then deletes all tenant staging rows. It never inspects or removes A’s archive in `S1`.
7. B can build and publish under V2. Once B finishes, destruction of V1 sees neither a staging row nor a registered archive cut under V1 and succeeds.

A still contains V1 and its wrapped forms. Its self-contained key material preserves readability; this finding does **not** allege payload loss. It defeats the destruction-eligibility and complete-copy claims.

The new crash test at `tests/test_keys.py:318–328` inserts only a staging record. It creates no leftover archive directory, so it cannot discriminate this failure.

**Bounded repair:** Keep one stable staging-root identity for the instance and reject a different root while outstanding staging exists, or bind cleanup to the actual recorded staging location. Delete a row only after establishing that its own directory is gone. A fixed-root restriction is sufficient; a general relocation subsystem is unnecessary.

If changing the staging root is to be excluded, make that an explicit, enforced library precondition. Merely calling this a single-host instance does not exclude the example.

### F-I7R-02 — High, blocking for P-8: omitted provider-held copies are invisible to the oracle

**Owner:** D4 evidence; profile 0.60 §6 P-8.

**Locations:** `probes/gate0/p8_kms.py:518–544`, `606`, `644–650`, `760–764`; the remote-holder negative test in `probes/gate0/test_p8_kms.py`.

**Concrete counterexample:**

Leave destruction and `backup_inventory` correct, but make `inventory_copies()` omit only entries satisfying:

```python
entry["kind"] == "archive" and entry["state"] == "provider_held"
```

The probe still has both current A3 archive files. A1/A2 remote replacements are physically absent from the local-backend stand-in.

Consequently:

- Earlier destruction checks still pass: they use `_archive_copies_holding()` and canonical backup rows, not the filtered per-key listing.
- Physical search finds no replaced remote file to expose the omission.
- `compare()` constructs its archive population exclusively from `listed`.
- Its inaccessible loop never visits the omitted copies.
- The final checks require two accessible archives and two cache entries, but no independently expected provider-held population.

Thus the probe can return success while every provider-held copy is omitted from the key inventory.

The existing remote-holder negative test changes **destruction eligibility**. It does not test this independent inventory omission.

**Bounded repair:** Retain the probe’s independently known archive identities, cuts and replacement history, and derive the expected per-unit holder set from that record. Require each expected possible holder in the inventory exactly once. Classify inaccessible holders separately after establishing population completeness. Add the provider-held-only omission counterexample.

An inaccessible copy may honestly remain unsearched. It must not disappear from the expected population because the implementation omitted it.

### F-I7R-03 — Medium, blocking for the claimed P-8 comparison: directory names authorize unexplained files

**Owner:** D4 evidence; continuation of F-I7P-04’s location requirement.

**Locations:** `probes/gate0/p8_kms.py:448–456`, `506–509`, `527–530`, `618–620`.

`pg_class()` classifies **every file anywhere below `base` as `heap`**, and every file below `pg_wal` as WAL. Search then unions hits by class and discards file identity.

**Concrete counterexample:**

Take an otherwise successful probe run. Before search, leave an extra file:

```text
PGDATA/base/stray.bin
```

containing a recorded current wrapped form.

`files_under()` reads it. `pg_class()` calls it `heap`. Its hits are unioned with ordinary relation hits, and `compare()` accepts them because the form is listed. The extra file creates neither an unlisted nor a missing result. The same problem applies to an arbitrary extra file under `pg_wal`.

This is the probe’s existing stray-file counterexample relocated beneath a directory that the classifier automatically trusts. It requires no unknown ciphertext or changed cryptography.

**Bounded repair:** Preserve relative filenames and validate which files are legitimate relation/WAL representations before grouping their hits. Unexpected files must remain unexplained. Conservative classification that refuses unknown names is sufficient; this does not require a complete PostgreSQL forensic decoder.

### F-I7R-04 — Low, nonblocking: the repair account overstates the outage stimulus

**Locations:** `src/upms/README.md:97`; repair request’s F-I7P-01 account; `tests/test_keys.py:136–156`, `168–187`.

The account says the outage test now stops after rewritten rows. The submitted outage test instead patches `kms.unwrap` to fail during the wrapping phase, before rewriting begins. A separate test raises `RuntimeError` after the first rewrite.

**Counterexample to the coverage statement:** The outage test can pass without ever reaching `rotation.after_update`.

**Bounded repair:** Describe the two stimuli separately. The separate abort-after-rewrite test is useful evidence; it should not be reported as an outage-after-rewrite test. No additional test is necessary merely to correct this wording.

## 5. Readings and F-I7-02

| Item | Disposition |
| --- | --- |
| **I-62** | **Supported as D4 concretization.** Canonical activation is atomic; wrap-before-write prevents a wrapping failure from partially rewriting rows. Capture rechecks the current wrapper inside its fenced transaction. Data keys remain unchanged. This does not establish envelope latency, automatic scheduling or physical erasure. |
| **I-63** | **Rule supported; composed implementation incomplete.** The live/current-reference checks, pending deferral, archive pin and cut intervals are appropriate. Their safety depends on staging records remaining attached to actual holders; F-I7R-01 breaks that dependency. |
| **I-65** | **Representation supported; unconditional completeness not established.** Deriving copies from existing owners avoids duplicate lifecycle authority. Candidate and expired-cache coverage are repaired. Lost staging records still omit a surviving copy. |
| **I-67** | **Supported within the inspected library lifecycle.** Pending intent precedes KMS creation; terminal abandonment prevents activation; canonical fencing resolves commit-outcome ambiguity before removal. Candidate entries conservatively represent possible aborted forms. Automatic startup completion remains outside scope. |
| **I-68** | **Admissible D4 mechanism, but not correct as an unconditional claim.** It closes the original ordinary build/publication interval. The assertion that the next run removes the old staging before deleting its row fails under F-I7R-01. |
| **F-I7-02** | **Confirmed as an open implementation limitation, medium within this scope.** Supported automatic retention/owner-attestation exits are absent, so a remote archive’s possible holder indefinitely blocks normal destruction of its captured scope version. This preserves safety at the expense of destruction liveness. |

Two qualifications apply to F-I7-02:

1. Replace “after the first archive no rotated version is ever destroyed” with the precise statement: **versions represented in surviving or provider-held remote archives remain deferred**. A version created and retired between archive cuts can be destroyed, as the probe demonstrates.
2. D4 §14.5 already specifies policy expiry for applicable declared retention and owner attestation when retention is unknown. Profile §3.5 binds the unknown-retention case unless an applicable bound is established. The implementation question should follow that distinction, rather than imply the accepted specification leaves the choice wholly open.

Medium severity is reasonable for this expressly partial library increment: the defect does not prematurely destroy keys. It remains a blocker to any claim of implemented eventual destruction of remotely archived versions.

**Migration 5:** Revising it in place is acceptable on the stated premise that this is an undeployed candidate schema with no supported existing schema-5 installation or archive requiring compatibility. I did not independently establish that deployment premise. The migration digest check correctly rejects an installation carrying the previous definition; it does not upgrade it. Any retained schema-5 database or archive would need an explicit compatibility disposition. No migration 6 is required merely to preserve a disposable development schema.

I-61’s README enumeration still lists only `live`, `retired`, `destroyed`; I-67 and the SQL supply `pending` and `abandoned`. Reconcile that enumeration editorially without reopening the accepted representation choice.

## 6. Decisions

### Increment 7: **NO-PASS within its stated library scope**

The blocking counterexample is **F-I7R-01**. It uses arguments the library accepts, one tenant and one host, and an ordinary failed writer followed by a successor. It does not depend on data-key destruction, deletion barriers, daemon startup, a cloud provider or an outliving transfer child.

The candidate-lifecycle and expired-cache repairs survive this inspection. The ordinary same-root staging path is materially improved. Closure requires preserving staging ownership across successor cleanup, or enforcing the narrower root invariant.

### P-8 probe: **Not fit for the requested one-run review clearance**

**F-I7R-02 and F-I7R-03 permit false passes.** The four original comparison counterexamples are addressed, but that does not establish the revised oracle’s claimed bidirectional completeness.

The rclone local-backend substitution is adequately disclosed in the probe’s source. It can support a bounded library experiment after the oracle repairs. It cannot independently establish Google Drive behavior or a complete search of provider-held material.

**Provider-held reporting:** “Listed but inaccessible” is honest. It is not “found,” and does not satisfy an unqualified “none missing from the search.” A future run should distinguish accessible-population success from unresolved provider coverage, with the owner deciding its Gate 0 applicability.

**PostgreSQL search details:**

- Searching both logical rows and physical files is appropriate.
- The checkpoint is useful for making dirty page contents available to file scanning. It is not a frozen physical snapshot or proof that every historical representation remains present.
- The additional `w[1:]` needle is sound as an additional exact substring search for that representation. It is not an exhaustive WAL decoder and cannot establish coverage of other fragmentation or encoding.
- Header hits are now assessed rather than silently discarded. A header hit identifies candidate material; by itself it does not establish that a complete decryptable form was recovered.
- The current directory-only classification remains unsound for distinguishing legitimate database representations from unexplained files.

These limits should accompany any eventual result. No additional cloud run is authorized by this review.

## 7. Regression and evidence applicability

I inspected the diff against `57cfe6e`, the candidate state transitions, committer fencing, cache introspection and its callers, capture’s current-wrapper recheck, bootstrap/backfill integration, archive export/pin behavior, writer cleanup/publication, release fencing, tests and mutant definitions.

The main regression interaction with increments 1–6a is the new staging lifecycle. Its normal sequencing preserves protection before build, during publication and after incomplete cleanup. Its successor cleanup is the remaining unsafe boundary.

Other inspected conclusions:

- Named KMS creation retains the no-argument bootstrap call.
- `held()` changes introspection rather than cache serving eligibility; the production caller found is the copy inventory.
- Release fencing does not require the KMS.
- Schema-4 backfill remains a source-supported path, not a newly demonstrated schema-4 archive restore.
- No new regression was established in credential replacement or log-first replay by this review. Those paths were not exhaustively re-reviewed.

**Reported evidence:** The author reports 332 tests, 17 P-8 tests, six P-13 tests, 21 intended mutant kills, and four smoke runs. I reviewed the mutant result record, definitions and relevant test bodies. Its aggregate source binding matches. I did not rerun any of these or independently validate the smoke outputs.

Coverage gaps remain material:

- The crash-staging test has no actual leftover staging files.
- Unknown activation-commit outcomes and completion/activation races are supported here by source reasoning, not newly executed concurrency experiments.
- The provider-held negative fixture tests destruction, not provider-held inventory omission.
- The PostgreSQL negative fixture tests another top-level directory, not an unexplained file inside `base` or `pg_wal`.

**D-174:** This review does not revoke or extend the owner’s decision for the historical P-13 run at `f6de58c`. Its record and limitations remain attached. The changed writer and schema require an applicability check before that result is cited as evidence for the repaired candidate. F-I7R-01 concerns a staging/recovery trajectory that the recorded successful round trip did not exercise; it does not demonstrate that the historical observation was false. D-174 supplies no P-8 waiver.

## 8. Findings, realized results, variants and tension search

**Material findings:** F-I7R-01 through F-I7R-03 are material to the requested decisions. F-I7R-04 is documentary. F-I7-02 remains a medium liveness limitation. No new scientific or numerical defect in D1/D2 was established.

**Realized results:** I produced and ran no implementation, probe or mutant results. I reviewed reported mutant outcomes, the author’s test/smoke claims, the retained P-13 report and the recorded language-tagging observations. This review is gate-relevant evidence, not a realized P-8 result.

The examined envelope is source conformance, failure trajectories and oracle discrimination. Material areas not empirically examined include crash recovery, physical ciphertext recovery, filesystem durability, cloud retention, concurrent activation/cleanup, envelope rotation cost, real workload performance and startup integration. Materiality was judged against D4 §§5.2, 14.5 and 15, R11, and profile P-8.

**Variants:** I reviewed one submitted repaired implementation/probe candidate against its first-round predecessor, and inspected the 21 author-defined `c7_` mutants plus their recorded control. I also inspected negative probe fixtures and constructed the analytical counterexamples above. None was executed or selected through an experimental search by me. The author’s complete earlier development and variant-selection history is unavailable; these counts are not a total experimentation count.

**Fresh tension search beyond the previous review:** I searched local active workplans, semantic history, implementation/test documentation and the current owners using D1 1.22/1.20, D2 1.11/1.7, F-39/F-45/F-53, SC-P6-01 and inherited finding identifiers. I then read relevant ratification, closure-ledger, item-closure and current-owner passages. This was a targeted search, not reconciliation of every historical match.

The recorded states relevant to reliance remain:

- **TE-R11, TE-R17, V4-12 and V4-15:** the OpenAI/Astra core-6.25 ledger records open scope obligations. The Claude-recorded owner ratification of 7 November explicitly defers them through D-148/D-149; current core 6.29 retains the bounded scope. They are deferred, not technically closed by this review.
- **R-19/R-20 and F621-01:** the older Astra ledger records them open. Astra’s later item record establishes R-19 closure with D-39 preserved and retains R-20 residuals. Current core 6.29 records the subsequent 6.26 dispositions of R-20 and F621-01. I retained those distinct status entries rather than flattening their chronology.
- **F-D122-01 and F625-01:** the D1 and D2 ratification records retain their editorial-debt dispositions.
- **SC-P6-01:** the core/D2 ratification records an accepted-authority answer while retaining operational evidence obligations. This review provides none of that operational closure.
- **Language-tagging cost:** Claude’s finding remains open against capture and latency qualification. Its single-host synthetic observations are not general performance measurements.
- **F-P13S1-RUN-01 and F-P13F-RUN-01:** Claude’s P-13 record retains the download-timeout margin and lost earlier hook-occurrence findings. D-174 does not close them.

The named asserters above come from record contents; recording accounts do not independently authenticate human authorship or disposition authority.

Native external issues were not queried, and no external issue corpus was reconciled. That remains a search-coverage limit. Within the searched local material, I found no additional recorded tension against D1/D2 that defeats the specific key-lifecycle contract relied on here. This is not unqualified acceptance of those authorities.

This record accepts no implementation, qualifies no KMS, establishes no per-unit erasure, passes no gate and authorizes no deployment.

