"""Finite-state Gate B explorer, invariant oracles and Markdown generator."""

from collections import Counter, deque
from dataclasses import replace
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import os
import sys
import tempfile
import types
import unittest

from upms import gateb_protocol as p


def rows(state):
    return state.ledger.records if state.ledger is not None else ()


def phase(state):
    """Independent phase oracle. A rescission is evidence, never a phase."""
    canceled = {row.data[0] for row in rows(state) if row.kind == "rescission"}
    phase_kinds = {item.value for item in p.Phase}
    return next((row for row in reversed(rows(state))
                 if row.kind in phase_kinds
                 and row.digest not in canceled), None)


def facts(state, attempt):
    return {row.kind: row for row in rows(state) if row.attempt == attempt}


@lru_cache(maxsize=64)
def evidence_values(model, next_attempt, omit):
    return (tuple((check, "proof-" + check.value) for check in model.Check if check != omit),
            tuple((role, sha256(f"{next_attempt}/{role}".encode()).hexdigest())
                  for role in model.ROLES))


def evidence(state, omit=None):
    next_attempt = 1 + sum(row.kind == "prepared" for row in rows(state))
    attestations, nonces = evidence_values(p, next_attempt, omit)
    return p.Evidence(state, attestations,
                      p.Enrollment(state.instance, "enrollment-1", state.ledger_path,
                                   "proof-" + p.Check.FIRST.value, "pending"), nonces)


class Counterexample(AssertionError):
    def __init__(self, invariant, state, operation):
        self.invariant = invariant
        phase_now = phase(state)
        super().__init__(f"{invariant}: {operation}; phase={phase_now.kind if phase_now else 'none'}; "
                         f"attempt={phase_now.attempt if phase_now else 0}; "
                         f"chain={'/'.join(row.kind for row in rows(state)) or 'empty'}")


def check(condition, invariant, state, operation):
    if not condition:
        raise Counterexample(invariant, state, operation)


def classify(state, attestation):
    decision = p.reconcile(state, attestation)
    check(decision.outcome in tuple(p.Outcome)
          and bool(decision.reason)
          and (decision.step is not None) == (decision.outcome == p.Outcome.CONTINUE),
          "total classification", state, decision.reason)
    if state.ledger is not None and p._valid_chain(state.ledger):
        check(p.effective_phase(state) == phase(state), "irrevocable selection and phase head",
              state, decision.reason)
    return decision


