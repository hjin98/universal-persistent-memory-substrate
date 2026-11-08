# UPMS Slice 1a-core Increment 1 Repairs and Increment 2 Review (Astra)

**Reviewer:** Codex, OpenAI family. GPT-6 Astra is the model named in the supplied invocation; backend identity was not independently attested by the inspection tools.  
**Harness:** Read-only repository inspection through Codex tools. Supplied invocation: `codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only`.  
**Date:** 8 November 2026.  
**Method:** SSDP 7.2.1; software-implementation and software-design independent-review guidance.  
**Independence:** I authored none of the submitted implementation. The request attributes the implementation, tests and probe to Claude, Anthropic family. Earlier OpenAI-family reviews of the specifications and increment 1 remain common-mode limitations. No subagents were used.

## Inputs, hashes and reading boundary

The request was read first. Its hash and all **35 package hashes matched**, initially and on final recheck. No repository file was written, created, renamed or deleted. No tests, PostgreSQL instances, probes or mutants were run. This response is the review record for the supplied harness to save.

Paths are relative to the repository root.

| File | Verified SHA-256 | Match |
| --- | --- | --- |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_2.md` | `2eccb5f118864f4058ac19dd10b0408c06a71957c9728b8f13ca7beb244c4c25` | Yes |
| `AGENTS.md` | `baedb46398d705abc17952a99f20e5267fd5dc96918e24c055ebd639174b615d` | Yes |
| `workplans/active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` | Yes |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_36.md` | `7e94a8d64a688761c4d7c8aeaa94ad4c6b76d0a3d05a5bdeb7554e67f233e7c1` | Yes |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_38.md` | `74d0c358f0cdec2c2da4db55008c4ec559e0fa748f5ed53b832f5cca5cf9c543` | Yes |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_42.md` | `4e2446991fd61fccf136dd8ac589be7a859f172b23c6b444fb8c510f5418405a` | Yes |
| `workplans/active/UPMS_Slice_1a_Core_Increment_1_Astra_Review.md` | `5e2b9d0470e5d360673ee2741c90e08182c4755d6a24fe013f8c79f40d7ebec9` | Yes |
| `src/upms/README.md` | `db582d263522e6657f15417217c6cf0a3734cf4effabf632c0b788fe499e0ee6` | Yes |
| `src/upms/ids.py` | `325de159e2d876e1bc23d8aab24546b6388b0f8df61af2ca7cd5f03c605df44d` | Yes |
| `src/upms/errors.py` | `c12da00bc3b303ee05f8eb54cac252f096bf76fb9994deaf4fb88afa89927b35` | Yes |
| `src/upms/canonical.py` | `e1cb369281a91bce28ce9dccc372d84830b83e6722be6d0d10bb493589f43074` | Yes |
| `src/upms/crypto.py` | `c327d7f338c78195f4abb1d355dbe5beafedd9eae7ce6840fd52c81325ef5673` | Yes |
| `src/upms/committer.py` | `5558baa716e3db817b7ebabea6930ec0d346c9429711470d905d778a1302db67` | Yes |
| `src/upms/bootstrap.py` | `451f943c0dbb9ea9df582d17f421c2de09da244d06b65ac406a08dccc2733976` | Yes |
| `src/upms/bcp47.py` | `924f932f4a2dbff09e70a70f53942ee12447802c8969f8f06d7c268e1f7cecda` | Yes |
| `src/upms/db/migrate.py` | `4397e47803579c49d25a04b53818f6577ff718c2ad6d360ff1a603b0b6a79ce4` | Yes |
| `src/upms/db/migrations/0001_canonical.sql` | `ef04fdb55b27fe45f4b245acff42fc77b5ddf529a810bb7afd4a51fb8adf4deb` | Yes |
| `src/upms/recovery_log.py` | `09b1b15936e87e3b8e53eab2175d5e231afbdb419b53cab34f78aa37d0a8de0d` | Yes |
| `src/upms/logged.py` | `7e2d1a1694d98a6e22ec80eacbc45abaf1148dcf40d61707a2464a032338a3f5` | Yes |
| `src/upms/objectstore.py` | `fdc239e06a8c62d8556856c3b21cd8313f754f1dfe55eb60a3ab0e4e175cb821` | Yes |
| `src/upms/lang.py` | `72a3fa8589bcd9228e236ade6a432f003d73a5c61e2cc497ec5b1d4ad3a8eb8a` | Yes |
| `pyproject.toml` | `ad9ebc19fc47202ea8aacf5f358b957ca7e02f004c4814247a2ed738dd9c7d99` | Yes |
| `tests/README.md` | `96c79b3293a6777a1dcd6f0215ee67444f18d06ff5e64cae440da16d3165f0e3` | Yes |
| `tests/base.py` | `ea5baf05ce8921fff9e48709edacf5628d9ac7165ad6435486ade35f84767f64` | Yes |
| `tests/pgcluster.py` | `8339f21339599d4277cb452900d744152e441da99448411b0c723bebb0cd3124` | Yes |
| `tests/test_migrate.py` | `6bb399fee096ed9fbdab6815a43e58a764741b6cb4e3c66faaef34b119f8b0a0` | Yes |
| `tests/test_structure.py` | `98249c9c1cabb0f24c53024cdf51191c7ca4c107bb262f8aa495a929a0672b76` | Yes |
| `tests/test_committer.py` | `375d694a7811a029d0ac08f24d8f714f9e5f10b8d8e866a78ad0174ec218c7a7` | Yes |
| `tests/test_bcp47.py` | `44921cfcf35d933402f356c969dac8630b4b976bde80134f035f22236fd2b227` | Yes |
| `tests/test_recovery_log.py` | `e1dad6d1cf72acdb2b9c0425b39c9380ff07219e993cfb0afe554b1e7ff69b08` | Yes |
| `tests/test_logged.py` | `ec01b8cecdc7e932f5beddd602ce5563dee05e9a4f88a2101325cd48f06210bf` | Yes |
| `tests/test_objectstore.py` | `d13dddac086597e78a46ec37c176d36c039cbf18426780e879af4b8a4e75c2be` | Yes |
| `tests/test_lang.py` | `946c6d00e9830dd46bccb1df0e2c54cb9aeaac7d24f675a345addb535583f110` | Yes |
| `probes/gate0/p1_migrations.py` | `b34ff0d8cebe815d35e72499b65663a6cae688d080a186475146bc6f29135909` | Yes |
| `probes/gate0/results/p1_migrations.json` | `b43be8e69ae2cbe7e88dcf3f43f13e22bb9a309d19ecf7e5b4c8627aea03bb79` | Yes |
| `probes/gate0/README.md` | `5d5e92a9074704ebd94a13d19f2179a89e9ec2ca0eed5b5d506e517aae2c9b7a` | Yes |

