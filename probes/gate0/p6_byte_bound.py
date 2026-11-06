"""Gate 0 probe P-6 (sanity part): does the UTF-8 byte count bound the token count?

For two public tokenizers, o200k_base (byte-level BPE, via tiktoken) and the
XLM-R SentencePiece tokenizer of multilingual-e5-small, compares tokens with
UTF-8 bytes on fixed texts including code, Chinese and a JSON tool schema, and
on single characters and very short strings, where a SentencePiece dummy-prefix
token can exceed the byte count. A sanity check only: it cannot establish the
tokenizer of the bound Codex model, which is not public.

Usage: python -I p6_byte_bound.py E5_TOKENIZER_JSON
"""
import json, sys
import tiktoken
from tokenizers import Tokenizer

texts = {
    "en": "The recovery log is written before the canonical store.",
    "zh": "恢复日志先于规范存储写入，因此已确认的提交在崩溃后仍然保留。",
    "mix": "在 `upms_search` 里用 plan_ref 查询 deletion barrier 的状态。",
    "code": "def commit(entry):\n    log.append(entry)\n    store.apply(entry)\n",
    "schema": json.dumps({"name": "upms_search", "inputSchema": {"type": "object", "properties": {"q": {"type": "string"}}}}),
    "emoji": "ok 👍🏽 done",
    "single_a": "a", "single_zh": "中", "space": " ", "newlines": "\n\n\n", "digits": "1234567890",
}
enc = tiktoken.get_encoding("o200k_base")
sp = Tokenizer.from_file(sys.argv[1])
rows = {}
for k, t in texts.items():
    b = len(t.encode("utf-8"))
    o = len(enc.encode(t))
    s = len(sp.encode(t, add_special_tokens=False).ids)
    rows[k] = {"bytes": b, "o200k_tokens": o, "xlmr_tokens": s, "o200k_le_bytes": o <= b, "xlmr_le_bytes": s <= b}
print(json.dumps({"rows": rows,
                  "o200k_bound_holds_all": all(r["o200k_le_bytes"] for r in rows.values()),
                  "xlmr_bound_holds_all": all(r["xlmr_le_bytes"] for r in rows.values())}, ensure_ascii=False, indent=1))
