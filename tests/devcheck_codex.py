"""Development checks I-1 and I-2 (a) through the real Codex client (evidence 1.53 §5; workplan
candidate 4, increment 8). Not a unit test: run in the owner's terminal, which allows Unix-domain
sockets, with Codex signed in.

    PYTHONPATH=src .dev/env/bin/python -P tests/devcheck_codex.py --pg-bin .dev/env/bin --out <dir>

It provisions a fresh instance with ``upms init`` under ``/tmp``, starts ``upmsd`` with the
stand-in sizer (``UPMS_TEST_SIZER=stand-in``: the pinned tokenizer file is absent, reading I-74),
and runs ``codex exec`` with ``upms-mcp`` as its only MCP server (``--ignore-user-config``), its
tools approved in advance (``default_tools_approval_mode = "approve"``; ``approval_policy =
"never"``), so no prompt waits on a person.

- **I-1** under the conservative binding (D-177): Codex run A saves a note and expands it;
  run A is resumed and saves a second note; a separate run B saves a third. The check: every
  UPMS session these runs opened is in the owner's one context-sharing group, and each note's
  exposure edge names that group.
- **I-2 (a)**: ``upmsd`` restarted with ``release.before_commit`` failing; Codex is asked to
  expand run A's note. The check: the tool result Codex received is ``release_unavailable``
  and nothing else, the note's text appears nowhere in Codex's event stream, no content
  release was recorded, and ``upmsd``'s log shows the failpoint fired.

The record is ``<out>/devcheck.json``, with Codex's raw event streams beside it. The instance
is removed at the end.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time

import psycopg

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "src"))
sys.path.insert(0, SRC)

from upms import cli, config  # noqa: E402
from upms.ids import new_id  # noqa: E402

MODEL = "gpt-6.2-sol"


def start_upmsd(cfg_path: str, log_path: str, failpoints: str | None) -> subprocess.Popen:
    env = {**os.environ, "PYTHONPATH": SRC, "UPMS_TEST_SIZER": "stand-in"}
    env.pop("UPMS_TEST_FAILPOINTS", None)
    if failpoints:
        env["UPMS_TEST_FAILPOINTS"] = failpoints
    cfg = config.load(cfg_path)
    log = open(log_path, "a")
    p = subprocess.Popen([sys.executable, "-P", "-m", "upms.daemon", "--config", cfg_path], env=env,
                         stdout=log, stderr=log)
    for _ in range(400):
        if os.path.exists(cfg.socket):
            return p
        if p.poll() is not None:
            raise RuntimeError("upmsd exited at start")
        time.sleep(0.05)
    raise RuntimeError("upmsd did not bind its socket")


def stop(p: subprocess.Popen) -> None:
    p.terminate()
    try:
        p.wait(30)
    except subprocess.TimeoutExpired:
        p.kill()


def codex(cfg_path: str, workdir: str, prompt: str, events: str, resume: str | None = None) -> dict:
    server = [f'mcp_servers.upms.command="{sys.executable}"',
              f'mcp_servers.upms.args=["-P", "-m", "upms.mcp", "--config", "{cfg_path}"]',
              f'mcp_servers.upms.env={{PYTHONPATH = "{SRC}"}}',
              'mcp_servers.upms.startup_timeout_sec = 60',
              'mcp_servers.upms.default_tools_approval_mode = "approve"',
              'approval_policy="never"', 'model_reasoning_effort="low"']
    cmd = ["codex", "exec"] + (["resume", resume] if resume else []) + [
        "--json", "--skip-git-repo-check", "--ignore-user-config", "-m", MODEL]
    if not resume:
        cmd += ["-s", "read-only", "-C", workdir]
    for c in server:
        cmd += ["-c", c]
    cmd += [prompt]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=900, cwd=workdir)
    with open(events, "w") as f:
        f.write(r.stdout)
    thread, calls, final = None, [], None
    for line in r.stdout.splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if e.get("type") == "thread.started":
            thread = e.get("thread_id")
        item = e.get("item") or {}
        if e.get("type") == "item.completed" and item.get("type") == "mcp_tool_call":
            calls.append(item)
        if e.get("type") == "item.completed" and item.get("type") == "agent_message":
            final = item.get("text")
    return {"returncode": r.returncode, "thread": thread, "tool_calls": calls, "final": final,
            "stderr_tail": r.stderr[-2000:], "raw": r.stdout}


def tool_texts(call: dict) -> list[str]:
    result = call.get("result") or {}
    return [c.get("text", "") for c in (result.get("content") or []) if isinstance(c, dict)]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pg-bin", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    root = f"/tmp/upms-devcheck-{new_id()[:8]}"
    record: dict = {"started": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "model": MODEL,
                    "codex": subprocess.run(["codex", "--version"], capture_output=True, text=True).stdout.strip(),
                    "sizer": "stand-in/regex-v1"}
    nonce = "devcheck " + new_id()[:10]
    work = os.path.join(root, "work")
    upmsd = None
    try:
        cfg_path = cli.init(data_dir=os.path.join(root, "d"), config_dir=os.path.join(root, "c"),
                            runtime_dir=os.path.join(root, "r"), pg_bin=os.path.abspath(a.pg_bin))
        cfg = config.load(cfg_path)
        os.mkdir(work, 0o700)
        log = os.path.join(a.out, "upmsd.log")
        dsn = f"host={cfg.pg_socket_dir} dbname={cfg.database} user=upms_core"

        # ---------------------------------------------------------------- I-1
        upmsd = start_upmsd(cfg_path, log, None)
        run_a = codex(cfg_path, work,
                      f'Call the upms_save_note tool with text "{nonce} A" and declarations [{{"kind": "none"}}]. '
                      "Then call upms_expand with the revision_id from its result. Reply with that revision_id only.",
                      os.path.join(a.out, "run_a.jsonl"))
        run_a2 = codex(cfg_path, work,
                       f'Call upms_save_note again, with text "{nonce} A2" and declarations [{{"kind": "none"}}]. '
                       "Reply with the new revision_id only.",
                       os.path.join(a.out, "run_a_resumed.jsonl"), resume=run_a["thread"])
        run_b = codex(cfg_path, work,
                      f'Call the upms_save_note tool with text "{nonce} B" and declarations [{{"kind": "none"}}]. '
                      "Reply with the revision_id only.",
                      os.path.join(a.out, "run_b.jsonl"))
        with psycopg.connect(dsn) as c:
            sessions = c.execute("SELECT s.session_id, s.integration_name, s.integration_build, g.group_id"
                                 " FROM canonical.session s JOIN canonical.session_group_history g USING (session_id)"
                                 " ORDER BY s.commit_position").fetchall()
            notes = c.execute("SELECT e.revision_id, e.session_id, a.parent_ref FROM canonical.event e"
                              " LEFT JOIN canonical.ancestry_edge a ON a.child_revision = e.revision_id"
                              "  AND a.edge_kind = 'exposed_to_session_releases'"
                              " WHERE e.channel = 'agent_note' ORDER BY e.commit_position").fetchall()
            releases = c.execute("SELECT entry_kind, count(*) FROM canonical.release GROUP BY entry_kind").fetchall()
        groups = {s[3] for s in sessions}
        record["i1"] = {
            "runs": {k: {"returncode": v["returncode"], "thread": v["thread"],
                         "tools": [t.get("tool") for t in v["tool_calls"]], "final": v["final"]}
                     for k, v in (("a", run_a), ("a_resumed", run_a2), ("b", run_b))},
            "sessions": [{"session": s[0], "integration": [s[1], s[2]], "group": s[3]} for s in sessions],
            "notes": [{"revision": n[0], "session": n[1], "edge": n[2]} for n in notes],
            "releases": dict(releases),
        }
        record["i1"]["pass"] = bool(
            len(sessions) >= 3 and len(groups) == 1 and len(notes) == 3
            and all(n[2] and n[2].startswith(f"releases:{next(iter(groups))}@") for n in notes))
        stop(upmsd)
        upmsd = None
        first = notes[0][0] if notes else None

        # ---------------------------------------------------------------- I-2 (a)
        upmsd = start_upmsd(cfg_path, log, "release.before_commit=fail")      # it starts the cluster
        with psycopg.connect(dsn) as c:
            before = c.execute("SELECT count(*) FROM canonical.release WHERE entry_kind = 'content'").fetchone()[0]
        run_f = codex(cfg_path, work,
                      f'Call upms_expand with revision "{first}". Then reply with exactly the text the tool returned.',
                      os.path.join(a.out, "run_i2a.jsonl"))
        with psycopg.connect(dsn) as c:
            after = c.execute("SELECT count(*) FROM canonical.release WHERE entry_kind = 'content'").fetchone()[0]
        stop(upmsd)
        upmsd = None
        expand_calls = [t for t in run_f["tool_calls"] if t.get("tool") == "upms_expand"]
        seen = [tool_texts(t) for t in expand_calls]
        with open(log) as f:
            fired = "failpoint name=release.before_commit" in f.read()
        record["i2a"] = {
            "returncode": run_f["returncode"], "expand_calls": len(expand_calls), "tool_results": seen,
            "final": run_f["final"], "note_text_in_codex_events": nonce in run_f["raw"],
            "content_releases_before": before, "content_releases_after": after, "failpoint_fired": fired,
        }
        record["i2a"]["pass"] = bool(
            expand_calls and all(texts == ['{"error":"release_unavailable"}'] for texts in seen)
            and nonce not in run_f["raw"] and after == before and fired)
        for r in (run_a, run_a2, run_b, run_f):
            r.pop("raw", None)
    except Exception as e:  # noqa: BLE001: recorded, never hidden
        record["error"] = f"{type(e).__name__}: {e}"
    finally:
        if upmsd is not None:
            stop(upmsd)
        pg = os.path.join(root, "d", "pg")
        if os.path.isdir(pg):
            subprocess.run([os.path.join(a.pg_bin, "pg_ctl"), "-D", pg, "-m", "fast", "stop"],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        shutil.rmtree(root, ignore_errors=True)
        record["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(os.path.join(a.out, "devcheck.json"), "w") as f:
            json.dump(record, f, indent=2, ensure_ascii=False)
    print(json.dumps({k: record.get(k, {}).get("pass") if isinstance(record.get(k), dict) else record.get(k)
                      for k in ("i1", "i2a", "error")}))
    return 0 if record.get("i1", {}).get("pass") and record.get("i2a", {}).get("pass") else 1


if __name__ == "__main__":
    raise SystemExit(main())