Additional governing input:

| File | Verified SHA-256 | Binding/read extent |
| --- | --- | --- |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Matches ratification; §§5.6, 5.9, 12.4 and selected §14.2 constraints |

**Read in full:** submitted implementation modules, SQL, tests, implementation README, previous review, ratification record, probe script, probe JSON and probe README.

**Selected specification reading:** D4 §§2–8, 9.1, 13–15, 18 and 22–24; evidence principles, harness, S-1/S-5/S-6/S-7, T10, C-1/C-2, ML-1, RL-1, T13, X22/X23, relevant extensions and §14 clause-inventory rows. Profile host, languages, storage, secondary-node, KMS and feasibility-probe clauses were examined.

**Not comprehensively read:** remaining D4 and evidence sections, the complete D3 manual and annexes, D1/D2, underlying ratification evidence, dependency lockfiles, other probe results, or files outside this package. No live database, recovered database directory, raw acknowledgement ledger, author test-run logs or mutant artifacts were examined. External references consulted were Python’s low-level file-I/O documentation and RFC 5646.

## SERIOUS CHALLENGE

### SC-I2-01 — Blocking: accepted D4 gives incompatible startup dispositions for failed preconditions

**Owner:** D4 specification, with dependent evidence and implementation.  
**Locations:** D4 0.36 §14.2, lines 544–553; §14.4 step 3, lines 581–585.

