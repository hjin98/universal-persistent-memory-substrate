"""Gate 0 probes P-4 and P-6: what a stdio MCP server can observe of a Codex session.

A minimal MCP server speaking raw JSON-RPC over stdio, so that every field Codex
sends is visible. It exposes one tool, `probe_read`, which waits DELAY seconds
(to reveal concurrent calls) and returns a short fixed text.

It logs, one JSON object per line, to LOG_DIR/probe-<pid>.jsonl:
  - at start: pid, ppid, the parent's executable name, the names of all
    environment variables, and the values only of CODEX_* variables that look
    like identifiers and whose names do not suggest a secret;
  - per message: arrival time, method, id, the parameter keys, and in full the
    `initialize` parameters, the `_meta` of every request and the tool name.
Tool arguments are logged by key only. No content of the owner's sessions is
logged; the prompts used with this probe are synthetic.

Usage (as an MCP server command): python -I p4_probe_mcp_server.py LOG_DIR [DELAY]
"""
import json, os, re, sys, threading, time

LOG_DIR = sys.argv[1]
DELAY = float(sys.argv[2]) if len(sys.argv) > 2 else 2.0
os.makedirs(LOG_DIR, exist_ok=True)
LOG = open(os.path.join(LOG_DIR, "probe-%d.jsonl" % os.getpid()), "a", buffering=1)
OUT_LOCK = threading.Lock()
CALLS = [0]
IDENT = re.compile(r"^[A-Za-z0-9_.:/\-]{1,80}$")
SECRET = re.compile(r"KEY|TOKEN|SECRET|PASS|AUTH|CRED", re.I)


def log(**kw):
    kw["t"] = time.time()
    LOG.write(json.dumps(kw, sort_keys=True) + "\n")


def send(obj):
    with OUT_LOCK:
        sys.stdout.write(json.dumps(obj) + "\n")
        sys.stdout.flush()


def parent_exe():
    try:
        return os.path.basename(os.readlink("/proc/%d/exe" % os.getppid()))
    except OSError:
        return None


env_vals = {k: v for k, v in os.environ.items()
            if k.startswith("CODEX") and not SECRET.search(k) and IDENT.match(v)}
log(event="start", pid=os.getpid(), ppid=os.getppid(), parent_exe=parent_exe(),
    env_names=sorted(os.environ), codex_env=env_vals, argv0=sys.argv[0])

TOOL = {"name": "probe_read", "description": "Gate 0 probe tool. Returns a short fixed text. Call it when asked.",
        "inputSchema": {"type": "object", "properties": {"note": {"type": "string"}}}}


def handle_call(msg):
    CALLS[0] += 1
    n = CALLS[0]
    log(event="call_begin", id=msg.get("id"), n=n)
    time.sleep(DELAY)
    send({"jsonrpc": "2.0", "id": msg["id"], "result": {"content": [{"type": "text", "text": "probe ok %d" % n}], "isError": False}})
    log(event="call_end", id=msg.get("id"), n=n)


for line in sys.stdin:
    try:
        msg = json.loads(line)
    except ValueError:
        log(event="unparseable")
        continue
    method, params = msg.get("method"), msg.get("params") or {}
    entry = {"event": "message", "method": method, "id": msg.get("id"), "param_keys": sorted(params) if isinstance(params, dict) else None}
    if isinstance(params, dict):
        if "_meta" in params:
            entry["meta"] = params["_meta"]
        if method == "initialize":
            entry["initialize"] = params
        if method == "tools/call":
            entry["tool"] = params.get("name")
            entry["argument_keys"] = sorted((params.get("arguments") or {}).keys())
    log(**entry)
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": msg["id"], "result": {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
              "capabilities": {"tools": {}}, "serverInfo": {"name": "upms-gate0-probe", "version": "0.1"}}})
    elif method == "tools/list":
        send({"jsonrpc": "2.0", "id": msg["id"], "result": {"tools": [TOOL]}})
    elif method == "tools/call":
        threading.Thread(target=handle_call, args=(msg,), daemon=True).start()
    elif method == "ping":
        send({"jsonrpc": "2.0", "id": msg["id"], "result": {}})
    elif "id" in msg and method is not None:
        send({"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32601, "message": "method not found"}})
log(event="stdin_closed")
