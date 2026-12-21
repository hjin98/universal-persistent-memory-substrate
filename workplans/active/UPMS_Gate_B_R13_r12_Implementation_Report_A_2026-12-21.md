# UPMS Gate B R13 r12 implementation report, part A

21 December 2026 · SSDP 7.2.1 · Codex · Blocked before implementation

## SERIOUS CHALLENGE SC-R13A-1 · Pre-seal owner authority and scratch use exclusion

The fixture owner can reach the r12 owner route only before the seal. The existing per-allocation use exclusion and the last-use guard that consumes it are available only after the seal. The owner-side work needs a binding for the pre-seal exclusion and stopped-state proof before it can exercise the required positive controls.

- Ratified r12 §6.1, lines 152–164, requires both exclusive O and the existing scratch use exclusion for fresh provisioning. Ratified I-6 requires stopped writers and attributed charges before adoption. Its D4 realization in §7.2, lines 263–271, also requires the existing scratch use exclusion and last-use census. Section 8, lines 279–294, requires them for the enrollment and teardown checker and preserves the post-seal gates. [r12 amendment](UPMS_Gate_B_R13_Scratch_Scope_Amendment_Draft_r12_2026-12-20.md)
- The owner record makes the A10 positive run through an authorized **pre-seal** fixture `open` on a ready enrolled generation. F-SCR12-02 separately requires the post-seal refusal, shared-lock contention, and an unlocked orphan seen by the census. Owner-tool r4 §§2 and 4 retain the applicable use scopes and the post-seal owner allowlist. B-0d r8 §§2–4 retain the empty work-parent check, the separate process-reference census, and the seal and use scopes. Both amendments were ratified by the 20 December package. [r12 ratification](UPMS_Owner_Ratification_Gate_B_R13_Scratch_Scope_r12_2026-12-20.md) · [owner-tool r4](UPMS_Gate_B_Owner_Tool_Amendment_Draft_r4_2026-12-20.md) · [B-0d r8](UPMS_Gate_B_B0d_D4_Amendment_Draft_r8_2026-12-20.md)
- At `895ed53`, `Tool.locked` takes legacy O before the seal and rejects `setup`, `open` and `teardown` on the sealed route. Legacy lock acquisition implements lifecycle and endpoint scopes. B-0d refuses acquisition before the seal even when its fixed lock inodes are staged. B-0d last use requires its own lifecycle token, exclusive use tokens, an empty work parent and a reference sample. [Owner dispatch](../../ops-draft/upms-luks.sh#L396) · [legacy lock](../../src/upms/gateb_lock.py#L94) · [B-0d acquire](../../src/upms/gateb_b0d_lock.py#L243) · [last-use guard](../../src/upms/gateb_b0d_close.py#L247)

The probe reached the existing ready enrolled fixture with legacy lock mode 0644 and staged B-0d inodes. The actual STUB `open` succeeded. Legacy O was excluded by a live legacy S, and after S released, while O was held, legacy `scope="use"` refused with `unknown lock scope`. B-0d use refused with `b0d_mixed_lock_protocol`. With the same fixture's legacy mode sealed to 000, B-0d lifecycle and use acquisitions both succeeded. The same STUB `open` refused with `held: B-0d owner operation deferred`. Both owner invocations preserved the manifest, serials, readiness marker, private state, storage bytes, journal presence and owner trace observed by the harness.

The legacy O acquisition does establish exclusion against legacy S. Assigning it the additional scratch use and census authority for these fixture paths requires an explicit reading of the ratified clause. The legacy contention branch alone provides no evidence about unlocked references or an empty work parent. The architecture owner and product owner should resolve which existing acquisition is intended for pre-seal provisioning and which positive census is authoritative there. The same decision should identify the proof for pre-seal teardown and preserve the separate sealed refusal. Until that decision binds, implementing only the directory walk would leave the positive controls without their required exclusion.

## Scope and evidence

The baseline is `895ed53d8f7db9d79173b75bf690e76590ef3f2e` on `upms-increment-16c-merged`. The owner bound B1 at `2bc377a` for fixtures. The B1-E review at HEAD recommends a separate fixture binding of `a25a22883150fdb4159d193c280efab66fc86f4b`. This round used those bytes as its instructed baseline. [B1 binding](UPMS_Owner_Binding_Gate_B_Round_B1_2026-12-21.md) · [B1-E review](UPMS_Gate_B_Ratified_Package_Round_B1E_Claude_Review_2026-12-21.md)

The r12 amendment hash is `0358bb4cf0e8f7ee0880969bf8159aa5c19bde0f5cab887c926f7193dd2e9733`. The r12 Sol review hash is `755dca7c75ea3d45da5b98fbb262ad82c05fb6ae91b3da70837c5f5d6bd93fab`. Both were recomputed and match the owner record. The end-state README SHA-256 is `e1522642cc53613cc1c5cee7d73092f59af75039bfba9bb2b35cbdb4a286c452`.

Product code and committed records were left intact. No Git writes, implementation mutants or independent review were performed. The lock probe uses the baseline storage format and provides evidence for the lock preconditions only. It earns no credit for C1–C6 or the r12 A/T acceptance rows. The owner and workload holds remain in effect.

| Baseline module | Tests | Skipped | Exit |
|---|---:|---:|---:|
| `tests.test_gateb_owner` | 72 | 0 | 0 |
| `tests.test_gateb_storage` | 48 | 0 | 0 |
| `tests.test_gateb_host` | 56 | 0 | 0 |
| `tests.test_gateb_integration` | 33 | 0 | 0 |
| `tests.test_gateb_routing` | 40 | 0 | 0 |
| `tests.test_gateb_enablement` | 13 | 0 | 0 |
| `tests.test_gateb_l0_kit` | 11 | 0 | 0 |

All 273 baseline tests passed. Every final suite invocation reported zero real-host probes. No fixture PostgreSQL cluster directories remained in the round scratch.

The evidence envelope covers the ratified and carried clauses, the baseline dispatch and guard code, and fixture execution of the pre-seal and sealed lock configurations. It excludes a real owner invocation, kernel quota or mount behavior, crash durability, r12 storage and readiness effects, the adoption walk and orphan census, WAL charging and T15. The tests used PostgreSQL 16.15 with fixture TCP for database connections and the existing Unix socket checks for UPMS endpoints. All scratch was placed in the round's authorized directory. No agents were launched.

The executable baseline stayed at one source revision. The lock witness had two harness revisions. The first omitted staging the pinned B-0d module and failed before reaching either lock branch. Its initial module selector also collected the imported baseline owner class. The second stages the unchanged pinned module and uses module import to keep discovery on the witness. The criterion was reaching both lock classes on the actual owner STUB with their exact refusal strings and record invariants. The pre-seal and sealed cases are two required control configurations of the same fixture. No implementation, parameter or mutant variant was selected.

The baseline used three environment configurations. The direct long scratch path exceeded the application socket budget in storage, integration, routing and enablement, and L0 kit reported fixture failures. The first private short-path namespace removed the length issue and made its inherited read-only device nodes unusable for subprocess I/O. The final namespace supplies a private device directory and binds the authorized scratch as its temporary root. Each retry used the unchanged tests and selected only a configuration in which the normal fixture entry points could execute. All attempts are recorded in the run findings.
