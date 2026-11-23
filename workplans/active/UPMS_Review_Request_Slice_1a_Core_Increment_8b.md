# UPMS Review Request: Slice 1a-core Increment 8b, the Walking Skeleton's Session Path

22 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review increment 8b against D4 0.51 and the approved workplan, and decide as stated in §3.**

Increment 8 of the approved Gate 1a-core workplan (candidate 4, D-183) is split for review.
- **8a** is `upmsd`, its socket, configuration, tokens and `upms init`. You passed it in your fourth review (`workplans/active/UPMS_Slice_1a_Core_Increment_8a_Third_Repairs_Astra_Review.md`), and 8b builds on it as committed there.
- **8b**, this review, adds the rest of increment 8:
  - `save_note` with D4 §8.1, §8.4 and §19's full semantics;
  - `expand` at `excerpt` and `full`;
  - release accounting with `C_ref` and `E_ref`, size-only entries and the task allowance;
  - the send owner, and `upms-mcp`;
  - the development checks I-1 (conservative grouping) and I-2 (a), through the real Codex client.

The workplan's exit criterion for increment 8 is: "Codex saves a note and expands it through `upms-mcp`; the release is recorded before send; I-1 and I-2 (a) pass as development checks." Under its §4.1 no evidence case closes here; the increment realizes branches. Increment 8's own closures (TOKEN-1, CM-7, CONF-1) are owed at their closure increments.

The code was written by Claude (Anthropic family), which cannot accept its own work; you are outside that family. Under D-147 the author prefers scoping a claim to chasing narrow edge cases; if a counterexample is better stated as a limit, please say so.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests.

**The author reports:**
- **The suite:** 400 tests, OK, 6 skipped (`UPMS_PG_TCP=1`; five need Unix-domain sockets, one the pinned `o200k_base` file).
- **The owner's-terminal run, with Unix-domain sockets:** `tests/test_daemon.py` and `tests/test_skeleton.py`, 64 tests, OK, 1 skipped (the pinned-file case).
- **The hand mutants** (`UPMS_MUTANT_PREFIX=c8b_ … tests/review_mutants.py`): 20 of 20 killed by their intended tests, control run passed with 400 tests, recorded in the new file `tests/review_mutants_result_increment_8b.md`.
- **The development checks:** I-1 and I-2 (a) pass, in the record `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_2026-11-22.md`. It discloses a first attempt that failed on the harness's own configuration.

