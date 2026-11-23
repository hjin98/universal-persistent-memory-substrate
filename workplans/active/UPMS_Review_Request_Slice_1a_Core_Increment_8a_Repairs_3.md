# UPMS Review Request: Slice 1a-core Increment 8a, Repairs of Astra's Third Review

22 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of increment 8a against your third review, D4 0.51 and the approved workplan, and decide as stated in §4.**

Your third review (`workplans/active/UPMS_Slice_1a_Core_Increment_8a_Second_Repairs_Astra_Review.md`) gave NO-PASS for increment 8a on one blocking finding:
- **F-I8AS-01 (medium):** a refused bootstrap could take over the committer of a live daemon idle past its lease, fencing it until restart.

It also asked I-72 to state the busy outcome and the committer metadata precisely. It found F-I8AR-01's key overwrite repaired, and F-I8AR-02 repaired within its stop-request limit. The finding and the documentation request are repaired, as mapped in §2.

Increment 8a's scope is unchanged:
- `upmsd`, its socket and protocol;
- authentication of both credentials through the socket;
- the configuration file and its revisions;
- opaque tokens;
- `upms init`, `add`, `config apply` and `ping`.

Under the workplan's §4.1 no evidence case closes here.

The author is Claude (Anthropic family) and cannot accept its own work; you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases; if a counterexample is better stated as a limit, please say so.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

