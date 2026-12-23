"""Fixture filesystem effects with supplied 11i attempt histories."""

from contextlib import ExitStack, contextmanager
from dataclasses import replace
import errno
import os
import signal
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from tests import test_gateb_adapter as b1
from tests import test_gateb_protocol as cases
from upms import gateb_adapter as adapter
from upms import gateb_lock as locks, gateb_nonce as n, gateb_protocol as p
from upms import gateb_recovery as recovery, upgrade, upgrade_custody
from upms.errors import UpmsError
from upms.gateb_b0d_launch import LIVE_PG
from upms.gateb_ledger import Chains, LedgerStore
from upms.gateb_owner_records import read_owner_records


NAMES = {role: (".upms-nonce", ".upms-nonce.tmp") for role in p.ROLES}


class NonceFixture(unittest.TestCase):
    def setUp(self):
        self.held = self.enterContext(ExitStack())
        self.fx = b1.AdapterFixture()
        self.addCleanup(self.fx.doCleanups)
        self.fx.setUp()
        self.fx.seed_manifest()  # Actual owner configuration remains unenrolled.
        self.scope_observations = {}
        for role in p.PROFILE_SCRATCH:
            prior, fd = self.fx.pins[role]
            allocation = role.removeprefix("scratch:")
            path = self.fx.root / "mnt/upms" / allocation
            path.parent.mkdir(parents=True, exist_ok=True)
            prior.rename(path)
            self.fx.pins[role] = path, fd
            info = os.fstat(fd)
            self.scope_observations[role] = SimpleNamespace(
                protection=SimpleNamespace(allocation=allocation), scratch_scopes={"fixture": True},
                storage_root_inode=info.st_ino, device=(os.major(info.st_dev), os.minor(info.st_dev)))
        verify = self.fx.verify_ready

        def verify_ready(acquisition, raw):
            boot, rows, _ = verify(acquisition, raw)
            return boot, rows, tuple(self.scope_observations.values())

        self.fx.verify_ready = verify_ready
        self.fx.connect()
        self.endpoints = self.held.enter_context(ExitStack())
        self.endpoint = self.fx.root / "run" / "private" / "postgres"
        self.cutover, self.lease = (self.endpoints.enter_context(
            locks.acquire(self.endpoint.parent, self.endpoint, actor="S", mode="exclusive", scope=name))
            for name in (".cutover", ".lease"))
        self.assertEqual(self.fx.next().reason, "no_owner_authorization")
        self.basis = cases.act(cases.enroll(self.fx.actual()), p.Action.PREPARE)
        while cases.classify(self.basis).step.operation is not p.Operation.BEGIN_NONCE_REGISTRATION:
            self.basis = cases.assert_edge(self.basis, cases.classify(self.basis).step)
        self.fx.write_chains(self.basis)
        self.fx.write_peers(adapter._projection(self.basis.container))
        self.publisher = self.new_publisher()
        self.held.enter_context(patch.object(self.fx.adapter, "_snapshot", side_effect=self.snapshot))

    def new_publisher(self, paths=NAMES):
        return n.NoncePublisher(self.fx.adapter, self.fx.acquisition, self.endpoint, self.cutover, self.lease,
                                self.fx.observe, paths)

    def snapshot(self, target, acquisition, observe, *, store=None, **_):
        """Inject only the absent prerequisite producers at this lower seam."""
        measured = observe(target, acquisition)
        store = store or LedgerStore(self.fx.path, acquisition)
        chains = store.read()
        session = measured.descriptor_session.revalidate(acquisition)
        state = replace(self.basis, ledger=chains.ledger, policy_log=chains.policy, descriptor_session=session,
                        container=replace(self.basis.container, directories=measured.directories),
                        scratches=tuple(replace(slot, directory=raw.directory)
                                        for slot, raw in zip(self.basis.scratches, measured.scratches, strict=True)),
                        nonce_sync=measured.nonce_sync)
        return state, self.fx.attest(state, acquisition), store

    def path(self, *, temporary=False, role="live"):
        return self.fx.pins[role][0] / NAMES[role][int(temporary)]

    def decision(self):
        return self.fx.adapter.reconcile_one(self.fx.target, self.fx.acquisition, self.publisher.observed_inputs)

    def effect(self, operation, *, point=lambda _: None):
        decision = self.decision()
        self.assertIsNotNone(decision.plan, decision.reason)
        plan = decision.plan
        self.assertIs(plan.step.operation, operation)
        if operation in n._PHYSICAL:
            return self.publisher.execute(plan, point=point)
        return self.fx.adapter.execute(plan, self.publisher.observed_inputs, self.fx.acquisition)

    def file_prefix(self, raw, *, temporary=True, role="live"):
        path = self.path(temporary=temporary, role=role)
        path.touch(mode=0o600)
        path.write_bytes(raw)

    def begin(self):
        self.effect(p.Operation.BEGIN_NONCE_REGISTRATION)
        row = self.decision().plan.step.before.ledger.records[-1]
        return bytes.fromhex(row.data[1])

    def finish_live(self, *, temporary=True, create=True):
        if temporary:
            if create:
                self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
            self.effect(p.Operation.SYNC_NONCE_TEMPORARY)
            self.effect(p.Operation.RENAME_NONCE)
        self.effect(p.Operation.SYNC_VISIBLE_NONCE)
        self.effect(p.Operation.SYNC_NONCE_DIRECTORY)
        self.effect(p.Operation.MARK_REGISTERED)

    def reacquire_pins(self):
        self.fx.session = self.fx.enterContext(self.fx.session_for(self.fx.acquisition))
        self.publisher = self.new_publisher()

    def pg_pin(self):
        pg = self.fx.pins["live"][0] / "pg"
        pg.mkdir(mode=0o700)
        fd = os.open(pg, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        self.addCleanup(os.close, fd)
        self.fx.pins[LIVE_PG] = pg, fd
        self.reacquire_pins()
        return pg, fd

    def test_W04e_W16_absent_complete_temporary_and_visible_final_resume(self):
        value = self.begin()
        self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        self.assertEqual(self.path(temporary=True).read_bytes(), value)
        self.effect(p.Operation.SYNC_NONCE_TEMPORARY)
        self.publisher = self.new_publisher()  # Fresh publisher carries no temp-sync receipt.
        self.effect(p.Operation.SYNC_NONCE_TEMPORARY)
        self.effect(p.Operation.RENAME_NONCE)
        self.assertFalse(self.path(temporary=True).exists())
        self.assertEqual(self.path().read_bytes(), value)
        self.effect(p.Operation.SYNC_VISIBLE_NONCE)
        self.effect(p.Operation.SYNC_NONCE_DIRECTORY)
        self.reacquire_pins()                 # Same host, newly pinned session.
        self.effect(p.Operation.RESUME_NONCE_REGISTRATION)
        self.finish_live(temporary=False)
        self.assertIs(self.decision().plan.step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)

    def test_W04e_same_bytes_new_temporary_inode_requires_resync(self):
        value = self.begin()
        self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        self.effect(p.Operation.SYNC_NONCE_TEMPORARY)
        path = self.path(temporary=True)
        old = path.with_name(path.name + ".old")
        path.rename(old)
        self.file_prefix(value)
        self.assertNotEqual(old.stat().st_ino, path.stat().st_ino)
        self.effect(p.Operation.SYNC_NONCE_TEMPORARY)
        self.effect(p.Operation.RENAME_NONCE)
        self.finish_live(temporary=False)
        self.assertEqual(self.path().read_bytes(), value)

    def test_W44a_actual_registration_and_projection_files_leave_inventory_absent(self):
        self.begin()
        self.finish_live()
        self.effect(p.Operation.BEGIN_NONCE_REGISTRATION)
        self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        observed = self.publisher.observed_inputs(self.fx.target, self.fx.acquisition)
        self.assertIn(self.path(), tuple(self.fx.pins["live"][0].iterdir()))
        self.assertTrue(self.path(role="stage", temporary=True).is_file())
        inventory = recovery.observe_inventory(self.fx.acquisition, observed, self.endpoint,
                                                self.cutover, self.lease, None)
        self.assertEqual(inventory.present, ())
        self.assertFalse(inventory.custody_view().unknown)

    def test_nonce_rejects_reserved_recovery_and_projection_names(self):
        for name in ("upms-b8-" + "a" * 64 + "-1.upmsimg", "upms-b8-incomplete",
                     "upgrade-incomplete", ".upms-b1-authority-" + "0" * 24 + ".tmp",
                     ".upms-b1-unknown"):
            for names in ((name, NAMES["custody"][1]), (NAMES["custody"][0], name)):
                with self.subTest(names=names), self.assertRaisesRegex(p.Refused, "nonce_names_unverified"):
                    self.new_publisher({**NAMES, "custody": names})

    def test_nonce_rechecks_descriptor_session_between_validation_and_effect(self):
        self.begin()
        plan = self.decision().plan
        # Emulate session replacement at the publisher's last check after the adapter returned.
        revalidate = self.fx.session.revalidate
        current = revalidate(self.fx.acquisition)
        changed = False

        def validate(*args):
            nonlocal changed
            if checked.call_count == 3:
                changed = True

        def revalidate_session(acquisition):
            value = revalidate(acquisition)
            return current + 1 if changed else value

        with (patch.object(self.fx.adapter, "validate", side_effect=validate) as checked,
              patch.object(self.fx.session, "revalidate", side_effect=revalidate_session)):
            with self.assertRaisesRegex(p.Refused, "nonce_pin_unproved"):
                self.publisher.execute(plan)
        self.assertFalse(self.path(temporary=True).exists())
        self.finish_live()

    def test_nonce_writer_lost_before_effect_holds_and_can_retry(self):
        self.begin()
        serialize = LedgerStore.serialize

        @contextmanager
        def interrupted(store):
            with serialize(store) as writer:
                with patch.object(writer, "check", side_effect=locks.LockUnavailable("fixture writer lost")):
                    yield writer

        with patch.object(LedgerStore, "serialize", interrupted):
            with self.assertRaisesRegex(locks.LockUnavailable, "fixture writer lost"):
                self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        self.assertFalse(self.path(temporary=True).exists())
        self.finish_live()

    def test_nonce_rejects_object_change_during_read(self):
        value = self.begin()
        self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        path = self.path(temporary=True)
        pread = os.pread

        def replaced(fd, size, offset):
            raw = pread(fd, size, offset)
            if raw == value:
                path.rename(path.with_name(path.name + ".old"))
                self.file_prefix(value)
            return raw

        with patch.object(n.os, "pread", side_effect=replaced):
            self.assertEqual(self.decision().reason, "registration_nonce_path_changed")
        self.finish_live(create=False)

    def test_W17e_same_boot_fresh_lifecycle_needs_its_own_sync_receipts(self):
        self.begin()
        for operation in (p.Operation.WRITE_NONCE_TEMPORARY, p.Operation.SYNC_NONCE_TEMPORARY,
                          p.Operation.RENAME_NONCE, p.Operation.SYNC_VISIBLE_NONCE,
                          p.Operation.SYNC_NONCE_DIRECTORY):
            self.effect(operation)
        old = self.fx.acquisition
        stale = self.decision().plan
        self.assertIs(stale.step.operation, p.Operation.MARK_REGISTERED)
        self.fx.acquisition = self.fx.enterContext(self.fx.acquire())
        self.assertNotEqual(self.fx.acquisition.identity, old.identity)
        self.publisher = self.new_publisher()
        with self.assertRaisesRegex(p.Refused, "supervisor_lifecycle_session_changed"):
            self.fx.adapter.execute(stale, self.publisher.observed_inputs, self.fx.acquisition)
        self.finish_live(temporary=False)

    def test_W16_partial_temporary_exact_gate_and_forged_paths(self):
        value = self.begin()
        self.file_prefix(value[:11])
        with self.assertRaisesRegex(p.Refused, "protected_transaction_held_by_b0d"):
            measured = self.publisher.observed_inputs(self.fx.target, self.fx.acquisition)
            state, evidence, _ = self.snapshot(self.fx.target, self.fx.acquisition,
                                               self.publisher.observed_inputs)
            self.assertEqual(measured.directories[0].temporary, "partial")
            step = p.reconcile(state, evidence).step
            self.assertIs(step.operation, p.Operation.REMOVE_PARTIAL_NONCE_TEMPORARY)
            self.publisher.execute(adapter.Planned(self.fx.target, step, None, None, frozenset()))
        self.assertEqual(self.decision().reason, "protected_transaction_held_by_b0d")
        self.assertEqual(self.path(temporary=True).read_bytes(), value[:11])
        wrong = bytes(byte ^ 255 for byte in value)
        self.file_prefix(wrong[:11])
        self.assertEqual(self.decision().reason, "unexpected_nonce_temporary")
        self.file_prefix(wrong)
        self.assertEqual(self.decision().reason, "unexpected_nonce_temporary")
        self.file_prefix(value, temporary=False)
        self.assertEqual(self.decision().reason, "unexpected_nonce_file")
        self.path(temporary=True).unlink()
        self.file_prefix(wrong, temporary=False)
        self.assertEqual(self.decision().reason, "unexpected_nonce_file")

    def test_W16_registered_loss_change_or_extra_nonce_are_never_republished(self):
        value = self.begin()
        self.finish_live()
        self.path().unlink()
        self.assertEqual(self.decision().reason, "registered_nonce_missing_or_unverified")
        self.assertFalse(self.path().exists())
        self.file_prefix(bytes(byte ^ 255 for byte in value), temporary=False)
        self.assertEqual(self.decision().reason, "registered_nonce_missing_or_unverified")
        self.file_prefix(value, temporary=False)
        self.file_prefix(value)
        self.assertEqual(self.decision().reason, "registered_nonce_missing_or_unverified")
        self.assertEqual(self.path(temporary=True).read_bytes(), value)

    def test_W14_W18_recreated_pin_holds_before_preflight_or_renewal(self):
        self.begin()
        role = "live"
        path = self.fx.pins[role][0]
        path.rename(path.with_name("lost-live"))
        path.mkdir()
        self.assertEqual(self.decision().reason, "directory path no longer resolves to its pin")
        self.assertFalse(self.path().exists())
        self.assertFalse(self.path(temporary=True).exists())

    def test_W18_same_filesystem_rename_requires_fresh_pin_before_resume(self):
        value = self.begin()
        self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        before = self.fx.pins["live"][0]
        moved = before.with_name("rename-control")
        inode = before.stat().st_ino
        before.rename(moved)
        self.assertEqual(moved.stat().st_ino, inode)
        self.assertEqual(self.decision().outcome, p.Outcome.HOLD)
        moved.rename(before)
        self.reacquire_pins()
        self.effect(p.Operation.RESUME_NONCE_REGISTRATION)
        self.finish_live(create=False)
        self.assertEqual(self.path().read_bytes(), value)

    def test_W16_scratch_lost_pin_before_and_after_intent(self):
        for role in p.PERSISTENT_ROLES:
            self.begin()
            self.finish_live()
        self.assertEqual(self.decision().plan.step.role, p.PROFILE_SCRATCH[0])
        self.reacquire_pins()
        self.assertIs(self.decision().plan.step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)
        self.begin()
        self.reacquire_pins()
        self.assertEqual(self.decision().reason, "interrupted_scratch_registration_descriptor_lost")
        self.assertFalse(self.path(temporary=True, role=p.PROFILE_SCRATCH[0]).exists())

    def test_W04e_actual_sync_fault_discards_receipt_and_partial_write_holds(self):
        value = self.begin()
        original_write = os.write

        def short_write(fd, data):
            return original_write(fd, data[:8])

        with patch.object(n.os, "write", side_effect=short_write):
            with self.assertRaisesRegex(p.Refused, "registration_nonce_partial_write"):
                self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        self.publisher = self.new_publisher()
        self.assertEqual(self.path(temporary=True).read_bytes(), value[:8])
        self.assertEqual(self.decision().reason, "protected_transaction_held_by_b0d")

    def test_W04e_uncertain_full_temporary_sync_is_observably_complete(self):
        value = self.begin()
        self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
        original_sync = os.fsync
        temp_stat = self.path(temporary=True).stat()

        def fail_temp(fd):
            if os.path.samestat(os.fstat(fd), temp_stat):
                raise OSError(errno.EIO, "fixture sync failure")
            original_sync(fd)

        with patch.object(n.os, "fsync", side_effect=fail_temp):
            with self.assertRaisesRegex(OSError, "fixture sync failure"):
                self.effect(p.Operation.SYNC_NONCE_TEMPORARY)
        # Counterexample to the exit wording. A complete file can remain
        # visible after a failed fsync. The next publisher has no receipt.
        self.assertEqual(self.path(temporary=True).read_bytes(), value)
        self.publisher = self.new_publisher()
        self.assertIs(self.decision().plan.step.operation, p.Operation.SYNC_NONCE_TEMPORARY)
        self.finish_live(create=False)

    def test_W04e_final_file_and_parent_sync_fault_require_actual_resync(self):
        self.begin()
        for operation in (p.Operation.WRITE_NONCE_TEMPORARY, p.Operation.SYNC_NONCE_TEMPORARY,
                          p.Operation.RENAME_NONCE):
            self.effect(operation)
        for operation, stat in ((p.Operation.SYNC_VISIBLE_NONCE, self.path().stat()),
                                (p.Operation.SYNC_NONCE_DIRECTORY, self.path().parent.stat())):
            original_sync = os.fsync

            def fail_one(fd):
                if os.path.samestat(os.fstat(fd), stat):
                    raise OSError(errno.EIO, "fixture sync failure")
                original_sync(fd)

            with patch.object(n.os, "fsync", side_effect=fail_one):
                with self.assertRaisesRegex(OSError, "fixture sync failure"):
                    self.effect(operation)
            self.assertIs(self.decision().plan.step.operation, p.Operation.SYNC_VISIBLE_NONCE)
            self.effect(p.Operation.SYNC_VISIBLE_NONCE)
        self.effect(p.Operation.SYNC_NONCE_DIRECTORY)
        self.effect(p.Operation.MARK_REGISTERED)

    def test_W04e_kill_at_each_physical_cut_then_classify_and_continue(self):
        value = self.begin()
        fd = self.fx.pins["live"][1]
        final, temporary = NAMES["live"]
        cuts = (
            (p.Operation.WRITE_NONCE_TEMPORARY, "nonce-before-write", "protected_transaction_held_by_b0d"),
            (p.Operation.WRITE_NONCE_TEMPORARY, "nonce-written", p.Operation.SYNC_NONCE_TEMPORARY),
            (p.Operation.SYNC_NONCE_TEMPORARY, "nonce-temporary-synced", p.Operation.SYNC_NONCE_TEMPORARY),
            (p.Operation.RENAME_NONCE, "nonce-renamed", p.Operation.SYNC_VISIBLE_NONCE),
            (p.Operation.SYNC_VISIBLE_NONCE, "nonce-final-synced", p.Operation.SYNC_VISIBLE_NONCE),
            (p.Operation.SYNC_NONCE_DIRECTORY, "nonce-parent-synced", p.Operation.SYNC_VISIBLE_NONCE),
        )
        original_ledger = self.fx.path.read_bytes()
        for operation, cut, next_step in cuts:
            with self.subTest(cut=cut):
                # Isolate each crash before the fixture takes a new observation.
                self.fx.path.write_bytes(original_ledger)
                self.path(temporary=True).unlink(missing_ok=True)
                self.path().unlink(missing_ok=True)
                if operation in (p.Operation.SYNC_NONCE_TEMPORARY, p.Operation.RENAME_NONCE):
                    self.file_prefix(value)
                    if operation is p.Operation.RENAME_NONCE:
                        with self.path(temporary=True).open("rb") as file:
                            os.fsync(file.fileno())
                elif operation in (p.Operation.SYNC_VISIBLE_NONCE, p.Operation.SYNC_NONCE_DIRECTORY):
                    self.file_prefix(value, temporary=False)
                    with self.path().open("rb") as file:
                        os.fsync(file.fileno())
                child = os.fork()
                if child == 0:
                    try:
                        def stop_here(event):
                            if event == cut:
                                os.kill(os.getpid(), signal.SIGKILL)

                        n.NoncePublisher._perform(fd, operation, final, temporary, value.hex(), stop_here)
                    finally:
                        os._exit(90)
                _, status = os.waitpid(child, 0)
                self.assertEqual(os.waitstatus_to_exitcode(status), -signal.SIGKILL)
                self.reacquire_pins()
                self.effect(p.Operation.RESUME_NONCE_REGISTRATION)
                result = self.decision()
                if isinstance(next_step, p.Operation):
                    self.assertIs(result.plan.step.operation, next_step)
                    self.finish_live(temporary=next_step is p.Operation.SYNC_NONCE_TEMPORARY, create=False)
                    self.assertEqual(self.path().read_bytes(), value)
                else:
                    self.assertEqual(result.reason, next_step)
                    self.assertEqual(self.path(temporary=True).read_bytes(), b"")

    def test_W04e_rename_never_replaces_a_visible_final(self):
        value = self.begin()
        self.file_prefix(value)
        self.file_prefix(b"x" * 32, temporary=False)
        fd = self.fx.pins["live"][1]
        final, temporary = NAMES["live"]
        with self.assertRaises(FileExistsError):
            n.NoncePublisher._perform(fd, p.Operation.RENAME_NONCE, final, temporary, value.hex(), lambda _: None)
        self.assertEqual(self.path().read_bytes(), b"x" * 32)
        self.assertEqual(self.path(temporary=True).read_bytes(), value)

    def test_W04e_temporary_creation_never_opens_a_preexisting_path(self):
        value = self.begin()
        self.file_prefix(b"retained residue")
        fd = self.fx.pins["live"][1]
        final, temporary = NAMES["live"]
        with self.assertRaises(FileExistsError):
            n.NoncePublisher._perform(fd, p.Operation.WRITE_NONCE_TEMPORARY, final, temporary,
                                      value.hex(), lambda _: None)
        self.assertEqual(self.path(temporary=True).read_bytes(), b"retained residue")

    def test_nonce_path_validation_and_effect_readback(self):
        self.begin()
        for paths in ({}, {**NAMES, "live": ("../target", ".nonce")}, {**NAMES, "live": ("same", "same")}):
            with self.subTest(paths=paths), self.assertRaisesRegex(p.Refused, "names_unverified"):
                self.new_publisher(paths)
        value = self.decision().plan.step.before.ledger.records[-1].data[1]

        def replaced(cut):
            if cut == "nonce-written":
                self.path(temporary=True).unlink()
                self.file_prefix(bytes.fromhex(value))

        with self.assertRaisesRegex(p.Refused, "readback_differs"):
            self.effect(p.Operation.WRITE_NONCE_TEMPORARY, point=replaced)
        self.assertIs(self.decision().plan.step.operation, p.Operation.SYNC_NONCE_TEMPORARY)

    def test_nonce_rejects_symlink_hardlink_and_wrong_file_mode(self):
        value = self.begin()
        alternate = self.fx.root / "alternate"
        alternate.write_bytes(value)
        alternate.chmod(0o600)
        path = self.path(temporary=True)
        path.symlink_to(alternate)
        self.assertEqual(self.decision().outcome, p.Outcome.HOLD)
        path.unlink()
        os.link(alternate, path)
        self.assertEqual(self.decision().reason, "registration_nonce_path_unverified")
        path.unlink()
        self.file_prefix(value)
        path.chmod(0o644)
        self.assertEqual(self.decision().reason, "registration_nonce_path_unverified")

    def test_W19a_W19b_W19e_registered_lower_callers_do_not_compare_historical_device(self):
        for role in p.ROLES:
            self.begin()
            if role in p.PROFILE_SCRATCH:
                marker = self.fx.marker.read_bytes()
                before = self.fx.store_snapshot()
                temporary = self.path(temporary=True, role=role)
                with self.subTest(role=role, check="marker"):
                    self.fx.marker.unlink()
                    try:
                        with self.assertRaisesRegex(p.Refused, "^registration_nonce_readiness_unproved$"):
                            self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
                        self.assertEqual(self.fx.store_snapshot(), before)
                        self.assertFalse(temporary.exists())
                    finally:
                        self.fx.marker.write_bytes(marker)
                        temporary.unlink(missing_ok=True)
                original = n.host.observe_readiness
                with self.subTest(role=role, check="stale projection"):
                    def stale(acquisition):
                        reading = original(acquisition)
                        return replace(reading, _projection=(*reading.projection, "stale fixture"))

                    with patch.object(n.host, "observe_readiness", side_effect=stale):
                        with self.assertRaisesRegex(p.Refused, "^registration_nonce_readiness_unproved$"):
                            self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
                    self.assertEqual(self.fx.store_snapshot(), before)
                    self.assertFalse(temporary.exists())
                    for lock in (self.fx.acquisition, self.cutover, self.lease):
                        lock.check()
                observation = self.scope_observations[role]
                for field, value in (("scratch_scopes", None), ("storage_root_inode", None),
                                     ("storage_root_inode", observation.storage_root_inode + 1), ("device", (0, 0))):
                    with self.subTest(role=role, check=field), patch.object(observation, field, value):
                        try:
                            with self.assertRaisesRegex(p.Refused, "^registration_nonce_pin_unproved$"):
                                self.effect(p.Operation.WRITE_NONCE_TEMPORARY)
                            self.assertEqual(self.fx.store_snapshot(), before)
                            self.assertFalse(temporary.exists())
                        finally:
                            temporary.unlink(missing_ok=True)
            self.finish_live()
        state, _, _ = self.snapshot(self.fx.target, self.fx.acquisition, self.publisher.observed_inputs)
        bindings = {item.role: item for item in p._history(state.ledger).registrations}
        pg, fd = self.pg_pin()
        live = n.RegisteredAllocation(self.publisher, self.fx.target, bindings["live"])
        custody = n.RegisteredAllocation(self.publisher, self.fx.target, bindings["custody"])
        custody_root, _ = self.fx.pins["custody"]
        cfg = SimpleNamespace(pg_data=str(pg), data_dir=str(custody_root / "data"), socket=str(self.endpoint))
        server = upgrade.Server(cfg, -1)
        server._data = fd
        server.system_identifier = live.binding.system_identifier
        historical = server.cluster_identity()
        historical_parent = upgrade_custody.parent_identity(cfg)
        inode = os.fstat(self.fx.pins["live"][1]).st_ino
        stamped_device = historical["device"] + 1
        report_os = Mock(wraps=os)
        report_os.fstat.side_effect = [os.fstat(fd), SimpleNamespace(st_dev=stamped_device, st_ino=inode),
                                      os.fstat(fd)]
        with patch.object(upgrade, "os", report_os), patch.object(upgrade.gateb_first_write, "system_identifier",
                                                               return_value=server.system_identifier):
            current = server.cluster_identity(registration=live)
            self.assertEqual(current["device"], stamped_device)
            self.assertEqual(current["inode"], inode)
            self.assertNotEqual(historical["device"], current["device"])
            self.assertEqual(upgrade.checked_intent(cfg, historical, registration=live, source=server).reason,
                             "settled_protocol_state")
            legacy = {"version": 1, "cluster": historical, "phase": "prepared", "directory": "upgrade-deadbeef"}
            with patch.object(upgrade.daemon, "read_launch_record", return_value=legacy), \
                    patch.object(upgrade.daemon, "_sync_directory"):
                self.assertEqual(upgrade.checked_intent(cfg, historical), legacy)
                with self.assertRaises(UpmsError) as refused:
                    upgrade.checked_intent(cfg, current)
                self.assertEqual(refused.exception.fields["reason"], "maintenance_journal_invalid")
        self.assertEqual(upgrade_custody.parent_identity(cfg, registration=custody), historical_parent)
        self.assertEqual(historical_parent["device"], os.stat(custody_root).st_dev)
        current_parent = os.stat(custody_root)
        renumbered = list(current_parent)
        renumbered[2] = current_parent.st_dev + 1
        reported_stat = os.stat_result(renumbered)
        custody_os = Mock(wraps=os, O_RDONLY=os.O_RDONLY, O_DIRECTORY=os.O_DIRECTORY, O_NOFOLLOW=os.O_NOFOLLOW)
        custody_os.fstat.return_value = reported_stat
        custody_os.stat.return_value = reported_stat
        with patch.object(upgrade_custody, "os", custody_os):
            reported = upgrade_custody.parent_identity(cfg, registration=custody)
        self.assertEqual(reported["device"], current_parent.st_dev + 1)
        self.assertEqual(reported["inode"], historical_parent["inode"])
        with self.assertRaisesRegex(p.Refused, "directory_continuity_unproved"):
            upgrade_custody.parent_identity(cfg, registration=live)
        with self.assertRaisesRegex(p.Refused, "directory_continuity_unproved"):
            custody.require_current(fd, "custody", endpoint=self.endpoint)
        with self.assertRaisesRegex(p.Refused, "registration_nonce_endpoint_changed"):
            custody.require_current(fd, "custody", endpoint=self.endpoint.with_name("elsewhere"))
        forged = replace(custody, target=replace(self.fx.target, instance="elsewhere"))
        with self.assertRaisesRegex(p.Refused, "registered_allocation_binding_unproved"):
            upgrade_custody.parent_identity(cfg, registration=forged)
        self.fx.path.write_bytes(Chains(self.basis.ledger, self.basis.policy_log).encode())
        with self.assertRaisesRegex(p.Refused, "registered_allocation_binding_unproved"):
            upgrade_custody.parent_identity(cfg, registration=custody)
        custody_root.rename(custody_root.with_suffix(".old"))
        custody_root.mkdir()
        with self.assertRaisesRegex(locks.LockUnavailable, "no longer resolves to its pin"):
            upgrade_custody.parent_identity(cfg, registration=custody)

    def test_W19c_owner_locator_and_wrong_instance_producer_boundary(self):
        owner = read_owner_records(self.fx.acquisition)
        self.assertEqual((owner.instance, owner.ledger_path), (self.fx.target.instance, b1.LOCATOR))
        self.assertIsNone(owner.manifest.enrollment)
        real_adapter = adapter.SupervisorAdapter(self.fx.projections, None)
        wrong = replace(self.fx.target, instance="other")
        refused = real_adapter.reconcile_one(wrong, self.fx.acquisition, self.fx.observe)
        self.assertEqual(refused.reason, "enrollment_binding_mismatch")
        actual = real_adapter.reconcile_one(self.fx.target, self.fx.acquisition, self.fx.observe)
        self.assertEqual(actual.reason, "owner_enrollment_line_missing")

    def test_W18_wired_cluster_rejects_changed_system_identifier_or_nonce(self):
        self.begin()
        self.finish_live()
        state, _, _ = self.snapshot(self.fx.target, self.fx.acquisition, self.publisher.observed_inputs)
        binding, = p._history(state.ledger).registrations
        path, fd = self.pg_pin()
        registered = n.RegisteredAllocation(self.publisher, self.fx.target, binding)
        cfg = SimpleNamespace(pg_data=str(path), socket=str(self.endpoint))
        server = upgrade.Server(cfg, -1)
        server._data = fd
        server.system_identifier = binding.system_identifier
        with patch.object(upgrade.gateb_first_write, "system_identifier", return_value="replacement"):
            with self.assertRaisesRegex(p.Refused, "directory_continuity_unproved"):
                server.cluster_identity(registration=registered)
        self.path().unlink()
        with patch.object(upgrade.gateb_first_write, "system_identifier", return_value=binding.system_identifier):
            with self.assertRaisesRegex(p.Refused, "registered_nonce_missing_or_unverified"):
                server.cluster_identity(registration=registered)