def assert_edge(state, step, attestation):
    after = p.apply(state, step)
    operation = step.operation
    current = phase(state)
    attempt = current.attempt if current else 0
    before_facts = facts(state, attempt)
    container = state.container
    appended = rows(after)[len(rows(state)):]
    op = {action.value: action for action in p.Action}.get(operation)
    required = {
        p.Action.AUTHORIZE: p.Check.FIRST,
        p.Action.ENROLL: p.Check.FIRST,
        p.Action.PREPARE: p.Check.PREPARE,
        p.Action.ABANDON: p.Check.ABANDON,
        p.Action.FORWARD: p.Check.FORWARD,
        p.Action.CORRECTED: p.Check.CORRECTED,
        p.Action.RELEASE: p.Check.RELEASE,
    }
    check_required = required.get(op)
    if check_required is not None:
        check(attestation is not None and attestation.state == state
              and check_required in dict(attestation.attestations),
              "positive " + operation, state, operation)

    if operation == p.Action.ENROLL.value:
        check(state.enrollment is not None and state.enrollment.status == "pending"
              and state.ledger is not None and not rows(state)
              and container.authority is None and container.journal is None
              and container.stage_marker is None and container.retained_intent is None,
              "positive first_enrollment", state, operation)
    if operation == "activate_enrollment":
        check(state.enrollment is not None and state.enrollment.status == "pending"
              and len(rows(state)) == 1 and rows(state)[0].kind == "enrolled"
              and rows(state)[0].data[1] == state.enrollment.identity,
              "positive first_enrollment", state, operation)
    if operation == p.Action.PREPARE.value:
        previously_bound = {row.data[0] for row in rows(state) if row.kind == "prepared"
                            and row.digest not in {r.data[0] for r in rows(state) if r.kind == "rescission"}}
        check(state.enrollment is not None and state.enrollment.status == "active"
              and container.retained_intent is None and state.current not in previously_bound
              and container.journal is None and container.stage_marker is None
              and (current is None or current.kind == "released" and "released_settled" in before_facts),
              "positive prepared", state, operation)
    if operation == p.Action.INVENTORY.value or operation == p.Action.WRITE.value:
        needed = "prepared" if operation == p.Action.INVENTORY.value else "migration_started"
        check(current is not None and current.kind == needed and needed + "_settled" in before_facts
              and container.authority == current.digest and container.journal == current.digest
              and container.stage_marker == attempt,
              "F15-01 and first write fences", state, operation)
    if operation == p.Action.RELEASE.value:
        check(current is not None and current.kind == "sealed" and "sealed_settled" in before_facts
              and "accounted" in before_facts and "image_retired" in before_facts
              and ("retirement_ack" in before_facts or "owner_disposition" in before_facts)
              and state.request is None and container.authority == current.digest
              and container.journal == current.digest and container.stage_marker == attempt,
              "positive positive_release", state, operation)
    if operation.startswith("clear_released_"):
        check(current is not None and current.kind == "released"
              and "released_settled" in before_facts and container.authority == current.digest
              and attestation is not None and attestation.state == state
              and p.Check.RELEASE in dict(attestation.attestations)
              and after.container.retained_intent == container.retained_intent,
              "release fence clearance", state, operation)
    if operation == p.Action.ADOPT.value:
        ack, = appended
        request_id, old, successor, boot = ack.data
        number = next(row.data[0] for row in before_facts.values() if row.kind == "prepared")
        check(0 <= successor < len(state.generations)
              and not state.generations[successor].retired_by and not state.generations[successor].tainted,
              "retired scratch never adopted", state, operation)
        check(state.request is not None and old == number == state.request.generation
              and request_id == state.request.identity and state.request.attempt == attempt
              and any(c.request == state.request and c.boot == boot for c in state.completions)
              and state.current == successor == state.mapping and successor > old
              and state.readiness == (state.boot, successor)
              and all(g.retired_by == "restart" and not g.tainted
                      for g in state.generations[old + 1:successor]),
              "request-bound successor adoption", state, operation)

    for entry in appended:
        if entry.kind == "selected":
            check(not any(row.kind == "selected" and row.attempt == entry.attempt for row in rows(state)),
                  "irrevocable selection and phase head", state, operation)
            abandoned = entry.data[0] == p.Check.ABANDON
            wanted = "prepared" if abandoned else "migration_started"
            check(current is not None and current.kind == wanted and wanted + "_settled" in before_facts
                  and ("migration_write" in before_facts) != abandoned
                  and container.authority == current.digest and container.journal == current.digest
                  and container.stage_marker == attempt,
                  "positive " + operation, state, operation)
        if entry.kind == "rescission":
            check(current is not None and current.kind == "prepared" and entry.data == (current.digest,)
                  and "prepared_settled" not in before_facts,
                  "irrevocable selection and phase head", state, operation)

    nonce_ops = {"write_nonce_temporary", "sync_nonce_temporary", "remove_partial_nonce_temporary",
                 "rename_nonce",
                 "sync_visible_nonce", "sync_nonce_directory", "mark_registered"}
    if operation in nonce_ops:
        registered = {row.data[0] for row in rows(state) if row.kind == "registered"}
        _, bindings = before_facts["prepared"].data
        if operation == "mark_registered":
            binding = appended[0].data[0]
        else:
            changed = [role for role in p.ROLES if directory(state, role) != directory(after, role)]
            check(len(changed) == 1, "one nonce publication target", state, operation)
            binding = next(item for item in bindings if item.role == changed[0])
        actual = directory(state, binding.role)
        check(binding not in registered, "nonce replay after registration", state, operation)
        check(actual is not None and actual.object_id == binding.object_id
              and actual.inode == binding.inode and actual.filesystem == binding.filesystem
              and actual.protection == binding.protection
              and actual.system_identifier == binding.system_identifier,
              "nonce requires directory continuity", state, operation)
        if operation == "mark_registered":
            check(actual.final == binding.nonce and actual.file_synced and actual.directory_synced
                  and not actual.temporary, "registered requires both syncs", state, operation)
    return after


def directory(state, role):
    return state.scratch if role == "scratch" else next(
        (entry for entry in state.container.directories if entry.role == role), None)


def update_directory(state, role, **changes):
    item = replace(directory(state, role), **changes)
    if role == "scratch":
        return replace(state, scratch=item)
    return replace(state, container=replace(state.container, directories=tuple(
        item if entry.role == role else entry for entry in state.container.directories)))


def allowed_by_bound(state, action):
    if action == p.Action.PREPARE:
        return sum(r.kind == "prepared" for r in rows(state)) - sum(
            r.kind == "rescission" for r in rows(state)) < 2
    if action == p.Action.RESCIND:
        return not any(r.kind in ("rescission", "released") for r in rows(state))
    if action == p.Action.RETIRE_IMAGE:
        return any(r.kind in ("retirement_ack", "owner_disposition")
                   and r.attempt == phase(state).attempt for r in rows(state))
    if action == p.Action.ABANDON:
        current = phase(state)
        if current is not None:
            fs = facts(state, current.attempt)
            # The no-write profiles are before residue and after verified capture.
            return "inventory" not in fs or "image" in fs
    if action == p.Action.DEENROLL:
        return sum(r.kind == "released_settled" for r in rows(state)) == 2
    return True


