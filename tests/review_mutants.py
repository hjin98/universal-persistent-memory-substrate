"""Hand mutants for the review repairs: each undoes one repair; its named test must then fail.

Usage (repository root):
    UPMS_PG_BIN=<env>/bin [UPMS_PG_TCP=1] <env>/bin/python -I tests/review_mutants.py OUT.md

For each mutant the source tree is copied, one or more exact passages are
replaced (each anchor must occur exactly once), and the whole suite runs
against the copy. Outcomes:

* **killed** — the suite fails and at least one of the mutant's *intended*
  tests (the test that discriminates the repair) is among the failures;
* **incidental** — the suite fails, but none of the intended tests does, so the
  failure does not show that the intended test discriminates the repair;
* **survived** — the suite passes;
* **invalid** — an anchor is not found exactly once.

The record binds the source tree's SHA-256, the environment, the control run's
test count and, for each mutant, its edits' digest and every failing test.
"""
from __future__ import annotations

import datetime
import hashlib
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (label, finding, file under src/, [(anchor, replacement), ...], [intended test method names])
MUTANTS = [
    ("i3_02_existing_not_synced", "F-I3-02", "upms/objectstore.py",
     [("            os.fsync(fd)\n        finally:\n            os.close(fd)\n        os.fsync(shard)\n",
       "        finally:\n            os.close(fd)\n")],
     ["test_retry_after_fsync_failure_synchronizes_the_object"]),
    ("i3_02_write_in_place", "F-I3-02", "upms/objectstore.py",
     [("            fd = os.open(tmp, os.O_WRONLY", "            fd = os.open(staged.unit, os.O_WRONLY"),
      ("                    os.link(tmp, staged.unit, src_dir_fd=shard, dst_dir_fd=shard, follow_symlinks=False)",
       "                    pass")],
     ["test_interrupted_write_does_not_poison_the_name"]),
    ("i3_03_no_runs_in_sentence", "F-I3-03", "upms/lang.py",
     [("    if len(sentence.split()) < 2:", "    if True:")],
     ["test_language_run_inside_one_sentence", "test_evaluation_set"]),
    ("i3_04_no_publication_check", "F-I3-04", "upms/capture.py",
     [("        if result.outcome == \"committed\" and \"revision_id\" in result.result:\n            ensure_published(",
       "        if result.outcome == \"committed\" and \"revision_id\" in result.result and not result.replayed:\n            ensure_published(")],
     ["test_f04_replay_completes_an_unpublished_payload"]),
    ("i3_05_unkeyed_content_digest", "F-I3-05", "upms/capture.py",
     [("    equality = content_hmac(committer, source_namespace, source_message_id, text) \\",
       "    equality = hashlib.sha256(text).digest() \\")],
     ["test_f05_no_plaintext_digest_is_stored"]),
    ("i3_06_owner_only_capture", "F-I3-06", "upms/capture.py",
     [("        raise UpmsError(\"not_found_or_unauthorized\")\n    authz.require_scope(conn, caller, scope, \"w\")",
       "        raise UpmsError(\"not_found_or_unauthorized\")")],
     ["test_f06_revoked_write_refuses_direct_entry"]),
    ("i3_06_owner_only_permissions", "F-I3-06", "upms/logged.py",
     [("        authz.require_scope(conn, authz.Caller(principal), state[\"scope_id\"], \"m\")", "        pass")],
     ["test_i3_06_revoked_manage_refuses_a_permission_revision"]),
    ("i3_07_existence_only", "F-I3-07", "upms/capture.py",
     [("                if \"r\" not in authz.rights_on(txn.conn, caller, str(d.get(\"referent_ref\"))):",
       "                if txn.conn.execute(\"SELECT 1 FROM canonical.record WHERE revision_id = %s\", (str(d.get(\"referent_ref\")),)).fetchone() is None:")],
     ["test_f07_unreadable_referents_are_refused"]),
    ("i3_08_unknown_state_allows", "F-I3-08", "upms/authz.py",
     [("    if rights is None:\n        return set()                                  # unknown state denies, before entitlements",
       "    if rights is None:\n        rights = set()")],
     ["test_unknown_permission_state_denies_before_entitlement"]),
    ("i3_08_services_are_other", "F-I3-08", "upms/authz.py",
     [("    if kind != \"human\" or principal_tenant != tenant:", "    if principal_tenant != tenant:")],
     ["test_other_means_tenant_humans_not_services"]),
    ("i3_09_target_scope_only", "F-I3-09", "upms/committer.py",
     [("            if row is not None:\n                return target_scope\n", "            return target_scope\n")],
     ["test_f09_refusal_for_an_absent_scope_is_stored"]),
    ("i3_10_quota_first", "F-I3-10", "upms/capture.py",
     [("            if _ingested(c, committer.tenant_id, source_namespace, source_message_id) is not None:",
       "            _quota(c, scope, len(text))\n            if _ingested(c, committer.tenant_id, source_namespace, source_message_id) is not None:")],
     ["test_f10_duplicate_delivery_at_full_quota"]),
    ("i3_11_old_fallback_group", "F-I3-11", "upms/sessions.py",
     [("            if p is None:\n                raise UpmsError(\"not_found_or_unauthorized\")     # F-I3-11: fail closed\n            parent = p[0]",
       "            parent = p[0] if p else None"),
      ("        else:\n            group = \"session:\" + sid",
       "        elif forked_from_key is not None:\n            group = conservative_group(owner)\n        else:\n            group = \"session:\" + sid")],
     ["test_per_session_resume_and_fork"]),
    ("i3_12_owner_any_tenant", "F-I3-12", "upms/sessions.py",
     [("\"SELECT (SELECT principal_kind FROM canonical.principal WHERE principal_id = %s AND tenant_id = %s),\"",
       "\"SELECT (SELECT principal_kind FROM canonical.principal WHERE principal_id = %s AND (tenant_id = %s OR true)),\"")],
     ["test_other_tenants_owner_is_refused"]),
    ("i3_13_tag_before_manifest", "F-I3-13", "upms/capture.py",
     [("        eligible = committer.internal(record_attempt)    # admitted, or excluded since preflight\n    if eligible:\n        spans = spans_for(text, runs)",
       "        early = spans_for(text, runs)\n        eligible = committer.internal(record_attempt)    # admitted, or excluded since preflight\n    if eligible:\n        spans = early")],
     ["test_f13_manifest_commits_before_the_processor_runs"]),
    ("i4_01_no_reservation", "F-I4-01", "upms/committer.py",
     [("                if prior is None and log_position is None and self.pending_request is not None \\",
       "                if False and prior is None and log_position is None and self.pending_request is not None \\")],
     ["test_i4_01_other_operation_cannot_take_a_pending_identity"]),
    ("i4_02_no_reload", "F-I4-02", "upms/recovery_log.py",
     [("            if len(authenticated_prefix(self.key, self.local.frames())) != self._head:\n                self._reload()",
       "            if False:\n                self._reload()"),
      ("                try:\n                    self._reload()\n                except OSError:\n                    pass",
       "                pass")],
     ["test_i4_02_uncertain_local_append_then_retry"]),
    ("i4_03_refusal_skips_publication", "F-I4-03", "upms/capture.py",
     [("        return finish(commit(refuse))", "        return commit(refuse)")],
     ["test_i4_03_full_quota_replay_still_publishes"]),
    ("i4_04_readable_is_enough", "F-I4-04", "upms/capture.py",
     [("        store.make_durable(unit, digest)                  # readable is not enough (F-I4-04)",
       "        store.get(unit, digest)")],
     ["test_i4_04_retry_establishes_durability_not_just_readability"]),
    ("i4_05_any_principals_session", "F-I4-05", "upms/authz.py",
     [("\" WHERE s.session_id = %s AND s.principal_id = %s AND s.tenant_id = c.tenant_id\",",
       "\" WHERE s.session_id = %s AND (s.principal_id = %s OR true) AND (s.tenant_id = c.tenant_id OR true)\",")],
     ["test_another_principals_session_grants_nothing"]),
    ("i4_06_epochs_any_tenant", "F-I4-06", "upms/release.py",
     [("\" WHERE tenant_id = %s AND scope_id = ANY(%s)\", (tenant, scopes)",
       "\" WHERE (tenant_id = %s OR true) AND scope_id = ANY(%s)\", (tenant, scopes)")],
     ["test_rights_cannot_name_another_tenants_scope"]),
    ("i4_07_no_clause_rule", "F-I4-07", "upms/lang.py",
     [("        if _distinct(sentence[:c], sentence[c:], one_confident=False):\n            cuts.add(c)",
       "        pass")],
     ["test_evaluation_set"]),
    ("i4_08_receipt_unhandled", "F-I4-08", "upms/capture.py",
     [("        if result.outcome == \"committed\" and \"revision_id\" in result.result:",
       "        if result.outcome == \"committed\":")],
     ["test_i4_08_replay_with_deleted_result_content_returns_the_receipt"]),
]

