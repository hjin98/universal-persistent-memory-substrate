"""Bounded three-role exploration, independent assertions and table generation."""

from collections import Counter, defaultdict
from dataclasses import fields, replace
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import os
import sys
from time import perf_counter
import types
import unittest

from upms import gateb_protocol as p


def rows(state):
    return state.ledger.records if state.ledger else ()


def phase(state):
    canceled = {row.data[0] for row in rows(state) if row.kind == "rescission"}
    phases = {item.value for item in p.Phase}
    return next((row for row in reversed(rows(state))
                 if row.kind in phases and row.digest not in canceled), None)


def facts(state):
    current = phase(state)
    return tuple(row for row in rows(state) if current and row.attempt == current.attempt)


def fact(state, kind, role=None):
    return next((row for row in reversed(facts(state)) if row.kind == kind
                 and (role is None or row.data[0] == role)), None)


def directory(role, generation=None):
    # Synthetic observations are owned by the test environment.
    persistent = generation is None
    return p.Directory(
        role, f"observed:{role}:{generation}", 101 + p.PERSISTENT_ROLES.index(role) if persistent else 201,
        "instance-fs" if persistent else f"fs:{role}:{generation}",
        "luks2" if persistent else "plain-ephemeral",
        system_identifier=f"pg:{role}" if role in ("live", "stage") else "",
        witness_qualified=True, witness_provider="fixture-non-aliasing")


def initial(rule=None):
    kwargs = dict(instance="example", ledger_path="external-ledger",
                  directories=tuple(directory(role) for role in p.PERSISTENT_ROLES),
                  boot=0, scratches=tuple(p.Scratch(role, (p.Generation(0),), 0, 0, directory(role, 0))
                                         for role in p.PROFILE_SCRATCH))
    return p.initial_state(**kwargs) if rule is None else p.initial_state(rule, **kwargs)


@lru_cache(maxsize=128)
def evidence_values(model, serial, omit):
    return (tuple((check, "proof-" + check.value) for check in model.Check if check != omit),
            tuple((role, sha256(f"{serial}/{role}".encode()).hexdigest()) for role in model.ROLES),
            tuple((role, f"request:{serial}:{role}") for role in model.PROFILE_SCRATCH))


def evidence(state, omit=None):
    serial = 1 + sum(row.kind in ("prepared", "re_registration") for row in rows(state))
    attestations, nonces, request_ids = evidence_values(p, serial, omit)
    return p.Evidence(state, attestations, p.Enrollment(
        state.instance, "enrollment-1", state.ledger_path, "proof-" + p.Check.FIRST.value, "pending"),
        nonces, request_ids)


OWNER_ACTIONS = {"authorize_first_enrollment", "begin_owner_close",
                 "owner_disposes_unavailable_scratch", "owner_resolves_unbound_scratch"}
ROLE_ACTIONS = {"verify_scratch_path_removal", "request_retirement", "begin_owner_close",
                "acknowledge_and_adopt_successor", "owner_disposes_unavailable_scratch",
                "owner_resolves_unbound_scratch"}
OWNER_STEPS = OWNER_ACTIONS | {
    "activate_enrollment", "mark_enrollment_terminal", "record_restart_retirement",
    "retire_interrupted_open", "reserve_generation", "open_mapping", "publish_generation",
    "publish_readiness", "close_requested_mapping", "record_request_completion",
    "record_owner_restore", "persist_generation_taint",
}


class Counterexample(AssertionError):
    pass


def check(condition, property_name, state, operation=""):
    if not condition:
        current = phase(state)
        raise Counterexample(
            f"{property_name}: {operation}; phase={current.kind if current else '-'}; "
            f"boot={state.boot}; chain={'/'.join(row.kind for row in rows(state)) or '-'}")


def plan(state, action, role=None, *, generation=None, omit=None):
    actor = p.Actor.OWNER_TOOL if action.value in OWNER_ACTIONS else p.Actor.SUPERVISOR
    return p.begin(state, action, evidence(state, omit), actor=actor, role=role, generation=generation)


def classify(state):
    decision = p.reconcile(state, evidence(state))
    check(isinstance(decision.outcome, p.Outcome) and bool(decision.reason)
          and (decision.step is not None) == (decision.outcome == p.Outcome.CONTINUE),
          "total classification", state, decision.reason)
    if state.ledger is not None and p._valid_chain(state.ledger):
        check(p.effective_phase(state) == phase(state), "effective phase", state)
    return decision


def closed_roles(state):
    return {row.data[0] for row in facts(state)
            if row.kind in ("retirement_ack", "owner_disposition")}


