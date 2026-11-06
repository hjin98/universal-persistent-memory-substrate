# UPMS Gate 0 Probe P-12, Change History (Revision 1 → 2)

6 November 2026 · written by Claude (AI, Opus 5.5) · change history, not authority

Revision 2 repairs F-G0-81 of `UPMS_Gate0_Specification_1_12_Independent_Review.md`. Each replaced passage is quoted verbatim; applied in order to revision 1, the edits give revision 2 byte for byte.

| Input | SHA-256 |
| --- | --- |
| `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06.md` | `4eda2e0670819dd96ff8aa2815d75af135efe0b92d8a202aec521d87a40f9a6c` |
| `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06_Revision_2.md` | `d31fa83fc9c8f5be45816b1a48c5b0e8550402ecc38491290de796f1bb020c81` |

## Dispositions

| Finding | Disposition | Where |
| --- | --- | --- |
| F-G0-81 | Configurations, repetitions and the float32 selection disclosed; the crossover marked an estimate; the thread count marked unverified | header, table, limits |

## Edits

### P12.2.1 title

Was:

````text
# UPMS Gate 0 Probe P-12: Cost of Application-Level Encryption at Rest, 6 November 2026
````

Now:

````text
# UPMS Gate 0 Probe P-12: Cost of Application-Level Encryption at Rest, Revision 2, 6 November 2026
````

### P12.2.2 header

Was:

````text
D-143 makes application-level encryption the default
````

Now:

````text
Revision 2 corrects the record's reporting after the Codex review of package 1.12 (`UPMS_Gate0_Specification_1_12_Independent_Review.md`, F-G0-81); change map `UPMS_Gate0_Probe_P12_App_Encryption_2026-11-06_Revision_2_Change_History.md`.

D-143 makes application-level encryption the default
````

### P12.2.3 thread count not verified

Was:

````text
one run, 4 threads, in the P-7 environment
````

Now:

````text
one invocation with 4 threads requested (the script sets `OMP_NUM_THREADS` after importing NumPy and does not check the thread pool NumPy used, so the thread count is not verified), in the P-7 environment
````

### P12.2.4 crossover as estimate

Was:

````text
| Decrypting at every query exceeds the 500 ms p95 retrieval target above about 400,000 vectors |
````

Now:

````text
| Decrypting at every query takes well over the 500 ms p95 retrieval target at 1,000,000 vectors; between the two measured sizes the crossing point is not measured (a linear interpolation would put it near 400,000, an estimate only), and no p95 was measured |
````

### P12.2.5 variants disclosed

Was:

````text
**Variants:** none; a single run.
````

Now:

````text
**Variants:** one script invocation with four scan configurations (100,000 and 1,000,000 vectors, each float32 and int8) and three decryption buffer sizes; each timing is the median of three (scans) or five (decryption) repetitions. The float32 representation was chosen for D4 after seeing these results, because NumPy's int8 path scanned more slowly here; that choice is a selection among measured variants.
````
