# UPMS Review Request: Core 6.28 and Retrieval Annex 6.28 (Repairs of the Core 6.27 Review)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your review `UPMS_Core_6_27_Astra_Review.md`, and decide as stated in §3.** The repairs are in core 6.28 and retrieval annex 6.28:
- **SC627-01:** an unproven restore opens **contained**. Until a per-scope restore review, it serves only the tenant owner, through direct reads and agent sessions granted after review. Containment means:
  - every earlier session ends;
  - every authority other than the owner's is suspended (grants, entitlements, oversight, administrator and review-chair roles, agent principals, and component roles that disclose outside the instance);
  - processor eligibility is narrowed to local processors;
  - no new derivation runs except the index rebuild;
  - a suspended authority returns only through a recorded review revision;
  - before acknowledging, the owner is told that restrictions may be lost.
- **SC627-02:** a new deletion state, `managed_complete`: every copy UPMS wrote has left, and the way each left is named (verified removal, provider-policy expiry shown as unverified, or owner attestation). `complete` additionally requires that no untracked copy can hold the content: either no archive was written while the content existed, or the owner attests that no outside copy remains.
- **SC627-03:**
  - Annex 6.28's R12 item 1 and T156 admit minimum service after an unproven restore only after the owner's acknowledgment and under containment.
  - T04 and T13 are scoped to proven restores, and T176 covers the unproven case.
  - A replica whose replication was disabled before the loss proves nothing later than the disable.
- **F627-04:** the status warns in three cases: no verified off-machine archive exists, the newest one is too old, or the latest attempt failed. The schedule is an attempt cadence, and owner-declared targets get their own row in the protection statement.
- **Points from your §§4–5:**
  - unattended archive writing without the reading secret;
  - owner-only authority for configuration, restore, acknowledgment and review;
  - the backup component role;
  - sealed custody;
  - D-150 for unresolved operations;
  - the corrected D2 assessment.

Everything here was written by Claude (Anthropic family); you are outside that family.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** The other files of your previous package are unchanged at the hashes it recorded.

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_Core_6_27_Astra_Review.md` | `90708919ec7a894aa82b4ed535457e89cf8c4547a862ea8a51586a0d84f62e63` | Your review being repaired |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_27.md` | `6c0cfeb55c217440dc9148337a9970f8700d95fa8d39d77c88f2f6fd748e488e` | Predecessor candidate |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28.md` | `1f193ff5ae8cb3caf8ff0d118057b668dd638b362c52de8795b62d8440f6bbc0` | **Subject** |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_28_Change_History.md` | `7cfe397d70230cccff399b38ef72338bdaabc3b608cad51a0d568ac027fd1932` | **Subject**: change history A.38, with dispositions and the corrected tension assessment |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` | **Subject**: retrieval annex 6.28 |
| `workplans/active/UPMS_Architecture_Manual_Candidate_6_28_Annex_Retrieval_Scale_Change_History.md` | `0c6c4ccd57aba85d68e79d35cc60c1da02636fd6663c24343d5a928b7966691c` | **Subject**: change history A.38R (annex 6.26 → 6.28) |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26.md` | `4abadeaa8caebf1b57ce68b3a0015ada14c7eb4fdd5662e2a07dbb0314936e14` | Accepted core |
| `workplans/active/UPMS_Architecture_Manual_Review_Candidate_6_26_Annex_Retrieval_Scale.md` | `8659f2ce308921939c83c051793f7125894bf7a070d4d5f735de56caea39a7ab` | Accepted annex |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is your counterexample removed without a new one? Check SC627-01's processor narrowing, SC627-02's surviving manual copy, SC627-03's T176 trajectory against R12, T04 and T13, and F627-04's first failed upload.
2. **Containment.**
   - Is it complete for Slice 1a-core and for the principals and roles of later slices?
   - Can the owner's own work continue usefully under it?
   - Does narrowing to local processors or pausing derivation conflict with anything the restore itself needs: the index rebuild, purge, the recovery log, D-150?
   - Is the restore review well defined, so that it neither widens authority beyond the archive's configuration without a recorded revision nor leaves a scope contained with no way out?
3. **Deletion states.** Do `managed_complete` and `complete` stay truthful? Are they consistent with §12.4, annex R11, D2 and DL2 of §15, and the deletion status D4 already specifies?
4. **New problems.** Anything the repairs introduce: wording, references, or tests that no longer discriminate.
5. **Scope and replay.** Do A.38 and A.38R replay exactly? Does A.37 followed by A.38 give the intended change from 6.26, and nothing else?

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS Core 6.28 Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for SC627-01 to SC627-03 and F627-04.

Then decide **PASS or NO-PASS for core 6.28 with retrieval annex 6.28 as the successor of core 6.26 with annex 6.26**. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous review.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_Core_6_28_Astra_Review.md`.