Section 14.2(d) directs an unresolved operation without an idempotency row through steps 3 and 4 against current canonical state. Step 4 writes a terminal `void` when preconditions fail.

Section 14.4 instead contains the scope when an undecided entry has no row and its preconditions fail, and explicitly says startup resolution applies that same rule.

**Counterexample:** An authenticated permission operation expects revision 1. Its canonical transaction never commits. At startup the scope is at revision 2 and no idempotency row exists for the entry. Following §14.2 produces a durable `void/revision_changed`; following §14.4’s explicit startup instruction produces containment, `restore_unresolved`.

`resolve_unresolved()` currently takes the first interpretation when supplied the original request. That choice cannot adjudicate the accepted-text conflict.

**Bounded resolution:** The D4 owner must distinguish ordinary startup from recovery against an earlier cut, or specify one common decision rule. Reconcile §14.2, §14.4 and their evidence cases in a separately reviewed revision. Do not resolve this by silently choosing the convenient paragraph. The independent implementation failures below establish NO-PASS regardless of that decision.

## Findings

All counterexamples below are source-derived trajectories, not executed results.

### F-I2-01 — Blocking: the BCP 47 repair is disconnected from canonical writes

**Locations:** `src/upms/db/migrations/0001_canonical.sql:226–228`; `src/upms/committer.py:106–116`; `src/upms/bcp47.py:28–41`; `tests/test_bcp47.py:17–32`.  
**Contract:** D4 §5.2; previous F-I1-08.

The new validator is called only by tests. The SQL constraint is deliberately permissive, and `Txn.insert()` never invokes the validator.

