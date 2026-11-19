# UPMS Gate 0 Probe P-15 Script Review (Astra)

**Reviewer:** OpenAI family; GPT-6 Astra as named by the supplied invocation, not independently attested here.  
**Harness:** Codex, read-only.  
**Date:** 19 November 2026.  
**Governing method:** SSDP 7.2.1; no overriding `protocol_version` is assigned.

This is a cross-family review of Claude’s script and tests. It is not blind: the author’s explanation and previous OpenAI reviews were available. Shared sources and previous-review anchoring remain common-mode limits. No subagents were used.

I ran no script, test or rclone command, accessed no credentials, and created, changed or deleted no files. This response is the review record for the caller to save.

## 1. Files and hashes

All nine supplied hashes matched at intake and again at completion.

Here, `active/` means `workplans/active/`. Other paths are repository-relative.

| File | Verified SHA-256 |
| --- | --- |
| `AGENTS.md` | `11706238f0677d2e5b9cdd20537152bc08c36c25c72ebbed7f34ce81e76ab3e2` |
| `active/UPMS_Owner_Ratification_Pilot_Profile_0_58_2026-11-18.md` | `0f0a31708402535e01ee730b5bc0b99df4c0163c7fac4f1f57f643de7a9a9759` |
| `active/UPMS_Pilot_Profile_Binding_Candidate_0_58.md` | `b739456491738f34e00bad76dbdb4caa1e4b232a1eaf815109c239b3f3901cdf` |
| `active/UPMS_Pilot_Profile_Binding_0_58_Astra_Review.md` | `ce5254a3a4c7ce58c4bbcab78577639fd78bee04ba88566865fb85a7a0d5ca46` |
| `active/UPMS_Owner_Decisions_Increment_5_Limits_2026-11-18.md` | `db637a9ee2cc34838b2c8d1edef2da00577b44c9e9fa79e7d20382f250c78dac` |
| `src/upms/backup.py` | `b21c2bacd01af70edbad3b5a4fb4f0759751f2371c9ecff5d34dc5f48ab6ae67` |
| `probes/gate0/p15_refresh_token.py` | `3070b43c14abbcbb9bf2744768481c38d1f24c06d73093a776b2b5b6023c65c8` |
| `probes/gate0/test_p15_refresh_token.py` | `6e4336ed862b3f3284a9d2a0fcdc45850aceddd70bb8624d24835e86e7de99e2` |
| `probes/gate0/README.md` | `1c1bc571e332adfb4af93178e264615269ebe3f9d5132e4132b40b60b9e6a0e4` |

Supplementary repository records inspected for authority and recorded tensions:

| File | SHA-256 |
| --- | --- |
| `active/UPMS_Owner_Ratification_D1_1_22_2026-11-09.md` | `4db24da7b2db36460b94869d207ccb1b7a7cc2fd0720a819f5f37dd953c7e6b5` |
| `active/UPMS_Theory_Evidence_Formulation_D1_Candidate_1_22.md` | `6ccc227b58d31d6fb57ed4e04bc00eb27c33991c19e61c80e550a34a7385be26` |
| `active/UPMS_Owner_Ratification_Core_6_25_D2_1_11_2026-11-06.md` | `16f326f52228485beac9e54989d9430546b55c3b58fa40cbf83b015f0c7ed5f6` |
| `active/UPMS_Retrieval_Method_D2_Candidate_1_11.md` | `3efaf91595a1e188c579e3eb0770d2741b26e8de53786f8bb24388d91004c95f` |
| `active/UPMS_D1_1_22_Astra_Review.md` | `7c06b745c295da3bdd21e1c57b11ee3dd57453fe5b24293c4a38a99412839a28` |
| `active/UPMS_Core_6_25_Findings_Closure_Ledger_Astra.md` | `a7d14632bc8f13f384d34aecbfeda1e65443061b903b6391ab4798ffaaef26d9` |
| `active/UPMS_R19_R20_Item_Closure_Astra.md` | `ce10944c3273be64e7248451dbedf74f3d03296ccdd896f269094902dec5bc89` |
| `active/UPMS_Candidate_6_26_Astra_Review.md` | `e9471d1b41318e93ff5084d14b1f1038ba079fbc66daffee9b021f7ff5b0e43b` |
| `active/UPMS_Owner_Ratification_Core_6_26_D4_0_36_Evidence_1_38_2026-11-07.md` | `fe10a13902c6851bd7836addafff5e4ad001d30b665a98dacc72541c5fde5e40` |
| `active/UPMS_Owner_Decisions_Host_Check_Scope_2026-11-07.md` | `e6e6c11fa43ef4d060245ba3adac3773c33de5b742d1207404f87c276b3f863e` |
| `history/SEMANTIC_EVOLUTION.md` | `74fcf27326af2fcc060934d9b7ed40bc24d6cb8badb91b` |