def command_edges(state, attestation, decision):
    # Probe authority-bearing commands at holds and prefixes too. At a
    # coherent state try all commands, including conflicting selections.
    commands = tuple(p.Action) if decision.outcome == p.Outcome.PROCEED else (
        p.Action.AUTHORIZE, p.Action.ENROLL, p.Action.RESCIND, p.Action.PREPARE,
        p.Action.START, p.Action.WRITE, p.Action.ABANDON, p.Action.FORWARD,
        p.Action.CORRECTED, p.Action.ADOPT, p.Action.DISPOSE, p.Action.RELEASE,
    )
    for action in commands:
        if not allowed_by_bound(state, action):
            continue
        try:
            step = p.begin(state, action, attestation)
        except p.Refused:
            continue
        after = assert_edge(state, step, attestation)
        required = p.CHECKS.get(action)
        if required is not None:
            missing = replace(attestation, attestations=tuple(
                pair for pair in attestation.attestations if pair[0] != required))
            try:
                unproved = p.begin(state, action, missing)
            except p.Refused:
                pass
            else:
                assert_edge(state, unproved, missing)
                check(False, "positive " + action.value, state, "missing proof was accepted")
        yield action.value, after


def registration_faults(state, decision):
    if decision.step is None or decision.step.operation not in (
        "write_nonce_temporary", "rename_nonce", "sync_visible_nonce"
    ):
        return
    role, = (role for role in p.ROLES if directory(state, role) != directory(decision.step.after, role))
    observed = directory(state, role)
    if decision.step.operation == "write_nonce_temporary":
        yield "crash_partial_nonce_temporary:" + role, update_directory(state, role, temporary="partial")
        yield "malformed_final:" + role, update_directory(state, role, final="malformed")
    if decision.step.operation == "sync_visible_nonce":
        yield "crash_rename_not_persisted:" + role, update_directory(
            state, role, final="", temporary=observed.final, temporary_synced=True)


def loss_cases(state):
    if state.ledger is not None:
        yield "ledger_file", replace(state, ledger=None), True
        yield "ledger_tail", replace(state, ledger=replace(state.ledger, tail="missing")), True
        for index, item in enumerate(rows(state)):
            ledger = replace(state.ledger, records=rows(state)[:index] + rows(state)[index + 1:])
            yield f"ledger_row_{index + 1}:{item.kind}", replace(state, ledger=ledger), True
    if state.enrollment:
        yield "enrollment_line", replace(state, enrollment=None), not state.booting
    yield "generation_serial", replace(state, generation_serial=-1), True
    if state.current is not None:
        yield "generation_current", replace(state, current=None), True
    if state.opening is not None:
        yield "generation_opening", replace(state, opening=None), True
    for index, gen in enumerate(state.generations):
        yield f"generation_{gen.number}", replace(
            state, generations=state.generations[:index] + state.generations[index + 1:]), True
    for index, completion in enumerate(state.completions):
        yield f"completion_{completion.request.identity}", replace(
            state, completions=state.completions[:index] + state.completions[index + 1:]), True
    if state.restore_events:
        yield "restore_event", replace(state, restore_events=state.restore_events[1:]), True

    current = phase(state)
    attempt = current.attempt if current else 0
    fs = facts(state, attempt)
    settled = current and fs.get(current.kind + "_settled")
    for name in ("authority", "journal", "stage_marker", "retained_intent"):
        if getattr(state.container, name) is not None:
            detect = bool(settled and (current.kind != "released" or name == "authority"))
            if name == "stage_marker" and current.kind == "released":
                detect = not settled
            if name == "retained_intent":
                detect = "original_retention_settled" in fs
            yield name, replace(state, container=replace(state.container, **{name: None})), detect and not state.booting
    if state.request:
        gen = state.generations[state.request.generation]
        detect = bool(gen.close_request and "retirement_ack" not in fs
                      and "owner_disposition" not in fs)
        # Boot bookkeeping may run before reporting a bound attempt's hold.
        yield "request_file", replace(state, request=None), detect and not state.booting
    if state.readiness:
        yield "readiness", replace(state, readiness=None), False
    if state.policy_uncertain is not None:
        yield "policy_sample", replace(state, policy_uncertain=None), True
        yield "policy_guard", replace(state, policy_guard=False), True
    for role in p.ROLES:
        item = directory(state, role)
        if item is None:
            continue
        registered = any(row.kind == "registered" and row.data[0].object_id == item.object_id
                         for row in rows(state))
        if item.final:
            yield "nonce_final:" + role, update_directory(
                state, role, final="", file_synced=False, directory_synced=False), registered and not state.booting
        if item.temporary:
            yield "nonce_temporary:" + role, update_directory(state, role, temporary="", temporary_synced=False), False


