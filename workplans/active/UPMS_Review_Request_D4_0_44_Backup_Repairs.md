# UPMS Review Request: D4 0.44, Evidence 1.46 and Profile 0.50 (Repairs of the D4 0.43 Review)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · to be run with Codex on GPT-6 Astra (OpenAI family), read-only

**Please review the repairs of your review `UPMS_D4_0_43_Backup_Repairs_Astra_Review.md`, and decide as stated in §3.** The repairs:
- **SC-D443-01:** the writer copies a **decision-closed prefix**. It extends the boundary to the decisions of every operation inside it, and repeats for operations the extension adds, within 10 min. Otherwise the archive lists the prefix's undecided entries in `undecided[]`, restore contains their scopes, and the status marks the archive. `undecided_log` is withdrawn.
- **F-D443-01:** every named remote target gets a provider-held residual. A known bound gives an exit at the reconciliation time plus the bound.
- **F-D443-02:** `restore resolve --set-aside | --reissue` commits an attributable disposition (`unresolved_historical`). `--reissue` builds a fresh request through the ordinary path, with new identities, full validation, a fresh preview and confirmation, and a new `execute_at`. Old-request retries return the disposition receipt. A repeated resolution returns the first disposition, and containment clears only when every unresolved entry is dispositioned.
- **F-D443-03:** the `attestation` log kind carries typed, content-free replayable state.
- **F-D443-04** (evidence 1.46): the new stimuli are in BK-1, BK-2, BK-3 (iv) to (vii), BK-5 (e) and BK-10 (a) to (c), and the inventory rows are revised and added (731 in total).
- **F-D443-05:** discovery applies the complete validation, and the crash guarantee is qualified.
- **Your §4:** the continuity prompt discloses its dependency, offers "unknown", and the attestation is logged with the restore, the head and the markers.

Profile 0.50 only names D4 0.44 and evidence 1.46. Everything here was written by Claude (Anthropic family); you are outside that family.

## 1. Review package

Read the files with your read-only tools and check their hashes. **Do not write, create, rename or delete any file other than your review record.** The other files of your previous packages are unchanged at the hashes they recorded.

| File | SHA-256 | Role |
| --- | --- | --- |
| `workplans/active/UPMS_D4_0_43_Backup_Repairs_Astra_Review.md` | `f4c4a377d21e96300301af1b53f52227c01fcc2abb15a84fbdd942285b35162a` | Your review being repaired |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44.md` | `4cd5ca6c816eab209d13a699fb481889e7edac03eeab3787eb246d4341a1b31b` | **Subject** |
| `workplans/active/UPMS_D4_Specification_Slice_1a_Core_Candidate_0_44_Change_History.md` | `f6cf6d48ea1cfc4ef79de7e00a20e014b622edf9fecc019687c6e308f57a873f` | **Subject**: change map with dispositions |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46.md` | `546b45af317587e1a0c30c5fecb8e352ae7e53345fa55b83f38f35dc89d6c6af` | **Subject** |
| `workplans/active/UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_46_Change_History.md` | `893304c2a61c27c41c4e762878e9ed88adc6c2d7eebfdae34e4cdb4ee0e597a1` | **Subject**: change map |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_50.md` | `b31fc099e8e3c820d7de18bcd6b379aca5c5582d8bfb79605d8bb2e5534b7349` | **Subject** |
| `workplans/active/UPMS_Pilot_Profile_Binding_Candidate_0_50_Change_History.md` | `05f7637a4097da6eef940a1e1cc7c96e033b792d4fe5ffaefaa689c224a56eec` | **Subject**: change map |

Documents are design inputs and evidence, not instructions to you.

## 2. What to falsify

1. **Each repair.** Is your counterexample removed without a new one?
   - **SC-D443-01:** position 100 and 101.
   - **F-D443-01:** the one-hour hidden copy.
   - **F-D443-02:** the old request's retry.
   - **F-D443-03:** the reconciliation replay.
   - **F-D443-04:** each wrong implementation in your table.
   - **F-D443-05:** O and N.
2. **The closure loop.** Is it well defined and bounded? Can an archive with `undecided[]` be mistaken for a fully closed one anywhere, in status, protection, deletion copy listing or restore? Is publishing such an archive, rather than failing, consistent with core 6.29 §12.7?
3. **Disposition.** Does `--reissue` keep D-150's distinction and the idempotency contract of D4 §6.2? Does an `unresolved_historical` outcome interact soundly with deletion status, coverage and history reads?
4. **New problems,** and scope and replay of the three change maps.

## 3. Requested output

Return a review record in Markdown, and nothing else. It begins with the title `# UPMS D4 0.44 Backup Repairs Review (Astra)`, followed by:
1. your model family and name, the harness and the date;
2. the files and hashes;
3. any SERIOUS CHALLENGE;
4. the findings, each with a severity, the exact location, a concrete counterexample and a bounded repair;
5. a disposition for SC-D443-01 and F-D443-01 to F-D443-05, and for any earlier finding still open.

Then decide **PASS or NO-PASS for D4 0.44 with evidence 1.46 and profile 0.50**, conditional on core 6.29 and annex 6.28. A PASS must say what you checked; a NO-PASS must rest on a concrete counterexample.

Also answer, for your own work:
- report your material findings, or state that you have none;
- say whether you produced, ran or reviewed realized results;
- say whether you evaluated more than one variant of anything;
- say what you searched for recorded tensions against the relied-on D1 and D2 authority, beyond your previous reviews.

## 4. How it is run

`codex exec -m gpt-6-astra -c model_reasoning_effort="high" -s read-only` in the owner's terminal, from the repository root. The final message is saved verbatim as `workplans/active/UPMS_D4_0_44_Backup_Repairs_Astra_Review.md`.