MUTANTS += [
    ("i5_01_reservation_after_authorize", "F-I5-01", "upms/committer.py",
     [("                if prior is None and log_position is None and self.pending_request is not None \\\n                        and self.pending_request(principal, ref):",
       "                if False and prior is None and log_position is None and self.pending_request is not None \\\n                        and self.pending_request(principal, ref):"),
      ("                try:\n                    authorize(txn)\n                except UpmsError as e:\n                    if prior is not None or e.code not in TERMINAL:\n                        raise            # a stored result is never overwritten by a later refusal\n                    raise _Refused() from e\n",
       "                try:\n                    authorize(txn)\n                except UpmsError as e:\n                    if prior is not None or e.code not in TERMINAL:\n                        raise            # a stored result is never overwritten by a later refusal\n                    raise _Refused() from e\n                if prior is None and log_position is None and self.pending_request is not None and self.pending_request(principal, ref):\n                    raise UpmsError(\"idempotency_conflict\")\n")],
     ["test_i5_01_refused_call_cannot_take_a_pending_identity"]),
    ("i5_01_admission_unchecked", "F-I5-01", "upms/logged.py",
     [("                    row = self.committer.stored(conn, binding)\n                    if row is None:\n                        entry = self.log.append(body, flush=False).body",
       "                    row = None\n                    if row is None:\n                        entry = self.log.append(body, flush=False).body")],
     ["test_i5_01_admission_and_a_racing_claim"]),
    ("i5_02_no_restart_sync", "F-I5-02", "upms/recovery_log.py",
     [("        try:\n            offsite.sync()\n            self._offsite_head", "        try:\n            self._offsite_head")],
     ["test_offsite_sync_failure_then_restart"]),
    ("i5_03_no_init_sync", "F-I5-03", "upms/objectstore.py",
     [("        for d in (parent, root):", "        for d in ():")],
     ["test_initialization_makes_its_directories_durable"]),
    ("i6_01_name_prefix_scripts", "F-I5-04, F-I6-01", "upms/lang.py",
     [("    return m.lastgroup if m else \"Zzzz\"",
       "    import unicodedata as u\n    w = u.name(ch, 'ZZZZ').split(' ')[0]\n    return m.lastgroup if m and m.lastgroup in ('Zyyy', 'Zinh', 'Hani', 'Latn') else w[:4].title()")],
     ["test_scripts_are_unicode_scripts"]),
    ("i5_05_group_any_tenant", "F-I5-05", "upms/sessions.py",
     [("\" AND tenant_id = %s AND from_position <= %s ORDER BY from_position DESC LIMIT 1\",",
       "\" AND (tenant_id = %s OR true) AND from_position <= %s ORDER BY from_position DESC LIMIT 1\",")],
     ["test_exposure_cannot_name_another_tenants_session"]),
    ("i5_06_no_eligibility_check", "F-I5-06", "upms/capture.py",
     [("    if eligible:\n        eligible = committer.internal(record_attempt)    # admitted, or excluded since preflight\n    if eligible:",
       "    if True:\n        committer.internal(record_attempt)\n        eligible = True\n    if eligible:")],
     ["test_i5_06_ineligible_language_processor_receives_nothing"]),
    ("i5_07_no_m_class", "F-I5-07", "upms/capture.py",
     [("    processing_classes = sorted(set(classes) | {\"M\"})", "    processing_classes = sorted(set(classes))")],
     ["test_i5_07_processing_output_carries_m"]),
]

