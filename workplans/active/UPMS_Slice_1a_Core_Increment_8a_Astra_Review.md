# UPMS Slice 1a-core Increment 8a Review (Astra)

## 1. Reviewer, authority and method

**Reviewer:** Codex, OpenAI GPT-6 family. Requested model: GPT-6 Astra (`gpt-6-astra`); the exact backend model identifier is not independently exposed in this session.  
**Harness:** Codex, read-only tools.  
**Date:** 22 November 2026, America/Chicago.  
**Governing protocol:** SSDP **7.2.1**, explicitly bound by workplan candidate 4.

This is outside the Anthropic author family, but not independent-family corroboration of earlier OpenAI reviews. Those reviews were consulted, so this review is not blind.

The governing implementation contract is D4 0.51, evidence 1.53 and profile 0.60, under D-183’s approval of workplan candidate 4. D-182’s Gate 0 passage accepts no implementation. Workplan §4.1 permits only branch-level review here; no evidence case closes.

I inspected source, SQL, test definitions, mutant definitions and recorded results. **I ran no tests, imported no project modules, started no service and changed no files.** Counterexamples below are source-derived trajectories, not reproduced executions. This final response is the review record for the requested harness capture.

## 2. Files and hashes

**All 28 supplied hashes match.** Paths are relative to the repository root.

```text
11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744  AGENTS.md
f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8  workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md
6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3  workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md
5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc  workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md
5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df  workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md
9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f  workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md
70302d4270d5e0df61959a5d3cfccd02bccc6e4ccc3629e1ae46eea89eec2ddd  src/upms/README.md
dd7a31fa0691355ebbc42ccd433c02b73c1cf4626d676bf162bf46976d4d504a  src/upms/db/migrations/0006_instance_config.sql
2ec4d02e876e2f9782116540b2059062ced85a4a9be40eb332bd939f9848e0af  src/upms/db/migrate.py
72abb31af6f2656e13b451ae5e0c7f4ca48f142ba00da317dc48fcedc79977ef  src/upms/config.py
73b437a10bae8f9249cf93a9c667e44a7861bcda2762790e8fd9afaf00aa657c  src/upms/tokens.py
bdb44960505903c7fa5d92b9c8ec3705b7365bb7fef1023a3d38d50396c5a00c  src/upms/protocol.py
69b9043a946a7b421850360afc3dc41bd5a9b0c51da57362a5467b9c954c86b8  src/upms/daemon.py
e53e286f6df7cb078871c9a36c5c8e6c59ae9c16663943b3a733b0c09c6a3e67  src/upms/client.py
5fd6415ec4d64111824ae8d8de28186a676ebcff64df4a744caf559730fcaf36  src/upms/cli.py
7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7  src/upms/credentials.py
7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512  src/upms/sessions.py
9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98  src/upms/capture.py
2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15  src/upms/committer.py
e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be  src/upms/authz.py
934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c  src/upms/errors.py
f62d2e19c575b149fd0ff5ba89fe94d59dc3b7bc7d268b41f2566fc6474e3b15  tests/test_daemon.py
82d797acc36beceab76058438d4262981ccb165e591be9691e98e4a773f1d36f  tests/test_migrate.py
ca82152de61189045a9790778e1dd4891b00ab0cbd11e952f2ff8df8a60c4675  tests/test_structure.py
0ffdf066a173c7015414365f352d509fd4010f28a351778baaf92862dd5a0ad4  tests/review_mutants.py
c5f137936f7517486f4963a3499252140775010189cb53d36f167f543739b601  tests/review_mutants_result_increment_8a.md
a43e68be2fb922d55be5f9604b44cab2cbab344fc89d5f7b14e01a0aa622df86  tests/README.md
85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3  tests/base.py
```

Additional authority and contextual records inspected:

```text
4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5  workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md
16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6  workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md
4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46  workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md
d2dda304c9dfdd026beda8d19de6b17d702c928f7dc6dca968e712131a6e5934  workplans/active/UPMS_Owner_Ratification_D4_0_51_Evidence_1_53_Profile_0_60_2026-11-20.md
6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26  workplans/active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md
3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f  workplans/active/UPMS_Retrieval_Method_D2_Candidate_1_11.md
d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b  workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md
af573ac150fd476d893c9833f7b80dffc89218af7bee3827a804a333b6b2a1cf  workplans/active/UPMS_Owner_Decision_Gate0_Passed_2026-11-22.md
a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9  workplans/active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md
ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89  workplans/active/UPMS_R19_R20_Item_Closure_Astra.md
fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40  workplans/active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md
2da641296d110a88603e809646b0c73d6c9eec611b28b6c0ec44e047e94a3b51  workplans/active/UPMS_Finding_Language_Tagging_Cost_2026-11-19.md
c935e0ae879f7b57042f0430691212f54afec69fe05fddc20b539e3bf260ada9  src/upms/bootstrap.py
ab6b2c941cdccc28bd9a576c779f592d201dc767570e2c2a371c806eef5acf03  src/upms/db/migrations/0001_canonical.sql
a95c410d321ef575114503dcbfec25b9d5d2c96ab523608db0c48e4219273ec6  src/upms/archive.py
835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845  src/upms/restore.py
```

