# UPMS Gate B · B-0b owner tool revision 6

**Date** 18 December 2026  
**Governing protocol** SSDP 7.2.1  
**Base** `65f18c48ec32b30a608d11c83c897def58cd2562`  
**Status** Implementation evidence for Claude's integration and cross-family review  
**Paths** Source files are relative to the repository. Machine paths are relative to R, the machine or fixture root.

## Binding

| File | SHA-256 |
|---|---|
| `ops-draft/upms-luks.sh` | `6e6a8d260061dde50eef3c5e119a5302de5fccd29f818353c63f37105e72744a` |
| `tests/test_gateb_owner.py` | `9cf0da0fd3b9090f0c0230e834d922acad03ab65e49188a61fa7ca33d23815cc` |
| `src/upms/gateb_recovery.py` | `7d66b1d1bc0d64768fc912169863ab6ad000bd87358fd4edd2e888e56e2dff5f` |
| `src/upms/gateb_lock.py` | `94b25b6bce81285be7138477097b8aa8e4a41b8a446c4c1ef6dfce29fcdba8f9` |
| `tests/test_gateb_lock.py` | `d990b124f27b3569ae859914804a5e65a57f0892bffa2041d82b7c5120746c44` |
| `tests/test_gateb_recovery.py` | `7176cf9a1267204e461861b93a4ccfe0ec98f57cb46b7c77a44f37d9cf94b4a9` |
| `src/upms/gateb_protocol.py` | `7b1cad4112846cdb1ab9a2c8835dec96245d00318e35df383efb344f1f2ef2f2` |
| `tests/test_gateb_protocol.py` | `5f05ed5ec3f377badbbb59bf8d7e15aae21b2abf2452ef13e876b5eeaa2ac42d` |
| `workplans/active/UPMS_Gate_B_B0b_R5_and_B2_R3_Claude_Review_2026-12-18.md` | `b7ccbd58db950cd74674d7c684acd9ea26e283d4b1768e8e2da1bf667192da12` |

## Repairs

- F-1 exercises AUTHORIZE and ACTIVATE with actual PostgreSQL 16.15 initialization bytes. The crashed-state case sets `DB_IN_PRODUCTION` and computes a valid CRC32C with `postmaster.pid` absent. A separate valid-CRC case changes only the control version. Other cases truncate to 4096 bytes, use a symlink to the original valid file, or add a second hard link. The owner mismatch invokes the production descriptor-relative control-file reader with the wrong expected UID. The command tests check the specific hold and unchanged owner records.
- F-2 compares each FIRST role's setup inode, pinned identity, service UID, GID and mode 0700. Setup records the ext4 inode generation in an additional owner-private field. FIRST remeasures it when setup recorded a value. An older private record lacking that field retains the setup inode plus the new current UID, GID and mode check. Unsupported generation ioctls are tolerated only in stub setup. The generation test records the kernel's value and substitutes a different ioctl result with the inode and mode held constant. This is a classifier for reuse, with a real descriptor and setup record. The mode test changes all three setup roles in place. A symlinked live path returns a named `held:` reason.
- F-3 routes the formatter ownership change through one call. It sets the stub ownership marker in fixture mode and calls `fchown` in production. The production dispatch is also checked against a mocked syscall on a held fixture descriptor. F-4 checks the instance formatter directory continues to require root:root and that AUTHORIZE and never-enrolled teardown refuse service ownership or a non-root formatter group. The public `pins` accessor substitution is the only B-2 change.
- N-4 remains a difference in reservation scope. The owner reserves the full legacy recovery-image grammar `upgrade-<26 base32>.upmsimg[.partial]` in live. The supervisor recovery inventory reserves the entire `upgrade-` prefix and holds a near-miss in its scanned roots. These checks operate over different root sets. No grammar was revised. N-1 remains a producer-contract wording erratum.

## Mutation evidence

Each row used a separate scratch copy of the candidate and a focused invocation of `nice -n 19 python -m tests`. All eleven variants failed assertions at the targeted boundary.

| Mutant | Isolated change | Killing test and observed difference |
|---|---|---|
| X3 | Accept state 6 | `test_W10a_first_enrollment_and_activation_refuse_unproved_stopped_scope` accepts the CRC-valid crashed control on AUTHORIZE |
| X4 | Waive control version | Same test accepts version 1700 on AUTHORIZE |
| X5 | Follow a control-file symlink | Same test reaches late ambiguity instead of refusing the open |
| X7 | Accept sizes at least 296 | Same test accepts a 4096-byte control file on AUTHORIZE |
| X8 | Waive single-link requirement | Same test accepts a linked control file on AUTHORIZE |
| X14 | Waive owner UID | `test_W10a_control_file_requires_service_uid` returns control bytes for the wrong UID |
| F2-mode | Waive role mode | `test_W10a_role_mode_and_symlink_refuse_with_setup_identity` authorizes the same inode at mode 0755 |
| F2-generation | Waive generation comparison | `test_W10a_role_generation_refuses_reused_inode` authorizes a changed generation |
| X13 | Delete the formatter ownership operation | `test_W44a_setup_makes_formatter_directory_readable_by_service` still sees formatter ownership in scratch |
| X13-real | Remove only the production `fchown` inside the helper | `test_W44a_setup_makes_formatter_directory_readable_by_service` sees no syscall at its mocked syscall boundary |
| X10 | Allow service-owned instance formatter directory | `test_W44a_instance_formatter_directory_stays_root_owned` authorizes service ownership |

## Test results

The focused Part 0 run passed all 35 tests in 33.738 s. The required
`nice -n 19 python -m tests tests.test_gateb_owner tests.test_gateb_lock tests.test_gateb_recovery`
passed all 99 tests in 1255.368 s with PostgreSQL 16.15 and Python 3.12. After adding the production syscall assertion and repairing the B-4 runtime-lock regression, the W44a test plus the complete lock and recovery selections passed 29 tests in 5.500 s. The
model and its tests were read at the affected boundaries. The protocol suite
was outside this selection.

## Null envelope and variants

The evidence covers owner FIRST on a fixture cluster, fixture formatter ownership, boot and owner record paths exercised by the required suites, and the B-2 descriptor accessor. Mount and device commands execute fixture shims. The service-side effect of real root ownership, actual formatting, power loss and the enrolled composed W44a positive remain outside this run. No agent was launched. No possible SERIOUS CHALLENGE arose from these repairs. The variant set comprises eleven mutation controls of r6 and the unmodified r6 candidate. The tests selected for each mutant isolate the check it weakens. Mutants were verification controls, with no parameter selection or held-out data.
