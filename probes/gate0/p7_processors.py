"""Gate 0 probe P-7: local processors (profile 0.7 §6).

Runs the language identifier (lingua), the Chinese segmenter (jieba, its bundled
dictionary), the English stemmer (PyStemmer, Snowball English) and the embedding
model (multilingual-e5-small, ONNX Runtime on CPU) on fixed synthetic texts.

Establishes, for this host and these pinned versions:
  - determinism: identical outputs for identical inputs, within a process and
    across processes (compare the printed digests of two runs);
  - query-path latency per span (p50, p95, max over repeated warm runs);
  - indexing-path throughput (spans per second, embedding batched).

Usage: python -I p7_processors.py MODEL_DIR [THREADS]
No owner content is read; all texts are written in this file.
"""
import hashlib, json, os, platform, statistics, sys, time

import jieba
import numpy as np
import onnxruntime as ort
import Stemmer
from lingua import Language, LanguageDetectorBuilder
from tokenizers import Tokenizer

MODEL_DIR = sys.argv[1]
THREADS = int(sys.argv[2]) if len(sys.argv) > 2 else 4

TEXTS = {
    "en_1": "The recovery log is written before the canonical store, so an acknowledged commit survives a crash.",
    "en_2": "We decided to keep deletion of other sessions' records behind the owner's direct entry.",
    "en_3": "Search for the checkpoint about the purge scheduler and the 24 hour live-surface target.",
    "zh_1": "恢复日志先于规范存储写入，因此已确认的提交在崩溃后仍然保留。",
    "zh_2": "我们决定让其他会话记录的删除必须由所有者直接输入。",
    "zh_3": "查找关于清除调度器和二十四小时目标的检查点。",
    "mix_1": "在 `upms_search` 里用 plan_ref 查询 deletion barrier 的状态，issue ABC-123 还没有解决。",
    "mix_2": "Codex 会话恢复以后，session_id 应该保持不变；fork 视为共享父会话的上下文。",
    "code_1": "def commit(entry):\n    log.append(entry)  # 先写日志\n    store.apply(entry)\n",
    "short": "purge",
}
LANGS = [Language.ENGLISH, Language.CHINESE]


def digest(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))]


def timed(fn, reps):
    out, ts = None, []
    for _ in range(reps):
        t = time.perf_counter()
        out = fn()
        ts.append((time.perf_counter() - t) * 1000)
    return out, ts


