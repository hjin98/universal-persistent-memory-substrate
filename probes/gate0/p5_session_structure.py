"""Gate 0 probe P-5: structure (not content) of Codex's local session records.

Reads JSONL session files under CODEX_HOME/sessions (and archived_sessions) and
prints only structure: record types, key paths with value types (keys that
are not identifiers, such as file paths used as keys, are masked), role and
item-type vocabularies, and counts. String values are never printed except for
values of a small allow-list of enumeration-like keys (type, role, ...), and
those only if short and identifier-like. Nothing is written anywhere.

Usage: python -I p5_session_structure.py CODEX_HOME [MAX_FILES]
"""
import collections, json, os, re, sys

HOME = sys.argv[1]
MAX_FILES = int(sys.argv[2]) if len(sys.argv) > 2 else 200
ENUM_KEYS = {"type", "role", "originator", "source", "status", "phase", "kind", "name", "model_provider", "cli_version", "effort", "summary", "sandbox", "approval_policy"}
IDENT = re.compile(r"^[A-Za-z0-9_.:\-]{1,40}$")
KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_\-]{0,63}$")

paths = collections.Counter()
enums = collections.defaultdict(collections.Counter)
rec_types = collections.Counter()
files = []
for sub in ("sessions", "archived_sessions"):
    root = os.path.join(HOME, sub)
    for dp, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(".jsonl"):
                files.append(os.path.join(dp, f))
files.sort(key=os.path.getmtime, reverse=True)
files = files[:MAX_FILES]


def walk(v, prefix):
    if isinstance(v, dict):
        for k, x in v.items():
            # Dynamic keys (file paths, ids) are masked, so no value leaks as a key.
            kk = k if KEY.match(k) else "<dynamic-key>"
            p = prefix + "." + kk if prefix else kk
            if k in ENUM_KEYS and isinstance(x, str) and IDENT.match(x):
                enums[p][x] += 1
            walk(x, p)
    elif isinstance(v, list):
        paths[prefix + "[]:list"] += 1
        for x in v[:50]:
            walk(x, prefix + "[]")
    else:
        paths[prefix + ":" + type(v).__name__] += 1


lines = 0
first_types = collections.Counter()
for fp in files:
    with open(fp, encoding="utf-8", errors="replace") as fh:
        for i, line in enumerate(fh):
            try:
                rec = json.loads(line)
            except ValueError:
                paths["<unparseable line>"] += 1
                continue
            lines += 1
            t = rec.get("type") if isinstance(rec, dict) else None
            rec_types[str(t)] += 1
            if i == 0:
                first_types[str(t)] += 1
            walk(rec, str(t))

print(json.dumps({"files": len(files), "lines": lines, "first_record_types": first_types,
                  "record_types": rec_types,
                  "enumerations": {k: dict(v.most_common(25)) for k, v in sorted(enums.items())},
                  "key_paths": dict(sorted(paths.items()))}, indent=1))