**A stated limit.** The pinned `o200k_base` file is not on this machine, and fetching it needs the owner's permission (reading I-74). Every size in these tests and checks was counted by a labelled stand-in, and every release record names the unit it was sized in. No `o200k_base` size is claimed. Without the file `upmsd` releases no agent-facing result.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `11cf959ca6bf41ef5b1d7873cfca8a3fd52056e1d02f67e403da2b014f225744` | Repository rules, authority |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_51.md` | `f3fc946c0be04780677c6789e403267d281bbc25e4931bc71e17235577d7fdb8` | Accepted D4 0.51 (§3.1, §8.1, §8.4, §10.5, §10.8 to §10.10, §13, §19) |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_53.md` | `6b1dbc90ca1fc443eff3e68ed0023afe6dac2427f4ffd8dec3af9e2926e493d3` | Accepted evidence 1.53 (§5: I-1, I-2) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_60.md` | `5d459cbb6402920a27b0dbcad04fdaffc5da814354d7460ff0fcc39f816740fc` | Accepted profile 0.60 |
| `workplans/active/UPMS_Gate1a_Core_Implementation_Workplan_Candidate_4.md` | `5f65c8a7952faca239f864e454d028288730794071bbcdadd1b0024569bbc9df` | The approved workplan (D-183), increment 8 |
| `workplans/active/UPMS_Owner_Decisions_Gate1a_Core_Workplan_2026-11-22.md` | `9658d03dbb1eee13a9243c4b2fae2954c0bc6bd7252a769202384952d191182f` | D-183, D-184 |
| `workplans/active/UPMS_Owner_Decisions_Gate0_Readiness_2026-11-22.md` | `9cd78ed53c32b82f44a819a1e4f3bddf38f368b0b7db42a5bbe0aa678cd8288c` | D-177: the conservative grouping |
| `src/upms/README.md` | `f9fafd4435c208ac991d9587dc78d4fbdc0ffefcd86470736971615441649812` | Implementation record: readings I-73 to I-81 (new) |
| `src/upms/db/migrations/0007_release_accounting.sql` | `3b3920c055bac78a138c4425c9b21fc4fe826e69e58d66ac75be44d7a886dc94` | Subject (new) |
| `src/upms/db/migrate.py` | `fdc74245433ce276b03c9554d6b877c7e219a6cc308666eb6dbee792dc4186fa` | Subject (changed: migration 7) |
| `src/upms/capture.py` | `4fa5666ea6cf7a13ea6ea73895c5f43e95e68b539abf415420caa50cd16e8317` | Subject (changed: shared path with save_note) |
| `src/upms/daemon.py` | `914a4514f2e3d6a1855be7b70c241e6b06675e4c686d8af302a6f7b1de8190dd` | Subject (changed: save_note, expand, the send owner) |
| `src/upms/delivery.py` | `db3dc2affb7dc375f2c82a3716e77aede87837f2c706a57935884c661bd39e06` | Subject (new) |
| `src/upms/mcp.py` | `39ce6aedc872b1198e4de01e4ce861fc51c869510dda138fb3045af4529ffefa` | Subject (new): upms-mcp |
| `src/upms/reads.py` | `e3e07a787124e287b4e90380a78a0cd5ebacc2f8ca7f62ecd7736374215bc548` | Subject (new): expand |
| `src/upms/refsize.py` | `6057ca272fa4859e235809617ec54e57521c9c356a72cc1ea304e4c60a70cb05` | Subject (new): reference sizes |
| `src/upms/release.py` | `0634f1318095ffc1db12d60a031ab5be20203ff9d7728c68891d1b3eabc41720` | Subject (changed: release accounting) |
| `src/upms/tokens.py` | `5d406d87b3aa4c767a8e51200da344664c0f2968a991500426b52f03acaad2a6` | Subject (changed: continuations) |
| `src/upms/config.py` | `c559b2e67a35317da98585d3b4d01148cd19d69309ecb396b99136afb3a0c264` | Context (unchanged since 8a) |
| `src/upms/client.py` | `e53e286f6df7cb078871c9a36c5c8e6c59ae9c16663943b3a733b0c09c6a3e67` | Context (unchanged since 8a) |
| `src/upms/cli.py` | `e4f19d39e33b1bbc6ebad9adfe088c31a5ffa2fa2162131592661376c5a6ffd9` | Context (unchanged since 8a) |
| `src/upms/protocol.py` | `1038637824406bc99e7b5aed38a1f0dd55794c6fcd5aba3ac7743531539e7873` | Context (unchanged since 8a) |
| `src/upms/credentials.py` | `7bf84194898b7985fc62c33d687c7f72a234187c779e561e9862c8417731c1a7` | Context (unchanged) |
| `src/upms/sessions.py` | `7c3be531c74a947156624a380ae57a7ce60374c67307455092aa2ef690465512` | Context (unchanged) |
| `src/upms/committer.py` | `2e1bf14e1f970327f5fc4e4724317894d83859bb500796f7dfd7e1ae6cc67b15` | Context (unchanged) |
| `src/upms/authz.py` | `e6d9ce5e072bbd82b72e2a0de3a6f0c67dd0faa78296102628550ddc39df13be` | Context (unchanged) |
| `src/upms/canonical.py` | `c5324b29d2479acf384538fd295133217172b49a89641aef6ae26320296f0a0a` | Context (unchanged) |
| `src/upms/crypto.py` | `8dd16e6d27a3833bfd720df4445cf39f4e3e06248a382004bcb9ae9a6ca04eee` | Context (unchanged since 8a) |
| `src/upms/errors.py` | `934e0a82e7b1c8f6da61bb0c22928ed29f675c1e1a5117c92cbcac68a551098c` | Context (unchanged) |
| `src/upms/lang.py` | `ba9ba4b8e905ae61b9b4b3238e0338ad0fe216cb38a48630578b790319d4a810` | Context (unchanged) |
| `tests/test_daemon.py` | `cdc9f9720e5286e45e8ce630c351633620f45e0ea79cd12fd48050bea8232763` | Subject (changed) |
| `tests/test_skeleton.py` | `e90586637a48fbe579dd1c0767780225235c71f7c39ade24da2e4808b5f71be3` | Subject (new) |
| `tests/test_migrate.py` | `44b4cd05ea5c7749a33f95fc9ca26c0161aa75e3011439156e9904314161351e` | Subject (changed: migration 7) |
| `tests/test_release.py` | `f6fd09bb29d620f157eb9cc2fa059f0e4a1d7074f8282735e0c2461fa0a79768` | Context (unchanged) |
| `tests/test_capture.py` | `43644552495bb42e2e87244f0161eb4b5b4977adc3387075d523b3d6455706ce` | Context (unchanged): capture_direct regression |
| `tests/review_mutants.py` | `f1d9c59e87a4d28ec22a860b0668e938a5955dff1ded41bf8f17ebb38ba364ea` | Subject (20 new c8b_ mutants) |
| `tests/review_mutants_result_increment_8b.md` | `7295961086cb6aecbabdee0def1e985aa369046409c8edb316c1b293628ec91b` | Subject (new): this increment's mutant run |
| `tests/devcheck_codex.py` | `a12cb1d1c97ed86997d6a9ef834ccd4ad9f61aed67ea48f44066c9ef8bd83428` | Subject (new): the development-check harness |
| `tests/devcheck_result_increment_8b.json` | `268829dd2e7c8404a0f657d6bf5e97f8e03ea6aba192834b0ef9ed226a39008c` | Subject (new): the development-check record |
| `tests/README.md` | `8a47417e1dce6e3ab61a4a3dc8a46c11815e71ab08802e0f3af76ed77de56462` | Subject (changed: mapping) |
| `tests/base.py` | `85d0587429f3d58a5412fa031497f0fccc5c774eddd87574d1328694cbb4d7d3` | Context (unchanged) |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Development_Checks_2026-11-22.md` | `9b25e084893f3009e6abd744862b19219df3b210a451cdcca4e94b5e3c9ca22e` | Subject (new): the development checks |
| `workplans/active/UPMS_Slice_1a_Core_Increment_8a_Third_Repairs_Astra_Review.md` | `b94d9365229ed7126d373ba03a08d865935a91a08295c1b85a6e4ca8155f292e` | Your PASS of 8a |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **`save_note` (§8.1, §8.4, §13.3; I-76).**
   - Can a session's note carry fewer classes than M plus what was released to its group before it?
   - Can any call through MCP produce A or C?
   - Can a note commit without declarations, or with a referent its writer cannot read?
   - Does the frame record anything the path did not authenticate?
   - Is the exposure edge exactly the releases before the write's position?
2. **Release before send (§13.1; I-77, I-78).**
   - Can any result reach the send owner before its release record or size-only entry commits?
   - Can a result whose record failed be written?
   - Does a failed entry change the operation's recorded outcome?
   - Is a refusal without an entry, other than `release_unavailable`, possible?
3. **Bounds (§10.10; I-73, I-77).**
   - Can one task's committed content exceed its allowance, sequentially or concurrently?
   - Can content exceed the class limit or `max_content`, or an envelope exceed 256?
   - Can memory text appear in the envelope, or an acknowledgement echo what was submitted?
   - Is the envelope's stated size its own?
4. **The send owner (§13.2; I-75, I-81).**
   - Can `upms-mcp` write a content-bearing result outside `begin_send` and `end_send`, or after `release_revoked`?
   - Can another connection begin a right?
   - Does a closed connection leave `sending` as anything but `uncertain`, and is `aborted` reached only by an observed exit?
   - Is the process handle sound?
5. **`expand` (§10.8, §10.9; I-80).**
   - Is the layer rule right?
   - Can a continuation be used by another session or principal, after 1 h, or past current eligibility?
   - Is the excerpt stand-in an honest reading until increment 10?
6. **The development checks.** Do they show what the workplan asks of I-1 under the conservative grouping and of I-2 (a), given their stated limits?
7. **Structure.** Does `upms-mcp` hold anything but its two credentials? Does anything here let it reach the database other than through `upmsd` (§3.1)?
8. **Regression** against increments 1 to 7 and 8a, in particular the refactor of `capture_direct` into a shared path with `save_note`.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Slice 1a-core Increment 8b Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition of readings I-73 to I-81.

Then decide **PASS or NO-PASS for increment 8b within its stated scope**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results, and give your null envelope;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Slice_1a_Core_Increment_8b_Astra_Review.md`.
