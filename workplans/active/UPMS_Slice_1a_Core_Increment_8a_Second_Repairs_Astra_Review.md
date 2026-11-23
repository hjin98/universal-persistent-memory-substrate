# UPMS Slice 1a-core Increment 8a Second Repairs Review (Astra)

## 1. Reviewer, authority and method

**Reviewer:** GPT-6 Astra, OpenAI family, through the Codex agent harness.  
**Date:** 22 November 2026.  
**Governing method:** SSDP 7.2.1, explicitly assigned by the approved workplan.

This review is outside the Claude author’s model family. It is not blind: I read both previous Astra reviews and the repair descriptions. Shared OpenAI-family blind spots remain possible.

I used read-only source inspection, documentary review, hash calculations and static inspection of test and mutant definitions. **I ran no tests, launched no product process and changed no files.** No subagents were used.

D-183 approves the workplan; its §4.1 limits this decision to increment 8a. No evidence case closes here.

## 2. Files and hashes

All **35 supplied file hashes matched**, both initially and at the final recheck. Paths below are repository-relative. Hash verification establishes identity, not correctness or complete semantic examination of every file.

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f  workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md
bb8605d6059e2a53e845b18a7407ef664797d708493eed589aa224286b5106d4  src/upms/README.md
dd7a31fa0691355ebbc42ccd433c02b73c1cf4626d676bf162bf46976d4d504a  src/upms/db/migrations/0006_instance_config.sql
2ec4d02e876e2f9782116540b2059062ced85a4a9be40eb332bd939f9848e0af  src/upms/db/migrate.py
c559b2e67a35317da98585d3b4d01148cd19d69309ecb396b99136afb3a0c264  src/upms/config.py
73b437a10bae8f9249cf93a9c667e44a7861bcda2762790e8fd9afaf00aa657c  src/upms/tokens.py
811f073b34f10a8d89307a7f651810902a90bed9511ab6999985c5f3257d7dc8  src/upms/daemon.py
e53e286f6df7cb078871c9a36c5c8e6c59ae9c16663943b3a733b0c09c6a3e67  src/upms/client.py
e4f19d39e33b1bbc6ebad9adfe088c31a5ffa2fa2162131592661376c5a6ffd9  src/upms/cli.py
7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7  src/upms/credentials.py
7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512  src/upms/sessions.py
9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98  src/upms/capture.py
2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15  src/upms/committer.py
e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be  src/upms/authz.py
934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c  src/upms/errors.py
3b40e2002548a6c762de6fdea36196d50500f2b35eac899c0a2564880f3285ff  tests/test_daemon.py
82d797acc36beceab76058438d4262981ccb165e591be9691e98e4a773f1d36f  tests/test_migrate.py
ca82152de61189045a9790778e1dd4891b00ab0cbd11e952f2ff8df8a60c4675  tests/test_structure.py
abb2a62b9ef935372968fe5a38b06d7ea2c206db86d26be991dc39977feddf5e  tests/review_mutants.py
c5f137936f7517486f4963a3499252140775010189cb53d36f167f543739b601  tests/review_mutants_result_increment_8a.md
1d3a705c72a02b39049c9424540afffb3de0c47bfc222496e63b99ab80a94ef1  tests/review_mutants_result_increment_8a_repair1.md
b2ca355204d0197b33bd7840d874918b1875b34e4caf48a29f7488b7133c866b  workplans/active/UPMS_Slice_1a_Core_Increment_8a_Astra_Review.md
c688bc47793828716f15876a2781d16ae6a93e32919b317eb71c5abb436dfc7f  workplans/active/UPMS_Slice_1a_Core_Increment_8a_Repairs_Astra_Review.md
9fdd4e921ee75d9b0bf8bb99b742173b59a5be2a280c48a55368f8593dd6ff05  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_8a_Repairs.md
6de8fd742b4f2d2f5d9166be554fcc81cc8fe0eb013c0cd5abb63221f0cd404a  tests/review_mutants_result_increment_8a_repair2.md
8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee  src/upms/crypto.py
835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845  src/upms/restore.py
1038637824406bc99e7b5aed38a1f0dd55794c6fcd5aba3ac7743531539e7873  src/upms/protocol.py
9e0ae23d065effd894d29be88837e53e91f3352b9468676c575b859a38b99fab  tests/README.md
85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3  tests/base.py
```

The current request and additional source, authority and historical records inspected or searched:

```text
b3e62a791d99a1c695015249b0449fa3aaed8072756f2f1f19a369523683daa0  workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_8a_Repairs_2.md
c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9  src/upms/bootstrap.py
e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec  tests/test_committer.py
ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03  src/upms/db/migrations/0001_canonical.sql
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40  workplans/active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md
e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e  workplans/active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md
af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf  workplans/active/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9  workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md
ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89  workplans/active/UPMS_R19_R20_Item_Closure_Astra.md
2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51  workplans/active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md
d273d782411d992b8cf152c1d99add8d2b31d3bfcca8c25dab4da6c563f9db9a  history/SEMANTIC_EVOLUTION.md
```

I independently recomputed the runner’s source-tree digest:

```text
5af865b8dc104b643a22bd18acff624afc6e1b44199909e0c7630c3b533e0728
```

It matches the second-repair mutant record. All **21** recorded edit digests match their definitions, and each replacement anchor occurs exactly once. I obtained these results by parsing and hashing files, without importing or running the mutant runner.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to accepted authority is established.**

The blocking finding below concerns D4’s use of an existing takeover operation while deciding whether bootstrap is admissible. The committer’s fencing behavior is coherent with D4 §6.1. Bootstrap invokes it too early for the refusal guarantee it claims.

Previously recorded challenges, deferrals and qualification obligations remain attached. This review does not close them.

## 4. Disposition of F-I8AR-01 and F-I8AR-02

| Finding | Disposition |
| --- | --- |
| **F-I8AR-01 — recovery-log key overwritten on refusal** | **The original destructive-key counterexample is repaired.** `daemon.py:417–424` checks for principals and exclusively creates the store before writing the generated log key. `crypto.py:91–100` does not open an existing store for modification. A provisioned database with a missing store refuses before recreating it. However, the stronger claim that refusal leaves an existing instance unaffected remains false because acquisition can fence its live daemon; see F-I8AS-01. |
| **F-I8AR-02 — failed startup outside cleanup** | **Repaired within the stated stop-request limit.** In `daemon.py:448–454`, ownership is recorded before `pg_start`, inside the outer `try/finally`. In `cli.py:92–106`, `pg_start` is also inside cleanup. An exception from startup therefore leads to a stop request. Successful shutdown is not guaranteed, as revised I-72 now acknowledges. |

The original F-I8A-01 through F-I8A-06 dispositions remain applicable: restricted path syntax and quoted connection strings; explicit configuration digest comparison; core-process bootstrap ownership; omission of raw receipt positions; the bounded inline-frame repair and declared-file deferral; and strict integer schema validation.

### Refusal order and partial initialization

The three checks do **not** precede every persistent change:

- `Committer.acquire()` inserts the tenant metadata row if absent and writes the committer generation, holder and lease.
- Against an expired holder, it can also terminate that holder’s advisory-lock connection.
- Only afterward does bootstrap inspect `canonical.principal` and claim the key-store path.

The first point alone could be handled by narrowing “writes nothing” to the protected state actually preserved. The second has an operational consequence and is the blocker below.

The deliberately non-resumable **fresh** bootstrap is otherwise a reasonable bounded policy. Failure after the exclusive claim can leave a new store, some newly created credential files, or provisioned principals without configuration revision 1. The code does not promise rollback, and a subsequent bootstrap refuses the residue. Explicitly removing that incomplete new instance and initializing again is sufficient; a bootstrap recovery framework is unnecessary.

Credential publication uses exclusive file creation, so it does not overwrite existing credential files. This does not establish that every malformed or manually recombined instance layout is a fresh instance, or that post-claim failures create no new artifacts.

## 5. New findings

### F-I8AS-01 — Medium, blocking: a refused bootstrap can fence a live, idle daemon

**Exact locations:**

- `src/upms/daemon.py:414–419`: acquiring the committer before checking existing principals;
- `src/upms/committer.py:68`: the 30-second default lease;
- `src/upms/committer.py:228–257`: expired-holder termination and generation advancement;
- `src/upms/committer.py:327–336`: generation check and renewal only when beginning a canonical transaction;
- `tests/test_daemon.py:448–452`: the current live-instance check;
- `src/upms/README.md:226`: I-72’s unaffected-live-instance claim.

**Binding:** increment 8a’s bootstrap refusal contract, I-72, and its interaction with D4 §6.1. This is an implementation finding, not a challenge to fenced committer ownership.

**Concrete counterexample, derived from source rather than executed:**

1. Initialize and start an ordinary instance. Its daemon acquires generation **g**.
2. Leave it running without a canonical transaction for more than 30 seconds. It still owns its advisory-lock session and serves its socket. The daemon has no independent lease-renewal loop; `ping` does not renew the lease.
3. Invoke:

   ```text
   upmsd --config <that-instance-config> --bootstrap
   ```

4. PostgreSQL is already running, so the bootstrap process does not claim cluster startup ownership.
5. `bootstrap` calls ordinary `Committer.acquire()`. Its first advisory-lock attempt fails because the original daemon holds the lock.
6. Acquisition finds the expired lease, terminates the original daemon’s lock connection, acquires the lock and commits generation **g + 1**.
7. Bootstrap then discovers the existing principal and refuses with `plan_invalid{reason: already_provisioned}`. The command exits 3 and closes its own committer.
8. The original daemon remains running with in-memory generation **g**. A subsequent `upms add` reaches `_begin`, sees **g + 1**, and fails `fenced`. Later attempts do the same until the daemon is restarted.

The recovery-log key, credentials and retained request identities remain unchanged. **Nevertheless, a refused new-instance bootstrap has disabled the existing daemon’s write service.** Restart repairs availability; it does not make the refusal non-mutating.

This follows the takeover behavior already encoded by `Fencing.test_takeover_after_expiry_fences_first` in `tests/test_committer.py:173–195`. I inspected that test but did not execute it.

**Why the supplied evidence misses it.** `BootstrapRefusal` checks the live case immediately after capture, while the lease is fresh, and then explicitly closes the daemon. It neither expires the lease before refusal nor verifies a successful write through the same daemon afterward. The final restart-and-replay assertion correctly discriminates key preservation, but would hide this availability failure. None of the three new mutants targets takeover during bootstrap admission.

**Bounded repair.** Bootstrap admission must not evict an existing holder or advance an existing instance’s generation merely to discover that bootstrap is forbidden. Use a non-takeover exclusion step, check provisioned/key-store state while holding the necessary exclusion, and enter normal committer initialization only after admitting a fresh instance. A preliminary read-only refusal check can avoid the ordinary existing-instance path, but it must not replace the synchronized recheck needed for concurrent attempts.

Preserve ordinary takeover behavior for legitimate daemon recovery. No new lease framework or upstream contract change is needed.

**Discriminating evidence.** Add an expired-but-running-holder case: attempt bootstrap after lease expiry, then perform a successful write through the original daemon without restarting it. Check that its generation and lock ownership survived. Also cover a slow first bootstrap overlapping another attempt, so exclusive key-store creation is not mistaken for protection against committer eviction.

**Why this is not only a limit.** Harmless metadata changes can be disclosed precisely. A command advertised as safely refusing existing instances should not disable a healthy idle instance before issuing that refusal. The input is ordinary use of the exposed bootstrap command, without hostile filesystem manipulation or deferred functionality.

## 6. Disposition of readings I-69 to I-72

| Reading | Disposition |
| --- | --- |
| **I-69 — Opaque tokens** | **Retain within library scope.** Tenant and kind are authenticated, principal and age are checked, and changing the server key invalidates prior tokens. No 8a operation issues one. Consumer scope enforcement, continuation behavior and retrieval integration remain later obligations. |
| **I-70 — Instance configuration** | **Retain with the previous limits.** The CLI supplies its file digest and the daemon compares it with the loaded configuration. The no-log interpretation remains limited to the current non-exposure-narrowing settings; future restrictive settings still owe §17 logging. Evaluation attachment and complete restore integration are not established here. |
| **I-71 — Socket and `hello`** | **Retain for the realized branches.** Source inspection supports peer checking before reads, both credentials, transmitter restrictions and receipts without raw commit positions. The 8 MiB frame statement remains bounded by the request’s other fields. Actual second-UID execution and increment 8b’s release/send behavior remain outside this review’s realized coverage. |
| **I-72 — Initialization and CLI** | **Partly supported; not acceptable as written.** Core-process ownership, exclusive key-store creation, the non-resumable fresh-instance policy, class-R input treatment and declared-file deferral are supported. Failed-start cleanup now supports the stop-request claim. The live-instance refusal claim fails under F-I8AS-01. “Writes nothing” also needs to account for committer metadata. |

I-72 should additionally describe the current busy outcome accurately: `CommitterBusy` produces the dedicated “instance is live” diagnostic and exit 3, whereas existing principals or a store produce `plan_invalid{reason: already_provisioned}`. This is a documentation correction, not another blocking finding.

The stop-request interpretation concerns exits that execute cleanup; it does not establish cleanup after forced process termination or machine failure.

## 7. Evidence and regression assessment

The author reports a 369-test suite with four skips, an owner-terminal Unix-socket run of 34 tests without skips, and 21 intended mutant kills. **I did not independently observe those executions.** The matching source and edit digests support the mutant summary’s identity, not reproduction of its outcomes.

The new evidence has useful, bounded discrimination:

- `BootstrapRefusal` checks a pre-existing partial store, a fresh live lease, a stopped provisioned instance, and a provisioned instance with its store moved aside. It checks preserved file bytes and request replay after restart.
- `FailedStart` checks the daemon caller using a mocked startup exception and stop recorder. It establishes the intended call path, not actual PostgreSQL timeout or shutdown behavior. The CLI cleanup change is supported here by source inspection.
- Exclusive creation supports rejection of competing claims to the same key-store pathname. No supplied concurrent-bootstrap execution establishes the entire acquisition/provisioning trajectory.
- No new test injects failures throughout the interval between exclusive creation and configuration revision 1.

For regression, I checked the changed bootstrap and startup paths, their credential and committer interactions, and the unchanged identities and relevant source paths behind the earlier repair dispositions. The new `create_new` method leaves existing `LocalKeyStore` constructor callers unchanged.

**F-I8AS-01 is a concrete regression at the integration boundary with increments 1–7’s committer.** The committer correctly fences an obsolete generation; bootstrap wrongly causes that obsolescence before refusing.

This was not a complete fresh audit of every earlier increment. The workplan’s later assembled conformance and qualification obligations remain due.

## 8. Reviewer’s findings, realized results, variants and tension search

**Material findings.** F-I8AS-01 is the material blocking finding: bootstrap refusal can take over an expired lease and leave a live daemon fenced. The original key overwrite is repaired, and the failed-start cleanup finding is repaired within its stated limit. I established no new scientific or numerical defect in accepted D1 or D2.

**Realized results and null envelope.** I produced and ran no product results. I reviewed recorded test/mutant outcomes and the existing language-tagging timing finding. Hash calculations were package-verification results only. This record supplies review evidence, not runtime qualification.

I examined selected authority clauses, refusal ordering, persistent key and credential operations, fencing, request identity preservation, startup cleanup, relevant protocol/configuration behavior, test oracles and evidence applicability. I did not measure concurrency, crash recovery, actual socket behavior, latency, resource use, retrieval quality, declaration reliability, provider behavior or cryptographic implementation correctness. Materiality was judged against the stated increment scope and applicable D4/evidence obligations. No retention or projection behavior was changed.

**Variants.** I evaluated one current repair candidate against the earlier reviews and multiple analytical failure trajectories. I examined the three recorded 8a mutant-run generations, culminating in **21 distinct mutant definitions**; repeated definitions across those reports are not additional distinct variants. I generated or executed no mutants, selected no runtime or numerical variant, and used no held-out data. Author-side development and selection history beyond the supplied records remains unknown.

### Fresh tension search beyond the previous reviews

I freshly searched Markdown under `workplans/`, `history/`, `src/upms/` and `tests/` for current and predecessor D1/D2 identities and paths, including D1 1.22/1.20, D2 1.11/1.7, `Theory_Evidence_Formulation`, `Retrieval_Method`, TE-R11, TE-R17, V4-12, V4-15, SC-P6-01, F621-01, F-D122-01 and F625-01. This identified **677 matching files**. I followed selected relevant records; I did not adjudicate every match.

I freshly examined D1 §15, D2 §14, current ratification records, the earlier findings ledger, selected subsequent dispositions, semantic-history entries, D-182 and the language-tagging finding.

| Recorded tension and binding | Retrieved entries and asserter |
| --- | --- |
| **TE-R11, TE-R17, V4-12 — D1 propagation and terminal warrant** | Astra’s core-6.25 ledger records open obligations. The Claude-recorded owner decision D-148 explicitly defers complete type-specific propagation and domain terminal warrants. D1 1.22 §15 retains related open questions. This review relies on neither capability. |
| **V4-15 — SSDS exchange vocabulary** | Astra’s ledger records it open; the Claude-recorded owner decision D-149 defers it to the integrating slice. No exchange mapping is assumed here. |
| **SC64-01–03 — historical D1/D3 challenges** | Astra’s ledger records 01 and 03 closed and 02 owner-decided, retaining the appointment-inference residual. These remain recorded dispositions, not new empirical closure. |
| **R-19, R-20 and F621-01 — inherited D3/evidence obligations** | The earlier Astra ledger records unresolved closure. The subsequent Astra item record supplies individual dispositions and residuals; the Claude-recorded core-6.26 ratification records R-20 dispositions and T148’s qualification. This review does not infer blanket qualification from those records. |
| **SC-P6-01 — D2/context accounting** | The core-6.25/D2-1.11 ratification records the authority-level response and retains operational evidence. D-182 carries that evidence to Gate 1a-core. Increment 8a does not close it. |
| **F-D122-01 and F625-01** | The ratification records retain predecessor-label and unit-label editorial debts. Neither supplies a new semantic blocker for these repairs. |
| **Language-tagging cost** | Claude’s open 19 November finding binds its recorded capture revision, D4 0.48 §§8.2–8.3 and core 6.29 §14.2. It reports single-host synthetic timings and separately labels extrapolation. D-182 retains it. I did not remeasure or close it. |

Asserter and owner identities are those stated in the records; account identity alone does not verify authorship or authority.

A fresh native GitHub issue query failed with `error connecting to api.github.com`; no suitable connected issue-search tool was available. Native issues, original owner conversations and unexamined portions of the historical corpus remain coverage limits. **No additional retrieved D1/D2 tension changes this scoped decision; this is not a claim that none exists.**

Memory guided historical lookup and review boundaries only. Decision-bearing repository facts were freshly checked.

## 9. Decision

**NO-PASS for increment 8a within its stated scope.**

The original recovery-key overwrite and failed-start cleanup findings have bounded repairs. The remaining decisive counterexample is **F-I8AS-01**: after an ordinary idle interval, a refused bootstrap can evict the existing daemon’s committer and leave subsequent writes failing `fenced` until restart.

Repair bootstrap admission so refusal cannot take over an existing holder. Narrow harmless metadata and cleanup claims precisely, without weakening the preservation of a live instance.

**No evidence case, Gate 1a-core obligation, implementation acceptance or deployment authorization closes through this review.**