RECHECK_OPERATIONS = {
    "activate_enrollment", "mark_enrollment_terminal",
    "project_migration_started_authority", "project_selected_authority", "project_released_authority",
    "settle_released", "clear_released_journal", "clear_released_stage_marker",
    "project_retained_original_intent", "settle_retained_original_intent",
    "close_requested_mapping", "record_request_completion", "successor_reserve_generation",
    "successor_open_mapping", "successor_publish_generation", "publish_successor_readiness",
    "record_restart_retirement", "boot_reserve_generation", "boot_open_mapping",
    "boot_publish_generation", "boot_retire_interrupted_open", "boot_publish_readiness",
}


class Exploration:
    def __init__(self, rule, table=None):
        self.rule = rule
        self.table = table
        self.nodes = []
        self.index = {}
        self.counts = Counter()
        self.fault_rows = {}
        self.continuations = {}
        self.operations = Counter()
        self.holds = Counter()
        self.crash_contexts = set()

    def add(self, state, parent, edge):
        if state not in self.index:
            self.index[state] = len(self.nodes)
            self.nodes.append((state, parent, edge))
        return self.index[state]

    def recover(self, state, parent, label, expect_hold=False, invariant="detectable record loss"):
        """Follow the recovery-only suffix. Also crash after each prefix."""
        seen = set()
        first = True
        groups = []
        while True:
            attestation = evidence(state)
            decision = classify(state, attestation)
            if first and expect_hold:
                if decision.step is not None:
                    assert_edge(state, decision.step, attestation)
                check(decision.outcome == p.Outcome.HOLD, invariant, state, label)
            first = False
            check(state not in seen, "continuations terminate", state, label)
            seen.add(state)
            self.crashes(state, decision, label)
            if self.table is not None:
                groups.append(decision.outcome.value + " / " + decision.reason)
            if decision.step is None:
                break
            self.operations[decision.step.operation] += 1
            state = assert_edge(state, decision.step, attestation)
        if self.table is not None:
            self.fault_rows.setdefault(tuple(groups), []).append(label)
        self.counts["incident traces"] += 1
        self.counts["incident recovery visits"] += len(seen)
        return state, decision

    def crashes(self, state, decision, via):
        if state in self.crash_contexts:
            return
        self.crash_contexts.add(state)
        once = p.process_crash(state)
        check(once == state, "crash preserves durable state", state, via)
        recovered = classify(once, evidence(once))
        check(recovered == decision, "crash classification deterministic", state, via)
        twice = p.process_crash(once)
        check(classify(twice, evidence(twice)) == recovered,
              "crash classification deterministic", state, via)
        self.counts["process crash checks"] += 2
        if recovered.step is not None:
            after = p.apply(once, recovered.step)
            twice = p.process_crash(after)
            after_decision = classify(after, evidence(after))
            check(classify(twice, evidence(twice)) == after_decision,
                  "second crash during recovery", state, via)
            self.counts["second crashes after a recovery step"] += 1
            if recovered.step.operation == "record_request_completion":
                no_attribution = evidence(state, omit=p.Check.CLOSE_RESULT)
                check(classify(state, no_attribution).outcome == p.Outcome.HOLD,
                      "closure attribution required", state, via)
            self.continuations[state] = after

    def check_termination(self):
        done = set()
        for state in self.continuations:
            seen = set()
            while state in self.continuations and state not in done:
                check(state not in seen, "continuations terminate", state, "reconciliation cycle")
                seen.add(state)
                state = self.continuations[state]
            done.update(seen)

    def run(self, *, incidents=True):
        initial = p.initial_state(self.rule)
        self.add(initial, None, "initial")
        queue = deque([0])
        visited = {0}
        while queue:
            index = queue.popleft()
            state, parent, via = self.nodes[index]
            attestation = evidence(state)
            decision = classify(state, attestation)
            self.crashes(state, decision, via)
            if decision.outcome == p.Outcome.HOLD:
                self.holds[decision.reason] += 1
            successors = []
            if decision.step is not None:
                successors.append((decision.step.operation, assert_edge(state, decision.step, attestation)))
            without = classify(state, None)
            if without.step is not None:
                check(without.step.operation not in RECHECK_OPERATIONS,
                      "fresh recovery proofs required", state, without.step.operation)
            successors.extend(command_edges(state, attestation, decision))
            if incidents and state.boot == 0:
                successors.append(("host_restart", p.host_restart(state)))
            for name, after in successors:
                self.operations[name] += 1
                target = self.add(after, index, name)
                if target not in visited:
                    visited.add(target)
                    queue.append(target)
            if incidents:
                self.incidents(index, state, decision, initial.container)
            if self.table is not None:
                self.table.row(index, parent, via, state, decision, without, self.fault_rows)
                self.fault_rows.clear()
        self.check_termination()
        self.counts["main durable states"] = len(visited)
        self.counts["unique durable states including incident prefixes"] = (
            len(self.crash_contexts))
        return self

    def incidents(self, index, state, decision, snapshot):
        for name, after, detect in loss_cases(state):
            self.recover(after, index, "loss:" + name, detect)
        current = phase(state)
        current_facts = facts(state, current.attempt) if current else {}
        for role in p.ROLES:
            item = directory(state, role)
            if item is None:
                continue
            bound = current is not None and "prepared" in current_facts and any(
                b.object_id == item.object_id for b in current_facts["prepared"].data[1])
            for reuse in (False, True):
                name = "inode_reuse:" if reuse else "directory_removed:"
                after = p.directory_lost(state, role, reuse_inode=reuse)
                if (bound and not state.booting and
                        (not reuse or any(row.kind == "registered" and row.data[0].object_id == item.object_id
                                          for row in rows(state)))):
                    observed = classify(after, evidence(after))
                    if observed.step is not None:
                        assert_edge(after, observed.step, evidence(after))
                    check(observed.outcome == p.Outcome.HOLD, "nonce requires directory continuity",
                          after, name + role)
                self.recover(after, index, name + role)
        for name, after in registration_faults(state, decision):
            self.recover(after, index, name, name.startswith("malformed_final"),
                         "malformed final nonce holds")
        if state.request is not None:
            for name, wrong in (("request_identity", replace(state.request, identity="different")),
                                ("request_generation", replace(
                                    state.request, generation=state.request.generation + 1))):
                after = replace(state, request=wrong)
                self.recover(after, index, "wrong_request:" + name,
                             not state.booting and decision.outcome != p.Outcome.CONTINUE
                             and decision.reason.startswith("awaiting_explicit"),
                             "request-bound successor adoption")
        if state.mapping is not None:
            after = p.sampled_policy_violation(state)
            self.recover(after, index, "sampled_policy_violation", True, "sampled violation holds")
            for name, lost, detect in loss_cases(after):
                if name in ("policy_sample", "policy_guard"):
                    self.recover(lost, index, "sample_then_loss:" + name, detect)
            tainted = p.apply(after, p.record_policy_taint(after))
            self.recover(tainted, index, "persist_sampled_taint")
        if current is not None:
            scenarios = [("bootstrap_snapshot", snapshot)]
            parent = self.nodes[index][1]
            while parent is not None:
                ancestor, parent, _ = self.nodes[parent]
                if ancestor.container not in (snapshot, state.container):
                    scenarios.append(("previous_container_snapshot", ancestor.container))
                    break
            if current.kind == "released" and current_facts.get("released_settled") and (
                state.container.journal is None and state.container.stage_marker is None
            ):
                # Ordinary writes are absent from State. Their rollback can
                # restore exactly these same protocol-observable bytes.
                scenarios.append(("matching_released_snapshot", state.container))
            for name, container in scenarios:
                before = state
                if self.rule == p.RestoreRule.VIA_TOOL:
                    before = p.apply(state, p.record_restore(state, name))
                    self.recover(before, index, "restore_intent:" + name, True, "tracked restore holds")
                    event_lost = replace(before, restore_events=())
                    self.recover(event_lost, index, "restore_intent_event_loss:" + name, True)
                after = p.restore_container(before, container)
                tracked = self.rule == p.RestoreRule.VIA_TOOL
                mismatch = (not state.booting and container.authority != state.container.authority
                            and bool(current_facts.get(current.kind + "_settled")))
                detect = tracked or mismatch
                final, classified = self.recover(after, index, "restore:" + name, detect,
                                                 "tracked restore holds" if tracked else "stale restore holds")
                if name == "matching_released_snapshot" and not detect:
                    check(after == state and classified.outcome == p.Outcome.PROCEED
                          and p.may_serve(final, evidence(final)),
                          "matching untracked restore is indistinguishable", state, name)


