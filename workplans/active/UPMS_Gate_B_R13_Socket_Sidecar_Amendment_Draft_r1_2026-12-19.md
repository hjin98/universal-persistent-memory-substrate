# UPMS Gate B R13 socket sidecar amendment draft r1

19 December 2026 · SSDP 7.2.1 · Codex · Proposed for owner ratification with B-3.

| Input | SHA-256 |
|---|---|
| `UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` (723b099) | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |

## T-5

Replace the Scratch verification row with the following.

| Root | Non-copy entries |
|---|---|
| Scratch verification | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `source-socket`, `verify-socket` |

Append the following paragraph after the paragraph on `lost+found`.

The two socket directories are non-copy sidecars at the verification
root. Each has the service UID and mode 0700. Its only allowed children
are the service-owned regular `pg_hba.conf` with mode 0600, a pathname
socket `.s.PGSQL.<port>` with mode 0700, and its regular `.lock` sibling
with mode 0600. The port is a single canonical decimal value from 1 to
65535 within each directory. The children stay on the directory's device
and have one link. Check type, mode, owner, identity and stable enumeration
under the inventory exclusion. A recognized socket directory at another
inventory root holds. The directories confer no copy or attempt identity.
A partial directory still has to pass the same checks. Its presence
grants no reuse or cleanup. Create a fresh directory under the admitted
attempt and keep it through client and postmaster drain. Only the
separately authorized scratch removal under §B3.2.4 can retire it.

These are the only two socket sidecar names. Unknown entries hold. An
inventory taken before socket creation can observe either name absent.
The amendment grants no creation, reuse or cleanup authority.