MUTANTS += [
    ("i6_02_recursive_store", "F-I6-02", "upms/objectstore.py",
     [("        if not os.path.isdir(parent):", "        if False:"),
      ("                os.mkdir(d, 0o700)", "                os.makedirs(d, 0o700)")],
     ["test_store_root_needs_an_existing_parent"]),
    ("i6_03_no_directory_sync_on_open", "F-I6-03", "upms/recovery_log.py",
     [("        # replacement whose directory synchronization failed is repaired (F-I6-03).\n        self._sync_dir()",
       "        # replacement whose directory synchronization failed is repaired (F-I6-03).\n        pass")],
     ["test_reopen_after_failed_directory_sync"]),
    ("i6_03_sync_file_only", "F-I6-03", "upms/recovery_log.py",
     [("        _fsync_path(self.path)\n        self._sync_dir()", "        _fsync_path(self.path)")],
     ["test_reopen_after_failed_directory_sync"]),
    ("i6_04_containment_local_only", "F-I6-04", "upms/committer.py",
     [("        if scope_id in self.contained:\n            raise UpmsError(\"restore_unresolved\", scope=scope_id)",
       "        if False:\n            raise UpmsError(\"restore_unresolved\", scope=scope_id)")],
     ["test_contained_scope_refuses_work"]),
    ("i6_05_preflight_eligibility_only", "F-I6-05", "upms/capture.py",
     [("        if not ok:\n            return False\n", "        if False:\n            return False\n")],
     ["test_i6_05_exclusion_after_preflight_is_honoured"]),
]