class TestGateBProtocol(unittest.TestCase):
    def test_exhaustive(self):
        destination = os.environ.get("UPMS_GATEB_PROTOCOL_TABLE")
        if destination:
            with Path(destination).open("w", encoding="utf-8", newline="\n") as out:
                self.explore_profiles(ReachabilityTable(out))
        else:
            self.explore_profiles(None)

    def explore_profiles(self, table):
        for rule in p.RestoreRule:
            with self.subTest(restore_rule=rule.value):
                if table is not None:
                    table.profile(rule)
                exploration = Exploration(rule, table).run()
                print(rule.value, dict(exploration.counts), flush=True)
                print("operations", dict(sorted(exploration.operations.items())), flush=True)
                for operation in (
                    "activate_enrollment", "settle_prepared", "settle_migration_started",
                    "settle_selected", "settle_sealed", "settle_released",
                    "clear_released_journal", "clear_released_stage_marker",
                    "activate_enrollment", "mark_enrollment_terminal", "finish_rescission",
                    "record_request_completion", "acknowledge_and_adopt_successor",
                    "owner_disposes_unavailable_scratch", "mark_registered",
                ):
                    self.assertGreater(exploration.operations[operation], 0, operation)
                released_two = [state for state, _, _ in exploration.nodes
                                if sum(r.kind == "released_settled" for r in rows(state)) == 2
                                and p.may_serve(state, evidence(state))]
                self.assertTrue(released_two, "no two successive fully released attempts")
                rotated = sum(any(row.kind == "retirement_ack" and row.data[2] > row.data[1] + 1
                                  for row in rows(state)) for state, _, _ in exploration.nodes)
                self.assertGreater(rotated, 0, "no adoption through an intervening retired successor")
                print(f"two released attempts {len(released_two)}; skipped retired generation {rotated}", flush=True)
                if table is not None:
                    table.summary(exploration.counts)
        if table is not None:
            table.dictionary()

    def test_explicit_recovery_witnesses(self):
        def act(state, action):
            return assert_edge(state, p.begin(state, action, evidence(state)), evidence(state))

        def settle(state):
            seen = set()
            while True:
                self.assertNotIn(state, seen)
                seen.add(state)
                attestation = evidence(state)
                decision = classify(state, attestation)
                if decision.step is None:
                    return state
                state = assert_edge(state, decision.step, attestation)
                state = p.process_crash(state)

        initial = p.initial_state(p.RestoreRule.VIA_TOOL)
        enrolled = settle(act(act(initial, p.Action.AUTHORIZE), p.Action.ENROLL))
        state = enrolled
        for _ in range(2):
            state = act(state, p.Action.PREPARE)
            # Selection and copy accounting remain fenced at both F15-01 placements.
            journal = classify(state, evidence(state)).step
            state = assert_edge(state, journal, evidence(state))
            state = p.process_crash(state)
            self.assertFalse(p.may_serve(state, evidence(state)))
            with self.assertRaises(p.Refused):
                p.begin(state, p.Action.INVENTORY, evidence(state))
            authority = classify(state, evidence(state)).step
            projected = assert_edge(state, authority, evidence(state))
            authority_only = replace(projected, container=replace(projected.container, journal=None))
            self.assertEqual(classify(authority_only, evidence(authority_only)).outcome, p.Outcome.HOLD)
            state = act(state, p.Action.RESCIND)
            state = settle(p.process_crash(state))
            self.assertIsNone(p.effective_phase(state))
        self.assertEqual(sum(row.kind == "rescission" for row in rows(state)), 2)
        with self.assertRaises(p.Refused):
            p.apply(state, journal)

        prepared = settle(act(state, p.Action.PREPARE))
        selected = settle(act(prepared, p.Action.ABANDON))
        removed = act(selected, p.Action.REMOVE_PATHS)
        requested = settle(act(removed, p.Action.REQUEST))
        request = requested.request
        self.assertIsNotNone(request)
        closing = act(requested, p.Action.CLOSE)
        close = classify(closing, evidence(closing)).step
        closed = assert_edge(closing, close, evidence(closing))
        no_result = evidence(closed, omit=p.Check.CLOSE_RESULT)
        self.assertEqual(classify(p.process_crash(closed), no_result).outcome, p.Outcome.HOLD)
        ready = settle(closed)
        self.assertEqual(p.retirement_completion(ready, request, evidence(ready)).request, request)
        with self.assertRaises(p.Refused):
            p.retirement_completion(ready, replace(request, generation=ready.current), evidence(ready))

        # Boot retires the unpublished/unadopted generation without changing
        # the attempt's g0 disposition. Only g2 is eligible for the ack.
        rebooted = settle(p.host_restart(ready))
        self.assertGreater(rebooted.current, ready.current)
        self.assertEqual(rebooted.generations[ready.current].retired_by, "restart")
        adopted = settle(act(rebooted, p.Action.ADOPT))
        self.assertIsNone(adopted.request)
        self.assertEqual(p.retirement_completion(adopted, request, evidence(adopted)).request, request)
        tainted_successor = p.sampled_policy_violation(ready)
        tainted_successor = p.apply(tainted_successor, p.record_policy_taint(tainted_successor))
        successor_hold = settle(p.host_restart(tainted_successor))
        self.assertEqual(classify(successor_hold, evidence(successor_hold)).reason,
                         "other_tainted_generation_requires_owner_resolution")
        with self.assertRaises(p.Refused):
            p.begin(successor_hold, p.Action.ADOPT, evidence(successor_hold))

        violation = p.sampled_policy_violation(selected)
        rebooted_unknown = p.host_restart(violation)
        self.assertEqual(classify(rebooted_unknown, evidence(rebooted_unknown)).outcome, p.Outcome.HOLD)
        tainted = p.apply(rebooted_unknown, p.record_policy_taint(rebooted_unknown))
        held = settle(tainted)
        self.assertTrue(held.generations[0].tainted)
        self.assertEqual(classify(held, evidence(held)).reason,
                         "bound_scratch_requires_explicit_disposition")
        with self.assertRaises(p.Refused):
            p.begin(held, p.Action.DISPOSE, evidence(held, omit=p.Check.DISPOSE))
        with self.assertRaises(p.Refused):
            p.begin(held, p.Action.RELEASE, evidence(held))
        disposed = settle(act(held, p.Action.DISPOSE))
        sealed = settle(act(act(disposed, p.Action.RETIRE_IMAGE), p.Action.SEAL))
        accounted = act(sealed, p.Action.ACCOUNT)
        release_pending = act(accounted, p.Action.RELEASE)
        with self.assertRaises(p.Refused):
            p.begin(release_pending, p.Action.PREPARE, evidence(accounted))
        self.assertFalse(p.may_serve(release_pending, evidence(release_pending)))
        released = settle(release_pending)
        self.assertTrue(p.may_serve(released, evidence(released)))
        self.assertEqual(settle(act(released, p.Action.DEENROLL)).enrollment.status, "terminal")

    def test_counterfactuals(self):
        global p
        original = p
        source = Path(original.__file__).read_text(encoding="utf-8")
        for name, invariant, old, new, incidents in MUTATIONS:
            with self.subTest(mutation=name):
                self.assertEqual(source.count(old), 1)
                changed = source.replace(old, new, 1)
                with tempfile.TemporaryDirectory(prefix="upms-gateb-counterfactual-") as tmp:
                    path = Path(tmp) / "gateb_protocol.py"
                    path.write_text(changed, encoding="utf-8")
                    module = types.ModuleType("_gateb_counterfactual")
                    sys.modules[module.__name__] = module
                    try:
                        exec(compile(path.read_bytes(), str(path), "exec"), module.__dict__)
                        p = module
                        with self.assertRaises(Counterexample) as caught:
                            Exploration(p.RestoreRule.VIA_TOOL).run(incidents=incidents)
                        self.assertEqual(caught.exception.invariant, invariant)
                        print(f"mutation {name} {sha256(path.read_bytes()).hexdigest()}"
                              f" caught {caught.exception}", flush=True)
                    finally:
                        p = original
                        del sys.modules[module.__name__]