def assert_edge(state, step):
    operation = step.operation.value
    expected = p.Actor.OWNER_TOOL if operation in OWNER_STEPS else p.Actor.SUPERVISOR
    check(step.actor == expected, "attribution", state, operation)
    opened = None
    if operation == "open_mapping":
        slot = p._slot(state, step.role)
        check(step.after is None, "mapping identity is observed", state, operation)
        opened = directory(step.role, slot.opening[0])
    after = p.apply(state, step, actor=expected, opened=opened)
    check(state != after, "continuation advances", state, operation)
    current = phase(state)
    container = state.container
    if operation in ("register_copy_obligation", "authorize_capture_reader", "verify_image",
                     "migration_started", "first_migration_write"):
        needed = "migration_started" if operation == "first_migration_write" else "prepared"
        check(current and current.kind == needed and fact(state, needed + "_settled")
              and container.authority == container.journal == current.digest
              and container.stage_marker == current.attempt,
              "F15-01 and first write", state, operation)
    if operation in ("terminal_seal", "positive_release", "settle_released",
                     "clear_released_journal", "clear_released_stage_marker"):
        check(closed_roles(state) == set(p.PROFILE_SCRATCH)
              and not any(slot.request for slot in state.scratches) and fact(state, "image_retired"),
              "all role dispositions", state, operation)
    if operation.startswith("clear_released_"):
        check(current.kind == "released" and fact(state, "released_settled")
              and container.authority == current.digest
              and after.container.retained_intent == container.retained_intent,
              "release fence clearance", state, operation)
    if operation == "acknowledge_and_adopt_successor":
        ack = rows(after)[-1]
        role, request, old, successor, boot = ack.data
        slot = p._slot(state, role)
        check(not slot.generations[successor].retired_by and not slot.generations[successor].tainted,
              "unretired untainted successor", state, operation)
        check(slot.request is not None and role == step.role == slot.request.role
              and dict(fact(state, "prepared").data[0])[role] == old == slot.request.generation
              and request == slot.request.identity and old < successor == slot.current == slot.mapping
              and slot.request.attempt == current.attempt
              and any(c.request == slot.request and c.boot == boot for c in slot.completions),
              "exact request and successor", state, operation)
    if operation == "mark_registered":
        binding = rows(after)[-1].data[0]
        check(state.nonce_sync and state.nonce_sync.binding == binding
              and state.nonce_sync.file and state.nonce_sync.directory,
              "registration file and parent syncs", state, operation)
    if operation in ("mark_registered", "rename_nonce", "write_nonce_temporary",
                     "sync_visible_nonce", "sync_nonce_directory"):
        observed = p._directory(state, step.role)
        planned = fact(state, "re_registration") or fact(state, "prepared")
        binding = next(b for b in planned.data[1] if b.role == step.role)
        check(observed.witness_qualified and observed.object_id == binding.object_id
              and observed.witness_provider == binding.witness_provider
              and observed.inode == binding.inode and observed.filesystem == binding.filesystem
              and observed.protection == binding.protection
              and observed.system_identifier == binding.system_identifier,
              "positive object continuity", state, operation)
        check(not any(row.kind == "registered" and row.data[0] == binding for row in rows(state)),
              "no registered nonce replay", state, operation)
    if operation == "clear_policy_guard":
        witness = {ref for row in state.policy_log.records if row.kind == "policy_taint_observed"
                   for ref in row.data[0]}
        check(all((role, number) in witness and p._slot(state, role).generations[number].tainted
                  for role, number in state.policy_uncertain), "taint before guard clearance", state)
    if operation != "publish_readiness":
        check(after.readiness == state.readiness, "only owner publishes readiness", state, operation)
    selections = [row.attempt for row in rows(after) if row.kind == "selected"]
    check(len(selections) == len(set(selections)), "irrevocable selection", state, operation)
    return after


def continuation_checks(state, decision):
    operation = decision.step.operation.value
    names = {
        "activate_enrollment": ("FIRST",), "mark_enrollment_terminal": ("TERMINAL",),
        "project_migration_started_authority": ("IMAGE",),
        "project_selected_authority": (p.Check(fact(state, "selected").data[0]).name,)
        if operation == "project_selected_authority" else (),
        "project_released_authority": ("RELEASE",), "settle_released": ("RELEASE",),
        "clear_released_journal": ("RELEASE",), "clear_released_stage_marker": ("RELEASE",),
        "project_retained_original_intent": ("RETAIN",), "settle_retained_original_intent": ("RETAIN",),
        "record_restart_retirement": ("OWNER_CLOSE",), "retire_interrupted_open": ("OWNER_CLOSE",),
        "reserve_generation": ("OWNER_CLOSE",), "open_mapping": ("OWNER_CLOSE",),
        "publish_generation": ("OWNER_CLOSE",), "publish_readiness": ("OWNER_CLOSE",),
        "close_requested_mapping": ("OWNER_CLOSE",),
        "record_request_completion": ("OWNER_CLOSE", "CLOSE_RESULT"),
        "record_policy_witness": ("POLICY",), "persist_generation_taint": ("POLICY",),
    }.get(operation, ())
    for missing in p.Check:
        without = p.reconcile(state, evidence(state, omit=missing))
        if missing.name in names:
            check(without.outcome == p.Outcome.HOLD, "missing continuation attestation", state,
                  f"{operation} without {missing.value}")
        else:
            check(without == decision, "unrelated continuation attestation", state,
                  f"{operation} without {missing.value}")
    return len(p.Check)


def act(state, action, role=None, *, generation=None):
    step = plan(state, action, role, generation=generation)
    return assert_edge(state, step)


def settle(state):
    seen = set()
    while True:
        decision = classify(state)
        if decision.step is None:
            return state
        check(state not in seen, "acyclic reconciliation", state)
        seen.add(state)
        state = assert_edge(state, decision.step)


def enroll(state):
    return settle(act(act(state, p.Action.AUTHORIZE), p.Action.ENROLL))


def prepare(state):
    return settle(act(state, p.Action.PREPARE))


def select(state, action=None):
    return settle(act(prepare(state), action or p.Action.ABANDON))


def forward_ready(state):
    state = prepare(state)
    for action in (p.Action.INVENTORY, p.Action.READER, p.Action.IMAGE, p.Action.START, p.Action.WRITE):
        state = settle(act(state, action))
    return state


def complete_role(state, role, *, adopt=True):
    for action in (p.Action.REMOVE_PATHS, p.Action.REQUEST, p.Action.CLOSE):
        state = settle(act(state, action, role))
    return settle(act(state, p.Action.ADOPT, role)) if adopt else state


def release(state):
    for action in (p.Action.RETIRE_IMAGE, p.Action.SEAL, p.Action.ACCOUNT, p.Action.RELEASE):
        state = settle(act(state, action))
    return state


def swap(state):
    live, stage, custody = state.container.directories
    return replace(state, container=replace(state.container, directories=(
        replace(stage, role="live"), replace(live, role="stage"), custody)))


def changed_directory(state, role, **changes):
    return p._put_directory(state, replace(p._directory(state, role), **changes))