MUTANTS += [
    ("i7_01_send_ignores_containment", "F-I7-01", "upms/release.py",
     [("        for s in scopes:\n            committer.check_open(s)\n        state = _move(", "        state = _move(")],
     ["test_contained_scope_refuses_work"]),
    ("i7_02_capture_any_tenant", "F-I7-02", "upms/capture.py",
     [("\" WHERE s.scope_id = %s AND s.tenant_id = %s AND p.tenant_id = %s\",",
       "\" WHERE s.scope_id = %s AND (s.tenant_id = %s OR true) AND (p.tenant_id = %s OR true)\",")],
     ["test_i7_02_another_tenants_owner_and_scope_are_refused"]),
    ("i7_03_wait_for_every_right", "F-I7-03", "upms/release.py",
     [("\" AND (barrier_epochs_at_check ->> %s)::bigint < %s\",",
       "\" AND ((barrier_epochs_at_check ->> %s)::bigint < %s OR true)\",")],
     ["test_barrier_does_not_wait_for_newer_rights"]),
]

MUTANTS += [
    ("i8_01_log_admission_any_tenant", "F-I8-01", "upms/logged.py",
     [("                        self.committer.require_local(conn, principal=principal, scope=state.get(\"scope_id\"))\n",
       "")],
     ["test_i8_01_foreign_tenant_request_is_refused_before_logging"]),
    ("i8_02_release_any_principal", "F-I8-02", "upms/release.py",
     [("    txn._committer.require_local(txn.conn, principal=caller.principal, session=caller.session_id)\n", "")],
     ["test_foreign_principal_without_session_is_refused"]),
    ("i8_02_entitlement_across_tenants", "F-I8-02", "upms/authz.py",
     [("    if same_tenant is None:\n        return set()                                  # another tenant's principal",
       "    if False:\n        return set()                                  # another tenant's principal")],
     ["test_foreign_owner_field_grants_no_entitlement"]),
    ("i8_db_owner_any_tenant", "F-I8-02", "upms/db/migrations/0001_canonical.sql",
     [("ALTER TABLE canonical.record ADD FOREIGN KEY (owner, tenant_id) REFERENCES canonical.principal (principal_id, tenant_id);\n", "")],
     ["test_mixed_tenant_rows_are_refused_by_the_database"]),
]