I independently recomputed the mutant runner’s path-and-content digest over source `.py` and `.sql` files:

```text
e80a64037862205ecd2865bf9bf72cc2652f246d8c61cb331ed028089b4edf7d
```

It matches the recorded mutant run. This establishes source identity, not reproduction of its outcomes.

## 3. SERIOUS CHALLENGE

**No new SERIOUS CHALLENGE to accepted D1, D2 or D3 is established.** The blocking counterexamples below admit bounded D4 repairs.

I-70’s assertion that owner entry is “stricter than” recovery logging is not a sound general reading of D4 §17. Authorization and recovery durability are separate obligations. This interpretive objection is addressed in §5; it does not establish that the current instance-file fields already implement processor-list narrowing.

Existing challenges and limitations carried by D-182 remain attached. This review neither closes nor risk-accepts them.

## 4. Findings

### F-I8A-01 — High, blocking: a validated path can become PostgreSQL options and enable a TCP listener

**Location:** `src/upms/config.py:85–89,106–112`; `src/upms/daemon.py:376–382,399–418`; related bootstrap connection at `src/upms/cli.py:92`.

**Authority:** profile 0.60 §3.1’s socket-only deployment; I-72’s explicit no-TCP claim.

**Concrete counterexample.**

Start with an initialized, stopped instance and an existing private directory `/tmp/upms-pg`. Set this otherwise valid TOML field:

```toml
pg_socket_dir = "/tmp/upms-pg -c listen_addresses=127.0.0.1"
```

It is absolute, normalized and below the path-length limit, so `parse` accepts it. `pg_start` constructs:

```text
-c listen_addresses='' -c unix_socket_directories=/tmp/upms-pg -c listen_addresses=127.0.0.1 ...
```

