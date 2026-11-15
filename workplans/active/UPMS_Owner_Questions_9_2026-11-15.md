# UPMS Owner Questions, Set 9: Optional Backup (15 November 2026)

15 November 2026 · prepared by Claude (AI, Opus 5.5) under the authority the owner delegated on 7 November (D-147) · owner questions, not decisions

You asked for optional backup with portable archives, cloud drives and an online second machine (D-163, D-164). The design and its specification have now passed independent review by Astra (OpenAI family):
- **Core 6.29**, with retrieval annex 6.28: three review rounds, ending in a PASS with one nonblocking wording item.
- **D4 0.48**, with evidence 1.50 and profile 0.54: eight review rounds, ending in a PASS with no new finding.

Questions 1 and 2 are ratifications. Question 3 confirms defaults I chose. Questions 4 and 5 ask for facts only you have. Each has a recommendation.

## 1. Ratify core 6.29 with retrieval annex 6.28

| File | SHA-256 |
| --- | --- |
| `UPMS_Architecture_Manual_Review_Candidate_6_29.md` | `d25d5440f047dfae7456a8cb7e0eecb0e21886f6841a4fa5f91e70336d25912b` |
| `UPMS_Architecture_Manual_Review_Candidate_6_28_Annex_Retrieval_Scale.md` | `be759ca7c40df7dbcc8bc75776a738085b9d070a351e330e9ddd078d71c64cda` |
| Review: `UPMS_Core_6_29_Astra_Review.md` | `f536b1a9d51bccdc793b2c54b62e7e76efb8e74c88664cc87aa793a1504d72f4` |

What it decides:
- Backup is optional and recommended, through portable archives, an online replica, or both.
- The instance always states what it would lose.
- After an archive restore that cannot prove it has the latest log, the system serves only you, runs no model on a scope until you review it, and tells you what may be missing, including deletions it may have undone.
- Deletion is "complete" only when no copy can still hold the content. Until you confirm that no hand-made copies remain, it is "managed copies complete".

Astra's nonblocking F629-01, a weaker attestation wording in test T177, is carried to the next core revision; D4 and the evidence already use the stronger rule.

**Recommendation: ratify.** This replaces core 6.26 and annex 6.26 as accepted-current.

## 2. Ratify D4 0.48 with evidence 1.50

| File | SHA-256 |
| --- | --- |
| `UPMS_D4_Specification_Slice_1a_Core_Candidate_0_48.md` | `5825c1cab5855e82ff860a4995b1056a90b13f1686e1ab5afa65ff74c166167e` |
| `UPMS_Evidence_Specification_Slice_1a_Core_Candidate_1_50.md` | `311c321545b74501db411ac8ef00324a8995c380788bb16369e0202c9dad45fa` |
| Review: `UPMS_D4_0_48_Evidence_1_50_Astra_Review.md` | `6006d0a78cc073cfb3de5bdb7e0daa2d9439d57bf8698ee262d7e0b8854e0dd9` |

They specify:
- the archive format, with its keys and signature;
- publication that never overwrites an earlier copy;
- the copy policies, with an inventory;
- restore with proof or acknowledgment;
- containment and per-scope review;
- the deletion states.

The reviews also found a flaw that D4 0.41 already had, and this revision fixes it: a restore could treat a request that had failed as if it had succeeded. Now an operation whose outcome is unknown is never guessed; you decide it with `upms restore resolve`.

**Recommendation: ratify, together with question 1.** Without question 1 it cannot take effect, since it depends on core 6.29. Profile 0.54 stays a proposal until Gate 0, as every profile revision has.

## 3. Confirm the defaults I chose

These are proposed defaults, not your decisions until you confirm them. Each can be changed later.

| Default | Value |
| --- | --- |
| Automatic archives | On at setup, daily at 03:00, at orderly shutdown (up to 2 min), and within 10 min after a deletion finishes purging |
| Copy policy | One updated copy per target (your choice, D-164) |
| Dated copies, if you choose them | Keep the latest 3 |
| Warning | When no verified off-machine copy exists, when the newest one is older than twice its period, or when the last attempt failed. It shows as one line at session start and never blocks work |
| Cloud-drive deletion | rclone's hard-delete option, so replaced copies skip the provider's trash; provider-kept versions stay listed until you confirm they are gone |

**Recommendation: confirm as listed.**

## 4. Which cloud drive, and your sign-in

Probes P-13 (full archive round trip) and P-14 (provider behavior) are now required for Gate 0, and both need a real cloud target.
- **Which drive will you use first?** Google Drive, OneDrive, MEGA or another.
- **Signing in.** You sign in yourself with `rclone config`; I never enter credentials. Google Drive first needs your own OAuth client from the Google API Console, because rclone's shared one is being retired during 2026. MEGA asks for your email, password and, if you use it, a two-factor code.

**Recommendation:** whichever drive you already use. If you have no preference, OneDrive or MEGA needs the fewest setup steps.

## 5. The recovery kit

When archives are first enabled, UPMS shows the recovery kit once: the private key that opens archives, the public key that verifies them, and the instance identity. Without it no archive can be restored; with it, every archive can be read.

**Recommendation:** keep it as you keep the OpenBao material under D-139: in your password manager, with a printed copy stored away from this machine. Please confirm.

## Still open, not asked now

- **Gate 0** still needs probes P-8 (local key store), P-13 and P-14, and the earlier probe residuals.
- **The second machine (D-152)** is needed only if you ever want the online replica.
- **Implementation** of backup and of D4 0.41's retrieval has not started.
- **Calibration values and the retrieval-bench adoption** come later.
- **Nothing is pushed.**
