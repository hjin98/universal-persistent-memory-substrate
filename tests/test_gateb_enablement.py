"""Gate B stage E through the installed entries on the stage M fixture."""

from contextlib import redirect_stderr
from dataclasses import replace
from hashlib import sha256
from io import StringIO
import json
import os
import unittest
from unittest.mock import patch

from upms import daemon, gateb_entry as entry, gateb_host as host, gateb_lock as locks
from upms import gateb_protocol as model
from upms.gateb_ledger import Chains, LedgerStore

from . import test_gateb_integration as integration
from . import test_gateb_owner as owner_fixture
from .test_gateb_host import put


OUTER = "gate_b_enablement_closed"
INNER = "protected_transaction_held_by_b0d"


class Enablement(unittest.TestCase):
    def host(self, *, enroll=True):
        fixture = integration.EnrolledHost()
        self.addCleanup(fixture.doCleanups)
        fixture.build_host()
        fixture.simulate_kernel()
        if enroll:
            fixture.enroll()
        return fixture

    def daemon_refuses(self, fixture, reason, *, before_postmaster=True):
        with (patch.object(daemon, "disable_dumps"),
              patch.object(daemon, "_run_instance") as run,
              patch.object(daemon, "_enrolled_postmaster", wraps=daemon._enrolled_postmaster) as probe,
              patch.object(entry, "refusal", wraps=entry.refusal) as refused,
              redirect_stderr(StringIO()) as stderr):
            self.assertEqual(daemon.main(["--config", str(fixture.config_file)]), 3, stderr.getvalue())
            self.assertIn((reason,), [call.args for call in refused.call_args_list], stderr.getvalue())
            run.assert_not_called()
            if before_postmaster:
                probe.assert_not_called()

    def policy_socket_control(self, fixture):
        before = self.stores(fixture)
        with fixture.backup_endpoint() as backup:
            backup.rmdir()
            backup.symlink_to(fixture.stage, target_is_directory=True)
            integration.check_configured_socket_parents(
                self, fixture, lambda: self.daemon_refuses(fixture, "target_allocation_unproved"))
            self.assertEqual(self.stores(fixture), before)
            self.daemon_refuses(fixture, "host_memory_policy_violated")

    def test_layout_startup_in_process_refuses_aliased_backup(self):
        fixture = self.host()
        with (fixture.backup_endpoint() as backup,
              patch.object(daemon, "disable_dumps"),
              patch.object(daemon, "_enrolled_postmaster", return_value=True),
              patch.object(daemon, "_run_instance", return_value=0) as run):
            self.assertEqual(daemon.main(["--config", str(fixture.config_file)]), 0)
            run.assert_called_once()
            backup.rmdir()
            backup.symlink_to(fixture.stage, target_is_directory=True)
            self.daemon_refuses(fixture, "target_allocation_unproved", before_postmaster=False)

    def stores(self, fixture):
        owner = fixture.owner
        return fixture.preparation_stores(), owner.snapshot_files(), owner.commands.read_bytes()

    def switch(self, fixture, value):
        with locks.acquire(fixture.root, actor="O", mode="exclusive", fixture=True):
            put(fixture.owner.public / "gate-b-enable", value + "\n")

    def test_G01_first_enrollment_refuses_before_pending_and_before_append(self):
        fixture = self.host(enroll=False)
        owner = fixture.owner
        self.switch(fixture, "disabled")
        before = self.stores(fixture)
        owner.invoke("authorize", integration.ENROLLMENT, status=1, reason="Gate B enrollment switch closed")
        self.assertEqual(self.stores(fixture), before)

        self.switch(fixture, "enabled")
        owner.invoke("authorize", integration.ENROLLMENT)
        self.assertEqual(owner.read().enrollment[-1], "pending")
        self.switch(fixture, "disabled")
        before = self.stores(fixture)
        fixture.command("--enroll", status=3, reason=OUTER)
        self.assertEqual(self.stores(fixture), before)
        self.switch(fixture, "enabled")
        self.assertEqual(fixture.command("--enroll"), {"state": "enrollment_recorded"})
        self.switch(fixture, "disabled")
        before = self.stores(fixture)
        owner.invoke("activate", status=1, reason="Gate B enrollment switch closed")
        self.assertEqual(self.stores(fixture), before)
        self.switch(fixture, "enabled")
        owner.invoke("activate")

    def test_G02_fresh_installed_owner_and_supervisor_refusals(self):
        fixture = self.host()
        owner = fixture.owner
        before = self.stores(fixture)
        for operation in (
            "rekey", "retire", "close", "destroy", "withdraw-retirement-readiness",
            "close-requested-mapping", "record-request-completion", "retirement-completion",
            "remove-acknowledged-request", "publish-retirement-request", "adopt",
            "close-dependent-successor", "remove-partial-nonce-temporary", "setup", "teardown",
        ):
            args = (operation, "verify") if operation == "rekey" else (operation,)
            with self.subTest(operation=operation):
                owner.invoke(*args, status=1, reason="B-0d")
                self.assertEqual(self.stores(fixture), before)
        self.daemon_refuses(fixture, INNER, before_postmaster=False)
        # Independent same-boot installed open is allowed and keeps admission valid.
        owner.invoke("open", installed=True)
        self.assertEqual(owner.read().boot_state, (owner_fixture.BOOT, "ready"))
        with fixture.ordinary() as enrolled:
            self.assertTrue(enrolled)

    def test_G02_open_holds_for_pgdata_alias_inside_live_quota_scope(self):
        fixture = self.host()
        owner = fixture.owner
        pg = fixture.live / "pg"
        hidden = fixture.root / "stopped-pg"
        pg.rename(hidden)
        pg.symlink_to(hidden, target_is_directory=True)
        owner.reboot()
        owner.invoke("open", installed=True, status=1, reason="held: symlink in project quota scope")
        self.assertEqual(owner.read().boot_state, (owner.boot.read_text().strip(), "booting"))
        fixture.require_ordinary_hold()

    def test_W01_installed_owner_bytes_model_and_lock_binding(self):
        fixture = self.host()
        owner = fixture.owner
        unit = owner.unit.read_text()
        self.assertIn("ExecStart=/usr/local/sbin/upms-luks open --owner-user fixture-owner\n", unit)
        self.assertEqual(owner.installed.read_bytes(), owner.source.read_bytes())
        self.assertEqual(owner.unit.stat().st_uid, os.geteuid())
        owner.invoke("open", installed=True)
        before = self.stores(fixture)
        for name in ("gateb_protocol.py", "gateb_lock.py"):
            path = owner.code / name
            raw = path.read_bytes()
            for fault, reason in (("missing", name), ("hash", "SHA-256 mismatch"),
                                  ("mode", "untrusted file")):
                with self.subTest(name=name, fault=fault):
                    try:
                        if fault == "missing":
                            path.unlink()
                        elif fault == "hash":
                            path.write_bytes(raw + b"\n")
                        else:
                            path.chmod(0o666)
                        owner.invoke("open", installed=True, status=1, reason=reason)
                        self.assertEqual(self.stores(fixture), before)
                    finally:
                        path.write_bytes(raw)
                        path.chmod(0o644)
        try:
            owner.unit.write_text(unit.replace("fixture-owner", "different-owner"))
            owner.invoke("open", installed=True, status=1, reason="owner account differs")
            self.assertEqual(self.stores(fixture), before)
        finally:
            owner.unit.write_text(unit)

    def test_G03_published_request_teardown_and_close_prefixes(self):
        fixture = self.host()
        owner = fixture.owner
        current = next(row for row in owner.read().current if row.name == "verify")
        fields = ["request-e", integration.ENROLLMENT, "1", "verify", "1", current.filesystem_uuid, "a" * 64]
        row = "\t".join(fields) + "\n"
        public_request = put(fixture.root / "requests/request-e.tsv", row)
        supervisor_request = put(fixture.root / ".local/state/upms/retire-requests/request-e.tsv", row)
        for closed in (True, False):
            self.switch(fixture, "disabled" if closed else "enabled")
            self.daemon_refuses(fixture, OUTER if closed else INNER)
            fixture.command("--reconcile-gate-b", status=3, reason=OUTER if closed else INNER)
            before = self.stores(fixture)
            owner.invoke("open", installed=True, status=1, reason="retirement or close-dependent successor")
            self.assertEqual(self.stores(fixture), before)
            self.assertEqual((public_request.read_text(), supervisor_request.read_text()), (row, row))
        public_request.unlink()
        supervisor_request.unlink()

        pending = put(owner.public / "teardown.tsv", "legacy challenge\n")
        before = self.stores(fixture)
        self.daemon_refuses(fixture, INNER)
        owner.invoke("open", installed=True, status=1, reason="resumed teardown")
        owner.invoke("teardown", status=1, reason="enrolled setup or teardown")
        self.assertEqual(pending.read_text(), "legacy challenge\n")
        self.assertEqual(self.stores(fixture), before)
        pending.unlink()

        saved = json.loads(owner.state.read_bytes())
        saved["requests"][fields[0]] = {"fields": fields, "boot": owner_fixture.BOOT, "step": "intent"}
        owner.state.write_bytes(model._record_bytes(saved) + b"\n")
        intent = "\t".join(("intent", *fields, owner_fixture.BOOT)) + "\n"
        owner.manifest.write_text(owner.manifest.read_text().replace("policy_guard\t", intent + "policy_guard\t"))
        manifest = owner.read()
        self.assertEqual(manifest.enrollment[1], integration.ENROLLMENT)
        self.assertEqual(manifest.intents, (host.parse_retirement_request(row.encode(), owner_fixture.BOOT),))
        observe_readiness = locks.observe_readiness

        def check_readiness(acquisition):
            observation = observe_readiness(acquisition)
            self.assertEqual(observation.reason, "ready: owner lifecycle or policy incident pending")
            return observation

        for physical in ("usable", "unmounted", "absent"):
            with self.subTest(physical=physical):
                if physical == "unmounted":
                    owner.unmount_observation("verify")
                elif physical == "absent":
                    owner.discard_verify_mapping()
                fixture.project_mountinfo()
                before = self.stores(fixture)
                with (patch.object(locks, "observe_readiness", side_effect=check_readiness) as readiness,
                      patch.object(LedgerStore, "compare_and_append") as append):
                    self.daemon_refuses(fixture, "readiness_unproved", before_postmaster=False)
                    readiness.assert_called_once()
                    append.assert_not_called()
                owner.invoke("open", installed=True, status=1, reason="interrupted_close")
                owner.invoke("rekey", fields[0], status=1, reason="B-0d")
                self.assertEqual(self.stores(fixture), before)
        owner.assert_no_close()

    def test_G03d_interrupted_open_holds_in_its_own_fixture(self):
        fixture = self.host()
        owner = fixture.owner
        owner.seed_interrupted_open()
        owner.unmount_observation("verify")
        fixture.project_mountinfo()
        self.assertTrue((fixture.paths.dev / "mapper/upms-verify").exists())
        self.assertFalse(owner.read().intents)
        before = self.stores(fixture)
        owner.invoke("open", installed=True, status=1, reason="unpublished_mapping_unverified")
        self.daemon_refuses(fixture, "readiness_absent", before_postmaster=False)
        after = self.stores(fixture)
        self.assertEqual(after[:2], before[:2])
        self.assertTrue(all(row.startswith((b"findmnt ", b"blkid ", b"dumpe2fs "))
                            for row in after[2][len(before[2]):].splitlines()))
        owner.assert_no_close()

    def test_G03e_G03f_ledger_request_and_completed_prefixes_stay_held(self):
        fixture = self.host()
        owner = fixture.owner
        cases = integration.cases
        with fixture.supervised() as (supervisor, target, observe):
            initial = supervisor.adapter.ordinary(target, supervisor.lock, observe).observation
        role = model.PROFILE_SCRATCH[0]
        original_evidence = cases.evidence

        def supplied_evidence(state, *args, **kwargs):
            return replace(original_evidence(state, *args, **kwargs), owner_line=initial.enrollment)

        # The selected/request/completion histories cannot be produced by the
        # installed pre-B-0d entries. Bind supplied 11i histories to M's line.
        with patch.object(cases, "evidence", supplied_evidence):
            selected = cases.select(cases.observe_trace(initial, None, "no target write"))
            removed = cases.act(selected, model.Action.REMOVE_PATHS, role)
            requested = cases.act(removed, model.Action.REQUEST, role)
            self.assertIs(cases.classify(requested).step.operation, model.Operation.PUBLISH_RETIREMENT_REQUEST)
            completed = cases.complete_role(selected, role, adopt=False)
            acknowledged = cases.act(completed, model.Action.ADOPT, role)
            self.assertIs(cases.classify(acknowledged).step.operation, model.Operation.REMOVE_ACKNOWLEDGED_REQUEST)
        fixture.ledger.write_bytes(Chains(requested.ledger, requested.policy_log).encode())
        before = self.stores(fixture)
        self.daemon_refuses(fixture, INNER)
        owner.invoke("open", installed=True, status=1, reason="retirement or close-dependent successor")
        self.assertEqual(self.stores(fixture), before)
        self.assertFalse((owner.root / "requests").exists())
        self.assertFalse((owner.root / ".local/state/upms/retire-requests").exists())

        request = model._slot(completed, role).request
        fields = [request.identity, request.enrollment, str(request.attempt), "verify",
                  str(request.generation), request.filesystem, request.removal_digest]
        row = "\t".join(fields) + "\n"
        private = json.loads(owner.state.read_bytes())
        generation = private["volumes"]["verify"][0]
        generation.update(step="retired", reason="rekey", request=request.identity)
        private["requests"][request.identity] = {"fields": fields, "boot": owner_fixture.BOOT, "step": "completed"}
        owner.state.write_bytes(model._record_bytes(private) + b"\n")
        manifest = owner.manifest.read_text().splitlines(keepends=True)
        retired = f"ret\tverify\t1\t{request.filesystem}\t{generation['at']}\trekey\t{request.identity}\tno\n"
        done = "\t".join(("done", *fields, owner_fixture.BOOT)) + "\n"
        prefix = "".join(retired if line.startswith("cur\tverify\t") else line for line in manifest)
        owner.manifest.write_text(prefix.replace("policy_guard\t", done + "policy_guard\t"))
        manifest = owner.read()
        self.assertEqual(manifest.enrollment[1], integration.ENROLLMENT)
        self.assertEqual(manifest.completions, (host.parse_retirement_request(row.encode(), owner_fixture.BOOT),))
        path = put(owner.root / "requests" / (request.identity + ".tsv"), row)
        supervisor_path = put(owner.root / ".local/state/upms/retire-requests" / path.name, row)
        for cut in (completed, acknowledged):
            with self.subTest(acknowledged=cut == acknowledged):
                fixture.ledger.write_bytes(Chains(cut.ledger, cut.policy_log).encode())
                before = self.stores(fixture)
                with (patch.object(entry._Entry, "_require_no_retirement_requests", autospec=True,
                                   side_effect=entry._Entry._require_no_retirement_requests) as requests,
                      patch.object(LedgerStore, "compare_and_append") as append):
                    self.daemon_refuses(fixture, INNER)
                    requests.assert_called_once()
                    append.assert_not_called()
                owner.invoke("open", installed=True, status=1, reason="close completion or successor")
                if cut == completed:
                    owner.invoke("adopt", status=1, reason="B-0d")
                self.assertEqual(self.stores(fixture), before)
                self.assertEqual((path.read_text(), supervisor_path.read_text()), (row, row))

    def test_G04_supplied_same_boot_abandoned_open_accounting(self):
        fixture = self.host()
        owner = fixture.owner
        reserved = owner.seed_interrupted_open()
        owner.discard_verify_mapping()
        owner.invoke("open", installed=True)
        final = owner.read()
        prior, = (row for row in final.retired if row.name == "verify")
        current, = (row for row in final.current if row.name == "verify")
        self.assertEqual((prior.reason, prior.generation, prior.filesystem_uuid),
                         ("abandoned-open", 1, reserved))
        self.assertEqual(current.protection.generation, 2)
        self.assertNotEqual(current.filesystem_uuid, reserved)
        self.assertEqual(owner.boot.read_text().strip(), owner_fixture.BOOT)
        self.assertEqual(owner.trace_rows()[-1], "observe-publish_readiness")
        owner.assert_no_close()

    def test_W24a_automatic_policy_before_readiness_and_ordinary(self):
        fixture = self.host()
        owner = fixture.owner
        before = self.stores(fixture)
        self.daemon_refuses(fixture, INNER, before_postmaster=False)
        self.assertEqual(self.stores(fixture), before)

        owner.ready.write_text("unproved marker\n")
        mountinfo = fixture.paths.proc / "self/mountinfo"
        mountinfo.write_bytes(mountinfo.read_bytes().splitlines(keepends=True)[0])
        owner.pattern.write_text("|fixture-pipe\n")
        original = fixture.read()

        real_append = LedgerStore.compare_and_append

        def failed_append(store, tails, row, lease, *, policy, point):
            def fail(label):
                if label == "ledger-before-file-sync":
                    raise OSError("fixture POLICY sync fault")
                point(label)

            return real_append(store, tails, row, lease, policy=policy, point=fail)

        with patch.object(LedgerStore, "compare_and_append", failed_append):
            self.daemon_refuses(fixture, "target_allocation_unproved")
        self.assertEqual(fixture.read(), original)

        self.policy_socket_control(fixture)
        after = fixture.read()
        witness, = after.policy.records
        ordered = tuple((f"scratch:{row.name}", row.protection.generation)
                        for row in owner.read().current if row.name != "instance")
        sample = tuple(host.sample_memory_policy(fixture.paths).values())
        payload = dict(domain="upms.gate-b.attestation", version=1, check=model.Check.POLICY.value, origin="supervisor",
                       instance=owner.read().enrollment[0], enrollment=integration.ENROLLMENT,
                       incident=witness.data[0], affected=ordered, statuses=sample)
        self.assertEqual(witness.data[1:], (ordered, sha256(model._record_bytes(payload)).hexdigest(), "supervisor"))
        self.assertRegex(witness.data[0], r"^[0-9a-f]{64}$")
        self.assertEqual(after.ledger, original.ledger)
        self.assertEqual(owner.ready.read_text(), "unproved marker\n")
        self.daemon_refuses(fixture, "supervisor_policy_sample_unverified")
        self.assertEqual(fixture.read(), after)

    def test_W24b_automatic_owner_first_witness_and_projection(self):
        fixture = self.host()
        owner = fixture.owner
        owner.pattern.write_text("|fixture-pipe\n")
        original = fixture.read()
        owner.invoke("policy-check", status=1, reason="core pattern")
        self.assertFalse(owner.ready.exists())
        self.policy_socket_control(fixture)
        after = fixture.read()
        witness, = after.policy.records
        incident = owner.read().incident
        self.assertEqual((witness.data[0], witness.data[1]),
                         (incident.identity, tuple((f"scratch:{name}", gen) for name, gen in incident.affected)))
        self.assertEqual(len(witness.data), 3)
        self.assertEqual(after.ledger, original.ledger)
        owner.invoke("project-policy")
        self.assertIn((witness.digest, witness.data[0], "owner_tool"), owner.read().policy_receipts)
        self.assertFalse(owner.ready.exists())
        fixture.require_ordinary_hold()

    def test_W24b_automatic_owner_first_with_clean_supervisor_sample(self):
        fixture = self.host()
        owner = fixture.owner
        original = fixture.read()
        clean_pattern = owner.pattern.read_bytes()
        owner.pattern.write_text("|fixture-pipe\n")
        owner.invoke("policy-check", status=1, reason="core pattern")
        incident = owner.read().incident
        self.assertIsNotNone(incident)
        self.assertFalse(owner.ready.exists())
        self.assertEqual(fixture.read(), original)

        owner.pattern.write_bytes(clean_pattern)
        self.assertEqual(set(host.sample_memory_policy(fixture.paths).values()), {host.Status.OK})
        self.daemon_refuses(fixture, "host_memory_policy_violated")
        after = fixture.read()
        self.assertEqual(after.ledger, original.ledger)
        self.assertEqual(after.policy.records[:-1], original.policy.records)
        witness = after.policy.records[-1]
        self.assertEqual(witness.kind, "policy_taint_observed")
        affected = tuple((f"scratch:{name}", generation) for name, generation in incident.affected)
        self.assertEqual(witness.data[:2], (incident.identity, affected))
        self.assertEqual(len(witness.data), 3)
        self.assertEqual(owner.read().incident, incident)
        self.assertFalse(owner.ready.exists())

    def test_W40_and_OD4_on_separate_never_enrolled_same_boot_setups(self):
        for branch in ("teardown", "unobservable", "od4"):
            with self.subTest(branch=branch):
                owner = owner_fixture.Owner()
                self.addCleanup(owner.doCleanups)
                owner.setUp()
                owner.invoke("setup")
                with locks.acquire(owner.root, actor="O", mode="exclusive", fixture=True):
                    put(owner.public / "gate-b-enable", "enabled\n")
                self.assertIsNone(owner.read().enrollment)
                if branch == "teardown":
                    owner.invoke("teardown")
                    self.assertFalse(any(owner.store.iterdir()))
                    self.assertFalse(owner.unit.exists())
                elif branch == "unobservable":
                    owner.unmount_observation("verify")
                    owner.assert_teardown_held("setup mount or mount intent unverified: verify")
                else:
                    backing = owner.store / "instance.img"
                    before = backing.stat().st_ino, sha256(backing.read_bytes()).digest()
                    owner.invoke("restore", "instance")
                    self.assertFalse(owner.ready.exists())
                    owner.assert_owner_steps("record_owner_restore")
                    self.assertEqual(owner.read().restores[0].serial, 1)
                    self.assertEqual((backing.stat().st_ino, sha256(backing.read_bytes()).digest()), before)
                self.assertEqual(owner.boot.read_text().strip(), owner_fixture.BOOT)

    def test_W04k_W34b_supplied_exact_disposition_at_installed_entries(self):
        fixture = self.host()
        owner = fixture.owner
        fixture.command()
        for _ in range(4):
            fixture.command("--reconcile-gate-b")
        baseline = fixture.read()
        old = next(row for row in owner.read().current if row.name == "verify")
        old_uuid = old.filesystem_uuid
        former = f"ret\tverify\t1\t{old_uuid}\t{old.opened_utc}\trestart\t-\tno\n"
        fresh_uuid = owner_fixture.fs_uuid(91)
        manifest = []
        for row in owner.manifest.read_text().splitlines(keepends=True):
            if row.startswith("cur\tverify\t1\t"):
                manifest.append(former)
                row = row.replace("cur\tverify\t1\t", "cur\tverify\t2\t").replace(old_uuid, fresh_uuid)
            manifest.append(row)
        prefix = "".join(manifest)
        owner.manifest.write_text(prefix)
        owner.serials.write_text(owner.serials.read_text().replace("generation_serial\tverify\t2\n",
                                                                 "generation_serial\tverify\t3\n"))
        put(fixture.paths.sys / "block/dm-1/fs", fresh_uuid + "\n")
        owner.ready.unlink()

        self.daemon_refuses(fixture, "readiness_absent", before_postmaster=False)
        self.assertEqual(fixture.read(), baseline)
        proof = "b" * 64
        fields = (integration.ENROLLMENT, "1", "verify", "1", old_uuid, "no", "-",
                  "mapping-unavailable", "-", proof)
        conflict = (fields[0], "2", *fields[2:])
        owner.manifest.write_text(prefix + "\t".join(("disposition", *fields)) + "\n")
        mountinfo = fixture.paths.proc / "self/mountinfo"
        mounted = mountinfo.read_bytes()
        try:
            # Keep the verified instance and other scratch mounts. Only the
            # diag mount is unavailable while its mapper still exists.
            mountinfo.write_bytes(b"".join(row for row in mounted.splitlines(keepends=True)
                                          if os.fsencode(fixture.paths.mounts / "diag") not in row))
            self.assertTrue((fixture.paths.dev / "mapper/upms-diag").exists())
            self.daemon_refuses(fixture, "target_allocation_unproved")
            self.assertEqual(fixture.read(), baseline)
        finally:
            mountinfo.write_bytes(mounted)
        for record, reason in ((conflict, "owner_disposition_authorization_missing"),
                               (fields, "gate_b_reconciliation_advanced")):
            with self.subTest(attempt=record[1]):
                owner.manifest.write_text(prefix + "\t".join(("disposition", *record)) + "\n")
                self.daemon_refuses(fixture, reason)
                if record == conflict:
                    self.assertEqual(fixture.read(), baseline)
        after = fixture.read()
        self.assertEqual(after.ledger.records[:-1], baseline.ledger.records)
        last = after.ledger.records[-1]
        self.assertEqual((last.kind, last.attempt, last.data),
                         ("owner_disposition", 1, ("scratch:verify", 1, False, "", "mapping-unavailable", "", proof)))
        self.assertEqual(after.policy, baseline.policy)
        self.daemon_refuses(fixture, "directory_continuity_unproved")
        fixture.command("--reconcile-gate-b", status=3, reason="directory_continuity_unproved")
        self.assertEqual(fixture.read(), after)
        fixture.require_ordinary_hold()
        self.assertFalse(owner.ready.exists())
        self.assertEqual(owner.boot.read_text().strip(), owner_fixture.BOOT)