MUTANTS += [
    ("i9_01_shared_temporary", "F-I9-01", "upms/objectstore.py",
     [("            tmp = f\".tmp.{staged.unit}.{secrets.token_hex(8)}\"",
       "            tmp = f\".tmp.{staged.unit}.{staged.run_id}\"\n            try:\n                os.unlink(tmp, dir_fd=shard)\n            except FileNotFoundError:\n                pass")],
     ["test_two_publishers_of_one_staged_object"]),
    ("i9_03_frame_not_tenant_bound", "F-I9-03", "upms/db/migrations/0001_canonical.sql",
     [("ALTER TABLE canonical.context_frame ADD FOREIGN KEY (revision_id, tenant_id) REFERENCES canonical.event (revision_id, tenant_id);\n", "")],
     ["test_every_canonical_reference_is_tenant_bound"]),
]

MUTANTS += [
    ("i10_01_internal_resolution_reauthorizes", "F-I10-01", "upms/logged.py",
     [("            if request_id is None:\n                # Internal resolution decides", "            if False:\n                # Internal resolution decides")],
     ["test_i10_01_startup_decides_a_self_revocation_without_reauthorizing"]),
]

MUTANTS += [
    ("d150_startup_contains", "D-150", "upms/logged.py",
     # Only the no-row branch is mutated: an entry with a canonical row still resolves from it (F-B39-01).
     [("        result = self.committer.commit_bound(\n"
       "            binding=binding, operation=entry[\"kind\"], result_scope=entry[\"result_scope\"],\n",
       "        if request_id is None and not handler.preconditions_hold(conn, entry):\n"
       "            self.committer.contained[entry[\"replayable_state\"][\"scope_id\"]] = entry[\"position\"]\n"
       "            return CommitResult(None, \"contained\", {}, False, None)\n"
       "        result = self.committer.commit_bound(\n"
       "            binding=binding, operation=entry[\"kind\"], result_scope=entry[\"result_scope\"],\n")],
     ["test_stale_entry_at_startup_is_voided"]),
]

EQUIVALENT = [
    ("i3_01_validate_first", "F-I3-01", "Validating before looking up the pending entry: since F-I4-01 the committer "
     "itself refuses a request reference held by a pending log entry, so the refusal path conflicts either way; "
     "`i4_01_no_reservation` shows the reservation is what the test discriminates. The reordering is kept as "
     "defence in depth."),
    ("i2_06_copy_entry", "F-I2-06", "Copying the permission entry instead of rebuilding it: `validate` has already "
     "required exactly the keys `who` and `rights`, so the copy and the rebuild are equal."),
]

_FAIL = re.compile(r"^(FAIL|ERROR): (\w+) \(([\w.]+)\)", re.M)
_RAN = re.compile(r"^Ran (\d+) tests?", re.M)


def tree_digest(src: str) -> str:
    """SHA-256 over the code files (``.py``, ``.sql``) of the tree, by relative path."""
    h = hashlib.sha256()
    for dirpath, dirnames, filenames in sorted(os.walk(src)):
        dirnames[:] = sorted(d for d in dirnames if d != "__pycache__")
        for name in sorted(n for n in filenames if n.endswith((".py", ".sql"))):
            path = os.path.join(dirpath, name)
            h.update(os.path.relpath(path, src).encode() + b"\0" + open(path, "rb").read() + b"\0")
    return h.hexdigest()