class ReachabilityTable:
    def __init__(self, out):
        self.out = out
        self.groups = {}
        self.write("# Gate B protocol model reachable states")
        self.write("")
        self.write("Generated by `tests/test_gateb_protocol.py` under SSDP 7.2.1. "
                   "The evidence record binds the source and this table.")
        self.write("")
        self.write("Each numbered row is reconstructed from its predecessor and incoming event. "
                   "Each incident identifier expands to the listed injected events and their ordered classification "
                   "suffix. Successive arrows advance one durable recovery step. For a grouped "
                   "ledger-row loss, remove each indicated row independently while keeping the tail. "
                   "The same state can occur in distinct incident suffixes. Process crashes are "
                   "self-loops on the durable state and are checked with fresh observations. "
                   "The nonce crash cases include alternate persisted bytes. `proceed` admits "
                   "explicit protocol commands only. Ordinary entry uses `may_serve`.")
        self.write("")

    def write(self, line):
        self.out.write(line + "\n")

    def profile(self, rule):
        self.write(f"## `{rule.value}`")
        self.write("")
        self.write("| State | From | Incoming event | Durable summary | With recheck proofs | Without recheck proofs | Incident classifications |")
        self.write("|---:|---:|---|---|---|---|---|")

    def row(self, index, parent, via, state, decision, without, incidents):
        current = phase(state)
        head = f"{current.kind}@{current.attempt}" if current else "-"
        records = rows(state)

        def ref(digest):
            return next((f"L{i}" for i, row in enumerate(records, 1) if row.digest == digest), "-")

        local = state.container
        line = state.enrollment.status if state.enrollment else "-"
        tail = records[-1].kind if records else "-"
        host = f"b{state.boot} g{state.current} m{state.mapping}"
        marker = local.stage_marker if local.stage_marker is not None else "-"
        held = local.retained_intent if local.retained_intent is not None else "-"
        summary = (f"{line}; L{len(records)} {tail}; {head}; A {ref(local.authority)} "
                   f"J {ref(local.journal)} S {marker} O {held}; {host}")

        def summarize(events):
            ledgers = [event for event in events if event.startswith("loss:ledger_row_")]
            others = [event for event in events if not event.startswith("loss:ledger_row_")]
            if ledgers:
                positions = [int(event.split(":")[1].removeprefix("ledger_row_")) for event in ledgers]
                formatted = (f"ledger rows {positions[0]}–{positions[-1]}"
                             if positions == list(range(positions[0], positions[-1] + 1)) and len(positions) > 1
                             else "ledger rows " + ", ".join(map(str, positions)))
                others.insert(0, formatted)
            return ", ".join(others)

        groups = ((summarize(events), path) for path, events in incidents.items())
        ids = [self.groups.setdefault(group, len(self.groups) + 1) for group in groups]
        suffixes = " ".join(f"I{identifier}" for identifier in ids)
        self.write(f"| {index} | {parent if parent is not None else '-'} | `{via}` | "
                   f"`{summary}` | {decision.outcome.value} / {decision.reason} | "
                   f"{without.outcome.value} / {without.reason} | {suffixes} |")

    def dictionary(self):
        self.write("## Incident definitions")
        self.write("")
        self.write("| ID | Event or independent events from the numbered state | Classification and continuation |")
        self.write("|---|---|---|")
        for (events, path), identifier in self.groups.items():
            self.write(f"| I{identifier} | `{events}` | {' → '.join(path)} |")
        self.write("")

    def summary(self, counts):
        self.write("")
        self.write(", ".join(f"{name} {value:,}" for name, value in sorted(counts.items())) + ".")
        self.write("")