def main():
    report = {"host": {"python": platform.python_version(), "machine": platform.machine(),
                       "cpus": os.cpu_count(), "onnx_threads": THREADS,
                       "ORT_DISABLE_TELEMETRY": os.environ.get("ORT_DISABLE_TELEMETRY")},
              "versions": {"jieba": jieba.__version__, "onnxruntime": ort.__version__}}
    jieba.setLogLevel(60)
    dict_path = jieba.get_dict_file().name if hasattr(jieba.get_dict_file(), "name") else None
    if dict_path:
        report["versions"]["jieba_dict_sha256"] = hashlib.sha256(open(dict_path, "rb").read()).hexdigest()
    model_path = os.path.join(MODEL_DIR, "onnx", "model.onnx")
    report["versions"]["e5_onnx_sha256"] = hashlib.sha256(open(model_path, "rb").read()).hexdigest()

    # Language identification: deterministic detector over the two pilot languages
    # plus low accuracy mode off; per-span confidence values are reported.
    t0 = time.perf_counter()
    det = LanguageDetectorBuilder.from_languages(*LANGS).with_preloaded_language_models().build()
    report["load_ms"] = {"lingua": round((time.perf_counter() - t0) * 1000, 1)}

    stem = Stemmer.Stemmer("english")
    t0 = time.perf_counter(); jieba.initialize(); report["load_ms"]["jieba"] = round((time.perf_counter() - t0) * 1000, 1)
    tok = Tokenizer.from_file(os.path.join(MODEL_DIR, "onnx", "tokenizer.json"))
    so = ort.SessionOptions(); so.intra_op_num_threads = THREADS; so.inter_op_num_threads = 1
    t0 = time.perf_counter()
    sess = ort.InferenceSession(model_path, so, providers=["CPUExecutionProvider"])
    report["load_ms"]["e5"] = round((time.perf_counter() - t0) * 1000, 1)
    in_names = [i.name for i in sess.get_inputs()]

    def langid(t):
        vals = det.compute_language_confidence_values(t)
        # Unrounded: compared and hashed as exact float representations.
        return [(v.language.name, repr(v.value)) for v in vals]

    def segment(t):
        return list(jieba.cut(t, HMM=False))

    def stems(t):
        return stem.stemWords([w for w in t.lower().split() if w.isascii()])

    def embed(batch):
        enc = tok.encode_batch(["query: " + b for b in batch])
        n = max(len(e.ids) for e in enc)
        ids = np.array([e.ids + [1] * (n - len(e.ids)) for e in enc], dtype=np.int64)
        mask = np.array([[1] * len(e.ids) + [0] * (n - len(e.ids)) for e in enc], dtype=np.int64)
        feeds = {"input_ids": ids, "attention_mask": mask}
        if "token_type_ids" in in_names:
            feeds["token_type_ids"] = np.zeros_like(ids)
        h = sess.run(None, feeds)[0]
        v = (h * mask[..., None]).sum(1) / mask.sum(1, keepdims=True)
        v = v / np.linalg.norm(v, axis=1, keepdims=True)
        return v.astype(np.float32)

    # Determinism within the process: two passes, compared exactly.
    outs = []
    for _ in range(2):
        o = {}
        for k, t in TEXTS.items():
            e = embed([t])[0]
            o[k] = {"lang": langid(t), "seg": segment(t), "stem": stems(t),
                    "emb_sha": hashlib.sha256(e.tobytes()).hexdigest()[:16]}
        outs.append(o)
    report["deterministic_within_process"] = outs[0] == outs[1]
    report["output_digest"] = digest(outs[0])
    report["examples"] = {k: {"lang_top": outs[0][k]["lang"][0], "seg": outs[0][k]["seg"][:12]} for k in ("zh_1", "mix_1", "en_1")}
    # Batched vs single embedding: same vectors bitwise? (padding can change results)
    single = np.stack([embed([t])[0] for t in TEXTS.values()])
    batched = embed(list(TEXTS.values()))
    report["batch_equals_single_bitwise"] = bool(np.array_equal(single, batched))
    report["batch_vs_single_max_abs_diff"] = float(np.abs(single - batched).max())

    # Query-path latency per span, warm.
    lat = {}
    for name, fn in (("langid", langid), ("segment", segment), ("stem", stems), ("embed", lambda t: embed([t]))):
        allts = []
        for t in TEXTS.values():
            fn(t)
            _, ts = timed(lambda: fn(t), 50)
            allts += ts
        lat[name] = {"p50_ms": round(statistics.median(allts), 3), "p95_ms": round(pct(allts, 95), 3), "max_ms": round(max(allts), 3)}
    combined = []
    for t in TEXTS.values():
        _, ts = timed(lambda: (langid(t), segment(t), stems(t), embed([t])), 50)
        combined += ts
    lat["query_path_all_processors"] = {"p50_ms": round(statistics.median(combined), 3), "p95_ms": round(pct(combined, 95), 3), "max_ms": round(max(combined), 3)}
    report["query_latency"] = lat

    # Indexing-path throughput: 2,000 spans, embedding in batches of 32.
    spans = [list(TEXTS.values())[i % len(TEXTS)] + f" #{i}" for i in range(2000)]
    t = time.perf_counter()
    for s in spans:
        langid(s); segment(s); stems(s)
    t_an = time.perf_counter() - t
    t = time.perf_counter()
    for i in range(0, len(spans), 32):
        embed(spans[i:i + 32])
    t_em = time.perf_counter() - t
    report["index_throughput_spans_per_s"] = {"analysis": round(len(spans) / t_an, 1), "embedding_batch32": round(len(spans) / t_em, 1)}
    print(json.dumps(report, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
