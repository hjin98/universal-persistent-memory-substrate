"""B-2 decision boundaries with supplied observations and proofs."""

from dataclasses import replace
import unittest

from tests import test_gateb_protocol as cases
from upms import gateb_protocol as p


class DecisionBoundaries(unittest.TestCase):
    def assert_hold(self, state, reason, evidence=None):
        result = p.reconcile(state, evidence if evidence is not None else cases.evidence(state))
        self.assertEqual((result.outcome, result.reason, result.step), (p.Outcome.HOLD, reason, None))

    def to_operation(self, state, operation, role=None):
        decision = cases.classify(state)
        while decision.step is not None:
            if decision.step.operation is operation and (role is None or decision.step.role == role):
                return state, decision.step
            state = cases.assert_edge(state, decision.step)
            decision = cases.classify(state)
        self.fail((operation, role, decision.reason))

    def prepared_routes(self):
        initial = cases.enroll(cases.owner_selected())
        prepared = cases.act(initial, p.Action.PREPARE)
        return initial, self.to_operation(prepared, p.Operation.BEGIN_NONCE_REGISTRATION)[0]

    def released_route(self, *, corrected=False, sealed=False):
        initial = cases.enroll(cases.owner_selected())
        if corrected:
            started = cases.forward_ready(initial)
            retained = cases.settle(cases.act(started, p.Action.RETAIN_ORIGINAL))
            exchanged = cases.settle(cases.act(cases.swap(retained), p.Action.EXCHANGE))
            selected = cases.settle(cases.act(exchanged, p.Action.CORRECTED))
        else:
            selected = cases.select(initial)
        for role in p.PROFILE_SCRATCH:
            selected = cases.complete_role(selected, role)
        if sealed:
            for action in (p.Action.RETIRE_IMAGE, p.Action.SEAL, p.Action.ACCOUNT):
                selected = cases.settle(cases.act(selected, action))
            return selected
        return cases.release(selected)

    def test_W14_W15_W17_registration_preflight_at_first_reacquired_and_renewed_intents(self):
        _, prepared = self.prepared_routes()
        released = self.released_route()
        replacement = cases.changed_directory(released, "custody", inode=9999, final="", object_id="replacement")
        authorized = cases.act(replacement, p.Action.AUTHORIZE_REREGISTER)
        reregistered = cases.act(authorized, p.Action.REREGISTER)
        for route, prefix, role in (("prepare", prepared, "live"), ("replacement", reregistered, "custody")):
            self.assertIs(cases.classify(prefix).step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)
            intended = cases.assert_edge(prefix, cases.classify(prefix).step)
            for cut, state, operation in (
                ("uninterrupted", prefix, p.Operation.BEGIN_NONCE_REGISTRATION),
                ("lost before", p.process_crash(prefix), p.Operation.BEGIN_NONCE_REGISTRATION),
                ("lost after", p.process_crash(intended), p.Operation.RESUME_NONCE_REGISTRATION),
            ):
                with self.subTest(route=route, cut=cut):
                    self.assertEqual(cases.classify(state).step.operation, operation)
                    fresh = cases.evidence(state)
                    step = p.reconcile(state, fresh).step
                    missing = cases.evidence(state, omit=p.Check.PREPARE)
                    self.assert_hold(state, "registration_preflight_revalidation_required", missing)
                    with self.assertRaisesRegex(p.Refused, "registration_preflight_revalidation_required"):
                        p.apply(state, step, actor=p.Actor.SUPERVISOR, evidence=missing)
                    with self.assertRaisesRegex(p.Refused, "supervisor_lifecycle_session_changed"):
                        p.apply(state, step, actor=p.Actor.SUPERVISOR,
                                evidence=replace(fresh, lifecycle_session="other"))
                    accepted = p.apply(state, step, actor=p.Actor.SUPERVISOR, evidence=fresh)
                    self.assertEqual(accepted.ledger.records[-1].kind, "nonce_registration_intent")
                    self.assertIsNone(accepted.nonce_sync)
                    for field, value in (("inode", 99999), ("inode_generation", -1), ("filesystem", "foreign"),
                                         ("protection_identity", "elsewhere"), ("system_identifier", "another")):
                        crossed = cases.changed_directory(state, role, **{field: value})
                        reason = ("persistent_allocation_not_ready" if field in ("filesystem", "protection_identity")
                                  else "directory_continuity_unproved")
                        self.assert_hold(crossed, reason)
            visible, stale = self.to_operation(intended, p.Operation.MARK_REGISTERED, role)
            self.assertIsNotNone(visible.nonce_sync)
            reacquired = replace(p.process_crash(visible), nonce_sync=visible.nonce_sync)
            renew = cases.classify(reacquired).step
            self.assertIs(renew.operation, p.Operation.RESUME_NONCE_REGISTRATION)
            with self.assertRaisesRegex(p.Refused, "stale_step"):
                p.apply(reacquired, stale, actor=p.Actor.SUPERVISOR, evidence=cases.evidence(reacquired))
            reset = cases.assert_edge(reacquired, renew)
            self.assertIsNone(reset.nonce_sync)
            self.assertIs(cases.classify(reset).step.operation, p.Operation.SYNC_VISIBLE_NONCE)

    def test_W15_P09_reregistration_authorization_scope_and_selected_live(self):
        released = self.released_route()
        changed = cases.changed_directory(released, "custody", inode=9999, final="", object_id="replacement")
        authorized = cases.act(changed, p.Action.AUTHORIZE_REREGISTER)
        ((head, directories), proof) = authorized.replacement_authorization
        for scope in (("bad-release", directories), (head, (replace(directories[0], role="stage"),))):
            with self.subTest(scope=scope):
                wrong = replace(authorized, replacement_authorization=(scope, proof))
                with self.assertRaisesRegex(p.Refused, "owner_replacement_authorization_missing"):
                    cases.plan(wrong, p.Action.REREGISTER)
        selected = cases.changed_directory(released, "live", inode=9999, final="", object_id="replacement")
        for action in (p.Action.AUTHORIZE_REREGISTER, p.Action.REREGISTER):
            with self.assertRaisesRegex(p.Refused, "selected_live_allocation_unproved"):
                cases.plan(selected, action)
        retained = self.released_route(corrected=True)
        self.assertIsNotNone(retained.container.retained_intent)
        for roles in (("custody",), ("stage",), ("custody", "stage")):
            changed = retained
            for index, role in enumerate(roles, 1000):
                changed = cases.changed_directory(changed, role, inode=index, final="", object_id=role)
            for action in (p.Action.AUTHORIZE_REREGISTER, p.Action.REREGISTER):
                with self.subTest(roles=roles, action=action), self.assertRaises(p.Refused) as refused:
                    cases.plan(changed, action)
                self.assertIn(str(refused.exception),
                              ("selected_live_allocation_unproved", "fully_released_replacement_required"))

    def test_W17_P06_original_admissibility_and_independent_no_write_at_each_cut(self):
        initial, prefix = self.prepared_routes()
        # Current proof while continuing after descriptor loss, independently of
        # the provenance required later for ABANDON.
        prepared = cases.settle(p.process_crash(prefix))
        with self.assertRaisesRegex(p.Refused, "current_proof_required"):
            cases.plan(prepared, p.Action.ABANDON, omit=p.Check.ABANDON)
        unknown = replace(prepared, container=replace(prepared.container, migration_writes=None))
        self.assert_hold(unknown, "migration_write_observation_unknown")
        pending = cases.act(prepared, p.Action.ABANDON)
        for operation, proof_reason in ((p.Operation.APPEND_PHASE_INTENT, "phase_intent_revalidation_required"),
                                        (p.Operation.PROJECT_SELECTED_AUTHORITY, "selection_revalidation_required")):
            evidence = cases.evidence(pending)
            step = p.reconcile(pending, evidence).step
            self.assertIs(step.operation, operation)
            missing_original = cases.evidence(pending, omit=p.Check.ABANDON)
            self.assert_hold(pending, proof_reason, missing_original)
            with self.assertRaisesRegex(p.Refused, proof_reason):
                p.apply(pending, step, actor=p.Actor.SUPERVISOR, evidence=missing_original)
            unknown = replace(pending, container=replace(pending.container, migration_writes=None))
            self.assert_hold(unknown, "migration_write_observation_unknown")
            with self.assertRaisesRegex(p.Refused, "stale_step"):
                p.apply(unknown, step, actor=p.Actor.SUPERVISOR, evidence=cases.evidence(unknown))
            pending = p.apply(pending, step, actor=p.Actor.SUPERVISOR, evidence=evidence)

        unprojected = cases.act(initial, p.Action.PREPARE)
        with self.assertRaisesRegex(p.Refused, "current_proof_required"):
            cases.plan(unprojected, p.Action.RESCIND, omit=p.Check.ABANDON)
        unknown = replace(unprojected, container=replace(unprojected.container, migration_writes=None))
        with self.assertRaises(p.Refused):
            cases.plan(unknown, p.Action.RESCIND)
        self.assertIs(cases.plan(unprojected, p.Action.RESCIND).operation, p.Operation(p.Action.RESCIND.value))

    def test_W17_selected_proof_at_release_and_disposition_at_their_consumers(self):
        accounted = self.released_route(sealed=True)
        with self.assertRaisesRegex(p.Refused, "current_proof_required"):
            cases.plan(accounted, p.Action.RELEASE, omit=p.Check.RELEASE)
        releasing = cases.act(accounted, p.Action.RELEASE)
        step = cases.classify(releasing).step
        self.assertIs(step.operation, p.Operation.PROJECT_RELEASED_AUTHORITY)
        withdrawn = cases.evidence(releasing, omit=p.Check.RELEASE)
        self.assert_hold(releasing, "release_revalidation_required", withdrawn)
        with self.assertRaisesRegex(p.Refused, "release_revalidation_required"):
            p.apply(releasing, step, actor=p.Actor.SUPERVISOR, evidence=withdrawn)
        released = cases.settle(releasing)
        self.assertTrue(cases.serves(released))
        self.assertFalse(p.may_serve(released, cases.evidence(released, omit=p.Check.RELEASE)))
        changed = cases.changed_directory(released, "custody", inode=9999, final="", object_id="replacement")
        with self.assertRaisesRegex(p.Refused, "current_proof_required"):
            cases.plan(changed, p.Action.AUTHORIZE_REREGISTER, omit=p.Check.REREGISTER)
        self.assertIs(cases.plan(changed, p.Action.AUTHORIZE_REREGISTER).operation,
                      p.Operation(p.Action.AUTHORIZE_REREGISTER.value))

    def test_W17_stale_receipts_after_supplied_reboot_on_both_routes(self):
        _, prepared = self.prepared_routes()
        changed = cases.changed_directory(self.released_route(), "custody", inode=9999, final="",
                                          object_id="replacement")
        reregistered = cases.act(cases.act(changed, p.Action.AUTHORIZE_REREGISTER), p.Action.REREGISTER)
        for prefix, role in ((prepared, "live"), (reregistered, "custody")):
            with self.subTest(role=role):
                visible, old_plan = self.to_operation(prefix, p.Operation.MARK_REGISTERED, role)
                restarted = replace(p.host_restart(visible, "reboot-control"), nonce_sync=visible.nonce_sync)
                self.assert_hold(restarted, "lifecycle_lock_required", cases.evidence(visible))
                with self.assertRaisesRegex(p.Refused, "stale_step"):
                    p.apply(restarted, old_plan, actor=p.Actor.SUPERVISOR, evidence=cases.evidence(restarted))
                recovered = cases.settle(restarted)
                if role == "live":
                    self.assert_hold(recovered, "bound_scratch_requires_explicit_disposition")
                    self.assertIsNone(cases.fact(recovered, "registered"))
                    scratch = p.PROFILE_SCRATCH[0]
                    self.assertIs(cases.plan(recovered, p.Action.DISPOSE, scratch).operation,
                                  p.Operation.OWNER_DISPOSES_UNAVAILABLE_SCRATCH)
                    with self.assertRaisesRegex(p.Refused, "current_proof_required"):
                        cases.plan(recovered, p.Action.DISPOSE, scratch, omit=p.Check.DISPOSE)
                else:
                    self.assertIsNone(recovered.nonce_sync)
                    self.assertEqual(cases.fact(recovered, "registered").data[0].role, role)
                    self.assertTrue(cases.serves(recovered))

    def test_W16_W18_scratch_descriptor_loss_and_equal_witness_controls(self):
        _, prefix = self.prepared_routes()
        scratch = p.PROFILE_SCRATCH[0]
        unexposed, intent = self.to_operation(prefix, p.Operation.BEGIN_NONCE_REGISTRATION, scratch)
        crashed = p.process_crash(unexposed)
        self.assertIs(cases.classify(crashed).step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)
        self.assert_hold(crashed, "registration_preflight_revalidation_required",
                         cases.evidence(crashed, omit=p.Check.PREPARE))
        exposed = cases.assert_edge(unexposed, intent)
        self.assert_hold(p.process_crash(exposed), "interrupted_scratch_registration_descriptor_lost")
        self.assert_hold(cases.changed_directory(prefix, "live", object_id="different-in-session"),
                         "registration_descriptor_required")
        alias = cases.changed_directory(p.process_crash(prefix), "live", object_id="simulated-recreated")
        self.assertIs(cases.classify(alias).step.operation, p.Operation.BEGIN_NONCE_REGISTRATION)
        registered = cases.settle(prefix)
        exact_alias = cases.changed_directory(p.process_crash(registered), "live", object_id="simulated-recreated")
        self.assertEqual(cases.classify(exact_alias).outcome, p.Outcome.PROCEED)
        self.assert_hold(cases.changed_directory(exact_alias, "live", final=""),
                         "registered_nonce_missing_or_unverified")
        self.assert_hold(cases.changed_directory(exact_alias, "live", inode_generation=-1),
                         "directory_continuity_unproved")

    def test_W45_W47_missing_enrollment_and_no_authority_from_observed_absence(self):
        initial, prepared = self.prepared_routes()
        for changed, reason in (
            (replace(prepared, enrollment=None), "owner_enrollment_line_missing"),
            (replace(prepared, enrollment=replace(prepared.enrollment, instance="other")),
             "enrollment_binding_mismatch"),
            (replace(prepared, enrollment=replace(prepared.enrollment, identity="other")),
             "enrollment_binding_mismatch"),
            (replace(prepared, ledger=p.Ledger()), "expected_enrollment_missing"),
            (cases.changed_directory(prepared, "custody", filesystem="unknown"), "persistent_allocation_not_ready"),
        ):
            with self.subTest(reason=reason):
                self.assert_hold(changed, reason)
        selected = cases.select(initial)
        self.assertEqual(selected.container.capture_residue, ())
        with self.assertRaisesRegex(p.Refused, "current_proof_required"):
            cases.plan(selected, p.Action.RETIRE_IMAGE, omit=p.Check.IMAGE_GONE)
        self.assertIs(cases.plan(selected, p.Action.RETIRE_IMAGE).operation, p.Operation(p.Action.RETIRE_IMAGE.value))
        scratch = p.PROFILE_SCRATCH[0]
        with self.assertRaisesRegex(p.Refused, "current_proof_required"):
            cases.plan(selected, p.Action.REMOVE_PATHS, scratch, omit=p.Check.REMOVE)