MUTATIONS = (
    ("unclassified_hold", "total classification",
     "return Decision(Outcome.HOLD, reason)", 'return Decision("unclassified", reason)', False),
    ("no_first_enrollment_proof", "positive first_enrollment",
     '    _require(check is None or _has(state, evidence, check), "current_proof_required")',
     '    _require(action == Action.ENROLL or check is None or _has(state, evidence, check), "current_proof_required")',
     False),
    ("no_new_attempt_proof", "positive prepared",
     '    _require(check is None or _has(state, evidence, check), "current_proof_required")',
     '    _require(action == Action.PREPARE or check is None or _has(state, evidence, check), "current_proof_required")',
     False),
    ("no_selection_proof", "positive select_no_write_original",
     '    _require(check is None or _has(state, evidence, check), "current_proof_required")',
     '    _require(action == Action.ABANDON or check is None or _has(state, evidence, check), "current_proof_required")',
     False),
    ("select_twice", "irrevocable selection and phase head",
     "    if action in (Action.ABANDON, Action.FORWARD, Action.CORRECTED):",
     """    if action == Action.FORWARD and head.kind == Phase.SELECTED:
        return _append(state, Phase.SELECTED, attempt, Check.FORWARD.value, "live", head.digest)
    if action in (Action.ABANDON, Action.FORWARD, Action.CORRECTED):""", False),
    ("wrong_completion_request", "request-bound successor adoption",
     'return _append(state, "retirement_ack", attempt, state.request.identity, number,',
     'return _append(state, "retirement_ack", attempt, "unrelated-request", number,', False),
    ("reuse_retired_generation", "retired scratch never adopted",
     "                       state.current, completion.boot)", "                       number, completion.boot)", False),
    ("no_release_proof", "positive positive_release",
     '    _require(check is None or _has(state, evidence, check), "current_proof_required")',
     '    _require(action == Action.RELEASE or check is None or _has(state, evidence, check), "current_proof_required")',
     False),
    ("clear_fence_before_authority", "release fence clearance",
     "    if container.authority == previous_digest:\n        if container.journal",
     """    if release and container.authority == previous_digest:
        return _continue(state, "clear_released_journal", replace(
            state, container=replace(container, journal=None)))
    if container.authority == previous_digest:
        if container.journal""", False),
    ("inode_alone", "nonce requires directory continuity",
     "            and directory.object_id == binding.object_id\n", "", True),
    ("replay_registered_nonce", "nonce replay after registration",
     '    reason = _allocation_check(state, history)\n    if reason:',
     '''    reason = _allocation_check(state, history)
    if reason == "registered_nonce_missing_or_unverified":
        prepared = _prepared(history, head.attempt)
        for binding in prepared.data[1]:
            directory = _directory(state, binding.role)
            if directory is not None and binding in history.registrations and not directory.final:
                return _nonce_step(state, prepared, binding)
    if reason:''', True),
    ("ignore_missing_ledger", "detectable record loss",
     "    reason = _loss_or_restore(state)\n    if reason:",
     '''    reason = _loss_or_restore(state)
    if reason == "ledger_missing_or_chain_broken":
        return Decision(Outcome.PROCEED, "ignore_lost_ledger")
    if reason:''', True),
    ("ignore_recorded_restore", "tracked restore holds",
     '    if state.restore_events:\n        return "owner_restore_pending_provenance"\n', "", True),
    ("reconcile_without_advancing", "continuations terminate",
     'return Decision(Outcome.CONTINUE, operation, Step(operation, state, after))',
     'return Decision(Outcome.CONTINUE, operation, Step(operation, state, state))', False),
)