**Counterexample:** Use the existing canonical insertion path to insert a valid, nonoverlapping span with `language="de-419-DE"`. The SQL expression accepts it and no application check rejects it. This is the original invalid-tag counterexample: RFC 5646 identifies it as invalid because it contains two regions. [RFC 5646, Appendix A](https://www.rfc-editor.org/rfc/rfc5646.html#appendix-A)

The repair does remove the rejection of `x-whatever`. It does not close the invalid-tag admission defect.

**Bounded repair:** Enforce the validator at the actual canonical span-write boundary, or provide equivalent database enforcement. Add a test through that boundary proving invalid tags cannot persist. A helper-only test cannot establish this property.

### F-I2-02 — Blocking: startup cannot resolve an entry from its durable state alone

**Locations:** `src/upms/logged.py:194–228`; `tests/test_logged.py:149–163`.  
**Contract:** D4 §14.2(d).

**Counterexample:** Both copies durably hold a permission operation. Crash before its canonical transaction. On restart, the database is intact and the entry’s preconditions still hold. `resolve_unresolved()` returns `(position, "unresolved")` because its default callback returns `None`. Repeated startup resolution never completes it unless the client’s original request is supplied again.

The test explicitly accepts this outcome, then supplies the missing request from test memory. That memory is precisely what the crash can lose.

The callback also introduces a binding defect: its principal, request ID and arguments are not verified against the authenticated entry. Supplying the correct arguments under another request ID can associate the entry’s effect with the wrong canonical retry identity. The startup fixtures themselves use an argument binding of `b"0" * 32`, rather than the actual argument digest.

**Bounded repair:** Make resolution operate on the authenticated request binding and replayable state without needing unavailable plaintext request identity. Reconcile the canonical idempotency representation accordingly. Validate any supplied retry material against that binding. Test restart with no callback and separately test mismatched callback/retry data.

### F-I2-03 — Blocking: changing arguments while a request is pending creates a second operation entry

**Locations:** `src/upms/logged.py:87–118,150–156`; `src/upms/committer.py:371–376`.  
**Contract:** D4 §§6.2 and 14.2.

`_unresolved_for()` compares the entire binding, including the argument digest. It never detects an existing pending request identity with a different digest.

**Counterexample:**

1. With the off-site copy down, request `R` with permission list A leaves operation entry E1 locally and returns pending.
2. Retry `R` with permission list B. There is no canonical idempotency row, and E1’s full binding differs, so E2 is appended.
3. Restore the copy and retry B. E2 commits and is decided.
4. Resolve E1 using its original request. The committer finds R’s different digest and raises `idempotency_conflict`; E1 receives no decision.

One request identity has acquired two operation entries, with the first stranded.

**Bounded repair:** Identify pending requests by principal and keyed request identity first; compare argument bindings separately. Reject changed arguments before appending another entry. Test changed-argument retries both during and after an outage.

### F-I2-04 — Blocking: pending operations can resolve out of position order

**Locations:** `src/upms/logged.py:91–118,150–156,205–228`.  
**Contract:** D4 §14.2 outage handling; evidence X22.

**Counterexample:** While the copy is unavailable, requests A and B append E1 and E2 for the same scope; both prepare against revision 1. Restore connectivity and retry B first. `flush_pending()` replicates E1 and E2 in order, but `run()` then commits and decides E2 immediately. E1 remains unresolved. Retrying A later encounters a changed revision.

Transport order has been preserved, but **operation resolution order has not**. X22 explicitly requires resolution in position order. Startup also continues past an entry whose callback returns `None`, allowing later entries to be resolved first.

**Bounded repair:** Have the existing resolver complete or explicitly contain earlier unresolved operations before later logged operations proceed. Do not equate flushing bytes with resolving operations. Test two pending permission revisions with retries arriving in reverse order.

### F-I2-05 — Blocking: file-copy writes can acknowledge incomplete or unsynchronized entries

**Locations:** `src/upms/recovery_log.py:198–215,217–234,324–330`.  
**Contract:** D4 §14.2 steps 2 and 4, authenticated-presence recovery.

Both append and replacement call `os.write()` once and ignore its returned byte count. Python documents that this return value is the number of bytes actually written. [Python 3.12 `os.write`](https://docs.python.org/3.12/library/os.html#os.write)

**Counterexample:** The operation entry and canonical transaction complete. While replicating its decision to the submitted file-copy implementation, the write returns fewer bytes than the frame length and `fsync()` succeeds on that prefix. `FileLogCopy.append()` returns success, `_offsite_head` advances, and the caller receives success although the off-site copy lacks a complete authenticated decision.

There is a second durability gap: if a complete write is followed by an `fsync()` failure, retrying the same position returns at line 205 without retrying synchronization. Readable matching bytes do not establish successful durability.

A short write in `replace_from()` can additionally replace an intact authenticated prefix with a truncated file.

**Bounded repair:** Complete and check every write, reject zero progress, and establish durability before every successful acknowledgement, including matching-entry retries after uncertain durability. Verify a replacement before publishing it. Add short-write and post-write synchronization-failure cases through the real file-copy owner.

### F-I2-06 — Blocking: permission entries can put arbitrary payload in both recovery-log copies

**Locations:** `src/upms/logged.py:259–272,289–293`; `src/upms/recovery_log.py:90–108`.  
**Contract:** D4 §14.1; evidence S-6.

`PermissionRevision.prepare()` checks `who` and `rights` but carries the original dictionaries unchanged.

**Counterexample:**

```json
{
  "scope_id": "<existing scope>",
  "entries": [
    {"who": "owner", "rights": "rwcm", "note": "private payload"}
  ]
}
```

This passes validation. The `note` is serialized in plaintext inside `replayable_state.entries`, replicated to both log copies, and stored in the permission row. Authentication does not encrypt or remove it.

The generic void-receipt builder has a related future-contract hazard at `logged.py:181–183`: every string field is labeled an identity, so a string-valued `fresh_preview` would be copied into the log.

**Bounded repair:** Build a closed, content-free permission representation rather than retaining arbitrary caller fields. Reject unknown fields before logging. Construct terminal receipts from typed, explicitly allowed identity fields, not from “all strings.” Scan both copies in a discriminating extra-field and string-preview test.

### F-I2-07 — Blocking: step 1 omits existing authorization and caller-precondition checks

**Locations:** `src/upms/logged.py:87–110,249–272`; `src/upms/committer.py:343–346`.  
**Contract:** D4 §14.2 step 1 and §6.2.

The prepare phase receives no principal and does not invoke the handler’s existing authorization check. It also replaces a caller’s expected revision with whatever revision it reads.

**Counterexamples:**

- At scope revision 2, submit a permission update with `expected_revision=1`. `prepare()` ignores that field, records precondition 2, and the operation can commit revision 3.
- Submit an otherwise valid permission request with an empty `request_id`. An operation entry is appended before `Committer.commit()` raises `ValueError`. The durable entry has no terminal resolution path for that invalid request.
- A known nonowner principal can cause a permission operation entry to be logged before `authorize()` eventually refuses it.

These findings do not require implementing the deferred full authorization/session service; the submitted handler already owns a limited authorization check.

**Bounded repair:** Validate request shape, current authorization and caller-supplied expected revision before appending. Preserve the expected revision in the entry and recheck it under the fence. Add stale-client-revision, invalid-request-ID and initially unauthorized cases.

### F-I2-08 — Blocking foreclosure: `PermissionRevision.apply()` cannot re-establish a decided restriction when its canonical revision rows are missing

**Locations:** `src/upms/logged.py:18–19,274–295`.  
**Contract:** D4 §14.1; §14.4 step 3; evidence T13(e). Restore execution itself remains deferred.

The entry contains the complete permission list, but the function advertised for restore insists that the current canonical revision equal its original live precondition.

**Counterexample:** A committed log entry carries permission revision 2 and its complete restrictive entry list. The restored scope exists, but the permission-revision rows are missing—the T13(e) case. `max(revision_no)` returns `None`, and `apply()` raises `not_found_or_unauthorized` instead of re-establishing revision 2 from the entry.

Likewise, replay against an already-present revision 2 raises `revision_conflict`, rather than preserving/reasserting the decided state idempotently.

**Bounded repair:** Separate checking an undecided live operation’s preconditions from applying an authenticated, already-decided effect. The latter must use the entry’s state and identities, honor newer revisions, and be idempotent. Do not weaken the live precondition check to achieve replay.

### F-I2-09 — Blocking: publication does not verify the staged bytes on the successful new-object path

**Location:** `src/upms/objectstore.py:130–153`.  
**Contract:** D4 §8.2 steps 4–7; §22 verified object storage.

**Counterexample:** Stage bytes A successfully. Before publication, the staged file is overwritten or corrupted to B. With no committed target present, `publish()` hard-links B into the committed namespace, removes the staging name and returns success. It never compares B with `staged.digest`.

`get()` subsequently detects the mismatch, but publication has already reported success for the wrong bytes. The existing corruption test modifies the object only after publication.

**Bounded repair:** Verify the exact file being published against its staged digest and size, and prevent substitution or mutation between verification and publication. Add corruption and replacement cases between `stage()` and `publish()`.

### F-I2-10 — Blocking: a constructed staging handle escapes the store

**Locations:** `src/upms/objectstore.py:48–53,130–153`.  
**Contract:** Object-store confinement requested in §2.3 of the review request; D4 §3.2.

Only the destination unit is validated. `Staged.path` is trusted as an arbitrary filesystem path.

**Counterexample:** Construct `Staged("/outside/file", valid_unit, digest, size)` for a writable regular file on the same filesystem and pass it to `publish()`. The function links that external file into the object store and then unlinks its original name. No check requires the source to be a run-owned file in this store’s staging directory.

This is an internal API confinement failure, not a claim that an external attacker currently has access to the unimplemented transport.

**Bounded repair:** Resolve staging handles through the owning store, validate their run/unit identity, and operate relative to the staging directory with protection against symlink/path substitution. Add cross-store and external-path cases; rejecting `../` in the unit name does not test this boundary.

### F-I2-11 — Blocking: I-12 removes required language boundaries and loses the Simplified Chinese routing distinction

**Locations:** `src/upms/lang.py:18–21,49–75,85–112`; `src/upms/README.md:51`.  
**Contract:** D4 §8.3, with §9.1 as a later-contract dependency; evidence ML-1/V-10.

Two concrete problems remain:

1. **Language-run boundaries:**  
   `The recovery log is durable. Le journal de récupération est durable.`  
   is one Latin script run. `tag()` necessarily emits one span regardless of the detector’s choice. D4 requires splitting at language-run boundaries as well as script boundaries.

2. **Chinese routing:** The implementation emits Chinese as `zh` with script `Hani`. D4 §9.1 selects the pilot Chinese analyzer for `zh-Hans`, or `zh` with script `Hans`. Thus the submitted representation cannot select that specified route, even for the Simplified Chinese sentence in `test_pilot_languages`. Treating every `zh/Hani` span as Simplified Chinese later would instead conflate the Traditional Chinese fallback.

The script-run loop does preserve disjoint UTF-8 byte ranges covering valid input text. That positive property does not supply the missing language distinctions.

The two-detector confidence rule was not executed or calibrated in this review. I do **not** claim an observed specific misclassification at confidence ≥0.8. The tests’ few sentences cannot establish that the substituted pilot-only score has the required discrimination across ambiguous and mixed inputs.

**Bounded repair:** Preserve language-run segmentation and the script distinction needed by the accepted analyzer contract. Evaluate the complete tagging/confidence procedure on fixed positive, ambiguous and mixed-language cases. If either requirement is to be removed, revise the owning contract rather than accepting I-12 as a concretization.

### F-I2-12 — Nonblocking: I-5 incorrectly says acquisition does not wait for the old transaction

**Locations:** `src/upms/README.md:44`; `src/upms/committer.py:214–224,290–302`.

**Counterexample:** The old committer holds the `committer` row lock inside a stalled canonical transaction. After lease expiry, the successor terminates the old advisory-lock connection. Its `acquire()` then executes the generation-incrementing `INSERT … ON CONFLICT DO UPDATE` on the same locked row. Acquisition waits there; it is not merely the successor’s first later commit that waits.

This does not establish a fencing-safety failure.

**Bounded repair:** Correct I-5’s liveness description. Test acquisition while an old canonical transaction is stalled before claiming stronger takeover behavior.

## Disposition of increment 1 findings

“Closed” here means the original counterexample is removed within this review’s bounded scope. It does not mean the tests were independently executed or the entire associated evidence case is qualified.

| Previous finding | Disposition | Repair and test discrimination |
| --- | --- | --- |
| **F-I1-01** | **Closed** | The stored digest is now HMAC-bound to tenant, principal, request and arguments. The named test would reject restoration of the raw argument digest and checks key dependence. Deployment and durable provisioning of the request key remain deferred. |
| **F-I1-02** | **Closed for the two reported trajectories** | Invalidation counts force an overlapping unwrap to be retried; transaction-local copies carry expiry timestamps. The two named tests discriminate removal of those repairs. This is not qualification of all future worker/release cache paths. |
| **F-I1-03** | **Closed** | The runtime role can read migration metadata and `acquire()` checks it. Tests exercise runtime access and unknown-version refusal. Changed-definition and pending-version coverage through the runtime role is less complete than the original requested matrix, but the inspected path shares the checked implementation. |
| **F-I1-04** | **Closed** | Authorization runs before a stored result is decrypted or returned. The replay test would fail if replay again bypassed that phase. The preliminary internal row lookup does not itself release the result. |
| **F-I1-05** | **Closed** | Both terminal paths use the supplied result identity. The test checks success and void identities. Increment 2’s recovery defects are separate. |
| **F-I1-06** | **Closed within the stated foundation scope** | I-3 now separates pending acknowledgement from the committed restriction. The named test detects permanent storage of pending errors. It does **not** test preservation of an actual committed barrier; that integration remains deferred and must not raise the acknowledgement failure inside a transaction that should survive. |
| **F-I1-07** | **Closed** | `release` is an accepted common record kind and its subtype references the common row. The construction and orphan tests discriminate reversal. |
| **F-I1-08** | **Open, blocking** | Valid private-use tags are no longer excluded, but invalid tags still pass canonical writes because the validator is disconnected: F-I2-01. The helper tests do not discriminate that bypass. |
| **F-I1-09** | **Closed for the reported deletion state** | A null-content result returns its surviving outcome/error receipt. The named test would fail under the previous implementation. Separately, `open_result()` also labels a missing live key as content deletion; no test establishes that such absence always proves intentional deletion. |
| **F-I1-10** | **Closed** | I-1 now assigns declarations to their enclosing record revision. This is a textual correction; no runtime test is claimed. |
| **F-I1-11** | **Closed within P-1’s stated bounds** | The probe now compares result identity, position and decrypted structured result against the acknowledgement ledger, and includes order checks in its reported verdicts. The retained JSON reports no discrepancies. |

## Admissibility of readings I-1 to I-13

These judgments do not constitute owner ratification.

| Reading | Admissible? | Judgment |
| --- | --- | --- |
| **I-1** | **Yes** | Grouped authenticated encryption and the corrected enclosing-record deletion-unit mapping preserve the specified semantics. |
| **I-2** | **Yes** | Keyed lookup representations are consistent with protected identifiers. Rotation and exact lookup behavior remain later obligations. |
| **I-3** | **Yes, within its stated scope** | Terminal operation results are distinguished from availability, delivery and pending-acknowledgement outcomes. Future codes must be classified deliberately; omission from the current allow-list cannot waive §6.2 for a new terminal result. Barrier integration remains unqualified. |
| **I-4** | **Yes** | A separate result table and deletion unit are an admissible physical layout. |
| **I-5** | **Not wholly as written** | The fencing strategy is admissible. The acquisition/liveness claim is false: F-I2-12. |
| **I-6** | **Yes** | The scope wrapping-key reference is an admissible physical detail. |
| **I-7** | **Yes** | Supporting principal/session tables and append-only group history implement required state. |
| **I-8** | **Yes** | The timestamp is explicitly a fence-time observation; positions order commits. |
| **I-9** | **Yes** | The spellings preserve the specified channel and archive-state meanings. |
| **I-10** | **Yes** | Sorted JSON over a bounded value domain is an admissible canonical serialization. Operation contracts must preserve their values within that domain. |
| **I-11** | **Yes, development only** | The local store is explicitly nonqualifying and does not replace the required KMS/secondary-state evidence. |
| **I-12** | **No** | Omitting language-run boundaries changes §8.3, and collapsing Chinese scripts loses the distinction used by §9.1. The confidence procedure also lacks sufficient discrimination evidence. |
| **I-13** | **Yes, as a protected comparison representation** | The keyed tenant/request binding removes the reported plaintext guessing oracle. Its provisioning, recovery and rotation must preserve retry identity; the present startup implementation does not yet reconcile it with recovery-log bindings. |

## Evidence assessment

The package contains **72 test methods**. That source count is consistent with the author’s reported 72 passing tests, but it is not execution evidence. The reported hand-mutant failures were not independently reproduced; mutant definitions and run logs were not supplied.

The tests provide useful focused evidence, with these material limits:

| Area | What the inspected tests discriminate | What remains unproven or incorrectly accepted |
| --- | --- | --- |
| Increment 1 repairs | Raw digest regression, overlapping unwrap invalidation, transaction TTL, runtime schema check, authorization before replay, result preallocation, pending-error recording, release linkage, deleted-result receipt | BCP validation at canonical writes; actual barrier acknowledgement integration |
| Recovery framing | MAC tampering, wrong key, truncation, chain reorder, position conflict | Short writes and uncertain synchronization; content-free field schemas |
| Reconciliation | Local torn tails, off-site-only entries, authenticated conflicts | Crash/failure during replacement, invalid off-site suffix handling, real secondary service and deadline |
| Logged operations | Normal log-first flow, copy outage, pending decision, a synthetic stale precondition, decision from a committed row | Autonomous startup without original requests, binding verification, pending argument conflicts, ordered resolution, stale caller revisions |
| Exactly-once decisions | `resolved()` detects an already-written duplicate decision | The duplicate test intentionally writes both decisions first; it does not prove the writer prevents duplicate durable decisions |
| Object store | Normal staging/publication, existing-object conflict, corruption detected on read, explicit expiry sweep, simple name rejection | Prepublication corruption, forged staging handles, concurrent filesystem substitution, assembled capture/startup recovery |
| Language tags | Selected English/Chinese/French examples, byte coverage, script splitting, determinism | Same-script language runs, Simplified/Traditional routing, broad confidence discrimination |

The test for startup without a canonical commit is especially weak as acceptance evidence: it asserts the unresolved outcome, then supplies the lost request externally. It therefore encodes F-I2-02 rather than detecting it.

The remaining deferred work—full capture, authorization, release rights, restore, network replication, qualifying KMS and deployment—is not itself used as a counterexample. The findings concern implemented behavior or an explicit later-contract foreclosure.

### What the rerun P-1 JSON supports

The retained JSON reports:

- PostgreSQL **16.15**, psycopg **3.3.8**, and the matching current migration digest;
- checksums, synchronous commit and `fsync` enabled, with `wal_level=replica` and socket-only listening;
- migration to version 1 in **0.67 s**, followed by a no-op rerun;
- five interrupted-migration rounds, each recovering at version 0 with zero UPMS schemas and then migrating successfully;
- **149, 165, 130, 185 and 177** newly acknowledged requests: **806 total**;
- zero missing acknowledged request rows or event identities;
- zero result-reference, commit-position or decrypted-result differences;
- increasing positions in acknowledgement order;
- a checksum scan reporting zero bad checksums.

The comparison loop at `p1_migrations.py:207–218` now checks the substantive F-I1-11 counterexample. Result corruption that remains decryptable would produce a mismatch; undecryptable corruption would prevent a successful report.

This supports the probe README’s bounded migration/process-kill claims. All five migration kills landed before commit; there is no sampled post-migration-commit crash. The “complete schema” alternative is checked by version and schema count, not full structural equivalence.

The JSON does not independently establish its generation history, the live host’s present settings, power-loss durability, node-loss durability, payload-object recovery, recovery-log durability, replicas or a qualifying KMS. Raw acknowledgement files and recovered database contents were not inspected. The probe exercises database commits and protected result records, not the assembled capture pipeline.

## Decisions

### Increment 1 as repaired: **NO-PASS**

Within D4 0.36 §3.2, §5, §6.1–§6.3 and §15’s stated increment scope, **F-I1-08 remains open**. A canonical span can still persist the original invalid tag because no production write path calls the new validator.

The other original findings are closed only to the bounded extent recorded above. I-5 also needs its nonblocking liveness statement corrected.

### Increment 2: **NO-PASS**

Concrete independent grounds include:

- startup requires lost request material instead of completing from durable state;
- pending retries can create conflicting operation entries;
- later requests can resolve ahead of earlier pending entries;
- short file writes can be acknowledged as durable complete decisions;
- permission entries can persist arbitrary payload in the recovery log;
- stale caller revisions are ignored;
- the advertised replay application cannot re-establish missing permission revisions;
- publication can commit substituted staged bytes and accepts external staging paths;
- language tagging omits required boundaries and the pilot Chinese distinction.

SC-I2-01 additionally requires owner resolution before the failed-precondition startup branch can receive a conformance judgment.

Neither verdict changes accepted authority, accepts an implementation reading on the owner’s behalf, nor supplies Gate 0 or Gate 1a-core qualification.

## Disclosure of this review’s own work

**Material findings:** SC-I2-01 and F-I2-01 through F-I2-12. No empirical scientific-result or scientific-method finding is asserted.

**Realized results:** I reviewed the supplied P-1 JSON and its generating code; I did not produce or rerun the probe. I examined settings, migration binding, acknowledgement counts, recovery comparisons, checksum output and verdict predicates. I did not examine raw acknowledgement ledgers, recovered database contents, live host state, author test/mutant logs or earlier probe outputs. Materiality was assessed against the requested conformance, confidentiality, durability and P-1 claims.

**Variants:** I reviewed one supplied implementation candidate and one retained probe-result artifact, comparing repairs with the previous review’s recorded counterexamples. I evaluated the hypothetical input, crash, retry and I/O trajectories stated above analytically. No executable variant, mutation run, parameter sweep, detector experiment or held-out evaluation was performed. The author’s reported mutants establish only a reported lower bound on their variant history; selection history and earlier attempts are unknown.

Historical memory was used only for review discipline. Current authority and package identities were independently rebound. This response is intended for the review-record destination specified by the request; filesystem persistence by the saving harness was not verified.

