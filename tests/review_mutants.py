"""Hand mutants for the review repairs: each undoes one repair; the suite must then fail.

Usage (repository root):
    UPMS_PG_BIN=<env>/bin [UPMS_PG_TCP=1] <env>/bin/python -I tests/review_mutants.py OUT.md

For each mutant the source tree is copied, one exact passage is replaced (the
anchor must occur exactly once), and the whole suite runs against the copy. A
mutant is **killed** when the suite fails, **survived** when it passes. The
record lists every definition and outcome. Equivalent mutants are listed with
the reason they cannot be killed.
"""
from __future__ import annotations

import datetime
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (label, finding, file under src/, anchor, replacement)
MUTANTS = [
    ("i3_01_validate_first", "F-I3-01", "upms/logged.py",
     "            pending = self._pending_for(binding)\n            row = self.committer.stored(conn, binding)\n            try:\n                state = handler.validate(args)\n            except UpmsError as e:\n                return self._refuse_unlogged(binding, operation, e, scope=None)",
     "            try:\n                state = handler.validate(args)\n            except UpmsError as e:\n                return self._refuse_unlogged(binding, operation, e, scope=None)\n            pending = self._pending_for(binding)\n            row = self.committer.stored(conn, binding)"),
    ("i3_02_existing_not_synced", "F-I3-02", "upms/objectstore.py",
     "            os.fsync(fd)\n        finally:\n            os.close(fd)\n        os.fsync(shard)\n",
     "        finally:\n            os.close(fd)\n"),
    ("i3_02_write_in_place", "F-I3-02", "upms/objectstore.py",
     "            tmp = f\".tmp.{staged.unit}.{staged.run_id}\"",
     "            tmp = staged.unit"),
    ("i3_03_no_runs_in_sentence", "F-I3-03", "upms/lang.py",
     "    if len(sentence.split()) < 6:", "    if True:"),
    ("i3_04_no_publication_check", "F-I3-04", "upms/capture.py",
     "        if result.outcome == \"committed\":\n            ensure_published(committer, store, result.result[\"revision_id\"])",
     "        if result.outcome == \"committed\" and not result.replayed and not result.result.get(\"existing\"):\n            ensure_published(committer, store, result.result[\"revision_id\"])"),
    ("i3_05_plaintext_ref", "F-I3-05", "upms/capture.py",
     "    payload_ref = f\"{rev}:{staged.digest}:{run_id}\"",
     "    payload_ref = f\"{rev}:{staged.digest}:{run_id}:{hashlib.sha256(text).hexdigest()}\""),
    ("i3_06_owner_only_capture", "F-I3-06", "upms/capture.py",
     "        raise UpmsError(\"not_found_or_unauthorized\")\n    authz.require_scope(conn, caller, scope, \"w\")",
     "        raise UpmsError(\"not_found_or_unauthorized\")"),
    ("i3_06_owner_only_permissions", "F-I3-06", "upms/logged.py",
     "        authz.require_scope(conn, authz.Caller(principal), state[\"scope_id\"], \"m\")", "        pass"),
    ("i3_07_existence_only", "F-I3-07", "upms/capture.py",
     "                if \"r\" not in authz.rights_on(txn.conn, caller, str(d.get(\"referent_ref\"))):",
     "                if txn.conn.execute(\"SELECT 1 FROM canonical.record WHERE revision_id = %s\", (str(d.get(\"referent_ref\")),)).fetchone() is None:"),
    ("i3_08_unknown_state_allows", "F-I3-08", "upms/authz.py",
     "    if rights is None:\n        return set()                                  # unknown state denies, before entitlements",
     "    if rights is None:\n        rights = set()"),
    ("i3_08_services_are_other", "F-I3-08", "upms/authz.py",
     "    if kind != \"human\" or principal_tenant != tenant:", "    if principal_tenant != tenant:"),
    ("i3_09_target_scope_only", "F-I3-09", "upms/committer.py",
     "            if row is not None:\n                return target_scope\n", "            return target_scope\n"),
    ("i3_10_quota_first", "F-I3-10", "upms/capture.py",
     "            if _ingested(c, committer.tenant_id, source_namespace, source_message_id) is not None:",
     "            _quota(c, scope, len(text))\n            if _ingested(c, committer.tenant_id, source_namespace, source_message_id) is not None:"),
    ("i3_11_fallback_group", "F-I3-11", "upms/sessions.py",
     "            if p is None:\n                raise UpmsError(\"not_found_or_unauthorized\")     # F-I3-11: fail closed\n            parent = p[0]",
     "            parent = p[0] if p else None"),
    ("i3_12_any_tenant", "F-I3-12", "upms/sessions.py",
     "\"SELECT (SELECT principal_kind FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s),\"",
     "\"SELECT (SELECT principal_kind FROM canonical.principal WHERE principal_id = %s OR tenant_id = %s),\""),
    ("i3_13_tag_before_manifest", "F-I3-13", "upms/capture.py",
     "    committer.internal(record_attempt)\n    spans = spans_for(text, runs)",
     "    spans = spans_for(text, runs)\n    committer.internal(record_attempt)"),
]

EQUIVALENT = [
    ("i2_06_copy_entry", "F-I2-06", "Copying the permission entry instead of rebuilding it: `validate` has already "
     "required exactly the keys `who` and `rights`, so the copy and the rebuild are equal."),
]


def run_suite(src: str) -> tuple[bool, str]:
    env = {**os.environ, "PYTHONPATH": f"{src}{os.pathsep}{ROOT}"}
    p = subprocess.run([sys.executable, "-m", "tests"], cwd=ROOT, env=env, capture_output=True,
                       text=True, timeout=600)
    tail = (p.stdout + p.stderr).strip().splitlines()[-1:] or [""]
    return p.returncode == 0, tail[0]


def main(out: str) -> int:
    rows, survived = [], 0
    ok, tail = run_suite(os.path.join(ROOT, "src"))
    if not ok:
        print("control run failed:", tail)
        return 2
    for label, finding, rel, anchor, replacement in MUTANTS:
        work = tempfile.mkdtemp(prefix="upmsmut")
        try:
            shutil.copytree(os.path.join(ROOT, "src"), os.path.join(work, "src"),
                            ignore=shutil.ignore_patterns("__pycache__"))
            path = os.path.join(work, "src", rel)
            text = open(path).read()
            if text.count(anchor) != 1:
                rows.append((label, finding, rel, "anchor not found once", "invalid"))
                survived += 1
                continue
            open(path, "w").write(text.replace(anchor, replacement))
            passed, tail = run_suite(os.path.join(work, "src"))
            rows.append((label, finding, rel, tail, "survived" if passed else "killed"))
            survived += passed
        finally:
            shutil.rmtree(work, ignore_errors=True)
    with open(out, "w") as f:
        f.write(f"# Review-repair mutant run\n\n{datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}"
                f" · `tests/review_mutants.py` · control suite passed\n\n"
                "| Mutant | Finding | File | Suite result | Outcome |\n| --- | --- | --- | --- | --- |\n")
        for r in rows:
            f.write(f"| `{r[0]}` | {r[1]} | `{r[2]}` | {r[3]} | **{r[4]}** |\n")
        f.write("\nEquivalent mutants (cannot be killed):\n\n")
        for label, finding, reason in EQUIVALENT:
            f.write(f"- `{label}` ({finding}): {reason}\n")
    print(f"{len(rows) - survived} killed, {survived} survived or invalid")
    return 1 if survived else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
