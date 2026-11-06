# UPMS Gate 0 Probe P-12: Cost of Application-Level Encryption at Rest, 6 November 2026

6 November 2026 · run and written by Claude (AI, Opus 5.5) under D-143 · **evidence record, not authority**

D-143 makes application-level encryption the default (`UPMS_Owner_Decisions_Encryption_Scope_2026-11-06.md`). P-12 measures what its two costly parts cost on this host, on synthetic data only: keyed hashing of every index token, and encrypted embedding segments. Script `probes/gate0/p12_app_encryption.py`, output `probes/gate0/results/p12.json`; one run, 4 threads, in the P-7 environment (Python 3.12.16, `cryptography` 50.0.2, NumPy 2.5.4).

| Measurement | Result | Reading |
| --- | --- | --- |
| HMAC-SHA-256, truncated to 16 bytes, per token | 728,620 tokens/s on one thread | P-7's analysis ran at about 11,800 spans/s; at about 30 tokens per span that is about 350,000 tokens/s, so keying every token adds roughly half again to analysis time, and indexing stays far above the capture rate |
| AES-256-GCM decryption, one thread | 4.4 GiB/s (1 MiB), 4.0 GiB/s (16 MiB), 1.3 GiB/s (128 MiB) | Fast for small segments; large buffers slow down with memory traffic |
| Exact flat scan, 384-dimension float32, top 50 | 5.9 ms for 100,000 vectors, 41 ms for 1,000,000 | Fast while decrypted vectors are in memory |
| Decrypt and scan per query, float32 | 128 ms for 100,000 vectors, 1,175 ms for 1,000,000 | Decrypting at every query exceeds the 500 ms p95 retrieval target above about 400,000 vectors |
| int8 vectors | Scan 35 ms and 345 ms; decrypt and scan 63 ms and 627 ms | Smaller to decrypt, but NumPy's int8 path was slower to scan here; not used |

**What it shows.** Keyed index terms cost little. Encrypted embedding segments must be **decrypted into a memory cache** that is reused across queries, not decrypted per query; about 1.5 KiB of memory per vector (1.5 GiB per million). A segment outside the cache costs about 1.2 s per million vectors the first time it is needed.

**Limits.** One run on one host; synthetic vectors and tokens; no real index, no concurrency, no page-cache or swap pressure measured. It does not establish retrieval quality or end-to-end latency. **Variants:** none; a single run.