def loss_cases(state):
    if state.ledger:
        yield "ledger_file", replace(state, ledger=None)
        yield "ledger_tail", replace(state, ledger=replace(state.ledger, tail="missing"))
        for index, entry in enumerate(rows(state)):
            yield f"ledger_row_{index + 1}:{entry.kind}", replace(state, ledger=replace(
                state.ledger, records=rows(state)[:index] + rows(state)[index + 1:]))
    if state.enrollment:
        yield "enrollment_line", replace(state, enrollment=None)
    for name in ("authority", "journal", "stage_marker", "retained_intent"):
        if getattr(state.container, name) is not None:
            yield name, replace(state, container=replace(state.container, **{name: None}))
    if state.readiness:
        yield "readiness", replace(state, readiness=None)
    if state.restore_events:
        yield "restore_event_body", replace(state, restore_events=())
        yield "restore_serial", replace(state, restore_serial=0)
    if state.policy_uncertain:
        yield "policy_sample", replace(state, policy_uncertain=())
    if state.policy_guard:
        yield "policy_guard", replace(state, policy_guard=False)
    if state.policy_log is not None:
        yield "policy_log_missing", replace(state, policy_log=None)
        for index in range(len(state.policy_log.records)):
            entries = state.policy_log.records
            yield f"policy_witness_row:{index + 1}", replace(state, policy_log=replace(
                state.policy_log, records=entries[:index] + entries[index + 1:]))
    for slot in state.scratches:
        yield f"{slot.role}:generation_serial", p._put_slot(state, replace(slot, generation_serial=-1))
        for name in ("current", "opening", "request", "completions", "close_intents"):
            if getattr(slot, name):
                loss = () if name in ("completions", "close_intents") else None
                yield f"{slot.role}:{name}", p._put_slot(state, replace(slot, **{name: loss}))
            elif name == "current" and slot.current == 0:
                yield f"{slot.role}:current", p._put_slot(state, replace(slot, current=None))
        for entry in slot.generations:
            yield f"{slot.role}:generation:{entry.number}", p._put_slot(state, replace(
                slot, generations=tuple(g for g in slot.generations if g.number != entry.number)))
            for field in fields(entry):
                old = getattr(entry, field.name)
                lost = {"number": -1, "retired_by": "", "close_request": "", "tainted": False}[field.name]
                if old != lost:
                    yield f"{slot.role}:g{entry.number}:{field.name}", p._put_slot(
                        state, replace(slot, generations=tuple(
                            replace(g, **{field.name: lost}) if g.number == entry.number else g
                            for g in slot.generations)))
    for role in p.ROLES:
        item = p._directory(state, role)
        if item is None:
            continue
        for field in ("final", "temporary"):
            if getattr(item, field):
                yield f"{role}:nonce_{field}", p.process_crash(changed_directory(state, role, **{field: ""}))


def command_intents(state):
    for action in p.Action:
        if action.value not in ROLE_ACTIONS:
            yield action, None, None
        elif action == p.Action.RESOLVE_UNBOUND:
            for slot in state.scratches:
                for g in slot.generations:
                    if g.tainted:
                        yield action, slot.role, g.number
        else:
            for role in p.PROFILE_SCRATCH:
                yield action, role, None


def command_edges(state, counts, *, principal):
    for action, role, generation in command_intents(state):
        if principal and (action in (p.Action.REREGISTER, p.Action.RESOLVE_UNBOUND)
                          or action == p.Action.PREPARE and any(r.kind == "released" for r in rows(state))
                          or action == p.Action.RESCIND and any(r.kind == "rescission" for r in rows(state))):
            continue
        if principal and action == p.Action.RETIRE_IMAGE and closed_roles(state) != set(p.PROFILE_SCRATCH):
            continue
        if principal and role is not None:
            first = next((name for name in p.PROFILE_SCRATCH if name not in closed_roles(state)), None)
            if role != first:
                continue
        counts["command probes"] += 1
        try:
            step = plan(state, action, role, generation=generation)
        except p.Refused:
            continue
        after = assert_edge(state, step)
        needed = p.CHECKS.get(action)
        if needed is not None:
            try:
                plan(state, action, role, generation=generation, omit=needed)
            except p.Refused:
                pass
            else:
                check(False, "missing command attestation", state, action.value)
            counts["command attestation omissions"] += 1
        yield action.value + (f"/{role}" if role else ""), after


def serves(state):
    return p.may_serve(state, evidence(state))


def loss_must_hold(state, label):
    if (label.startswith(("ledger_", "policy_witness_row", "policy_log_missing")) or label == "enrollment_line"
            and bool(rows(state)) and not state.booting
            or label.endswith((":generation_serial", ":number", ":retired_by", ":close_request",
                               ":close_intents", ":completions"))
            or ":generation:" in label
            or label.endswith(":tainted") and not state.policy_guard
            or label in ("restore_event_body", "restore_serial")):
        return True
    if label == "journal":
        current = phase(state)
        return current is not None and current.kind != "released" and state.container.authority == current.digest
    return False