**Correction to the preceding history digest:** the full verified SHA-256 is `74fcf27326af2fcc060934d9b0475074c0838046b9d7ed40bc24d6cb8badb91b`.

Upstream sources below were inspected through read-only web access at explicit release tags. They are source evidence, not verification of the installed binary.

## 2. SERIOUS CHALLENGE

**None newly raised against D1, D2 or the ratified observational scope of P-15.**

The blockers below concern the script’s realization of recovery, outcome precedence and output confinement. Profile 0.58 requires restored access before deletion; its previous review explicitly interprets that as the owner’s continuing working configuration. A successful cached-token listing is insufficient to establish that condition after refresh-token invalidation.

L-P058-01 remains applicable: even a correctly obtained P-15 Pass does not establish future refresh-token usability or a universal no-rotation property.

## 3. Findings

### F-P15-01 — High, blocking: cleanup can delete the usable replacement before recovery

**Location:** `p15_refresh_token.py:290–308`, particularly the listing at line 301 and deletion at lines 305–306. Tests: `test_p15_refresh_token.py:54–79, 341–359`.

**Concrete counterexample:**

1. The original contains access token A0, still valid for another 30 minutes, and refresh token R0.
2. A exchanges R0; the provider returns R1 and invalidates R0. A persists R1.
3. B cannot refresh R0. The probe correctly reports Fail and retains both copies.
4. The owner immediately invokes `cleanup`.
5. The original’s listing succeeds using cached A0. No refresh tests R0.
6. Cleanup deletes A, including R1, and reports `done: true`.
7. When A0 expires, the original cannot renew access.

This is precisely a rotation trajectory the probe is intended to handle, not a claim that Google necessarily behaves this way. Rclone’s token source returns a cached valid token without refreshing it. [Rclone v1.76.0 token source](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/lib/oauthutil/oauthutil.go).

The fake also permits this trajectory: it considers only expiries beginning with `2000` expired. Its original fixture therefore bypasses refresh validation during cleanup. The negative cleanup test explicitly injects `fail`; it does not test an invalid refresh token behind a usable access token.

**Bounded repair:** Do not use an ordinary listing as automatic proof of recovery. For this one-off tool, a simple acceptable route is to retain A/B until the owner completes reconnection against the exact original configuration and explicitly confirms recovery. Alternatively, establish a fresh successful refresh whose resulting credential is persisted in the continuing original before deletion. Do not test recovery by refreshing A or B in place.

Add the cached-access/invalid-refresh trajectory as a discriminating test.

### F-P15-02 — Medium, blocking: interruption can hide a persisted replacement

**Location:** `p15_refresh_token.py:246–270`; comparison occurs only after both listing calls complete. Test: `test_p15_refresh_token.py:260–271`.

**Concrete counterexample:**

1. A successfully writes replacement R1.
2. During B’s listing, the owner presses Ctrl-C.
3. `KeyboardInterrupt` transfers control to line 268.
4. The copy rereads at lines 249–261 and original comparison at lines 262–265 are skipped.
5. `decide()` sees no `refresh_token_equals_r0: false`, so reports Inconclusive.