The value is incorporated into the option string passed through `pg_ctl -o`; it is not preserved as one literal directory value. The later setting enables a loopback TCP listener. PostgreSQL documents `-o` as a string of server options. This is a source-derived consequence of that interface, not an executed observation. [PostgreSQL 16 `pg_ctl`](https://www.postgresql.org/docs/16/app-pg-ctl.html)

The subsequent connection string also interpolates the path without quoting. Its `-c` fragment is not valid libpq keyword/value syntax, so daemon initialization can fail. That initialization occurs **before** the `try/finally` which stops a cluster the daemon started, leaving the unexpected listener running. Even an ordinary directory containing spaces breaks these paths. [PostgreSQL 16 connection-string syntax](https://www.postgresql.org/docs/16/libpq-connect.html#LIBPQ-CONNSTRING)

The peer-only `pg_hba.conf` still rejects TCP authentication; this finding does **not** claim unauthorized database reads.

**Bounded repair.** Preserve paths as data at both boundaries: construct libpq connection information with its supported escaping or keyword interface, and safely encode PostgreSQL options. A deliberately restricted, validated path alphabet is also a sufficient bounded implementation choice. Cover initialization with cleanup immediately after starting PostgreSQL. Refuse unsupported paths before launching anything.

### F-I8A-02 — Medium, blocking: `config apply` can acknowledge a different file from the one the owner supplied

**Location:** `src/upms/cli.py:155,163–165`; `src/upms/daemon.py:228–233`; `src/upms/config.py:164–179`.

**Authority:** D4 §17; the advertised `upms config apply` operation and I-70.

**Concrete counterexample.**

1. Start the daemon with file A, already committed as revision 1.
2. Edit the file to valid file B, retaining the socket and credential locations.
3. Run `upms --config <B> config apply`.
4. The CLI reads B but sends only `request_id`.
5. The daemon passes its retained `inst.cfg`, A, to `config.apply`.
6. A still matches revision 1, so the operation returns `unchanged: true`. The CLI prints `configuration revision 1` and exits successfully.

The command has not applied the file it read. This also occurs when the owner supplies a different configuration file pointing to the same socket.

A start-up-only configuration policy is a reasonable scope limit. A success response for the wrong requested configuration is not.

**Bounded repair.** Include the CLI-read digest in the request and require it to match the daemon’s loaded configuration. With a restart-only policy, mismatch should return a typed refusal requiring restart; successful output should identify the applied digest and whether anything changed. Hot reload is unnecessary.

**Evidence gap.** `PendingConfiguration` tests initial application and a changed `Instance.cfg`; it does not exercise an edited on-disk file through the CLI.

### F-I8A-03 — Medium, blocking structural conformance: `init` performs canonical writes and holds the KMS in the front-end process

**Location:** `src/upms/cli.py:92–110`, especially the `LocalKeyStore`, `Committer`, `credentials.provision` and `config.apply` calls; `src/upms/bootstrap.py:38–75`.

**Authority:** D4 §3.1: only `upmsd` writes canonical tables; §3.2: only `upmsd` holds KMS credentials. Evidence S-1 and S-7 retain these rules.

**Concrete counterexample.**

Run the ordinary successful `upms init` path. After creating the database and applying migrations as the bootstrap superuser, the **same `upms` process**:

- opens the key store and creates secrets;
- acquires a committer using the `upms_core` connection;
- writes principals, scopes, permissions and scope configuration;
- commits `canonical.instance_config` revision 1.

No `upmsd` process owns these canonical writes. This is more than a superuser’s schema migration.

“No database password exists” is supported by the intended peer configuration, but does not establish the structural ownership rule. I found no normative bootstrap exception in D4 §5.4; the exception is asserted by implementation documentation.

**Bounded repair.** Have `upms init` invoke a bounded bootstrap mode of the core process, with canonical writes and key-store access owned there. Alternatively, propose an explicit lifecycle exception to D4 and S-1/S-7 for independent review and owner ratification. This review cannot create that exception.

This is a process-ownership finding, not a claim of isolation between mutually hostile processes running under the owner’s account; D4 explicitly places them in one host trust boundary.

### F-I8A-04 — Medium: socket receipts expose an unprotected consistency position

**Location:** `src/upms/daemon.py:247–248`, used by `session_open`, `capture_direct` and `config_apply`; `src/upms/committer.py:506,520`.

**Authority:** D4 §5.1 and core §10.1’s opaque, caller- and scope-bound consistency values.

**Concrete counterexample.**

A successful `capture_direct` returns the canonical integer `CommitResult.position` directly as JSON:

```text
{"outcome":"committed", ... , "position": <integer>}
```

`session_open` exposes it to the MCP transmitter too. It has no authenticated principal, scope, instance or expiry binding. The token helper is therefore not the only relevant surface: the wire protocol already exports a commit consistency position.

This does not demonstrate that a later read accepts the integer as `min_position`; those consumers are not built.

**Bounded repair.** Omit the position from 8a’s public receipt until a consumer needs it, or issue the appropriate opaque token at the daemon boundary. If the field is intended solely as a diagnostic ordinal, that distinct contract and its permitted disclosure need an explicit reconciliation; it should not silently become the read-after-write watermark.

### F-I8A-05 — Medium, scope limitation: file and encoded-text limits are narrower than the capture contract

**Location:** `src/upms/cli.py:172–177`; `src/upms/capture.py:65,102–104`; `src/upms/protocol.py:23,47–50`.

**Authority:** D4 §8.2: inline UTF-8 text up to 1 MiB and declared files up to 10 MiB.

**Concrete counterexamples.**

- `upms add --file` on a 2 MiB ordinary UTF-8 text file sends the same inline request as an argument. The server rejects it at the 1 MiB inline limit; no declared-file path exists.
- A 1 MiB inline string consisting of U+0001 characters is valid UTF-8, but JSON encodes each byte as six characters. Its frame exceeds 4 MiB and is rejected before the capture-size check.

**Bounded repair or honest limit.** For 8a, explicitly describe `--file` as an inline-submission convenience with the current limit, retain the declared-file branch for the later CLI increment, and identify that branch in the evidence inventory. Size the transport for the worst permitted encoding plus a bounded envelope, or explicitly disclose its additional transport limit and return a controlled error.

I do not require the full 10 MiB file path to be pulled forward merely to pass this split increment. It cannot be reported as realized here.

### F-I8A-06 — Low, nonblocking: configuration schema-version validation accepts the wrong scalar types

**Location:** `src/upms/config.py:101–102`.

**Concrete counterexample.** Replace `schema = 1` in an otherwise valid file with `schema = true` or `schema = 1.0`. TOML parses these as a Boolean or float; both compare equal to Python integer `1`. Validation accepts them.

**Bounded repair.** Require an integer of the intended type before comparing its value. Until repaired, the validation claim must exclude strict schema-version type checking. This finding establishes no authentication bypass.

## 5. Disposition of readings I-69 to I-72

| Reading | Disposition |
| --- | --- |
| **I-69 — tokens** | **Supported at helper level, with limits.** Tenant and kind are authenticated associated data; principal is checked after decryption; another key, excessive age, excessive future dating and the inspected malformed inputs refuse without token fields. HKDF separates token use from the server key’s other purpose. No cross-principal, cross-tenant, cross-kind or replacement-key acceptance trajectory was established. F-I8A-04 prevents treating the entire public consistency surface as opaque. Scope-set comparison, continuation semantics and consumer integration remain later work. Encryption is not a claim to conceal encoded length or timing. |
| **I-70 — configuration** | **Requires revision.** Attributed append-only revisions and the loaded-digest check are coherent. F-I8A-02 defeats the apply command’s file identity; F-I8A-06 limits schema validation. Requiring owner entry does not substitute for logging a narrowing change. Limit the no-log statement to the nonrestrictive instance settings actually supported, and preserve §17’s logging obligation for exposure-narrowing settings. The current implementation checks its loaded snapshot, not the current bytes on disk. |
| **I-71 — socket and hello** | **Supported for the inspected authentication branches.** UID rejection precedes reading; both credentials authenticate; tenant-filtered principal lookup requires the human owner and `cli`/`mcp`; dispatch gates the transmitters. No ordinary socket request reaches an operation before successful hello. Failed credential pairing returns only `unauthenticated`. Unexpected exceptions close with type-only logging. F-I8A-04 and F-I8A-05 qualify the protocol’s position and size claims. Actual other-UID execution was not established here. |
| **I-72 — initialization and add** | **Partly supported; not accepted as written.** Intended directory/file modes, peer authentication and absence of generated database passwords are supported by the inspected path. F-I8A-01 defeats the unrestricted no-TCP claim; F-I8A-03 defeats structural conformance of the current bootstrap arrangement. **Class R for all currently implemented `add` forms is sound:** none observes whether text was typed or pasted, and §8.1 assigns unknown mode R. This does not qualify a typed-A input path or the 10 MiB declared-file path. |

## 6. Branch coverage and regression limits

| Case | Inspected in 8a | Not established or remaining |
| --- | --- | --- |
| **AUTH-1** | UID-before-read ordering; dual authentication; owner/transmitter kinds; failed-hello termination | Real second-UID execution, MCP adapter path and complete assembled authentication evidence |
| **S-1** | Ordinary CLI operations use the socket; database grants and migration registration | Bootstrap ownership fails F-I8A-03; live worker and remaining process configuration |
| **S-2** | The daemon delegates direct capture to the existing capture implementation | Endpoint-blocked runtime trace and assembled coverage |
| **S-4** | Content-free constructed errors and never-store category response | Full absent/unreadable comparison across public operations, including later V-14 paths |
| **S-7** | Socket/directory creation and checks; credential creation; key-store ownership path | F-I8A-03; worker delivery, complete process inspection and later assembled key-handling evidence |
| **TOKEN-1** | Token helper and its negative test/mutant definitions | F-I8A-04; consumer scope-set checks, continuations, revalidation and integrated expiry behavior |
| **CONF-1** | TOML parsing, loaded-digest gate, attribution and append-only SQL grants | F-I8A-02/F-I8A-06; processor narrowing/logging, evaluation-record attachment and V-15’s later processors |

Migration 6’s two principal references have explicit composite foreign keys including `tenant_id`; its primary key is tenant-bound. I found no missing tenant-bound canonical reference in the new table. Default grants are followed by revocation of UPDATE and DELETE; the earlier default grants do not give TRUNCATE. Migration 6 is registered in the existing migration mechanism.

For increments 1–7, I traced the affected credential, session, direct-capture, authorization and committer paths, and inspected the schema-wide archive dump and restore migration paths. The new table is not omitted by a hard-coded canonical table list in those inspected archive paths. This is selected regression review, **not a fresh PASS for every earlier increment**.

The supplied mutant record reports a passing 361-test control and 12 intended kills, on matching source bytes. I inspected the twelve definitions and their intended tests. The owner’s no-skip socket run is reported by the request, not independently observed. The other-user test in `tests/test_daemon.py` uses fabricated peer credentials; a same-UID socket integration run does not turn it into a real second-UID test.

The reported passes do not discriminate the principal counterexamples above.

## 7. Reviewer’s material findings, results, variants and tension search

**Material findings.** F-I8A-01 through F-I8A-04 concern deployment, configuration identity, process ownership and the public consistency surface. F-I8A-05 is a material coverage limit; F-I8A-06 is a small validation defect. No new empirical scientific result or defect in the accepted D1/D2 method was established.

**Realized results and null envelope.** I produced and ran no product results. I reviewed recorded test/mutant outcomes and the existing language-tagging cost record. Hash calculations are package-verification results only.

The examination covered selected authority clauses, source control flow, SQL constraints/grants, transport serialization, test oracles and evidence applicability. It did not measure runtime behavior, latency, concurrency, resource exhaustion, recovery durability, recall quality, declaration rates, provider behavior or cryptographic implementation correctness. I did not inspect every historical raw output. Materiality was judged against this increment’s claims and its accepted D4/evidence obligations.

**Variants.** One implementation candidate was reviewed. I reviewed the recorded definitions/results of twelve hand mutants plus their control; I ran none. Multiple counterexample inputs were considered analytically. No retrieval, model, numerical or runtime configuration variant was executed or selected, and no held-out data was used. Earlier author-side development and selection history is unknown beyond the supplied records. No subagents were used.

**Fresh tension search beyond previous reviews.** I searched local `workplans/`, `history/`, implementation documentation and test documentation using current and predecessor identities—D1 1.22/1.20, D2 1.11/1.7/1.3, `Theory_Evidence_Formulation`, `Retrieval_Method_D2`—and anchors TE-R11, TE-R17, V4-12, V4-15, F621-01, SC64-01–03, F-D122-01, F625-01 and SC-P6-01. The combined search identified 683 matching files; I followed selected relevant records, not every match. I also inspected bounded rename-following Git history for the current D1 and D2 files.

The inspected records retain these distinctions:

| Subject/binding | Recorded entries and asserters |
| --- | --- |
| **D1 propagation and terminal warrant: TE-R11, TE-R17, V4-12** | Astra’s core-6.25 ledger records open obligations. The Claude-recorded owner decision D-148 explicitly defers the named capabilities. Current D1 §15 retains relevant open questions. No complete propagation or terminal-warrant claim is used here. |
| **SSDS exchange: V4-15** | Astra’s ledger records it open; Claude’s record of owner decision D-149 defers it to the integrating slice. No accepted exchange mapping is assumed. |
| **SC64-01–03** | Astra’s ledger records 01 and 03 closed and 02 owner-decided with the appointment-inference residual. Those are recorded dispositions, not independently requalified outcomes of this review. |
| **R-19/R-20 and F621-01** | The earlier Astra ledger records them open. Its later item record supports R-19 closure while retaining R-20 residuals. The core-6.26 ratification records subsequent dispositions and the T148 qualification. These documentary histories are not blanket closure evidence for unrelated obligations. |
| **D2 context accounting: SC-P6-01** | The Claude-recorded core-6.25/D2-1.11 ratification answers the authority-level issue while retaining runtime evidence; D-182 carries that evidence forward. Increment 8a does not close it. |
| **F-D122-01 and F625-01** | The ratification records carry the D1 predecessor-label and D2 unit-label debts as editorial. They do not establish a new semantic blocker here. |
| **Capture/language-tagging cost** | Claude’s 19 November record remains **open**, bound to the then-current capture hash, D4 0.48 §§8.2–8.3 and core 6.29 §14.2. Its observations are single-host synthetic timings; its extrapolation is labeled interpretation. It is a relevant runtime limitation, not newly measured evidence or a closed qualification item. |

Asserter and owner identities above are those claimed in the records; an account name alone does not verify authorship or dispositioning authority.

A fresh native GitHub issue query failed with `error connecting to api.github.com`; no usable issue connector was available. Native issues, original owner conversations and the complete historical evidence corpus remain coverage limits. No additional retrieved D1/D2 tension changes this scoped decision; this is not a claim that no others exist.

Memory guided historical lookup and review boundaries only. Decision-bearing facts were freshly inspected.

## 8. Decision

**NO-PASS for increment 8a within its stated scope.**

The decisive counterexamples are:

1. an accepted configuration value can start an unexpected TCP listener and leave it running after initialization fails;
2. `config apply` can report success while applying the daemon’s old snapshot instead of the owner-supplied file;
3. the implemented bootstrap performs canonical writes and key-store work in `upms`, contrary to the current structural contract without an accepted exception.

These are source-derived failures in functionality claimed by 8a, not demands to complete 8b or later qualification now. The token receipt issue also needs reconciliation. The file-size limitation can be handled by an explicit bounded claim and later branch allocation.

**No evidence case, Gate 1a-core obligation, implementation acceptance or deployment authorization closes through this review.**