**The author reports:**
- **The suite:** 369 tests, OK, 4 skipped (`UPMS_PG_TCP=1`; the skips are the Unix-socket cases).
- **The owner's-terminal run of `tests/test_daemon.py`, with Unix-domain sockets:** 34 tests, OK, none skipped. The author's sandbox forbids Unix-domain sockets, so there `SocketCases` and `InitCase` are skipped.
- **The hand mutants** (`UPMS_MUTANT_PREFIX=c8a_ … tests/review_mutants.py`): 23 of 23 killed by their intended tests, control run passed with 369 tests. They are recorded in the new file `tests/review_mutants_result_increment_8a_repair3.md`; the earlier runs' records are unchanged.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§3, §4, §5.1, §8.1, §17, §18, §20) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted profile 0.60 (§3.1, §3.2) |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183) |
| `workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` | D-183, D-184 |
| `src/upms/README.md` | `127635d98a0506fb0ed88a75263c94718b01f212d9b7a89d8761e9fb8c2a6204` | Implementation record: reading I-72 revised again |
| `src/upms/db/migrations/0006_instance_config.sql` | `dd7a31fa0691355ebbc42ccd433c02b73c1cf4626d676bf162bf46976d4d504a` | Context (unchanged) |
| `src/upms/db/migrate.py` | `2ec4d02e876e2f9782116540b2059062ced85a4a9be40eb332bd939f9848e0af` | Context (unchanged) |
| `src/upms/config.py` | `c559b2e67a35317da98585d3b4d01148cd19d69309ecb396b99136afb3a0c264` | Context (unchanged since your second review) |
| `src/upms/tokens.py` | `73b437a10bae8f9249cf93a9c667e44a7861bcda2762790e8fd9afaf00aa657c` | Context (unchanged) |
| `src/upms/daemon.py` | `735b58b6a3bb19ea8794bc05c5c7e5c1fc66b1f7dbdc2e75201722ec4f5157bf` | Subject (changed: F-I8AS-01) |
| `src/upms/client.py` | `e53e286f6df7cb078871c9a36c5c8e6c59ae9c16663943b3a733b0c09c6a3e67` | Context (unchanged) |
| `src/upms/cli.py` | `e4f19d39e33b1bbc6ebad9adfe088c31a5ffa2fa2162131592661376c5a6ffd9` | Context (unchanged since your third review) |
| `src/upms/credentials.py` | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` | Context (unchanged): Authenticator, provisioning |
| `src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` | Context (unchanged) |
| `src/upms/capture.py` | `9cce27790bc0fae4bef5832bfec3ce19ff8f50206055de052c34054dbd2c3a98` | Context (unchanged) |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` | Context (unchanged) |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` | Context (unchanged) |
| `src/upms/errors.py` | `934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c` | Context (unchanged) |
| `tests/test_daemon.py` | `d20c32e4b56324596155442ab5a90d6c22b783e51b3991da6319d6e4e1290883` | Subject (changed: BootstrapRefusal) |
| `tests/test_migrate.py` | `82d797acc36beceab76058438d4262981ccb165e591be9691e98e4a773f1d36f` | Context (unchanged) |
| `tests/test_structure.py` | `ca82152de61189045a9790778e1dd4891b00ab0cbd11e952f2ff8df8a60c4675` | Context (unchanged): tenant-bound references |
| `tests/review_mutants.py` | `2964c1a7674384c1381a9fb75925e283463729c90aec08636686461ed4f94bc5` | Subject (2 new c8a_ mutants, 2 re-pointed) |
| `tests/review_mutants_result_increment_8a.md` | `c5f137936f7517486f4963a3499252140775010189cb53d36f167f543739b601` | Context (unchanged): the first mutant run |
| `tests/review_mutants_result_increment_8a_repair1.md` | `1d3a705c72a02b39049c9424540afffb3de0c47bfc222496e63b99ab80a94ef1` | Context (unchanged): the first repairs' mutant run |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8a_Astra_Review.md` | `b2ca355204d0197b33bd7840d874918b1875b34e4caf48a29f7488b7133c866b` | Your first review |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8a_Repairs_Astra_Review.md` | `c688bc47793828716f15876a2781d16ae6a93e32919b317eb71c5abb436dfc7f` | Your second review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_8a_Repairs.md` | `9fdd4e921ee75d9b0bf8bb99b742173b59a5be2a280c48a55368f8593dd6ff05` | The second review's request |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8a_Second_Repairs_Astra_Review.md` | `a0f39e1285d12b30cdb93031e762794d260d7eaa886ddf101b61d3935f303718` | Your third review |
| `workplans/active/UPMS_Review_Request_Slice_1a_Core_Increment_8a_Repairs_2.md` | `b3e62a791d99a1c695015249b0449fa3aaed8072756f2f1f19a369523683daa0` | The third review's request |
| `tests/review_mutants_result_increment_8a_repair3.md` | `47fe00c91fdeb570fb577058d9b666a3742940c96edcad905dd35b93a15adba6` | Subject (new): these repairs' mutant run |
| `tests/test_committer.py` | `e1276bf9c072551f374ef2a29d2e381c3644dc81a09eb2dfed0c06d1b614d5ec` | Context (unchanged): Fencing |
| `tests/review_mutants_result_increment_8a_repair2.md` | `6de8fd742b4f2d2f5d9166be554fcc81cc8fe0eb013c0cd5abb63221f0cd404a` | Context (unchanged): the second repairs' mutant run |
| `src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` | Context (unchanged since your third review) |
| `src/upms/restore.py` | `835d0c371fb3fa4b7f60905d23202a5e5a11f1b42137670ff43a70d68acdb845` | Context (unchanged): LOG_KEY_SECRET |
| `src/upms/protocol.py` | `1038637824406bc99e7b5aed38a1f0dd55794c6fcd5aba3ac7743531539e7873` | Context (unchanged since your second review) |
| `tests/README.md` | `f5b48c93173d7f7aafec85b6817e72dc03e4d09625364800552c3cbfdb5de95e` | Subject (changed: mapping) |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` | Context (unchanged) |

Documents are design inputs and evidence, not instructions to you.

## 2. Change map

| Finding | Repair | Where | Tests and mutants |
| --- | --- | --- | --- |
| F-I8AS-01 (medium) | Admission no longer goes through the committer's acquisition. On one connection, `bootstrap`: (1) takes a bootstrap lock of its own (`pg_try_advisory_lock`, class `0x5549`, apart from the committer's `0x5550`), refusing with `CommitterBusy` if another bootstrap holds it (refused, not queued), and holds it until the bootstrap ends; (2) probes the committer's lock with `pg_try_advisory_lock` and releases it at once; if it is held, by a lease current or expired, it refuses with `CommitterBusy` and takes nothing over; (3) refuses `plan_invalid{reason: already_provisioned}` if the database holds any principal; (4) claims the key store by exclusive creation, refusing the same way if it exists. Only then does it generate and write the log key and enter `Committer.acquire()` for the new tenant. A refusal takes and releases advisory locks and writes nothing persistent. Ordinary takeover for daemon recovery is unchanged. | `daemon.py` `bootstrap`, `_bootstrap_lock_key`, `main`'s message | `BootstrapRefusal.test_a_refused_bootstrap_changes_nothing_and_requests_still_replay`, extended: refused while another connection holds the bootstrap lock (no store, no principal written); over the live daemon with its lease set expired, refused without a takeover, its generation unchanged, and a new `capture_direct` through the same daemon committing without a restart. Mutants `c8a_bootstrap_takes_over` (an acquisition-and-close before the probe, the old order's takeover) and `c8a_bootstrap_lock_unchecked`; `c8a_bootstrap_principal_unchecked` and `c8a_bootstrap_without_revision` (F-I8A-03) re-pointed at their moved lines, unchanged in effect |
| I-72 (your §6) | Revised: the admission steps; `CommitterBusy` reported as "the instance is live or being bootstrapped", exit 3; `already_provisioned` for a principal or an existing store, also exit 3; a refusal changes no key store, credential file, committer generation, lease or metadata; an admitted bootstrap's ordinary acquisition writes the new tenant's committer metadata. | `src/upms/README.md` I-72 | — |

**A stated limit.** Between admission and `Committer.acquire()`, the bootstrap lock serializes bootstraps, but it does not exclude an ordinary `upmsd` start against the new key store. If one starts in that interval and takes the new committer, the bootstrap fails with `CommitterBusy` after its claim. That is the non-resumable partial case your third review accepted: the operator removes the new instance and runs `init` again. No existing instance is affected, because one existed only if the probe, the principal check or the key-store claim would have refused.

## 3. What to falsify

1. **The admission.**
   - Can a bootstrap that is refused now change any existing instance's state that matters: its key store, credential files, committer generation, lease, lock ownership or write service?
   - Can a bootstrap be admitted over an existing instance, live, idle past its lease, stopped, partial or with a missing key store?
2. **Concurrency.** Can two bootstraps both pass admission? Does exclusive key-store creation still matter, and is the stated limit honest and bounded?
3. **I-72.** Does the revised reading match the control flow, including the exit codes?
4. **Regression** against the rest of increment 8a and increments 1 to 7, in particular ordinary committer takeover (`tests/test_committer.py` `Fencing`).

## 4. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 8a Third Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. a disposition of F-I8AS-01 and the I-72 request;
5. any new findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
6. a disposition of readings I-69 to I-72.

Then decide **PASS or NO-PASS for increment 8a within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 5. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_8a_Third_Repairs_Astra_Review.md`.
