# UPMS Gate 0 Probe P-15: the Refresh Token Under the Per-Run Copy, 19 November 2026

19 November 2026 · run and written by Claude (AI, Opus 5.5) under the owner's delegation (D-147), after Astra's PASS of the script · **evidence record, not authority**: it accepts nothing and passes no gate

P-15 is defined by the ratified profile 0.58 §6 (`UPMS_Pilot_Profile_Binding_Candidate_0_58.md`, SHA-256 `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf`; `UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md`). It asks whether Google Drive, through the bound rclone build, replaced the refresh token in the two exchanges the probe makes. Reading I-38's per-run copy of the rclone configuration assumes the token stays (D-172).

## 1. Setup

| Item | Value |
| --- | --- |
| Remote | `upms-gdrive:`, the owner's Google Drive remote of D-166 (type `drive`, scope `drive.file`, the owner's own OAuth client), as described in the P-14 record |
| rclone | `rclone v1.76.0`, as the script read it from `rclone version`. The version string is not an executable pin |
| Configuration | The owner's default rclone configuration, found by `rclone config file`. The author did not read it: the script read it, and printed nothing of it |
| Script | `probes/gate0/p15_refresh_token.py`, SHA-256 `7e5f65f6efe21eaf68af1cfbc3f18cf7f1f21ae460907d84c49ecc0f3a76b1ad`, checked against the reviewed hash before the run. Tests: `probes/gate0/test_p15_refresh_token.py` (`a56d04a4…`), 43 tests OK on a fake rclone |
| Script review | Three Astra reviews: `UPMS_Gate0_Probe_P15_Script_Astra_Review.md` (NO-PASS), `…_Repairs_Astra_Review.md` (NO-PASS) and `…_Second_Repairs_Astra_Review.md` (**PASS** for one run; nonblocking S01 to S03) |
| Run | One run, 19 November 2026, 08:10:08 to 08:10:09 UTC, in the owner's terminal: `.dev/env/bin/python -I probes/gate0/p15_refresh_token.py`, exit status 0 |
| Output | `probes/gate0/results/p15.json`, SHA-256 `c293af9d242746ae09447051ce1647a6faf28fc1be0b96e869643041dc963ea2`, kept as printed |

The procedure followed §6:
1. **The original.** The script read the original once, keeping its digest and its refresh token R0 in memory.
2. **The copies.** It made copies A and B with the archive writer's own `_snapshot_config`, checked each against the original's digest, and set each copy's access-token expiry in the past.
3. **The listings.** It listed `upms-gdrive:` with A, then with B. Each listing used `--config` and a `PATH`-only environment.
4. **The reread.** It reread both copies and the original.

## 2. Observations

| Check | A | B |
| --- | --- | --- |
| Listing succeeded | yes | yes |
| Token parsed after the listing | yes | yes |
| Refresh written back: a new, non-empty access token with a future expiry | yes | yes |
| Refresh token still equal to R0 | yes | yes |

- **Original:** unchanged (digest equal at the final observation).
- **Copies:** both removed after the pass. Afterwards, no `.upms-run-p15-probe-*` directory remained beside the configuration.
- **Output:** no token, token digest, subprocess output or configuration path.

## 3. Verdict against profile 0.58 §6

**Pass.**
- Both listings succeeded.
- Both copies show a refresh written back with R0 unchanged.
- The original is unchanged.

So no replacement was observed in the two exchanges, and R0 was reused after a refresh. This holds **for rclone v1.76.0, this provider account and 19 November 2026 only.**

**Effect:** the condition "P-15 … must pass before deployment qualification relies on reading I-38" is met for this build, account and date. Reading I-38's assumption is observed to hold on this run; it is not established in general. P-15 is not a Gate 0 probe: Gate 0 still needs P-8, P-13 and the earlier residuals.

## 4. Limits

These limits come from profile 0.58 §6, L-P058-01 and Astra's reviews of the script. A later reading must keep them.
- **No lasting guarantee (L-P058-01).** The pass does not show that R0 stays usable later, or that Google never replaces refresh tokens. A provider could invalidate R0 after a successful exchange, or change its behaviour.
- **What was observed.** The probe saw the tokens rclone saved, not the provider's responses. Rclone keeps the old refresh token when a response carries none. So "R0 unchanged" cannot distinguish a response that omitted the refresh token from one that returned R0; either way, nothing was replaced.
- **Two listings, not exactly two token requests.** Rclone may retry a refresh. Requiring a different access token is a conservative test of write-back.
- **One digest comparison.** The original's digest was compared at the final observation only, not monitored continuously.
- **One invocation.** The run assumes one invocation and the owner's private configuration directory. That directory being private is a deployment precondition (I-38), not checked here.
- **Interrupt reporting (S01 to S03).** These limit the script's interrupt-reporting and termination claims. They did not arise: the run was not interrupted and completed with exit status 0.
- **One run.** It was one run, at one time, from one host.

## 5. Findings and follow-up

- **None against the profile, D4 or the implementation.** The behaviour matches reading I-38's assumption for this run.
- **Follow-up:** two texts still describe the assumption as not probed; both should cite this record when next revised:
  - the claim limit of I-38 in `src/upms/README.md`;
  - the P-15 row of profile 0.58 §6.

  The profile is ratified and frozen at its hash, so its status line for P-15 is updated only by a later revision.
- **Unchanged:** every accepted text, and owner decisions D-1 to D-172.