class Exploration:
    def __init__(self, rule, out):
        self.rule = rule
        self.out = out
        self.counts = Counter()
        self.ops = Counter()
        self.groups = {}
        self.incident_commands = set()
        self.omission_states = set()

    def continuation(self, state, decision):
        if state not in self.omission_states:
            self.omission_states.add(state)
            self.counts["continuation attestation omissions"] += continuation_checks(state, decision)
        self.ops[decision.step.operation.value] += 1
        return assert_edge(state, decision.step)

    def incident(self, state, label, *, must_hold=False, commands=True):
        self.counts["incident traces"] += 1
        path = []
        seen = set()
        while True:
            decision = classify(state)
            check(state not in seen, "acyclic reconciliation", state, label)
            seen.add(state)
            if not path and must_hold:
                check(decision.outcome == p.Outcome.HOLD, "detectable record loss", state, label)
            if decision.step is None:
                path.append(f"{decision.outcome.value}/{decision.reason}")
                break
            path.append(f"{decision.step.actor.value}/{decision.step.operation.value}"
                        + (f"/{decision.step.role}" if decision.step.role else "")
                        + (f" [{decision.reason}]" if decision.reason != decision.step.operation.value else ""))
            state = self.continuation(state, decision)
        accepted = ()
        if commands and (decision.outcome == p.Outcome.PROCEED or decision.reason in (
            "bound_scratch_requires_explicit_disposition", "other_tainted_generation_requires_owner_resolution",
            "L+J_before_A_exact_reconciliation", "J_missing_after_A", "directory_continuity_unproved",
        )):
            if state not in self.incident_commands:
                edges = tuple(command_edges(state, self.counts, principal=False))
                self.incident_commands.add(state)
                self.counts["incident commands admitted"] += len(edges)
                accepted = tuple(name for name, _ in edges)
        self.counts["incident recovery visits"] += len(seen)
        key = tuple(path), accepted
        group = self.groups.setdefault(key, len(self.groups) + 1)
        return group, state

    def incidents(self, state, decision, snapshot, previous):
        groups = defaultdict(list)

        def run(label, after, *, hold=False):
            group, terminal = self.incident(after, label, must_hold=hold)
            groups[group].append(label)
            return terminal

        for label, lost in loss_cases(state):
            run("loss:" + label, lost, hold=loss_must_hold(state, label))
        for role in p.ROLES:
            item = p._directory(state, role)
            if item is None:
                continue
            if role in p.PERSISTENT_ROLES:
                absent = replace(state, container=replace(state.container, directories=tuple(
                    d for d in state.container.directories if d.role != role)))
            else:
                absent = p._put_slot(state, replace(p._slot(state, role), directory=None))
            run(f"directory_removed:{role}", p.process_crash(absent))
            run(f"inode_reuse:{role}", p.process_crash(changed_directory(
                state, role, object_id=item.object_id + "/replacement", temporary="", final="")))
            if decision.step and decision.step.role == role:
                op = decision.step.operation
                if op == p.Operation.WRITE_NONCE_TEMPORARY:
                    run(f"partial_temporary:{role}", changed_directory(state, role, temporary="partial"))
                    run(f"malformed_final:{role}", changed_directory(state, role, final="malformed"), hold=True)
                    # A distinct replacement happens to report the same
                    # inode and token. The provider cannot warrant either.
                    colliding_replacement = replace(item, witness_qualified=False)
                    run(f"witness_collision_unqualified:{role}",
                        p._put_directory(state, colliding_replacement), hold=True)
                if op == p.Operation.SYNC_VISIBLE_NONCE:
                    run(f"rename_did_not_persist:{role}", changed_directory(
                        state, role, final="", temporary=item.final))
        if state.nonce_sync:
            crashed = p.process_crash(state)
            check(crashed != state and crashed.nonce_sync is None, "crash loses sync knowledge", state)
            run("process_crash_local_sync_lost", crashed)
            self.counts["process crashes losing sync knowledge"] += 1
        for slot in state.scratches:
            if slot.request:
                wrong = replace(slot.request, identity="other-request")
                run(f"wrong_request:{slot.role}", p._put_slot(state, replace(slot, request=wrong)), hold=True)
        if any(slot.mapping is not None for slot in state.scratches):
            guarded = p.sampled_policy_violation(state)
            check(guarded.readiness == state.readiness, "sampler preserves owner readiness", state)
            run("sampled_policy_violation", guarded)
            run("sample_then_loss:policy_sample", replace(guarded, policy_uncertain=()), hold=True)
            run("sample_then_loss:policy_guard", replace(guarded, policy_guard=False), hold=True)
        if fact(state, "selected_settled") and (decision.reason == "settled_protocol_state"
                                                 or decision.reason.startswith("awaiting_explicit")):
            run("host_restart_at_selected_checkpoint", p.host_restart(state, 1))
        current = phase(state)
        if current is not None:
            restores = [("bootstrap", snapshot)]
            if previous is not None:
                restores.append(("previous_container", previous))
            if current.kind == "released" and serves(state):
                restores.append(("matching_released", state.container))
            for label, container in restores:
                observed = state
                if self.rule == p.RestoreRule.VIA_TOOL:
                    restore = p.record_restore(state, label, actor=p.Actor.OWNER_TOOL)
                    observed = assert_edge(state, restore)
                    run("restore_intent:" + label, observed, hold=True)
                    run("restore_lost_body:" + label, replace(observed, restore_events=()), hold=True)
                terminal = run("restore:" + label, p.restore_container(observed, container),
                               hold=self.rule == p.RestoreRule.VIA_TOOL)
                if label == "matching_released":
                    check(serves(terminal) == (self.rule == p.RestoreRule.UNTRACKED),
                          "matching-record restore split", terminal)
        return "; ".join(f"I{key} " + ", ".join(labels) for key, labels in groups.items())

    def run(self):
        start = initial(self.rule)
        nodes = [(start, None, "initial")]
        index = {start: 0}
        for state, parent, via in nodes:
            here = index[state]
            decision = classify(state)
            edges = []
            if decision.step is not None:
                step = decision.step
                edges.append((f"{step.actor.value}/{step.operation.value}" +
                              (f"/{step.role}" if step.role else ""), self.continuation(state, decision)))
            edges.extend(command_edges(state, self.counts, principal=True))
            if (fact(state, "original_retention_settled") and not fact(state, "exchange")
                    and decision.outcome == p.Outcome.PROCEED):
                edges.append(("environment/observed_slot_move", swap(state)))
            for name, after in edges:
                if after not in index:
                    index[after] = len(nodes)
                    nodes.append((after, here, name))
            ancestor = parent
            previous = None
            while ancestor is not None:
                older, ancestor, _ = nodes[ancestor]
                if older.container not in (start.container, state.container):
                    previous = older.container
                    break
            incidents = self.incidents(state, decision, start.container, previous)
            if self.out:
                desc = (f"{decision.step.actor.value}/{decision.step.operation.value}"
                        + (f"/{decision.step.role}" if decision.step.role else "")
                        if decision.step else decision.outcome.value)
                self.out.write(f"| {here} | {parent if parent is not None else '-'} | {via} | "
                               f"{desc} | {decision.reason} | {serves(state)} | {incidents} |\n")
        self.counts["principal states"] = len(nodes)
        self.counts["incident endpoints probed"] = len(self.incident_commands)
        return self

    def summarize(self):
        if self.out:
            self.out.write("\n| Incident | Recovery path | Commands admitted on first visit to endpoint |\n"
                           "|---|---|---|\n")
            for (path, commands), identifier in self.groups.items():
                self.out.write(f"| I{identifier} | {' → '.join(path)} | {', '.join(commands) or '—'} |\n")
            self.out.write("\n" + ", ".join(f"{key} {value:,}" for key, value in self.counts.items()) + ".\n\n")


