# UPMS 16c stopped-source image feasibility

14 December 2026 · Codex (OpenAI, AI) · D4 executable feasibility under SSDP 7.2.1. The product owner authorized the bounded stopped-source experiment. It addresses the 0.13 starting-cut challenge. Contract ratification, recovery-source approval and increment acceptance remain product-owner decisions.

## Result

A disposable instance running the exact schema-44 predecessor `314044e5a5db183f9573f5e07badc3628a2ce63a` produced an ordinary local archive and its three copy-inventory transitions. The fixture then committed a logged permission revision and an ordinary direct capture. It stopped cleanly at canonical position 15, with 12 complete, authenticated recovery-log frames. The probe copied PostgreSQL's stopped data directory, the durable payload store, the fixture key material and local log into a private image, and compared a separate clone against a trusted fixture reference before opening PostgreSQL. The clone used its own Unix socket, peer authentication, no TCP listener and a read-only database configuration.

Both variants reproduced the same observed state before migration or restore finalization:

| Check | Observation |
|---|---|
| PostgreSQL identity and canonical cut | Same system identifier, schema 44, canonical position 15 and commit timestamp |
| Durable rows | Exact sorted row digests for 56 base tables across `canonical`, `upms_meta` and `upms_migration`, including original sealed results and wrapped key inventory |
| Ordinary result and payload reads | Ten matching complete results, including the three original archive operation results, and four matching decrypted event payloads |
| Recovery log | Twelve frames authenticated with the original log key and the same final frame hash |
| Isolation controls | Current build's ordinary registry gate refused schema 44. The experiment had no service process or restore-authorizing command. |
| Refusal controls | The harness refused a running source. Before starting a stage it refused changed PostgreSQL bytes, a missing payload, a missing key store and a shorter but authentic log from the same fixture's earlier cut. |
| Physical check | `pg_checksums --check` passed before launch; the reference image stayed byte-identical after use of its separate stage copy. |

The first run used the complete synthetic fixture key store. A second run exported the fixture's referenced scope wrapping keys and the recovery-log key into a fresh key store, omitting the server authentication key and archive signing key. The two omitted keys were verifiably absent and the normal server-key lookup refused. The read-only state, result, payload and log observations still matched in that run. The SQL rows carrying the original credential HMACs remained present, and credential files were outside the image. The second run did not test choosing or issuing replacement credentials.

## Interpretation and limits

**Feasibility passes for this local fixture.** The stopped image directly represents the values that ordinary archive replay lost in 0.13. It establishes a plausible source for further design. No archive-inventory equivalence follows. The image is a file copy of a cleanly stopped, one-cluster, checksum-enabled PostgreSQL 16 fixture without external tablespace links. All components were copied on the same host after the fixture's application writers closed. The digest reference was held separately inside the trusted fixture. This arrangement is not a signature, durable publication protocol or independent proof that an operator supplied the latest original log. PostgreSQL can write housekeeping state to the isolated clone at start and stop. No canonical migration, application write, second replay, restore record or exchange was exercised.

The later capture demonstrates representation outside the recovery log, but the fixture does not exercise actual corruption, in-flight writes, multiple stores failing to quiesce, tablespace layouts, excluded PostgreSQL configurations, encryption at rest, a qualifying KMS, deployed predecessor packages, or durable retirement of the synthetic image. The probe compares accessible UPMS rows, wrapped key inventory and selected reads. It does not qualify access paths, erasure across external copies, or production recovery.

## Ownership of a recovery design

D-208 binds core 6.34 and D4 0.77. The current archive/replica protection model and its deletion/copy accounting are in core §§12.4 and 12.7, with the exact compatibility and restore obligations in core §9.6. D4 §§14.3–14.5 and 14.7 govern the existing recovery media, restore and credential boundaries. A locally retained, key-bearing pre-upgrade image would be a separate recoverable copy. It needs an owning architecture decision before adoption, followed by D4 mechanics and evidence. The probe supplies no approval to substitute this image for the owner-approved ordinary archive, failed-source forensic guard, or other existing recovery duties.

A prospective design must keep all writers frozen at one held cut, bind the source PostgreSQL system and directory identities and the exact original log position, and authenticate the complete image under the attempt before any write. It must qualify encryption and custody, allocation and retention, deletion accounting and durable retirement for the new copy. It needs explicit rules for server-key disposition and owner authentication, source and corrected build identities, isolated corrected migration and failure, restore record and log handling, and restart-safe exchange with the retained original. Retention of a server key is not needed to read the tested protected data. Its treatment must be decided before any production capture. The 0.13 refusal remains the tested gate for pending upgrades.

## Evidence bindings

| Input | SHA-256 or exact source |
|---|---|
| Exact predecessor source | `314044e5a5db183f9573f5e07badc3628a2ce63a` |
| Staged reader | `c3bdbcebb536512e3283fa3c0867384c503fb61d` |
| Contract 0.13 | `720ce1cdcf9cda7a09e89a4ebf90743eecc914d5a690ea2759cfdc7d243ffac1` |
| Core 6.34 | `bb4b44c88f6f06c7c5ac680630bc4331a8e328853eff8c9ab8afd30d82160bc6` |
| D4 0.77 | `508e0426bb50e96c41a3c6e8e841098a7d1c91a982c635cc5d46609277142ae7` |
| `probe.sh` | `55c5b566087e00ea52892fff24d701ceb14ec77da61ad77ef7ccd5e8c4163c3f` |
| `probe-full-original.py` | `4567219193f8434bd28c12fdba3d9cc2c588bfdc02d3ce553a23f4408ceec1c5` |
| `probe.log`, full fixture key store | `94987fbfe775abf184a93090a694536401d0ccbc5809c6de84b0609b85cddaa6` |
| `probe.py`, parameterized key capture | `1dc37e5f20005b1d8d2b57778f3a446deefe7b8d724c70d74239bb1f6f111e25` |
| `probe-data-keys.log`, scope and log keys only | `4f5b5dd8c0b72d0a67275c609567bf997ce2916f0db33cf525fded5199491f3a` |

The scripts and logs are under `.dev/wip/i16c/stopped-image/`. From `.dev/wt16m`, `UPMS_PROBE_KEYS=data_only bash ../wip/i16c/stopped-image/probe.sh` reproduces the reduced-key experiment. The runner removes the private temporary image, stage and synthetic references on exit. Its printed logs omit record content and keys.
