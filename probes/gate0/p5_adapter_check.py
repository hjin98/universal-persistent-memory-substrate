"""Gate 0 probe P-5 (adapter part): a candidate session-log capture rule, checked
against synthetic Codex sessions whose user prompts and replies are known.

Candidate rule: from `response_item` records of type `message`, capture content
items of role `user` whose `provenance.type` is `user` as class R (the owner's
text), and `output_text` items of role `assistant` as class M; ignore every other
provenance (`harness`, `tool`, `agents_md`, `skills`, `developer_instructions`)
and every other record type.

For each session file it reports, without printing any text: the session
identity and fork parent, how many items the rule captures per class, whether
each expected prompt is captured exactly once (compared by SHA-256), whether the
assistant's captured outputs equal the expected reply, how many user-role items
the rule excludes and why, and how many captured items repeat an item of the
parent session (fork replication).

Usage: python -I p5_adapter_check.py EXPECTED.json SESSION.jsonl [SESSION.jsonl ...]
EXPECTED.json: {"prompts": [...], "reply": "done"}. Only synthetic sessions.
"""
import collections, hashlib, json, sys

exp = json.load(open(sys.argv[1]))
H = lambda s: hashlib.sha256(s.encode()).hexdigest()
want = {H(p): i for i, p in enumerate(exp["prompts"])}
reports, by_id = [], {}
for fp in sys.argv[2:]:
    meta, R, M, excluded = {}, [], [], collections.Counter()
    for line in open(fp, encoding="utf-8"):
        rec = json.loads(line)
        if rec.get("type") == "session_meta":
            p = rec["payload"]
            meta.setdefault("id", p.get("id"))
            meta.setdefault("forked_from_id", p.get("forked_from_id"))
            meta.setdefault("cli_version", p.get("cli_version"))
        if rec.get("type") != "response_item":
            continue
        p = rec["payload"]
        if p.get("type") != "message":
            continue
        prov = (p.get("internal_chat_message_metadata_passthrough") or {}).get("content_item_metadata") or []
        for k, item in enumerate(p.get("content") or []):
            ptype = (prov[k].get("provenance") or {}).get("type") if k < len(prov) else None
            text = item.get("text", "")
            if p.get("role") == "user" and item.get("type") == "input_text":
                if ptype == "user":
                    R.append(H(text))
                else:
                    excluded["user_role:" + str(ptype)] += 1
            elif p.get("role") == "assistant" and item.get("type") == "output_text":
                M.append(H(text.strip()))
            else:
                excluded[str(p.get("role")) + ":" + str(item.get("type"))] += 1
    by_id[meta.get("id")] = set(R) | set(M)
    found = collections.Counter(want[h] for h in R if h in want)
    reports.append({"id": meta.get("id"), "forked_from_id": meta.get("forked_from_id"), "cli_version": meta.get("cli_version"),
                    "captured_R": len(R), "captured_M": len(M),
                    "expected_prompts_captured": {str(i): found.get(i, 0) for i in range(len(exp["prompts"]))},
                    "R_not_expected": sum(1 for h in R if h not in want),
                    "M_equal_expected_reply": sum(1 for h in M if h == H(exp["reply"])), "M_other": sum(1 for h in M if h != H(exp["reply"])),
                    "excluded": dict(excluded)})
for r in reports:
    parent = by_id.get(r["forked_from_id"])
    if parent is not None:
        r["captured_items_repeating_parent"] = sum(1 for h in by_id[r["id"]] if h in parent)
print(json.dumps(reports, indent=1))
