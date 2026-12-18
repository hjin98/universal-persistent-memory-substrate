"""Supplied-state classification against the bound round 11i witness catalogue."""

from collections import Counter
from dataclasses import replace
import unittest

from tests import test_gateb_protocol as fx
from tests.test_gateb_ledger import principals
from upms import gateb_protocol as p


def model_loss_catalogue():
    states = list(principals())
    base = fx.enroll(fx.owner_selected())
    raw = fx.act(base, p.Action.PREPARE)
    J = fx.assert_edge(raw, fx.classify(raw).step)
    rescinded = fx.act(J, p.Action.RESCIND)
    prepared = fx.settle(raw)
    guarded = p.sampled_policy_violation(prepared)
    while True:
        states.append(guarded)
        step = fx.classify(guarded).step
        if step is None:
            break
        guarded = fx.assert_edge(guarded, step)
    recovered = fx.settle(p.host_restart(prepared, 1))
    role = p.PROFILE_SCRATCH[0]
    disposed = fx.act(recovered, p.Action.DISPOSE, role)
    projected = fx.settle(disposed)
    pending = fx.act(fx.act(prepared, p.Action.INVENTORY), p.Action.ABANDON)
    image = fx.act(fx.act(fx.act(prepared, p.Action.INVENTORY), p.Action.READER), p.Action.IMAGE)
    started = fx.settle(fx.act(image, p.Action.START))
    newer = fx.settle(p.host_restart(started, 1))
    later = newer
    for scratch_role in p.PROFILE_SCRATCH:
        later = fx.settle(fx.act(later, p.Action.DISPOSE, scratch_role))
    restore = fx.assert_edge(prepared, p.record_restore(prepared, "1", actor=p.Actor.OWNER_TOOL))
    states += [rescinded, prepared, disposed, projected, pending, started, later, restore]
    for label, state in (("restore", restore), ("restart", later)):
        yield label, state, fx.classify(state)
    comparator = fx.act(fx.enroll(fx.initial()), p.Action.PREPARE)
    for _ in range(2):
        comparator = fx.assert_edge(comparator, fx.classify(comparator).step)
    comparator = p.process_crash(comparator)
    yield "descriptor", comparator, fx.classify(comparator)
    for field, state in (("authority", raw), ("journal", raw), ("journal", rescinded)):
        damaged = replace(state, container=replace(state.container, **{field: "wrong"}))
        yield field, damaged, fx.classify(damaged)
    second = fx.act(fx.settle(rescinded), p.Action.PREPARE)
    later_J = fx.assert_edge(second, fx.classify(second).step)
    later_A = fx.assert_edge(later_J, fx.classify(later_J).step)
    for state in (later_J, later_A):
        rolled = p.rollback_ledger_document(state, ledger=raw.ledger, policy_log=raw.policy_log)
        yield "ledger_rollback", rolled, fx.classify(rolled)
    nonce = raw
    while fx.classify(nonce).step.operation != p.Operation.MARK_REGISTERED:
        nonce = fx.assert_edge(nonce, fx.classify(nonce).step)
    nonce = replace(p.process_crash(nonce), nonce_sync=nonce.nonce_sync)
    damaged_nonce = fx.changed_directory(nonce, "live", final="", temporary="other")
    yield "nonce", damaged_nonce, fx.classify(damaged_nonce)
    for state in dict.fromkeys(states):
        dec = fx.classify(state)
        if state.enrollment and state.enrollment.status == "terminal":
            yield "terminal", state, dec
        for label, damaged in fx.loss_cases(state):
            yield fx.incident_cause("loss:" + label), damaged, fx.classify(damaged)
        for role in p.ROLES:
            obj = p._directory(state, role)
            if obj is None:
                continue
            if role in p.PERSISTENT_ROLES:
                absent = replace(state, container=replace(state.container, directories=tuple(
                    item for item in state.container.directories if item.role != role)))
            else:
                absent = p._put_slot(state, replace(p._slot(state, role), directory=None))
            variants = [("directory", absent), ("directory", fx.changed_directory(state, role, inode_generation=-1))]
            if dec.step and dec.step.role == role and dec.step.operation == p.Operation.WRITE_NONCE_TEMPORARY:
                variants += [
                    ("nonce", fx.changed_directory(state, role, final="malformed")),
                    ("nonce", fx.changed_directory(state, role, temporary="partial")),
                ]
            for cause, other in variants:
                yield cause, other, fx.classify(other)
        for slot in state.scratches:
            if slot.request:
                wrong = replace(slot.request, identity="wrong")
                other = p._put_slot(state, replace(slot, request=wrong))
                yield "wrong_request", other, fx.classify(other)
        for place in (*fx.CAPTURE_SITES, "target write", "unknown target write"):
            other = fx.observe_trace(state, 1, place)
            cat = "write_observation" if place == "unknown target write" else "ledger_rollback"
            yield cat, other, fx.classify(other)
        for count in range(len(state.ledger.records)):
            prefix = state.ledger.records[:count]
            chain = p.Ledger(prefix, prefix[-1].digest if prefix else p.ZERO)
            rolled = p.rollback_ledger_document(state, ledger=chain, policy_log=state.policy_log)
            yield "ledger_rollback", rolled, fx.classify(rolled)
        if state.policy_log.records:
            rolled = p.rollback_ledger_document(state, ledger=state.ledger, policy_log=p.Ledger())
            yield "ledger_rollback", rolled, fx.classify(rolled)
        if dec.step and state.container.phase_intent:
            proof = p.Check.IMAGE if state.container.phase_intent.kind == p.Phase.STARTED else p.Check(
                state.container.phase_intent.data[0])
            current = fx.evidence(state, omit=proof)
            yield "phase_intent_proof", state, p.reconcile(state, current)


