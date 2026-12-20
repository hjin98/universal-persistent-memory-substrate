# UPMS Gate B R13 socket sidecar amendment draft r2

## Change map

| Finding | r2 change |
|---|---|
| F-R5-12 and r3 edit 1 | Use the observing supervisor's effective UID, which is the service account. |
| F-R5-12 and r3 edit 2 | Specify exclusive creation by the B-3 helper under the launch exclusion. Existing directories hold. |
| F-R5-12 creation authority | Refer to B-3 rule 4 for creation. T-5 describes inventory and last use. |
| SC-R4-1 | Add the anchor socket, data and selection directory as a held option (a) proposal. |

20 December 2026 · SSDP 7.2.1 · Codex · Proposal for ratification with B-3 r5.
The anchor and selection entries remain held pending the owner's SC-R4-1 decision.

| Input | SHA-256 |
|---|---|
| `UPMS_Gate_B_B0c_R13_Interfaces_r7_2026-12-18.md` | `ad6bdf57dbbea3072182400b730c82d97a3debdf7422293a7f70cd60189a08b5` |
| `UPMS_Owner_Decision_Gate_B_B32_Socket_Path_Exception_2026-12-19.md` | `caa78e30e7b500fa9e74efa9e44c7c958e49bc3ae4cdbb0f64ac063d350a610d` |

## T-5

Replace the Scratch verification row with the following.

| Root | Non-copy entries |
|---|---|
| Scratch verification | `.upms-nonce`, `.upms-nonce.tmp`, empty `lost+found`, `source-socket`, `verify-socket` |
| Scratch verification, held option (a) only | `anchor-socket`, `anchor-data`, `archive-selection` |

Append these paragraphs after the paragraph on `lost+found`.

The socket directories are sidecars at the verification root. Each has
the observing supervisor's effective UID, which is the service account,
and mode 0700. Its only allowed children are the regular `pg_hba.conf`
with mode 0600, the pathname socket `.s.PGSQL.<port>` with mode 0700,
and the regular `.s.PGSQL.<port>.lock` with mode 0600. The port is a
single canonical decimal value from 1 to 65535 in each directory.
The children have the same device and owner as the directory and have
one link. Check type, mode, owner, identity and stable enumeration.
Observe sockets without opening them. Allow absent sidecars and check
any partial directory against the same rule. Unknown children hold.

Under held option (a), `anchor-data` holds the independent PostgreSQL
cluster and `archive-selection` holds the archive extraction. They are
service-owned mode 0700 directories on the verification device. Count
their contents and any residue in scratch demand and the protected
last-use boundary. These sinks carry no copy or attempt identity. Any
of the named directories at another inventory root holds.

B-3 rule 4 names the helper as the creator. The helper uses an exclusive
`mkdir` at the verification root under the launch exclusion. It uses
exclusive creation for `pg_hba.conf`. An existing directory holds until
the separately authorized scratch removal. Keep all sidecars through
client and postmaster drain. Only the protected §B3.2.4 removal can retire
them. T-5 describes their inventory and grants no creation, reuse or
cleanup authority.
[B-3 r5](UPMS_Gate_B_B3_Glue_Amendment_Draft_r5_2026-12-20.md)