A parsable replacement is present in A, but the required Fail precedence is lost. This matters because a Fail also triggers the profile’s requirement for a D4 credential-write-back repair before archive reliance.

**Bounded repair:** After stopping and reaping the launched child, perform guarded, read-only final observations of every existing copy and the original, including on interruption or unexpected exceptions. Preserve interruption as an inconclusive reason, but allow an observed replacement to take precedence. An interrupt before any exchange remains Inconclusive.

Extend the test to interrupt B **after A has persisted a replacement**. The existing test interrupts the first listing before any replacement exists.

### F-P15-03 — High, blocking for automatic cleanup: deletion is not bound to the failed run’s configuration and remote

**Location:** `p15_refresh_token.py:176–183, 290–307, 314–315`.

`kept()` selects every matching probe-directory name beside whichever configuration the caller supplies. It retains no association with the original configuration or remote used by the failed run.

**Concrete counterexample:**

1. A failed run against configuration X and `upms-gdrive:` retains A/B.
2. Configuration Y resides in the same directory and has working access to another account.
3. `cleanup --config Y` lists Y successfully.
4. The same parent-directory scan finds X’s A/B and deletes them, although X remains broken.

Similarly, `cleanup --remote other:` can authorize deletion through an unrelated working remote in the same configuration. Cleanup does not repeat the run’s Drive-type check.

This counterexample requires neither a symlink attack nor an untrusted process. It follows from supported command-line options.

**Bounded repair:** For the requested one-off use, bind cleanup to the original configuration and `upms-gdrive:` used by the run, and refuse mismatches. If generic options remain, retain minimal private run identity sufficient to select only that run’s directories and recovery target. Treat a directory-enumeration error as unknown, not an empty inventory.

Add tests with two configurations sharing a parent and with an unrelated working remote.

### F-P15-04 — Medium, blocking for the stated output contract: interruption handling does not cover the whole operation

**Location:** `p15_refresh_token.py:214–222, 275–287, 290–308, 320–321`.

The broad exception handler covers only part of `run()`. Version discovery happens before it; pass cleanup happens after it; `cleanup()` has no equivalent outer handler.

**Concrete counterexample:** Press Ctrl-C while the initial `rclone version` subprocess is running. `rclone_version()` does not catch `KeyboardInterrupt`, and the call is outside `run()`’s guarded block. The process emits a Python traceback containing machine paths instead of the promised JSON document. Interruption during cleanup has the same output defect.

This establishes a path-disclosure and result-integrity defect. It does **not** establish that normal token values escape through these particular tracebacks.

**Bounded repair:** Put preflight, operational work and cleanup under one sanitized operational exception boundary. Emit fixed reason identifiers rather than exception text or tracebacks. Preserve existing copies on failure, report partial cleanup accurately, and combine this with F-P15-02’s final observations.

Scope the guarantee to catchable failures with writable output; SIGKILL, power loss and broken output transport cannot guarantee a completed JSON document.

## 4. What the implementation gets right, and remaining claim limits

### Normal execution and rclone fidelity