class ModelCatalog(unittest.TestCase):
    def test_W08_W13_model_catalog_compatible_faults_and_terminal_causes(self):
        evidence_loss = set()
        terminal = set()
        for cause, state, decision in model_loss_catalogue():
            if decision.outcome is not p.Outcome.HOLD:
                continue
            reason = decision.reason
            if reason in fx.TERMINAL_HOLDS and fx.terminal_cause(
                    state, reason, cause, restarted=cause == "restart"):
                self.assertFalse(fx.serves(state))
                terminal.add(reason)
            if reason in fx.EVIDENCE_LOSS_HOLDS and cause in fx._HOLD_CAUSES.get(reason, ()):
                self.assertFalse(fx.serves(state))
                evidence_loss.add(reason)
        self.assertEqual(terminal, set(fx.TERMINAL_HOLDS))
        self.assertEqual(evidence_loss, set(fx.EVIDENCE_LOSS_HOLDS))

    def test_R9_P01_P10_recorded_proof_substitution_sweep(self):
        counts = Counter()
        for state in principals():
            fx.sweep_proof_substitutions(state, counts)
        for check, operation in (
            ("IMAGE", "publish_phase_intent"), ("IMAGE", "append_phase_intent"),
            ("IMAGE", "project_migration_started_authority"), ("IMAGE", "first_migration_write"),
            ("RETAIN", "project_retained_original_intent"), ("RETAIN", "settle_retained_original_intent"),
            ("RETAIN", "attest_slot_exchange"), ("RELEASE", "project_released_authority"),
            ("RELEASE", "settle_released"), ("RELEASE", "clear_released_journal"),
            ("RELEASE", "clear_released_stage_marker"), ("RELEASE", "admit_ordinary_entry"),
            ("RELEASE", "prepared"), ("RELEASE", "de_enrollment"), ("FIRST", "activate_enrollment"),
        ):
            self.assertGreater(counts["apply blocked", check, operation], 0, (check, operation))
        self.assertGreater(counts["blocked", "RELEASE", "may_serve"], 0)
        visited = {key[1] for key in counts if isinstance(key, tuple) and key[0] == "conflict decision"}
        self.assertEqual(visited, set(p.Check.__members__) - {"POLICY"})

    def test_W10b_P08ab_P09_terminal_and_next_prepare_consume_exact_release(self):
        released = next(state for state in principals() if fx.phase(state) and fx.phase(state).kind == p.Phase.RELEASED
                        and fx.serves(state) and state.container.retained_intent is None)
        current = fx.evidence(released)
        for action in (p.Action.PREPARE, p.Action.DEENROLL):
            baseline = p.begin(released, action, current, actor=p.Actor.SUPERVISOR)
            wrong = fx.with_proof_digest(current, p.Check.RELEASE, "changed")
            self.assertEqual(p.reconcile(released, wrong).reason, "release_revalidation_required")
            with self.assertRaisesRegex(p.Refused, "protocol_not_settled"):
                p.begin(released, action, wrong, actor=p.Actor.SUPERVISOR)
            with self.assertRaisesRegex(p.Refused, "recorded_proof_revalidation_required"):
                p.apply(released, baseline, actor=p.Actor.SUPERVISOR, evidence=wrong)
        raw = fx.act(released, p.Action.DEENROLL)
        denied = p.reconcile(raw, fx.evidence(raw, omit=p.Check.TERMINAL))
        self.assertEqual(denied.reason, "de_enrollment_proof_required")
        terminal = fx.settle(raw)
        self.assertEqual(fx.classify(terminal).reason, "enrollment_terminal")
        self.assertEqual(terminal.ledger, raw.ledger)
        with self.assertRaisesRegex(p.Refused, "pending_owner_line_and_clean_host_required"):
            fx.plan(terminal, p.Action.ENROLL)
        self.assertFalse(fx.serves(terminal))

    def test_W34b_W35_disposition_scope_two_boots_and_all_scratch(self):
        role = p.PROFILE_SCRATCH[0]
        prepared = fx.prepare(fx.enroll(fx.owner_selected()))
        opened = fx.settle(p.host_restart(prepared, 1))
        disposed = fx.act(opened, p.Action.DISPOSE, role)
        early = p.host_restart(disposed, 2)
        self.assertIsNone(early.readiness)
        current = fx.evidence(early)
        good = p.reconcile(early, current)
        self.assertIs(good.step.operation, p.Operation.PROJECT_OWNER_DISPOSITION)
        projected = p.apply(early, good.step, actor=p.Actor.SUPERVISOR, evidence=current)
        self.assertIsNone(projected.readiness)
        row = fx.fact(projected, "owner_disposition", role)
        self.assertEqual((row.attempt, *row.data), early.owner_dispositions[0])
        self.assertNotEqual(fx.classify(projected).step.operation, p.Operation.PROJECT_OWNER_DISPOSITION)
        bad_scope = list(early.owner_dispositions[0])
        bad_scope[2] += 1
        for state, clean, reason in (
            (early, False, "current_clean_policy_sample_required"),
            (replace(early, owner_dispositions=(tuple(bad_scope),)), True,
             "owner_disposition_authorization_missing"),
            (replace(early, enrollment=replace(early.enrollment, identity="changed")), True,
             "enrollment_binding_mismatch"),
            (replace(early, ledger=None), True, "ledger_missing_or_chain_broken"),
        ):
            evidence = replace(fx.evidence(state), policy_sample_clean=clean)
            self.assertEqual(p.reconcile(state, evidence).reason, reason)
        incident = fx.supervisor_sample(early, "separate-policy-observation")
        witness = fx.assert_edge(incident, fx.classify(incident).step)
        self.assertEqual(fx.classify(witness).reason, "supervisor_policy_incident_awaiting_owner_projection")

        selected = fx.settle(fx.act(prepared, p.Action.ABANDON))
        for role in p.PROFILE_SCRATCH[:2]:
            selected = fx.complete_role(selected, role)
        image_retired = fx.act(selected, p.Action.RETIRE_IMAGE)
        with self.assertRaisesRegex(p.Refused, "terminal_copy_or_key_disposition_unproved"):
            fx.plan(image_retired, p.Action.SEAL)

    def test_W12_allocated_entry_branches_share_model_fences(self):
        # E10 and E23–E26 are allocated to the named later entry paths.
        rows = (*range(1, 10), *range(11, 23), *range(27, 35))
        active = fx.enroll(fx.owner_selected())
        raw = fx.act(active, p.Action.PREPARE)
        prepared = fx.settle(raw)
        missing = replace(prepared, container=replace(prepared.container, authority=None))
        changed = fx.changed_directory(prepared, "live", inode=987654321)
        for entry in rows:
            with self.subTest(entry=f"E{entry:02d}"):
                self.assertTrue(p.may_serve(active, fx.evidence(active)))
                for state, reason in ((raw, "project_prepared_journal"),
                                      (missing, "settled_prepared_projection_missing_or_stale"),
                                      (changed, "directory_continuity_unproved")):
                    self.assertEqual(fx.classify(state).reason, reason)
                    self.assertFalse(p.may_serve(state, fx.evidence(state)))
                    with self.assertRaisesRegex(p.Refused, "ordinary_entry_held"):
                        fx.plan(state, p.Action.ADMIT)

    def test_P01_P09_exact_digest_rejects_wrong_recorded_scope_or_request(self):
        selected = fx.select(fx.enroll(fx.owner_selected()))
        role = p.PROFILE_SCRATCH[0]
        removed = fx.act(selected, p.Action.REMOVE_PATHS, role)
        row = fx.fact(removed, "scratch_paths_removed", role)
        number = row.data[1]
        request = p.begin(removed, p.Action.REQUEST, fx.evidence(removed, omit=p.Check.REMOVE),
                          actor=p.Actor.SUPERVISOR, role=role).after
        authorized = fx.fact(request, "retirement_request", role)
        self.assertEqual(p._request(authorized).removal_digest, row.digest)
        published = fx.assert_edge(request, fx.classify(request).step)
        slot = p._slot(published, role)
        bad = p._put_slot(published, replace(slot, request=replace(slot.request, removal_digest=p.ZERO)))
        self.assertEqual(fx.classify(bad).reason, "retirement_request_binding_mismatch")
        released = next(state for state in principals() if fx.phase(state) and fx.phase(state).kind == p.Phase.RELEASED
                        and fx.serves(state))
        cases = (
            (removed, p.Check.REMOVE, {"role": role, "generation": number},
             {"role": role, "generation": number + 1}),
            (released, p.Check.RELEASE, {"allocation": fx.phase(released).data[-1]}, {"allocation": ("foreign",)}),
        )
        for state, check, scope, wrong in cases:
            evidence = fx.evidence(state)
            exact, = (item for item in evidence.attestations if item.check is check
                      and all(getattr(item, key) == value for key, value in scope.items()))
            only_wrong = replace(evidence, attestations=(replace(exact, **wrong),))
            self.assertEqual(p._proof(state, only_wrong, check, **wrong), exact.digest)
            with self.assertRaisesRegex(p.Refused, "^recorded_proof_scope_mismatch$"):
                p._checked_proof(state, only_wrong, check, **wrong)
