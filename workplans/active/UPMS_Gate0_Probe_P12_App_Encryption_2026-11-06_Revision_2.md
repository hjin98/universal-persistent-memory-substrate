# UPMS Gate 0 Probe P-12: Cost of Application-Level Encryption at Rest, Revision 2, 6 November 2026

6 November 2026 · run and written by Claude (AI, Opus 5.5) under D-143 · **evidence record, not authority**

Revision 2 corrects the record's reporting after the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, F-G0-81); change map `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06_Revision_2_Change_History.md`.

D-143 makes application-level encryption the default (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`). P-12 measures what its two costly parts cost on this host, on synthetic data only: keyed hashing of every index token, and encrypted embedding segments. Script `probes/gate0/p12_app_encryption.py`, output `probes/gate0/results/p12.json`; one invocation with 4 threads requested (the script sets `OMP_NUM_THREADS` after importing NumPy and does not check the thread pool NumPy used, so the thread count is not verified), in the P-7 environment (Python 3.12.16, `cryptography` 50.0.2, NumPy 2.5.4).

| Measurement | Result | Reading |
| --- | --- | --- |
| HMAC-SHA-256, truncated to 16 bytes, per token | 728,620 tokens/s on one thread | P-7's analysis ran at about 11,800 spans/s; at about 30 tokens per span that is about 350,000 tokens/s, so keying every token adds roughly half again to analysis time, and indexing stays far above the capture rate |
| AES-256-GCM decryption, one thread | 4.4 GiB/s (1 MiB), 4.0 GiB/s (16 MiB), 1.3 GiB/s (128 MiB) | Fast for small segments; large buffers slow down with memory traffic |
| Exact flat scan, 384-dimension float32, top 50 | 5.9 ms for 100,000 vectors, 41 ms for 1,000,000 | Fast while decrypted vectors are in memory |
| Decrypt and scan per query, float32 | 128 ms for 100,000 vectors, 1,175 ms for 1,000,000 | Decrypting at every query takes well over the 500 ms p95 retrieval target at 1,000,000 vectors; between the two measured sizes the crossing point is not measured (a linear interpolation would put it near 400,000, an estimate only), and no p95 was measured |
| int8 vectors | Scan 35 ms and 345 ms; decrypt and scan 63 ms and 627 ms | Smaller to decrypt, but NumPy's int8 path was slower to scan here; not used |

**What it shows.** Keyed index terms cost little. Encrypted embedding segments must be **decrypted into a memory cache** that is reused across queries, not decrypted per query; about 1.5 KiB of memory per vector (1.5 GiB per million). A segment outside the cache costs about 1.2 s per million vectors the first time it is needed.

**Limits.** One run on one host; synthetic vectors and tokens; no real index, no concurrency, no page-cache or swap pressure measured. It does not establish retrieval quality or end-to-end latency. **Variants:** one script invocation with four scan configurations (100,000 and 1,000,000 vectors, each float32 and int8) and three decryption buffer sizes; each timing is the median of three (scans) or five (decryption) repetitions. The float32 representation was chosen for D4 after seeing these results, because NumPy's int8 path scanned more slowly here; that choice is a selection among measured variants.
