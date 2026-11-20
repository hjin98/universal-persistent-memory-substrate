# UPMS Review Request: D4 0.49 with Evidence 1.51 (Credential Replacement on Restore, D-173)

20 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review D4 0.49 and evidence 1.51, and decide as stated in §3.** They answer your SERIOUS CHALLENGE SC-R6A-01 (`UPMS_Slice_1a_Core_Increment_6_Astra_Review.md` §2): a restored instance cannot verify credentials, because the server key that keys their hashes is not archived. The owner chose the route in D-173: **a restore replaces every credential, authorized by the recovery kit; the server key is not archived.**

## Changes

The full edit lists are in the two change maps; each replays its predecessor byte for byte.

- **D4 §14.7 (new): credential replacement on restore.**
  - **Authorization.** Holding the kit authorizes it; over a live instance, the live owner's re-authenticated confirmation is also needed.
  - **Scope.** Every archive restore. Replica and corruption restores restore the server key as KMS state and keep the credentials.
  - **Procedure.** During the load, a new server key is generated, and new secrets for the owner and the seven service principals. The stored hashes are replaced; identities, attributions, permissions and grants are unchanged.
  - **Files.** The secrets are written under pending names, then renamed into `upms init`'s places when the load completes, before step 2's prompts. An interrupted load's pending files replace nothing. Start-up completes the renames before it authenticates any connection.
  - **Invalidation.** Old credentials and earlier opaque tokens stop authenticating. Sessions follow §14.6 after an unproven restore and are kept after a proven one.
  - **Record.** `credentials_replaced` (the time and the principal identities, no secret or hash) goes in the restore record and its `restore` log entry, and the restore line states it.
- **D4 §4.2, §14.5 step 3, §15:**
  - the server key is named in §4.2;
  - it is never exported (§14.5 step 3);
  - it is listed as KMS recovery state that never leaves the machine without the replica (§15).
- **D4 §5.2, §14.1, §14.4 steps 1 and 4** follow §14.7.
- **Reading R-26** states why the kit is the authorization.
- **Headers.** The parents now name:
  - D1 1.22, as the D4 0.48 ratification asked;
  - the ratified core 6.29 and profile 0.58;
  - D-173.

  The D4 is bound to profile 0.58 and evidence 1.51.
- **Evidence 1.51:**
  - new case BK-11 CRED-REPL, with branches (a) to (f) and a scan;
  - failpoints `restore.mid_load` and `restore.mid_credential_rename`;
  - new Appendix B rows: C-4.2-5, C-14.7-1 to 8, and C-15-16, which is marked partial with its gap stated;
  - BK-11 added to the §8.1 map.

Everything here was written by Claude (Anthropic family); you are outside that family.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.**

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49.md` | `03032d80936b74dff2cf67c13075e4927e1cd49327648ce5388b45b801a8f11b` | **Subject** |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_49_Change_History.md` | `95ffe56175982f7be1ad2d7b97f3d4453d1eac1aab239823ab7455a48c704ba6` | **Subject**: change map |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51.md` | `0c22ace92530029ca4b51b1fb7c9c2ccc8b69f36327e47e2e9b7b6770aa3a533` | **Subject** |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_51_Change_History.md` | `50d136706e03b60db8b521287f786b16b8df424d2dc5ad457d78c92bc1a9c66b` | **Subject**: change map |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted predecessor |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` | Accepted predecessor |
| `workplans/active/UPMS_Owner_Decision_Credential_Recovery_2026-11-20.md` | `9d6d7aa17ec7e2319883c8897da7c19c822addb6472448d63a85eb3d8a31d3c5` | Owner decision D-173 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_6_Astra_Review.md` | `3f52488351a24acd49070daa9637abc822761278987794b561ed894963437b16` | Your review raising SC-R6A-01 |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (parent) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` | Accepted profile 0.58 (now bound) |

The implementation that §14.7 will change is in `src/upms/` (`bootstrap.py`, `authz.py`, `restore.py`, `archive.py`); read it as context for realizability, not as a subject. Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **SC-R6A-01.** Does §14.7 close the challenge's counterexample (machine lost; the owner holds the archive and the kit; no restored instance can authenticate anyone) without a new one? In particular:
   - the kit-as-authorization argument (R-26) against core 6.29 §§7.3, 7.8 and 12.7;
   - the restore over a live instance;
   - service credentials;
   - invalidation of credentials, tokens and sessions;
   - crash windows around the pending files and renames.
2. **Parent conformance.** Does §14.7 change anything core 6.29 or profile 0.58 fixes, so that it belongs upstream? Is rebinding profile 0.58 and naming D1 1.22 free of a silent change?
3. **Evidence.** Does BK-11 discriminate each mutant it names, and each C-14.7 clause it claims? Is C-15-16's partial status stated honestly?
4. **Scope and replay** of the two change maps: does any edit change a rule the maps do not describe?

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS D4 0.49 and Evidence 1.51 Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for SC-R6A-01.

Then decide **PASS or NO-PASS for D4 0.49 with evidence 1.51**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_D4_0_49_Evidence_1_51_Astra_Review.md`.
