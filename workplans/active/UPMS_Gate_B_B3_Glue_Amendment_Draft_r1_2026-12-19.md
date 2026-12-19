# UPMS Gate B B-3 glue amendment draft r1

19 December 2026 · SSDP 7.2.1 · Codex · Pending cross-family review and owner ratification

Candidate 2 §3 and §4 govern this draft. It covers the isolated producer boundary for
F-launch. The [ratification](UPMS_Owner_Ratification_Gate_B_B0d_and_Successor_C2_2026-12-19.md)
carries N-1 and N-4 from the [delta check](UPMS_Gate_B_B0d_R2_and_Successor_C2_Claude_Delta_Check_2026-12-19.md).
The named fixture paths are closed. Actual E24 entry binding and producer qualification
are open findings. See the [implementation report](UPMS_Gate_B_Staging_and_B3_Glue_Implementation_Report_r1_2026-12-19.md).

## Proposed D4 binding

1. Use the frozen supervisor, cutover verifier, parent population reader and pin checks.
   The draft entry requires the fixture namespace and live shared S lifecycle token.
   Require exact caller and key-free admission before creating the new group. Resolve the
   single `<boot>:<attempt>` child below the pinned `upms-alloc` parent. Refuse reused names.
   Compare the exact new group against the frozen launch pin under the launch exclusion.
   The native backend checks cgroup v2 and submits fork-style `clone3(CLONE_INTO_CGROUP)`
   with `SIGCHLD`. Treat failure as held. There is no child-side cgroup move.
2. The proposed N-1 rule sets the frozen hold inside its already locked create callback,
   immediately before invoking the backend. Every exception or unproved result after that
   point retains the hold. This includes an uncertain pre-birth failure. A verified
   post-launch check and lock cleanup clear it. Otherwise, recover through positive
   drain and lifecycle release. The same latch guards protected S effects.
3. The ratified isolated native routine refuses non-absolute executable paths. This draft
   uses a separate native entry for N-4. Verify the selected ELF's digest, inode, size and
   mode. Copy those same bytes into a sealed memfd. The child executes that descriptor with
   `execveat(AT_EMPTY_PATH)`. Map the three allowed pipes to stdio. Close the receipt and
   every extra descriptor except the executable, which is close-on-exec. Reset the
   user-settable signal state. The draft test maps a static ELF. The actual E24 program,
   loader and dependencies still need exact binding.
4. After `fchdir`, the native child makes the first directory lookup of each exact
   role-keyed relative operand and compares device and inode with the supplied role pin.
   It gives one private pipe receipt after every check and stdio setup. Require the
   receipt and independent readback of that child's cgroup, cwd and executable identity
   before clearing the hold. The readback uses a bounded window. The caller's path
   continuity guarantee still applies to later accesses. The native witness measures
   bootstrap lookups. PostgreSQL and its sinks still need their own first-access evidence.
5. Use the frozen `upms-posix-b0d` file locks in a single fixture namespace. S uses the
   frozen endpoint cutover/lease, stable instance, shared lifecycle and host-wide launch
   barrier. H uses shared lifecycle. O takes exclusive lifecycle and the requested
   exclusive role locks. Persistent roles share `use-instance`. Each scratch role has
   its own host-wide use lock. The existing protected S wrapper holds its exclusive barrier
   and use locks through effect, sync and readback. Keep the sealed legacy lock and
   actor and descriptor rules in force. These draft callers are isolated from the installed
   v7 callers.
6. The draft last-use producer enumerates fixture process and task IDs, checks start
   identity and UID fields, and checks the relevant tasks' mount namespace, cwd, root,
   executable, descriptors and memory maps. It checks identity and task and descriptor
   membership again and compares two complete samples. Incomplete reads, escaping paths,
   changed results and unknown namespaces hold. It reports references by measured device.
   The frozen guard applies enumerated actor cleanup-FD exceptions under its lifecycle,
   barrier and use locks. An installed producer needs independently verified proc scope
   and mount and device association for the exact generation. Kernel observation and
   its race bounds still require evidence.

## Exact artifacts

Paths are relative to W unless marked as generated. The [staging manifest](UPMS_Gate_B_Staging_Manifest_r1_2026-12-19.md)
binds the carried B-0d r2 source and library, model, lock helper, tool and interpreters.
The review target adds the following files.

| Role | File | SHA-256 |
|---|---|---|
| Draft native creation, sibling receipt and descriptor exec | `src/upms/gateb_b3_birth.c` | `428c323ef2d4427f9807825b583843806c4c3942d39ce27d4b352fd7d66fa22b` |
| Draft callers, group creation, launch hold and process observer | `src/upms/gateb_b3_glue.py` | `a62c0560c494f91f0c712807d2e5a0828da03e4bd8b7d584bcdc195b563343ab` |
| Draft fixture tests, static workload and native witness source | `tests/test_gateb_b3_glue.py` | `56b59b89e1633ff76cb42b7dfb4739f80098eb58cae771341fc41cceb8552a1c` |
| Staging program | `tests/gateb_staging.py` | `85ea90dbd2c5ccfeda69bb230e8c35268a1bf6785ddba174f1767c64a560fbe4` |
| Generated standalone draft library, mode 0555 | `gateb_b3_birth.so` | `6b68c736fa29fb73cb901d486bc0a8537e4523d04a177268c53f28258e3f6b31` |
| Generated static test workload, mode 0555 | `workload` | `02ee4645d0dcd84a82b4f782bcac4babab88b0ca98dc659ac1774c7ef550f2f2` |
| Generated native witness library, mode 0555 | `harness.so` | `9ccfecb6ce8a0ae831ceafcbea0ed004005269621925a6fdad8ace8b914ca72c` |

The generated draft library used the same GCC flags as staging. The test builds the
workload with `-static` and the witness library with `-fPIC -shared`. The witness
calls the native child setup from a test fork. It tests real descriptor exec and a
replaced sibling. The normal draft backend refuses an ordinary directory at its cgroup
filesystem check. This test exercised neither a kernel cgroup nor the real B-3 path.

## Conditions before re-staging

Obtain an authorized ordinary-entry binding for the exact installed E24 paths and
O/H/S lock callers. Bind effective executable, loader, argv, environment, key-free
domain, sink and full-demand authorization. Bind the actual proc and cgroup visibility
and prove the protected generation matches the sample. Confirm the measured native
receipt and the real workload's first access. Provide real positive and refusal
witnesses in the authorized B-3 fixture after re-staging. Keep B-4 retirement and
B-5b capture behind their separate entry conditions. A selector and a fixture callback
supply no owner approval.

Cross-family review and owner ratification precede B-3 re-staging. Reopen this amendment
on any change to the bound file or executable bytes, creation flags, group identity,
child access or receipt, hold or drain semantics, descriptor or key lifetime, lock inode
namespace or actor wiring, process scope, generation binding, or completeness rule.
Repeat affected installed checks on the re-staged set. A change to any ratified B-0d
mechanism file reopens B-0d. A change to a frozen model guard needs the governing model
amendment and a new independently reviewed, owner-ratified round.
