"""Gate 0 probe P-6 (hooks part): what a Codex hook receives.

Registered as a command hook for one run only (codex exec -c hooks....). Reads the
hook's JSON input from stdin and appends its structure to LOG_DIR/hooks.jsonl:
every key path with its type; numbers and booleans with their values; strings
only if short and identifier-like, otherwise as "<str len N>". Prints nothing,
so the hook changes nothing in the session.

Usage (as a hook command): python -I p6_hook_logger.py LOG_DIR
"""
import json, os, re, sys, time

LOG_DIR = sys.argv[1]
IDENT = re.compile(r"^[A-Za-z0-9_.:/\-]{1,64}$")
KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_\-]{0,63}$")


def flat(v, p, out):
    if isinstance(v, dict):
        for k, x in v.items():
            flat(x, p + "." + (k if KEY.match(k) else "<dynamic-key>") if p else k, out)
    elif isinstance(v, list):
        out[p + "[]"] = "list len %d" % len(v)
        for x in v[:5]:
            flat(x, p + "[]", out)
    elif isinstance(v, (int, float, bool)) or v is None:
        out[p] = v
    elif isinstance(v, str):
        out[p] = v if IDENT.match(v) and "/" not in v else "<str len %d>" % len(v)


raw = sys.stdin.read()
try:
    data = json.loads(raw)
except ValueError:
    data = {"<unparseable>": len(raw)}
out = {}
flat(data, "", out)
os.makedirs(LOG_DIR, exist_ok=True)
with open(os.path.join(LOG_DIR, "hooks.jsonl"), "a") as f:
    f.write(json.dumps({"t": time.time(), "argv": sys.argv[2:], "fields": out}, sort_keys=True) + "\n")
