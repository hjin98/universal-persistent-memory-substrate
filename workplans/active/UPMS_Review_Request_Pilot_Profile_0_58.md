# UPMS Review Request: Pilot Profile Candidate 0.58

18 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review profile candidate 0.58, the repair of your review of 0.57 (`UPMS_Pilot_Profile_Binding_0_57_Astra_Review.md`, NO-PASS: F-P057-01 and F-P057-02 blocking, F-P057-03 nonblocking), and decide as stated in §3.** Revision 0.58 makes five edits, each quoted in the change map. No binding changes.
- **F-P057-01:** P-15 compares the refresh token of **both** copies with the starting value R0, so a replacement observed in either exchange is a Fail. A Pass now claims only what the run observed: no replacement in the two exchanges, and R0 reused after a refresh, for that rclone build, provider account and date.
- **F-P057-02:**
  - **Outcomes:** exactly one, by precedence: Fail, then Inconclusive, then Pass.
  - **Recovery:** separated from the verdict. After a Fail or Inconclusive outcome, both copies are kept private and unchanged until the owner restores access. The owner either uses a configuration that still lists or signs in again with `rclone config reconnect`. No copy is prescribed as the recovery source, because a failed write-back is only logged.
  - **Reruns:** none until access is restored.
  - **Afterwards:** the copies are deleted, after recovery or after a Pass.
  - **Output:** the script also prints no subprocess output that could hold a token.
- **F-P057-03:** the historical parents distinguish core 6.21 (to revision 0.10) from core 6.25 (0.11 to 0.47).

Everything here was written by Claude (Anthropic family); you are outside that family. Rclone's token handling is taken from your reviews; the author has not read rclone's source.

Under the owner's delegation (D-147) the author prefers scoping a claim to chasing further trajectories. If a remaining weakness of P-15 is better stated as a limit of what a Pass shows than repaired, please say so rather than treating it as blocking.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** Do not run tests, probes or rclone.

The author reports that applying the change map's five edits, in order, to 0.57 gives 0.58 byte for byte.

| File | SHA-256 | Role |
| --- | --- | --- |
| `AGENTS.md` | `e84076cd6d851f3dcda6ef0afb8bf1f156486f2f4458c0ec47619d12bf98bad2` | Repository rules, authority |
| `workplans/active/UPMS_Owner_Ratification_Core_6_29_D4_0_48_Evidence_1_50_2026-11-15.md` | `4e29ed93f3662f47060d0db496b06b35c896e1910423577de2c0ed3c244e9a46` | Ratification: core 6.29, D4 0.48 and evidence 1.50 accepted-current |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` | Accepted core 6.29 (§§12.7, 14.2, 16) |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` | Accepted D4 0.48 (§§14.4, 14.5, 15, 22) |
| `workplans/active/UPMS_Owner_Decision_Cloud_Target_2026-11-15.md` | `efe8a4e8b0efd3ccb8cf20f6189270c8636f14c7b97fc5d30c580cdcb8195789` | Owner decision D-166 |
| `workplans/active/UPMS_Owner_Decision_Recovery_Kit_2026-11-15.md` | `1a3f2db0a322fb7650a2401fb4edd4e48a6ae0c463e1b1261c271d5a01a2c5e5` | Owner decision D-167 |
| `workplans/active/UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md` | `db637a9ee2cc34838b2c8d1edef2da00577b44c9e9fa79e7d20382f250c78dac` | Owner decisions D-168 to D-172 (the revision's source) |
| `workplans/active/UPMS_Gate0_Probe_P14_Provider_2026-11-15.md` | `c1d5d770784bae5334b31f192f10b19dacb3e1d3a021db33d1f7064bf0ba83d8` | Probe P-14 |
| `workplans/active/UPMS_Slice_1a_Core_Increment_5_Ninth_Repairs_Astra_Closure_Check.md` | `c5c102509a6674a0155c23bcad33b1485f9fb7213eddb88a447c12afd4a68097` | Your closure check of increment 5 |
| `src/upms/README.md` | `bf9043623dfd7c4517de4c6c3ee33bfbda276a7c7640bd94015e49ea4f19b8f4` | Implementation record: readings I-20, I-21, I-31, I-33, I-36 to I-38 |
| `workplans/active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` | Ratification: D1 1.22 |
| `workplans/active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` | Ratification: D2 1.11 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_57.md` | `2b715f4dfac8c34e4076afaffdb2d113ac1fc4d4349fb5130bc410d4df172a19` | Predecessor, profile 0.57 |
| `workplans/active/UPMS_Pilot_Profile_Binding_0_56_Astra_Review.md` | `08cd57afd2a5b1c909a57164c1023508a26b07234e5c587ab5ba45a24abb246e` | Your review of 0.56 (NO-PASS: F-P056-01 to 03) |
| `workplans/active/UPMS_Pilot_Profile_Binding_0_57_Astra_Review.md` | `abea9b2b0a21611bc73366abe5ceebe6e42e151e7fadafa415ef8777ee423370` | Your review of 0.57 (NO-PASS: F-P057-01 to 03) |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` | Subject: profile 0.58 |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_58_Change_History.md` | `f505d09e527e1a84393ed1a1b563bdf0167d4067996ffa43e6b43200c62d3f57` | Subject: change map 0.57 → 0.58 |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is each counterexample of F-P057-01 to F-P057-03 removed without a new one? For P-15 in particular:
   - can it pass when either exchange returns a replacement;
   - are its outcomes exclusive;
   - does every outcome other than Pass leave the owner a valid route back to working access, with nothing deleted first;
   - can it run without the author handling a credential?
2. **No regression.** Does the revision change any decision, or contradict accepted core 6.29, D4 0.48 or evidence 1.50, or another row of the profile?
3. **Overall.** Is 0.58 fit to put to the owner for ratification? Name anything still open, at any severity.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Pilot Profile Candidate 0.58 Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes, each hash in full;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for each of F-P057-01 to F-P057-03, and for F-P056-01.

Then decide **PASS or NO-PASS for candidate 0.58 as a proposal for the owner's ratification**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Pilot_Profile_Binding_0_58_Astra_Review.md`.