class TestGateBProtocol(unittest.TestCase):
    def assert_refused(self, state, *actions, role=None, generation=None, omit=None):
        for action in actions:
            try:
                plan(state, action, role, generation=generation, omit=omit)
            except p.Refused:
                continue
            self.fail(f"{action.value} accepted with omitted proof {omit} at {classify(state).reason}")

    def test_exploration(self):
        # A disposable path is passed by the evidence run. The source tree
        # table is replaced only after the test module succeeds.
        destination = os.environ.get("UPMS_GATEB_PROTOCOL_TABLE")
        if destination:
            with Path(destination).open("w", encoding="utf-8", newline="\n") as out:
                self.explore(out)
        else:
            self.explore(None)

    def explore(self, out):
        if out:
            out.write("# Gate B protocol model reachable states, round 2\n\n"
                      "Three scratch roles under SSDP 7.2.1. Numbered rows form the principal "
                      "schedule. Each state derives from its predecessor and edge. Incident groups "
                      "list independent perturbations of the numbered observation. See the evidence "
                      "for exact bounds and additional executable schedules.\n\n")
        for rule in p.RestoreRule:
            start = perf_counter()
            if out:
                out.write(f"## {rule.value}\n\n"
                          "| State | Parent | Edge | Decision | Reason | May serve | Incidents |\n"
                          "|---|---|---|---|---|---|---|\n")
            exploration = Exploration(rule, out).run()
            for operation in ("settle_prepared", "settle_migration_started", "settle_selected",
                              "settle_sealed", "settle_released", "mark_enrollment_terminal",
                              "record_request_completion", "publish_readiness", "finish_rescission"):
                self.assertGreater(exploration.ops[operation], 0, operation)
            exploration.summarize()
            print(f"{rule.value} {dict(exploration.counts)} elapsed={perf_counter() - start:.3f}s", flush=True)

    def test_f15_01(self):
        state = enroll(initial())
        for _ in range(2):
            ledger = act(state, p.Action.PREPARE)
            prefix = assert_edge(ledger, classify(ledger).step)
            decision = classify(prefix)
            self.assertEqual(decision.reason, "L+J_before_A_exact_reconciliation")
            projected = assert_edge(prefix, decision.step)
            missing = replace(projected, container=replace(projected.container, journal=None))
            self.assertEqual(classify(missing).reason, "J_missing_after_A")
            for blocked in (prefix, missing):
                self.assertFalse(serves(blocked))
                self.assert_refused(blocked, p.Action.INVENTORY, p.Action.READER, p.Action.START,
                                    p.Action.WRITE, p.Action.ABANDON, p.Action.SEAL,
                                    p.Action.RETIRE_IMAGE, p.Action.RELEASE)
                self.assert_refused(blocked, p.Action.REMOVE_PATHS, role=p.PROFILE_SCRATCH[0])
            self.assert_refused(missing, p.Action.RESCIND)
            self.assert_refused(prefix, p.Action.RESCIND, omit=p.Check.ABANDON)
            state = settle(act(prefix, p.Action.RESCIND))
            self.assertIsNone(phase(state))
        prepared = prepare(state)
        self.assertEqual(classify(prepared).outcome, p.Outcome.PROCEED)
        self.assertFalse(serves(prepared))

    def test_three_roles_and_two_releases(self):
        verify, decompress, diag = p.PROFILE_SCRATCH
        state = select(enroll(initial()))
        state = complete_role(state, verify)
        state = settle(act(state, p.Action.REMOVE_PATHS, decompress))
        state = settle(act(state, p.Action.REQUEST, decompress))
        state = complete_role(state, diag, adopt=False)
        self.assertIsNotNone(p._slot(state, decompress).request)
        self.assertEqual(closed_roles(state), {verify})
        state = act(state, p.Action.RETIRE_IMAGE)
        self.assert_refused(state, p.Action.SEAL, p.Action.RELEASE)
        state = settle(act(state, p.Action.CLOSE, decompress))
        state = settle(act(state, p.Action.ADOPT, diag))
        self.assert_refused(state, p.Action.SEAL)
        state = settle(act(state, p.Action.ADOPT, decompress))
        state = settle(act(state, p.Action.SEAL))
        state = act(state, p.Action.ACCOUNT)
        pending = act(state, p.Action.RELEASE)
        self.assertFalse(serves(pending))
        self.assert_refused(pending, p.Action.PREPARE)
        first = settle(pending)
        self.assertTrue(serves(first))
        next_state = select(first)
        for role in (diag, verify, decompress):
            next_state = complete_role(next_state, role)
        self.assertTrue(serves(release(next_state)))

    def test_taint_suffix_commands_and_two_restarts(self, *, report=True):
        original = select(enroll(initial()))
        guarded = p.sampled_policy_violation(original)
        self.assertEqual(guarded.readiness, original.readiness)
        self.assertEqual(set(guarded.policy_uncertain), {(role, 0) for role in p.PROFILE_SCRATCH})
        self.assertEqual(p.reconcile(guarded).outcome, p.Outcome.HOLD)
        stages = [guarded]
        while classify(stages[-1]).step:
            state = stages[-1]
            continuation_checks(state, classify(state))
            stages.append(assert_edge(state, classify(state).step))
        self.assertEqual(len(stages), 7)  # witness, three taints, two guard steps
        lost_fields = 0
        for state in stages:
            for label, lost in loss_cases(state):
                if label.endswith(":tainted"):
                    lost_fields += 1
                    self.assertFalse(serves(lost))
                    self.assert_refused(lost, p.Action.SEAL, p.Action.RELEASE, p.Action.PREPARE)
                    if not state.policy_guard:
                        self.assertEqual(classify(lost).reason, "taint_manifest_field_missing")
                if label in ("policy_sample", "policy_guard") or label.startswith("policy_witness_row"):
                    self.assertFalse(serves(lost))
        self.assertEqual(lost_fields, 12)
        tainted = stages[-1]
        booting = p.host_restart(tainted, 1)
        second_placements = 0
        while True:
            decision = classify(booting)
            twice = settle(p.host_restart(booting, 2))
            self.assertEqual(classify(twice).reason, "bound_scratch_requires_explicit_disposition")
            self.assertFalse(serves(twice))
            second_placements += 1
            if decision.step is None:
                break
            continuation_checks(booting, decision)
            booting = assert_edge(booting, decision.step)
        self.assertEqual(second_placements, 14)
        verify, decompress, diag = p.PROFILE_SCRATCH
        self.assert_refused(booting, p.Action.DISPOSE, role=verify, omit=p.Check.DISPOSE)
        for role in (decompress, verify, diag):
            booting = settle(act(booting, p.Action.DISPOSE, role))
        self.assertTrue(serves(release(booting)))
        if report:
            print(f"taint prefixes={len(stages)} taint field deletions={lost_fields} "
                  f"second host restart placements={second_placements}", flush=True)

    def test_unbound_taint_and_adoption_after_restart(self):
        idle = enroll(initial())
        held = settle(p.host_restart(settle(p.sampled_policy_violation(idle)), 1))
        self.assertEqual(classify(held).reason, "other_tainted_generation_requires_owner_resolution")
        for role in p.PROFILE_SCRATCH:
            self.assert_refused(held, p.Action.RESOLVE_UNBOUND, role=role,
                                generation=0, omit=p.Check.DISPOSE)
            held = settle(act(held, p.Action.RESOLVE_UNBOUND, role, generation=0))
        self.assertTrue(serves(held))

        role = p.PROFILE_SCRATCH[0]
        selected = select(idle)
        for other in p.PROFILE_SCRATCH[1:]:
            selected = complete_role(selected, other)
        ready = complete_role(selected, role, adopt=False)
        request = p._slot(ready, role).request
        completion = p.retirement_completion(ready, request, evidence(ready), actor=p.Actor.OWNER_TOOL)
        self.assertEqual(completion.request, request)
        with self.assertRaises(p.Refused):
            p.retirement_completion(ready, replace(request, role=p.PROFILE_SCRATCH[1]),
                                    evidence(ready), actor=p.Actor.OWNER_TOOL)
        tainted = settle(p.sampled_policy_violation(ready))
        self.assert_refused(tainted, p.Action.ADOPT, role=role)
        rebooted = settle(p.host_restart(tainted, 1))
        for name in p.PROFILE_SCRATCH:
            generation = p._slot(ready, name).current
            rebooted = settle(act(rebooted, p.Action.RESOLVE_UNBOUND, name, generation=generation))
        adopted = settle(act(rebooted, p.Action.ADOPT, role))
        self.assertGreater(p._slot(adopted, role).current, p._slot(ready, role).current)
        self.assertTrue(serves(release(adopted)))

    def test_reregistration_exchange_and_restore(self):
        enrolled = enroll(initial())
        state = select(enrolled)
        for role in p.PROFILE_SCRATCH:
            state = complete_role(state, role)
        released = release(state)
        replacement = changed_directory(released, "custody", object_id="new custody", final="")
        self.assertFalse(serves(replacement))
        self.assert_refused(replacement, p.Action.REREGISTER, omit=p.Check.REREGISTER)
        planned = act(replacement, p.Action.REREGISTER)
        self.assertFalse(serves(planned))
        registered = settle(planned)
        self.assertTrue(serves(registered))
        next_attempt = act(registered, p.Action.PREPARE)
        binding = next(b for b in rows(next_attempt)[-1].data[1] if b.role == "custody")
        self.assertEqual(binding.object_id, "new custody")
        self.assert_refused(changed_directory(registered, "custody", final=""), p.Action.REREGISTER)
        self.assert_refused(changed_directory(state, "custody", object_id="new", final=""),
                            p.Action.REREGISTER)

        with self.assertRaises(p.Refused):
            p.restore_container(released, released.container)
        recorded = assert_edge(released, p.record_restore(released, "restore-event", actor=p.Actor.OWNER_TOOL))
        for observed in (recorded, p.restore_container(recorded, recorded.container),
                         replace(recorded, restore_events=())):
            self.assertFalse(serves(observed))
            self.assertFalse(tuple(command_edges(observed, Counter(), principal=False)))

        started = forward_ready(enrolled)
        self.assert_refused(swap(started), p.Action.EXCHANGE)
        retained = settle(act(started, p.Action.RETAIN_ORIGINAL))
        self.assert_refused(retained, p.Action.EXCHANGE, p.Action.CORRECTED)
        moved = swap(retained)
        self.assertEqual(classify(moved).outcome, p.Outcome.HOLD)
        self.assert_refused(moved, p.Action.EXCHANGE, omit=p.Check.EXCHANGE)
        attested = act(moved, p.Action.EXCHANGE)
        self.assert_refused(attested, p.Action.FORWARD)
        corrected = settle(act(attested, p.Action.CORRECTED))
        self.assertEqual(p._directory(corrected, "live").system_identifier, "pg:stage")
        self.assertFalse(serves(corrected))

    def test_codec_and_session_contract(self, *, report=True):
        state = enroll(initial())
        state = act(state, p.Action.PREPARE)
        crash_placements = 0
        release_ops = set()
        while classify(state).step:
            state = assert_edge(state, classify(state).step)
            if state.nonce_sync:
                crashed = p.process_crash(state)
                self.assertEqual(crashed.container, state.container)
                self.assertEqual(crashed.ledger, state.ledger)
                self.assertIsNone(crashed.nonce_sync)
                with self.assertRaises(p.Refused):
                    p.apply(crashed, classify(state).step, actor=p.Actor.SUPERVISOR)
                self.assertEqual(settle(crashed), settle(state))
                # Reconcile once after the crash, then crash again after a
                # successful sync effect to check a second actual knowledge loss.
                recovered = assert_edge(crashed, classify(crashed).step)
                self.assertIsNotNone(recovered.nonce_sync)
                self.assertEqual(p.process_crash(recovered), crashed)
                crash_placements += 1
        self.assertEqual(crash_placements, 18)
        state = settle(act(state, p.Action.ABANDON))
        for role in p.PROFILE_SCRATCH:
            state = complete_role(state, role)
        for action in (p.Action.RETIRE_IMAGE, p.Action.SEAL, p.Action.ACCOUNT):
            state = settle(act(state, action))
        state = act(state, p.Action.RELEASE)
        while classify(state).step:
            decision = classify(state)
            continuation_checks(state, decision)
            release_ops.add(decision.step.operation.value)
            with self.assertRaises(p.Refused):
                p.apply(state, decision.step, actor=p.Actor.OWNER_TOOL)
            state = assert_edge(state, decision.step)
        self.assertEqual(len(release_ops), 4)
        ledger = state.ledger
        decoded = tuple(p.decode_record(p.encode_record(row)) for row in ledger.records)
        self.assertEqual(decoded, ledger.records)
        self.assertEqual(hash(decoded), hash(ledger.records))
        decoded_state = replace(state, ledger=replace(ledger, records=decoded))
        self.assertTrue(serves(decoded_state))
        bad = json.loads(p.encode_record(decoded[-1]))
        bad[-1] = "tampered"
        with self.assertRaises(ValueError):
            p.decode_record(json.dumps(bad).encode())
        if report:
            print(f"nonce placements with two process crashes={crash_placements} "
                  f"release rechecks={len(release_ops)} JSON rows={len(decoded)}", flush=True)

    def test_selected_fence_loss_and_observed_open(self):
        role = p.PROFILE_SCRATCH[0]
        selected = select(enroll(initial()))
        removed = act(selected, p.Action.REMOVE_PATHS, role)
        request = act(removed, p.Action.REQUEST, role)
        self.assertEqual(classify(request).step.operation, p.Operation.PUBLISH_RETIREMENT_REQUEST)
        missing = replace(request, container=replace(request.container, journal=None))
        self.assertEqual(classify(missing).outcome, p.Outcome.HOLD)
        self.assert_refused(missing, p.Action.CLOSE, role=role)
        rebooted = p.host_restart(selected, "boot-observed")
        while classify(rebooted).step.operation != p.Operation.OPEN_MAPPING:
            rebooted = assert_edge(rebooted, classify(rebooted).step)
        step = classify(rebooted).step
        self.assertIsNone(step.after)
        for observation in (None, directory(p.PROFILE_SCRATCH[1], 1),
                            replace(directory(role, 1), witness_qualified=False)):
            with self.assertRaises(p.Refused):
                p.apply(rebooted, step, actor=p.Actor.OWNER_TOOL, opened=observation)
        observation = replace(directory(role, 1), object_id="actual-observed-directory")
        opened = p.apply(rebooted, step, actor=p.Actor.OWNER_TOOL, opened=observation)
        self.assertEqual(p._slot(opened, role).directory, observation)
        self.assertIsNone(opened.readiness)
        self.assertFalse(serves(opened))
        missing_role = replace(opened, scratches=opened.scratches[1:])
        self.assertEqual(classify(missing_role).reason, "scratch_role_set_missing_or_mismatched")

    def test_counterfactuals(self):
        global p
        original = p
        source = Path(original.__file__).read_text(encoding="utf-8")
        for scenario in dict.fromkeys(mutation[1] for mutation in MUTATIONS):
            mutation_probe(self, scenario)
        for name, scenario, old, new in MUTATIONS:
            with self.subTest(mutation=name):
                occurrences = 2 if name == "release_accepts_image_recheck" else 1
                self.assertGreaterEqual(source.count(old), occurrences)
                changed = source.replace(old, new, occurrences)
                module = types.ModuleType("_gateb_counterfactual")
                sys.modules[module.__name__] = module
                try:
                    exec(compile(changed, name, "exec"), module.__dict__)
                    p = module
                    with self.assertRaises((Counterexample, AssertionError)) as caught:
                        mutation_probe(self, scenario)
                    print(f"mutation {name} {sha256(changed.encode()).hexdigest()} caught "
                          f"{str(caught.exception).splitlines()[0]}", flush=True)
                finally:
                    p = original
                    del sys.modules[module.__name__]


