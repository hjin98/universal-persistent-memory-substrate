# UPMS increment 16c peer and private migration evidence

16 December 2026 · Codex (OpenAI, AI) · SSDP 7.2.1. This evidence extends the [private capture record](UPMS_Increment_16c_Encrypted_Capture_Evidence_2026-12-16.md) under [ratified D3 0.3](UPMS_Owner_Ratification_Increment_16c_Recovery_Image_D3_0_3_2026-12-15.md) and [D4 proposal 0.15](UPMS_Slice_1a_Core_Migration_Serving_Contract_Proposal_0_15.md). The measured reader and migration candidate remains `1da942f30a4c242e631e864f9ddd395e8bdb99b3`. The predecessor is `314044e5a5db183f9573f5e07badc3628a2ce63a`. Both ran from separate Git archives with their own Python processes against disposable PostgreSQL 16.15 instances.

## Restricted peer sessions

The ordinary restore peer configuration supplied the actual PostgreSQL `pg_hba.conf` and identity map on the exact predecessor and independent image load. Each service session checked `session_user`, `current_user`, PostgreSQL's authenticated `system_user`, and Unix socket transport. The single fixture operating-system account mapped to the worker, core and backup database identities, as in the one-host profile.

The worker saw 11 records through its permitted columns. PostgreSQL denied its protected record kind, result-table and schema-44 registry reads, and its attempt to switch to the core role. The core opened eight stored results through the regular result reader and decrypted three authenticated payloads with its own fixture stores. PostgreSQL denied its switch to the owner role. The backup role had replication permission with no superuser access, and PostgreSQL denied its result-table read. Digests over the permitted observations matched across the original and restored instances. The source archive, cut 12, head 10 and the prepared custody pair remained bound across the staged round trip.

Removing the worker's identity-map entry made PostgreSQL reject the worker login while the bootstrap login still succeeded. Restoring the actual map restored worker access. The first probe's attempted worker read of the revoked `kind` column was correctly refused, so the final witness tests that column as a negative. A second witness run left reference sessions open across the disposable restart, and the exit failed with `AdminShutdown`. The completed witness closes those sessions before restarting and exits successfully.

## Exact migration on the reconstructed copy

The signed image bound the single DDL descriptor `worker_registry` at schema version 45, SHA-256 `4dcf7355c6662168a0b040ca9db62a8ba90e87bec8df1069ed0c53e7694d65b2`. A schema-44 worker on the reconstructed copy received `registry_unreadable` when opening the candidate's normal serving guard. The disposable stage then ran the actual maintenance server with its bootstrap-only peer rule. PostgreSQL denied the worker's attempt to connect to that server.

The actual migrator executed both worker grants inside its DDL transaction. The migrating session saw both grants and a second session could see neither. That second session terminated the migrating backend before the registry insert. A fresh check observed the complete schema-44 registry and neither grant. The retry applied only version 45 and left the canonical position unchanged. After a clean stop and restart with the ordinary peer map, the worker passed the current serving guard and read version 45. The worker, core and backup observations matched the earlier stage apart from the intended registry access. The live source fixture stayed stopped under its original prepared fence.

This composition witness exercised a disposable restore, an interrupted transactional migration and a retry. It grants no publication authority and establishes no corrected-build selection, forensic guard, real-host custody or exchange behavior.

## Executable identities and evidence applicability

The measured predecessor had 37 migration descriptors through schema version 44. Every descriptor and digest matched the candidate prefix. The only pending descriptor was migration 45. The test archive SHA-256 values were `5dfb95bf6cf030674a6298477a54030dd3fc794dd0e14afdab1c52c34048fe67` for the predecessor and `40024cbdea994f53ea96aa1716c6c98cd6133e359193d8ccf3c98a66593ec98d` for the candidate. The build measurement records the two registry serializations, the pinned Python and PostgreSQL executables, the crypto/archive/database packages, and the supplemental `pg_controldata` executable. The listed capture subset matched the repository dependency lock. The complete Slice 1a dependency gate still refused because `age`, `bao` and `rclone` were unavailable. The local capture uses the matching Python age implementation and no remote storage. These measurements describe the tested artifacts and do not establish production build qualification.

The fixture used independently initialized local disposable instances and memory scratch. Real-host protection, quota reservation and persistent custody through host restart remain unverified. The exact-candidate Claude Opus 5.5 retry reported the same 03:20 America/Chicago quota reset. Capture and migration executables were unchanged by this evidence work. The public upgrade command still refuses before the first migration write.

## Retained evidence

Logs and witness sources are in `.dev/wip/i16c/r17/`. The retry response is retained in `.dev/runs/claude-16cm30/attempt-0047.json`. The unchanged exact-review packet SHA-256 is `ece631cf8481734bd43ee9f3f8c90e3fabae7ab34390cee0d84628913e576aac`.

| File | SHA-256 |
| --- | --- |
| `peer-witness-final.log` | `30ad2eacc6cc06b44a1bff250e7baf0e7fa4d1b91e726f0dda59adf9a685c9c1` |
| `peer-registry-witness-final.log` | `a408cddfeba1156795aad1a8b2c8e11b85c45363b8929366a9d2987776612e69` |
| `measure-builds-final.log` | `c14d33033162c3718b83326fcd67e74f2e6f2db6e4bf9a3192c92a8e4eec4f34` |
| `peer_witness.sh` | `7dab413153116e4261731ee587a764fc8c754b0c34d389249ecd3bef64684e54` |
| `peer_witness.py` | `c7c794b133d17e37acf80c6831545cfcb6cab9db1d91e7a697e1b8fb332847ee` |
| `peer_registry_witness.sh` | `df7cc019c682d161b2f3a8ada3fba241f661465379f273b223350ae9513bb992` |
| `peer_registry_witness.py` | `67d7b5a0af4280b57ef7d6733651dc2b22fc35389a16df56b6bd5da861c4a190` |
| `measure-builds.sh` | `64371afe7de3e800ade2a7aaaf153baf576694eab058c1a2fe42fe4c4f28c10b` |