- **Copy construction:** The script calls the actual `_snapshot_config`, with distinct tenant identifiers, and checks each copy against the initial digest before modifying it. That helper verifies a private regular file owned by the current user and creates a private directory and configuration.
- **Expiry rewrite:** For the ordinary single-line token form exercised by the fixture, the rewrite preserves the token fields other than expiry, uses a private temporary file and atomically replaces the copy.
- **Refresh path:** Drive’s ordinary user-OAuth branch uses rclone’s OAuth utility. An expired token reaches refresh; changed token state is submitted to the configuration mapper. Alternate authentication modes should not be inferred equivalent. [Drive client construction](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/backend/drive/drive.go), [OAuth utility](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/lib/oauthutil/oauthutil.go).
- **Omitted refresh token:** Rclone’s module file selects `golang.org/x/oauth2 v0.37.0`; that dependency preserves the submitted refresh token when the response supplies an empty one. Consequently, an unchanged persisted R0 does not distinguish omission from a response returning R0. [Dependency binding](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/go.mod), [refresh-response handling](https://raw.githubusercontent.com/golang/oauth2/v0.37.0/internal/token.go).
- **Actual persistence:** Configuration-map writes reach the configured file. Save failures can be logged without making the listing fail, so the script’s affirmative reread is necessary and useful. [Configuration mapper](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/fs/configmap.go), [configuration save handling](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/fs/config/config.go).
- **PATH-only environment:** This matches `RcloneTarget`. Absence of `HOME` is not automatically fatal on Linux: the home-directory dependency can use `getent passwd` through PATH. Actual host compatibility remains untested. [Home-directory lookup](https://raw.githubusercontent.com/mitchellh/go-homedir/v1.1.0/homedir.go).
- **Normal oracle:** When execution reaches all observations, both successful listings, both affirmative write-backs, both R0 comparisons and an unchanged original digest are required for Pass. I found no ordinary-path false Pass bypassing those predicates.

### Credential retention and removal

Normal listing stdout is discarded; stderr is confined to a mode-0600 file inside its mode-0700 copy directory. Token values and digests are not inserted into the normal result. The retained private stderr can contain credentials and must remain outside published evidence.

Rclone creates temporary new-configuration and old-configuration files beside the selected configuration, preserves the existing file mode, and uses renames. Failed writes or removals can leave remnants. Removing the entire probe directory therefore covers these siblings, provided removal succeeds. [Rclone configuration writer](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/fs/config/configfile/configfile.go).

**A reported Pass does not imply successful removal:** lines 275–279 can return `outcome: pass`, exit 0 and `copies_removed: false`. The failure is visible, so this is not a hidden measurement failure, but an evidence record must carry it and recovery instructions should cover it. A cleanup-failure test is missing.

Before exchanges begin, a setup failure can leave zero or one completed copy. The script reports the number handed over. “Both copies retained” should be scoped to runs that reached the two-copy stage.

### Limits best handled by disclosure

These do not independently block the bounded probe:

- The script observes final persisted tokens, not OAuth response bodies or an exchange transcript.
- Two listing invocations do not prove exactly two HTTP token requests. Rclone can retry refresh attempts. [Token-source retry loop](https://raw.githubusercontent.com/rclone/rclone/v1.76.0/lib/oauthutil/oauthutil.go).
- Requiring a different access-token string is conservative: a successful refresh returning the same access token with a renewed expiry would be Inconclusive.
- The original digest comparison establishes byte equality at the final observation, not continuous immutability or immunity to subsequent changes.
- The version string is recorded but neither pinned nor an executable digest. Any evidence must identify the actually used build and retain L-P058-01.
- Normal one-run use assumes the private configuration directory and no concurrent invocation manipulating these probe copies. `kept()` is a preflight scan, not mutual exclusion.

## 5. Test assessment

The source contains **26 tests**. The author’s “26 tests, OK” remains an attributed result; I did not reproduce it.

The tests provide useful coverage of ordinary outcome predicates, copy/environment selection, retained-file permissions, timeout, injected subprocess output, malformed write-back and original-file changes. They do not establish real rclone or Google behavior.

Material gaps are:

| Missing discriminator | Why it matters |
| --- | --- |
| Valid cached access token with invalid refresh token during cleanup | F-P15-01 |
| Replacement persisted before interruption of B | F-P15-02 |
| Cleanup using a different configuration or remote | F-P15-03 |
| Interruption during version discovery and cleanup | F-P15-04 |
| Removal failure and directory-enumeration failure | Distinguishes completed cleanup from unknown or retained state |
| Realistic configuration-save failure and leftover backup files | The fake’s single `os.replace` does not model rclone’s old-file rename and logged save failures |

The fake’s expiry predicate is a fixture convention, not a model of actual token validity. Its cleanup tests therefore cannot support the claimed recovery guarantee.

## 6. Decision

**NO-PASS for running this script revision once against the owner’s remote.**

The decision rests on concrete counterexamples, principally automatic deletion of the only persisted replacement while the original merely retains a temporarily usable access token. Wrong-target cleanup independently permits deletion before recovery. Interruption can also suppress a persisted replacement’s Fail classification and breach the promised output boundary.

The normal measurement path is substantially aligned with P-15. The necessary repair is bounded to recovery/deletion authorization, final observations after catchable failures, and sanitized operational output. No new retrieval method, architecture framework or exhaustive OAuth emulator is required.

This decision is not a P-15 provider result, rejection of profile 0.58, Gate 0 judgment or deployment authorization.

## 7. Reviewer disclosures and fresh tension search

**Material findings:** F-P15-01 through F-P15-04. The remaining limitations are identified separately above.

**Realized results:** I produced file-hash and source-inspection results and prepared this execution-review evidence. I reviewed the author’s reported test outcome only as an attributed statement. I produced, ran or independently verified no probe, test, provider or recovery result.

The examined envelope includes the supplied script and tests, `_snapshot_config` and relevant `RcloneTarget` behavior, profile/decision bindings, selected upstream release-tag source and recorded tensions. Materially unexamined areas include actual credentials, the installed binary, live Google responses, real filesystem failures and process interruption, and complete archive/restore behavior. Materiality was assessed against credential confinement, recovery preservation, truthful outcome classification and authority fidelity.

**Variants:** One probe implementation and one test implementation were reviewed. Multiple logical failure trajectories and the fake’s behavioral branches were considered. Zero executable variants or experiments were produced or run; there was no empirical selection or held-out reuse. Earlier author trial history was not reconstructed.

### Search beyond previous reviews

I freshly searched local `workplans/`, `history/` and `src/upms/README.md` for current D1/D2 filenames, predecessor revisions D1 1.20–1.21 and D2 1.3/1.7–1.10, and identifiers including F-31, V4-20c, F-D122-01, F625-01 and SC-P6-01. Discovery matched 306 files; this is not a claim to have read all of them.

I inspected relevant current-owner passages, ratifications, the findings ledger, R-19/R-20 item record, core 6.26 review, D1 1.22 review and semantic history.

| Binding / tension | Recorded entries and asserters |
| --- | --- |
| D1 1.22 §0.1, **F-D122-01** | Astra records nonblocking predecessor-label debt; the owner ratification, recorded by Claude, carries it to the next D1 revision. |
| D2 1.11 §2, **F625-01** | Astra’s ledger records the missing model-token unit; owner D-135, recorded by Claude, retains editorial debt while the defining equation governs. |
| D1 propagation/terminal warrants, **TE-R11, TE-R17, V4-12** | Astra’s ledger and core 6.26 review retain open scope; owner D-148, recorded by Claude, explicitly defers it and requires D1 reopening before dependent capability. |
| SSDS exchange, **V4-15** | Astra’s ledger retains the obligation; owner D-149, recorded by Claude, defers it to integration. |
| **R-19 / R-20** | Astra’s ledger records closure gaps; its item record establishes bounded R-19 closure with D-39 preserved and retains R-20 residuals. Astra’s core 6.26 review records successor-text disposition; the owner subsequently ratifies that successor. |
| Retrieval oracle, **F621-01** | Astra’s ledger retains the T148 defect; the core 6.26 review records candidate-text closure, followed by owner ratification. This is not runtime qualification. |
| Context allocation, **SC-P6-01** | The ledger and core 6.25/D2 1.11 ratification record the owner-decided response and retain operational evidence obligations. |

D1 1.22 F-31’s restore-incompleteness disclosure and D1 §15/D2 §14’s open evaluation obligations remain applicable. P-15 supplies no closure for them. No additional unraised D1/D2 tension changing this bounded execution decision was found in the inspected material.

No separate local issue home or initialized PEM root was found; `.github/` was absent. No suitable connected issue-search tool was available. External issue trackers, original owner conversations and complete historical evidence chains were not accessed. Identities above are attributed from record contents, not inferred from writing accounts.

Memory supplied review-discipline guidance only; current authority and findings were checked against the repository and cited upstream sources.

