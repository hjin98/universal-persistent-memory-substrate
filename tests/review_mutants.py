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
from pathlib import Path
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
     [("                if not is_id(d.get(\"referent_ref\")) or not authz.readable(txn.conn, caller, d[\"referent_ref\"]):",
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
     [("\" WHERE s.session_id = %s AND s.principal_id = %s AND s.tenant_id = c.tenant_id\"",
       "\" WHERE s.session_id = %s AND (s.principal_id = %s OR true) AND (s.tenant_id = c.tenant_id OR true)\"")],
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
     [("    txn._committer.require_local(txn.conn, principal=caller.principal, session=caller.session_id)\n"
       "    if caller.session_id is not None and txn.conn.execute(",
       "    if caller.session_id is not None and txn.conn.execute(")],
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

# Increment 5 (optional backup; D4 0.48 §14.5, §14.4 step 1, §15). Each mutant breaks one claimed rule;
# the r5_ mutants each undo one repair of Astra's review (F-I5B-01 to F-I5B-12).
MUTANTS += [
    ("b5_delete_old_before_current", "D4 §14.5 step 4", "upms/backup.py",
     [("            self.hook(\"archive.after_move\")\n            self._transition(c, \"current\"",
       "            self.hook(\"archive.after_move\")\n"
       "            for old in [o for o in self.copies(tid) if o[\"state\"] == \"current\"]:\n"
       "                target.delete(old[\"name\"])\n"
       "            self._transition(c, \"current\"")],
     ["test_old_copy_deleted_only_after_new_current_record"]),
    ("b5_move_over_a_name", "F-D442-04", "upms/backup.py",
     [("        os.link(os.path.join(self.path, src_name), os.path.join(self.path, dst_name))",
       "        os.replace(os.path.join(self.path, src_name), os.path.join(self.path, dst_name))\n"
       "        open(os.path.join(self.path, src_name), 'wb').close()")],
     ["test_no_name_is_written_over"]),
    ("b5_unverified_current", "D4 §14.5 step 2", "upms/backup.py",
     [("            if not target.verify(first, built.size, built.sha256):",
       "            if False and not target.verify(first, built.size, built.sha256):")],
     ["test_verification_failure_is_never_current", "test_corrupted_upload_fails_verification"]),
    ("b5_no_signature_check", "D4 §14.4 step 1", "upms/archive.py",
     [("        Ed25519PublicKey.from_public_bytes(bytes.fromhex(kit.signing_public_key)).verify(\n"
       "            sig, _sign_message(archive_id, h.digest()))",
       "        pass")],
     ["test_b_kit_with_another_signing_key", "test_c_one_flipped_ciphertext_byte"]),
    ("b5_no_digest_check", "D4 §14.4 step 1, §14.5 discovery", "upms/archive.py",
     [("        if _sha256_file(os.path.join(root, name)) != digest:",
       "        if False and _sha256_file(os.path.join(root, name)) != digest:")],
     ["test_d_part_digest_differs_in_a_resigned_archive", "test_discovery_rejects_a_bad_digest_and_offers_the_older"]),
    ("b5_no_instance_check", "D4 §14.4 step 1", "upms/archive.py",
     [("            or manifest.get(\"instance\") != kit.instance:", ":")],
     ["test_e_manifest_instance_differs_from_kit"]),
    ("b5_prefix_does_not_wait", "SC-D443-01", "upms/archive.py",
     [("        if clock() >= end:\n            return p, undecided", "        if True:\n            return p, undecided")],
     ["test_decision_arriving_while_waiting_extends_the_prefix"]),
    ("b5_missing_payload_skipped", "D4 §14.5 step 2", "upms/archive.py",
     [("                raise UpmsError(\"archive_failed\", reason=\"incomplete\", part=\"payloads\") from None",
       "                continue")],
     ["test_missing_payload_fails_the_build_and_publishes_nothing"]),
    ("b5_waits_for_absent_offsite", "D4 §14.2, BK-9", "upms/recovery_log.py",
     [("            if self.offsite is None:\n                self._offsite_head = self._head  # one copy: local durability completes it\n", ""),
      ("            if self.offsite is None:\n                self._offsite_head = self._head\n                return\n", "")],
     ["test_nothing_waits_for_an_offsite_copy"]),
    ("b5_dated_keeps_everything", "D4 §14.5 copy policy", "upms/backup.py",
     [("        keep = 1 if cfg_target[\"policy\"] == \"single\" else cfg_target[\"keep_latest\"]",
       "        keep = 1 if cfg_target[\"policy\"] == \"single\" else 10 ** 6")],
     ["test_dated_keeps_the_latest_three"]),
    ("b5_closure_always_closed", "F-D444-02", "upms/archive.py",
     [("    closure = {\"closure\": \"undecided\", \"positions\": undecided} if undecided else {\"closure\": \"closed\"}",
       "    closure = {\"closure\": \"closed\"}")],
     ["test_undecided_build_records_its_closure"]),
    ("b5_kit_kept_by_upms", "D4 §15, BK-8", "upms/backup.py",
     [("    return KitOffer(kit, confirmation_code(kit))",
       "    kms.put_secret(\"archive/kit\", kit.dumps().encode())\n    return KitOffer(kit, confirmation_code(kit))")],
     ["test_kit_round_trip_and_no_private_key_stored"]),
    ("b5_declared_counts_off_machine", "core 6.29 §12.7", "upms/backup.py",
     [("    off = newest[\"remote\"]\n", "    off = newest[\"remote\"] or newest[\"declared_off_machine\"]\n")],
     ["test_local_and_declared_targets_are_not_verified_off_machine", "test_06_declared_only_is_unknown_to_upms"]),
    ("b5_remote_copy_not_provider_held", "D4 §14.5 inventory", "upms/backup.py",
     [("            if target.remote:\n                self._transition(c, \"provider_held\",",
       "            if False:\n                self._transition(c, \"provider_held\",")],
     ["test_single_on_remote_keeps_the_replaced_copy_provider_held"]),
    ("b5_abandoned_copy_not_deleted", "D4 §14.5 crash safety", "upms/backup.py",
     [("            if who == \"ours\":\n                target.delete(n)\n",
       "            if who == \"ours\":\n                pass\n")],
     ["test_first_publication_crashes_leave_nothing_current", "test_seeded_single_target_survives_every_crash_point"]),
    ("r5_01_alias_accepted", "F-I5B-01", "upms/backup.py",
     [("        if len({place_of(t) for t in targets}) != len(targets):    # rclone types are checked at run time\n",
       "        if False:\n")],
     ["test_01_aliased_targets_are_refused_by_configuration"]),
    ("r5_01_no_runtime_alias_check", "F-I5B-01", "upms/backup.py",
     [("            if alias:\n", "            if False:\n")],
     ["test_01_an_alias_that_reached_the_configuration_never_deletes_the_other_copy"]),
    # Since F-I5U-02 the file lock and the advisory lock each serialize writers on one host and
    # mask each other there, so the mutant removes both.
    ("r5_02_no_archive_lock", "F-I5B-02", "upms/backup.py",
     [("            fcntl.flock(held, fcntl.LOCK_EX)\n", ""),
      ("                lock.execute(\"SELECT pg_advisory_lock(%s)\", (_lock_key(self.tenant_id),))", "                pass")],
     ["test_02_two_runs_are_serialized_by_the_archive_lock"]),
    ("r5_03_plain_key_part_in_staging", "F-I5B-03", "upms/archive.py",
     [("    _write_file(os.path.join(parts, KEYS_PART), sealed_keys)",
       "    _write_file(os.path.join(parts, KEYS_PART), sealed_keys)\n"
       "    _write_file(os.path.join(workdir, \"keys.json\"), keys)")],
     ["test_03_staging_never_holds_an_unwrapped_key"]),
    ("r5_04_activation_unconfirmed", "F-I5B-04", "upms/backup.py",
     [("        if typed_code.strip().lower() != self.code:\n", "        if False:\n")],
     ["test_04_an_offered_kit_is_not_in_force_until_confirmed"]),
    ("r5_05_failed_copies_not_retried", "F-I5B-05", "upms/backup.py",
     [("            if c[\"state\"] in STAGING_STATES or (c[\"state\"] == \"failed\" and c[\"may_exist\"]):",
       "            if c[\"state\"] in STAGING_STATES:")],
     ["test_05_a_failed_direct_upload_is_cleaned_up_or_kept_listed"]),
    ("r5_05_remote_removal_not_held", "F-I5B-05", "upms/backup.py",
     [("        if target.remote and claimed:", "        if False:")],
     ["test_05_an_interrupted_remote_copy_becomes_provider_held", "test_05_a_failed_direct_upload_is_cleaned_up_or_kept_listed"]),
    ("r5_06_loss_from_publication_time", "F-I5B-06", "upms/backup.py",
     [("            return {\"name\": r[0], \"cut\": r[1], \"cut_at\": r[7].isoformat(), \"closure\": r[5]}",
       "            return {\"name\": r[0], \"cut\": r[1], \"cut_at\": (r[3] or r[7]).isoformat(), \"closure\": r[5]}")],
     ["test_06_loss_is_measured_from_the_cut_and_only_surviving_copies_count"]),
    ("r5_06_history_counts_as_protection", "F-I5B-06", "upms/backup.py",
     [("        current = [] if rebound else sorted((r for r in rows if r[2] == \"current\"), key=lambda r: r[7])",
       "        current = [] if rebound else sorted((r for r in rows if r[3] is not None), key=lambda r: r[7])")],
     ["test_06_loss_is_measured_from_the_cut_and_only_surviving_copies_count"]),
    ("r5_07_recovery_before_admission", "F-I5B-07", "upms/backup.py",
     [("        self.admission.require(archive.staging_estimate(self._conn(), self.tenant_id,\n"
       "                                                        os.path.getsize(self.ops.log.local.path)))\n",
       "")],
     ["test_07_reserve_after_an_interrupted_run_changes_no_record",
      "test_r06_the_attempt_is_admitted_whole_before_it_starts"]),
    ("r5_08_no_build_deadline", "F-I5B-08", "upms/archive.py",
     [("    if clock() >= deadline:\n        raise UpmsError(\"archive_failed\", reason=\"incomplete\", detail=\"pin_deadline\")",
       "    pass")],
     ["test_08_a_build_stops_before_its_pin_lapses"]),
    ("r5_08_pin_cut_before_snapshot", "F-I5B-08", "upms/archive.py",
     [("        meta.execute(\"UPDATE upms_meta.archive_pin SET cut = %s WHERE archive_id = %s\", (cut, archive_id))\n", "")],
     ["test_08_the_pin_records_the_snapshot_cut"]),
    ("r5_09_loose_closure", "F-I5B-09", "upms/backup.py",
     [("    if c == {\"closure\": \"closed\"} or c == {\"closure\": \"unknown\"}:\n        return dict(c)",
       "    if isinstance(c, dict) and c.get(\"closure\") in (\"closed\", \"unknown\", \"undecided\"):\n        return dict(c)")],
     ["test_09_closure_shapes_and_immutable_copy_fields"]),
    ("r5_09_mutable_copy_fields", "F-I5B-09", "upms/backup.py",
     [("            if not same:\n                raise UpmsError(\"plan_invalid\", reason=\"archive_copy_identity\")",
       "            pass")],
     ["test_09_closure_shapes_and_immutable_copy_fields"]),
    ("r5_10_name_date_aborts", "F-I5B-10", "upms/archive.py",
     [("    except ValueError:\n        return None", "    except OverflowError:\n        return None")],
     ["test_10_an_impossible_date_does_not_stop_discovery"]),
    ("r5_11_no_payload_set", "F-I5B-11", "upms/archive.py",
     [("        raise UpmsError(\"archive_failed\", reason=\"verification_failed\", part=\"payloads\")\n    v = Validated(",
       "        pass\n    v = Validated(")],
     ["test_11_a_missing_payload_member_is_refused"]),
    ("r5_12_decryption_not_checked", "F-I5B-12", "upms/archive.py",
     [("    report[\"ok\"] = (report[\"row_counts_match\"] and bad == 0 and undecryptable == 0",
       "    report[\"ok\"] = (report[\"row_counts_match\"] and bad == 0")],
     ["test_12_a_wrong_scope_key_fails_the_test_restore",
      "test_r12_an_unopenable_payload_alone_fails_the_test_restore"]),
]

# Second review of increment 5 (SC-I5R-01, F-I5R-01 to F-I5R-10): each s5_ mutant undoes one repair.
MUTANTS += [
    ("s5_sc_shared_folder_accepted", "SC-I5R-01", "upms/backup.py",
     [("                if foreign:\n", "                if False:\n")],
     ["test_sc_a_shared_remote_folder_is_refused"]),
    ("s5_01_claim_kept_after_collision", "F-I5R-01", "upms/backup.py",
     [("                    self._transition(c, \"verified\", may_exist=True, claimed=[first])  # the final is not ours\n", "")],
     ["test_r01_a_taken_final_name_survives_failed_cleanup_and_recovery"]),
    ("s5_01_taken_name_claimed", "F-I5R-01", "upms/backup.py",
     [("        refused = \"name_exists\" if first in present or name in present else None\n",
       "        refused = None\n")],
     ["test_r01_a_name_taken_before_the_run_is_not_claimed"]),
    ("s5_02_due_targets_only", "F-I5R-02", "upms/backup.py",
     [("        relevant = {x[\"target_id\"] for x in cfg[\"targets\"]} | {c[\"target_id\"] for c in held}\n",
       "        relevant = {x[\"target_id\"] for x in cfg[\"targets\"]}\n")],
     ["test_r02_a_stale_alias_row_never_deletes_another_targets_copy",
      "test_r02_a_historical_target_still_holds_its_place"]),
    ("s5_02_rclone_local_not_resolved", "F-I5R-02", "upms/backup.py",
     [("        if kind != \"local\":\n", "        if True:\n")],
     ["test_r02_an_rclone_local_remote_aliases_a_local_target"]),
    ("s5_03_direct_name_unclaimed", "F-I5R-03", "upms/backup.py",
     [("        bid = self.record(**common, state=\"staged\", prior_state=None, may_exist=True, claimed=[first])",
       "        bid = self.record(**common, state=\"staged\", prior_state=None, may_exist=True,"
       " claimed=[] if direct else [first])")],
     ["test_r03_an_interrupted_direct_upload_is_reconciled"]),
    ("s5_04_attempt_from_state", "F-I5R-04", "upms/backup.py",
     [("        attempts = [r for r in rows if r[8] is not None]\n        last_attempt = max(attempts, key=lambda r: r[9], default=None)\n"
       "        last_outcome = last_attempt[8] if last_attempt is not None else None\n",
       "        attempts = [r for r in rows if r[2] == \"failed\" or r[3] is not None]\n"
       "        last_attempt = max(attempts, key=lambda r: r[4], default=None)\n"
       "        last_outcome = None if last_attempt is None else (\"failed\" if last_attempt[2] == \"failed\" else \"succeeded\")\n")],
     ["test_r04_effective_and_last_attempt"]),
    ("s5_04_effective_from_history", "F-I5R-04", "upms/backup.py",
     [("            \"configured\": True, \"effective\": bool(current),     # a surviving copy, now",
       "            \"configured\": True, \"effective\": last_success is not None,")],
     ["test_r04_effective_and_last_attempt"]),
    ("s5_05_cut_time_after_snapshot", "F-I5R-05", "upms/archive.py",
     [("        hook(\"archive.after_export\")\n", "        hook(\"archive.after_export\")\n"
       "        cut_at = meta.execute(\"SELECT clock_timestamp()\").fetchone()[0]\n")],
     ["test_r05_a_commit_after_the_export_is_after_the_boundary"]),
    ("s5_06_no_write_checks", "F-I5R-06", "upms/archive.py",
     [("            admission.require(len(data))\n", "")],
     ["test_r06_reserve_breached_mid_build", "test_r06_no_payload_is_written_after_the_space_is_gone"]),
    ("s5_07_pin_by_expiry", "F-I5R-07", "upms/archive.py",
     [("        \"SELECT EXISTS (SELECT 1 FROM upms_meta.archive_pin p JOIN pg_locks l\"\n"
       "        \" ON l.locktype = 'advisory' AND l.granted AND l.objsubid = 1\"\n"
       "        \" AND ((l.classid::bigint << 32) | l.objid::bigint) = p.lock_key\"\n"
       "        \" WHERE p.tenant_id = %s)\", (tenant_id,)).fetchone()[0]",
       "        \"SELECT EXISTS (SELECT 1 FROM upms_meta.archive_pin p WHERE p.tenant_id = %s\"\n"
       "        \" AND p.expires_at > clock_timestamp())\", (tenant_id,)).fetchone()[0]")],
     ["test_r07_the_pin_holds_past_its_deadline_while_the_build_runs"]),
    ("s5_08_no_manifest_schema", "F-I5R-08", "upms/archive.py",
     [("        raise UpmsError(\"archive_identity_mismatch\")\n    check_manifest(manifest)\n",
       "        raise UpmsError(\"archive_identity_mismatch\")\n")],
     ["test_r08_a_malformed_manifest_is_isolated"]),
    ("s5_09_no_snapshot_check", "F-I5R-09", "upms/archive.py",
     [("    if snapshot_payload_units(pg_bin, os.path.join(root, \"db/canonical.dump\")) != sorted(units):\n",
       "    if False:\n")],
     ["test_r09_a_consistently_omitted_payload_is_refused"]),
    ("s5_10_sealed_records_not_checked", "F-I5R-10", "upms/archive.py",
     [("                crypto.open_sealed(unit_key(rid), tenant, rid, \"result\", bytes(sealed))\n",
       "                pass\n")],
     ["test_r10_sealed_result_records_open"]),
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


def run_suite(src: str, modules: tuple[str, ...] = ()) -> tuple[bool, int, list[str], str]:
    env = {**os.environ, "PYTHONPATH": f"{src}{os.pathsep}{ROOT}"}
    p = subprocess.run([sys.executable, "-m", "tests", *modules], cwd=ROOT, env=env, capture_output=True,
                       text=True, timeout=900)
    out = p.stdout + p.stderr
    ran = _RAN.search(out)
    failing = sorted({f"{m.group(2)} ({m.group(3).rsplit('.', 1)[0]})" for m in _FAIL.finditer(out)})
    tail = (out.strip().splitlines() or [""])[-1]
    return p.returncode == 0, int(ran.group(1)) if ran else 0, failing, tail


# Third review of increment 5 (SC-I5S-01, F-I5S-01 to F-I5S-05): each t5_ mutant undoes one repair.
MUTANTS += [
    ("t5_sc_cleanup_before_build", "SC-I5S-01", "upms/backup.py",
     [("        checked = self._preflight(cfg, due, config)\n        self._clear_staging()\n",
       "        checked = self._preflight(cfg, due, config)\n"
       "        for t_, tgt_, _ in checked:\n            if tgt_ is not None:\n                self.recover(t_, tgt_)\n"
       "        self._clear_staging()\n")],
     ["test_07_reserve_after_an_interrupted_run_changes_no_record",
      "test_sc_a_reserve_refusal_during_the_build_changes_no_record"]),
    ("t5_01_claim_is_ownership", "F-I5S-01", "upms/backup.py",
     [("            if who == \"ours\":\n", "            if True:\n")],
     ["test_01_a_name_taken_after_its_claim_survives_a_crash_local",
      "test_01_a_name_taken_after_its_claim_survives_a_crash_remote",
      "test_01_a_name_too_short_to_prove_is_kept_and_reported"]),
    ("t5_01_short_counts_as_ours", "F-I5S-01", "upms/archive.py",
     [("        return \"unknown\" if MAGIC.startswith(head) else \"other\"",
       "        return \"ours\" if MAGIC.startswith(head) else \"other\"")],
     ["test_01_a_name_too_short_to_prove_is_kept_and_reported"]),
    ("t5_02_rebinding_accepted", "F-I5S-02", "upms/backup.py",
     [("            raise UpmsError(\"plan_invalid\", reason=\"target_rebound\")", "            pass")],
     ["test_02_configuration_refuses_rebinding_a_target"]),
    ("t5_02_rebound_target_runs", "F-I5S-02", "upms/backup.py",
     [("            if len(bindings.get(tid, set())) != 1 or len(places.get(tid, set())) != 1:\n"
       "                out.append((t, None, \"target_rebound\"))\n"
       "                continue\n            (place,) = places[tid]\n",
       "            place = physical_place(t, dump)\n")],
     ["test_02_a_rebinding_written_past_validation_is_refused"]),
    ("t5_02_rebound_still_effective", "F-I5S-02", "upms/backup.py",
     [("        rebound = len(bindings.get(t[\"target_id\"], set())) > 1\n", "        rebound = False\n")],
     ["test_02_a_rebinding_written_past_validation_is_refused"]),
    ("t5_03_paths_not_inodes", "F-I5S-03", "upms/backup.py",
     [("    return (\"inode\", st.st_dev, st.st_ino)", "    return (\"dir\", path)")],
     ["test_03_a_historical_bind_mount_alias_is_refused"]),
    ("t5_03_provider_type_ignored", "F-I5S-03", "upms/backup.py",
     [("                    alias |= p[0] == \"unresolved\" or (place[0] == \"remote\" and p[0] == \"remote\" and p[1] == place[1])\n",
       "                    alias |= p[0] == \"unresolved\"\n")],
     ["test_03_two_remotes_of_one_provider_type_are_refused"]),
    ("t5_04_local_publish_unadmitted", "F-I5S-04", "upms/backup.py",
     [("        if refused is None and store is not None:", "        if False:")],
     ["test_04_local_publication_inside_the_allocation_is_admitted"]),
    ("t5_05_pin_session_unchecked", "F-I5S-05", "upms/archive.py",
     [("        if not held:\n            raise UpmsError(\"archive_failed\", reason=\"incomplete\", detail=\"pin_lost\")",
       "        if False:\n            raise UpmsError(\"archive_failed\", reason=\"incomplete\", detail=\"pin_lost\")")],
     ["test_05_a_build_stops_when_its_pin_session_is_lost"]),
]

# Fourth review of increment 5 (F-I5T-01 to F-I5T-06): each u5_ mutant undoes one repair.
MUTANTS += [
    ("u5_01_local_folder_not_exclusive", "F-I5T-01", "upms/backup.py",
     [("                foreign = [n for n in tgt.names() if not own.fullmatch(n)]\n",
       "                foreign = [n for n in tgt.names() if tgt.remote and not own.fullmatch(n)]\n")],
     ["test_t01_a_local_folder_holding_a_foreign_name_is_refused"]),
    ("u5_02_unrecognized_counts_as_absent", "F-I5T-02", "upms/backup.py",
     [("            else:\n                unproven.append(n)\n",
       "            elif who == \"unknown\":\n                unproven.append(n)\n")],
     ["test_t02_a_copy_with_a_damaged_header_is_kept_and_reported"]),
    ("u5_03_unresolved_holder_ignored_for_local", "F-I5T-03", "upms/backup.py",
     [("                    alias |= p[0] == \"unresolved\" or (place[0] == \"remote\" and p[0] == \"remote\" and p[1] == place[1])\n",
       "                    alias |= place[0] == \"remote\" and (p[0] == \"unresolved\" or (p[0] == \"remote\" and p[1] == place[1]))\n")],
     ["test_t03_an_unresolved_historical_remote_refuses_a_local_target"]),
    ("u5_03_alias_not_followed", "F-I5T-03", "upms/backup.py",
     [("    if kind == \"alias\":\n", "    if False:\n")],
     ["test_t03_an_alias_remote_and_a_local_target_on_one_directory_are_refused"]),
    ("u5_03_wrapper_accepted", "F-I5T-03", "upms/backup.py",
     [("    if kind is None or kind in WRAPPER_BACKENDS:\n", "    if kind is None:\n")],
     ["test_t03_a_wrapper_remote_is_refused"]),
    ("u5_04_rebinding_by_place_only", "F-I5T-04", "upms/backup.py",
     [("            if len(bindings.get(tid, set())) != 1 or len(places.get(tid, set())) != 1:\n",
       "            if len(places.get(tid, set())) != 1:\n")],
     ["test_t04_a_class_change_past_validation_is_refused"]),
    ("u5_05_host_volume_unadmitted", "F-I5T-05", "upms/backup.py",
     [("                elif self._on_host_volume(store):\n", "                elif False:\n")],
     ["test_t05_a_local_target_on_the_host_volume_is_admitted"]),
    ("u5_05_rclone_local_unadmitted", "F-I5T-05", "upms/backup.py",
     [("                tgt.storage_dir = storage_dir(t, dump)\n", "")],
     ["test_t05_an_rclone_local_target_inside_the_allocation_is_admitted"]),
    ("u5_06_no_check_before_keys", "F-I5T-06", "upms/archive.py",
     [("        # after the deadline or once the pin is lost (F-I5T-06).\n        _check_deadline(clock, deadline, meta, pin_key)\n",
       "        # after the deadline or once the pin is lost (F-I5T-06).\n")],
     ["test_t06_a_pin_lost_during_the_last_payload_stops_before_key_export"]),
    ("v5_01_relative_local_resolved", "F-I5U-01", "upms/backup.py",
     [('    return ("local", None, path) if os.path.isabs(path) else None\n',
       '    return ("local", None, path)\n')],
     ["test_u01_a_relative_path_through_an_alias_is_unresolved"]),
    ("v5_01_empty_root_made_absolute", "F-I5U-01", "upms/backup.py",
     [("    if not a:\n        return b\n", "")],
     ["test_u01_a_relative_path_through_an_alias_is_unresolved"]),
    ("v5_02_lock_by_session_only", "F-I5U-02", "upms/backup.py",
     [("            fcntl.flock(held, fcntl.LOCK_EX)\n", "")],
     ["test_u02_a_lost_lock_session_does_not_let_a_second_writer_in"]),
    ("v5_03_label_is_off_machine", "F-I5U-03", "upms/backup.py",
     [('    return t["class"] == "remote" and physical_place(t, rclone_dump)[0] == "remote"\n',
       '    return t["class"] == "remote"\n')],
     ["test_u03_a_local_backed_remote_is_not_off_machine"]),
    ("v5_04_verify_downloads", "F-I5U-04", "upms/backup.py",
     [("        return self._stream_sha256(name, size) == sha256\n",
       "        import tempfile\n        with tempfile.TemporaryDirectory() as d:\n"
       "            dest = os.path.join(d, \"copy\")\n            self.fetch(name, dest)\n"
       "            return _sha256(dest) == sha256\n")],
     ["test_u04_verification_without_a_provider_hash_writes_nothing_locally"]),
    ("v5_04_stream_not_timed", "F-I5U-04", "upms/backup.py",
     [("        timer.start()\n", "")],
     ["test_u04_a_stalled_verification_stream_is_killed_and_unverified"]),
    ("v5_05_no_check_before_step_5", "F-I5U-05", "upms/archive.py",
     [("    # Step 5: configuration and instance identity.\n    _check_deadline(clock, deadline, meta, pin_key)\n",
       "    # Step 5: configuration and instance identity.\n")],
     ["test_u05_a_pin_lost_during_the_log_write_stops_before_step_5"]),
    # The test loses the pin during the key export, so it shows only that the key part is then
    # never written; it does not observe the configuration read, nor isolate either check
    # (F-I5V-04). The mutant removes both checks and claims no more than that.
    ("v5_05_no_checks_after_key_export", "F-I5U-05", "upms/archive.py",
     [("        # Step 5's configuration is read at the same snapshot.\n        _check_deadline(clock, deadline, meta, pin_key)\n",
       "        # Step 5's configuration is read at the same snapshot.\n"),
      ("    sealed_keys = _encrypt_bytes(keys, recovery_public_key)\n    _check_deadline(clock, deadline, meta, pin_key)\n",
       "    sealed_keys = _encrypt_bytes(keys, recovery_public_key)\n")],
     ["test_u05_a_pin_lost_during_key_export_stops_before_the_key_part"]),
    # Sixth review (F-I5V-01, F-I5V-02).
    ("v6_01_dotted_chain_resolved", "F-I5V-01", "upms/backup.py",
     [("    if dump is None or depth > 8 or remote not in dump or _dotted(path):\n",
       "    if dump is None or depth > 8 or remote not in dump:\n")],
     ["test_v01_a_dotted_alias_root_is_unresolved_and_refused"]),
    ("v6_01_dotted_plain_alias_resolved", "F-I5V-01", "upms/backup.py",
     [("        return None if _dotted(joined) else _local(joined)\n", "        return _local(joined)\n")],
     ["test_v01_a_dotted_alias_root_is_unresolved_and_refused"]),
    ("v6_02_place_not_recorded", "F-I5V-02", "upms/backup.py",
     [("        away = [r for r in current if t[\"class\"] == \"remote\" and r[11]]\n",
       "        away = [r for r in current if t[\"class\"] == \"remote\"]\n")],
     ["test_v02_a_copy_written_here_is_not_promoted_by_a_changed_configuration"]),
    ("v6_02_no_rebind_check", "F-I5V-02", "upms/backup.py",
     [("            if any(c[\"target_id\"] == tid and c[\"off_machine\"] != away for c in held):\n",
       "            if False:\n")],
     ["test_v02_a_copy_written_here_is_not_promoted_by_a_changed_configuration",
      "test_v02_a_copy_recorded_off_machine_keeps_its_place"]),
]

# Sixth review of increment 5 (F-I5W-01, F-I5W-02): each w7_ mutant undoes one repair.
MUTANTS += [
    ("w7_01_configuration_not_copied", "F-I5W-01", "upms/backup.py",
     [("        config, scratch = _snapshot_config(self.rclone_config, self.tenant_id)\n",
       "        config, scratch = self.rclone_config, None\n")],
     ["test_w01_a_configuration_changed_during_the_build_does_not_move_the_destination"]),
    ("w7_02_empty_attempt_is_evidence", "F-I5W-02", "upms/backup.py",
     [("        held = [c for c in self.copies() if c[\"may_exist\"]]\n",
       "        held = [c for c in self.copies() if c[\"state\"] not in (\"failed\", \"replaced\", \"removed\","
       " \"expired_by_provider_policy\", \"attested_destroyed\") or c[\"may_exist\"]]\n")],
     ["test_w02_an_interrupted_empty_attempt_does_not_block_an_unchanged_target"]),
    ("w7_02_empty_attempt_cleaned_on_target", "F-I5W-02", "upms/backup.py",
     [("            if c[\"state\"] in STAGING_STATES and not c[\"may_exist\"] and not c[\"claimed\"]:\n",
       "            if False:\n")],
     ["test_w02_an_interrupted_empty_attempt_does_not_block_an_unchanged_target"]),
]

# Seventh review of increment 5 (F-I5X-01 to F-I5X-04): each x8_ mutant undoes one repair.
MUTANTS += [
    ("x8_01_rejected_falls_back", "F-I5X-01", "upms/backup.py",
     [("    if chunks is None:\n        return None, None\n",
       "    if chunks is None:\n        return config, None\n")],
     ["test_x01_a_configuration_rejected_at_the_copy_stays_rejected"]),
    ("x8_01_missing_falls_back", "F-I5X-01", "upms/backup.py",
     [("        return None, None                       # missing or unreadable: no configuration\n",
       "        return config, None\n")],
     ["test_x01_a_configuration_rejected_at_the_copy_stays_rejected"]),
    ("x8_02_short_write_unchecked", "F-I5X-02", "upms/backup.py",
     [("            rest = memoryview(data)\n            while rest:\n                n = os.write(out, rest)\n"
       "                if n <= 0:\n                    raise OSError(\"short write\")\n                rest = rest[n:]\n",
       "            os.write(out, data)\n")],
     ["test_x02_a_short_write_is_resumed_and_a_failed_write_gives_no_copy"]),
    ("x8_03_no_cleanup_before_handover", "F-I5X-03", "upms/backup.py",
     [("        if not handed_over:\n", "        if False:\n")],
     ["test_x03_a_failed_copy_leaves_nothing_and_the_next_run_sweeps"]),
    ("x8_03_no_sweep", "F-I5X-03", "upms/backup.py",
     [("        _sweep_snapshots(self.rclone_config, self.tenant_id)\n", "")],
     ["test_x03_a_failed_copy_leaves_nothing_and_the_next_run_sweeps"]),
    ("x8_04_open_waits", "F-I5X-04", "upms/backup.py",
     [("os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY", "os.O_RDONLY | os.O_NOFOLLOW | os.O_NOCTTY")],
     ["test_x04_a_fifo_configuration_does_not_hold_the_run"]),
    ("y9_01_close_escapes", "F-I5Y-01", "upms/backup.py",
     [("        try:\n            os.close(fd)                        # not retried (close(2)); a failed close rejects\n        except OSError:\n            chunks = None\n",
       "        os.close(fd)\n")],
     ["test_y01_a_failed_close_of_the_original_gives_no_configuration"]),
]

# Increment 6a: credential replacement on restore (D4 0.51 §14.7; evidence 1.53 BK-11's mutants).
MUTANTS += [
    ("c6a_server_key_exported", "BK-11 mutant 1", "upms/archive.py",
     [('"archive_signing_key": signing_private.hex()}, sort_keys=True)',
       '"archive_signing_key": signing_private.hex(),\n                       "server_key": kms.get_secret("upms/server_key").hex()},'
       ' sort_keys=True)')],
     ["test_the_archive_holds_p_undecided_and_never_the_server_key"]),
    ("c6a_old_hash_kept", "BK-11 mutant 2", "upms/credentials.py",
     [("            admin_conn.execute(\"UPDATE canonical.principal SET credential_hmac = %s WHERE principal_id = %s\",\n"
       "                               (bootstrap.credential_hmac(key, issued[p]), pid))\n",
       "            pass\n")],
     ["test_a_archive_alone_replaces_every_credential_under_containment",
      "test_b_proven_restore_keeps_the_session_for_a_transmitter_with_its_new_secret"]),
    ("c6a_owner_only", "BK-11 mutant 3", "upms/credentials.py",
     [("        for p, pid in by_place.items():\n            admin_conn.execute(",
       "        for p, pid in by_place.items():\n            if p != OWNER:\n                continue\n            admin_conn.execute(")],
     ["test_a_archive_alone_replaces_every_credential_under_containment",
      "test_b_proven_restore_keeps_the_session_for_a_transmitter_with_its_new_secret"]),
    ("c6a_renamed_during_load", "BK-11 mutant 4", "upms/credentials.py",
     [("        _write_secret(pending_name(places.path(p), restore_id), secret)\n",
       "        _write_secret(pending_name(places.path(p), restore_id), secret)\n"
       "        os.replace(pending_name(places.path(p), restore_id), places.path(p))\n")],
     ["test_c_an_interrupted_load_replaces_nothing_and_the_next_restore_removes_its_files",
      "test_c_an_interrupted_instance_authenticates_nothing"]),
    ("c6a_startup_authenticates_first", "BK-11 mutant 5", "upms/credentials.py",
     [("        if restore is not None:\n            complete_renames(",
       "        self._ready.set()\n        if restore is not None:\n            complete_renames(")],
     ["test_d_startup_completes_the_renames_before_it_authenticates"]),
    ("c6a_hash_in_record", "BK-11 mutant 6", "upms/restore.py",
     [('                "credentials_replaced": replaced}',
       '                "credentials_replaced": {**replaced, "hashes": [bytes(h).hex() for (h,) in committer._connection()'
       '.execute("SELECT credential_hmac FROM canonical.principal")]}}'),
      ("    return isinstance(v, dict) and set(v) == {\"at\", \"principals\"} and",
       "    return isinstance(v, dict) and set(v) >= {\"at\", \"principals\"} and")],
     ["test_a_archive_alone_replaces_every_credential_under_containment"]),
    ("c6a_owner_not_reauthenticated", "§14.7 What it establishes", "upms/restore.py",
     [("    principal = auth.authenticate(credential)\n    with psycopg.connect(conninfo, autocommit=True) as c:\n"
       "        if authz.authenticate(c, key, credential) != principal:\n            raise UpmsError(\"unauthenticated\")\n",
       "    with psycopg.connect(conninfo, autocommit=True) as c:\n        principal = _tenant_owner(c, tenant_id)\n")],
     ["test_a_archive_alone_replaces_every_credential_under_containment"]),
    ("c6a_stale_pending_kept", "§14.7 Where the secrets go", "upms/credentials.py",
     [("            os.unlink(f)\n            removed.append(f)\n", "            removed.append(f)\n")],
     ["test_c_an_interrupted_load_replaces_nothing_and_the_next_restore_removes_its_files"]),
    ("c6a_interrupted_load_authenticates", "§14.7 Where the secrets go", "upms/credentials.py",
     [('        if restore is not None and restore[1] == "loading":\n            return                      # never ready: the load did not complete\n',
       "")],
     ["test_c_an_interrupted_instance_authenticates_nothing"]),
    # F-R6A6A-01: both bindings removed (each alone refuses a mispaired gate, so they are redundant).
    ("c6a_gate_not_bound", "F-R6A6A-01", "upms/restore.py",
     [("    if not auth.holds(key):\n        raise UpmsError(\"unauthenticated\")\n", ""),
      ("        if authz.authenticate(c, key, credential) != principal:\n            raise UpmsError(\"unauthenticated\")\n", "")],
     ["test_owner_commands_refuse_another_instances_gate_and_credential"]),
    # F-R6AR-01: the acknowledgment's lookup provisions a missing store; store failures escape.
    ("c6a_lookup_creates_the_store", "F-R6AR-01", "upms/restore.py",
     [("kms=crypto.LocalKeyStore(Places(data_dir).keys, create=False)", "kms=crypto.LocalKeyStore(Places(data_dir).keys)")],
     ["test_owner_commands_refuse_a_failing_target_store_and_change_nothing"]),
    ("c6a_store_failure_escapes", "F-R6AR-01", "upms/crypto.py",
     [("        except (OSError, ValueError, RecursionError):\n", "        except KmsUnavailable:\n")],
     ["test_owner_commands_refuse_a_failing_target_store_and_change_nothing"]),
    # F-R6AS-01: decoding outside the normalization.
    ("c6a_key_decode_escapes", "F-R6AS-01", "upms/crypto.py",
     [("            return bytes.fromhex(v)\n        except (OSError, ValueError, RecursionError):\n",
       "        except (OSError, ValueError, RecursionError):\n"),
      ("            raise KmsUnavailable(name) from None\n\n    def export_scope_keys",
       "            raise KmsUnavailable(name) from None\n        return bytes.fromhex(v)\n\n    def export_scope_keys")],
     ["test_owner_commands_refuse_a_failing_target_store_and_change_nothing"]),
    ("c6a_nesting_escapes", "F-R6AT-01", "upms/crypto.py",
     [("        except (OSError, ValueError, RecursionError):\n", "        except (OSError, ValueError):\n")],
     ["test_owner_commands_refuse_a_failing_target_store_and_change_nothing"]),
]

# Increment 7: scope-key rotation and destruction (D4 0.51 §15, R11; readings I-61 to I-66).
MUTANTS += [
    ("c7_not_rewrapped", "I-62 rewrap", "upms/keys.py",
     [('            conn.execute("UPDATE canonical.key_inventory SET wrapped_key = %s, scope_key_ref = %s, copies = %s"\n'
       '                         " WHERE key_id = %s AND key_version = %s AND tenant_id = %s",\n'
       '                         (form, candidate, Jsonb(history), key_id, kv, tenant))\n', "")],
     ["test_rotation_rewraps_every_key_version_and_every_payload_still_opens"]),
    ("c7_capture_not_rewrapped", "I-62 capture", "upms/capture.py",
     [("        if current != scope_key_ref:\n", "        if False:\n")],
     ["test_a_capture_wrapped_before_a_rotation_commits_under_the_new_version"]),
    ("c7_scope_not_moved", "I-62 scope", "upms/keys.py",
     [('        conn.execute("UPDATE canonical.scope SET scope_key_ref = %s WHERE scope_id = %s AND tenant_id = %s",\n'
       '                     (candidate, scope_id, tenant))\n', "")],
     ["test_rotation_rewraps_every_key_version_and_every_payload_still_opens"]),
    ("c7_live_destroyed", "I-63 live", "upms/keys.py",
     [('        if state == "live":\n            reasons.append("live")\n', ""),
      ('        if current and "live" not in reasons:\n            reasons.append("live")\n', "")],
     ["test_destruction_waits_for_every_holder_then_removes_the_key"]),
    ("c7_citations_ignored", "I-63 citations", "upms/keys.py",
     [('        if cited:\n            reasons.append("protects_key_versions")\n', "")],
     ["test_destruction_is_deferred_while_a_key_version_is_wrapped_under_it"]),
    ("c7_pin_ignored", "I-63 pin; §14.5 step 2", "upms/keys.py",
     [('        if archive.pinned(conn, tenant):\n            reasons.append("archive_pin")\n', "")],
     ["test_destruction_is_deferred_while_an_archive_build_pins_the_keys",
      "test_a_real_pin_defers_destruction_during_a_build"]),
    ("c7_archives_ignored", "I-63 archive copies; R11", "upms/keys.py",
     [('        if held:\n            reasons.append("archive_copies")\n', '        if False:\n            reasons.append("archive_copies")\n')],
     ["test_destruction_waits_for_every_holder_then_removes_the_key"]),
    ("c7_interval_unbounded", "I-63 interval", "upms/keys.py",
     [(" AND (%s::bigint IS NULL OR lower(covered_positions) < %s)", " AND (%s::bigint IS NULL OR %s IS NOT NULL)")],
     ["test_destruction_waits_for_every_holder_then_removes_the_key"]),
    ("c7_kms_kept", "I-64 removal", "upms/keys.py",
     [('        out["kms_removed"] = _remove(committer.kms, scope_key_ref)\n', '        out["kms_removed"] = True\n')],
     ["test_destruction_waits_for_every_holder_then_removes_the_key"]),
    ("c7_removal_not_completed", "I-64 completion", "upms/keys.py",
     [("        if committer.kms.has_scope_key(ref):\n", "        if False:\n")],
     ["test_an_interrupted_removal_completes_later"]),
    ("c7_named_secret_destroyable", "I-64 named secrets", "upms/crypto.py",
     [('        if "/" in ref:\n            raise ValueError("a named secret is not a scope key")\n', "")],
     ["test_destroying_a_named_secret_is_refused"]),
    ("c7_no_version_one", "I-61 bootstrap", "upms/bootstrap.py",
     [('        ins("scope_key_version", {"scope_key_ref": scope_key_ref, "scope_id": scope_id, "version": 1,\n'
       '                                  "state": "live"})\n', "")],
     ["test_every_scope_has_its_version_one"]),
    ("c7_copies_without_archives", "I-65 archive copies", "upms/keys.py",
     [('        out.append({"kind": "archive", "backup_id": r[0],', '        continue\n        out.append({"kind": "archive", "backup_id": r[0],')],
     ["test_copies_list_every_wrapped_form_the_cache_and_each_archive"]),
    ("c7_history_lost", "I-62 copies history; I-65", "upms/keys.py",
     [('            history = []\n            for entry in copies:', '            history = []\n            for entry in []:')],
     ["test_rotation_rewraps_every_key_version_and_every_payload_still_opens",
      "test_copies_list_every_wrapped_form_the_cache_and_each_archive"]),
    # Repairs of Astra's first review of increment 7 (F-I7P-01 to F-I7P-03).
    ("c7_candidate_kept", "I-67 abandonment; F-I7P-01", "upms/keys.py",
     [("    return _remove(committer.kms, ref)\n", "    return False\n")],
     ["test_an_aborted_rotation_leaves_no_usable_candidate_and_lists_it"]),
    ("c7_pending_not_completed", "I-67 completion; F-I7P-01", "upms/keys.py",
     [("    for ref in pending:\n", "    for ref in []:\n")],
     ["test_a_candidate_left_pending_is_listed_refused_and_completed"]),
    ("c7_candidates_not_listed", "I-67 inventory; F-I7P-01", "upms/keys.py",
     [('        if sid != scope or vstate not in ("pending", "abandoned"):\n', "        if True:\n")],
     ["test_an_aborted_rotation_leaves_no_usable_candidate_and_lists_it",
      "test_a_candidate_left_pending_is_listed_refused_and_completed"]),
    ("c7_staging_ignored", "I-68 destruction; F-I7P-02", "upms/keys.py",
     [('        if staged:\n            reasons.append("archive_staging")\n', "")],
     ["test_an_archive_between_its_build_and_its_publication_holds_the_version",
      "test_staging_a_crashed_writer_left_holds_until_the_next_run_clears_it"]),
    ("c7_staging_not_recorded", "I-68 writer; F-I7P-02", "upms/backup.py",
     [('        self._staging("INSERT INTO upms_meta.archive_staging (archive_id, tenant_id, staging_dir)"\n'
       '                      " VALUES (%s, %s, %s)", (archive_id, self.tenant_id, staged))\n', "")],
     ["test_an_archive_between_its_build_and_its_publication_holds_the_version"]),
    ("c7_staging_not_cleared", "I-68 crashed writer; F-I7P-02", "upms/backup.py",
     [('            self._staging("DELETE FROM upms_meta.archive_staging WHERE archive_id = %s", (aid,))\n', "")],
     ["test_staging_a_crashed_writer_left_holds_until_the_next_run_clears_it"]),
    ("c7_staging_root_only", "I-68 staging root; F-I7R-01", "upms/backup.py",
     [("            if st is not None:\n                if (os.path.basename(path) != aid",
       "            if False:\n                if (os.path.basename(path) != aid")],
     ["test_staging_left_under_another_staging_root_is_removed_before_its_record"]),
    ("c7_inspection_failure_is_absence", "I-68 inspection; F-I7S-01", "upms/backup.py",
     [("    except OSError:\n        raise UpmsError(\"archive_failed\", reason=\"incomplete\", detail=\"staging_not_cleared\") from None\n",
       "    except OSError:\n        return None\n")],
     ["test_staging_that_cannot_be_inspected_is_kept_and_refuses"]),
    ("c7_final_check_failure_is_absence", "I-68 writer's final check; F-I7S-01", "upms/backup.py",
     [("            except UpmsError:\n                gone = False\n", "            except UpmsError:\n                gone = True\n")],
     ["test_a_writer_that_cannot_inspect_its_own_staging_keeps_its_record"]),
    ("c7_cache_expired_hidden", "I-65 cache; F-I7P-03", "upms/crypto.py",
     [("            return hit[1].unwrapped_at if hit else None\n",
       "            return hit[1].unwrapped_at if hit and self.clock() - hit[1].unwrapped_at < KEY_CACHE_SECONDS else None\n")],
     ["test_an_expired_cached_copy_is_listed_until_removed"]),
]

# Increment 8a: upmsd, its socket protocol, configuration and tokens (readings I-69 to I-72).
MUTANTS += [
    ("c8a_peer_uid_ignored", "I-71 peer credentials; §3.2", "upms/daemon.py",
     [("            if peer.uid != self.owner_uid:\n", "            if False:\n")],
     ["test_another_user_is_refused_before_anything_is_read"]),
    ("c8a_owner_kind_unchecked", "I-71 hello: the owner is the human user", "upms/daemon.py",
     [('if kinds.get(owner) != "human" or', 'if kinds.get(owner) is None or')],
     ["test_every_wrong_pairing_is_unauthenticated_and_nothing_else"]),
    ("c8a_transmitter_kind_unchecked", "I-71 hello: the transmitter is cli or mcp", "upms/daemon.py",
     [("kinds.get(transmitter) not in TRANSMITTERS:", "kinds.get(transmitter) is None:")],
     ["test_every_wrong_pairing_is_unauthenticated_and_nothing_else"]),
    ("c8a_transmitter_gate_open", "I-71 each operation through its transmitter", "upms/daemon.py",
     [("            if self.transmitter_name not in allowed:\n", "            if False:\n")],
     ["test_each_operation_is_served_only_through_its_transmitter"]),
    ("c8a_pending_served", "I-70 serve only under the newest revision", "upms/daemon.py",
     [('            if op not in ("ping", "config_apply") and not self.daemon.configured():\n',
       "            if False:\n")],
     ["test_only_ping_and_config_apply_are_served_until_the_file_is_applied"]),
    ("c8a_applied_ignores_digest", "I-70 the newest revision's digest", "upms/daemon.py",
     [("        return row is not None and row[1] == self.cfg.digest\n", "        return row is not None\n")],
     ["test_a_file_other_than_the_newest_revision_is_pending"]),
    ("c8a_failed_hello_continues", "I-71 a failed hello closes the connection", "upms/daemon.py",
     [('                write_frame(wfile, {"error": "unauthenticated"})\n                return\n',
       '                write_frame(wfile, {"error": "unauthenticated"})\n')],
     ["test_a_failed_hello_writes_only_unauthenticated_and_closes"]),
    ("c8a_session_reopened", "I-71 one session per connection", "upms/daemon.py",
     [("        if self.session_id is not None:\n", "        if False:\n")],
     ["test_a_session_opens_once_per_connection_in_the_conservative_group"]),
    ("c8a_token_principal_unchecked", "I-69 a token's principal", "upms/tokens.py",
     [('data.get("t") != tenant or data.get("p") != principal', 'data.get("t") != tenant')],
     ["test_every_refusal_is_the_same_content_free_code"]),
    ("c8a_token_age_unchecked", "I-69 24 h", "upms/tokens.py",
     [("    if at - issued > LIFETIMES.get(kind, TOKEN_SECONDS) or issued - at > CLOCK_TOLERANCE_SECONDS:\n",
       "    if (kind in LIFETIMES and at - issued > LIFETIMES[kind]) or "
       "issued - at > CLOCK_TOLERANCE_SECONDS:\n")],
     ["test_every_refusal_is_the_same_content_free_code"]),
    ("c8a_token_kind_unbound", "I-69 the token's kind", "upms/tokens.py",
     [("        body = AESGCM(_key(server_key)).decrypt(blob[:12], blob[12:], _aad(tenant, kind, bind))\n",
       '        body = AESGCM(_key(server_key)).decrypt(blob[:12], blob[12:], _aad(tenant, "snapshot", bind))\n')],
     ["test_every_refusal_is_the_same_content_free_code"]),
    ("c8a_config_unknown_accepted", "I-70 an invalid file stops the start", "upms/config.py",
     [("    if unknown:\n", "    if False:\n")],
     ["test_every_invalid_file_is_refused_with_the_field_named"]),
    # Repairs of Astra's review of increment 8a (F-I8A-01 to F-I8A-06).
    ("c8a_path_alphabet_open", "F-I8A-01 no path carries PostgreSQL options", "upms/config.py",
     [("        if not _PATH_CHARS.fullmatch(doc[key]):\n", "        if False:\n")],
     ["test_every_invalid_file_is_refused_with_the_field_named"]),
    ("c8a_apply_digest_unchecked", "F-I8A-02 apply only the file the owner supplied", "upms/daemon.py",
     [("        if digest != inst.cfg.digest:\n", "        if False:\n")],
     ["test_applying_a_file_other_than_the_loaded_one_is_refused"]),
    ("c8a_bootstrap_without_revision", "F-I8A-03 the core process commits revision 1", "upms/daemon.py",
     [("            r = config.apply(committer, cfg, owner=ids[\"owner\"], transmitter=ids[\"services\"][\"cli\"],\n"
       "                             request_id=new_id())\n            if r.outcome != \"committed\":\n",
       "            if False:\n")],
     ["test_bootstrap_provisions_the_tenant_and_commits_revision_1"]),
    ("c8a_receipt_position", "F-I8A-04 no commit position in a receipt", "upms/daemon.py",
     [('    return {"outcome": r.outcome, "result": r.result, "replayed": r.replayed}\n',
       '    return {"outcome": r.outcome, "result": r.result, "replayed": r.replayed, "position": r.position}\n')],
     ["test_no_receipt_carries_a_commit_position"]),
    ("c8a_frame_too_small", "F-I8A-05 the worst escaped inline text fits", "upms/protocol.py",
     [("MAX_FRAME = 8 << 20\n", "MAX_FRAME = 4 << 20\n")],
     ["test_the_worst_escaped_inline_text_fits_a_frame"]),
    ("c8a_schema_type_unchecked", "F-I8A-06 the schema version is an integer", "upms/config.py",
     [('    if type(doc.get("schema")) is not int or doc["schema"] != SCHEMA:', '    if doc.get("schema") != SCHEMA:')],
     ["test_every_invalid_file_is_refused_with_the_field_named"]),
    ("c8a_bootstrap_opens_existing_store", "F-I8AR-01 claim the key store exclusively", "upms/daemon.py",
     [("            kms = crypto.LocalKeyStore.create_new(cfg.key_store)\n",
       "            kms = crypto.LocalKeyStore(cfg.key_store)\n")],
     ["test_a_refused_bootstrap_changes_nothing_and_requests_still_replay"]),
    ("c8a_bootstrap_principal_unchecked", "F-I8AR-01 refuse a provisioned database", "upms/daemon.py",
     [('        if gate.execute("SELECT EXISTS (SELECT 1 FROM canonical.principal)").fetchone()[0]:\n',
       '        if False:\n')],
     ["test_a_refused_bootstrap_changes_nothing_and_requests_still_replay"]),
    ("c8a_failed_start_not_stopped", "F-I8AR-02 a failed start is stopped too", "upms/daemon.py",
     [("            started_pg = True\n            pg_start(cfg)\n",
       "            pg_start(cfg)\n            started_pg = True\n")],
     ["test_a_failed_start_is_followed_by_a_stop"]),
    ("c8a_bootstrap_takes_over", "F-I8AS-01 admission never takes over a holder", "upms/daemon.py",
     [('        held = not gate.execute("SELECT pg_try_advisory_lock(%s)", (_lock_key(cfg.tenant),)).fetchone()[0]\n',
       '        c0 = Committer(conninfo, cfg.tenant, None, bytes(32)); c0.acquire(); c0.close()\n'
       '        held = not gate.execute("SELECT pg_try_advisory_lock(%s)", (_lock_key(cfg.tenant),)).fetchone()[0]\n')],
     ["test_a_refused_bootstrap_changes_nothing_and_requests_still_replay"]),
    ("c8a_bootstrap_lock_unchecked", "F-I8AS-01 bootstraps are serialized", "upms/daemon.py",
     [('        if not gate.execute("SELECT pg_try_advisory_lock(%s)", (_bootstrap_lock_key(cfg.tenant),)).fetchone()[0]:\n',
       '        if False:\n')],
     ["test_a_refused_bootstrap_changes_nothing_and_requests_still_replay"]),
]

MUTANTS += [
    # Increment 8b: the walking skeleton's session path (readings I-73 to I-81).
    ('c8b_marks_allow_a', "§8.1, T64: a session's marks are R or X only", 'upms/capture.py',
     [('        if m.source_class not in ("R", "X") or m.byte_start < pos', '        if m.source_class not in ("R", "X", "A", "C") or m.byte_start < pos'), ('authz.Caller(principal, session_id), ("M", "R", "X"),', 'authz.Caller(principal, session_id), ("M", "R", "X", "A", "C"),')],
     ['test_marks_give_r_and_x_and_the_rest_is_m']),
    ('c8b_release_union_ignored', '§8.1: M plus the classes released to the group', 'upms/capture.py',
     [('            record_classes = sorted(set(classes) | released_classes(txn.conn, txn.tenant_id,\n                                                                    source.session_id, txn.position))\n', '            record_classes = classes\n')],
     ['test_a_note_carries_the_classes_released_to_its_group']),
    ('c8b_declarations_optional', '§8.4: declarations required', 'upms/capture.py',
     [('        if source.declarations_required:\n            _declarations_given(declarations)', '        if False:\n            _declarations_given(declarations)')],
     ['test_declarations_are_required_and_referents_must_be_readable']),
    ('c8b_no_exposure_edge', '§13.3: one exposure edge per session write', 'upms/capture.py',
     [('            release.exposure_edge(txn, rev, source.session_id)     # §13.3', '            pass')],
     ['test_the_exposure_edge_covers_exactly_the_releases_before_the_write']),
    ('c8b_ack_echoes_text', '§10.10: writes echo nothing', 'upms/daemon.py',
     [('               "replayed": r.replayed}\n', '               "replayed": r.replayed, "text": text}\n')],
     ['test_the_acknowledgement_echoes_nothing_and_is_accounted']),
    ('c8b_allowance_unchecked', '§10.10: the task allowance is drawn down at the commit', 'upms/release.py',
     [('        if sizes.c_ref > left:\n', '        if False:\n')],
     ['test_the_task_allowance_bounds_what_one_task_releases']),
    ('c8b_failed_record_sent', '§13.1: a release whose record fails is not sent', 'upms/delivery.py',
     [('            except _Injected:\n                release.cancel(self.committer, held.right_id)\n                raise UpmsError("release_unavailable") from None\n', '            except _Injected:\n                return Outbound(text, content.text, None, release_id, sizes)\n')],
     ['test_a_failed_release_record_sends_nothing']),
    ('c8b_size_only_skipped', '§13.1: a size-only entry before handing over', 'upms/delivery.py',
     [('            release.account(self.committer, caller=caller,', '            (lambda **k: None)(committer=self.committer, caller=caller,')],
     ['test_the_acknowledgement_echoes_nothing_and_is_accounted']),
    ('c8b_envelope_unbounded', '§10.10: the envelope is at most 256 reference tokens', 'upms/delivery.py',
     [('            if e <= ENVELOPE_LIMIT:\n', '            if True:\n')],
     ['test_the_envelope_size_is_its_own_count_and_long_next_calls_are_trimmed']),
    ('c8b_layer_unserved', '§10.8: an unserved layer falls back', 'upms/reads.py',
     [('    if requested in served:\n        return requested\n', '    if requested in LAYERS:\n        return requested\n')],
     ['test_layers_and_the_record_of_what_was_released']),
    ('c8b_cut_reported_complete', '§10.10: no silent truncation', 'upms/reads.py',
     [('        return Content(rendering, [revision], "cut", detail,', '        return Content(rendering, [revision], "complete", detail,')],
     ['test_a_cut_result_continues_to_the_end']),
    ('c8b_continuation_unbound', '§10.9: a continuation is bound to its session', 'upms/reads.py',
     [('                            principal=caller.principal, bind=caller.session_id)\n', '                            principal=caller.principal, bind=None)\n'), ('                                scopes=[], position=0, bind=caller.session_id,\n', '                                scopes=[], position=0, bind=None,\n')],
     ['test_a_continuation_is_bound_to_its_session_and_expires']),
    ('c8b_any_right_begun', '§13.2: only the connection handed a right begins it', 'upms/daemon.py',
     [('        if right not in self.rights:\n', '        if False:\n')],
     ['test_a_right_is_begun_and_ended_by_its_own_connection_only']),
    ('c8b_no_revocation_control', '§13.2: a fenced release gets a revoked control', 'upms/release.py',
     [('            if release_id is not None and by is not None:\n', '            if False:\n')],
     ['test_a_fenced_right_is_revoked_and_its_record_gets_a_control']),
    ('c8b_lost_connection_aborts', '§13.2: connection loss is uncertain, not aborted', 'upms/daemon.py',
     [('                    release.connection_lost(committer, right)\n', '                    release.process_exited(committer, right)\n')],
     ['test_a_closed_connection_leaves_sending_uncertain_until_the_process_exits']),
    ('c8b_unsent_kept', '§13.2: a right never begun is cancelled', 'upms/daemon.py',
     [('                elif state[0] in release.OPEN_STATES:\n                    release.cancel(committer, right)\n', '                elif state[0] in release.OPEN_STATES:\n                    pass\n')],
     ['test_a_closed_connection_leaves_sending_uncertain_until_the_process_exits']),
    ('c8b_refusal_unaccounted', '§10.10: a refusal is an accounted envelope', 'upms/daemon.py',
     [('        if e.code in ("release_unavailable", "release_revoked"):\n            raise UpmsError(e.code)\n        return self.daemon', '        raise e\n        return self.daemon')],
     ['test_declarations_are_required_and_referents_must_be_readable']),
    ('c8b_mcp_revoked_sends', '§13.2: a revoked right writes release_revoked only', 'upms/mcp.py',
     [('            self._result(rid, [_error_text(_bare(e.code, ("release_revoked",), "begin_send"))], True)\n            return\n', '            self._result(rid, parts, is_error)\n            return\n')],
     ['test_a_failed_record_or_a_fenced_right_writes_its_code_and_nothing_else']),
    ('c8b_mcp_no_begin_send', '§13.2: the send owner begins before writing', 'upms/mcp.py',
     [('            self._call("begin_send", right_id=right)\n', '            pass\n')],
     ['test_a_note_and_its_expansion_through_the_tools']),
    ('c8b_migration_narrows_kinds', 'Migration 7 keeps every control kind an earlier one allowed',
     'upms/db/migrations/0007_release_accounting.sql',
     [("'backup_config', 'restore_review', 'attestation',\n   ", "")],
     ['test_no_migration_narrows_the_control_kinds_an_earlier_one_allowed']),
    # Repairs of Astra's first review of increment 8b.
    ('c8b_expand_containment_skipped', 'F-I8B-01 expand checks containment', 'upms/reads.py',
     [('    authz.require(conn, caller, revision, "r")\n',
       '    if "r" not in authz.rights_on(conn, caller, revision):\n        raise UpmsError("not_found_or_unauthorized")\n')],
     ['test_expand_is_refused_while_contained_and_to_sessions_opened_before_the_review']),
    ('c8b_release_containment_skipped', 'F-I8B-01 the release commit checks containment', 'upms/release.py',
     [('authz.readable(txn.conn, caller, i)]', '"r" in authz.rights_on(txn.conn, caller, i)]')],
     ['test_containment_that_begins_after_the_check_is_caught_at_the_release_commit']),
    ('c8b_record_classes_dropped', 'F-I8B-02 a retrieved item carries its record classes', 'upms/reads.py',
     [('"source_classes": t.record_classes, "span_classes": span_classes,',
       '"source_classes": span_classes, "span_classes": span_classes,'),
      ("; source classes {','.join(t.record_classes)};", "; source classes {','.join(observed)};")],
     ['test_an_expansion_carries_the_record_classes_as_well_as_its_spans']),
    ('c8b_result_part_dropped', 'F-I8B-03 the tool result carries the operation JSON', 'upms/mcp.py',
     [('[p for p in (out.get("result"), out.get("content")) if p is not None]',
       '[p for p in (out.get("content"),) if p is not None]')],
     ['test_a_note_and_its_expansion_through_the_tools']),
    ('c8b_result_unsized', 'F-I8B-03 C_ref counts the JSON and the rendering', 'upms/delivery.py',
     [('            c_ref = self.sizer.count(content.text) + (self.sizer.count(content.result) if content.result else 0)\n',
       '            c_ref = self.sizer.count(content.text)\n')],
     ['test_layers_and_the_record_of_what_was_released']),
    ('c8b_mcp_validates_arguments', 'F-I8B-04 upms-mcp refuses no tool arguments itself', 'upms/mcp.py',
     [('    if not isinstance(arguments, dict):\n        return {"arguments_not_object": True}      # upmsd refuses it, with an entry\n',
       '    if not isinstance(arguments, dict) or (name == "upms_save_note" and ("text" in arguments) == ("parts" in arguments)):\n        raise Invalid("arguments")\n')],
     ['test_a_tool_s_refusals_are_accounted_envelopes']),
    ('c8b_unbound_handle_aborts', 'I-81 only a bound handle settles a right', 'upms/daemon.py',
     [('        if uncertain and self.process is not None and self.process.bound:\n',
       '        if uncertain and self.process is not None:\n')],
     ['test_an_exit_seen_through_an_unbound_handle_does_not_abort']),
    # Repairs of Astra's second review of increment 8b.
    ('c8b_result_budget_dropped', 'F-I8B-03 residual: core 10.3 budget is present', 'upms/reads.py',
     [('        "budget": {"requested_tokens"', '        "_budget": {"requested_tokens"')],
     ['test_the_operation_json_is_a_memory_result_with_every_field']),
    ('c8b_result_dimension_dropped', 'F-I8B-03 residual: every R4 coverage dimension is present', 'upms/reads.py',
     [('            "interpretation": {"interpretation_only_matches"', '            "_interpretation": {"interpretation_only_matches"')],
     ['test_the_operation_json_is_a_memory_result_with_every_field']),
    ('c8b_selected_tokens_wrong', 'F-I8B-03 residual: budget.selected_tokens is the rendering size', 'upms/reads.py',
     [('selected=delivery.sizer.count(rendering),', 'selected=0,')],
     ['test_the_operation_json_is_a_memory_result_with_every_field']),
    ('c8b_begin_send_code_bare', 'F-I8BR-01 a failed begin_send is release_unavailable', 'upms/mcp.py',
     [('_error_text(_bare(e.code, ("release_revoked",), "begin_send"))', '_error_text(e.code)')],
     ['test_a_send_control_failure_is_release_unavailable_before_the_write_and_silent_after']),
    ('c8b_end_send_answers_twice', 'F-I8BR-01 no second response after the result', 'upms/mcp.py',
     [('            _log(f"end_send_failed right={right} code={e.code}")\n',
       '            self._write({"jsonrpc": "2.0", "id": rid, "error": {"code": -32000, "message": e.code}})\n')],
     ['test_a_send_control_failure_is_release_unavailable_before_the_write_and_silent_after']),
    ('c8b_operation_code_bare', 'F-I8BR-01 only I-78 codes reach the agent bare', 'upms/mcp.py',
     [('_error_text(_bare(e.code, OPERATION_CODES, "operation"))', '_error_text(e.code)')],
     ['test_an_operation_failure_outside_the_stated_codes_is_release_unavailable']),
    ('c8b_op_argument_collides', 'F-I8BR-02 an argument named op is data', 'upms/mcp.py',
     [('    def _call(self, op: str, /, **args) -> dict:\n', '    def _call(self, op: str, **args) -> dict:\n')],
     ['test_a_tool_s_refusals_are_accounted_envelopes']),
]

# Increment 9. The target tests cover branch realization, not case closure.
MUTANTS += [
    ("c9_no_nfc", "ML-1: composition preserves original citation ranges", "upms/analyzer.py",
     [('folded = unicodedata.normalize("NFC", original).casefold()', 'folded = original.casefold()'),
      ('value = unicodedata.normalize("NFC", width).casefold()', 'value = width.casefold()')],
     ["test_ML1_normalization_and_English_original_offsets"]),
    ("c9_width_unfolded", "ML-1: index width-folded terms", "upms/analyzer.py",
     [('value = unicodedata.normalize("NFC", width).casefold()', 'value = folded')],
     ["test_ML1_normalization_and_English_original_offsets"]),
    ("c9_loses_stem", "ML-1: stem and word share a position", "upms/analyzer.py",
     [('dict.fromkeys((word, _stemmer().stemWord(word)))', '(word,)')],
     ["test_ML1_normalization_and_English_original_offsets"]),
    ("c9_no_Han_bigrams", "T60: Chinese second representation at Han positions", "upms/analyzer.py",
     [('for a in range(han.start(), han.end() - 1):', 'for a in range(0):')],
     ["test_T60_Chinese_words_Han_bigrams_and_shared_Latin"]),
    ("c9_no_fallback", "T60: out-of-pilot spans have character trigrams", "upms/analyzer.py",
     [('for a in range(len(normalized) - 2):', 'for a in range(0):')],
     ["test_T60_fallback_and_und_query_union"]),
    ("c9_und_uses_one_rule", "T60: und fans out to pilot and fallback rules", "upms/analyzer.py",
     [('("en", "zh-Hans", "und")', '("en",)')],
     ["test_T60_fallback_and_und_query_union", "test_T60_und_union_and_degraded_coverage"]),
    ("c9_drop_script_from_phrase", "T147: all lexical parts of a phrase must participate", "upms/lexical.py",
     [('        if required <= covered:', '        if True:')],
     ["test_T145_independent_reference_fixed_offsets_and_boundaries"]),
    ("c9_bad_original_offsets", "ML-1: offset coordinates are original UTF-8 bytes", "upms/analyzer.py",
     [('source[a][0], source[b - 1][1]', 'a, b')],
     ["test_ML1_normalization_and_English_original_offsets"]),
    ("c9_unkeyed", "D4 §9.6: HMAC uses the scope's key", "upms/analyzer.py",
     [('hmac.digest(key, domain +', 'hmac.digest(bytes(32), domain +')],
     ["test_keyed_terms_bind_version_representation_and_scope"]),
    ("c9_versionless_term", "D4 §9.6: version and representation are in the term key", "upms/analyzer.py",
     [(r'domain = f"{version}\0{representation}\0".encode("ascii")',
       r'domain = b"1\0original\0"')],
     ["test_keyed_terms_bind_version_representation_and_scope"]),
    ("c9_key_not_verified", "D4 §9.6: wrong scope key makes the route unavailable", "upms/index.py",
     [('if not hmac.compare_digest(key_check(lease.use(clock), self.tenant, self.scope, version), check):',
       'if False:')],
     ["test_ML1_keyed_storage_and_citation"]),
    ("c9_ephemeral_expiry_ignored", "D4 §15: expired keys are unavailable", "upms/lexical.py",
     [('if len(self.key) != crypto.KEY_BYTES or clock() >= self.deadline:',
       'if len(self.key) != crypto.KEY_BYTES:')],
     ["test_ML1_keyed_storage_and_citation"]),
    ("c9_postings_unencrypted", "D4 §9.6: postings are encrypted at rest", "upms/index.py",
     [('encode(tenant, self.segment, POSTINGS, key, postings),', 'canonical.dumps(postings),')],
     ["test_ML1_keyed_storage_and_citation"]),
    ("c9_body_staged_after_publish", "T144: a build is staged before one atomic publication", "upms/worker.py",
     [('                self._stage(c, seg)\n', ''),
      ('                self.client.call("index_publish")\n',
       '                self.client.call("index_publish")\n                self._stage(c, seg)\n')],
     ["test_T144_snapshot_and_interrupted_publication"]),
    ("c9_no_manifest", "S-1: the uncertain processing row exists", "upms/index_jobs.py",
     [('            self._record(txn, job, identity, "uncertain")\n', '')],
     ["test_T144_snapshot_and_interrupted_publication"]),
    ("c9_worker_can_write_canonical", "S-1: canonical writes are reserved to upmsd", "upms/db/migrations/0008_lexical.sql",
     [('GRANT SELECT (logical_id) ON canonical.record TO upms_worker;',
       'GRANT SELECT (logical_id), INSERT ON canonical.record TO upms_worker;')],
     ["test_S1_worker_role_and_attempt_scoped_keys"]),
    ("c9_worker_can_read_witness", "S-1: only indexing columns can be read", "upms/db/migrations/0008_lexical.sql",
     [('GRANT SELECT (logical_id) ON canonical.record TO upms_worker;',
       'GRANT SELECT (logical_id) ON canonical.record TO upms_worker;\n'
       'GRANT SELECT (witness_principal) ON canonical.event TO upms_worker;')],
     ["test_S1_worker_role_and_attempt_scoped_keys"]),
    ("c9_worker_core_connection", "S-1 V-67: the real worker logs in as upms_worker", "upms/config.py",
     [('user="upms_worker")', 'user="upms_core")')],
     ["test_S1_live_worker_SQL_role_and_CLI_rebuild"]),
    ("c9_dumpable", "D4 §9.6: worker disables kernel dumpability", "upms/process.py",
     [('or libc.prctl(4, 0, 0, 0, 0) != 0 or libc.prctl(3, 0, 0, 0, 0) != 0', 'or False')],
     ["test_S1_worker_disables_dumps_in_its_own_process"]),
    ("c9_worker_key_for_any_unit", "S-7: worker keys belong to its attempt", "upms/index_jobs.py",
     [('                if unit not in job.units:', '                if False:')],
     ["test_S1_worker_role_and_attempt_scoped_keys"]),
    ("c9_late_compaction", "T144: the low-watermark delta triggers compaction scheduling", "upms/index_jobs.py",
     [('if count >= span_trigger or (age is not None and age >= age_trigger):', 'if False:')],
     ["test_T144_cadence_schedules_a_refresh_for_an_aged_low_watermark"]),
    ("c9_skip_delta", "T144: every span above the lowest watermark is evaluated", "upms/index.py",
     [('        out.delta = with_coverage(scan(delta), delta)', '        out.delta = with_coverage(scan([]), delta)')],
     ["test_T144_snapshot_and_interrupted_publication",
      "test_T145_seeded_exact_agreement_during_insert_merge_and_rebuild"]),
    ("c9_loses_snapshot", "T144: the snapshot reports the pinned commit position", "upms/index.py",
     [('        self.position = position[0]', '        self.position = position[0] - 1')],
     ["test_T144_snapshot_and_interrupted_publication"]),
    ("c9_negation_prunes", "T147: a negated atom is unknown to the summary", "upms/index.py",
     [('return node.negated or atom_possible(node.paths)', 'return atom_possible(node.paths)')],
     ["test_T147_negation_pruning_and_span_boundaries"]),
    ("c9_phrase_as_terms", "T147: a phrase requires positional adjacency", "upms/index.py",
     [('for token, step, start, end in stream.get(pos, ())', 'for token, step, start, end in sum(stream.values(), [])')],
     ["test_T147_negation_pruning_and_span_boundaries"]),
    ("c9_reuse_other_version", "T146: changed-version metadata takes the explicit analyzer fallback", "upms/index.py",
     [('if segment.version != plan.version:', 'if False:')],
     ["test_T146_wrong_version_is_scanned_under_current_analyzer"]),
    ("c9_corrupt_summary_empty", "SUMM-1: damaged metadata forces exhaustive work or unevaluated", "upms/index.py",
     [('            except (TypeError, ValueError, UnicodeError):\n                return rows, "segment_integrity"',
       '            except (TypeError, ValueError, UnicodeError):\n                return Part("pruned", len(rows))')],
     ["test_SUMM1_missing_corrupt_unknown_summary_and_statistics"]),
    ("c9_prune_incident_not_recorded", "D4 §9.3: the operational prune conflict persists an incident",
     "upms/index_jobs.py", [('        self.stop_pruning()\n', '')],
     ["test_SUMM1_false_negative_in_overlap_stops_dictionary_pruning"]),
    ("c9_degraded_omitted", "T60: the fallback population is labeled degraded", "upms/index.py",
     [('if analyzer.rule(s.language, s.script) == "fallback"', 'if False')],
     ["test_T60_und_union_and_degraded_coverage"]),
    ("c9_rebuild_leaves_old_set", "T145: rebuild replaces the old set in the publication transaction",
     "upms/index_jobs.py",
     [('if job.mode != APPEND and prior:', 'if job.mode == MERGE and prior:')],
     ["test_T145_seeded_exact_agreement_during_insert_merge_and_rebuild"]),
    ("c9_merge_last_only", "T145: merge processes the complete surviving input", "upms/index_jobs.py",
     [('if mode == APPEND else 1', 'if mode == APPEND or (mode == MERGE and prior) else 1')],
     ["test_T145_merge_uses_all_surviving_inputs"]),
    ("c9_restore_absence", "T156: unrestored E1 states no absence", "upms/index.py",
     [('return self._unavailable(out, spans, "e1_unbuilt")', 'out.delta = Part("evaluated", 0)\n            return out')],
     ["test_T156_archive_keeps_E0_open_and_E1_unavailable_until_rebuild"]),
    ("c9_reference_ignores_phrase_steps", "Evidence §2.2: the independent oracle checks adjacency", "upms/index_reference.py",
     [(' and candidate[2] == tail[3]', '')],
     ["test_T145_independent_reference_fixed_offsets_and_boundaries"]),
    ("c9_stand_in_mislabeled", "F-I8BS-01: budget qualifies counts with their tokenizer", "upms/reads.py",
     [('unit = tokenizer if tokenizer.startswith("stand-in/") else TOKEN_UNIT', 'unit = TOKEN_UNIT')],
     ["test_the_operation_json_is_a_memory_result_with_every_field"]),
]


# Increment 9 review repairs.
MUTANTS += [('c9_paths_borrow_other_streams',
  'T147: positional checks retain the query stream',
  'upms/index.py',
  [('        stream = entries.get(path.stream, {})',
    '        stream = {pos: terms for lane in entries.values() for pos, terms in lane.items()}')],
  ['test_T147_words_and_ngrams_do_not_borrow_each_others_positions']),
 ('c9_oracle_borrows_other_streams',
  'T147: reference paths retain the query stream',
  'upms/index_reference.py',
  [('if first[1] != stream or first[0] not in path[0]:', 'if first[0] not in path[0]:')],
  ['test_T147_words_and_ngrams_do_not_borrow_each_others_positions']),
 ('c9_Chinese_drops_digits_and_kana',
  'T60: non-Han and non-Latin text consumes Chinese word positions',
  'upms/analyzer.py',
  [('[\\p{sc=Han}\\p{Nd}]+', '\\p{sc=Han}+'),
   ('for word, a, b in _word_ranges(normalized[start:end]):', 'for word, a, b in ():')],
  ['test_T60_Chinese_digits_and_kana_consume_word_positions']),
 ('c9_reference_prune_not_contained',
  'X4: a reference-proven false prune reaches the incident owner',
  'upms/index_jobs.py',
  [('if self._record_prune_conflict(execution, snapshot, disagreed):',
    'if disagreed and execution.pruned_segments:')],
  ['test_SUMM1_reference_detects_a_false_prune_with_empty_delta']),
 ('c9_watchdog_disabled',
  'S-1: stalled key-bearing work exits when the watchdog deadline expires',
  'upms/worker.py',
  [('                remaining = self._deadline + self.grace - self.clock()',
    '                remaining = 60')],
  ['test_S1_watchdog_exits_a_worker_with_a_stalled_store_read']),
 ('c9_worker_lease_read_unbounded',
  'D4 §15: the worker installs a lease-bounded SQL timeout',
  'upms/worker.py',
  [('        with lexical.statement_deadline(conn, index_lease.deadline, self.clock):', '        if True:')],
  ['test_S1_watchdog_exits_a_worker_with_a_stalled_store_read']),
 ('c9_evaluation_key_read_unbounded',
  "D4 §15: canonical key reads use the active lease's SQL timeout",
  'upms/index.py',
  [('                with lexical.statement_deadline(self.conn, lease.deadline, clock):\n'
    '                    payload = read(self.conn, span)',
    '                if True:\n                    payload = read(self.conn, span)')],
  ['test_S1_evaluation_bounds_the_canonical_key_read']),
 ('c9_reference_reuses_query_compiler',
  'T145: the oracle independently analyzes the query',
  'upms/index_reference.py',
  [('def _paths(text, tag):\n',
    'def _paths(text, tag):\n'
    '    return [(path.stream, path.positions) for path in lexical.compile_plan(lexical.Term(text), '
    'tag).root.paths]\n')],
  ['test_T145_oracle_does_not_use_the_production_query_compiler']),
 ('c9_unrepresentable_atom_claims_absence',
  'T60: a short unrepresentable atom leaves coverage incomplete',
  'upms/index.py',
  [('if analyzer.rule(s.language, s.script) not in applicable}', 'if False}')],
  ['test_T60_unrepresentable_short_hangul_atom_withholds_absence']),
 ('c9_cli_skips_dump_protection',
  'S-1: upms guards startup before loading configuration',
  'upms/cli.py',
  [('        disable_dumps()\n', '        pass\n')],
  ['test_S1_cli_dump_protection_failure_exits_before_loading_configuration']),
 ('c9_mcp_skips_dump_protection',
  'S-1: upms-mcp guards startup before loading configuration',
  'upms/mcp.py',
  [('        disable_dumps()\n', '        pass\n')],
  ['test_S1_mcp_dump_protection_failure_exits_before_loading_configuration']),
 ('c9_publish_ignores_prior_set',
  "T144: a stale worker cannot publish over the winner's set",
  'upms/index_jobs.py',
  [('            if tuple(s.identity for s in prior) != job.prior:', '            if False:')],
  ['test_T144_publication_refuses_a_changed_prior_set']),
 ('c9_publish_ignores_barrier',
  'T144: publication rechecks the bound barrier after staging',
  'upms/index_jobs.py',
  [('            self._check_barrier(c, job)\n'
    '            prior = index.published(c, self.tenant, seg.scope, tier)',
    '            prior = index.published(c, self.tenant, seg.scope, tier)')],
  ['test_T144_publication_refuses_a_staged_job_after_barrier']),
 ('c9_manifest_missing',
  "S-1: the durable input manifest records the attempt's inputs",
  'upms/index_jobs.py',
  [('            txn.insert("input_manifest", {', '            (lambda *args: None)("input_manifest", {')],
  ['test_T144_manifest_pins_inputs_before_publication']),
 ('c9_snapshot_refreshes_catalog',
  'T144: refreshing the catalog would mix snapshots',
  'upms/index.py',
  [('        for segment in self.segments:\n            rows = [',
    '        with psycopg.connect(self.conn.info.dsn) as fresh:\n'
    '            segments = published(fresh, self.tenant, self.scope)\n'
    '        for segment in segments:\n'
    '            rows = [')],
  ['test_T144_evaluation_keeps_the_pinned_catalog_after_rebuild']),
 ('c9_authenticated_old_version_prunes',
  'T146: valid incompatible ciphertext cannot prune a current query',
  'upms/index.py',
  [('            if segment.version != plan.version:',
    '            if segment.version != plan.version and segment.summary_ref is None:')],
  ['test_T146_authenticated_incompatible_segment_cannot_prune']),
 ('c9_cadence_miss_unreported',
  'T144: size and age misses are observable in coverage',
  'upms/index.py',
  [('out.cadence_target_missed = (len(delta) > DELTA_SPAN_TARGET or out.delta_age_seconds > '
    'DELTA_AGE_TARGET)',
    'out.cadence_target_missed = False')],
  ['test_T144_cadence_coverage_does_not_change_exactness']),
 ('c9_readings_split_from_table',
  'Increment 9 readings are contiguous with I-82',
  'upms/README.md',
  [('\n| I-83 |', '\n\n| I-83 |')],
  ['test_increment_9_readings_are_one_table_after_I82'])]

# Increment 9 round-three repairs.
MUTANTS += [
    ("c9_exception_keeps_worker_leases", "S-1: release failed key-bearing frames before cleanup", "upms/worker.py",
     [("        if error is not None:\n            _release_failure_frames(error)\n", "")],
     ["test_S1_failed_worker_releases_leases_before_blocked_cleanup"]),
    ("c9_disjunction_requires_all_atoms", "T60: a representable disjunct can establish a match", "upms/lexical.py",
     [("partial = isinstance(part, Or) and not strict", "partial = False")],
     ["test_T60_disjunction_matches_a_representable_branch"]),
]


# Increment 10a. Keep the oracle and the production routes independently mutable.
MUTANTS += [
    ("c10a_rendering_can_delete", "X23: refuse edit fields that delete or replace", "upms/rendering.py",
     [('set(e) != {"insert_at", "text", "link_ref", "basis"}',
       'not {"insert_at", "text", "link_ref", "basis"}.issubset(e)')],
     ["test_T163_X23_insertion_only_link_basis_and_declarations"]),
    ("c10a_rendering_link_optional", "V-45: each insertion carries its link", "upms/rendering.py",
     [('    for e in edits:\n', '    for e in edits:\n        if isinstance(e, dict):\n'
                              '            e.setdefault("link_ref", revision)\n')],
     ["test_T163_X23_insertion_only_link_basis_and_declarations"]),
    ("c10a_rendering_basis_optional", "V-45: each insertion carries its basis", "upms/rendering.py",
     [('    for e in edits:\n', '    for e in edits:\n        if isinstance(e, dict):\n'
                              '            e.setdefault("basis", "unspecified")\n')],
     ["test_T163_X23_insertion_only_link_basis_and_declarations"]),
    ("c10a_rendering_byte_boundary_unchecked", "X23: insert at a UTF-8 byte boundary", "upms/rendering.py",
     [('if at > len(original) or (at < len(original) and original[at] & 0xC0 == 0x80):',
       'if at > len(original):')],
     ["test_T163_utf8_insertion_preserves_original_bytes"]),
    ("c10a_rendering_link_visibility_ignored", "T163: referenced revisions are readable", "upms/rendering.py",
     [('if not all(authz.readable(conn, caller, ref) for ref in self.dependencies()):',
       'if not authz.readable(conn, caller, self.revision):')],
     ["test_T163_X23_insertion_only_link_basis_and_declarations"]),
    ("c10a_rendering_declarations_optional", "D4 §8.4: agent rendering requires declarations", "upms/capture.py",
     [("if source.declarations_required:", "if source.declarations_required and edit is None:")],
     ["test_T163_X23_insertion_only_link_basis_and_declarations"]),
    ("c10a_rendering_referent_unchecked", "D4 §8.4: declaration referent readable at commit", "upms/capture.py",
     [('if not is_id(d.get("referent_ref")) or not authz.readable(txn.conn, caller, d["referent_ref"]):',
       'if edit is None and (not is_id(d.get("referent_ref")) or not authz.readable(txn.conn, caller, d["referent_ref"])):')],
     ["test_T163_X23_insertion_only_link_basis_and_declarations"]),
    ("c10a_rendering_release_classes_dropped", "D4 §8.1: rendering inherits released classes",
     "upms/capture.py",
     [('if source.session_id is not None:\n            record_classes =',
       'if source.session_id is not None and edit is None:\n            record_classes =')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_marks_dropped", "D4 §8.1: marks add R and X", "upms/capture.py",
     [('input_modes = _note_runs(text, input_modes or [])', 'input_modes = _note_runs(text, [])')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_exposure_dropped", "D4 §13.3: rendering write records session exposure", "upms/capture.py",
     [('            release.exposure_edge(txn, rev, source.session_id)',
       '            if edit is None:\n                release.exposure_edge(txn, rev, source.session_id)')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_lacks_renders_edge", "R7.3: record original dependency", "upms/capture.py",
     [('            txn.insert("ancestry_edge", {"child_revision": rev, "parent_ref": edit.revision,',
       '            (lambda *_: None)("ancestry_edge", {"child_revision": rev, "parent_ref": edit.revision,')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_echoed", "D4 §10.10: do not echo submitted rendering", "upms/daemon.py",
     [('        return inst.delivery.acknowledge(caller=caller, operation=operation,',
       '        if adding_rendering:\n            ack["echo"] = edit.edits[0]["text"]\n'
       '        return inst.delivery.acknowledge(caller=caller, operation=operation,')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_unaccounted", "D4 §13.1: size-only accounting precedes the reply", "upms/release.py",
     [('    def fn(txn: Txn) -> dict:\n        txn._committer.require_local',
       '    if operation == "add_rendering":\n        return {}\n\n'
       '    def fn(txn: Txn) -> dict:\n        txn._committer.require_local')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_cleartext_payload", "D4 §9.6: encrypt the rendered text", "upms/capture.py",
     [('sealed = crypto.seal(key, committer.tenant_id, rev, "payload", text)',
       'sealed = text if edit is not None else crypto.seal(key, committer.tenant_id, rev, "payload", text)')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_cleartext_edits", "D4 §5.2: protect edit text and basis", "upms/capture.py",
     [('"sealed": txn.seal(rev, scope, "rendering",\n'
       '                                                        {"edits": edit.edits, "context_drawn_on": edit.context,\n'
       '                                                         "marks": logical["input_modes"]})',
       '"sealed": canonical.dumps(edit.logical())')],
     ["test_T163_MCP_accounted_capture_classes_lineage_and_encryption"]),
    ("c10a_rendering_uses_original_domain", "T163: rendering E1 terms bind the rendering domain", "upms/index.py",
     [("representation=span.representation).hex()", "representation=analyzer.ORIGINAL).hex()")],
     ["test_T163_rendering_representation_citation_and_reference"]),
    ("c10a_rendering_cites_itself", "T163: the route cites the original span", "upms/index.py",
     [('"revision": span.revision, "span": span.citation, "byte_range":',
       '"revision": span.revision, "span": span.ref, "byte_range":')],
     ["test_T163_rendering_representation_citation_and_reference"]),
    ("c10a_copied_text_reported_as_insertion", "T163: copied occurrences are excluded", "upms/index.py",
     [('not in copied) or None', 'not in copied or not rendering.intersects(hit, insertions)) or None')],
     ["test_T163_rendering_representation_citation_and_reference"]),
    ("c10a_copied_phrase_with_inserted_space_reported", "T163: project to check the copied occurrence",
     "upms/index.py",
     [('not in copied) or None', 'not in copied or rendering.intersects(hit, insertions)) or None')],
     ["test_T142_offline_segment_and_reference_agree"]),
    ("c10a_rendering_interpretation_claims_confirmation", "RT7: author's rendering stays unconfirmed",
     "upms/index.py",
     [('"act_state": "unconfirmed", "assessments": [],', '"act_state": "confirmed", "assessments": [],')],
     ["test_T163_rendering_representation_citation_and_reference"]),
    ("c10a_extract_only_issues", "D4 §9.1 item 4: extract every specified family", "upms/eq.py",
     [('        for match in pattern.finditer(decoded):',
       '        if kind != "issue":\n            continue\n        for match in pattern.finditer(decoded):')],
     ["test_T142_version_one_extractor_and_independent_oracle"]),
    ("c10a_extract_omits_issues", "T142: record issue references", "upms/eq.py",
     [('        for match in pattern.finditer(decoded):',
       '        if kind == "issue":\n            continue\n        for match in pattern.finditer(decoded):')],
     ["test_T142_version_one_extractor_and_independent_oracle"]),
    ("c10a_extractor_coordinates_are_characters", "D4 §9.1: preserve absolute UTF-8 byte ranges", "upms/eq.py",
     [('(byte_at[lo], byte_at[hi])', '(start + lo, start + hi)')],
     ["test_T142_version_one_extractor_and_independent_oracle"]),
    ("c10a_extractor_version_wrong", "D4 §9.1: version each extraction", "upms/eq.py",
     [('    version: str = VERSION', '    version: str = "unversioned"')],
     ["test_T142_version_one_extractor_and_independent_oracle"]),
    ("c10a_e2_keyed_value_stored_clear", "D4 §9.6: hash indexed E2 values", "upms/e2.py",
     [('        digest = term_hash(key, kind, value, self.segment.version)', '        digest = value')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_skips_canonical_confirmation", "D2 §4: check retrieved value against canonical bytes", "upms/e2.py",
     [('            value = payload[matched[0]:matched[1]].decode()', '            value = atom.value')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_omits_declared_values", "D4 §8.4: index declarations into E2", "upms/e2.py",
     [('if isinstance(value, str) and value:\n            yield domain,',
       'if isinstance(value, str) and value and domain != "declared":\n            yield domain,')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_omits_referents", "D4 §9.2: index recorded referents", "upms/e2.py",
     [('if isinstance(value, str) and value:\n            yield domain,',
       'if isinstance(value, str) and value and domain != "referent":\n            yield domain,')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_omits_tags", "D4 §9.2: index restriction tags", "upms/e2.py",
     [('for tag in metadata["tags"]:\n            yield "tag", tag, span.ref, ()',
       'for tag in ():\n            yield "tag", tag, span.ref, ()')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_implies_support", "T142: structural matches carry no assessment or support", "upms/e2.py",
     [('"kind": atom.kind, "extractor_version": eq.VERSION, "assessments": [], **extra}',
       '"kind": atom.kind, "extractor_version": eq.VERSION, "assessments": ["confirmed"], **extra}')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_omits_source_text", "T142: show the extraction beside its source", "upms/e2.py",
     [('"match_range": matched, "text": text,', '"match_range": matched, "text": value,')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_conjunction_becomes_union", "D2 §3.1: E2 composes with lexical predicates", "upms/e2.py",
     [('            if node.conjunction:', '            if False:')],
     ["test_T142_offline_segment_and_reference_agree"]),
    ("c10a_e2_wrong_key_looks_empty", "D4 §9.6: reject the wrong key as unavailable", "upms/e2.py",
     [('    if not hmac.compare_digest(index.key_check(lease.use(jobs.clock), tenant, scope, version, "E2"), check):',
       '    if False:')],
     ["test_T142_missing_wrong_key_and_pending_extraction_are_unavailable"]),
    ("c10a_e2_negation_treats_unprocessed_as_absent", "D2 §3.3: unprocessed structural atoms are unknown",
     "upms/e2.py",
     [('    pending = delta - result.evaluated', '    result.evaluated.update(delta)\n    pending = set()')],
     ["test_T142_missing_wrong_key_and_pending_extraction_are_unavailable"]),
    ("c10a_e2_extraction_receives_input_without_attempt", "F1-man: attempt before worker input", "upms/index_jobs.py",
     [('            self._record(txn, job, identity, "uncertain")',
       '            if tier != "E2":\n                self._record(txn, job, identity, "uncertain")')],
     ["test_F1_man_job_manifest_precedes_input_and_propagates_classes_tags"]),
    ("c10a_e2_classes_not_inherited", "F1-man: classes include all job inputs and M", "upms/index_jobs.py",
     [('"source_classes": job.classes, "restriction_tags": job.tags',
       '"source_classes": ["M"] if job.segment.tier == "E2" else job.classes, "restriction_tags": job.tags')],
     ["test_F1_man_job_manifest_precedes_input_and_propagates_classes_tags"]),
    ("c10a_e2_tags_not_inherited", "F1-man: output inherits the input tag union", "upms/index_jobs.py",
     [('"source_classes": job.classes, "restriction_tags": job.tags',
       '"source_classes": job.classes, "restriction_tags": [] if job.segment.tier == "E2" else job.tags')],
     ["test_F1_man_job_manifest_precedes_input_and_propagates_classes_tags"]),
    ("c10a_e2_rebuild_leaves_old_set", "X27: atomic rebuild replaces the published set", "upms/index_jobs.py",
     [('            if job.mode != APPEND and prior:', '            if job.mode != APPEND and prior and tier != "E2":')],
     ["test_T144_X27_E2_atomic_rebuild_and_pinned_snapshot"]),
    ("c10a_rebuild_cli_omits_e2", "D4 §9.5: expose the E2 rebuild command", "upms/cli.py",
     [('choices=["E1", "E2"]', 'choices=["E1"]')],
     ["test_S1_E2_rebuild_cli_preserves_tier_and_request_id"]),
    ("c10a_rendering_dependency_barrier_ignored", "CH-3: reject a rendering following a dependency barrier",
     "upms/lexical.py",
     [(' AND (ren.revision_id IS NULL OR NOT EXISTS (\n'
       '   SELECT 1 FROM serving.rendering_retired retired\n'
       '   WHERE retired.tenant_id = s.tenant_id AND retired.revision_id = s.revision_id\n'
       ' ))\n', '')],
     ["test_CH3_rendering_dependency_rejection_after_each_barrier"]),
    ("c10a_worker_fields_unbound", "S-1: E2 metadata can be read only for a manifest unit", "upms/index_jobs.py",
     [('if job.segment.tier != "E2" or unit not in job.units:', 'if job.segment.tier != "E2":')],
     ["test_S1_worker_fields_bound_to_E2_job_and_SQL_grants"]),
    ("c10a_worker_metadata_page_unbounded", "S-1: manifest input fits the worker protocol", "upms/index_jobs.py",
     [('encoded[offset:end].hex()', 'encoded[offset:].hex()')],
     ["test_S1_worker_fields_bound_to_E2_job_and_SQL_grants"]),
    ("c10a_worker_can_read_sealed_rendering", "S-1: restrict canonical rendering columns", "upms/db/migrations/0009_rendering_e2.sql",
     [('GRANT SELECT (tenant_id, revision_id, of_revision, of_span)',
       'GRANT SELECT (tenant_id, revision_id, of_revision, of_span, sealed)')],
     ["test_S1_worker_fields_bound_to_E2_job_and_SQL_grants"]),
]


# Increment 10a, round one.
MUTANTS += [
    ("c10a_e2_rendering_truth_only_insertions", "F-I10AC-01: record copied identifiers in the rendering",
     "upms/e2.py",
     [('            yield hit.kind, hit.value, hit.span, hit.byte_range',
       '            if not metadata["insertions"] or rendering.intersects(hit.byte_range, '
       '((p, p + n) for p, n in metadata["insertions"])):\n'
       '                yield hit.kind, hit.value, hit.span, hit.byte_range')],
     ["test_T142_offline_segment_and_reference_agree", "test_T163_nonzero_source_span_and_route_coordinates"]),
    ("c10a_e2_double_negation_drops_witnesses", "F-I10A-01: preserve positive witnesses through double negation",
     "upms/e2.py",
     [('    conjunction: bool\n    children: tuple',
       '    conjunction: bool\n    children: tuple\n    hide_facts: bool = False'),
      ('            return compile_(node.operand, not negated)',
       '            if isinstance(node.operand, lexical.Not):\n'
       '                return Formula(True, (compile_(node.operand.operand, negated),), True)\n'
       '            return compile_(node.operand, not negated)'),
      ('            if state:\n                matches =', '            if state and not node.hide_facts:\n                matches =')],
     ["test_T142_offline_segment_and_reference_agree"]),
    ("c10a_e1_copied_satisfaction_dropped", "F-I10A-01: copied-only satisfaction is reported at its original",
     "upms/index.py",
     [('if ref in rendered.satisfied and ref not in rendered.matches and source.ref not in out.matches:', 'if False:')],
     ["test_T142_offline_segment_and_reference_agree"]),
    ("c10a_mixed_copied_satisfaction_dropped", "F-I10A-01: mixed copied witnesses report their original",
     "upms/e2.py",
     [('if yes and ref not in matches and span.citation not in matches:', 'if False:')],
     ["test_T142_offline_segment_and_reference_agree"]),
    ("c10a_copied_source_classes_omitted", "F-I10AC-02: copied original classes are included",
     "upms/capture.py",
     [('                copied_classes.update(target.record_classes)\n', '')],
     ["test_T163_inherits_copied_R_without_prior_release"]),
    ("c10a_rendering_span_keeps_scalar_class", "F-I10AC-02: the effective rendering span class is the union",
     "upms/lexical.py",
     [('CASE WHEN ren.revision_id IS NULL THEN ARRAY[s.source_class] ELSE r.source_classes END',
       'ARRAY[s.source_class]')],
     ["test_T163_inherits_copied_R_without_prior_release"]),
    ("c10a_rendering_split_word_dropped", "F-I10AC-03: a new token need not overlap inserted bytes",
     "upms/index.py",
     [('not in copied) or None', 'not in copied and rendering.intersects(hit, insertions)) or None')],
     ["test_T142_offline_segment_and_reference_agree"]),
    ("c10a_extractor_restarts_inside_punctuation", "F-I10AC-04: avoid repeated scans of punctuated runs",
     "upms/eq.py",
     [('_COMPONENT = r"[\\w.~@+%-]++"', '_COMPONENT = r"[\\w.~@+%-]+"'),
      ('rf"(?<![\\w.~@+%/\\\\-])', 'rf"(?<![\\w/\\\\])')],
     ["test_T142_extractor_caps_candidates_and_finishes_punctuated_runs"]),
    ("c10a_extractor_candidate_unbounded", "F-I10AC-04: enforce the version-1 candidate bound",
     "upms/eq.py",
     [('if byte_at[hi] - byte_at[lo] > MAX_CANDIDATE_BYTES:', 'if False:')],
     ["test_T142_extractor_caps_candidates_and_finishes_punctuated_runs"]),
    ("c10a_worker_receives_sealed_fields", "F-I10AC-05: worker receives only needed fields", "upms/index_jobs.py",
     [('"insertions": insertions,', '"insertions": insertions,\n'
       '            "sealed": bytes(sealed[0]).hex() if sealed is not None else None,')],
     ["test_S1_worker_fields_bound_to_E2_job_and_SQL_grants"]),
    ("c10a_e2_via_enum_extended", "SC-I10AC-01: use original for canonical fields", "upms/e2.py",
     [('via = "original" if matched is None else "extraction"',
       'via = "declaration" if matched is None else "extraction"')],
     ["test_T142_exact_E2_provenance_values_and_reference"]),
    ("c10a_e2_insertions_via_extraction", "R7.3: rendered extraction names its representation path",
     "upms/e2.py",
     [('            via = "rendering_insertion"', '            via = "extraction"')],
     ["test_T142_offline_segment_and_reference_agree"]),
    ("c10a_status_omits_e2", "O-5: status reports E2 readiness", "upms/restore.py",
     [('for tier in ("e1", "e2"):', 'for tier in ("e1",):')],
     ["test_S1_status_and_migration_withhold_legacy_rendering_extent"]),
    ("c10a_migration_retains_incomplete_e2", "F-I10AC-01: old incomplete E2 bodies require rebuild",
     "upms/db/migrations/0010_rendering_extent.sql",
     [('DELETE FROM serving.e2_ready;', '')],
     ["test_S1_status_and_migration_withhold_legacy_rendering_extent"]),
    ("c10a_rendering_original_range_is_relative", "O-7: original citation bounds are payload-relative",
     "upms/index.py",
     [('"byte_range": (source.start, source.end),', '"byte_range": (0, source.end - source.start),')],
     ["test_T163_nonzero_source_span_and_route_coordinates"]),
    ("c10a_rebuild_ignores_redaction_edge", "O-8: exact rebuild honors the canonical redaction edge",
     "upms/db/migrations/0009_rendering_e2.sql",
     [("a.edge_kind = 'redaction_of'", "false AND a.edge_kind = 'redaction_of'")],
     ["test_CH3_rendering_dependency_rejection_after_each_barrier"]),
]


def check_anchors(src: str | Path, definitions=None) -> bool:
    """List every invalid anchor before running the control or any mutant."""
    definitions = MUTANTS if definitions is None else definitions
    sources = {}
    invalid = []
    for name, _, rel, edits, _ in definitions:
        if rel not in sources:
            try:
                sources[rel] = (Path(src) / rel).read_text()
            except (OSError, UnicodeError):
                sources[rel] = None
        source = sources[rel]
        for number, (anchor, replacement) in enumerate(edits, 1):
            count = source.count(anchor) if source is not None else 0
            if count != 1:
                invalid.append((name, rel, number, count))
            else:
                source = source.replace(anchor, replacement, 1)
    print(f"Anchor check: {len(definitions)} mutant definitions, {len(invalid)} invalid anchors.")
    for name, rel, number, count in invalid:
        print(f"{name} {rel} anchor {number}: expected 1 occurrence, found {count}")
    return not invalid


def main(out: str) -> int:
    src = os.path.join(ROOT, "src")
    if not check_anchors(src):
        return 2
    control_ok, control_count, control_failing, control_tail = run_suite(src)
    if not control_ok:
        print("control run failed:", control_tail, control_failing)
        return 2
    pg = subprocess.run([os.path.join(os.environ.get("UPMS_PG_BIN", ""), "postgres"), "-V"],
                        capture_output=True, text=True).stdout.strip()
    rows, bad = [], 0
    # Each mutant runs only these test modules if given (the control run is always the whole suite).
    # "Killed" still means its intended test failed; a mutant caught only elsewhere shows as not killed.
    modules = tuple(os.environ.get("UPMS_MUTANT_MODULES", "").split())
    only = os.environ.get("UPMS_MUTANT_PREFIX")    # run a subset, e.g. one increment's mutants
    for label, finding, rel, edits, intended in MUTANTS:
        if only and not label.startswith(tuple(only.split(","))):
            continue
        work = tempfile.mkdtemp(prefix="upmsmut")
        edit_digest = hashlib.sha256(repr(edits).encode()).hexdigest()[:12]
        try:
            shutil.copytree(src, os.path.join(work, "src"), ignore=shutil.ignore_patterns("__pycache__"))
            path = os.path.join(work, "src", rel)
            text = open(path).read()
            for a, b in edits:
                if text.count(a) != 1:
                    raise RuntimeError("mutant anchor changed since preflight")
                text = text.replace(a, b, 1)
            open(path, "w").write(text)
            passed, _count, failing, tail = run_suite(os.path.join(work, "src"), modules)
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
        f.write(f"- Control run: passed, {control_count} tests\n")
        f.write(f"- Tests run per mutant: {', '.join(f'`{m}`' for m in modules) if modules else 'the whole suite'}\n\n")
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
    if sys.argv[1:] == ["--check-anchors"]:
        sys.exit(0 if check_anchors(Path(ROOT) / "src") else 2)
    sys.exit(main(sys.argv[1]))
