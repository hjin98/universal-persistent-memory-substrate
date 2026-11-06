"""Gate 0 probe P-12: cost of application-level encryption at rest (D-143).

Measures, on this host and on synthetic data only:
  1. keyed term hashing for the lexical index: HMAC-SHA-256 truncated to 16 bytes
     per token, in tokens/s, against the analysis throughput P-7 measured;
  2. AES-256-GCM decryption throughput (the `cryptography` library) for embedding
     segments of a few sizes;
  3. exact flat similarity scan throughput over 384-dimension vectors (float32
     and int8), and the end-to-end time to decrypt and scan N vectors, so that
     the corpus size an encrypted A tier can serve within a latency target is
     known, both when segments are decrypted per query and when they are kept
     decrypted in memory.

Usage: python -I p12_app_encryption.py [THREADS]
"""
import hashlib, hmac, json, os, statistics, sys, time

import numpy as np
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

THREADS = int(sys.argv[1]) if len(sys.argv) > 1 else 4
os.environ.setdefault("OMP_NUM_THREADS", str(THREADS))
rng = np.random.default_rng(7)
rep = {"threads": THREADS}


def best(fn, reps=5):
    ts = []
    for _ in range(reps):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return min(ts), statistics.median(ts)


# 1. keyed term hashing
key = os.urandom(32)
words = [("w%06d" % i).encode() for i in range(200_000)]
def keyed():
    for w in words:
        hmac.new(key, w, hashlib.sha256).digest()[:16]
b, m = best(keyed, 3)
rep["hmac_tokens_per_s"] = int(len(words) / m)

# 2. AES-GCM decrypt throughput
aes = AESGCM(AESGCM.generate_key(bit_length=256))
dec = {}
for mb in (1, 16, 128):
    data = os.urandom(mb * 2**20); nonce = os.urandom(12)
    ct = aes.encrypt(nonce, data, b"segment")
    b, m = best(lambda: aes.decrypt(nonce, ct, b"segment"))
    dec["%d_MiB" % mb] = round(mb / 1024 / m, 2)
rep["aes_gcm_decrypt_GiB_per_s_single_thread"] = dec

# 3. flat scan, and decrypt + scan
DIM = 384
scan = {}
for n in (100_000, 1_000_000):
    for dtype in ("float32", "int8"):
        if dtype == "float32":
            x = rng.standard_normal((n, DIM), dtype=np.float32); q = rng.standard_normal(DIM, dtype=np.float32)
        else:
            x = rng.integers(-127, 127, (n, DIM), dtype=np.int8); q = rng.integers(-127, 127, DIM, dtype=np.int8)
        def s():
            sc = x @ q if dtype == "float32" else x.astype(np.int32) @ q.astype(np.int32)
            np.argpartition(sc, -50)[-50:]
        b, m = best(s, 3)
        raw = x.tobytes(); nonce = os.urandom(12); ct = aes.encrypt(nonce, raw, b"a")
        def ds():
            buf = aes.decrypt(nonce, ct, b"a")
            y = np.frombuffer(buf, dtype=np.float32 if dtype == "float32" else np.int8).reshape(n, DIM)
            sc = y @ q if dtype == "float32" else y.astype(np.int32) @ q.astype(np.int32)
            np.argpartition(sc, -50)[-50:]
        b2, m2 = best(ds, 3)
        scan["%d_%s" % (n, dtype)] = {"bytes": len(raw), "scan_ms": round(m * 1000, 1), "decrypt_and_scan_ms": round(m2 * 1000, 1)}
rep["flat_scan_k50"] = scan
print(json.dumps(rep, indent=1))