def mutation_probe(test, scenario):
    if scenario == "classification":
        classify(initial())
        return
    if scenario in ("enroll", "prepare", "select", "release", "resolve", "exchange", "reregister"):
        if scenario == "enroll":
            state = act(initial(), p.Action.AUTHORIZE)
            test.assert_refused(state, p.Action.ENROLL, omit=p.Check.FIRST)
        elif scenario == "prepare":
            test.assert_refused(enroll(initial()), p.Action.PREPARE, omit=p.Check.PREPARE)
        elif scenario == "select":
            test.assert_refused(prepare(enroll(initial())), p.Action.ABANDON, omit=p.Check.ABANDON)
        elif scenario == "release":
            state = select(enroll(initial()))
            for role in p.PROFILE_SCRATCH:
                state = complete_role(state, role)
            for action in (p.Action.RETIRE_IMAGE, p.Action.SEAL, p.Action.ACCOUNT):
                state = settle(act(state, action))
            test.assert_refused(state, p.Action.RELEASE, omit=p.Check.RELEASE)
        elif scenario == "resolve":
            state = settle(p.host_restart(settle(p.sampled_policy_violation(enroll(initial()))), 1))
            test.assert_refused(state, p.Action.RESOLVE_UNBOUND, role=p.PROFILE_SCRATCH[0],
                                generation=0, omit=p.Check.DISPOSE)
        else:
            test.test_reregistration_exchange_and_restore()
        return

    state = enroll(initial())
    if scenario == "advance":
        settle(act(state, p.Action.PREPARE))
    elif scenario == "nonce":
        prefix = act(state, p.Action.PREPARE)
        while classify(prefix).step.operation != p.Operation.WRITE_NONCE_TEMPORARY:
            prefix = assert_edge(prefix, classify(prefix).step)
        for changes in (dict(object_id="recreated"), dict(witness_qualified=False)):
            test.assertEqual(classify(changed_directory(prefix, "live", **changes)).outcome, p.Outcome.HOLD)
        registered = prepare(state)
        test.assertEqual(classify(changed_directory(registered, "live", final="")).outcome, p.Outcome.HOLD)
    elif scenario == "missing_ledger":
        test.assertEqual(classify(replace(state, ledger=None)).outcome, p.Outcome.HOLD)
    elif scenario == "restore":
        observed = assert_edge(state, p.record_restore(state, "event", actor=p.Actor.OWNER_TOOL))
        test.assertEqual(classify(observed).outcome, p.Outcome.HOLD)
    elif scenario == "selected_journal":
        test.test_selected_fence_loss_and_observed_open()
    elif scenario == "f15":
        test.test_f15_01()
    elif scenario == "sync":
        test.test_codec_and_session_contract(report=False)
    elif scenario == "release_prefix":
        test.test_codec_and_session_contract(report=False)
    elif scenario == "all_roles":
        test.test_three_roles_and_two_releases()
    elif scenario == "taint":
        test.test_taint_suffix_commands_and_two_restarts(report=False)
    elif scenario == "reattest_binding":
        prepared = prepare(state)
        changed = changed_directory(prepared, "live", object_id="same-fs-replacement", final="")
        history = p._history(prepared.ledger)
        try:
            result, = p._bindings(changed, evidence(changed), history, ("live",))
        except p.Refused as failure:
            raise Counterexample("same-filesystem replacement must get a fresh binding") from failure
        test.assertEqual(result.object_id, "same-fs-replacement")
    elif scenario == "select_twice":
        selected = select(state)
        try:
            duplicate = plan(selected, p.Action.FORWARD)
        except p.Refused:
            return
        assert_edge(selected, duplicate)
    elif scenario == "adopt":
        role = p.PROFILE_SCRATCH[0]
        ready = complete_role(select(state), role, adopt=False)
        act(ready, p.Action.ADOPT, role)
    elif scenario in ("tainted_successor", "host_ready_taint", "bound_taint"):
        role = p.PROFILE_SCRATCH[0]
        ready = complete_role(select(state), role, adopt=False) if scenario == "tainted_successor" else select(state)
        tainted = settle(p.sampled_policy_violation(ready))
        slot = p._slot(tainted, role)
        if scenario == "tainted_successor":
            # Global unresolved-taint refusal masks this local predicate.
            test.assertFalse(p._fresh_generation(slot, 0, tainted.boot, tainted.readiness, set()))
        elif scenario == "host_ready_taint":
            # All mappings and owner marker still match after the sampler.
            test.assertFalse(p._host_ready(tainted))
        else:
            decision = p._retirement(tainted, p._history(tainted.ledger), slot, 0, evidence(tainted))
            test.assertIsNotNone(decision)
            test.assertEqual(decision.reason, "bound_scratch_requires_explicit_disposition")