def run_suite(src: str) -> tuple[bool, int, list[str], str]:
    env = {**os.environ, "PYTHONPATH": f"{src}{os.pathsep}{ROOT}"}
    p = subprocess.run([sys.executable, "-m", "tests"], cwd=ROOT, env=env, capture_output=True,
                       text=True, timeout=900)
    out = p.stdout + p.stderr
    ran = _RAN.search(out)
    failing = sorted({f"{m.group(2)} ({m.group(3).rsplit('.', 1)[0]})" for m in _FAIL.finditer(out)})
    tail = (out.strip().splitlines() or [""])[-1]
    return p.returncode == 0, int(ran.group(1)) if ran else 0, failing, tail


def main(out: str) -> int:
    src = os.path.join(ROOT, "src")
    control_ok, control_count, control_failing, control_tail = run_suite(src)
    if not control_ok:
        print("control run failed:", control_tail, control_failing)
        return 2
    pg = subprocess.run([os.path.join(os.environ.get("UPMS_PG_BIN", ""), "postgres"), "-V"],
                        capture_output=True, text=True).stdout.strip()
    rows, bad = [], 0
    for label, finding, rel, edits, intended in MUTANTS:
        work = tempfile.mkdtemp(prefix="upmsmut")
        edit_digest = hashlib.sha256(repr(edits).encode()).hexdigest()[:12]
        try:
            shutil.copytree(src, os.path.join(work, "src"), ignore=shutil.ignore_patterns("__pycache__"))
            path = os.path.join(work, "src", rel)
            text = open(path).read()
            if any(text.count(a) != 1 for a, _ in edits):
                rows.append((label, finding, rel, edit_digest, intended, [], "anchor not found once", "invalid"))
                bad += 1
                continue
            for a, b in edits:
                text = text.replace(a, b)
            open(path, "w").write(text)
            passed, _count, failing, tail = run_suite(os.path.join(work, "src"))
            names = {f.split(" ")[0] for f in failing}
            if passed:
                outcome = "survived"
            elif names & set(intended):
                outcome = "killed"
            else:
                outcome = "incidental"
            bad += outcome != "killed"
            rows.append((label, finding, rel, edit_digest, intended, failing, tail, outcome))
        finally:
            shutil.rmtree(work, ignore_errors=True)
    with open(out, "w") as f:
        f.write("# Review-repair mutant run\n\n")
        f.write(f"- Time: {datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}\n")
        f.write(f"- Runner: `tests/review_mutants.py` (definitions there)\n")
        f.write(f"- Source code (`src/**/*.py`, `*.sql`) SHA-256: `{tree_digest(src)}`\n")
        f.write(f"- Environment: Python {platform.python_version()}, {pg}, test transport "
                f"{'TCP 127.0.0.1' if os.environ.get('UPMS_PG_TCP') == '1' else 'Unix socket'}\n")
        f.write(f"- Control run: passed, {control_count} tests\n\n")
        f.write("| Mutant | Finding | File | Edits digest | Intended test | Failing tests | Outcome |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n")
        for label, finding, rel, dig, intended, failing, tail, outcome in rows:
            fl = "; ".join(failing) if failing else tail
            f.write(f"| `{label}` | {finding} | `{rel}` | `{dig}` | {', '.join(f'`{i}`' for i in intended)} | {fl} | **{outcome}** |\n")
        f.write("\nEquivalent mutants (cannot be killed):\n\n")
        for label, finding, reason in EQUIVALENT:
            f.write(f"- `{label}` ({finding}): {reason}\n")
    print(f"{len(rows) - bad} killed by their intended test, {bad} not")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
