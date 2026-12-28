# UPMS P105 · What a reader is shown

27 December 2026 · SSDP 7.2.1, D4. D-249 binds Amendment 7 draft 3 at
`cd4e96fbf4b1a41317bd9f95f0329fc31e7c466e9711eeda54fdd5ea4f3c8b21`.
D4 0.86, evidence 1.90, their six amendments, core 6.35, annex 6.33, profile 0.61 and D1/D2 matched the local authority hashes.
The candidate implements points 7, 12, 13 and 14. Source changed by +152/−81 lines against the supplied P105 base.

| Point and witness | Behavior checked |
| --- | --- |
| 7 · W-121 | Readable unserved kinds get `unsupported_in_slice`. Absent and tagged revisions keep the same §7.2 `not_found_or_unauthorized` refusal. Full history shows attribution and the withheld-body mark. Empty and populated checkpoint record-reference lists yield identical history text, claim status and comparison marks. |
| 12 · W-126 | MCP excerpt, full and locator expansions mark their citation `support: unassessed` in data and “support unassessed” in text. The witness also recounts the two delivered parts. |
| 13 · W-127 | Overview, context and a fresh MCP session’s first context agree on exact-bound and crossing UTF-8 prefixes. The cut mark is present only after a cut. Session initialization follows §19. |
| 14 · W-128 | MCP, terminal echo and filename diagnostics show visible control codes. The witness recovers original data fields and checks both an Arabic join and a variation selector. Escaped output enters the send sizes and search excerpt limits. |

**Removed.** History no longer resolves record links or computes claim status from them in its words-only checkpoint projection. The two recent-event byte slices now share one quotation function. The terminal-only C0 substitution now uses the same escape function as reply text.

**Previously raw.** U+061C, U+200E and U+200F passed through quoted bodies, task names, labels, purposes, checkpoint file references and headings, and terminal echo. Plain formatting also passed names in attributions, conflicts and offers, hub titles, filenames in initialization and configuration diagnostics, and invalid argument text. Confirmation inputs previously used terminal-driver echo. Prompt routing still follows the stdout stream.

## Evidence

Whole modules passed for P105 (7), index E2 (28), upgrade serving (17), terminal (32), and P91/P87 (39).
The Unix-socket cases ran. The first launcher’s scratch alias became unreadable after dump protection was set.
Clean reruns used a separate launcher process for the short path. The environment and model directories resolved
one parent above the supplied shorthand.
[Reader, E2 and upgrade](../../scratch/logs/p105-whole-touched.txt) ·
[Terminal](../../scratch/logs/p105-terminal-final.txt) · [History and context](../../scratch/logs/p105-history-context-final.txt)

The seven D-249 faults failed at their intended assertions. They reveal claim status, reuse the absent refusal,
remove expansion text or locator data support, shorten an event, pass U+061C, or escape a joiner. The 12 updated
faults also failed at their intended checks. All 5,003 registry anchors matched.
[New faults](../../scratch/logs/p105-mutants-final.txt) · [Updated faults](../../scratch/logs/p105-older-mutants.txt) ·
[Anchors](../../scratch/logs/p105-anchors.txt) · [Oracles by sentence](../../scratch/logs/p105-oracle-map.txt)

**Material findings.** The history claim-status inference and partial control list were code gaps. A coordination locator also needed its record identity in the text citation. The upgrade regression exposed a moved confirmation prompt when stdout was piped. The implementation now keeps the prompt there and escapes the terminal echo.

**Realized results and null envelope.** Synthetic stored records, both MCP output forms, PostgreSQL projection and fallback, and PTY echo and confirmations. Results bound these fixture paths. The repository-wide suite, production history, live restore, real secondaries, wrapped displays and independent acceptance are outside the run. No agents were delegated.

**Variants.** At least six local implementation states reached checks between the first witness probe and the
prompt-stream repair. The earlier subprocesses shared the working tree, so their exact intermediate states are
unbound. Two preliminary campaigns exercised the seven new faults. The final source parents 19 single-fault copies.
Cases were chosen from D-249 and use synthetic data. No held-out data or inherited selection trials entered this work.

**Open.** W-121 and W-126–128 await independent acceptance. F-RP94-01 remains with point 9 before the first live secondary.
F-B78-08 remains for access explanations and delayed unframed pastes. F-B78-12 retains wrapped-screen and old-build coverage limits.

**Recorded tensions.** Searched D1 1.22 F-46/F-49 and Definition 16.10, D2 1.18 §§2 and 10, local owner records,
semantic history and the B78, CJ and 10a reviews. Claude’s F-I10AC3-01 under Definition 16.10 was resolved in 10a
by withdrawing the rendering body from expand. D-249 answers the refusal wording in F-CJ-06. Local records
carry SC-16C8C-01 and F-080-01 under D-209, F-A4-14 under D-214 and F-B28-01/02 under D-228. Hosted issues, private
discussions and unbound trees were unreached. No new D1/D2 tension or Serious Challenge found.