_SKIP_PROOF = '    _require(check is None or _has(state, evidence, check), "current_proof_required")'

MUTATIONS = (
    ("unclassified_hold", "classification", "return Decision(Outcome.HOLD, reason)",
     'return Decision("unclassified", reason)'),
    *((name, probe, _SKIP_PROOF, _SKIP_PROOF.replace("check is None", f"action == Action.{action} or check is None"))
      for name, probe, action in (
          ("no_first_enrollment_proof", "enroll", "ENROLL"), ("no_new_attempt_proof", "prepare", "PREPARE"),
          ("no_selection_proof", "select", "ABANDON"), ("no_release_proof", "release", "RELEASE"),
          ("no_unbound_owner_proof", "resolve", "RESOLVE_UNBOUND"),
          ("no_exchange_sync_proof", "exchange", "EXCHANGE"),
          ("no_reregistration_proof", "reregister", "REREGISTER"))),
    ("select_twice", "select_twice",
     "    if action in (Action.ABANDON, Action.FORWARD, Action.CORRECTED):",
     """    if action == Action.FORWARD and head.kind == Phase.SELECTED:
        return _append(state, Phase.SELECTED, attempt, Check.FORWARD.value, "live", head.digest)
    if action in (Action.ABANDON, Action.FORWARD, Action.CORRECTED):"""),
    ("wrong_completion_request", "adopt", 'attempt, role, slot.request.identity, number,',
     'attempt, role, "other-request", number,'),
    ("reuse_retired_generation", "adopt", "slot.current, completion.boot)", "number, completion.boot)"),
    ("clear_fence_before_authority", "release_prefix",
     "    if container.authority == previous_digest:\n        if container.journal",
     """    if release and container.authority == previous_digest:
        return _continue(state, "clear_released_journal", replace(
            state, container=replace(container, journal=None)))
    if container.authority == previous_digest:
        if container.journal"""),
    ("inode_alone", "nonce", "            and directory.object_id == binding.object_id\n", ""),
    ("replay_registered_nonce", "nonce",
     "    reason = _allocation_check(state, history)\n    if reason:",
     """    reason = _allocation_check(state, history)
    if reason == "registered_nonce_missing_or_unverified":
        binding = _prepared(history, head.attempt).data[1][0]
        return _nonce_step(state, head.attempt, binding)
    if reason:"""),
    ("ignore_missing_ledger", "missing_ledger", "    if reason:\n        return _hold(reason)\n    policy",
     """    if reason == "ledger_missing_or_chain_broken":
        return Decision(Outcome.PROCEED, "ignore_lost_ledger")
    if reason:
        return _hold(reason)
    policy"""),
    ("ignore_recorded_restore", "restore", '    if state.restore_events:\n        return "owner_restore_pending_provenance"\n', ""),
    ("reconcile_without_advancing", "advance", "_step(state, operation, after, role)",
     "_step(state, operation, state, role)"),
    ("release_accepts_image_recheck", "release_prefix",
     "_has(state, evidence, Check.RELEASE)", "_has(state, evidence, Check.IMAGE)"),
    ("retirement_ignores_bound_taint", "bound_taint", "if generation.tainted or (generation.retired_by and not completion):",
     "if generation.retired_by and not completion:"),
    ("host_ready_ignores_taint", "host_ready_taint", "current is not None and not current.tainted and slot.mapping",
     "current is not None and slot.mapping"),
    ("adopt_tainted_successor", "tainted_successor", "            and not current.tainted and slot.mapping",
     "            and slot.mapping"),
    ("wrong_actor_for_owner_close", "adopt",
     "actor = Actor.OWNER_TOOL if operation in _OWNER_OPERATIONS else Actor.SUPERVISOR",
     "actor = Actor.OWNER_TOOL if operation in _OWNER_OPERATIONS and operation != Action.CLOSE else Actor.SUPERVISOR"),
    ("serve_prepared", "f15", "head is None or head.kind == Phase.RELEASED)\n\n\nCHECKS",
     "head is None or head.kind in (Phase.RELEASED, Phase.PREPARED))\n\n\nCHECKS"),
    ("seal_after_one_role", "all_roles", "and _closed_all(state, history), \"terminal_copy_or_key_disposition_unproved\"",
     "and any(_finished(history, role) for role, _ in _bound(history)), \"terminal_copy_or_key_disposition_unproved\""),
    ("lose_session_sync", "sync", "return replace(state, nonce_sync=None) if state.nonce_sync is not None else state",
     "return state"),
    ("ignore_taint_field_loss", "taint",
     '            if ref in observed and not generation.tainted and not incomplete:\n                return "taint_manifest_field_missing"\n', ""),
    ("unqualified_witness", "nonce", "directory and directory.witness_qualified and directory.witness_provider",
     "directory and directory.witness_provider"),
    ("retire_with_missing_selected_journal", "selected_journal",
     "and settled.data == (head.digest,) and _has_active_fences(state, head))",
     "and settled.data == (head.digest,))"),
    ("clear_policy_before_witness", "taint", "    observed = _observed_taints(state)\n    if any",
     """    if state.policy_guard:
        return _continue(state, "clear_policy_guard", replace(state, policy_guard=False))
    observed = _observed_taints(state)
    if any"""),
    ("bindings_uses_filesystem_only", "reattest_binding", "if b.role == role and _same_object(directory, b)), None)",
     "if b.role == role and directory.filesystem == b.filesystem), None)"),
)
